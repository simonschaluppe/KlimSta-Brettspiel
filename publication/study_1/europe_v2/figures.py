"""Rebuild all notebook figures from the archived aggregate tables, offline."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.ticker import MaxNLocator

HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'
INK, MUTED, LINE = '#182F43', '#496175', '#CEDAE1'
TEAL, RUST, PURPLE = '#007970', '#BB4A25', '#6E4B90'
SEQ = LinearSegmentedColormap.from_list('sea', ['#f5f2e7','#a8ddd1','#40ada6','#147688','#133b60'])
DIV = LinearSegmentedColormap.from_list('order', ['#983516','#e58b60','#fbf7f0','#54b9a7','#005f63'])

OLD = HERE.parent / 'europe_v1'
PACE = {'fast':'Fast grid decarbonisation','slow':'Slow grid decarbonisation'}
RULES = dict(horizon='Horizon',value='Points per cost',fabric='Insulate first',pair='Card pairs')
CONTROLS = dict(random='Random', insulator='Protection', electrician='Grid only',
                people_pleaser='Comfort only',decarbonizer='Carbon only',budget_check='One-round check')
PAIR = "pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil'"


def load():
    data = {n:pd.read_csv(HERE/'results'/(n+'.csv')) for n in
            ('countries','paths','runs','paired','effects','pooled')}
    data['screen'] = data['countries'].set_index('iso')
    data['countries'] = data['screen'].query('included').sort_values('intensity')
    orders = pd.read_csv(OLD/'results/orders.csv.gz')
    data['orders'] = orders[orders.iso.isin(data['countries'].index)]
    return data


def canvas(width, height, title, sub):
    fig = plt.figure(figsize=(width,height),facecolor='white')
    fig.text(.035,1-.28/height,title,weight='bold',size=17,va='top',color=INK)
    fig.text(.035,1-.66/height,sub,va='top',size=10.4,color=MUTED)
    return fig


def save(fig, name, note):
    fig.text(.035,.18/fig.get_figheight(),note,va='bottom',size=9.2,color=MUTED,linespacing=1.5)
    file = OUT/(name+'.png')
    file.parent.mkdir(exist_ok=True)
    fig.savefig(file,dpi=145,facecolor='white')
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
            ax.text(j,i,'No funds*',ha='center',va='center',color=PURPLE,fontsize=9)
        else:
            ax.text(j,i,fmt(v),ha='center',va='center',color=ink(cmap(norm(v))),fontsize=9)
    clean(ax)


def timing(d):
    c = d['countries']
    tab = d['orders'].query(PAIR+" and step=='climate' and second==first+1")
    fig = canvas(12.4,10.6,'When does the heat pump beat insulation as the first purchase?',
                 'CO₂ points saved by buying the pump first. Columns show the two purchase rounds. No other cards are played.')
    norm = TwoSlopeNorm(0,-210,150)
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.14+.424*n,.115,.39,.735])
        m = tab[tab.pace==pace].pivot(index='iso',columns='first',values='saved').loc[c.index]
        ax.set_title(title,pad=29,size=12.8,color=INK,weight='bold')
        cellgrid(ax,m.to_numpy(),['R1 → R2','R2 → R3','R3 → R4'],DIV,norm,
                 lambda x:f'{x:+.0f}' if x else '0')
        if not n:
            ax.set_yticks(range(len(c)),[f'{iso}    {f:3.0f}' for iso,f in c.intensity.items()],
                          family='monospace',size=9.6)
            ax.text(-.06,1.016,'ISO    Grid',ha='right',transform=ax.transAxes,size=9,color=INK)
        else:
            ax.set_yticks([])
    fig.text(.14,.071,'−   Insulation first saves points',color=RUST,weight='bold',size=11)
    fig.text(.564,.071,'+   Heat pump first saves points',color=TEAL,weight='bold',size=11)
    return save(fig,'03_order','Decentralised air-source heat pump (COP 2) and conventional passive-house insulation (+5). Zero indicates a tie.\nGrid = initial g CO₂e/kWh. * Buying the pump first leaves too little money for insulation in round 2.')


def scatter(d):
    c = d['countries']
    tab = d['orders'].query(PAIR+" and step=='climate' and first==2 and second==3")
    fig = canvas(13.6,6.6,'The grid determines the break-even point for this pair',
                 'One dot per country. The lower-scoring order for purchases in rounds 2 and 3 is shown in colour.')
    offsets = {'FI':(5,-9),'SE':(6,1),'LV':(6,1),'SI':(-17,5),'HU':(4,-11),'SK':(-12,7),
               'BE':(-19,-8),'NL':(5,-7),'LU':(-13,-12),'RO':(7,7),'IE':(5,1),'DE':(-7,10),
               'BG':(6,-7),'GR':(-20,0),'FR':(5,2),'EE':(6,1),'CY':(-19,4),'CZ':(4,5)}
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.078+.468*n,.235,.414,.55])
        ax.set_title(title,size=13,color=INK,weight='bold',pad=14)
        ax.set(xlim=(-15,680),ylim=(800,5650),xticks=range(0,601,100),yticks=range(1000,5501,1000))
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
        ax.set_xlabel('Initial grid intensity  ·  g CO₂e/kWh',labelpad=9,color=INK)
        if not n:
            ax.set_ylabel('Annual heating degree days',labelpad=12,color=INK)
        else:
            ax.set_yticklabels([])
        clean(ax)
    for x,col,label in [(.08,TEAL,'●  Heat pump first'),(.34,RUST,'●  Insulation first'),(.59,PURPLE,'●  Tie')]:
        fig.text(x,.099,label,color=col,weight='bold',size=10.4)
    return save(fig,'02_climate','The dashed lines give the initial grid intensity that reaches 200 g CO₂e/kWh in round 2, ignoring rounding.\nHeating degree days scale both heat loads. They change the size of the advantage, while rounding can change a close decision.')


def effects(d):
    c = d['countries']
    tab = d['effects'].query("rule=='horizon'")
    fig = canvas(13,10,'How much do heat demand and PV yield change the score?',
                 'Mean change for Horizon on identical deals. Negative values mean fewer CO₂ points. The two panels have different scales.')
    for n,(contrast,title) in enumerate([
            ('climate-common','Local heat demand'),
            ('pv-climate','Local PV yield')]):
        ax = fig.add_axes([.09+.475*n,.128,.39,.713])
        ax.set_title(title,size=12.4,weight='bold',color=INK,pad=14)
        y = np.arange(len(c))
        ax.set_ylim(len(c)-.35,-.65)
        ax.xaxis.set_major_locator(MaxNLocator(6))
        ax.set_yticks(y,c.index,fontsize=9.4)
        ax.axvline(0,color=INK,lw=1)
        ax.grid(axis='y',color=LINE,lw=.5,alpha=.8)
        ax.grid(axis='x',color=LINE,lw=.7)
        for pace,offset,col in [('fast',-.17,TEAL),('slow',.17,RUST)]:
            x = tab[(tab.contrast==contrast)&(tab.pace==pace)].set_index('iso').loc[c.index]
            ax.hlines(y+offset,0,x.delta,color=col,lw=1.2,alpha=.65)
            ax.errorbar(x.delta,y+offset,xerr=x.hi-x.delta,fmt='o',ms=4.2,elinewidth=1.6,
                        color=col,markeredgewidth=0,label=PACE[pace])
        clean(ax)
        ax.set_xlabel('Change in CO₂ points',color=INK,labelpad=7)
    fig.text(.09,.052,'●  Fast grid path',color=TEAL,weight='bold',size=10)
    fig.text(.37,.052,'●  Slow grid path',color=RUST,weight='bold',size=10)
    return save(fig,'04_effects','Whiskers show paired 95% Monte Carlo intervals. Heat demand is varied first. PV yield is added with local heat demand already in place.')


def maps(d):
    geo = json.loads((OLD/'inputs/map.json').read_text())
    tab = d['runs'].query("step=='pv' and rule=='horizon'")
    fig = canvas(13.2,7.75,'Four-round CO₂ scores across the 25 heating scenarios',
                 'Mean points for Horizon with the local grid, heating degree days and PV yield. Lower scores are better.')
    norm = Normalize(-50,50*np.ceil(tab["mean"].max()/50))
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
        values = tab[tab.pace==pace].set_index('iso')['mean']
        for iso in ('CY','MT'):
            ax.add_collection(PolyCollection(geo[iso],facecolors='#e8edf0',edgecolors='white',lw=.5))
        for iso,v in values.items():
            ax.add_collection(PolyCollection(geo[iso],facecolors=[SEQ(norm(v))],edgecolors='white',lw=.68))
        for iso,(x,y) in centers.items():
            if iso not in values.index:
                continue
            if iso in callouts:
                ax.scatter(x,y,s=32,color=SEQ(norm(values[iso])),edgecolor='white',lw=.7,zorder=3)
                ax.annotate(iso,(x,y),xytext=callouts[iso],size=8.3,ha='center',va='center',
                    color=INK,weight='bold',bbox=dict(boxstyle='round,pad=.15',fc='white',ec='none'),
                    arrowprops=dict(arrowstyle='-',lw=.8,color=INK))
            else:
                ax.text(x,y,iso,ha='center',va='center',weight='bold',fontsize=8.2,
                        color=ink(SEQ(norm(values[iso]))),
                        bbox=dict(boxstyle='round,pad=.1',fc=SEQ(norm(values[iso])),ec='none'))
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=SEQ),cax=fig.add_axes([.28,.116,.44,.021]),
                      orientation='horizontal')
    cb.set_ticks([-50,0,100,200,300,400,500])
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0,color=INK,labelsize=9)
    return save(fig,'05_map','Darker shading indicates more CO₂ points. Grey areas are outside the comparison, including Cyprus and Malta. Boundaries from Natural Earth.\nAll 10,000 deals per country and path finish under this rule. The game places the same building in each setting.')


def grid_scores(d):
    c = d['countries']
    r = d['runs'].query("step=='grid' and rule=='horizon'")
    fig = canvas(12.8,9.3,'How far does the grid alone move the score?',
                 'Horizon, printed heating tables. Dots show mean CO₂ points and lines span the 10th to 90th percentiles across 10,000 deals.')
    left = np.floor(r.p10.min()/50)*50-12
    right = np.ceil(r.p90.max()/50)*50+20
    for i,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.135+i*.425,.122,.39,.71])
        data = r[r.pace==pace].set_index('iso').loc[c.index]
        y = np.arange(len(c))
        colour = (TEAL,RUST)[i]
        ax.set_title(title,pad=12,color=INK,weight='bold',size=12)
        ax.set(ylim=(len(c)-.35,-.65),xlim=(left,right))
        ax.axvline(0,color=INK,lw=.8)
        ax.grid(axis='x',color=LINE,lw=.55)
        ax.hlines(y,data.p10,data.p90,lw=2.6,color=colour,alpha=.43)
        ax.scatter(data['mean'],y,color=colour,s=28,zorder=3)
        if i==0:
            ax.set_yticks(y,[f'{iso}    {f:3.0f}' for iso,f in c.intensity.items()],
                          family='monospace',size=9.6)
            ax.text(-.06,1.016,'ISO    Grid',ha='right',transform=ax.transAxes,size=9,color=INK)
        else:
            ax.set_yticks(y,c.index,size=9.4)
        ax.set_xlabel('CO₂ points after four rounds',labelpad=8,color=INK)
        clean(ax)
    return save(fig,'01_grid','Grid = initial intensity in g CO₂e/kWh. Lower scores are better. The ranges describe variation across offers.\nOperating and installation credits can take a game score below zero.')


def strategies(d):
    c = d['countries']
    x = d['runs'].query("step=='pv' and rule in @RULES.keys()")
    fig = canvas(13.2,10.4,'How many CO₂ points do the four planning rules score?',
                 'Mean four-round totals with local heat demand and PV yield. All four rules complete all deals. Lighter cells indicate lower scores.')
    norm = Normalize(-50,50*np.ceil(x['mean'].max()/50))
    for n,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.114+.44*n,.09,.414,.758])
        m = x[x.pace==pace].pivot(index='iso',columns='rule',values='mean').loc[c.index,list(RULES)]
        ax.set_title(title,pad=30,size=13,color=INK,weight='bold')
        cellgrid(ax,m.to_numpy(),list(RULES.values()),SEQ,norm,lambda v:f'{v:.0f}')
        if n==0:
            ax.set_yticks(range(len(c)),[f'{iso}    {f:3.0f}' for iso,f in c.intensity.items()],
                          family='monospace',size=9.6)
            ax.text(-.06,1.016,'ISO    Grid',ha='right',transform=ax.transAxes,size=9,color=INK)
        else:
            ax.set_yticks([])
    return save(fig,'06_strategies','Grid = initial intensity in g CO₂e/kWh. Display values round to the nearest point. Each cell represents 10,000 deals.\nHorizon checks funding to the end of the game. The other rules add cost efficiency, a pump prerequisite or a two-card search.')


def savings(d):
    c = d['countries']
    ref = d['paired'].query("rule=='pair' and step in ('pv','check')")
    fig = canvas(12.8,9.3,'When does looking one card further help?',
                 'CO₂ points saved by Card pairs relative to Horizon on the same deals. Positive values favour Card pairs.')
    left = min(0,-ref.hi.max())-1
    right = max(0,-ref.lo.min())+1
    for i,(pace,title) in enumerate(PACE.items()):
        ax = fig.add_axes([.084+i*.47,.14,.407,.69])
        y = np.arange(len(c))
        ax.set_title(title,pad=12,color=INK,weight='bold',size=12)
        ax.set(ylim=(len(c)-.35,-.65),xlim=(left,right))
        ax.grid(axis='y',color=LINE,lw=.5,alpha=.8)
        ax.grid(axis='x',color=LINE,lw=.5)
        ax.axvline(0,color=INK,lw=1)
        for step,col,offset,symbol in [('pv',TEAL,-.17,'o'),('check',PURPLE,.17,'D')]:
            data = ref[(ref.pace==pace)&(ref.step==step)].set_index('iso').loc[c.index]
            ax.errorbar(-data.delta,y+offset,xerr=data.hi-data.delta,fmt=symbol,ms=4.2,
                        elinewidth=1.5,color=col,markeredgewidth=0)
        ax.set_yticks(y,c.index,size=9.4)
        ax.set_xlabel('CO₂ points saved over four rounds',labelpad=9,color=INK)
        clean(ax)
    fig.text(.084,.056,'●  Original deals',color=TEAL,weight='bold',size=10)
    fig.text(.33,.056,'◆  Replication deals',color=PURPLE,weight='bold',size=10)
    return save(fig,'07_pairs','Whiskers are paired 95% Monte Carlo intervals within each set of 10,000 deals. Both rules have access to the current offer only.')


def components(d):
    x = d['runs'].query("step=='pv' and rule in @RULES.keys()")
    cols = ['heating','grid','operating','instant']
    labels = ['Direct heating','Grid imports','Operating effects','Installation']
    colours = [RUST,'#2675a5',TEAL,PURPLE]
    data = x.groupby('rule')[cols+['mean']].mean().loc[list(RULES)]
    fig = canvas(12.8,6.6,'Where do the score differences come from?',
                 'Mean CO₂ points per completed game. Each country and grid path carries the same weight. The black diamond marks the total.')
    ax = fig.add_axes([.168,.245,.78,.525])
    y = np.arange(len(RULES))
    neg,pos = np.zeros(len(y)),np.zeros(len(y))
    for col,name,color in zip(cols,labels,colours):
        values = data[col].to_numpy()
        left = np.where(values<0,neg,pos)
        ax.barh(y,values,left=left,height=.52,color=color,label=name,alpha=.94,zorder=2)
        for i,v in enumerate(values):
            if abs(v)>19:
                ax.text(left[i]+v/2,i,f'{v:.1f}',ha='center',va='center',color='white',size=10,weight='bold')
        neg += np.minimum(values,0)
        pos += np.maximum(values,0)
    ax.scatter(data['mean'],y-.333,marker='D',s=30,color=INK,zorder=3)
    for i,total in enumerate(data['mean']):
        ax.text(total+5,i-.333,f'{total:.1f}',va='center',color=INK,weight='bold',size=10)
    ax.set_yticks(y,list(RULES.values()),fontsize=11)
    ax.set(xlim=(-75,270),ylim=(3.55,-.65),xticks=np.arange(-50,251,50))
    ax.axvline(0,color=INK,lw=1)
    ax.grid(axis='x',color=LINE,lw=.6)
    clean(ax)
    ax.legend(loc='upper left',bbox_to_anchor=(0,-.17),ncol=4,frameon=False,fontsize=10)
    return save(fig,'08_components','Signed installation and operating effects can reduce the score. The four components sum to the total before rounding.\nValues are printed inside larger segments. The notebook table reports all components, including small credits.')


def render():
    OUT.mkdir(exist_ok=True)
    data = load()
    return [fn(data) for fn in (grid_scores,scatter,timing,effects,maps,strategies,savings,components)]


if __name__=='__main__':
    render()
