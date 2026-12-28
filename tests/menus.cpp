#include <QApplication>
#include <QDir>
#include <QKeyEvent>
#include <QMenu>
#include <QPainter>
#include <QProxyStyle>
#include <QStyleFactory>

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    if (argc != 2) qFatal("Expected output directory");
    const auto out = QDir(argv[1]);
    QCoreApplication::addLibraryPath(out.absolutePath());
    auto *style = dynamic_cast<QProxyStyle *>(QApplication::setStyle("Beryllium"));
    if (!style || !style->baseStyle() || style->objectName() != "beryllium")
        qFatal("Qt did not load the Beryllium widget plugin");
    qInfo("Base: %s", qPrintable(style->baseStyle()->objectName()));
    for (bool dark : {false,true}) {
        for (auto direction : {Qt::LeftToRight, Qt::RightToLeft}) {
            QPalette pal;
            pal.setColor(QPalette::Window, dark ? QColor("#272c34") : QColor("#eceef2"));
            pal.setColor(QPalette::WindowText, dark ? QColor("#e7ecf2") : QColor("#202630"));
            pal.setColor(QPalette::Highlight, QColor("#1463c5"));
            pal.setColor(QPalette::HighlightedText, Qt::white);
            QMenu menu;
            menu.setPalette(pal);
            menu.setLayoutDirection(direction);
            auto first = menu.addAction("&Abrir");
            menu.setDefaultAction(first);
            menu.addMenu("Abrir con");
            menu.addSeparator();
            auto *copy = menu.addAction("&Copiar");
            copy->setShortcut(QKeySequence::Copy);
            copy->setShortcutVisibleInContextMenu(true);
            auto *disabled = menu.addAction("Pegar");
            disabled->setEnabled(false);
            menu.addSection("Vista");
            auto *check = menu.addAction("Mostrar archivos ocultos");
            check->setCheckable(true);
            check->setChecked(true);
            menu.ensurePolished();
            menu.resize(menu.sizeHint());
            menu.setActiveAction(copy);
            if (menu.actionAt(menu.actionGeometry(copy).center()) != copy || menu.actionGeometry(check).height() < 30)
                qFatal("Incorrect action geometry");
            QImage img(menu.size(), QImage::Format_ARGB32_Premultiplied);
            img.fill(Qt::transparent);
            menu.render(&img);
            const auto r = menu.actionGeometry(copy);
            const int x = direction == Qt::LeftToRight ? r.left()+1 : r.right()-1;
            if (img.pixelColor(x,r.center().y()) != QColor("#ffcf39")
                || img.pixelColor(r.center().x(),r.top()+3) != pal.highlight().color())
                qFatal("Missing visual selection or wrong direction");
            if (img.pixelColor(x,menu.actionGeometry(disabled).center().y()) == QColor("#ffcf39"))
                qFatal("Disabled menu entry highlighted");
            QKeyEvent down(QEvent::KeyPress,Qt::Key_Down, Qt::NoModifier);
            QApplication::sendEvent(&menu, &down);
            if (!menu.activeAction() || menu.activeAction() == copy) qFatal("Keyboard navigation failed");
            const auto file = QString("menu-%1-%2.png").arg(dark?"dark":"light",direction==Qt::LeftToRight?"ltr":"rtl");
            if (!img.save(out.filePath(file))) qFatal("Cannot save menu proof");
        }
    }
}
