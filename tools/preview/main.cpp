// Offscreen sample composition for System Settings. It never starts KWin or modifies a profile.
#include "frame.h"
#include "../../style/dolphin.h"

#include <KSvg/FrameSvg>
#include <QDir>
#include <QApplication>
#include <QMenu>
#include <QStyle>
#include <QIcon>
#include <QPainter>
#include <QSettings>
#include <QFile>
#include <QFileInfo>
#include <QFontMetrics>
#include <QXmlStreamReader>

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
        qFatal("Missing Beryllium icon %s.", qPrintable(name));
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
    const auto l = layout(box.size(), margins, f, caption, true, true, false, true, 430, caption == "Konsole" ? .5 : 0);
    QImage layer(box.size(), QImage::Format_ARGB32_Premultiplied);
    layer.fill(Qt::transparent);
    QPainter p(&layer);
    paintFrame(p, box.size(), margins, l, style);
    paintButton(p, l.close, true, style, {});
    paintButton(p, l.zoom, false, style, {});
    if (caption == "Konsole") paintProgress(p, l.tab, -2, .47);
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

#include "office.h"

void dolphin(QPainter &desktop, const QSettings &scheme, bool dark, bool apps, bool tiled)
{
    const auto base = color(scheme, "Colors:View/BackgroundNormal");
    const auto chrome = color(scheme, "Colors:Window/BackgroundNormal");
    const auto ink = color(scheme, "Colors:View/ForegroundNormal");
    const auto muted = color(scheme, "Colors:View/ForegroundInactive");
    const auto accent = color(scheme, "Colors:Selection/BackgroundNormal");
    const auto line = dark ? QColor("#465261") : QColor("#bdc6d3");
    window(desktop, apps ? QRect(50,90,904,635) : tiled ? QRect(32,32,1050,460) : QRect(44,68,1024,674),
           apps ? "Applications — Dolphin" : "Projects — Dolphin", {!tiled, dark}, [&](QPainter &p, QSize size) {
        const int w = size.width(), h = size.height();
        p.fillRect(QRect(QPoint(), size), base);
        p.fillRect(0, 0, w, 52, chrome);
        p.fillRect(0, 52, w, 1, line);
        p.fillRect(0, 53, 177, h - 53, chrome);
        p.fillRect(177, 53, 1, h - 53, line);
        icon(p, "go-previous", 14, 14, 24, ink);
        icon(p, "go-next", 54, 14, 24, muted);
        icon(p, "go-up", 94, 14, 24, ink);
        p.fillRect(132, 12, 1, 28, line);
        icon(p, "user-home", 149, 15, 21, ink);
        p.setPen(ink);
        p.setFont(font(16));
        p.drawText(179, 32, "Home");
        icon(p, "go-next", 229, 17, 18, muted);
        p.setFont(font(16, true));
        p.drawText(255, 32, apps ? "Applications" : "Projects");
        if (!apps) {
            QStyleOptionToolButton button;
            button.state = QStyle::State_Enabled | QStyle::State_AutoRaise | QStyle::State_On;
            button.icon = QIcon::fromTheme("view-list-icons");
            button.toolButtonStyle = Qt::ToolButtonIconOnly;
            button.palette.setColor(QPalette::Highlight, accent);
            button.rect = {w-166, 6, 40, 40};
            if (!Files::toolbarButton(button,&p)) qFatal("Missing toolbar style");
        }
        icon(p, "view-list-icons", w - 158, 14, 24, ink);
        icon(p, "view-list-details", w - 121, 14, 24, ink);
        p.fillRect(w - 84, 12, 1, 28, line);
        icon(p, "edit-find", w - 71, 14, 24, ink);
        icon(p, "application-menu", w - 36, 14, 24, ink);

        p.setPen(muted);
        p.setFont(font(14, true));
        p.drawText(17, 85, "Places");
        const QStringList places{"Home", "Desktop", "Documents", "Downloads", apps ? "Applications" : "Projects", "Pictures", "Trash"};
        const QStringList icons{"user-home", "user-desktop", "folder-documents", "folder-download", apps ? "view-list-icons" : "folder-projects",
                                "folder-pictures", "user-trash"};
        p.setPen(Qt::NoPen);
        p.setBrush(accent);
        p.drawRoundedRect(QRect(8, 99 + 4*38, 161, 35), 4, 4);
        p.setFont(font(15));
        for (int i = 0; i < places.size(); ++i) {
            const int y = 99 + i*38;
            auto tint = i == 4 ? QColor(Qt::white) : ink;
            icon(p, icons[i], 17, y+7, 21, tint);
            p.setPen(tint);
            p.drawText(47, y+23, places[i]);
        }

        if (!tiled) {
            p.setPen(muted);
            p.setFont(font(14, true));
            p.drawText(17, 403, "Devices");
            p.setPen(ink);
            p.setFont(font(15));
            icon(p, "drive-harddisk-solidstate", 15, 422, 24);
            p.drawText(47, 440, "System");
            icon(p, "drive-removable-media-usb", 15, 461, 24);
            p.drawText(47, 479, "USB");
            icon(p, "smartphone", 15, 500, 24);
            p.drawText(47, 518, "Phone");

        }
        if (!apps) {
            struct File { const char *name; const char *icon; const char *emblem = ""; };
            const File files[] = {
                {"Code", "folder-git"}, {"Data", "folder-database"},
                {"Design", "folder-design"}, {"Nextcloud", "folder-nextcloud", "emblem-synchronizing"},
                {"Private", "folder-encrypted", "emblem-locked"},
                {"Archive", "folder-archive"}, {"Shared", "folder-shared", "emblem-shared"},
                {"Containers", "folder-docker"}, {"Shortcut", "folder-development", "emblem-symbolic-link"},
                {"Delivery", "folder-documents", "emblem-synchronized"},
                {"Report.odt", "application-vnd.oasis.opendocument.text"},
                {"Sales.ods", "application-vnd.oasis.opendocument.spreadsheet"},
                {"data.json", "application-json", "vcs-normal"},
                {"go.mod", "text-x-go", "vcs-added"},
                {"main.cpp", "text-x-c++src", "vcs-locally-modified-unstaged"},
            };
            p.setFont(font(16));
            for (int i = 0; i < (tiled ? 10 : 15); ++i) {
                const int x = 178 + (2*(i%5)+1)*(w-178)/10;
                const int y = tiled ? 66 + (i/5)*150 : 80 + (i/5)*175;
                const bool selected = i == 1, hover = i == 6;
                if (selected || hover) {
                    QStyleOptionViewItem item;
                    item.rect = {x-71,y-6,142,146};
                    item.palette.setColor(QPalette::Highlight,accent);
                    item.showDecorationSelected = true;
                    item.viewItemPosition = QStyleOptionViewItem::OnlyOne;
                    item.state = QStyle::State_Enabled | QStyle::State_Item |
                                 (selected ? QStyle::State_Selected : QStyle::State_MouseOver);
                    if (!Files::itemPanel(&item,&p)) qFatal("Missing item style");
                }
                icon(p,files[i].icon,x-48,y,96);
                if (*files[i].emblem) icon(p,files[i].emblem,x+20,y+65,32);
                if (hover) icon(p,"emblem-added",x-56,y+3,24);
                p.setPen(selected ? color(scheme, "Colors:Selection/ForegroundNormal") : ink);
                p.drawText(QRect(x-79,y+99,158,30),Qt::AlignCenter,files[i].name);
            }
        } else {
            const QStringList names{"Edge", "ChatGPT", "Vivaldi", "Opera", "Brave", "Obsidian",
                                    "IntelliJ IDEA", "PyCharm", "CLion", "GoLand",
                                    "WebStorm", "PhpStorm", "DataGrip", "Docker", "DBeaver"};
            const QStringList ids{"microsoft-edge", "chatgpt", "vivaldi", "opera", "brave-browser", "obsidian",
                                  "jetbrains-idea", "jetbrains-pycharm", "jetbrains-clion", "jetbrains-goland",
                                  "jetbrains-webstorm", "jetbrains-phpstorm", "jetbrains-datagrip", "docker-desktop", "dbeaver"};
            p.setFont(font(16));
            for (int i = 0; i < ids.size(); ++i) {
                const int x = 249 + i%5*143;
                const int y = 84 + i/5*165;
                if (i == 9) {
                    p.setPen(QPen(accent, 1));
                    p.setBrush(dark ? QColor("#183d69") : QColor("#deecff"));
                    p.drawRoundedRect(QRect(x-65,y-8,130,143), 5, 5);
                    p.setPen(Qt::NoPen);
                    p.setBrush(accent);
                    p.drawRoundedRect(QRect(x-55,y+99,110,28), 4, 4);
                }
                icon(p, ids[i], x-46,y,92);
                p.setPen(i == 9 ? Qt::white : ink);
                p.drawText(QRect(x-84,y+99,168,28), Qt::AlignCenter, names[i]);
            }
        }
        p.fillRect(178,h-32,w-178,32,chrome);
        p.fillRect(178,h-33,w-178,1,line);
        p.setFont(font(13));
        p.setPen(muted);
        p.drawText(196,h-11,tiled ? "1 of 10 items selected" : "1 of 15 items selected");
    });
}

void terminal(QPainter &desktop, const QString &mode, bool dark)
{
    const QSettings palette("konsole/Beryllium"+mode+".colorscheme", QSettings::IniFormat);
    const auto text = color(palette, "Foreground/Color");
    const auto prompt = color(palette, "Color6/Color");
    window(desktop, {32,516,1050,263}, "Konsole", {true,dark}, [&](QPainter &p, QSize size) {
        p.fillRect(QRect(QPoint(),size), color(palette, "Background/Color"));
        p.setFont(font(18,true,true));
        p.setPen(prompt);
        p.drawText(24,38,"~/Projects/Code");
        p.setFont(font(18,false,true));
        p.setPen(text);
        p.drawText(24,71,"$ git status");
        p.drawText(24,98,"On branch main");
        p.drawText(24,139,"$ make test");
        p.setPen(color(palette, "Color2/Color"));
        p.drawText(24,166,"[12/24] Running tests…");
        p.setPen(text);

    });
}

void preferences(QPainter &desktop, const QSettings &scheme, bool dark)
{
    const auto base = color(scheme, "Colors:View/BackgroundNormal");
    const auto chrome = color(scheme, "Colors:Window/BackgroundNormal");
    const auto ink = color(scheme, "Colors:View/ForegroundNormal");
    const auto muted = color(scheme, "Colors:View/ForegroundInactive");
    const auto accent = color(scheme, "Colors:Selection/BackgroundNormal");
    const auto line = dark ? QColor("#465261") : QColor("#bdc6d3");
    window(desktop, {50, 72, 958, 655}, "System Settings", {true, dark}, [&](QPainter &p, QSize size) {
        const int w = size.width(), h = size.height();
        p.fillRect(QRect(QPoint(), size), base);
        p.fillRect(0, 0, 254, h, chrome);
        p.fillRect(254, 0, 1, h, line);
        p.fillRect(255, 0, w-255, 56, chrome);
        p.fillRect(0, 56, w, 1, line);
        p.setBrush(base);
        p.setPen(line);
        p.drawRoundedRect(QRect(11, 10, 192, 35), 4, 4);
        icon(p, "edit-find", 21, 17, 20, muted);
        p.setFont(font(15));
        p.setPen(muted);
        p.drawText(50, 33, "Search…");
        icon(p, "application-menu", 218, 16, 24, ink);
        icon(p, "go-previous", 271, 16, 24, ink);
        icon(p, "go-next", 309, 16, 24, muted);
        p.fillRect(349, 13, 1, 30, line);
        p.setPen(ink);
        p.setFont(font(18, true));
        p.drawText(369, 34, "Colors & Themes");
        icon(p, "view-list-icons", w-79, 16, 24, ink);
        icon(p, "view-list-details", w-41, 16, 24, muted);

        const QStringList names{"Colors & Themes", "Display & Monitor", "Sound", "Mouse & Touchpad",
                                "Keyboard", "Networking", "Bluetooth", "Power Management", "Notifications",
                                "Security", "Users", "Region & Language"};
        const QStringList ids{"preferences-desktop-theme-global", "preferences-desktop-display", "preferences-desktop-sound",
                              "preferences-desktop-mouse", "preferences-desktop-keyboard", "preferences-system-network",
                              "preferences-system-bluetooth", "preferences-system-power-management",
                              "preferences-desktop-notification-bell", "preferences-security", "preferences-system-users",
                              "preferences-desktop-locale"};
        for (int i = 0; i < ids.size(); ++i) {
            const int y = 69 + i*44;
            if (i == 0) {
                p.setPen(Qt::NoPen);
                p.setBrush(accent);
                p.drawRoundedRect(QRect(8,y,238,40),4,4);
            }
            icon(p, ids[i], 18, y+7, 26);
            p.setFont(font(15, i == 0));
            p.setPen(i == 0 ? Qt::white : ink);
            p.drawText(55, y+26, names[i]);
            if (i == 0) icon(p, "arrow-right", 216, y+10, 20, Qt::white);
        }
        const QStringList modules{"Global Theme", "Application Style", "Plasma Style",
                                  "Colors", "Window Decorations", "Icons",
                                  "Cursors", "Splash Screen", "Wallpaper"};
        const QStringList moduleIcons{"preferences-desktop-theme-global", "preferences-desktop-theme-applications",
                                      "preferences-desktop-plasma-theme", "preferences-desktop-color",
                                      "preferences-desktop-theme-windowdecorations", "preferences-desktop-icons",
                                      "preferences-desktop-cursors", "preferences-system-splash", "preferences-desktop-wallpaper"};
        const int cell = (w-255)/3;
        for (int i=0; i<moduleIcons.size(); ++i) {
            const int x = 255 + cell*(i%3) + cell/2;
            const int y = 100 + (i/3)*162;
            if (i == 5) {
                p.setBrush(dark ? QColor("#183d69") : QColor("#deecff"));
                p.setPen(QPen(accent, 1));
                p.drawRoundedRect(QRect(x-91,y-11,182,141), 6, 6);
                p.setBrush(accent);
                p.setPen(Qt::NoPen);
                p.drawRoundedRect(QRect(x-44,y+90,88,28), 4, 4);
            }
            icon(p, moduleIcons[i], x-41, y, 82);
            p.setPen(i == 5 ? Qt::white : ink);
            p.setFont(font(15, i == 5));
            p.drawText(QRect(x-cell/2, y+90, cell, 28), Qt::AlignCenter, modules[i]);
        }
        p.fillRect(255,h-42,w-255,42,chrome);
        p.fillRect(255,h-43,w-255,1,line);
        p.setFont(font(14));
        p.setPen(muted);
        p.drawText(275,h-16,"Icon theme");
        p.setFont(font(14, true));
        p.setPen(ink);
        p.drawText(402,h-16,dark ? "BeNext Dark" : "BeNext Light");
    });
}

void panel(QPainter &p, const QString &theme, QColor ink, bool settings, bool tiled)
{
    const auto root = "plasma/desktoptheme/" + theme + "/widgets/";
    KSvg::FrameSvg tasks;
    tasks.setUsingRenderingCache(false);
    tasks.setImagePath(QFileInfo(root + "tasks.svg").absoluteFilePath());
    const auto drawTask = [&](const QRect &cell, const QString &state) {
        if (!tasks.hasElementPrefix(state))
            qFatal("Missing task state: %s", qPrintable(state));
        tasks.setElementPrefix(state);
        tasks.resizeFrame(cell.size());
        p.drawPixmap(cell.topLeft(), tasks.framePixmap());
    };
    nineSlice(p, {-5,810,1546,59},load(root+"panel-background.svg"),{0,0,32,32},4,4);
    const auto launcher = QIcon("docs/benext.svg").pixmap(36, 36);
    if (launcher.isNull()) qFatal("Could not load the BeNext launcher icon");
    p.drawPixmap(11,819,launcher);
    const QStringList names{settings ? "Settings" : "Dolphin", "Konsole", "Google Chat", "Elisa"};
    const QStringList ids{settings ? "systemsettings" : "dolphin", "konsole", "google-chat", "elisa"};
    const QStringList states{tiled ? "normal" : "focus", tiled ? "focus" : "normal", "attention", "normal"};
    auto label = font(15);
    label.setWeight(QFont::Medium);
    for (int i=0;i<4;i++) {
        const int x = 210 + 188*i;
        // Adjacent cells share no external gap. The real task SVG supplies the inset.
        const QRect cell(x,814,188,46);
        drawTask(cell, states[i]);
        const QRect content = tasks.contentsRect().toRect().translated(cell.topLeft());
        icon(p,ids[i],content.x(),content.y(),content.height());
        p.setFont(label);
        p.setPen(ink);
        p.drawText(content.adjusted(content.height()+10,0,0,0),Qt::AlignVCenter|Qt::AlignLeft,names[i]);
        if (i==2) {
            // Plasma positions the unread count over the application icon.
            // The separate attention light belongs to the task frame itself.
            p.save();
            p.setRenderHint(QPainter::Antialiasing);
            const QRect count(content.x()+19,content.y()+1,14,14);
            p.setPen(QPen(QColor("#4681bc"),1));
            p.setBrush(QColor(theme.endsWith("Dark") ? "#314968" : "#dfedfc"));
            p.drawEllipse(count);
            p.setPen(ink);
            p.setFont(font(10,true));
            p.drawText(count,Qt::AlignCenter,"3");
            p.restore();
        }
        if (i==3) icon(p,"audio-volume-medium-symbolic",x+148,826,22);
    }
    const QStringList tray{settings ? "arrow-down" : "arrow-up", "media-playback-playing-symbolic",
                          "notification-active-symbolic", "network-bluetooth-activated-symbolic",
                          "network-wireless-80-symbolic", "audio-volume-medium-symbolic", "battery-080-charging-symbolic"};
    if (settings) drawTask({1103,817,40,40},"hover");
    for (int i=0; i<tray.size(); ++i)
        icon(p,tray[i],1111+i*47,825,24);
    p.fillRect(1435,822,1,30,QColor(128,138,154));
    // As in the Digital Clock, 48 pt is an upper bound. Fit the available panel space.
    const QRect clockRect(1440,814,92,46);
    const QString time = QStringLiteral("10:42");
    QFont clockFont("Noto Sans", 48, QFont::Medium);
    clockFont.setStyleName("Condensed Medium");
    for (int pixels = qRound(48 * p.device()->logicalDpiY() / 72.0); pixels > 0; --pixels) {
        clockFont.setPixelSize(pixels);
        const QFontMetrics metrics(clockFont, p.device());
        if (metrics.height() <= clockRect.height() && metrics.horizontalAdvance(time) <= clockRect.width())
            break;
    }
    p.setFont(clockFont);
    p.setPen(ink);
    p.drawText(clockRect, Qt::AlignCenter, time);
}

QImage contextMenu(const QSettings &scheme)
{
    QPalette palette;
    const auto ink = color(scheme,"Colors:Window/ForegroundNormal");
    palette.setColor(QPalette::Window, color(scheme,"Colors:Window/BackgroundNormal"));
    palette.setColor(QPalette::WindowText,ink);
    palette.setColor(QPalette::Disabled,QPalette::WindowText,color(scheme,"Colors:Window/ForegroundInactive"));
    palette.setColor(QPalette::Highlight,color(scheme,"Colors:Selection/BackgroundNormal"));
    palette.setColor(QPalette::HighlightedText,Qt::white);
    QMenu menu;
    menu.setFont(font(15));
    menu.setPalette(palette);
    auto symbol = [ink](const QString &name) {
        QIcon appIcon;
        for (bool selected : {false,true}) {
            QPixmap pix(18,18);
            pix.fill(Qt::transparent);
            QPainter p(&pix);
            icon(p,name,0,0,18,selected ? QColor(Qt::white) : ink);
            p.end();
            appIcon.addPixmap(pix,selected ? QIcon::Selected : QIcon::Normal);
        }
        return appIcon;
    };
    auto action = [&](const QString &name,const QString &label,const QString &shortcut = {}) {
        auto *a = menu.addAction(symbol(name),label);
        if (!shortcut.isEmpty()) {
            a->setShortcut(QKeySequence(shortcut));
            a->setShortcutVisibleInContextMenu(true);
        }
        return a;
    };
    menu.setDefaultAction(action("document-open","Open"));
    menu.addMenu(symbol("system-run"),"Open With");
    menu.addSeparator();
    action("edit-cut","Cut","Ctrl+X");
    auto *copy = action("edit-copy","Copy","Ctrl+C");
    action("edit-copy-path","Copy Location");
    menu.addSeparator();
    action("edit-rename","Rename…","F2");
    action("user-trash","Move to Trash","Del");
    menu.addSeparator();
    action("document-properties","Properties","Alt+Return");
    menu.ensurePolished();
    menu.resize(menu.sizeHint());
    menu.setActiveAction(copy);
    QImage img(menu.size(),QImage::Format_ARGB32_Premultiplied);
    img.fill(Qt::transparent);
    menu.render(&img);
    if (img.pixelColor(6,menu.actionGeometry(copy).center().y())!=QColor("#ffcf39"))
        qFatal("Menu preview did not use Beryllium");
    return img;
}

void overlay(QPainter &p, const QImage &img, int x, int y)
{
    p.save();
    p.setRenderHint(QPainter::Antialiasing);
    p.setPen(Qt::NoPen);
    for (int i=1;i<=16;i++) {
        p.setBrush(QColor(4,17,36, qRound(14.0*(17-i)/16)));
        p.drawRoundedRect(QRect(x-i,y+3-i,img.width()+2*i,img.height()+2*i),i+3,i+3);
    }
    p.drawImage(x,y,img);
    p.restore();
}
} // namespace

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    const bool settings = argc == 4 && QString::fromLocal8Bit(argv[3]) == "--settings";
    const bool apps = argc == 4 && QString::fromLocal8Bit(argv[3]) == "--apps";
    const bool files = argc == 4 && QString::fromLocal8Bit(argv[3]) == "--files";
    const bool tiled = argc == 3;
    if ((!tiled && !settings && !apps && !files) || !QDir(argv[1]).exists())
        qFatal("Arguments: <preview directory with panels> <plugin build root> [--apps | --settings | --files]");
    QCoreApplication::addLibraryPath(QDir(argv[2]).absolutePath());
    if (!QApplication::setStyle("Beryllium")) qFatal("Build the Qt widget style first");
    const QDir output(argv[1]);
    QImage panels(1536,108,QImage::Format_RGB32);
    QImage sheet(1512,786,QImage::Format_RGB32);
    QIcon::setThemeSearchPaths({QDir("icons").absolutePath()});
    for (const auto &mode : {QStringLiteral("Light"), QStringLiteral("Dark")}) {
        const bool dark = mode == "Dark";
        const QString theme = "Beryllium" + mode;
        QIcon::setThemeName(dark ? "BerylliumDark" : "Beryllium");
        const QSettings scheme(theme + ".colors", QSettings::IniFormat);
        QImage desktop = load("wallpapers/" + theme + "/contents/images/3840x2160.jpg")
                             .scaled(1536,864,Qt::IgnoreAspectRatio,Qt::SmoothTransformation);
        if (tiled) office(sheet,output,mode,dark,desktop);
        QPainter p(&desktop);
        if (settings)
            preferences(p,scheme,dark);
        else
            dolphin(p,scheme,dark,apps,tiled);
        if (tiled) terminal(p,mode,dark);
        panel(p,theme,color(scheme,"Colors:Window/ForegroundNormal"),settings,tiled);
        const QImage widgets = load(output.filePath("workspaces-"+mode+".png"));
        for (const QRect &slice : {QRect(54,2,154,50), QRect(968,2,126,50)})
            p.drawImage(slice.topLeft()+QPoint(0,810), widgets, slice);
        overlay(p,load(output.filePath("notification-"+mode+".png")),1108,tiled ? 588 : 44);
        if (tiled) {
            overlay(p,load(output.filePath("pulse-"+mode+".png")),1116,32);
            QIcon("cursors/BerylliumCursors/cursors_scalable/default/default-00.svg").paint(&p,{506,371,28,28});
        } else if (settings) {
            overlay(p,load(output.filePath("tray-"+mode+".png")),1108,412);
            QIcon("cursors/BerylliumCursors/cursors_scalable/default/default-00.svg").paint(&p,{1127,834,28,28});
        } else {
            if (apps) overlay(p,contextMenu(scheme),780,514);
            overlay(p,load(output.filePath("mixer-"+mode+".png")),1108,438);
            QIcon("cursors/BerylliumCursors/cursors_scalable/default/default-00.svg").paint(&p,apps ? QRect(896,625,28,28) : QRect(506,402,28,28));
        }
        p.end();
        if (tiled) {
            QPainter strip(&panels);
            strip.drawImage(QPoint(0, dark ? 54 : 0), desktop, QRect(0,810,1536,54));
            if (!desktop.save(output.filePath("fullscreen-" + mode + ".jpg"), "JPG", 94))
                qFatal("Cannot write fullscreen preview");
        }
        if (!desktop.save(output.filePath((settings ? "beryl-settings-" : apps ? "beryl-apps-" : files ? "beryl-files-" : "beryl-desktop-")+mode+".png"))) qFatal("Cannot write desktop preview");
    }
    if (tiled && !panels.save(output.filePath("panels-preview.png"))) qFatal("Cannot write panel sheet");
    if (tiled && !sheet.save(output.filePath("beryl-office.png"))) qFatal("Cannot write office preview");
}
