"""Generate optional overlays for the A3 board in website/assets/downloads at 22c02ca."""
import csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.font_manager import findfont, FontProperties

HERE = Path(__file__).resolve().parent
PRINT = HERE.parents[2]/'print/Stromnetz'
PRINT.mkdir(parents=True,exist_ok=True)
for font,weight in [('Text','normal'),('Bold','bold')]:
    pdfmetrics.registerFont(TTFont(font,findfont(FontProperties(family='DejaVu Sans',weight=weight))))
ink,muted,teal,white = '#17334A','#40596D','#006D61','#FFFFFF'
countries={'AT':('Österreich',teal),'DE':('Deutschland','#215780'),'PL':('Polen','#893F26')}
with (HERE/'results/lookup.csv').open() as f:
    table={(r['path'],int(r['round'])):r for r in csv.DictReader(f)}
with (HERE/'results/targets.csv').open() as f:
    targets={r['path']:r for r in csv.DictReader(f) if r['path']!='board'}


def rect(x,y,w,h,fill=None,edge=None,lw=.12):
    if fill: pdf.setFillColor(HexColor(fill))
    if edge: pdf.setStrokeColor(HexColor(edge))
    pdf.setLineWidth(lw*mm)
    pdf.rect(x*mm,(297-y-h)*mm,w*mm,h*mm,stroke=bool(edge),fill=bool(fill))


def label(x,y,text,size=9,col=ink,bold=False,align='left',maxwidth=None):
    face='Bold' if bold else 'Text'
    if maxwidth:
        assert pdfmetrics.stringWidth(text,face,size)<=maxwidth*mm,text
    pdf.setFillColor(HexColor(col))
    pdf.setFont(face,size)
    fn={'left':pdf.drawString,'center':pdf.drawCentredString,'right':pdf.drawRightString}[align]
    fn(x*mm,(297-y)*mm-size*.34,text)


def lines(y,items):
    for j,line in enumerate(items):
        label(14,y+5.25*j,line,10,maxwidth=182)


def intro():
    label(14,13,'THE RENOVATION GAME     /     SPIELVARIANTE',9,teal,True)
    label(196,13,'STROMNETZ     •     1 / 3',9,muted,True,'right')
    rect(14,18,182,.5,teal)
    label(14,30,'Wann lohnt sich die Wärmepumpe?',19,ink,True)
    lines(41,['Wählt vor dem Spiel ein Land und entscheidet, wie schnell die Emissionen des Stromnetzes',
              'sinken. Spielt alle vier Runden mit diesem Streifen. Nur die CO₂-Punkte für den Netzbezug',
              'ändern sich. Die grünen Budgetwerte für die Stromrechnung bleiben gleich.'])
    label(14,65,'1    Streifen vorbereiten',12,teal,True)
    lines(74,['Druckt die Seiten 2 und 3 einseitig in Originalgröße (100 %). Prüft die 50-mm-Marken. Schneidet',
              'die zwei Hälften mit derselben Kennung aus. Klebt sie auf der Rückseite ohne Überlappung',
              'zusammen. Die Spalten 17 und 18 liegen an der Naht. Legt den Streifen auf die vier unteren',
              'CO₂-Zeilen des A3-Wertungsbogens. Richtet die Spalten 0 und 35 am Stromnetzbezug aus.'])
    label(14,104,'2    Gemeinsam ein Ziel wählen',12,teal,True)
    lines(113,['Versucht, über alle vier Runden möglichst wenige Punkte zu sammeln und zahlungsfähig zu',
               'bleiben. Ihr könnt wie im Regelheft unter 300 bleiben oder das optionale Ziel auf dem Streifen',
               'verwenden. Bei genau diesem Wert ist das Ziel noch nicht erreicht.'])
    rect(14,131,182,9,ink)
    for x,s in [(17,'Stromnetz'),(53,'Rückgang'),(83,'R1'),(101,'R2'),(119,'R3'),(137,'R4'),(162,'Spielziel')]:
        label(x,135.5,s,9,white,True)
    for i,(path,target) in enumerate(targets.items()):
        country,speed=path.split('_')
        name,col=countries[country]
        y=144.5+8.1*i
        rect(14,y-4.05,182,8.1,'#ECF3F6' if i%2==0 else '#F6F9FB')
        label(17,y,name,9,col,True)
        label(53,y,'schnell' if speed=='fast' else 'langsam',9)
        for j in range(4):
            label(83+18*j,y,table[path,j+1]['intensity'],9)
        label(162,y,'unter '+target['matched'],9,col,True)
    label(14,194,'R1–R4 zeigen die angenommene Stromintensität in g CO₂e/kWh. Auf den Streifen stehen die fertigen Punkte.',8.3,muted,maxwidth=182)
    label(14,206,'3    Zwei Reihenfolgen vergleichen',12,teal,True)
    lines(215,['Nehmt Deutschland und startet ohne Wärmeschutz. Kauft in Runde 2 entweder die dezentrale',
               'Luftwärmepumpe oder die konventionelle Passivhaussanierung (+5). In Runde 3 kauft ihr die',
               'jeweils andere Karte. Für diesen Vergleich sind beide Karten in der gewünschten Runde',
               'verfügbar. Kauft sonst nichts. Welche Reihenfolge spart mehr Punkte?'])
    rect(14,238,182,21,'#E7F4F1')
    label(17,243,'Rechenhilfe für Runde 2',9.4,teal,True)
    label(17,249,'Pumpe zuerst ergibt 26 Einheiten Netzbezug. Dämmung zuerst ergibt 8 Einheiten und 100 Gaspunkte.',8.8,maxwidth=176)
    label(17,254,'Beide Wege enthalten dieselben Einmalpunkte. Vergleicht die Reihenfolgen mit beiden deutschen Streifen.',8.8,maxwidth=176)
    label(14,268,'Bei zufälligen Käufen sind diese Spielziele etwa so oft erreichbar wie im Originalspiel. Sie sind keine Klimaziele.',8.1,muted,maxwidth=182)
    label(14,273,'Andere Strategien können unterschiedlich gut abschneiden. Vergleicht Gruppen mit demselben Stromnetz.',8.1,muted,maxwidth=182)
    label(14,282,'Startwerte aus EU-Kommission, C(2025) 4674, Anhang, Tabelle 5, Jahr 2023. Die späteren Runden sind Szenarien.',8.1,muted,maxwidth=182)
    pdf.showPage()


def overlays(part):
    # The board's 36 columns have a 9 mm pitch. Their centres run from 86.5 to
    # 401.5 mm. The cut between 17 and 18 falls at 244 mm on the original sheet.
    left=part!='right'
    right=part!='left'
    x0=28.25 if part=='all' else (6.75 if left else 16)
    grid=x0+34.5 if left else x0
    start=0 if left else 18
    end=36 if right else 18
    edge=grid+9*(end-start)
    width= edge-x0+(7 if right else 0)
    heading={'left':'Links    /    0–17    /    2 von 3','right':'Rechts    /    18–35    /    3 von 3',
             'all':'Stromnetz    /    CO₂-Punkte für den A3-Wertungsbogen'}[part]
    label(x0,10,heading,10,ink,True)
    check=x0+width-50
    rect(check,10,50,.22,ink)
    for x in (check,check+50):rect(x,8.5,.18,3,ink)
    label(check+25,14.4,'50 mm bei 100 %',8,muted,False,'center')
    for i,(path,choice) in enumerate(targets.items()):
        country,pace=path.split('_')
        col=countries[country][1]
        name=country+' · '+('schnell' if pace=='fast' else 'langsam')
        top=20+i*44.2
        if left:
            rect(x0,top,34.5,42.6,col)
            label(x0+13,top+7,name,8.4,white,True,'center',23)
            label(x0+13,top+16,'Stromnetz',8,white,False,'center')
            label(x0+13,top+26,'Wahlziel',8,white,False,'center')
            label(x0+13,top+34,'< '+choice['matched'],12,white,True,'center')
        for r in range(4):
            mid=top+4.8+11*r
            if left:
                label(x0+30,mid,'R'+str(r+1),8.6,white,True,'center')
            for n in range(start,end):
                x=grid+9*(n-start)
                y=top if r==0 else mid-5.5
                height=10.3 if r in (0,3) else 11
                shade=('#E4EFF4','#F3F8FA') if n//5%2==0 else ('#F1F4F6',white)
                rect(x,y,9,height,shade[r%2],edge='#B3C5CD',lw=.13)
                label(x+4.5,mid-2.45,str(n),5.7,muted,False,'center')
                label(x+4.5,mid+1.55,table[path,r+1][f'g{n}'],9.6,col if n%5==0 else ink,True,'center',8.8)
        if right:
            rect(edge,top,7,42.6,col)
            pdf.saveState()
            pdf.translate((edge+3.5)*mm,(297-top-21.3)*mm)
            pdf.rotate(90)
            label(0,297,name+'    /    18–35' if part=='right' else name,8.1,white,True,'center',40)
            pdf.restoreState()
        rect(x0,top,width,42.6,edge=ink)
    if part=='all':
        label(x0,290,'100 % drucken. Einen Streifen ausschneiden und unter dem grünen Strompreis ausrichten. Kleine Zahl = Netzbezug. Große Zahl = CO₂-Punkte. Das Wahlziel gilt für alle vier Runden zusammen.',8,muted)
    else:
        prompt = ('Am Rand ausschneiden. Kleine Zahl = Netzbezug. Große Zahl = CO₂-Punkte. Das Wahlziel gilt für die ganze Partie.'
                  if left else 'Auflösung für Runde 2 in Deutschland   /   Schnell spart die Pumpe zuerst 15 Punkte, langsam die Dämmung zuerst 34.')
        label(x0,289,prompt,7.8,muted,maxwidth=width)
    pdf.showPage()


if __name__=='__main__':
    for size,w in [('A4',210),('A3',420)]:
        pdf=Canvas(str(PRINT/('Stromnetz_'+size+'.pdf')),pagesize=(w*mm,297*mm),invariant=True)
        pdf.setTitle('The Renovation Game | Stromnetz – '+size)
        pdf.setAuthor('KlimSta')
        if w==210:
            intro()
            overlays('left')
            overlays('right')
        else:
            overlays('all')
        pdf.save()
