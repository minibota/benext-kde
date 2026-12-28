// Validate the packaged theme without Breeze or hicolor on Qt's icon search path.
#include <QDir>
#include <QDirIterator>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <QSet>
#include <array>
#include <utility>

namespace {
struct Sample {
    const char *name;
    const char *label;
};
using Row = std::array<Sample, 6>;

constexpr Row apps{{
    {"microsoft-edge", "Edge"}, {"chatgpt", "ChatGPT"}, {"vivaldi", "Vivaldi"},
    {"opera", "Opera"}, {"brave-browser", "Brave"}, {"obsidian", "Obsidian"},
}};
constexpr Row development{{
    {"jetbrains-idea", "IntelliJ IDEA"}, {"jetbrains-pycharm", "PyCharm"}, {"jetbrains-webstorm", "WebStorm"},
    {"jetbrains-clion", "CLion"}, {"jetbrains-goland", "GoLand"}, {"jetbrains-datagrip", "DataGrip"},
}};
constexpr Row devices{{
    {"computer-laptop", "Portátil"}, {"drive-harddisk", "Disco"}, {"drive-removable-media-usb", "Memoria USB"},
    {"smartphone", "Teléfono"}, {"printer", "Impresora"}, {"camera-photo", "Cámara"},
}};
constexpr Row files{{
    {"application-pdf", "PDF"}, {"application-vnd.ms-excel", "Hoja de cálculo"}, {"image-png", "Imagen"},
    {"application-zip", "Archivo ZIP"}, {"text-x-python", "Python"}, {"application-json", "JSON"},
}};
constexpr Row operations{{
    {"document-open", "Abrir"}, {"document-save", "Guardar"}, {"edit-cut", "Cortar"},
    {"edit-copy", "Copiar"}, {"edit-paste", "Pegar"}, {"user-trash", "Papelera"},
}};
constexpr Row navigation{{
    {"go-previous", "Atrás"}, {"go-next", "Adelante"}, {"view-refresh", "Recargar"},
    {"edit-find", "Buscar"}, {"view-list-icons", "Iconos"}, {"configure", "Configurar"},
}};
constexpr std::array sizes{16, 22, 24, 32, 48, 64, 80, 96, 128, 256};

// A failed SVG can return a pixmap with valid dimensions and no visible pixels.
bool painted(const QPixmap &pix)
{
    const auto image = pix.toImage().convertToFormat(QImage::Format_ARGB32_Premultiplied);
    for (int y = 0; y < image.height(); ++y) {
        const auto *pixels = reinterpret_cast<const QRgb *>(image.constScanLine(y));
        for (int x = 0; x < image.width(); ++x)
            if (qAlpha(pixels[x]) > 32)
                return true;
    }
    return false;
}

QSet<QString> checkTheme(const QString &theme)
{
    const auto root = QDir(QIcon::themeSearchPaths().first() + "/" + theme);
    QSet<QString> names;
    for (const auto *family : {"apps", "actions", "devices", "mimetypes", "places", "status", "emblems"}) {
        const auto path = root.filePath(family);
        QDirIterator entries(path, {"*.svg"}, QDir::Files, QDirIterator::Subdirectories);
        QSet<QString> aliases;
        while (entries.hasNext())
            aliases.insert(entries.nextFileInfo().completeBaseName());
        if (aliases.isEmpty())
            qFatal("No SVG files in %s", qPrintable(path));
        if (aliases.intersects(names))
            qFatal("Duplicate names across contexts in %s", qPrintable(path));
        names.unite(aliases);
        qInfo("%s/%s: %lld names", qPrintable(theme), family, static_cast<long long>(aliases.size()));
    }
    for (const auto &name : std::as_const(names)) {
        const auto icon = QIcon::fromTheme(name);
        if (icon.isNull() || icon.name() != name)
            qFatal("Qt did not resolve %s in %s. Check Qt SVG support.", qPrintable(name), qPrintable(theme));
        for (int size : sizes) {
            const auto pix = icon.pixmap(size);
            if (pix.size() != QSize(size, size) || !painted(pix))
                qFatal("Empty or mis-sized %s in %s at %d px.", qPrintable(name), qPrintable(theme), size);
        }
    }
    qInfo("%s: %lld names, %lld nonempty renders", qPrintable(theme), static_cast<long long>(names.size()),
          static_cast<long long>(names.size() * sizes.size()));
    return names;
}

constexpr int half = 768, height = 1004, margin = 30;

QFont font(int size, QFont::Weight weight = QFont::Medium)
{
    QFont f("Noto Sans");
    f.setPixelSize(size);
    f.setWeight(weight);
    return f;
}

void paintHalf(QPainter &p, bool dark)
{
    const QColor ink(dark ? "#e7ecf2" : "#202630");
    const QColor soft(dark ? "#afc0d5" : "#526071");
    const QColor blue(dark ? "#89c1ff" : "#1555a5");
    const QColor line(dark ? "#384657" : "#d6deea");
    const QColor background(dark ? "#191f28" : "#f8f9fc");
    p.save();
    p.translate(dark ? half : 0, 0);
    p.fillRect(0, 0, half, height, background);

    // Keep the active-window tab and flat panel colours from the desktop.
    p.fillRect(0, 0, half, 67, QColor(dark ? "#272c34" : "#e5ebf3"));
    p.setRenderHint(QPainter::Antialiasing);
    const QColor rim("#1d2b3d");
    p.setPen(QPen(rim, 1));
    p.setBrush(QColor("#ffcf39"));
    p.drawRoundedRect(QRectF(margin+.5, 17.5, 246, 55), 5, 5);
    p.fillRect(0, 68, half, 6, background);
    p.fillRect(0, 67, half, 1, dark ? line : rim);
    p.setPen(QPen(rim, 1.8));
    p.drawRoundedRect(QRectF(margin+15, 34, 17, 17), 1.8, 1.8);
    p.drawLine(margin+19, 38, margin+28, 47);
    p.drawLine(margin+28, 38, margin+19, 47);
    p.drawRoundedRect(QRectF(margin+214, 34, 17, 17), 1.8, 1.8);
    p.setFont(font(19, QFont::Bold));
    p.drawText(QRect(margin+32, 17, 182, 50), Qt::AlignCenter, dark ? "Beryllium Dark" : "Beryllium Light");

    auto heading = [&](int y, const QString &label, const QString &size) {
        p.setFont(font(16, QFont::DemiBold));
        p.setPen(blue);
        p.drawText(QRect(margin, y, 300, 24), Qt::AlignLeft | Qt::AlignVCenter, label);
        const int start = margin + p.fontMetrics().horizontalAdvance(label) + 15;
        p.setFont(font(13));
        p.setPen(soft);
        p.drawText(QRect(half-margin-150, y, 150, 24), Qt::AlignRight | Qt::AlignVCenter, size);
        const int end = half - margin - p.fontMetrics().horizontalAdvance(size) - 15;
        p.fillRect(start, y + 12, end - start, 1, line);
    };

    auto row = [&](int y, const Row &entries, bool action = false) {
        constexpr int cell = (half - 2*margin) / apps.size();
        p.setPen(ink);
        p.setFont(font(14));
        int x = margin+cell/2;
        for (const auto &sample : entries) {
            const auto icon = QIcon::fromTheme(sample.name);
            if (icon.isNull() || icon.name() != sample.name)
                qFatal("Preview icon unavailable: %s", sample.name);
            if (action) {
                p.drawPixmap(x-12, y, icon.pixmap(24));
            } else {
                p.drawPixmap(x-40, y, icon.pixmap(80));
                p.drawPixmap(x-11, y+85, icon.pixmap(22));
            }
            p.drawText(QRect(x-cell/2, y + (action ? 28 : 110), cell, 22),
                       Qt::AlignCenter, QString::fromUtf8(sample.label));
            x += cell;
        }
    };
    int y = 88;
    auto band = [&](const QString &title, const Row &entries) {
        heading(y, title, "80 y 22 px");
        row(y+33, entries);
        y += 183;
    };
    band("Aplicaciones", apps);
    band("JetBrains", development);
    band("Dispositivos", devices);
    band("Tipos de archivo", files);
    heading(y, "Acciones", "24 px");
    row(y+35, operations, true);
    row(y+101, navigation, true);
    p.restore();
}
} // namespace

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 3)
        qFatal("Usage: icons-preview <icons-directory> <apps-preview.png>");
    QIcon::setThemeSearchPaths({QDir(argv[1]).absolutePath()});
    QIcon::setFallbackSearchPaths({});
    QImage output(2 * half, height, QImage::Format_ARGB32_Premultiplied);
    QPainter painter(&output);
    QSet<QString> light;
    for (bool dark : {false, true}) {
        const QString theme = dark ? "BerylliumDark" : "Beryllium";
        QIcon::setThemeName(theme);
        const auto names = checkTheme(theme);
        if (!dark)
            light = names;
        else if (names != light)
            qFatal("Light and Dark must provide the same icon names");
        paintHalf(painter, dark);
    }
    painter.end();
    return output.save(argv[2]) ? 0 : 1;
}
