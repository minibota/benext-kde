// SPDX-License-Identifier: GPL-3.0-or-later
// Runs on a private session bus, with synthetic application and stream IDs.
#include "streams.h"
#include "telemetry.h"
#include <QCoreApplication>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QElapsedTimer>
#include <QThread>
#include <QProcess>

class Session final : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.kde.konsole.Session")
public:
    bool running = true;
public Q_SLOTS:
    int processId() { return 11; }
    int foregroundProcessId() { return running ? 12 : 11; }
};
class Window final : public QObject
{
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.kde.konsole.Window")
    Q_PROPERTY(bool demandsAttention MEMBER pending)
public:
    bool pending = false;
public Q_SLOTS:
    int currentSession() { return 7; }
};

static void expect(auto condition, const char *description, int timeout = 1000)
{
    QElapsedTimer clock;
    clock.start();
    while (!condition()) {
        QCoreApplication::processEvents();
        if (clock.hasExpired(timeout))
            qFatal("Failed: %s", description);
        QThread::msleep(5);
    }
}

static void verifyPlayback()
{
    // Two generic players, independent of any MPRIS implementation.
    QProcess first, second;
    auto play = [](QProcess &player, const QString &name) {
        player.start("pacat", {"--playback", "--raw", "--client-name=" + name, "/dev/zero"});
        if (!player.waitForStarted(2000))
            qFatal("Could not start silent test player");
    };
    QObject appA, appB, windowA(&appA), windowB(&appB);
    play(first, "BeNextTestA");
    play(second, "BeNextTestB");
    appA.setProperty("pid", int(first.processId()));
    appB.setProperty("pid", int(second.processId()));
    BeNextTelemetry a(nullptr, &windowA), b(nullptr, &windowB);
    expect([&] { return a.audio() && b.audio(); }, "detect independent streams", 5000);
    a.toggleMute();
    expect([&] { return a.muted() && !b.muted(); }, "mute one stream", 3500);
    a.toggleMute();
    expect([&] { return !a.muted() && !b.muted(); }, "unmute one stream", 3500);
    first.kill();
    expect([&] { return !a.audio() && b.audio(); }, "remove a finished stream", 3500);
    second.kill();
    expect([&] { return !b.audio(); }, "hide the last speaker", 3500);
    qInfo("Verified playback, mute, unmute and removal with two independent streams");
}

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    if (qEnvironmentVariable("BENEXT_PRIVATE_PLAYBACK") == "1") {
        if (!qEnvironmentVariable("PULSE_SERVER").startsWith("unix:/tmp/benext-audio."))
            qFatal("The playback test needs a disposable virtual server");
        verifyPlayback();
        return 0;
    }
    const QJsonArray inputs{
        QJsonObject{{"index", 5}, {"mute", true}, {"properties", QJsonObject{{"application.process.id", "100"}}}},
        QJsonObject{{"index", 6}, {"mute", false}, {"properties", QJsonObject{{"application.name", "Firefox"}}}},
        QJsonObject{{"index", 7}, {"mute", false}, {"corked", true}, {"properties", QJsonObject{{"application.name", "Firefox"}}}},
        QJsonObject{{"index", 8}, {"mute", false}, {"properties", QJsonObject{{"application.id", "org.kde.elisa"}}}}
    };
    if (BeNext::playback(inputs, 100, {"firefox"}) != QList<BeNext::Stream>{{5, true}}
        || BeNext::playback(inputs, 200, {"firefox"}) != QList<BeNext::Stream>{{6, false}}
        || BeNext::playback(inputs, 300, {"elisa"}) != QList<BeNext::Stream>{{8, false}}
        || !BeNext::playback(inputs, 0, {"fire"}).isEmpty())
        qFatal("Stream attribution failed");

    auto bus = QDBusConnection::sessionBus();
    Window managed;
    Session session;
    QObject decoration(&managed);
    const int pid = QCoreApplication::applicationPid();
    managed.setProperty("desktopFileName", "org.kde.konsole");
    managed.setProperty("pid", pid);
    if (!bus.registerService("org.kde.konsole-" + QString::number(pid))
        || !bus.registerObject("/Windows/1", &managed, QDBusConnection::ExportAllSlots)
        || !bus.registerObject("/Sessions/7", &session, QDBusConnection::ExportAllSlots))
        qFatal("D-Bus fixture failed");
    BeNextTelemetry telemetry(nullptr, &decoration);
    expect([&] { return telemetry.progress() == -2; }, "loop for a long job", 6500);
    auto toggle = [&] {
        auto call = QDBusMessage::createMethodCall(bus.baseService(), "/org/minibota/BeNext",
                                                   "org.minibota.BeNext", "toggleFocus");
        bus.send(call);
    };
    toggle();
    expect([&] { return telemetry.focusMode() && telemetry.progress() == -1; }, "hide activity");
    toggle();
    expect([&] { return !telemetry.focusMode() && telemetry.progress() == -2; }, "show activity");
    session.running = false;
    auto result = [&](int status) {
        bus.send(QDBusMessage::createSignal("/org/minibota/BeNext", "org.minibota.BeNext", "Result")
                 << bus.baseService() << QString("/Sessions/7") << status);
    };
    result(1);
    expect([&] { return telemetry.progress() == -4 && managed.pending; }, "failure and attention");
    result(0);
    expect([&] { return telemetry.progress() == -3; }, "success");
    expect([&] { return telemetry.progress() == -1; }, "clear result", 2200);
}
#include "activity.moc"
