#include "frame.h"

#include <QFontMetricsF>
#include <QLinearGradient>
#include <QPainter>
#include <QPainterPath>

#include <algorithm>
#include <cmath>

namespace Beryllium {
namespace {
QFont titleFont(QFont font)
{
    font.setWeight(QFont::DemiBold);
    return font;
}

QColor ink(const Style &s)
{
    return s.focus >= 0.36 || !s.dark ? QColor(20, 24, 30) : QColor(241, 244, 249);
}

QColor mix(const QColor &from, const QColor &to, qreal t)
{
    return QColor(qRound(std::lerp(from.red(), to.red(), t)),
                  qRound(std::lerp(from.green(), to.green(), t)),
                  qRound(std::lerp(from.blue(), to.blue(), t)));
}
}

QMarginsF frameMargins(const QFont &font, qreal scale, bool horizontal, bool vertical)
{
    scale = std::max(1.0, scale);
    // Keep the outside of the frame on the physical pixel grid.
    const qreal edge = std::round(2 * scale) / scale;
    const qreal height = std::max(29.0, QFontMetricsF(titleFont(font)).height() + 11)
        - (horizontal && vertical ? 3 : 0);
    const qreal side = horizontal ? 0 : edge;
    return {side, std::ceil(height * scale) / scale + edge, side, vertical ? 0 : edge};
}

Layout layout(const QSizeF &size, const QMarginsF &frame, const QFont &font, const QString &caption,
              bool close, bool zoom, bool maximized, bool alpha, qreal maxTabWidth, qreal position, bool audio)
{
    Layout l;
    if (frame.top() <= 0 || size.width() <= 0)
        return l;

    l.font = titleFont(font);
    const QFontMetricsF fm(l.font);
    const qreal h = frame.top() - std::min(2.0, frame.top());
    const qreal button = std::min(h, size.width());
    // On a very narrow window retain Close, then make room for the label.
    if (size.width() < button * (close ? 2 : 1) + 10)
        zoom = false;
    if (size.width() < button * (int(close) + int(zoom) + 1) + 32)
        audio = false;
    const qreal left = close ? button : 0;
    const qreal right = (int(zoom) + int(audio)) * button + (zoom && audio ? 1 : 0);
    const qreal pad = 10;
    const qreal natural = std::ceil(fm.horizontalAdvance(caption)) + left + right + 2 * pad;
    const qreal lower = std::max(138.0, left + right + 2 * pad + fm.horizontalAdvance(QStringLiteral("…")));
    const qreal limit = std::max(lower, std::min(maxTabWidth, size.width() * 0.72));
    const qreal w = maximized || !alpha ? size.width() : std::min(size.width(), std::clamp(natural, lower, limit));
    // Keep all hit targets attached to the tab, including after a resize.
    const qreal x = std::clamp(std::round(position * (size.width() - w)), 0.0, size.width() - w);
    l.tab = {x, 0, w, h};
    if (close)
        l.close = {x, 0, button, h};
    if (zoom)
        l.zoom = {x + w - button, 0, button, h};
    if (audio)
        l.audio = {x + w - right, 0, button, h};
    const qreal remaining = std::max(0.0, w - left - right - 2 * pad);
    l.label = {x + left + pad, 0, remaining, h};
    if (remaining > 0)
        l.caption = fm.elidedText(caption, Qt::ElideMiddle, remaining);
    return l;
}

void paintFrame(QPainter &p, const QSizeF &size, const QMarginsF &frame, const Layout &l, const Style &s)
{
    if (l.tab.isEmpty())
        return;
    p.save();
    const QRectF outer(QPointF(), size);
    const QRectF client = outer.marginsRemoved(frame);
    // Never paint over the application, even on a partial repaint.
    QPainterPath border;
    border.addRect(outer);
    if (!client.isEmpty())
        border.addRect(client);
    p.setClipPath(border, Qt::IntersectClip);
    p.setCompositionMode(QPainter::CompositionMode_Source);
    p.fillRect(outer, Qt::transparent);
    p.setCompositionMode(QPainter::CompositionMode_SourceOver);
    const QColor outline = s.dark ? mix({32, 37, 44}, {10, 14, 20}, s.focus)
                                  : mix({92, 99, 108}, {30, 37, 46}, s.focus);
    const QColor bevel = s.dark ? QColor(128, 138, 152) : QColor(226, 232, 241);
    const qreal top = l.tab.height();
    const QRectF body(0, top, size.width(), size.height() - top);
    p.fillRect(body, outline);
    p.fillRect(body.adjusted(1, 1, -1, -1), bevel);

    p.setRenderHint(QPainter::Antialiasing);
    const qreal radius = s.maximized || s.edges.testFlag(Qt::TopEdge) ? 0 : std::min(4.5, l.tab.width() / 2);
    const qreal leftRadius = l.tab.left() == 0 && s.edges.testFlag(Qt::LeftEdge) ? 0 : radius;
    const qreal rightRadius = l.tab.right() == size.width() && s.edges.testFlag(Qt::RightEdge) ? 0 : radius;
    const QRectF tab = l.tab.adjusted(0.5, 0.5, -0.5, 0);
    QPainterPath shape;
    shape.moveTo(tab.left(), tab.bottom());
    shape.lineTo(tab.left(), tab.top() + leftRadius);
    shape.quadTo(tab.topLeft(), tab.topLeft() + QPointF(leftRadius, 0));
    shape.lineTo(tab.right() - rightRadius, tab.top());
    shape.quadTo(tab.topRight(), tab.topRight() + QPointF(0, rightRadius));
    shape.lineTo(tab.bottomRight());
    shape.closeSubpath();
    QLinearGradient fill(0, 0, 0, top);
    const QColor topColor = s.dark ? QColor(65, 72, 84) : QColor(236, 239, 244);
    const QColor baseColor = s.dark ? QColor(52, 58, 68) : QColor(214, 219, 227);
    fill.setColorAt(0, mix(topColor, {255, 229, 105}, s.focus));
    fill.setColorAt(0.65, mix(mix(topColor, baseColor, 0.65), {255, 205, 54}, s.focus));
    fill.setColorAt(1, mix(baseColor, {249, 191, 23}, s.focus));
    p.setBrush(fill);
    p.setPen(QPen(outline, 1));
    p.drawPath(shape);
    p.setPen(ink(s));
    p.setFont(l.font);
    if (!l.caption.isEmpty())
        p.drawText(l.label, Qt::AlignCenter | Qt::TextSingleLine, l.caption);
    p.restore();
}

void paintButton(QPainter &p, const QRectF &bounds, bool close, const Style &s, ButtonState state)
{
    if (bounds.isEmpty())
        return;
    p.save();
    p.setClipRect(bounds, Qt::IntersectClip);
    p.setRenderHint(QPainter::Antialiasing);
    const auto side = std::min(bounds.width(), bounds.height()) * .48;
    QRectF box(0, 0, side, side);
    box.moveCenter(bounds.center() + QPointF(0, state.pressed ? 1 : 0));
    QColor stroke = ink(s);
    QColor fill = QColor(255, 255, 255, 30);
    if (state.pressed || state.hovered) {
        fill = close ? QColor(197, 49, 50) : QColor(21, 94, 186);
        if (state.pressed)
            fill = fill.darker(130);
        stroke = Qt::white;
    }
    p.setPen(QPen(stroke, 1.65, Qt::SolidLine, Qt::RoundCap));
    p.setBrush(fill);
    p.drawRoundedRect(box, 1.3, 1.3);
    if (close) {
        const qreal m = side * .29;
        const QRectF x = box.adjusted(m, m, -m, -m);
        p.drawLine(x.topLeft(), x.bottomRight());
        p.drawLine(x.bottomLeft(), x.topRight());
    } else if (s.maximized) {
        p.setBrush(Qt::NoBrush);
        p.drawRect(box.adjusted(3, 3, -3, -3));
    }
    p.restore();
}

void paintAudio(QPainter &p, const QRectF &bounds, bool muted, const Style &s, ButtonState state)
{
    if (bounds.isEmpty())
        return;
    p.save();
    p.setClipRect(bounds, Qt::IntersectClip);
    p.setRenderHint(QPainter::Antialiasing);
    p.translate(bounds.center() + QPointF(0, state.pressed ? 1 : 0));
    const auto scale = std::min(bounds.width(), bounds.height()) / 30;
    p.scale(scale, scale);
    const bool highlight = state.pressed || state.hovered;
    const QColor color = highlight ? Qt::white : ink(s);
    if (highlight) {
        p.setPen(Qt::NoPen);
        p.setBrush(state.pressed ? QColor(16, 69, 134) : QColor(21, 94, 186));
        p.drawRoundedRect(QRectF(-11, -11, 22, 22), 3, 3);
    }
    p.setPen(QPen(color, 1.8, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
    p.setBrush(Qt::NoBrush);
    p.drawPolygon(QPolygonF{{-8, -2.5}, {-5, -2.5}, {-1, -6}, {-1, 6}, {-5, 2.5}, {-8, 2.5}});
    if (muted) {
        p.drawLine(3, -2, 7, 2);
        p.drawLine(3, 2, 7, -2);
    } else {
        p.drawArc(QRectF(-4, -4, 8, 8), -45 * 16, 90 * 16);
        p.drawArc(QRectF(-8, -8, 16, 16), -45 * 16, 90 * 16);
    }
    p.restore();
}

void paintProgress(QPainter &p, const QRectF &tab, int progress, qreal phase)
{
    if (tab.width() <= 2 || tab.height() < 3 || progress == -1)
        return;
    const QRectF track(tab.x() + 1, tab.bottom() - 2, tab.width() - 2, 2);
    if (progress == -3 || progress == -4) {
        p.fillRect(track, progress == -3 ? QColor(23, 174, 89) : QColor(226, 51, 53));
        return;
    }
    p.save();
    p.setClipRect(track, Qt::IntersectClip);
    const QColor blue(24, 108, 222);
    if (progress == -2) {
        p.fillRect(track, blue);
        // Wrap the bright segment continuously. Negative phase requests reduced motion.
        if (phase >= 0) {
            QRectF segment = track.translated(phase * track.width(), 0);
            segment.setWidth(track.width() / 4);
            const QColor glint(148, 219, 255);
            p.fillRect(segment, glint);
            p.fillRect(segment.translated(-track.width(), 0), glint);
        }
    } else {
        p.fillRect(track, QColor(0, 0, 0, 54));
        p.fillRect(QRectF(track.topLeft(), QSizeF(track.width() * progress / 100, track.height())), blue);
    }
    p.restore();
}

QImage shadowTexture(int titleHeight, bool active)
{
    // Begin at the body, avoiding a phantom rectangle over the transparent title area.
    const int m = shadowMargin;
    QImage image(2 * m + 1, titleHeight + 2 * m + 1, QImage::Format_ARGB32_Premultiplied);
    for (int y = 0; y < image.height(); ++y) {
        for (int x = 0; x < image.width(); ++x) {
            const int dx = x - m;
            const int dy = y - titleHeight - m - 3;
            const double a = (active ? 66.0 : 39.0) * std::exp(-(dx * dx + dy * dy) / 54.0);
            image.setPixel(x, y, qRgba(0, 0, 0, qRound(a)));
        }
    }
    return image;
}
} // namespace Beryllium
