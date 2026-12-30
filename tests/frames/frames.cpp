#include <KSvg/FrameSvg>
#include <QDir>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <QPixmap>

// Exercise the same path Plasma uses instead of rendering the whole SVG atlas.
static QImage render(const QString &path, const QString &prefix, QSize margins, qreal scale, int inset = 0)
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
    check(left == margins.width() && right == left && top == margins.height() && bottom == top,
          "incorrect margin hints");

    const QString stem = prefix.isEmpty() ? QString() : prefix + "-";
    const auto origin = frame.elementRect(stem + "topleft").topLeft();
    const int slice = 4 + inset;
    for (QString y : {"top", "", "bottom"}) {
        for (QString x : {"left", "", "right"}) {
            const QString id = stem + (x.isEmpty() && y.isEmpty() ? "center" : y + x);
            const QRectF box = frame.elementRect(id).translated(-origin);
            check(box == QRectF(x == "left" ? 0 : x == "right" ? 24 + slice : slice,
                                y == "top" ? 0 : y == "bottom" ? 24 + slice : slice,
                                x.isEmpty() ? 24 : slice, y.isEmpty() ? 24 : slice), id);
        }
    }

    const QImage img = frame.framePixmap().toImage();
    const int w = img.width(), h = img.height();
    check(w == qRound(148 * scale) && h == qRound(40 * scale), "unexpected frame size");
    const int gap = qCeil(inset * scale);
    const auto mid = img.pixelColor(w / 2, h / 2);
    const auto line = img.pixelColor(w / 2, gap);
    check(mid.alpha() == 255 && line.alpha() == 255, "transparent center or border");
    check(img.pixelColor(gap, gap).alpha() < 128, "corner not rounded");
    // At fractional scales, ignore the partially covered pixel on each edge.
    for (int i = 0; i < qFloor(inset * scale); ++i) {
        check(img.pixelColor(i, h / 2).alpha() < 32 && img.pixelColor(w - 1 - i, h / 2).alpha() < 32,
              "missing horizontal separation");
        check(img.pixelColor(w / 2, i).alpha() < 32 && img.pixelColor(w / 2, h - 1 - i).alpha() < 32,
              "missing vertical separation");
    }
    if (prefix != "mask") {
        // Opposite edges can round the blend one level apart at half pixels.
        const int tolerance = gap == inset * scale ? 0 : 1;
        const auto matchesLine = [&](QColor c) {
            return qAbs(c.red() - line.red()) <= tolerance && qAbs(c.green() - line.green()) <= tolerance
                && qAbs(c.blue() - line.blue()) <= tolerance;
        };
        check(mid != line && matchesLine(img.pixelColor(gap, h / 2))
              && matchesLine(img.pixelColor(w - 1 - gap, h / 2)), "edge flipped or absent");
        check(img.pixelColor(w / 2, h - 1 - gap) != mid, "missing bottom border");
        if (prefix.contains("focus") || prefix.contains("attention") || prefix.contains("progress"))
            check(img.pixelColor(w / 2, h - 3 - gap) != mid, "missing accent stripe");
    }
    for (int x = gap; x < w - gap; ++x)
        check(img.pixelColor(x, h / 2).alpha() == 255, "vertical seam");
    for (int y = gap; y < h - gap; ++y)
        check(img.pixelColor(w / 2, y).alpha() == 255, "horizontal seam");
    // At fractional scales KSvg may allocate a transparent padding pixel.
    // Tiling instead of stretching can wrap the fill across the outer line.
    if (prefix != "mask" && scale != qRound(scale)) {
        for (int extra : {1, 2, 3}) {
            frame.resizeFrame(QSizeF(148 + extra, 40 + extra));
            const auto odd = frame.framePixmap().toImage();
            const auto border = [&](int dx, int dy) {
                int x = dx ? odd.width() - 1 - gap : odd.width() / 2;
                int y = dy ? odd.height() - 1 - gap : odd.height() / 2;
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
    // Abutting task delegates, with the entire gap supplied by the SVG.
    const QStringList apps = {"org.kde.dolphin", "org.kde.konsole", "firefox", "org.kde.kate",
                              "signal", "org.kde.okular", "vlc", "org.kde.gwenview", "thunderbird"};
    const QSize taskMargins(10, 7);
    QImage preview(32 + 148 * apps.size(), 128, QImage::Format_RGB32);
    QPainter p(&preview);
    QFont font = p.font();
    font.setPixelSize(12);
    p.setFont(font);
    for (int dark : {0, 1}) {
        const auto dir = root + (dark ? "/BerylliumDark/" : "/BerylliumLight/");
        const auto icons = root + "/../../icons/" + (dark ? "BerylliumDark" : "Beryllium") + "/apps/scalable/";
        p.setPen(QColor(dark ? "#f5f7fa" : "#1c2531"));
        p.fillRect(0, dark * 64, preview.width(), 64, QColor(dark ? "#272c34" : "#eceef2"));
        for (qreal dpr : {1., 1.25, 1.5, 1.75, 2.}) {
            int col = 0;
            for (QString side : {"", "north-", "east-", "west-"}) {
                const bool vertical = side == "east-" || side == "west-";
                for (QString state : {"normal", "focus", "hover", "minimized", "attention", "progress",
                                      "launcher-hover", "focus-hover", "attention-hover"}) {
                    auto img = render(dir + "widgets/tasks.svg", side + state,
                                      vertical ? taskMargins.transposed() : taskMargins, dpr, 2);
                    if (!side.isEmpty() || dpr != 1.)
                        continue;
                    const QRect cell(16 + col * 148, dark * 64 + 12, 148, 40);
                    p.drawImage(cell.topLeft(), img);
                    const int x = taskMargins.width(), y = taskMargins.height();
                    const QRect content = cell.adjusted(x, y, -x, -y);
                    const QIcon icon(icons + apps.at(col++) + ".svg");
                    icon.paint(&p, content.left(), content.top(), content.height(), content.height());
                    state[0] = state.at(0).toUpper();
                    p.drawText(content.adjusted(content.height() + 4, 0, 0, 0),
                               Qt::AlignLeft | Qt::AlignVCenter, state.replace('-', ' '));
                }
            }
            for (QString name : {"widgets/panel-background", "widgets/tooltip", "dialogs/background"}) {
                const auto path = dir + name + ".svg";
                const int margin = name.contains("panel") ? 4 : 10;
                render(path, {}, {margin, margin}, dpr);
                render(path, "mask", {5, 5}, dpr);
            }
            render(dir + "widgets/panel-background.svg", "thick", {5, 5}, dpr);
        }
    }
    p.end();
    return preview.save(argv[2]) ? 0 : 1;
}
