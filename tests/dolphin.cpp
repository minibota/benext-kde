#include <QApplication>
#include <QDir>
#include <QPainter>
#include <QProxyStyle>
#include <QStyleOptionViewItem>
#include <QToolBar>
#include <QToolButton>

static QImage renderItem(QStyle *style, const QStyleOptionViewItem &item)
{
    QImage out(120,50,QImage::Format_ARGB32_Premultiplied);
    out.fill(Qt::transparent);
    QPainter p(&out);
    style->drawPrimitive(QStyle::PE_PanelItemViewItem,&item,&p);
    p.end();
    return out;
}

int main(int argc, char **argv)
{
    QApplication app(argc,argv);
    if (argc != 2) qFatal("Missing style directory");
    QCoreApplication::addLibraryPath(QDir(argv[1]).absolutePath());
    auto *style = dynamic_cast<QProxyStyle *>(QApplication::setStyle("Beryllium"));
    if (!style) qFatal("Style missing");
    QStyleOptionViewItem opt;
    opt.rect = QRect(5,5,110,40);
    opt.showDecorationSelected = true;
    opt.viewItemPosition = QStyleOptionViewItem::OnlyOne;
    const auto state = QStyle::State_Enabled | QStyle::State_Item | QStyle::State_Active;
    for (auto direction : {Qt::LeftToRight, Qt::RightToLeft}) {
        for (auto color : {QColor("#145ab3"),QColor("#1971c2")}) {
            opt.direction = direction;
            opt.palette.setColor(QPalette::Highlight,color);
            opt.state = state | QStyle::State_Selected;
            QCoreApplication::setApplicationName("other");
            if (renderItem(style,opt) != renderItem(style->baseStyle(),opt))
                qFatal("Non-Dolphin selection changed");
            QCoreApplication::setApplicationName("dolphin");
            auto img = renderItem(style,opt);
            if (img.pixelColor(direction==Qt::RightToLeft?112:7,25)!=QColor("#ffcf39")
                || img.pixelColor(70,25)!=color || img.pixelColor(2,2).alpha()!=0)
                qFatal("Incorrect selection");
            opt.state = state | QStyle::State_MouseOver;
            const auto a = renderItem(style,opt).pixelColor(70,25).alpha();
            if (a == 0 || a > 76) qFatal("Hover obscures the item");
            opt.state = QStyle::State_Selected | QStyle::State_Enabled;
            if (renderItem(style,opt) != renderItem(style->baseStyle(),opt))
                qFatal("Unrelated list changed");
        }
    }
    QToolBar bar;
    QToolButton button(&bar);
    QStyleOptionToolButton optButton;
    optButton.rect = QRect(0,0,40,40);
    optButton.toolButtonStyle = Qt::ToolButtonIconOnly;
    optButton.state = QStyle::State_On | QStyle::State_Enabled | QStyle::State_AutoRaise;
    optButton.icon = style->standardIcon(QStyle::SP_ArrowBack);
    optButton.iconSize = QSize(22,22);
    QImage img(40,40,QImage::Format_ARGB32_Premultiplied);
    img.fill(Qt::transparent);
    QPainter p(&img);
    style->drawComplexControl(QStyle::CC_ToolButton,&optButton,&p,&button);
    p.end();
    if (img.pixelColor(20,37)!=QColor("#ffcf39") || img.pixelColor(1,1).alpha()==255)
        qFatal("Checked toolbar button failed");
}
