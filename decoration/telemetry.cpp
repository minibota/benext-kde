// SPDX-License-Identifier: GPL-3.0-or-later
#include "telemetry.h"
#include "streams.h"
#include <KDecoration3/DecoratedWindow>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QDBusPendingReply>
#include <QElapsedTimer>
#include <QFileInfo>
#include <QJsonDocument>
#include <QPointer>
#include <QProcess>
#include <QTimer>
#include <QXmlStreamReader>
#include <algorithm>
#include <memory>

namespace {
// One subscription per compositor, regardless of the number of tabs. No audio
// samples, shell commands or process output are read. Only retain stream IDs
// and application metadata between events.
constexpr auto pactl = "/usr/bin/pactl";
class PlaybackMonitor final : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.minibota.BeNext")
public:
    bool focus = false;
    static constexpr auto focusService = "org.minibota.BeNext.Focus";
    QJsonArray inputs;
    QProcess subscription, query;
    QTimer debounce;

    PlaybackMonitor()
    {
        QDBusConnection::sessionBus().registerObject("/org/minibota/BeNext", this,
                                                     QDBusConnection::ExportScriptableSlots);
#ifdef BENEXT_ACTIVITY_TEST
        // Tests never touch the desktop's audio server.
        if (qEnvironmentVariable("BENEXT_PRIVATE_PLAYBACK") != "1")
            return;
#endif
        if (!QFileInfo(QString::fromLatin1(pactl)).isExecutable())
            return;
        auto env = QProcessEnvironment::systemEnvironment();
        env.insert("LC_ALL", "C");
        for (QProcess *p : {&subscription, &query}) {
            p->setProcessEnvironment(env);
            p->setStandardErrorFile(QProcess::nullDevice());
        }
        debounce.setSingleShot(true);
        connect(&debounce, &QTimer::timeout, this, [this] {
            if (query.state() != QProcess::NotRunning) {
                debounce.start(200);
                return;
            }
            query.start(pactl, {"--format=json", "list", "sink-inputs"});
        });
        connect(&query, &QProcess::finished, this, [this] {
            const auto response = QJsonDocument::fromJson(query.readAllStandardOutput()).array();
            if (subscription.state() == QProcess::NotRunning)
                return;
            inputs = {};
            for (const auto &entry : response) {
                auto obj = entry.toObject();
                auto props = obj.value("properties").toObject();
                QJsonObject identity;
                for (auto key : {"application.process.id", "application.process.binary", "application.id",
                                 "application.name", "media.role"})
                    identity.insert(key, props.value(key));
                inputs.append(QJsonObject{{"properties", identity}, {"index",obj.value("index")},
                                          {"mute",obj.value("mute")}, {"corked",obj.value("corked")}});
            }
            Q_EMIT refreshed();
        });
        connect(&subscription, &QProcess::readyReadStandardOutput, this, [this] {
            while (subscription.canReadLine()) {
                if (subscription.readLine().contains("sink-input") && !debounce.isActive())
                    debounce.start(120);
            }
        });
        connect(&subscription, &QProcess::started, this, [this] { debounce.start(0); });
        connect(&subscription, &QProcess::finished, this, [this] {
            inputs = {};
            Q_EMIT refreshed();
            QTimer::singleShot(10000, this, [this] { subscribe(); });
        });
        QTimer::singleShot(0, this, [this] { subscribe(); });
    }

    ~PlaybackMonitor() override
    {
        if (focus)
            QDBusConnection::sessionBus().unregisterService(focusService);
        // QProcess may emit finished() during teardown, after the timer dies.
        debounce.stop();
        subscription.disconnect(this);
        query.disconnect(this);
        subscription.kill();
        query.kill();
    }

public Q_SLOTS:
    Q_SCRIPTABLE void toggleFocus()
    {
        auto bus = QDBusConnection::sessionBus();
        if (focus ? bus.unregisterService(focusService) : bus.registerService(focusService)) {
            focus = !focus;
            Q_EMIT focusChanged();
        }
    }

public:
    void subscribe() { subscription.start(pactl, {"subscribe"}); }
    void mute(int index, bool value)
    {
        auto *action = new QProcess(this);
        connect(action, &QProcess::finished, action, &QObject::deleteLater);
        connect(action, &QProcess::errorOccurred, action, &QObject::deleteLater);
        action->start(pactl, {"set-sink-input-mute", QString::number(index), value ? "1" : "0"});
    }
Q_SIGNALS:
    void refreshed();
    void focusChanged();
};

std::shared_ptr<PlaybackMonitor> sharedMonitor()
{
    static std::weak_ptr<PlaybackMonitor> monitor;
    auto instance = monitor.lock();
    if (!instance)
        monitor = instance = std::make_shared<PlaybackMonitor>();
    return instance;
}

// Konsole exposes foreground process and shell PIDs, but neither an arbitrary
// command's percentage nor its exit status. Poll only the current session of
// an unambiguous single-window service. Never inspect a command line or title.
class Terminal final : public QObject
{
    Q_OBJECT
public:
    int progress = -1;
    QString service, session;
    int pid;
    QPointer<QObject> client;
    QTimer timer, clearResult;
    QElapsedTimer running;
    int foreground = 0;
    bool busy = false;
    bool quiet = false;

    Terminal(int process, QObject *window, QObject *parent)
        : QObject(parent), pid(process), client(window)
    {
        connect(&timer, &QTimer::timeout, this, &Terminal::sample);
        clearResult.setSingleShot(true);
        connect(&clearResult, &QTimer::timeout, this, [this] { set(-1); });
        timer.start(1250);
        QTimer::singleShot(0, this, &Terminal::sample);
        QDBusConnection::sessionBus().connect({}, "/org/minibota/BeNext", "org.minibota.BeNext",
                                              "Result", this, SLOT(result(QString,QString,int)));
    }

    void set(int value)
    {
        if (progress != value) {
            progress = value;
            Q_EMIT changed();
        }
    }
    void reset()
    {
        busy = false;
        foreground = 0;
        session.clear();
        running.invalidate();
        if (progress == -2)
            set(-1);
    }
    void attention()
    {
        if (!quiet && client && !client->property("active").toBool() && client->metaObject()->indexOfProperty("demandsAttention") >= 0)
            client->setProperty("demandsAttention", true);
    }
    template<class T, class Callback>
    void request(const QDBusMessage &message, Callback callback)
    {
        auto call = QDBusConnection::sessionBus().asyncCall(message, 850);
        auto *watcher = new QDBusPendingCallWatcher(call, this);
        connect(watcher, &QDBusPendingCallWatcher::finished, this, [this, callback](QDBusPendingCallWatcher *w) {
            QDBusPendingReply<T> reply = *w;
            w->deleteLater();
            if (reply.isError()) {
                reset();
                service.clear();
                return;
            }
            callback(reply.value());
        });
    }
    void sample()
    {
        if (busy || progress < -2)
            return;
        busy = true;
        if (!service.isEmpty()) {
            windows();
            return;
        }
        // KDBusService can use a PID-qualified name or a single shared name.
        auto msg = QDBusMessage::createMethodCall("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                                  "org.freedesktop.DBus", "ListNames");
        request<QStringList>(msg, [this](const QStringList &names) {
            QString candidate = "org.kde.konsole-" + QString::number(pid);
            if (!names.contains(candidate))
                candidate = "org.kde.konsole";
            if (!names.contains(candidate))
                return reset();
            auto bus = [](const QString &method) {
                return QDBusMessage::createMethodCall("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                                      "org.freedesktop.DBus", method);
            };
            request<QString>(bus("GetNameOwner") << candidate, [this, bus](const QString &name) {
                request<uint>(bus("GetConnectionUnixProcessID") << name, [this, name](uint actual) {
                    if (actual != uint(pid))
                        return reset();
                    service = name;
                    windows();
                });
            });
        });
    }
    void windows()
    {
        request<QString>(QDBusMessage::createMethodCall(service, "/Windows",
            "org.freedesktop.DBus.Introspectable", "Introspect"), [this](const QString &xml) {
            QXmlStreamReader reader(xml);
            QStringList ids;
            while (!reader.atEnd()) {
                if (reader.readNext() == QXmlStreamReader::StartElement && reader.name() == u"node") {
                    const auto id = reader.attributes().value("name").toString();
                    if (id.toInt() > 0)
                        ids.append(id);
                }
            }
            if (ids.size() != 1)
                return reset();
            request<int>(QDBusMessage::createMethodCall(service, "/Windows/" + ids.front(),
                    "org.kde.konsole.Window", "currentSession"), [this](int number) {
                if (number <= 0)
                    return reset();
                const QString path = "/Sessions/" + QString::number(number);
                if (session != path) {
                    reset();
                    session = path;
                    busy = true;
                }
                request<int>(QDBusMessage::createMethodCall(service, session, "org.kde.konsole.Session",
                        "processId"), [this](int shell) {
                    request<int>(QDBusMessage::createMethodCall(service, session, "org.kde.konsole.Session",
                            "foregroundProcessId"), [this, shell](int job) {
                        busy = false;
                        if (progress < -2)
                            return;
                        if (job <= 0 || shell <= 0 || shell == job) {
                            if (shell == job && progress == -2)
                                attention();
                            return resetJob();
                        }
                        if (foreground != job) {
                            resetJob();
                            foreground = job;
                            running.start();
                        } else if (running.hasExpired(2300)) {
                            set(-2);
                        }
                    });
                });
            });
        });
    }
    void resetJob()
    {
        running.invalidate();
        foreground = 0;
        set(-1);
    }
public Q_SLOTS:
    void result(const QString &source, const QString &path, int status)
    {
        if (session.isEmpty() || source != service || session != path)
            return;
        if (progress == -2)
            attention();
        foreground = 0;
        set(status == 0 ? -3 : -4);
        clearResult.start(1500);
    }
Q_SIGNALS:
    void changed();
};
}

struct BeNextTelemetry::State {
    std::shared_ptr<PlaybackMonitor> monitor;
    QList<BeNext::Stream> streams;
    Terminal *terminal = nullptr;
};

BeNextTelemetry::BeNextTelemetry(KDecoration3::DecoratedWindow *window, QObject *parent)
    : QObject(parent), d(new State)
{
    // In KWin the decoration's parent is the managed window. The preview
    // bridge and other hosts need not expose the optional metadata properties.
    auto *client = parent ? parent->parent() : nullptr;
    if (!client || qEnvironmentVariableIsEmpty("DBUS_SESSION_BUS_ADDRESS"))
        return;
    const int pid = client->property("pid").toInt();
    QSet<QString> apps;
    auto names = window ? window->windowClass().split(' ', Qt::SkipEmptyParts) : QStringList{};
    names.append(client->property("desktopFileName").toString());
    for (const auto &name : names)
        apps.insert(BeNext::applicationKey(name));
    apps.remove(QString());
    if (pid <= 0 && apps.isEmpty())
        return;

    d->monitor = sharedMonitor();
    auto refresh = [this, apps, pid] {
        auto streams = BeNext::playback(d->monitor->inputs, pid, apps);
        if (streams != d->streams) {
            d->streams = streams;
            Q_EMIT changed();
        }
    };
    connect(d->monitor.get(), &PlaybackMonitor::refreshed, this, refresh);
    refresh();
    if (pid > 0 && apps.contains("konsole")) {
        d->terminal = new Terminal(pid, client, this);
        d->terminal->quiet = focusMode();
        connect(d->terminal, &Terminal::changed, this, &BeNextTelemetry::changed);
    }
    connect(d->monitor.get(), &PlaybackMonitor::focusChanged, this, [this] {
        if (d->terminal)
            d->terminal->quiet = focusMode();
        Q_EMIT changed();
    });
}

BeNextTelemetry::~BeNextTelemetry()
{
    if (d->monitor)
        d->monitor->disconnect(this);
    delete d;
}
bool BeNextTelemetry::focusMode() const { return d->monitor && d->monitor->focus; }
bool BeNextTelemetry::audio() const { return !focusMode() && !d->streams.isEmpty(); }
bool BeNextTelemetry::muted() const
{
    return audio() && std::all_of(d->streams.cbegin(), d->streams.cend(), [](auto s) { return s.muted; });
}
void BeNextTelemetry::toggleMute()
{
    const bool target = !muted();
    for (const auto &stream : std::as_const(d->streams))
        d->monitor->mute(stream.index, target);
}
int BeNextTelemetry::progress() const { return d->terminal && !focusMode() ? d->terminal->progress : -1; }

#include "telemetry.moc"
