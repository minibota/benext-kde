#include <KSvg/FrameSvg>
#include <QDir>
#include <QGuiApplication>
#include <QPainter>
#include <QPixmap>

// Exercise the dimensions requested by PC3 controls, especially 8px tracks
// with no extra center space and the two overlaid levels used by plasma-pa.
static void controls(const QString &dir, qreal scale)
{
    auto check = [&](bool ok, const QString &name) {
        if (!ok)
            qFatal("%s [%.2f] %s", qPrintable(dir), scale, qPrintable(name));
    };
    auto render = [&](QString name, QString prefix, int width, int height, int margin) {
        KSvg::FrameSvg frame;
        frame.setUsingRenderingCache(false);
        frame.setDevicePixelRatio(scale);
        frame.setImagePath(dir + name + ".svg");
        check(frame.hasElementPrefix(prefix), name + " missing prefix " + prefix);
        frame.setElementPrefix(prefix);
        frame.resizeFrame({qreal(width), qreal(height)});
        qreal l, t, r, b;
        frame.getMargins(l,t,r,b);
        check(l == margin && r == margin && t == margin && b == margin, name + " margins " + prefix);
        auto img = frame.framePixmap().toImage();
        check(img.width() == qRound(width * scale) && img.height() == qRound(height * scale),
              name + " size " + prefix);
        return img;
    };
    auto center = [](const QImage &im) { return im.pixelColor(im.width()/2, im.height()/2); };

    KSvg::Svg slider;
    slider.setImagePath(dir + "widgets/slider.svg");
    slider.setDevicePixelRatio(scale);
    check(slider.elementSize("hint-handle-size") == QSizeF(18,18), "wrong slider metrics");
    for (QString orientation : {"horizontal", "vertical"}) {
        const bool horizontal = orientation == "horizontal";
        for (QString state : {"handle", "shadow", "focus", "hover"}) {
            const QString key = orientation + "-slider-" + state;
            const auto size = slider.elementSize(key);
            check(size.width() >= 18 && size.height() == size.width(), "invalid dimensions " + key);
            auto img = slider.image(size.toSize(), key);
            check(!img.isNull(), "missing " + key);
            if (state == "handle") {
                check(size.width() == 18 && center(img).alpha() == 255, "bad handle " + key);
            } else if (state != "shadow") {
                check(center(img).alpha() == 0, "ring obscures handle " + key);
                bool visible = false;
                for (int i = 0; i < img.width()/2; ++i)
                    visible |= img.pixelColor(i, img.height()/2).alpha() > 0;
                check(visible, "missing ring " + key);
            }
        }
        auto track = [&](QString file, QString prefix) {
            return render("widgets/" + file, prefix, horizontal ? 184 : 8, horizontal ? 8 : 184, 4);
        };
        auto groove = track("slider", "groove");
        auto active = track("slider", "groove-highlight");
        check(center(groove).alpha() == 255, "empty track");
        check(center(active).alpha() > 100 && center(active).alpha() < 245, "live meter obscured");
        QPainter p(&groove);
        p.drawImage(0,0,active);
        const auto level = center(groove);
        p.drawImage(0,0,active);
        p.end();
        check(center(groove) != level, "no live level contrast");
        const auto bar = "bar_meter_" + orientation;
        check(center(track(bar, "bar-active")) != center(track(bar, "bar-inactive")), "invisible progress");
    }

    auto header = render("widgets/plasmoidheading", "header", 320, 44, 10);
    auto footer = render("widgets/plasmoidheading", "footer", 320, 44, 10);
    check(center(header) == center(footer) && header.pixelColor(header.width()/2,0) == QColor("#ffcf39"),
          "incorrect notification heading");
    for (QString name : {"widgets/background", "solid/widgets/tooltip", "dialogs/background", "solid/dialogs/background"}) {
        auto body = render(name, {}, 256, 96, name.contains("dialogs") ? 10 : 6);
        auto shadow = render(name, "shadow", 276, 116, 10);
        check(center(body).alpha() == 255 && !center(shadow).alpha(), name + " body/shadow");
        for (int right : {0, 1}) {
            const int x = right ? shadow.width()-1 : 0;
            const int y = right ? shadow.height()-1 : 0;
            const int offset = qRound(scale*8) * (right ? -1 : 1);
            const int midX = shadow.width()/2;
            const int midY = shadow.height()/2;
            check(shadow.pixelColor(x+offset,midY).alpha() > shadow.pixelColor(x,midY).alpha()
               && shadow.pixelColor(midX,y+offset).alpha() > shadow.pixelColor(midX,y).alpha(),
               name + " shadow gradient");
            check(shadow.pixelColor(x+offset,y+offset).alpha() > shadow.pixelColor(x,y).alpha(),
                  name + " missing shadow corner");
        }
    }
    for (QString name : {"widgets/viewitem", "widgets/listitem"}) {
        const int margin = name.contains("view") ? 5 : 6;
        check(center(render(name, "normal", 148, 32, margin)).alpha() == 0, "idle row is opaque");
        check(center(render(name, "hover", 148, 32, margin)).alpha() == 255, "missing hover");
    }
    for (QString face : {"normal", "pressed", "toolbutton-hover", "toolbutton-pressed"})
        check(center(render("widgets/button", face, 88, 32, face.startsWith("tool") ? 5 : 7)).alpha() == 255,
              "invisible button " + face);
    for (QString ring : {"focus", "hover", "toolbutton-focus"})
        check(center(render("widgets/button", ring, 92, 36, ring == "focus" ? 2 : 1)).alpha() == 0,
              "button overlay hides label " + ring);
    for (QString side : {"north", "south", "east", "west"})
        check(center(render("widgets/tabbar", side + "-active-tab", 140, 36, 7)).alpha() == 255,
              "missing active tab " + side);
}

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    if (argc != 2)
        qFatal("Usage: controls <plasma/desktoptheme>");
    for (QString name : {"BerylliumLight", "BerylliumDark"})
        for (qreal dpr : {1., 1.25, 1.5, 1.75, 2.})
            controls(QDir(argv[1]).absolutePath() + "/" + name + "/", dpr);
}
