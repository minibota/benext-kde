// Only this test uses KDecoration3's private compositor API.
#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationSettings>
#include <KDecoration3/Private/DecoratedWindowPrivate>
#include <KDecoration3/Private/DecorationBridge>
#include <KDecoration3/Private/DecorationSettingsPrivate>
#include <KPluginFactory>
#include <KPluginMetaData>
#include <QEventLoop>
#include <QGuiApplication>
#include <QHoverEvent>
#include <QMouseEvent>
#include <QPainter>
#include <QTimer>

using namespace KDecoration3;

namespace {
class Window final : public DecoratedWindowPrivate
{
public:
    Window(DecoratedWindow *window, Decoration *deco) : DecoratedWindowPrivate(window, deco) {}

    bool active = true;
    bool maximized = false;
    qreal clientWidth = 800;
    int closeRequests = 0;
    int maximizeRequests = 0;
    QPalette colors;

    bool isActive() const override { return active; }
    QString caption() const override { return QStringLiteral("Home — Dolphin"); }
    QPalette palette() const override { return colors; }
    qreal width() const override { return clientWidth; }
    qreal height() const override { return 400; }
    QSizeF size() const override { return {width(), height()}; }
    qreal scale() const override { return 1; }
    qreal nextScale() const override { return scale(); }
    bool isMaximized() const override { return maximized; }
    bool isMaximizedHorizontally() const override { return maximized; }
    bool isMaximizedVertically() const override { return maximized; }
    void requestClose() override { ++closeRequests; }
    void requestToggleMaximization(Qt::MouseButtons) override { ++maximizeRequests; }

    bool isCloseable() const override { return true; }
    bool isMaximizeable() const override { return true; }
    bool isMinimizeable() const override { return true; }
    bool isMoveable() const override { return true; }
    bool isResizeable() const override { return true; }
    bool isOnAllDesktops() const override { return false; }
    bool isShaded() const override { return false; }
    bool isKeepAbove() const override { return false; }
    bool isKeepBelow() const override { return false; }
    bool providesContextHelp() const override { return false; }
    bool isModal() const override { return false; }
    bool isShadeable() const override { return false; }
    bool hasApplicationMenu() const override { return false; }
    bool isApplicationMenuActive() const override { return false; }
    QIcon icon() const override { return {}; }
    Qt::Edges adjacentScreenEdges() const override { return {}; }
    QString windowClass() const override { return {}; }
    void requestShowToolTip(const QString &) override {}
    void requestHideToolTip() override {}
    void requestMinimize() override {}
    void requestContextHelp() override {}
    void requestToggleOnAllDesktops() override {}
    void requestToggleShade() override {}
    void requestToggleKeepAbove() override {}
    void requestToggleKeepBelow() override {}
    void requestShowWindowMenu(const QRect &) override {}
    void showApplicationMenu(int) override {}
    void requestShowApplicationMenu(const QRect &, int) override {}
};

class Settings final : public DecorationSettingsPrivate
{
public:
    explicit Settings(DecorationSettings *parent) : DecorationSettingsPrivate(parent) {}
    bool isOnAllDesktopsAvailable() const override { return true; }
    bool isAlphaChannelSupported() const override { return true; }
    bool isCloseOnDoubleClickOnMenu() const override { return false; }
    QList<DecorationButtonType> decorationButtonsLeft() const override { return {DecorationButtonType::Close}; }
    QList<DecorationButtonType> decorationButtonsRight() const override { return {DecorationButtonType::Maximize}; }
    BorderSize borderSize() const override { return BorderSize::Normal; }
};

class Bridge final : public DecorationBridge
{
public:
    Window *client = nullptr;
    std::unique_ptr<DecoratedWindowPrivate> createClient(DecoratedWindow *window, Decoration *deco) override
    {
        auto result = std::make_unique<Window>(window, deco);
        client = result.get();
        return result;
    }
    std::unique_ptr<DecorationSettingsPrivate> settings(DecorationSettings *parent) override
    {
        return std::make_unique<Settings>(parent);
    }
};

QImage render(Decoration &deco)
{
    QImage image(deco.size().toSize(), QImage::Format_ARGB32_Premultiplied);
    image.fill(Qt::transparent);
    QPainter painter(&image);
    deco.paint(&painter, deco.rect());
    painter.end();
    return image;
}

void shiftDrag(Decoration &deco, qreal distance)
{
    const QPointF start = deco.titleBar().center();
    const QPointF end = start + QPointF(distance, 0);
    QMouseEvent press(QEvent::MouseButtonPress, start, start, Qt::LeftButton, Qt::LeftButton, Qt::ShiftModifier);
    press.ignore();
    QCoreApplication::sendEvent(&deco, &press);
    if (!press.isAccepted())
        qFatal("Shift drag would move the entire window");
    // KWin sends hover events without modifiers after a modified press.
    QHoverEvent move(QEvent::HoverMove, end, end, start);
    QCoreApplication::sendEvent(&deco, &move);
    QMouseEvent release(QEvent::MouseButtonRelease, end, end, Qt::LeftButton, Qt::NoButton, Qt::ShiftModifier);
    QCoreApplication::sendEvent(&deco, &release);
}

void click(Decoration &deco, DecorationButtonType type)
{
    for (auto *button : deco.findChildren<DecorationButton *>()) {
        if (button->type() != type || !button->isVisible())
            continue;
        const QPointF pos = button->geometry().center();
        QHoverEvent hover(QEvent::HoverMove, pos, pos, QPointF(-1, -1));
        QMouseEvent press(QEvent::MouseButtonPress, pos, pos, Qt::LeftButton, Qt::LeftButton, Qt::NoModifier);
        QMouseEvent release(QEvent::MouseButtonRelease, pos, pos, Qt::LeftButton, Qt::NoButton, Qt::NoModifier);
        QCoreApplication::sendEvent(&deco, &hover);
        QCoreApplication::sendEvent(&deco, &press);
        QCoreApplication::sendEvent(&deco, &release);
        QCoreApplication::processEvents();
        return;
    }
    qFatal("Expected a visible decoration button");
}
} // namespace

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 2)
        qFatal("Expected the absolute path of the decoration module");
    const KPluginMetaData metadata(QString::fromLocal8Bit(argv[1]));
    if (!metadata.isValid() || metadata.pluginId() != QStringLiteral("org.minibota.beryllium"))
        qFatal("Unexpected decoration metadata");

    Bridge bridge;
    QVariantMap args{{QStringLiteral("bridge"), QVariant::fromValue<DecorationBridge *>(&bridge)}};
    auto result = KPluginFactory::instantiatePlugin<Decoration>(metadata, nullptr, {args});
    if (!result)
        qFatal("Cannot instantiate decoration: %s", qPrintable(result.errorText));
    std::unique_ptr<Decoration> deco(result.plugin);
    deco->setSettings(std::make_shared<DecorationSettings>(&bridge));
    deco->create();
    if (!deco->init())
        qFatal("Decoration initialization failed");
    deco->apply(deco->nextState()->clone());

    const QImage active = render(*deco);
    const int mid = qRound(deco->borderTop() / 2);
    const int right = active.width() - 70;
    if (mid < 5 || active.pixelColor(right, mid).alpha() != 0)
        qFatal("Restored window must have a short tab with transparent space to its right");
    int yellow = 0;
    for (int x = 0; x < active.width(); ++x) {
        const QColor c = active.pixelColor(x, mid);
        if (c.red() > 200 && c.green() > 145 && c.blue() < 130)
            ++yellow;
    }
    if (yellow < 30)
        qFatal("Active tab is missing its yellow highlight");

    Window &window = *bridge.client;
    window.active = false;
    Q_EMIT deco->window()->activeChanged(false);
    QEventLoop settle;
    QTimer::singleShot(160, &settle, &QEventLoop::quit);
    settle.exec();
    window.colors.setColor(QPalette::Window, Qt::white);
    Q_EMIT deco->window()->paletteChanged(window.colors);
    const QImage light = render(*deco);
    window.colors.setColor(QPalette::Window, Qt::black);
    Q_EMIT deco->window()->paletteChanged(window.colors);
    if (active == light || light == render(*deco))
        qFatal("Focus and palette changes must affect the title tab");

    window.active = true;
    Q_EMIT deco->window()->activeChanged(true);
    const auto normalHeight = deco->borderTop();
    const auto tab = deco->titleBar();
    shiftDrag(*deco, (deco->size().width() - tab.width()) / 2 + 3);
    if (qAbs(deco->titleBar().center().x() - deco->size().width() / 2) > 0.6
        || render(*deco).pixelColor(20, mid).alpha())
        qFatal("Middle detent or clearing old tab position failed");
    window.clientWidth = 923;
    Q_EMIT deco->window()->widthChanged(window.clientWidth);
    if (qAbs(deco->titleBar().center().x() - deco->size().width() / 2) > 0.6)
        qFatal("Resize lost relative tab position");
    shiftDrag(*deco, (deco->size().width() - tab.width()) / 2 - 2);
    if (deco->titleBar().right() != deco->size().width())
        qFatal("Right detent failed");
    click(*deco, DecorationButtonType::Maximize);
    window.maximized = true;
    Q_EMIT deco->window()->maximizedHorizontallyChanged(true);
    Q_EMIT deco->window()->maximizedVerticallyChanged(true);
    Q_EMIT deco->window()->maximizedChanged(true);
    deco->apply(deco->nextState()->clone());
    if (!render(*deco).pixelColor(10, mid).alpha() || deco->titleBar().width() != deco->size().width()
        || deco->borderTop() >= normalHeight || deco->borderBottom() || deco->borderLeft() || deco->borderRight())
        qFatal("Maximized window must have compact margins and a full-width title bar");
    window.maximized = false;
    Q_EMIT deco->window()->maximizedChanged(false);
    deco->apply(deco->nextState()->clone());
    if (deco->titleBar().right() != deco->size().width())
        qFatal("Restore lost relative tab position");
    shiftDrag(*deco, 0);
    shiftDrag(*deco, 0);
    if (deco->titleBar() != tab)
        qFatal("Shift double click failed to reset the tab");
    click(*deco, DecorationButtonType::Close);
    if (window.maximizeRequests != 1 || window.closeRequests != 1)
        qFatal("Each button should dispatch its respective request once");
}
