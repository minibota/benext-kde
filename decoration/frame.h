#pragma once

#include <QFont>
#include <QImage>
#include <QMarginsF>
#include <QRectF>

class QPainter;

namespace Beryllium {

struct Style {
    bool active = true;
    bool dark = false;
    bool maximized = false;
    qreal focus = active ? 1.0 : 0.0;
    Qt::Edges edges = {};
};

struct ButtonState {
    bool hovered = false;
    bool pressed = false;
};

struct Layout {
    QRectF tab;
    QRectF close;
    QRectF zoom;
    QRectF audio;
    QRectF label;
    QString caption;
    QFont font;
};

QMarginsF frameMargins(const QFont &font, qreal scale, bool horizontal, bool vertical);
Layout layout(const QSizeF &size, const QMarginsF &frame, const QFont &font, const QString &caption,
              bool close, bool zoom, bool maximized, bool alpha, qreal maxTabWidth,
              qreal position = 0, bool audio = false);
void paintFrame(QPainter &p, const QSizeF &size, const QMarginsF &frame, const Layout &l, const Style &style);
void paintButton(QPainter &p, const QRectF &bounds, bool close, const Style &style, ButtonState state);
void paintAudio(QPainter &p, const QRectF &bounds, bool muted, const Style &style, ButtonState state);
void paintProgress(QPainter &p, const QRectF &tab, int progress, qreal phase);
QImage shadowTexture(int titleHeight, bool active);
constexpr int shadowMargin = 14;

} // namespace Beryllium
