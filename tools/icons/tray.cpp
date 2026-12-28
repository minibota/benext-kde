// Render through Qt's theme loader and compare it with the intended sources.
#include <QDir>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <array>

namespace {
constexpr int half = 720;
constexpr int height = 922;
constexpr int margin = 24;
struct Entry { const char *name; const char *label; };
struct Row { const char *label; std::array<Entry, 6> icons; };

constexpr Row rows[] = {
    {"Bandeja del sistema", {{
        {"notification-active-symbolic", "Avisos"}, {"notifications-disabled-symbolic", "No molestar"},
        {"klipper-symbolic", "Portapapeles"}, {"drive-removable-media-usb-symbolic", "USB"},
        {"kdeconnect-tray-symbolic", "KDE Connect"}, {"camera-on-symbolic", "Cámara activa"}
    }}},
    {"Conectividad", {{
        {"network-wireless-80", "Wi-Fi"}, {"network-wireless-100-locked", "Red segura"},
        {"network-bluetooth-activated", "Bluetooth"}, {"network-vpn", "VPN"},
        {"network-wired-activated", "Ethernet"}, {"network-flightmode-on", "Modo avión"}
    }}},
    {"Energía y pantalla", {{
        {"battery-010", "10 %"}, {"battery-070", "70 %"},
        {"battery-050-charging", "Cargando"}, {"battery-080-profile-powersave", "Ahorro"},
        {"brightness-high", "Brillo"}, {"redshift-status-on-symbolic", "Luz nocturna"}
    }}},
    {"Audio y multimedia", {{
        {"audio-volume-medium-symbolic", "Volumen"}, {"audio-volume-muted-symbolic", "Silencio"},
        {"microphone-sensitivity-muted-symbolic", "Micro apagado"}, {"audio-headphones", "Auriculares"},
        {"media-playback-playing-symbolic", "Reproducción"}, {"screen-recording-symbolic", "Grabación"}
    }}},
    {"Preferencias del sistema", {{
        {"preferences-desktop-theme-global", "Apariencia"}, {"preferences-desktop-display", "Pantalla"},
        {"preferences-desktop-sound", "Sonido"}, {"preferences-system-network", "Redes"},
        {"preferences-security", "Seguridad"}, {"preferences-system-power-management", "Energía"}
    }}}
};

QFont font(int size, bool heavy = false)
{
    QFont f("Noto Sans");
    f.setPixelSize(size);
    f.setWeight(heavy ? QFont::DemiBold : QFont::Normal);
    return f;
}

QIcon resolve(const QString &name)
{
    const auto icon = QIcon::fromTheme(name);
    if (icon.isNull() || icon.name() != name)
        qFatal("Missing theme symbol %s", qPrintable(name));
    return icon;
}

void verify(const QDir &dir)
{
    const QDir small(dir.filePath("status/compact"));
    const auto files = small.entryList({"*.svg"}, QDir::Files);
    if (files.isEmpty())
        qFatal("No compact icons found");
    for (const auto &file : files) {
        const auto theme = resolve(file.chopped(4));
        for (const int size : {16, 22, 24}) {
            const QString tier = size == 16 ? "compact" : "symbolic";
            const QIcon original(dir.filePath("status/" + tier + "/" + file));
            const auto expected = original.pixmap(size).toImage();
            const auto image = theme.pixmap(size).toImage();
            if (expected.isNull() || image != expected)
                qFatal("Wrong artwork for %s at %d px", qPrintable(file), size);
        }
    }
    // Fractional scaling affects the final raster size even though the source
    // remains vector artwork. Verify the panel sample at common desktop scales.
    for (const auto &row : rows) {
        for (const auto &sample : row.icons) {
            for (const int logical : {16, 22, 24}) {
                for (const qreal scale : {1.25, 1.5, 2.0}) {
                    const auto pm = resolve(sample.name).pixmap(QSize(logical, logical), scale);
                    const int pixels = qRound(logical * scale);
                    const auto raster = pm.toImage();
                    if (pm.isNull() || pm.width() != pixels || pm.height() != pixels)
                        qFatal("Incorrect high-DPI raster for %s", sample.name);
                    int blended = 0;
                    for (int y = 0; y < pixels; ++y)
                        for (int x = 0; x < pixels; ++x) {
                            const int alpha = qAlpha(raster.pixel(x, y));
                            if (alpha > 0 && alpha < 255) ++blended;
                        }
                    if (!blended) qFatal("No antialiased edges for %s", sample.name);
                }
            }
        }
    }
    qInfo("%lld status names matched the actual 16, 22 and 24 px sources in %s",
          static_cast<long long>(files.size()), qPrintable(dir.dirName()));
}

void sheet(QPainter &p, bool dark)
{
    const QColor base(dark ? "#191f28" : "#f8f9fc"), chrome(dark ? "#282f3a" : "#e4eaf3");
    const QColor ink(dark ? "#e7ecf2" : "#202630"), faint(dark ? "#afc0d5" : "#526071");
    const QColor accent(dark ? "#88c2ff" : "#1758a8"), line(dark ? "#3d495b" : "#d3dce8");
    p.save();
    p.translate(dark ? half : 0, 0);
    p.fillRect(0, 0, half, height, base);
    p.fillRect(0, 0, half, 66, chrome);
    p.fillRect(0, 65, half, 1, line);
    p.setRenderHint(QPainter::Antialiasing);
    p.setBrush(QColor("#ffcf39"));
    p.setPen(QColor("#876409"));
    p.drawRoundedRect(QRectF(24.5, 15.5, 182, 38), 4, 4);
    p.setPen(QColor("#152234"));
    p.setFont(font(17, true));
    p.drawText(QRect(24, 15, 182, 38), Qt::AlignCenter, dark ? "Beryllium Dark" : "Beryllium Light");
    p.setPen(ink);
    int sx = 276;
    for (const auto name : {"klipper-symbolic", "kdeconnect-tray-symbolic", "notification-active-symbolic",
                             "network-bluetooth-activated", "network-wireless-80", "audio-volume-medium", "battery-080-charging"}) {
        p.drawPixmap(sx, 21, resolve(name).pixmap(24));
        sx += 47;
    }
    p.fillRect(603, 18, 1, 30, faint);
    p.setFont(font(19, true));
    p.drawText(QRect(611, 17, 83, 31), Qt::AlignCenter, "10:42");
    int y = 87;
    for (const auto &row : rows) {
        p.setFont(font(16, true));
        p.setPen(accent);
        p.drawText(margin, y + 15, row.label);
        const int from = margin + p.fontMetrics().horizontalAdvance(row.label) + 15;
        p.setFont(font(13));
        p.setPen(faint);
        const QString sizes = "48 px    /    16 · 22 · 24 px";
        int to = half - margin - p.fontMetrics().horizontalAdvance(sizes);
        p.drawText(to, y + 15, sizes);
        p.fillRect(from, y + 10, to - from - 15, 1, line);
        constexpr int cell = (half - 2*margin) / 6;
        int x = margin + cell / 2;
        for (const auto &entry : row.icons) {
            const QIcon icon = resolve(entry.name);
            p.drawPixmap(x-24, y+32, icon.pixmap(48));
            int left = x-41;
            for (int size : {16, 22, 24}) {
                p.drawPixmap(left, y+106-size/2, icon.pixmap(size));
                left += size + 10;
            }
            p.setPen(ink);
            p.setFont(font(14));
            p.drawText(QRect(x-cell/2, y+126, cell, 22), Qt::AlignCenter, entry.label);
            x += cell;
        }
        y += 166;
    }
    p.restore();
}
} // namespace

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 3)
        qFatal("Usage: tray-preview <icon root> <comparison.png>");
    const QDir root(argv[1]);
    QIcon::setThemeSearchPaths({root.absolutePath()});
    QIcon::setFallbackSearchPaths({});
    QImage output(2*half, height, QImage::Format_ARGB32_Premultiplied);
    QPainter painter(&output);
    for (bool dark : {false, true}) {
        const QString theme = dark ? "BerylliumDark" : "Beryllium";
        QIcon::setThemeName(theme);
        verify(QDir(root.absoluteFilePath(theme)));
        sheet(painter, dark);
    }
    painter.end();
    return output.save(argv[2]) ? 0 : 1;
}
