#include "frame.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationSettings>
#include <KDecoration3/DecorationShadow>
#include <KPluginFactory>
#include <QPainter>
#include <QSettings>
#include <QStandardPaths>

namespace Beryllium {
using KDecoration3::DecoratedWindow;
using KDecoration3::DecorationButton;
using KDecoration3::DecorationButtonType;
using KDecoration3::DecorationSettings;
using KDecoration3::DecorationShadow;

static Style styleFor(const DecoratedWindow *window)
{
    return {window->isActive(), window->palette().color(QPalette::Window).lightness() < 128, window->isMaximized()};
}

class Button final : public DecorationButton
{
public:
    Button(DecorationButtonType type, KDecoration3::Decoration *owner)
        : DecorationButton(type, owner, owner)
    {
        auto repaint = [this] { update(); };
        connect(this, &DecorationButton::hoveredChanged, this, repaint);
        connect(this, &DecorationButton::pressedChanged, this, repaint);
    }

    void paint(QPainter *painter, const QRectF &area) override
    {
        if (isVisible() && geometry().intersects(area)) {
            paintButton(*painter, geometry(), type() == DecorationButtonType::Close,
                        styleFor(decoration()->window()), {isHovered(), isPressed()});
        }
    }
};

class Decoration final : public KDecoration3::Decoration
{
    Q_OBJECT
public:
    explicit Decoration(QObject *parent, const QVariantList &args)
        : KDecoration3::Decoration(parent, args)
    {
    }

    bool init() override
    {
        auto *w = window();
        auto *s = settings().get();
        if (!w || !s)
            return false;
        m_close = new Button(DecorationButtonType::Close, this);
        m_zoom = new Button(DecorationButtonType::Maximize, this);
        connect(s, &DecorationSettings::reconfigured, this, &Decoration::configure);
        connect(s, &DecorationSettings::fontChanged, this, &Decoration::syncBorders);
        connect(s, &DecorationSettings::alphaChannelSupportedChanged, this, &Decoration::syncBorders);
        connect(w, &DecoratedWindow::maximizedHorizontallyChanged, this, &Decoration::syncBorders);
        connect(w, &DecoratedWindow::maximizedVerticallyChanged, this, &Decoration::syncBorders);
        connect(w, &DecoratedWindow::maximizedChanged, this, &Decoration::syncBorders);
        connect(w, &DecoratedWindow::nextScaleChanged, this, &Decoration::syncBorders);
        connect(w, &DecoratedWindow::resizeableChanged, this, &Decoration::syncBorders);
        connect(this, &Decoration::bordersChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::closeableChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::maximizeableChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::widthChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::captionChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::activeChanged, this, &Decoration::relayout);
        connect(w, &DecoratedWindow::paletteChanged, this, [this] { update(); });
        configure();
        return true;
    }

    void paint(QPainter *p, const QRectF &area) override
    {
        p->save();
        p->setClipRect(area, Qt::IntersectClip);
        paintFrame(*p, size(), borders(), m_layout, styleFor(window()));
        m_close->paint(p, area);
        m_zoom->paint(p, area);
        p->restore();
    }

private:
    void configure()
    {
        QSettings prefs(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation)
                            + QStringLiteral("/berylliumrc"), QSettings::IniFormat);
        m_limit = qBound(160, prefs.value(QStringLiteral("Decoration/MaxTabWidth"), 460).toInt(), 1200);
        syncBorders();
    }

    void syncBorders()
    {
        const auto *w = window();
        const bool horizontal = w->isMaximizedHorizontally();
        const bool vertical = w->isMaximizedVertically();
        setOpaque(false);
        setBorders(frameMargins(settings()->font(), w->nextScale(), horizontal, vertical));
        const int x = !horizontal && w->isResizeable() ? 5 : 0;
        const int y = !vertical && w->isResizeable() ? 5 : 0;
        setResizeOnlyBorders(QMarginsF(x, y, x, y));
        relayout();
    }

    void relayout()
    {
        // KWin commits margins asynchronously. Only use the current margins here.
        const auto *w = window();
        const bool alpha = settings()->isAlphaChannelSupported();
        m_layout = layout(size(), borders(), settings()->font(), w->caption(), w->isCloseable(),
                          w->isMaximizeable(), w->isMaximized(), alpha, m_limit);
        for (auto *button : {m_close, m_zoom}) {
            const QRectF box = button == m_close ? m_layout.close : m_layout.zoom;
            button->setVisible(!box.isEmpty());
            button->setGeometry(box);
        }
        setTitleBar(m_layout.tab);
        updateShadow(alpha);
        update();
    }

    void updateShadow(bool alpha)
    {
        if (!alpha || window()->isMaximized() || m_layout.tab.isEmpty()) {
            setShadow({});
            return;
        }
        const int title = qRound(m_layout.tab.height());
        const bool active = window()->isActive();
        // Reuse a nine-patch for the common font size in each focus state.
        static std::weak_ptr<DecorationShadow> cache[2];
        auto shadow = cache[active].lock();
        if (!shadow || shadow->innerShadowRect().y() != title + shadowMargin) {
            shadow = std::make_shared<DecorationShadow>();
            shadow->setShadow(shadowTexture(title, active));
            shadow->setInnerShadowRect(QRectF(shadowMargin, title + shadowMargin, 1, 1));
            shadow->setPadding(QMarginsF(shadowMargin, shadowMargin, shadowMargin, shadowMargin));
            cache[active] = shadow;
        }
        setShadow(shadow);
    }

    Button *m_close = nullptr;
    Button *m_zoom = nullptr;
    Layout m_layout;
    int m_limit = 460;
};
} // namespace Beryllium

K_PLUGIN_FACTORY_WITH_JSON(BerylliumFactory, "beryllium.json", registerPlugin<Beryllium::Decoration>();)
#include "plugin.moc"
