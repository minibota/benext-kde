// Side-by-side resource sheet. All app icons, buttons and swatches come from the packages.
void office(QImage &sheet, const QDir &output, const QString &mode, bool dark, const QImage &wall)
{
    QFile file("office/Beryllium" + mode + ".soc");
    if (!file.open(QFile::ReadOnly)) qFatal("Missing office palette");
    QXmlStreamReader xml(&file);
    QList<QColor> palette;
    while (!xml.atEnd()) {
        xml.readNext();
        if (xml.isStartElement() && xml.name() == u"color") {
            QColor swatch(xml.attributes().value("draw:color").toString());
            if (!swatch.isValid()) qFatal("Invalid swatch");
            palette.append(swatch);
        }
    }
    if (xml.hasError() || palette.size() != 40) qFatal("Incomplete palette");

    QPainter desk(&sheet);
    desk.translate(dark ? 756 : 0,0);
    desk.setClipRect(0,0,756,sheet.height());
    desk.drawImage(-350,0,wall);
    window(desk,{32,32,692,722},"Beryllium " + mode + "  ·  Ofimática",{true,dark},[&](QPainter &p,QSize size){
        const int w = size.width();
        p.fillRect(QRect(QPoint(),size),palette[1]);
        const QStringList apps{"Writer","Calc","Impress","Draw","Base","Math"};
        const QStringList buttons{"adddirect","open","save","exportdirecttopdf","print","",
                                  "cut","copy","paste","","undo","redo","","bold","italic","underline",
                                  "","inserttable","insertgraphic","spelling"};
        for (int k = 0; k < 2; ++k) {
            const int y = k*224;
            const QString family = k ? "openoffice" : "libreoffice";
            p.setPen(palette[2]);
            p.setFont(font(19,true));
            p.drawText(24,y+34,k ? "Apache OpenOffice" : "LibreOffice");
            p.setPen(palette[3]);
            p.setFont(font(14));
            p.drawText(QRect(0,y+14,w-24,28), Qt::AlignVCenter|Qt::AlignRight,
                       k ? "Botones importables   ·   26 px" : "Extensión OXT   ·   24 px");
            for (int i=0; i<apps.size(); ++i) {
                const int x=(2*i+1)*(w-34)/12+17;
                icon(p,family+"-"+apps[i].toLower(),x-36,y+53,72);
                p.setPen(palette[2]);
                p.setFont(font(15));
                p.drawText(QRect(x-48,y+128,96,24), Qt::AlignCenter, apps[i]);
            }
            p.fillRect(0,y+166,w,57,palette[0]);
            p.fillRect(0,y+165,w,1,palette[4]);
            p.fillRect(0,y+223,w,1,palette[4]);
            int x = (w-16*36-4*15)/2;
            for (const auto &name: buttons) {
                if (name.isEmpty()) {
                    p.fillRect(x+7,y+181,1,27,palette[4]);
                    x += 15;
                    continue;
                }
                const auto image = load((k ? "office/OpenOffice/"+mode+"/26/" :
                    output.filePath("office-"+mode+"/lc_")) + name + ".png");
                p.drawImage(x+18-image.width()/2,y+194-image.height()/2,image);
                x+=36;
            }
        }
        p.setPen(palette[2]);
        p.setFont(font(19,true));
        p.drawText(24,487,"Paleta de documento");
        p.setPen(palette[3]);
        p.setFont(font(14));
        p.drawText(QRect(0,467,w-24,28),Qt::AlignRight|Qt::AlignVCenter,"40 colores   ·   SOC");
        for (int i=0; i<palette.size(); ++i) {
            p.setPen(QPen(QColor(132,139,145,98),1));
            p.setBrush(palette[i]);
            p.drawRoundedRect(QRectF(25.5+64*(i%10),509.5+42*(i/10),56,34),4,4);
        }
    });
}
