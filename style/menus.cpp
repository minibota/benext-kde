// QMenu keeps ownership of input, actions, submenus, shortcuts and accessibility.
// Delegate other widgets to Breeze (or Fusion), including split buttons.
#include "dolphin.h"
#include <QMenu>
#include <QPainter>
#include <QProxyStyle>
#include <QStyleFactory>
#include <QStyleOptionMenuItem>
#include <QStylePlugin>

namespace {
using Item = QStyleOptionMenuItem;

QStyle *baseWidgetStyle()
{
    if (auto *breeze = QStyleFactory::create(QStringLiteral("Breeze")))
        return breeze;
    return QStyleFactory::create(QStringLiteral("Fusion"));
}

bool supported(const Item *opt)
{
    return opt && (opt->menuItemType == Item::Normal || opt->menuItemType == Item::DefaultItem
                || opt->menuItemType == Item::SubMenu || opt->menuItemType == Item::Separator);
}

QColor outline(const QPalette &pal)
{
    auto ink = pal.windowText().color();
    ink.setAlpha(110);
    return ink;
}

QFont shortcutFont(QFont font)
{
    font.setFamilies({"IBM Plex Mono", "Noto Sans Mono", "monospace"});
    font.setStyleHint(QFont::Monospace);
    return font;
}

struct MenuMetrics {
    int icon, gutter, end, extraCheck;
    explicit MenuMetrics(const Item &item)
    {
        icon = qMax(16, item.fontMetrics.height() - 3);
        gutter = qMax(item.maxIconWidth, icon) + 22;
        end = icon + 9;
        extraCheck = (item.menuHasCheckableItems && item.maxIconWidth > 0) ? icon + 4 : 0;
    }
};

class BerylliumStyle final : public QProxyStyle {
public:
    BerylliumStyle() : QProxyStyle(baseWidgetStyle()) {}

    int pixelMetric(PixelMetric metric, const QStyleOption *option, const QWidget *widget) const override
    {
        switch (metric) {
        case PM_MenuPanelWidth: return 1;
        case PM_MenuHMargin:
        case PM_MenuVMargin: return 4;
        default: return QProxyStyle::pixelMetric(metric, option, widget);
        }
    }

    QSize sizeFromContents(ContentsType type, const QStyleOption *opt, const QSize &contents,
                           const QWidget *widget) const override
    {
        const auto *item = qstyleoption_cast<const Item *>(opt);
        if (type != CT_MenuItem || !supported(item) || !qobject_cast<const QMenu *>(widget))
            return QProxyStyle::sizeFromContents(type, opt, contents, widget);
        const MenuMetrics m(*item);
        if (item->menuItemType == Item::Separator && item->text.isEmpty() && item->icon.isNull())
            return {1, 9};
        // QMenu adds the width of its shared shortcut column separately.
        const auto shortcut = item->text.section('\t', 1);
        const auto extra = qMax(0, QFontMetrics(shortcutFont(item->font)).horizontalAdvance(shortcut)
                                    - item->fontMetrics.horizontalAdvance(shortcut));
        return {contents.width() + m.gutter + m.end + m.extraCheck + 12 + extra,
                qMax(30, qMax(contents.height(), item->fontMetrics.height()) + 10)};
    }

    void drawComplexControl(ComplexControl control, const QStyleOptionComplex *opt, QPainter *p,
                            const QWidget *widget) const override
    {
        if (control == CC_ToolButton && widget && Beryllium::Files::inDolphin()
            && qobject_cast<const QToolBar *>(widget->parentWidget())) {
            const auto *button = qstyleoption_cast<const QStyleOptionToolButton *>(opt);
            if (button && !button->state.testFlag(State_HasFocus) && Beryllium::Files::toolbarButton(*button, p)) {
                QProxyStyle::drawControl(CE_ToolButtonLabel, button, p, widget);
                return;
            }
        }
        QProxyStyle::drawComplexControl(control, opt, p, widget);
    }

    void drawPrimitive(PrimitiveElement element, const QStyleOption *opt, QPainter *p,
                       const QWidget *widget) const override
    {
        if (element == PE_PanelItemViewItem && Beryllium::Files::inDolphin()
            && Beryllium::Files::itemPanel(opt, p))
            return;
        if ((element == PE_PanelMenu || element == PE_FrameMenu) && qobject_cast<const QMenu *>(widget)) {
            p->save();
            if (element == PE_PanelMenu)
                p->fillRect(opt->rect, opt->palette.window());
            p->setPen(outline(opt->palette));
            p->setBrush(Qt::NoBrush);
            p->drawRect(opt->rect.adjusted(0, 0, -1, -1));
            p->restore();
            return;
        }
        QProxyStyle::drawPrimitive(element, opt, p, widget);
    }

    void drawControl(ControlElement element, const QStyleOption *opt, QPainter *p,
                     const QWidget *widget) const override
    {
        const auto *it = qstyleoption_cast<const Item *>(opt);
        if (element != CE_MenuItem || !supported(it) || !qobject_cast<const QMenu *>(widget)) {
            QProxyStyle::drawControl(element, opt, p, widget);
            return;
        }
        p->save();
        const auto &r = it->rect;
        const auto &pal = it->palette;
        const MenuMetrics m(*it);
        const bool enabled = it->state.testFlag(State_Enabled);
        const bool active = enabled && it->state.testFlag(State_Selected);
        const bool rtl = it->direction == Qt::RightToLeft;
        const bool section = it->menuItemType == Item::Separator;
        const auto area = [&](int x, int w) {
            return visualRect(it->direction, r, QRect(r.x()+x, r.y(), qMax(0,w), r.height()));
        };
        p->setClipRect(r, Qt::IntersectClip);
        if (section && it->text.isEmpty() && it->icon.isNull()) {
            auto line = outline(pal);
            line.setAlpha(50);
            p->fillRect(r.left()+7, r.center().y(), r.width()-14, 1, line);
            p->restore();
            return;
        }
        p->setRenderHint(QPainter::Antialiasing);
        if (active) {
            p->setPen(Qt::NoPen);
            p->setBrush(pal.highlight());
            p->drawRoundedRect(r, 4, 4);
            p->fillRect(area(0, 3).adjusted(0, 4, 0, -4), QColor("#ffcf39"));
        }
        const auto ink = active ? pal.highlightedText().color()
                          : pal.color(enabled || section ? QPalette::Active : QPalette::Disabled, QPalette::WindowText);
        if (!it->icon.isNull()) {
            const QRect slot = area(10 + m.extraCheck, m.gutter - 20);
            const auto mode = !enabled ? QIcon::Disabled : active ? QIcon::Selected : QIcon::Normal;
            it->icon.paint(p, alignedRect(it->direction, Qt::AlignCenter, QSize(m.icon,m.icon), slot),
                           Qt::AlignCenter, mode, it->checked ? QIcon::On : QIcon::Off);
        }
        if (it->checkType != Item::NotCheckable && it->checked) {
            p->save();
            p->translate(area(9, m.icon).center());
            p->setPen(QPen(ink, 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            if (it->checkType == Item::Exclusive) {
                p->setBrush(ink);
                p->drawEllipse(QPoint(0,0), 3, 3);
            } else {
                p->drawPolyline(QPolygon{QPoint(-5,0), QPoint(-2,3), QPoint(5,-4)});
            }
            p->restore();
        }

        auto f = it->font;
        if (section || it->menuItemType == Item::DefaultItem)
            f.setBold(true);
        p->setFont(f);
        p->setPen(ink);
        const int flags = Qt::AlignVCenter | Qt::TextSingleLine | Qt::AlignAbsolute;
        const auto text = it->text.section('\t', 0, 0);
        const auto shortcut = it->text.section('\t', 1);
        const int reserve = shortcut.isEmpty() ? 0 : qMax(it->reservedShortcutWidth, QFontMetrics(shortcutFont(f)).horizontalAdvance(shortcut));
        const int start = m.gutter + m.extraCheck;
        const QRect label = area(start, r.width()-start-m.end-reserve-(reserve ? 12 : 0));
        const int mnemonic = styleHint(SH_UnderlineShortcut,it,widget) ? Qt::TextShowMnemonic : Qt::TextHideMnemonic;
        p->drawText(label, flags | mnemonic | (rtl ? Qt::AlignRight : Qt::AlignLeft),
                    p->fontMetrics().elidedText(text, Qt::ElideRight, label.width(), mnemonic));
        if (!shortcut.isEmpty()) {
            p->setFont(shortcutFont(f));
            auto muted = ink;
            if (enabled && !active)
                muted.setAlpha(195);
            p->setPen(muted);
            p->drawText(area(r.width()-m.end-reserve,reserve), flags | (rtl ? Qt::AlignLeft : Qt::AlignRight), shortcut);
        }
        if (it->menuItemType == Item::SubMenu) {
            p->translate(area(r.width()-m.end, m.end).center());
            if (rtl) p->scale(-1,1);
            p->setPen(QPen(ink, 1.65, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            p->drawPolyline(QPolygon{QPoint(-2,-4), QPoint(2,0), QPoint(-2,4)});
        }
        p->restore();
    }
};
}

class BerylliumStylePlugin final : public QStylePlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "org.qt-project.Qt.QStyleFactoryInterface" FILE "berylliumstyle.json")
public:
    QStyle *create(const QString &key) override
    {
        return key.compare("Beryllium", Qt::CaseInsensitive) == 0 ? new BerylliumStyle : nullptr;
    }
};

#include "menus.moc"
