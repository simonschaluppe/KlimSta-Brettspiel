"""Rebuild all notebook figures from the archived aggregate tables, offline."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'
INK, MUTED, LINE = '#182F43', '#496175', '#CEDAE1'
TEAL, RUST, PURPLE = '#007970', '#BB4A25', '#6E4B90'
SEQ = LinearSegmentedColormap.from_list('sea', ['#f5f2e7','#a8ddd1','#40ada6','#147688','#133b60'])
DIV = LinearSegmentedColormap.from_list('order', ['#983516','#e58b60','#fbf7f0','#54b9a7','#005f63'])
NORM = Normalize(0,100)
PACE = {'fast':'Schneller Rückgang', 'slow':'Langsamer Rückgang'}
RULES = dict(random='Zufall',insulator='Dämmung',electrician='Netzbezug',
             people_pleaser='Komfort',decarbonizer='CO₂',budget_check='CO₂ + Budget')
CONTROL = 'budget_check'
PAIR = "pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil'"


def load():
    dfs = {}
    for name in ['countries','paths','runs','paired','goals','thresholds','orders']:
        filename = 'orders.csv.gz' if name=='orders' else name+'.csv'
        dfs[name] = pd.read_csv(HERE/'results'/filename)
    dfs['countries'] = dfs['countries'].set_index('iso').sort_values('intensity')
    return dfs


def canvas(width, height, title, sub):
    fig = plt.figure(figsize=(width,height),facecolor='white')
    fig.text(.035,1-.28/height,title,weight='bold',size=17,va='top',color=INK)
    fig.text(.035,1-.66/height,sub,va='top',size=10.4,color=MUTED)
    return fig


def save(fig, name, note):
    fig.text(.035,.18/fig.get_figheight(),note,va='bottom',size=9.2,color=MUTED,linespacing=1.5)
    file = OUT/(name+'.png')
    fig.savefig(file,dpi=155,facecolor='white')
    plt.close(fig)
    return file


def clean(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=5, labelcolor=INK)


def ink(color):
    return 'white' if np.dot(color[:3],[.21,.72,.07]) < .54 else INK


def cellgrid(ax, m, labels, cmap, norm, fmt, gap=.65):
    ax.imshow(m,cmap=cmap,norm=norm,aspect='auto',interpolation='nearest')
    ax.set_xticks(range(len(labels)),labels,fontsize=9)
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(len(labels)+1)-.5,minor=True)
    ax.set_yticks(np.arange(len(m)+1)-.5,minor=True)
    ax.grid(which='minor',color='white',linewidth=gap)
    ax.tick_params(which='minor',length=0)
    for (i,j), v in np.ndenumerate(m):
        if np.isnan(v):
            ax.text(j,i,'Budget fehlt*',ha='center',va='center',color=PURPLE,fontsize=9)
        else:
            ax.text(j,i,fmt(v),ha='center',va='center',color=ink(cmap(norm(v))),fontsize=9)
    clean(ax)


def strategy(d, step='grid'):
    c = d['countries']
    runs = d['runs'].query('step==@step')
    title = 'Welche Strategien erreichen das Spielziel?' if step=='grid' else 'Welche Strategie führt unter den Länderbedingungen?'
    sub = 'Nur das Stromnetz variiert.' if step=='grid' else 'Strommix, Heizgradtage und PV-Ertrag variieren.'
    fig = canvas(14,11,title,sub+' Anteil aller Starts mit vier finanzierten Runden und weniger als 300 Punkten in %.')
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.12+.435*n,.071,.416,.787])
        m = runs[runs.pace==pace].pivot(index='iso',columns='rule',values='pct').loc[c.index,list(RULES)]
        ax.set_title(title,pad=30,size=13,color=INK,weight='bold')
        cellgrid(ax,m.to_numpy(),list(RULES.values()),SEQ,NORM,
                 lambda x:'<1' if 0<x<.5 else ('>99' if 99.5<=x<100 else f'{x:.0f}'))
        if n==0:
            ax.set_yticks(range(27),[f'{iso}    {f:3.0f}' for iso,f in c.intensity.items()],
                          family='monospace',size=9.6)
            ax.text(-.06,1.016,'Land   Netz',ha='right',transform=ax.transAxes,size=9,color=INK)
        else:
            ax.set_yticks([])
    return save(fig,'01_grid' if step=='grid' else '06_strategies','Netz = Startwert in g CO₂e/kWh, aufsteigend sortiert. Gleiche 10.000 Kartenfolgen je Feld. Dunkler bedeutet höhere Zielquote.\nCO₂ + Budget prüft vor jeder Maßnahme zusätzlich, ob die aktuelle Runde finanzierbar bleibt.')


def timing(d):
    c = d['countries']
    tab = d['orders'].query(PAIR+" and step=='climate' and second==first+1")
    fig = canvas(12.4,10.6,'Wann lohnt sich die Wärmepumpe vor der Dämmung?',
                 'Vorteil in Punkten bei denselben zwei Karten. Die Spalten zeigen die beiden Kaufrunden. Alle anderen Käufe entfallen.')
    norm = TwoSlopeNorm(0,-210,150)
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.14+.424*n,.115,.39,.735])
        m = tab[tab.pace==pace].pivot(index='iso',columns='first',values='saved').loc[c.index]
        ax.set_title(title,pad=29,size=12.8,color=INK,weight='bold')
        cellgrid(ax,m.to_numpy(),['R1 → R2','R2 → R3','R3 → R4'],DIV,norm,
                 lambda x:f'{x:+.0f}' if x else '0')
        if not n:
            ax.set_yticks(range(27),[f'{iso}    {f:3.0f}' for iso,f in c.intensity.items()],
                          family='monospace',size=9.6)
            ax.text(-.06,1.016,'Land   Netz',ha='right',transform=ax.transAxes,size=9,color=INK)
        else:
            ax.set_yticks([])
    fig.text(.14,.071,'−   Dämmung zuerst spart Punkte',color=RUST,weight='bold',size=11)
    fig.text(.564,.071,'+   Wärmepumpe zuerst spart Punkte',color=TEAL,weight='bold',size=11)
    return save(fig,'03_order','Dezentrale Luftwärmepumpe (COP 2) und konventionelle Passivhaussanierung (+5). 0 = Gleichstand.\nNetz = Startwert in g CO₂e/kWh. * Nach dem WP-Kauf reicht das Budget in Runde 2 nicht für die Dämmung.')


def scatter(d):
    c = d['countries']
    tab = d['orders'].query(PAIR+" and step=='climate' and first==2 and second==3")
    fig = canvas(13.6,6.6,'Wärmebedarf und Strommix im Ländervergleich',
                 'Kauf in Runde 2 und 3. Die Farbe zeigt, welche Reihenfolge weniger Punkte verursacht. Jede Markierung steht für ein Land.')
    offsets = {'FI':(5,-9),'SE':(6,1),'LV':(6,1),'SI':(-17,5),'HU':(4,-11),'SK':(-12,7),
               'BE':(-19,-8),'NL':(5,-7),'LU':(-13,-12),'RO':(7,7),'IE':(5,1),'DE':(-7,10),
               'BG':(6,-7),'GR':(-20,0),'FR':(5,2),'EE':(6,1),'CY':(-19,4),'CZ':(4,5)}
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.078+.468*n,.235,.414,.55])
        ax.set_title(title,size=13,color=INK,weight='bold',pad=14)
        ax.set(xlim=(-15,710),ylim=(100,5650),xticks=range(0,701,100),yticks=range(1000,5501,1000))
        ax.grid(color=LINE,alpha=.64,linewidth=.7)
        threshold = [400,250][n]
        ax.axvline(threshold,color=MUTED,ls='--',lw=1.1)
        ax.text(threshold+12,5250,f'{threshold} g/kWh',color=MUTED,size=9)
        m = tab[tab.pace==pace].set_index('iso')
        for iso,row in c.iterrows():
            v = m.loc[iso,'saved']
            col = TEAL if v>0 else RUST if v<0 else PURPLE
            ax.scatter(row.intensity,row.hdd,s=65,color=col,edgecolor='white',linewidth=.9,zorder=3)
            ax.annotate(iso,(row.intensity,row.hdd),xytext=offsets.get(iso,(5,3)),
                        textcoords='offset points',color=INK,weight='bold',size=8.5)
        ax.set_xlabel('Strommix zu Beginn  ·  g CO₂e/kWh',labelpad=9,color=INK)
        if not n:
            ax.set_ylabel('Heizgradtage pro Jahr',labelpad=12,color=INK)
        else:
            ax.set_yticklabels([])
        clean(ax)
    for x,col,label in [(.08,TEAL,'●  Wärmepumpe zuerst'),(.34,RUST,'●  Dämmung zuerst'),(.59,PURPLE,'●  Gleichstand')]:
        fig.text(x,.099,label,color=col,weight='bold',size=10.4)
    return save(fig,'02_climate','Gestrichelt ist die rechnerische Grenze ohne Rundung. Bei einem COP von 2 und +5 Wärmeschutz liegt sie in Runde 2 bei 200 g CO₂e/kWh.\nBeide Wärmemengen skalieren mit demselben Klimafaktor. Er verändert die Höhe des Vorteils, die Grenze verschiebt sich nur durch Rundung.')


def effects(d):
    c = d['countries']
    tab = d['paired'].query('rule==@CONTROL')
    fig = canvas(13,10,'Wie stark verändern Klima und PV-Ertrag die Zielquote?',
                 'CO₂ + Budget, unter 300 Punkten. Differenz in Prozentpunkten beim Hinzufügen eines Länderparameters. Die Achsen haben verschiedene Skalen.')
    for n,(contrast,title,span,ticks) in enumerate([
            ('climate-common','Wärmebedarf relativ zu Österreich',(-25,82),[-20,0,20,40,60,80]),
            ('pv-climate','PV-Ertrag relativ zu Österreich',(-3,7),[-2,0,2,4,6])]):
        ax = fig.add_axes([.09+.475*n,.128,.39,.713])
        ax.set_title(title,size=12.4,weight='bold',color=INK,pad=14)
        y = np.arange(len(c))
        ax.set(xlim=span,xticks=ticks,ylim=(26.65,-.65))
        ax.set_yticks(y,c.index,fontsize=9.4)
        ax.axvline(0,color=INK,lw=1)
        ax.grid(axis='y',color=LINE,lw=.5,alpha=.8)
        ax.grid(axis='x',color=LINE,lw=.7)
        for pace,offset,col in [('fast',-.17,TEAL),('slow',.17,RUST)]:
            x = tab[(tab.contrast==contrast)&(tab.pace==pace)].set_index('iso').loc[c.index]
            ax.hlines(y+offset,0,x.pp,color=col,lw=1.2,alpha=.65)
            ax.errorbar(x.pp,y+offset,xerr=x.hi-x.pp,fmt='o',ms=4.2,elinewidth=1.6,
                        color=col,markeredgewidth=0,label=PACE[pace])
        clean(ax)
        ax.set_xlabel('Änderung in Prozentpunkten',color=INK,labelpad=7)
    fig.text(.09,.052,'●  Schneller Rückgang',color=TEAL,weight='bold',size=10)
    fig.text(.37,.052,'●  Langsamer Rückgang',color=RUST,weight='bold',size=10)
    return save(fig,'04_effects','Striche an den Punkten zeigen paarweise 95-%-Monte-Carlo-Intervalle aus 10.000 Angeboten. Klima und PV werden nacheinander geändert.')


def maps(d):
    geo = json.loads((HERE/'inputs/map.json').read_text())
    tab = d['runs'].query("step=='pv' and rule==@CONTROL")
    fig = canvas(13.2,7.75,'Wie oft gelingt die Sanierung unter 300 Punkten?',
                 'CO₂ + Budget mit nationalem Strommix, Wärmebedarf und PV-Ertrag. Jedes Land spielt dieselben 10.000 Kartenfolgen je Pfad.')
    centers = dict(AT=(4600,2743), BE=(3900,3054), BG=(5555,2305), HR=(4855,2525), CY=(6435,1700),
        CZ=(4700,2985),DK=(4270,3685), EE=(5210,4055), FI=(5110,4500), FR=(3670,2680),
        DE=(4335,3165),GR=(5410,1910), HU=(5030,2710), IE=(3105,3510), IT=(4545,2230),
        LV=(5280,3840), LT=(5180,3655), LU=(4045,2975), MT=(4725,1438), NL=(4030,3265),
        PL=(4955,3250), PT=(2800,2015), RO=(5470,2665), SK=(5030,2880), SI=(4695,2575),
        ES=(3300,2023), SE=(4555,4210))
    callouts = dict(LU=(3810,2860),MT=(4930,1420),CY=(6450,1500),SI=(4500,2450),HR=(5020,2260))
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.03+.482*n,.167,.456,.655])
        ax.set_title(title,pad=10,color=INK,size=13,weight='bold')
        ax.set(xlim=(2490,6700),ylim=(1230,5550),aspect='equal')
        ax.set_axis_off()
        ax.add_collection(PolyCollection(geo['background'],facecolors='#e8edf0',edgecolors='white',lw=.5))
        values = tab[tab.pace==pace].set_index('iso').pct
        for iso,v in values.items():
            ax.add_collection(PolyCollection(geo[iso],facecolors=[SEQ(NORM(v))],edgecolors='white',lw=.68))
        for iso,(x,y) in centers.items():
            if iso in callouts:
                ax.scatter(x,y,s=32,color=SEQ(NORM(values[iso])),edgecolor='white',lw=.7,zorder=3)
                ax.annotate(iso,(x,y),xytext=callouts[iso],size=8.3,ha='center',va='center',
                    color=INK,weight='bold',bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none'),
                    arrowprops=dict(arrowstyle='-',lw=.8,color=INK))
            else:
                ax.text(x,y,iso,ha='center',va='center',weight='bold',fontsize=8.2,
                        color=ink(SEQ(NORM(values[iso]))),
                        bbox=dict(boxstyle='round,pad=.1',fc=SEQ(NORM(values[iso])),ec='none'))
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=NORM,cmap=SEQ),cax=fig.add_axes([.28,.116,.44,.021]),
                      orientation='horizontal',format=PercentFormatter(100))
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0,color=INK,labelsize=9)
    return save(fig,'05_map','Anteil aller Starts einschließlich Budgetausfällen. Grau markiert Länder außerhalb der EU-27. Kartenausschnitt Europa, Natural Earth 1:50 Mio.\nDie Werte beschreiben dieselbe Spielstrategie unter verschiedenen Bedingungen. Sie sind keine Prognose für den nationalen Gebäudebestand.')


def budgets(d):
    tab = d['goals'].query("sample=='check'")
    fig = canvas(13.1,7.7,'Was ändert die Wahl des CO₂-Ziels?',
                 'Zielquoten auf 10.000 separaten Kartenfolgen. Jeder Punkt steht für ein Land. Die Raute zeigt den Median der 27 Länder.')
    labels = {'fixed_72':'< 72','fixed_196':'< 196','printed':'< 300','fixed_320':'< 320',
              'relative':'Relativ','matched':'Kalibriert'}
    for n, rule in enumerate(('random','insulator','budget_check')):
        ax = fig.add_axes([.107+.297*n,.212,.263,.58])
        ax.set_title(RULES[rule],weight='bold',size=13,pad=14,color=INK)
        ax.set(xlim=(-2,102),ylim=(5.57,-.57),xticks=[0,25,50,75,100])
        ax.set_yticks(range(6),list(labels.values()) if not n else ['']*6)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.grid(axis='x',color=LINE,lw=.8)
        ax.axhspan(1.54,2.46,color='#e9f1f5')
        if rule=='random':
            ax.axvline(32.42,color=PURPLE,ls='--',lw=1.3)
        for i,kind in enumerate(labels):
            for pace,offset,col in [('fast',-.16,TEAL),('slow',.16,RUST)]:
                x = tab[(tab.target==kind)&(tab.rule==rule)&(tab.pace==pace)].pct.to_numpy()
                y = i+offset
                ax.plot([min(x),max(x)],[y,y],color=col,lw=1,alpha=.4)
                ax.scatter(x,y+.051*np.sin(np.arange(len(x))*5),color=col,s=15,alpha=.55,zorder=3,lw=0)
                ax.scatter(np.median(x),y,marker='D',s=48,facecolor=col,edgecolor='white',lw=1,zorder=4)
        clean(ax)
    fig.text(.108,.131,'●  Schneller Rückgang',color=TEAL,weight='bold',size=10)
    fig.text(.374,.131,'●  Langsamer Rückgang',color=RUST,weight='bold',size=10)
    fig.text(.64,.131,'┄  Referenz für Zufall (32,42 %)',color=PURPLE,weight='bold',size=10)
    return save(fig,'07_budgets','Blau hinterlegt ist das gedruckte Spielziel. Relativ = rund 35,8 % des unsanierten Punktestands. Kalibriert = Annäherung an die Referenzquote für Zufall.\n72, 196 und 320 sind alternative Punkteschwellen. Die Spielbilanz bildet keine vollständige Lebenszyklusanalyse ab.')


def render():
    OUT.mkdir(exist_ok=True)
    data = load()
    return [strategy(data),scatter(data),timing(data),effects(data),maps(data),strategy(data,'pv'),budgets(data)]


if __name__=='__main__':
    render()
