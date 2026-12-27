// Offscreen sample composition for System Settings. It never starts KWin or modifies a profile.
#include "frame.h"

#include <QDir>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <QSettings>
#include <QStandardPaths>

using namespace Beryllium;

namespace {
QFont font(int size, bool bold = false, bool mono = false)
{
    QFont f(mono ? "Noto Sans Mono" : "Noto Sans");
    f.setPixelSize(size);
    f.setWeight(bold ? QFont::DemiBold : QFont::Normal);
    return f;
}

QColor color(const QSettings &scheme, const QString &key)
{
    const auto rgb = scheme.value(key).toStringList();
    if (rgb.size() != 3)
        qFatal("Unknown color %s in %s", qPrintable(key), qPrintable(scheme.fileName()));
    return QColor(rgb[0].toInt(), rgb[1].toInt(), rgb[2].toInt());
}

QImage load(const QString &path)
{
    QImage file(path);
    if (file.isNull())
        qFatal("Could not read %s. Install Qt's SVG and JPEG plugins.", qPrintable(path));
    return file;
}

void icon(QPainter &p, const QString &name, int x, int y, int size, QColor tint = {})
{
    QPixmap pix = QIcon::fromTheme(name).pixmap(size);
    if (pix.isNull())
        qFatal("Missing theme icon %s. Install Breeze icons.", qPrintable(name));
    if (tint.isValid()) {
        QPainter mask(&pix);
        mask.setCompositionMode(QPainter::CompositionMode_SourceIn);
        mask.fillRect(pix.rect(), tint);
    }
    p.drawPixmap(QRect(x, y, size, size), pix);
}

// Console and file views are illustrative. Frames and shadows use the actual theme.
void nineSlice(QPainter &p, const QRect &target, const QImage &sheet, const QRect &cell,
               int edge, int top)
{
    const int x[]{0, edge, target.width() - edge, target.width()};
    const int y[]{0, top, target.height() - edge, target.height()};
    const int sx[]{0, edge, cell.width() - edge, cell.width()};
    const int sy[]{0, top, cell.height() - edge, cell.height()};
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            p.drawImage(QRect(target.x() + x[i], target.y() + y[j], x[i + 1] - x[i], y[j + 1] - y[j]), sheet,
                        QRect(cell.x() + sx[i], cell.y() + sy[j], sx[i + 1] - sx[i], sy[j + 1] - sy[j]));
}

template<typename Draw>
void window(QPainter &desktop, const QRect &box, const QString &caption, const Style &style, Draw client)
{
    const auto f = font(16, true);
    const auto margins = frameMargins(f, 1, false, false);
    const auto l = layout(box.size(), margins, f, caption, true, true, false, true, 430);
    QImage layer(box.size(), QImage::Format_ARGB32_Premultiplied);
    layer.fill(Qt::transparent);
    QPainter p(&layer);
    paintFrame(p, box.size(), margins, l, style);
    paintButton(p, l.close, true, style, {});
    paintButton(p, l.zoom, false, style, {});
    const QRect inside = layer.rect().marginsRemoved(margins.toMargins());
    p.translate(inside.topLeft());
    p.setClipRect(QRect(QPoint(), inside.size()));
    p.setRenderHint(QPainter::Antialiasing);
    client(p, inside.size());
    p.end();

    const int m = shadowMargin, top = qRound(l.tab.height());
    const auto shadow = shadowTexture(top, style.active);
    nineSlice(desktop, box.adjusted(-m, -m, m, m), shadow, shadow.rect(), m, top + m);
    desktop.drawImage(box.topLeft(), layer);
}

void konsole(QPainter &desktop, const QString &theme, bool dark)
{
    QSettings scheme("konsole/" + theme + ".colorscheme", QSettings::IniFormat);
    window(desktop, {69, 51, 584, 352}, "Proyectos — Konsole", {false, dark}, [&](QPainter &p, QSize size) {
        p.fillRect(QRect(QPoint(), size), color(scheme, "Background/Color"));
        p.setFont(font(16, true, true));
        p.setPen(color(scheme, "Color6/Color"));
        p.drawText(20, 33, "~/Proyectos");
        p.setPen(color(scheme, "Foreground/Color"));
        p.drawText(139, 33, "$ tree -d -L 1 beryllium-kde | head");
        p.setPen(color(scheme, "Color5/Color"));
        p.drawText(20, 63, "beryllium-kde");
        int y = 89;
        for (const auto &folder : {"chrome", "cursors", "decoration", "docs", "firefox", "icons", "konsole", "plasma", "sddm"}) {
            p.setFont(font(16, false, true));
            p.setPen(color(scheme, "Foreground/Color"));
            p.drawText(21, y, "├──");
            p.setFont(font(16, true, true));
            p.setPen(color(scheme, "Color4/Color"));
            p.drawText(60, y, folder);
            y += 24;
        }
    });
}

void dolphin(QPainter &desktop, const QSettings &scheme, bool dark)
{
    const auto base = color(scheme, "Colors:View/BackgroundNormal");
    const auto chrome = color(scheme, "Colors:Window/BackgroundNormal");
    const auto ink = color(scheme, "Colors:View/ForegroundNormal");
    const auto muted = color(scheme, "Colors:View/ForegroundInactive");
    const auto accent = color(scheme, "Colors:Selection/BackgroundNormal");
    const auto line = dark ? QColor("#465261") : QColor("#bdc6d3");
    window(desktop, {278, 155, 920, 445}, "Inicio — Dolphin", {true, dark}, [&](QPainter &p, QSize size) {
        const int w = size.width(), h = size.height();
        p.fillRect(QRect(QPoint(), size), base);
        p.fillRect(0, 0, w, 46, chrome);
        p.fillRect(0, 46, w, 1, line);
        p.fillRect(0, 47, 188, h - 47, chrome);
        p.fillRect(188, 47, 1, h - 47, line);

        icon(p, "go-previous", 14, 11, 24);
        icon(p, "go-next", 53, 11, 24, muted);
        icon(p, "go-up", 92, 11, 24);
        p.fillRect(131, 9, 1, 28, line);
        icon(p, "user-home", 149, 12, 21);
        p.setPen(ink);
        p.setFont(font(16, true));
        p.drawText(180, 29, "Inicio");
        icon(p, "view-list-icons", w - 158, 11, 24);
        icon(p, "view-list-details", w - 121, 11, 24);
        p.fillRect(w - 84, 9, 1, 28, line);
        icon(p, "edit-find", w - 71, 11, 24);
        icon(p, "application-menu", w - 36, 11, 24);

        p.setPen(muted);
        p.setFont(font(14, true));
        p.drawText(16, 74, "Lugares");
        const QStringList places{"Inicio", "Escritorio", "Documentos", "Descargas", "Imágenes", "Música", "Vídeos", "Proyectos", "Papelera"};
        const QStringList icons{"user-home", "user-desktop", "folder-documents", "folder-download", "folder-pictures",
                                "folder-music", "folder-videos", "folder-development", "user-trash"};
        p.setPen(Qt::NoPen);
        p.setBrush(accent);
        p.drawRoundedRect(QRect(8, 85, 172, 33), 4, 4);
        p.setFont(font(15));
        for (int i = 0; i < places.size(); ++i) {
            const int y = 85 + 35 * i;
            const auto tint = i ? ink : QColor(Qt::white);
            icon(p, icons[i], 18, y + 6, 21, tint);
            p.setPen(tint);
            p.drawText(49, y + 22, places[i]);
        }

        const QStringList names{"Documentos", "Descargas", "Imágenes", "Música", "Vídeos", "Proyectos", "Escritorio", "Público"};
        const QStringList folders{"documents", "download", "pictures", "music", "videos", "development", "desktop", "publicshare"};
        const int column = (w - 220) / 4;
        p.setFont(font(16));
        for (int i = 0; i < names.size(); ++i) {
            const int x = 204 + (i % 4) * column + column / 2;
            const int y = 66 + (i / 4) * 157;
            if (i == 5) {
                p.setPen(QPen(accent, 1));
                p.setBrush(dark ? QColor("#183d69") : QColor("#deecff"));
                p.drawRoundedRect(QRect(x - 69, y - 3, 138, 139), 5, 5);
                p.setPen(Qt::NoPen);
                p.setBrush(accent);
                p.drawRoundedRect(QRect(x - 55, y + 103, 110, 28), 4, 4);
            }
            icon(p, "folder-" + folders[i], x - 50, y, 100);
            p.setPen(i == 5 ? Qt::white : ink);
            p.drawText(QRect(x - 79, y + 103, 158, 28), Qt::AlignCenter, names[i]);
            if (i == 5) {
                const QIcon cursor("cursors/BerylliumCursors/cursors_scalable/default/default-00.svg");
                cursor.paint(&p, QRect(x + 26, y + 70, 32, 32));
            }
        }
        p.fillRect(189, h - 31, w - 189, 31, chrome);
        p.fillRect(189, h - 32, w - 189, 1, line);
        p.setPen(muted);
        p.setFont(font(13));
        p.drawText(207, h - 10, "1 carpeta seleccionada");
        p.fillRect(w - 144, h - 16, 119, 3, line);
        p.fillRect(w - 144, h - 16, 63, 3, accent);
        p.setBrush(chrome);
        p.drawEllipse(QPoint(w - 81, h - 15), 6, 6);
    });
}

// Nine-slice the 32-pixel widgets generated by tools/plasma.
void frame(QPainter &p, const QRect &r, const QImage &sheet, int sourceX = 0)
{
    nineSlice(p, r, sheet, QRect(sourceX, 0, 32, 32), 4, 4);
}

void panel(QPainter &p, const QString &theme, const QColor &ink)
{
    const QString widgets = "plasma/desktoptheme/" + theme + "/widgets/";
    const auto tasks = load(widgets + "tasks.svg");
    frame(p, {-5, 670, 1290, 55}, load(widgets + "panel-background.svg"));
    frame(p, {126, 676, 176, 38}, tasks, 48);
    frame(p, {309, 676, 176, 38}, tasks);
    icon(p, "start-here-kde", 15, 680, 30);
    icon(p, "folder", 136, 682, 26);
    icon(p, "utilities-terminal", 319, 682, 26);
    p.setPen(ink);
    p.setFont(font(16, true));
    p.drawText(55, 701, "Menú");
    p.drawText(174, 701, "Dolphin");
    p.setFont(font(16));
    p.drawText(357, 701, "Konsole");
    icon(p, "network-wireless-100", 1104, 683, 24, ink);
    icon(p, "audio-volume-high", 1147, 683, 24, ink);
    p.fillRect(1189, 680, 1, 30, QColor(128, 138, 154));
    p.setFont(font(17, true));
    p.drawText(1209, 701, "10:42");
}
} // namespace

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 2 || !QDir(argv[1]).exists())
        qFatal("Run from the repository root with an existing output directory");
    const QDir output(argv[1]);
    QStringList paths{QDir("icons").absolutePath()};
    for (const auto &path : QStandardPaths::standardLocations(QStandardPaths::GenericDataLocation))
        paths << path + "/icons";
    QIcon::setThemeSearchPaths(paths);
    for (const auto &mode : {QStringLiteral("Light"), QStringLiteral("Dark")}) {
        const bool dark = mode == "Dark";
        const QString theme = "Beryllium" + mode;
        QIcon::setThemeName(dark ? "BerylliumDark" : "Beryllium");
        const QSettings scheme(theme + ".colors", QSettings::IniFormat);
        QImage desktop = load("wallpapers/" + theme + "/contents/images/3840x2160.jpg")
                             .scaled(1280, 720, Qt::IgnoreAspectRatio, Qt::SmoothTransformation);
        QPainter p(&desktop);
        konsole(p, theme, dark);
        dolphin(p, scheme, dark);
        panel(p, theme, color(scheme, "Colors:Window/ForegroundNormal"));
        p.end();
        if (!desktop.save(output.filePath("beryl-desktop-" + mode + ".png")))
            qFatal("Cannot write desktop preview");
    }
}
