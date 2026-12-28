#pragma once

#include <QCoreApplication>
#include <QPainter>
#include <QStyleOptionToolButton>
#include <QStyleOptionViewItem>
#include <QToolBar>
#include <QWidget>

namespace Beryllium::Files {
// KItemListWidget paints its selection on a graphics viewport. KFilePlacesView
// and regular dialogs use different states and keep the platform's selection.
inline bool inDolphin()
{
    return QCoreApplication::applicationName().compare(QStringLiteral("dolphin"), Qt::CaseInsensitive) == 0;
}

inline bool itemPanel(const QStyleOption *option, QPainter *p)
{
    const auto *item = qstyleoption_cast<const QStyleOptionViewItem *>(option);
    if (!item || !item->state.testFlag(QStyle::State_Item)
        || !item->state.testFlag(QStyle::State_Enabled) || !item->showDecorationSelected
        || item->viewItemPosition != QStyleOptionViewItem::OnlyOne)
        return false;
    const bool selected = item->state.testFlag(QStyle::State_Selected);
    if (!selected && !item->state.testFlag(QStyle::State_MouseOver))
        return false;
    const QRect r = item->rect;
    if (r.width() < 12 || r.height() < 12)
        return false;

    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    p->setClipRect(r, Qt::IntersectClip);
    auto highlight = item->palette.highlight().color();
    auto edge = highlight;
    if (selected) {
        edge = edge.darker(114);
    } else {
        highlight.setAlpha(32);
        edge.setAlpha(148);
    }
    p->setPen(QPen(edge, 1));
    p->setBrush(highlight);
    p->drawRoundedRect(QRectF(r).adjusted(.5,.5,-.5,-.5), 4, 4);
    if (selected) {
        // The narrow edge leaves the text, preview and corner badges unobstructed.
        const QRect marker = QStyle::visualRect(item->direction, r,
            QRect(r.left()+1, r.top()+4, 3, r.height()-8));
        p->setPen(Qt::NoPen);
        p->setBrush(QColor("#ffcf39"));
        p->drawRoundedRect(marker, 1.5, 1.5);
    }
    p->restore();
    return true;
}

inline bool toolbarButton(const QStyleOptionToolButton &button, QPainter *p)
{
    const auto &s = button.state;
    const bool down = s.testFlag(QStyle::State_Sunken);
    const bool checked = s.testFlag(QStyle::State_On);
    if (!s.testFlag(QStyle::State_Enabled) || !s.testFlag(QStyle::State_AutoRaise)
        || (!checked && !down && !s.testFlag(QStyle::State_MouseOver))
        || button.features.testFlag(QStyleOptionToolButton::HasMenu)
        || button.features.testFlag(QStyleOptionToolButton::MenuButtonPopup)
        || button.toolButtonStyle != Qt::ToolButtonIconOnly || button.icon.isNull())
        return false;
    p->save();
    p->setRenderHint(QPainter::Antialiasing);
    auto fill = button.palette.highlight().color();
    fill.setAlpha(down ? 68 : checked ? 46 : 26);
    auto edge = button.palette.highlight().color();
    edge.setAlpha(checked || down ? 196 : 100);
    const QRectF r = QRectF(button.rect).adjusted(1.5,1.5,-1.5,-1.5);
    p->setBrush(fill);
    p->setPen(QPen(edge, 1));
    p->drawRoundedRect(r, 4, 4);
    if (checked) {
        p->setPen(QPen(QColor("#ffcf39"), 2.5, Qt::SolidLine, Qt::RoundCap));
        p->drawLine(QPointF(r.left()+5,r.bottom()-1), QPointF(r.right()-5,r.bottom()-1));
    }
    p->restore();
    return true;
}
} // namespace Beryllium::Files
