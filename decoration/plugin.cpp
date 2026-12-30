#include "frame.h"
#include "telemetry.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationSettings>
#include <KDecoration3/DecorationShadow>
#include <KPluginFactory>
#include <QElapsedTimer>
#include <QGuiApplication>
#include <QHoverEvent>
#include <QMouseEvent>
#include <QPainter>
#include <QSettings>
#include <QStandardPaths>
#include <QStyleHints>
#include <QTimer>
#include <QVariantAnimation>

namespace Beryllium {
using KDecoration3::DecoratedWindow;
using KDecoration3::DecorationButton;
using KDecoration3::DecorationButtonType;
using KDecoration3::DecorationSettings;
using KDecoration3::DecorationShadow;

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

    void paint(QPainter *painter, const QRectF &area) override;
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
        m_audio = new Button(DecorationButtonType::Custom, this);
        m_audio->setCheckable(true);
        m_telemetry = new BeNextTelemetry(w, this);
        connect(m_telemetry, &BeNextTelemetry::changed, this, &Decoration::syncTelemetry);
        connect(m_audio, &DecorationButton::clicked, m_telemetry, &BeNextTelemetry::toggleMute);
        connect(m_audio, &DecorationButton::hoveredChanged, this, [this](bool hovered) {
            if (hovered)
                requestShowToolTip(m_audio->isChecked() ? tr("Unmute application") : tr("Mute application"));
            else
                requestHideToolTip();
        });
        connect(m_audio, &DecorationButton::pressed, this, &Decoration::requestHideToolTip);
        connect(&m_tick, &QTimer::timeout, this, [this] {
            m_step = (m_step + 1) % 36;
            repaintProgress();
        });
        m_focus = w->isActive() ? 1 : 0;
        m_fade.setDuration(100);
        connect(&m_fade, &QVariantAnimation::valueChanged, this, [this](const QVariant &value) {
            m_focus = value.toReal();
            update();
        });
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
        connect(w, &DecoratedWindow::activeChanged, this, &Decoration::syncFocus);
        connect(w, &DecoratedWindow::adjacentScreenEdgesChanged, this, [this] { update(); });
        connect(w, &DecoratedWindow::paletteChanged, this, [this] { update(); });
        configure();
        return true;
    }

    Style style() const
    {
        const auto *w = window();
        return {w->isActive(), w->palette().color(QPalette::Window).lightness() < 128, w->isMaximized(),
                m_focus, w->adjacentScreenEdges()};
    }

    void paint(QPainter *p, const QRectF &area) override
    {
        p->save();
        p->setClipRect(area, Qt::IntersectClip);
        paintFrame(*p, size(), borders(), m_layout, style());
        m_close->paint(p, area);
        m_zoom->paint(p, area);
        m_audio->paint(p, area);
        paintProgress(*p, m_layout.tab, m_progress, m_motion ? m_step / 36.0 : -1.0);
        p->restore();
    }

protected:
    void mousePressEvent(QMouseEvent *e) override
    {
        const auto pos = e->position();
        // Leave ordinary title drags, double clicks and every button to KWin.
        if (e->button() != Qt::LeftButton || e->modifiers() != Qt::ShiftModifier ||
            m_layout.tab.width() >= size().width() || !m_layout.tab.contains(pos) ||
            m_layout.close.contains(pos) || m_layout.zoom.contains(pos) || m_layout.audio.contains(pos)) {
            m_click.invalidate();
            KDecoration3::Decoration::mousePressEvent(e);
            return;
        }
        e->accept();
        // KWin sends two presses, not a MouseButtonDblClick event.
        const auto *hints = QGuiApplication::styleHints();
        if (m_click.isValid() && m_click.elapsed() <= hints->mouseDoubleClickInterval()
            && (pos - m_press).manhattanLength() <= hints->mouseDoubleClickDistance()) {
            m_click.invalidate();
            m_position = 0;
            relayout();
            return;
        }
        m_click.invalidate();
        m_press = pos;
        m_grab = pos.x() - m_layout.tab.x();
        m_sliding = true;
        m_moved = false;
    }

    void hoverMoveEvent(QHoverEvent *e) override
    {
        // This is the path KWin uses even while a mouse button is down.
        if (m_sliding)
            slide(e->position());
        KDecoration3::Decoration::hoverMoveEvent(e);
    }

    void mouseMoveEvent(QMouseEvent *e) override
    {
        if (m_sliding)
            slide(e->position());
        else
            KDecoration3::Decoration::mouseMoveEvent(e);
    }

    void hoverLeaveEvent(QHoverEvent *e) override
    {
        m_sliding = false;
        KDecoration3::Decoration::hoverLeaveEvent(e);
    }

    void mouseReleaseEvent(QMouseEvent *e) override
    {
        if (m_sliding && e->button() == Qt::LeftButton) {
            slide(e->position());
            m_sliding = false;
            if (!m_moved)
                m_click.start();
            e->accept();
            return;
        }
        KDecoration3::Decoration::mouseReleaseEvent(e);
    }

private:
    void slide(const QPointF &pos)
    {
        const qreal travel = size().width() - m_layout.tab.width();
        if (travel <= 0 || (!m_moved && qAbs(pos.x() - m_press.x()) < 2))
            return;
        m_moved = true;
        qreal x = qBound(0.0, pos.x() - m_grab, travel);
        for (qreal stop : {0.0, travel / 2, travel}) {
            if (qAbs(stop - x) <= qMin(6.0, travel / 10))
                x = stop;
        }
        if (m_position != x / travel) {
            m_position = x / travel;
            relayout();
        }
    }

    void configure()
    {
        QSettings prefs(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation)
                            + QStringLiteral("/berylliumrc"), QSettings::IniFormat);
        m_limit = qBound(160, prefs.value(QStringLiteral("Decoration/MaxTabWidth"), 460).toInt(), 1200);
        const QSettings kde(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation)
                            + QStringLiteral("/kdeglobals"), QSettings::IniFormat);
        m_motion = kde.value(QStringLiteral("KDE/AnimationDurationFactor"), 1).toDouble() > 0;
        if (!m_motion) {
            m_fade.stop();
            m_focus = window()->isActive() ? 1 : 0;
        }
        syncTelemetry();
        syncBorders();
    }

    void syncFocus(bool active)
    {
        m_fade.stop();
        const qreal target = active ? 1 : 0;
        if (m_motion && !m_telemetry->focusMode() && m_focus != target) {
            const auto start = m_focus;
            m_fade.setStartValue(start);
            m_fade.setEndValue(target);
            m_fade.start();
        } else {
            m_focus = target;
        }
        updateShadow(settings()->isAlphaChannelSupported());
        update();
    }

    void repaintProgress()
    {
        const auto &tab = m_layout.tab;
        update(QRectF(tab.x(), tab.bottom() - 3, tab.width(), 4));
    }

    void syncTelemetry()
    {
        m_progress = m_telemetry->progress();
        if (m_progress == -2 && m_motion) {
            if (!m_tick.isActive())
                m_tick.start(33);
        } else {
            m_tick.stop();
            m_step = 0;
        }
        m_audio->setChecked(m_telemetry->muted());
        if (m_hasAudio != m_telemetry->audio()) {
            m_hasAudio = m_telemetry->audio();
            relayout();
        } else {
            m_audio->update();
            repaintProgress();
        }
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
                          w->isMaximizeable(), w->isMaximized(), alpha, m_limit, m_position, m_hasAudio);
        const auto place = [](Button *button, const QRectF &box) {
            button->setVisible(!box.isEmpty());
            button->setGeometry(box);
        };
        place(m_close, m_layout.close);
        place(m_zoom, m_layout.zoom);
        place(m_audio, m_layout.audio);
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
    Button *m_audio = nullptr;
    BeNextTelemetry *m_telemetry = nullptr;
    QTimer m_tick;
    int m_progress = -1;
    int m_step = 0;
    bool m_hasAudio = false;
    bool m_motion = true;
    QVariantAnimation m_fade;
    qreal m_focus = 1;
    QElapsedTimer m_click;
    QPointF m_press;
    qreal m_grab = 0;
    qreal m_position = 0;
    bool m_sliding = false;
    bool m_moved = false;
    Layout m_layout;
    int m_limit = 460;
};

void Button::paint(QPainter *painter, const QRectF &area)
{
    if (!isVisible() || !geometry().intersects(area))
        return;
    const auto style = static_cast<Decoration *>(decoration())->style();
    const ButtonState state{isHovered(), isPressed()};
    if (type() == DecorationButtonType::Custom)
        paintAudio(*painter, geometry(), isChecked(), style, state);
    else
        paintButton(*painter, geometry(), type() == DecorationButtonType::Close, style, state);
}
} // namespace Beryllium

K_PLUGIN_FACTORY_WITH_JSON(BerylliumFactory, "beryllium.json", registerPlugin<Beryllium::Decoration>();)
#include "plugin.moc"
