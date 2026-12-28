// Verify Qt can load every app icon in isolation. Render a compact and a large sample.
#include <QDir>
#include <QGuiApplication>
#include <QIcon>
#include <QPainter>
#include <iterator>

namespace {
struct Application {
    const char *name;
    const char *label;
};
constexpr Application apps[] = {
    {"dolphin", "Dolphin"}, {"konsole", "Konsole"}, {"kate", "Kate"},
    {"firefox", "Firefox"}, {"google-chrome", "Chrome"}, {"chromium", "Chromium"},
    {"google-chat", "Google Chat"}, {"vlc", "VLC"}, {"systemsettings", "Ajustes"},
    {"plasmadiscover", "Discover"}, {"ark", "Ark"}, {"spectacle", "Spectacle"},
    {"okular", "Okular"}, {"kmail", "KMail"}, {"elisa", "Elisa"},
    {"plasma-systemmonitor", "Monitor"}, {"kcalc", "KCalc"}, {"gwenview", "Gwenview"},
    {"kalendar", "Merkuro"}, {"kdenlive", "Kdenlive"}, {"telegram", "Telegram"},
    {"code", "VS Code"}, {"spotify", "Spotify"}, {"thunderbird", "Thunderbird"},
};

void checkTheme(const QString &theme)
{
    const QDir folder(QIcon::themeSearchPaths().first() + "/" + theme + "/apps/scalable");
    const auto files = folder.entryInfoList({"*.svg"}, QDir::Files);
    if (files.isEmpty())
        qFatal("No application icons in %s", qPrintable(folder.path()));

    for (const auto &file : files) {
        const auto name = file.completeBaseName();
        const auto icon = QIcon::fromTheme(name);
        if (icon.isNull() || icon.name() != name)
            qFatal("Qt could not resolve %s in %s. Check Qt SVG support.", qPrintable(name), qPrintable(theme));
        for (int size : {16, 22, 24, 32, 48, 64, 80, 96, 128, 256}) {
            const auto pix = icon.pixmap(size);
            if (pix.size() != QSize(size, size))
                qFatal("Cannot render %s in %s at %d px.", qPrintable(name), qPrintable(theme), size);
        }
    }
}
} // namespace

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 3)
        qFatal("Usage: icons-preview <icons-directory> <apps-preview.png>");
    QIcon::setThemeSearchPaths({QDir(argv[1]).absolutePath()});
    constexpr int half = 640, columns = 6, rowHeight = 147, margin = 16;
    constexpr int rows = (std::size(apps) + columns - 1) / columns;
    QImage output(2 * half, rows * rowHeight + 2 * margin, QImage::Format_ARGB32_Premultiplied);
    QPainter painter(&output);
    QFont font("Noto Sans");
    font.setPixelSize(13);
    font.setWeight(QFont::Medium);
    painter.setFont(font);
    for (int dark : {0, 1}) {
        const QString theme = dark ? "BerylliumDark" : "Beryllium";
        QIcon::setThemeName(theme);
        checkTheme(theme);

        const int offset = half * dark;
        painter.fillRect(offset, 0, half, output.height(), QColor(dark ? "#191f28" : "#f8f9fc"));
        painter.setPen(QColor(dark ? "#e7ecf2" : "#202630"));
        int n = 0;
        for (const auto &entry : apps) {
            const int x = offset + half * (2 * (n % columns) + 1) / (2 * columns);
            const int y = margin + (n / columns) * rowHeight;
            const auto icon = QIcon::fromTheme(entry.name);
            if (icon.isNull())
                qFatal("Unresolved preview icon %s.", entry.name);
            painter.drawPixmap(x - 40, y, icon.pixmap(80));
            painter.drawPixmap(x - 11, y + 86, icon.pixmap(22));
            painter.drawText(x - 53, y + 111, 106, 23, Qt::AlignCenter, entry.label);
            ++n;
        }
    }
    painter.end();
    return output.save(argv[2]) ? 0 : 1;
}
