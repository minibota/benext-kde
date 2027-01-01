#include <KSvg/FrameSvg>
#include <QDir>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <QPixmap>

// Exercise the same path Plasma uses instead of rendering the whole SVG atlas.
static QImage render(const QString &path, const QString &prefix, QSize margins, qreal scale,
                     QSize inset = {0, 0})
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
    const bool task = !inset.isNull();
    const int height = task && scale == 1 ? 46 : 40;
    const int width = task && scale == 1 ? 172 : 148;
    frame.resizeFrame(QSizeF(width, height));
    qreal left, top, right, bottom;
    frame.getMargins(left, top, right, bottom);
    check(left == margins.width() && right == left && top == margins.height() && bottom == top,
          "incorrect margin hints");

    const QString stem = prefix.isEmpty() ? QString() : prefix + "-";
    const auto origin = frame.elementRect(stem + "topleft").topLeft();
    const bool overlay = prefix.endsWith("progress");
    const bool attention = prefix.contains("attention");
    const int sx = !task || overlay ? 4 : attention ? 16 : 12;
    const int sy = overlay ? 8 : task ? 12 : 4;
    const int cx = task ? 16 : 24, cy = task ? 12 : 24;
    for (QString y : {"top", "", "bottom"}) {
        for (QString x : {"left", "", "right"}) {
            const QString id = stem + (x.isEmpty() && y.isEmpty() ? "center" : y + x);
            const QRectF box = frame.elementRect(id).translated(-origin);
            check(box == QRectF(x == "left" ? 0 : x == "right" ? cx + sx : sx,
                                y == "top" ? 0 : y == "bottom" ? cy + sy : sy,
                                x.isEmpty() ? cx : sx, y.isEmpty() ? cy : sy), id);
        }
    }

    const QImage img = frame.framePixmap().toImage();
    const int w = img.width(), h = img.height();
    check(w == qRound(width * scale) && h == qRound(height * scale), "unexpected frame size");
    const int gx = qCeil(inset.width() * scale), gy = qCeil(inset.height() * scale);
    const auto mid = img.pixelColor(w / 2, h / 2);
    const auto line = img.pixelColor(w / 2, gy);
    check(img.pixelColor(gx, gy).alpha() < 128, "corner not rounded");
    // At fractional scales, ignore the partially covered pixel on each edge.
    for (int i = 0; i < qFloor(inset.width() * scale); ++i) {
        check(img.pixelColor(i, h / 2).alpha() < 32 && img.pixelColor(w - 1 - i, h / 2).alpha() < 32,
              "missing horizontal separation");
    }
    for (int i = 0; i < qFloor(inset.height() * scale); ++i) {
        check(img.pixelColor(w / 2, i).alpha() < 32 && img.pixelColor(w / 2, h - 1 - i).alpha() < 32,
              "missing vertical separation");
    }
    const auto stripe = img.pixelColor(w / 2, h - 1 - gy - qRound(scale));
    if (overlay) {
        check(mid.alpha() == 0 && line.alpha() == 0, "progress covers the underlying button");
        check(stripe.alpha() == 255 && stripe.green() > stripe.red() + 50, "missing progress line");
        frame.resizeFrame({16., 40.});
        const auto start = frame.framePixmap().toImage();
        check(start.pixelColor(start.width() / 2, start.height() - 1 - gy - qRound(scale)).alpha() == 255,
              "progress hidden at low values");
        return img;
    }
    check(mid.alpha() == 255 && line.alpha() == 255, "transparent center or border");
    if (task) {
        check(qAbs(mid.red() - mid.blue()) < 32, "task surface should be neutral");
        check((stripe.red() > 200 && stripe.green() > 140 && stripe.blue() < 100) == prefix.contains("focus"),
              "only the active task should be underlined in gold");
        const auto led = img.pixelColor(w - gx - qRound(9 * scale), gy + qRound(6 * scale));
        check((led.red() > led.green() + 85) == attention, "incorrect attention light");
        if (scale == 1) {
            check(img.pixelColor(w / 2, h - gy - 4) == mid, "accent taller than 3 px");
            check((img.pixelColor(w / 2, h - gy - 3) != mid) == prefix.contains("focus"), "accent height");
        }
    }
    if (prefix != "mask") {
        // Horizontal and vertical insets round independently at fractional scales.
        const auto l = img.pixelColor(gx, h / 2), r = img.pixelColor(w - 1 - gx, h / 2);
        check(mid != line && mid != l && mid != r && qAbs(l.red() - r.red()) <= 1
              && qAbs(l.green() - r.green()) <= 1 && qAbs(l.blue() - r.blue()) <= 1, "edge flipped or absent");
        check(img.pixelColor(w / 2, h - 1 - gy) != mid, "missing bottom border");
    }
    for (int x = gx; x < w - gx; ++x)
        check(img.pixelColor(x, h / 2).alpha() == 255, "vertical seam");
    for (int y = gy; y < h - gy; ++y)
        check(img.pixelColor(w / 2, y).alpha() == 255, "horizontal seam");
    // At fractional scales KSvg may allocate a transparent padding pixel.
    // Tiling instead of stretching can wrap the fill across the outer line.
    if (prefix != "mask" && scale != qRound(scale)) {
        for (int extra : {1, 2, 3}) {
            frame.resizeFrame(QSizeF(148 + extra, 40 + extra));
            const auto odd = frame.framePixmap().toImage();
            const auto border = [&](int dx, int dy) {
                int x = dx ? odd.width() - 1 - gx : odd.width() / 2;
                int y = dy ? odd.height() - 1 - gy : odd.height() / 2;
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
    const QSize taskMargins(10, 9);
    constexpr int width = 172;
    QImage preview(32 + width * apps.size(), 128, QImage::Format_RGB32);
    QPainter p(&preview);
    QFont font("Noto Sans");
    font.setWeight(QFont::Medium);
    font.setPixelSize(14);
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
                                      vertical ? taskMargins.transposed() : taskMargins, dpr,
                                      vertical ? QSize(4, 2) : QSize(2, 4));
                    if (!side.isEmpty() || dpr != 1.)
                        continue;
                    const QRect cell(16 + col * width, dark * 64 + 9, width, 46);
                    if (state == "progress")
                        p.drawImage(cell.topLeft(), render(dir + "widgets/tasks.svg", "normal", taskMargins, dpr, {2, 4}));
                    p.drawImage(cell.topLeft(), img);
                    const int x = taskMargins.width(), y = taskMargins.height();
                    const QRect content = cell.adjusted(x, y, -x, -y);
                    const QIcon icon(icons + apps.at(col++) + ".svg");
                    icon.paint(&p, content.left(), content.top(), content.height(), content.height());
                    state[0] = state.at(0).toUpper();
                    p.drawText(content.adjusted(content.height() + 8, 0, 0, 0),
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
