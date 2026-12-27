#include <KSvg/FrameSvg>
#include <QDir>
#include <QGuiApplication>
#include <QPainter>
#include <QPixmap>

// Exercise the same path Plasma uses instead of rendering the whole SVG atlas.
static QImage render(const QString &path, const QString &prefix, int margin, qreal scale)
{
    KSvg::FrameSvg frame;
    frame.setUsingRenderingCache(false);
    frame.setDevicePixelRatio(scale);
    frame.setImagePath(path);
    auto check = [&](bool ok, const QString &detail) {
        if (!ok)
            qFatal("%s [%s @ %.2f] %s", qPrintable(path), qPrintable(prefix), scale, qPrintable(detail));
    };
    check(frame.hasElementPrefix(prefix), "missing prefix");
    frame.setElementPrefix(prefix);
    frame.resizeFrame({148, 40});
    qreal left, top, right, bottom;
    frame.getMargins(left, top, right, bottom);
    check(left == margin && top == margin && right == margin && bottom == margin, "incorrect margin hints");

    const QString stem = prefix.isEmpty() ? QString() : prefix + "-";
    const auto origin = frame.elementRect(stem + "topleft").topLeft();
    for (QString y : {"top", "", "bottom"}) {
        for (QString x : {"left", "", "right"}) {
            const QString id = stem + (x.isEmpty() && y.isEmpty() ? "center" : y + x);
            const QRectF box = frame.elementRect(id).translated(-origin);
            check(box == QRectF(x == "left" ? 0 : x == "right" ? 28 : 4,
                                y == "top" ? 0 : y == "bottom" ? 28 : 4,
                                x.isEmpty() ? 24 : 4, y.isEmpty() ? 24 : 4), id);
        }
    }

    const QImage img = frame.framePixmap().toImage();
    const int w = img.width(), h = img.height();
    check(w == qRound(148 * scale) && h == qRound(40 * scale), "unexpected frame size");
    const auto mid = img.pixelColor(w / 2, h / 2);
    const auto line = img.pixelColor(w / 2, 0);
    check(mid.alpha() == 255 && line.alpha() == 255, "transparent center or border");
    check(img.pixelColor(0, 0).alpha() < 128, "corner not rounded");
    if (prefix != "mask") {
        check(mid != line && line == img.pixelColor(0, h / 2)
              && line == img.pixelColor(w - 1, h / 2), "edge flipped or absent");
        check(img.pixelColor(w / 2, h - 1) != mid, "missing bottom border");
        if (prefix.contains("focus") || prefix.contains("attention") || prefix.contains("progress"))
            check(img.pixelColor(w / 2, h - 3) != mid, "missing accent stripe");
    }
    for (int x = 0; x < w; ++x)
        check(img.pixelColor(x, h / 2).alpha() == 255, "vertical seam");
    for (int y = 0; y < h; ++y)
        check(img.pixelColor(w / 2, y).alpha() == 255, "horizontal seam");
    // At fractional scales KSvg may allocate a transparent padding pixel.
    // Tiling instead of stretching can wrap the fill across the outer line.
    if (prefix != "mask" && scale != qRound(scale)) {
        for (int extra : {1, 2, 3}) {
            frame.resizeFrame(QSizeF(148 + extra, 40 + extra));
            const auto odd = frame.framePixmap().toImage();
            const auto border = [&](int dx, int dy) {
                int x = dx ? odd.width() - 1 : odd.width() / 2;
                int y = dy ? odd.height() - 1 : odd.height() / 2;
                if (odd.pixelColor(x, y).alpha() == 0) {
                    x -= dx;
                    y -= dy;
                }
                const auto color = odd.pixelColor(x, y);
                return color.alpha() > 0 && color != mid;
            };
            check(border(1, 0) && border(0, 1),
                  QString("missing or wrapped outer border at %1x%2").arg(148 + extra).arg(40 + extra));
        }
    }
    return img;
}

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 3)
        qFatal("Usage: frames <plasma/desktoptheme> <preview.png>");
    const auto root = QDir(argv[1]).absolutePath();
    QImage preview(1120, 240, QImage::Format_RGB32);
    QPainter p(&preview);
    for (int dark : {0, 1}) {
        const auto dir = root + (dark ? "/BerylliumDark/" : "/BerylliumLight/");
        const auto ink = dark ? Qt::white : Qt::black;
        p.fillRect(0, dark * 120, 1120, 120, QColor(dark ? "#10151d" : "#c6cfdc"));
        for (qreal dpr : {1., 1.25, 1.5, 1.75, 2.}) {
            int col = 0;
            auto sample = [&](const QImage &img, const QString &label) {
                if (dpr != 1.)
                    return;
                const QRect box(6 + col % 7 * 160, dark * 120 + 10 + col / 7 * 60, 148, 40);
                p.drawImage(box.topLeft(), img);
                p.setPen(ink);
                p.drawText(box, Qt::AlignCenter, label);
                ++col;
            };
            for (QString side : {"", "north-", "east-", "west-"}) {
                for (QString state : {"normal", "focus", "hover", "minimized", "attention", "progress",
                                      "launcher-hover", "focus-hover", "attention-hover"}) {
                    auto img = render(dir + "widgets/tasks.svg", side + state, 5, dpr);
                    if (side.isEmpty())
                        sample(img, state);
                }
            }
            for (QString name : {"widgets/panel-background", "widgets/tooltip", "dialogs/background"}) {
                const auto path = dir + name + ".svg";
                sample(render(path, {}, name.contains("panel") ? 4 : 10, dpr), name.section('/', -1));
                render(path, "mask", 5, dpr);
            }
            sample(render(dir + "widgets/panel-background.svg", "thick", 5, dpr), "thick");
        }
    }
    p.end();
    return preview.save(argv[2]) ? 0 : 1;
}
