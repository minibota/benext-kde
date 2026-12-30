#include "frame.h"

#include <QGuiApplication>
#include <QPainter>

using namespace Beryllium;

namespace {
QFont sampleFont()
{
    QFont f(QStringLiteral("Noto Sans"));
    f.setPixelSize(15);
    return f;
}

void checkLayout()
{
    const auto font = sampleFont();
    const QString title = QStringLiteral("Settings — ") + QString(600, QChar('x')) + QStringLiteral(" — Dolphin");
    for (qreal scale : {1., 1.25, 1.50, 1.75, 2.}) {
        for (bool full : {false, true}) {
            const auto m = frameMargins(font, scale, full, full);
            if (!qFuzzyCompare(m.top() * scale, qreal(qRound(m.top() * scale))))
                qFatal("Top margin is not pixel aligned");
            for (int w : {16, 44, 75, 175, 400, 900, 2000}) {
                const QSizeF size(w, 200);
                const auto l = layout(size, m, font, title, true, true, full, true, 360);
                if (l.tab.width() > w || (!full && l.tab.width() > 360) || (full && l.tab.width() != w))
                    qFatal("Bad tab width");
                if (!l.tab.contains(l.close) || l.close.intersects(l.zoom) ||
                    (!l.zoom.isEmpty() && !l.tab.contains(l.zoom)))
                    qFatal("Overlapping or unreachable controls");
                if (w >= 175 && (l.caption.isEmpty() || l.caption == title))
                    qFatal("Long title must be elided");
                for (qreal position : {-1., 0.5, 1., 2.}) {
                    const auto shifted = layout(size, m, font, title, true, true, full, true, 360, position, true);
                    if (shifted.tab.left() < 0 || shifted.tab.right() > w ||
                        (full && shifted.tab.left() != 0) || !shifted.tab.contains(shifted.close) ||
                        (!shifted.audio.isEmpty() && !shifted.tab.contains(shifted.audio)) ||
                        (w >= 175 && shifted.audio.isEmpty()) ||
                        shifted.audio.intersects(shifted.close) || shifted.audio.intersects(shifted.zoom) ||
                        shifted.audio.intersects(shifted.label))
                        qFatal("Displaced or overlapping audio control at scale %g, width %d, position %g",
                               scale, w, position);
                }
                QImage out(qRound(w * scale), qRound(size.height() * scale), QImage::Format_ARGB32_Premultiplied);
                out.setDevicePixelRatio(scale);
                out.fill(Qt::magenta);
                QPainter p(&out);
                paintFrame(p, size, m, l, {true, false, full});
                p.end();
                if (out.pixelColor(out.width()/2, out.height()/2) != QColor(Qt::magenta))
                    qFatal("Client area overwritten");
                if (!full && w > 400 && out.pixelColor(out.width()-30, 12).alpha() != 0)
                    qFatal("Stale tail after title change");
            }
        }
    }
}

void checkTelemetry()
{
    const QRectF tab(50, 0, 102, 30);
    auto render = [tab](int progress, qreal phase) {
        QImage strip(200, 36, QImage::Format_ARGB32_Premultiplied);
        strip.fill(Qt::transparent);
        QPainter p(&strip);
        paintProgress(p, tab, progress, phase);
        p.end();
        return strip;
    };
    const auto loop = render(-2, 0.875);
    if (loop.pixelColor(52, 29) != loop.pixelColor(148, 29) || loop.pixelColor(52, 29) == loop.pixelColor(100, 29)
        || loop == render(-2, 0.25) || loop.pixelColor(49, 29).alpha() || loop.pixelColor(152, 29).alpha()
        || loop.pixelColor(60, 27).alpha() || loop.pixelColor(60, 30).alpha())
        qFatal("Indeterminate progress must wrap inside a 2 px strip");
    const auto half = render(50, 0);
    if (half.pixelColor(100, 29).blue() <= half.pixelColor(101, 29).blue()
        || render(-1, 0).pixelColor(100, 29).alpha() || render(-3, 0) == render(-4, 0))
        qFatal("Progress thresholds or completion colors are incorrect");
    auto speaker = [](bool muted, bool pressed) {
        QImage button(30, 30, QImage::Format_ARGB32_Premultiplied);
        button.fill(Qt::transparent);
        QPainter p(&button);
        paintAudio(p, button.rect(), muted, {}, {false, pressed});
        p.end();
        return button;
    };
    if (speaker(true, false) == speaker(false, false) || speaker(true, true) == speaker(true, false))
        qFatal("Speaker states are indistinguishable");
}

void sample(QPainter &desktop, QPoint offset, bool active, bool dark, const QString &caption)
{
    // KWin composites a separate transparent surface for each decoration.
    QImage layer(924, 188, QImage::Format_ARGB32_Premultiplied);
    layer.setDevicePixelRatio(2);
    layer.fill(Qt::transparent);
    QPainter p(&layer);
    const auto font = sampleFont();
    const QSizeF size(462, 94);
    const auto m = frameMargins(font, 2, false, false);
    const auto l = layout(size, m, font, caption, true, active, false, true, 360);
    const Style style{active, dark, false};
    const QRectF client = QRectF(QPointF(), size).marginsRemoved(m);
    p.fillRect(client, dark ? QColor(39,44,52) : QColor(236,238,242));
    paintFrame(p, size, m, l, style);
    paintButton(p, l.close, true, style, {});
    paintButton(p, l.zoom, false, style, {});
    p.setFont(font);
    p.setPen(dark ? QColor(232,237,243) : QColor(39,44,52));
    p.drawText(client.adjusted(20,0,-12,0), Qt::AlignVCenter,
               active ? QStringLiteral("‹    ›    ↑      |      Home   /   Projects") : QStringLiteral("General      View      Navigation      Trash"));
    p.end();
    desktop.drawImage(offset, layer);
}
}

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    checkLayout();
    checkTelemetry();
    if (argc != 2)
        return 0;
    QImage preview(2048, 552, QImage::Format_ARGB32_Premultiplied);
    preview.setDevicePixelRatio(2);
    QPainter p(&preview);
    for (int i = 0; i < 2; ++i) {
        const int x = 512 * i;
        QLinearGradient bg(x, 0, x + 400, 276);
        bg.setColorAt(0, i ? QColor(6, 21, 49) : QColor(35, 101, 174));
        bg.setColorAt(1, i ? QColor(19, 47, 92) : QColor(61, 143, 225));
        p.fillRect(QRect(x, 0, 512, 276), bg);
        sample(p, QPoint(x + 25, 30), true, i, QStringLiteral("Home — Dolphin"));
        sample(p, QPoint(x + 25, 152), false, i, QStringLiteral("Configure Dolphin"));
    }
    p.end();
    return preview.save(QString::fromLocal8Bit(argv[1])) ? 0 : 1;
}
