"""Generate manuscript figures from archived source artwork and study tables."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from pathlib import Path
from visual_analysis import names,policies,short,V,groups

ink='#172F47';blue='#195985';green='#00776D';red='#B2491D';light='#CCD9E4';faint='#DEE6EB';muted='#465D70'
cmap=LinearSegmentedColormap.from_list('teal',['#F1F5F7','#B9DFDB','#489B99','#005C5A'])
plt.rcParams.update({'font.size':9.2,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,
    'font.family':'DejaVu Sans','axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
    'axes.titlelocation':'left','axes.titleweight':'bold','axes.titlesize':10.2,'pdf.fonttype':42})
out=Path('figures')
def save(fig,i):
    out.mkdir(exist_ok=True)
    fig.savefig(out/f'fig{i}.png',dpi=380,bbox_inches='tight',pad_inches=.05)
    fig.savefig(out/f'fig{i}.pdf',bbox_inches='tight',pad_inches=.05)
    plt.close(fig)
def matrix(ax,m,cols,rows,fmt,colors=cmap,lo=0,hi=100,fs=9):
    ax.imshow(m,cmap=colors,vmin=lo,vmax=hi,aspect='auto',interpolation='nearest')
    ax.set_xticks(range(len(cols)),cols,fontsize=fs)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)),rows,fontsize=fs)
    for (i,j),v in np.ndenumerate(m):
        ax.text(j,i,fmt(v),ha='center',va='center',fontsize=fs,color='white' if (v-lo)/(hi-lo)>.62 else ink)
    ax.set_xticks(np.arange(.5,len(cols)-.5),minor=True)
    ax.set_yticks(np.arange(.5,len(rows)-.5),minor=True)
    ax.tick_params(which='minor',length=0)
    ax.grid(which='minor',color='white',linewidth=1.2)
def first():
    """Figure 1. Register the annotations to the unaltered A3 scoring sheet."""
    import json
    from matplotlib.patches import Circle
    board = json.loads(Path('../klimsta_v1_1_0/board.json').read_text())
    card = pd.read_csv('Table_S1.csv').set_index('id').loc['insulation_standard_fossil']
    r = pd.read_csv('results/timing.csv').query("pair=='heat' and case=='A' and round==1").iloc[0]
    assert (card.cost, card.ws, card.instant) == (1, 3, 20)
    assert (r.ws,r.heat,r.heat_score,r.imports,r.grid_score,r.install,r.points,r.budget) == (
        3,'Gas',140,8,20,20,180,5)
    assert (board['start_budget'],board['satisfaction_budget'][r.satisfaction],
            board['heating_budget'][0][r.ws],board['grid_budget'][r.imports]) == (3,3,1,-1)
    assert 3-card.cost+3+1-1 == r.budget and r.install+r.heat_score+r.grid_score == r.points

    # Page coordinates in hundredths of an inch, with the origin at top left.
    W,H = 730,545
    fig = plt.figure(figsize=(W/100,H/100))
    page = fig.add_axes([0,0,1,1], xlim=(0,W), ylim=(H,0))
    page.axis('off')
    def text(x,y,label,size=9.6,bold=False,col=ink):
        page.text(x,y,label,va='center',fontsize=size,color=col,weight='bold' if bold else 'normal')
    def badge(x,y,n,colour):
        page.add_patch(Circle((x,y),11.4,fc=colour,ec='white',lw=1,zorder=6))
        page.text(x,y,str(n),color='white',ha='center',va='center',fontsize=9.4,weight='bold',zorder=7)
    def artwork(name,x,y,width,height):
        img = plt.imread(f'print_assets/{name}.png')
        page.imshow(img,extent=(x,x+width,y+height,y),interpolation='none',aspect='auto',zorder=0)

    text(0,10,'A   Building board',10.6,True)
    text(276,10,'B   Insulation card',10.6,True)
    artwork('board',0,29,245,173.3)
    artwork('standard',280,29,124,173.3)
    text(452,10,'Playing the first round',10.6,True)
    for i,(verb,detail) in enumerate([
        ('Reveal','Draw 12 cards for the team.'),
        ('Install','Spend 1 unit on standard insulation.'),
        ('Score','Add 20 points once for installation.'),
        ('Settle','Carry the remaining funds forward.')]):
        y=41+44*i
        text(452,y,verb,9.7,True,blue if i<2 else green)
        text(452,y+18,detail,9.2)
    page.plot([0,W],[214,214],color=light,lw=1)
    text(0,234,'C   Scoring board for round 1',10.6,True)
    text(452,234,'Reading the board',10.6,True)

    # Reference positions on a 1344 × 951 rendering of wertungsbogen-a3.pdf.
    x0,y0,width = 0,254,411
    z = width/1344
    artwork('scoring',x0,y0,width,951*z)
    def mark(n,colour,box,anchor):
        x,y,w,h = box
        x,y,w,h = x0+z*x,y0+z*y,z*w,z*h
        bx,by = x0+z*anchor[0],y0+z*anchor[1]
        for c,lw in [('white',2.9),(colour,1.55)]:
            page.plot([bx,np.clip(bx,x,x+w)],[by,np.clip(by,y,y+h)],color=c,lw=lw,zorder=2)
            page.add_patch(Rectangle((x,y),w,h,fill=False,ec=c,lw=lw,zorder=3))
        badge(bx,by,n,colour)
    mark(1,green,(137,330,76,39),(112,417))
    mark(2,red,(276,330,102,39),(243,245))
    mark(3,blue,(808,291,76,39),(758,208))
    mark(4,'#65468A',(489,673,37,115),(508,604))
    for i,(colour,title,detail) in enumerate([
        (green,'Satisfaction','Level 3 adds 3 budget units.'),
        (red,'Protection rises from 0 to 3','Gas now adds 140 points and\n1 budget unit.'),
        (blue,'Electricity demand','All 8 units come from the grid.'),
        ('#65468A','Round 1 grid lookup','Column 8 gives 20 points and\ncosts 1 budget unit.')]):
        y = [267,312,374,418][i]
        badge(462,y,i+1,colour)
        text(482,y,title,9.6,True,colour)
        text(482, y + (26 if '\n' in detail else 18), detail, 9.2)
    page.add_patch(Rectangle((448,473),282,70,fc='#EDF3F7',ec='none'))
    text(459,492,'Points',9.4,True)
    text(527,492,'20 + 140 + 20 = 180',10,True)
    text(459,523,'Funds',9.4,True)
    text(527,523,'3 − 1 + 3 + 1 − 1 = 5',10,True)
    save(fig,1)

def technical():
    fig,axes=plt.subplots(2,2,figsize=(7.55,5.55))
    fig.subplots_adjust(hspace=.60,wspace=.36)
    a,b,c,d=axes.ravel()
    heat=pd.read_csv('results/heat.csv')
    hp=pd.read_csv('results/hp.csv')
    grid=pd.read_csv('results/grid.csv').pivot(index='imports',columns='round',values='board').sum(axis=1)
    w=np.arange(10)
    a.set_title('A   Useful heat demand',pad=8)
    a.plot(w,200-20*w,lw=1.6,color=blue,label='Common equation')
    h=hp[hp.e.eq(1)]
    a.plot(w,h.sheet*10,color=red,ls='--',marker='s',ms=3,label='Pump worksheet')
    a.set(ylabel='kWh per m² per year',ylim=(-6,211),yticks=range(0,201,50))
    b.set_title('B   Heating over four rounds',pad=8)
    for fuel,col,marker,label in [('gas',blue,'o','Fossil gas'),('biomass',green,'s','Biomass / district')]:
        b.plot(w,4*heat.loc[heat.fuel.eq(fuel),'board'],color=col,marker=marker,ms=3,label=label)
    pump=grid.loc[8+h.board].values-grid.loc[8]
    b.plot(w,pump,color=red,marker='^',ms=4,ls='--',label='Pump (COP 2)')
    b.set(ylabel='Heating points',ylim=(-27,830),yticks=range(0,801,200))
    for ax in (a,b):
        ax.set(xlabel='Thermal protection',xlim=(-.2,9.25),xticks=w)
    c.set_title('C   Pump at protection level 3',pad=8)
    z=hp[hp.w.eq(3)]
    x=np.linspace(2,6.66,100)
    c.plot(x,140/(5*x),color=blue,lw=1.6,label='Common equation')
    c.scatter(z.cop,z.board,color=red,marker='s',s=24,label='Board lookup',zorder=4)
    c.set(xlim=(1.8,6.92),ylim=(0,15),yticks=range(0,16,3),xticks=range(2,7),
          xlabel='Coefficient of performance',ylabel='Grid units for heating')
    for ax in (a,b,c):
        ax.grid(axis='y',color=faint)
        ax.legend(loc='upper right',frameon=False,borderaxespad=.12,fontsize=8.5,handlelength=1.6)
    d.set_title('D   Credit beyond PV output',pad=8)
    m=pd.read_csv('results/pv.csv').query('flexible==0').pivot(index='storage',columns='pv',values='exceeds_pv').values
    d.imshow(m,origin='lower',aspect='auto',cmap=ListedColormap(['#EEF2F5','#F7D6BD','#EEA270','#BC511C','#82320F']),vmin=0,vmax=4)
    for (y,x),v in np.ndenumerate(m):
        if v:d.text(x,y,str(v),ha='center',va='center',fontsize=8.5,color=ink if v<3 else 'white')
    d.add_patch(Rectangle((1.5,1.5),1,1,ec=ink,fc='none',lw=1.7))
    d.set(xticks=w,yticks=w,xlabel='PV level',ylabel='Storage level')
    save(fig,2)
def timing():
    t=pd.read_csv('results/timing.csv')
    fig,ax=plt.subplots(figsize=(6.8,2.28))
    ax.set(xlim=(.9,4.6),ylim=(20,355),xticks=[1,2,3,4],xticklabels=['Round 1','Round 2','Round 3','Round 4'],yticks=[100,200,300],ylabel='Cumulative points')
    ax.grid(axis='y',color=faint,lw=.8)
    ax.axhline(300,color=ink,ls='--',lw=1)
    for case,col,m,label in [('AB',red,'o','Insulation first'),('BA',blue,'s','Biomass first')]:
        a=t[(t.pair=='heat')&(t['case']==case)]
        ax.plot(a['round'],a.cumulative,marker=m,color=col,lw=2,ms=5)
        for x,y in zip(a['round'],a.cumulative):
            if x<4: ax.text(x,y+(13 if case=='AB' else -16),str(y),color=col,ha='center',va='bottom' if case=='AB' else 'top',weight='bold')
            else: ax.text(4.09,y+(24 if case=='AB' else 0),str(y),weight='bold',color=col,va='center',size=11)
        ax.text(1.02,243 if case=='AB' else 117,label,color=col,weight='bold')
    ax.tick_params(length=0,pad=6)
    save(fig,3)
def outcomes():
    summary=pd.read_csv('results/summary.csv')
    a=summary[(summary['mode']=='cooperative') & summary.p.eq(.05)].set_index('policy').loc[policies]
    fig,(ax,b)=plt.subplots(1,2,figsize=(7.5,2.85),gridspec_kw={'wspace':.13})
    left=np.zeros(len(a))
    for series,label,color,col in [(a.target,'<300',green,'white'),(a.completed-a.target,'≥300',light,ink),(a.n-a.completed,'Failed',red,'white')]:
        val=series.to_numpy()/100
        ax.barh(range(6),val,left=left,color=color,height=.61,label=label)
        for i,x in enumerate(val):
            if x>16:ax.text(left[i]+x/2,i,f'{x:.1f}',ha='center',va='center',color=col,weight='bold',size=8.4)
        left+=val
    ax.set(yticks=range(6),yticklabels=names,xlim=(0,100),xticks=[0,25,50,75,100],xlabel='Share of starts (%)')
    ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,.995),frameon=False,handlelength=1,columnspacing=1.1,fontsize=8.6)
    p=pd.read_csv(V/'profiles.csv').query('metric=="score"').set_index('policy').loc[policies]
    for i,r in enumerate(p.itertuples()):
        b.plot([r.q5,r.q95],[i,i],color=blue,lw=1.45)
        b.plot([r.q25,r.q75],[i,i],color=blue,lw=7,solid_capstyle='butt')
        b.plot(r.q50,i,'o',mec=blue,mfc='white',ms=4,zorder=3)
    b.axvline(300,color=red,lw=1.2,ls='--');b.axvline(0,color=light,lw=1)
    b.set(yticks=[],xticks=[0,300,600,900],xlim=(-80,925),xlabel='Final points  (lower is better)')
    b.text(.5,1.047,'5th–95th   ▬  IQR   ○  Median',transform=b.transAxes,ha='center',fontsize=8.6)
    for i,(axis,title) in enumerate([(ax,'A   All 10,000 starts per rule'),(b,'B   Completed games only')]):
        axis.set_ylim(5.5,-.5)
        axis.set_title(title,y=1.14,pad=0)
        axis.grid(axis='x',color=faint)
    save(fig,4)
def pairs():
    f=pd.read_csv(V/'failures.csv')
    fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.75),gridspec_kw={'wspace':.49,'width_ratios':[1.28,1]})
    for k,color,marker,label in zip(policies[:3],[green,red,blue],['s','o','^'],['Screened','Carbon','Random']):
        y=np.r_[10000,f[f.policy.eq(k)].solvent.values]/100
        a.plot(range(5),y,lw=2,marker=marker,color=color,ms=4.5)
        a.text(4.13,y[-1],f'{y[-1]:.1f}',va='center',color=color,weight='bold')
        a.text(2.7,92 if k==policies[0] else (36 if k==policies[1] else 70),label,color=color,weight='bold',ha='center')
    a.set(xlim=(-.1,4.92),xticks=range(5),xticklabels=['Start','1','2','3','4'],ylim=(22,104),yticks=[25,50,75,100],ylabel='Still solvent (%)',xlabel='Round just settled')
    a.grid(axis='y',color=faint)
    a.set_title('A   Solvency after each round',y=1.12)
    t=pd.read_csv(V/'transitions.csv').query('endpoint=="complete"').pivot(index='carbon',columns='screened',values='n').values
    b.set(xlim=(-.5,1.5),ylim=(1.5,-.5),xticks=[0,1],xticklabels=['Failed','Finished'],yticks=[0,1],yticklabels=['Failed','Finished'],ylabel='Carbon',xlabel='Screened carbon')
    for (i,j),v in np.ndenumerate(t):
        color=[['#E6EDF2',green],['#F6DCCF','#C4DFEC']][i][j]
        b.add_patch(Rectangle((j-.49,i-.49),.98,.98,fc=color))
        b.text(j,i-.09,f'{v:,}',va='center',ha='center',weight='bold',size=14,color='white' if color==green else ink)
        b.text(j,i+.16,[['Neither','Screened only'],['Carbon only','Both']][i][j],va='center',ha='center',size=8.4,color='white' if color==green else ink)
    b.set_title('B   Same 10,000 deals',y=1.12)
    save(fig,5)
def choices():
    a=pd.read_csv(V/'categories.csv').pivot(index='category',columns='policy',values='any_pct')
    fig=plt.figure(figsize=(7.2,4.85))
    ax=fig.add_axes([.16,.39,.84,.49])
    ax.set_title('A   At least one purchase in the category (% of starts)',pad=10)
    cats=['Heat supply','Heat emitters','Insulation','Windows','Ventilation','Roof use','Flexibility','Efficiency','Satisfaction']
    matrix(ax,a.loc[cats,policies].values,short,cats,lambda x:('>99.9' if x>99.95 else format(x,'.1f')) if x else '–',fs=8.6)
    b=fig.add_axes([.16,.018,.84,.22])
    b.set_title('B   Green gas purchased at any point (%)',pad=8)
    gas=pd.read_csv(V/'cards.csv').query('id=="green_gas"').set_index('policy').loc[policies[:3]]
    for i,(key,label,col,dy) in enumerate([('occurrence','All starts',blue,-.17),('occurrence_finished','Completions',red,.17)]):
        b.barh(np.arange(3)+dy,gas[key]*100,color=col,height=.29,label=label)
        for j,v in enumerate(gas[key]*100):b.text(v+.7,j+dy,f'{v:.2f}',va='center',color=col,fontsize=8.4,weight='bold')
    b.set(xlim=(0,76),ylim=(2.49,-.49),yticks=range(3),yticklabels=short[:3],xticks=[])
    b.legend(loc='lower right',fontsize=8.5,frameon=False,handlelength=1.2)
    return fig
def contexts():
    src=Path('context_v1/results')
    summary=pd.read_csv(src/'summary.csv')
    ctx=['reference','protected','clean_grid','gas_cost','tight']
    labels=['Reference','Protection\nstarts at 3','Low grid\nintensity','Fossil gas\nsurcharge','Opening\nbudget of 2']
    fig=plt.figure(figsize=(7.35,4.35))
    a=fig.add_axes([.18,.505,.80,.343])
    a.set_title('A   Solvent finishes below 300 (% of starts)',pad=34)
    vals=summary.assign(rate=100*summary.target/summary.starts).pivot(index='policy',columns='context',values='rate').loc[policies,ctx]
    matrix(a,vals.values,labels,short,lambda v:f'{v:.2f}',fs=9.0)
    for j,k in enumerate(ctx):
        rank=vals[k].rank(ascending=False,method='min')
        i=np.where(rank.eq(2))[0][0]
        a.add_patch(Rectangle((j-.47,i-.45),.94,.90,fill=False,lw=1.6,ec=ink))
    b=fig.add_axes([.18,.04,.80,.297])
    b.set_title('B   Screened carbon minus Carbon (percentage points)',pad=10)
    r=pd.read_csv(src/'paired.csv').query("metric=='target' and base=='decarbonizer'").set_index('context').loc[ctx]
    x=np.arange(len(ctx))
    b.set(xlim=(-.5,4.5),ylim=(39,74),xticks=[],yticks=[40,50,60,70])
    b.grid(axis='y',color=faint)
    b.axhline(r.difference_pp.iloc[0],color=muted,lw=1,ls='--')
    b.errorbar(x,r.difference_pp,yerr=[r.difference_pp-r.lo,r.hi-r.difference_pp],fmt='o',ms=4,capsize=5,lw=1.5,color=blue)
    for i,v in enumerate(r.difference_pp):
        b.text(i,v+2.6,f'{v:.2f}',color=blue,weight='bold',ha='center',va='bottom',fontsize=9)
    for xx in np.arange(.5,4.5):b.axvline(xx,color=faint,lw=.6)
    save(fig,7)

def heat_pumps(write=True):
    """Supplement S8. Separate fixed purchases, continuous scores and expiring hands."""
    from heat_pump_v1.analyze import RESULTS
    scores = pd.read_csv(RESULTS/'example_printed.csv').groupby('path').sum(numeric_only=True)
    stats = pd.read_csv(RESULTS/'summary.csv')
    grid = pd.read_csv(RESULTS/'grid.csv').query("table == 'printed'")
    fig = plt.figure(figsize=(7.6, 5.25))
    a = fig.add_axes([.154,.622,.314,.273])
    b = fig.add_axes([.624,.622,.362,.273])
    c = fig.add_axes([.067,.109,.399,.317])
    d = fig.add_axes([.711,.109,.274,.317])
    for x, y, title in [(.005,.967,'A   Four-round score'), (.535,.967,'B   Grid intensity at the tie'),
                        (.005,.458,'C   Points saved by switching first'), (.535,.458,'D   Finishes below 300')]:
        fig.text(x,y,title,fontsize=10.4,weight='bold')

    order = ['together','early','insulate','pump_only']
    bars = scores.loc[order]
    y = np.arange(4)
    left = np.zeros(4)
    for col, label, colour in [('grid','Grid',blue), ('heating','Gas',red), ('instant','Installation','#8495A8')]:
        a.barh(y,bars[col],height=.62,left=left,color=colour,label=label)
        left = left + bars[col].values
    for i, v in enumerate(bars.points):
        a.text(v+5,i,str(v),va='center',weight='bold')
    a.set(yticks=y,yticklabels=['Together','Pump first','Insulate first','Pump only'],ylim=(3.53,-.53),
          xlim=(0,275),xticks=[0,100,200],xlabel='Cumulative points')
    a.grid(axis='x',color=faint)
    a.legend(loc='lower left',bbox_to_anchor=(-.465,1.008),borderaxespad=0,frameon=False,
             ncol=3,fontsize=8.8,handlelength=1,handletextpad=.4,columnspacing=1.1)

    m = grid.pivot(index=['cop','gain'],columns='initial',values='crossover_g')
    colours = LinearSegmentedColormap.from_list('ties',[red,'#F9D8C6','#F2F4F6','#B1DCD3',green])
    from matplotlib.colors import TwoSlopeNorm
    b.imshow(m, cmap=colours,norm=TwoSlopeNorm(vmin=65,vcenter=100,vmax=400),aspect='auto')
    b.set(yticks=range(6),yticklabels=[f'{cop:.1f}    +{gain}' for cop,gain in m.index],
          xticks=range(5),xlabel='Initial protection level')
    b.set_xticks(np.arange(.5,4.5),minor=True)
    b.set_yticks(np.arange(.5,5.5),minor=True)
    b.tick_params(which='minor',length=0)
    b.grid(which='minor',color='white',linewidth=1.2)
    b.axhline(2.5,color='white',lw=2.6)
    for (i,j),v in np.ndenumerate(m.values):
        b.text(j,i,f'{v:.0f}',va='center',ha='center',color='white' if v>=335 else ink,fontsize=9.1)
    fig.text(.534,.917,'COP   Gain',size=8.4)
    fig.text(.806,.917,'g CO₂e/kWh',ha='center',size=8.8)
    for i,j in [(2,0),(2,4)]:
        b.add_patch(Rectangle((j-.475,i-.42),.95,.84,edgecolor=ink,facecolor='none',lw=1.1))

    c.set(xlim=(0,420),ylim=(-100,123),yticks=[-50,0,50,100],xticks=[0,100,200,300,400],
          xlabel='Grid intensity in round 1 (g CO₂e/kWh)')
    c.grid(axis='y',color=faint)
    c.axhline(0,color=ink,lw=.9)
    c.axvline(100,color=muted,lw=1,ls=':')
    for w,gain,col,ls in [(0,5,green,'-'),(4,5,red,'--')]:
        r = grid.query('initial==@w and gain==@gain and efficiency==1').iloc[0]
        x = np.array([0,420])
        c.plot(x,r.gas-r.extra_units*x/40,ls,color=col,lw=1.9)
        c.plot(100,r.gas-r.extra_units*100/40,'o',color=col,ms=5)
    c.text(132,69,'+55   (0 → 5)',color=green,weight='bold',va='center')
    c.text(118,-68,'−5   (4 → 9)',color=red,weight='bold')

    rates = (100*stats.target/stats.starts).set_axis(stats.label).loc[
        ['Pump priority','Pump priority (+1)','Pump priority (+2)','Insulation first','Wait one round']]
    labels = ['Pump priority','With +1 cost','With +2 cost','Insulate first','Wait a round']
    d.set(yticks=range(5),yticklabels=labels,xticks=[0,50,100],xlim=(0,135),ylim=(4.55,-.55),
          xlabel='Share of starts (%)')
    d.grid(axis='x',color=faint)
    for i,v in enumerate(rates):
        colour = [green,blue,blue,red,red][i]
        d.barh(i,v,color=colour,height=.55)
        d.text(v+3,i,f'{v:.2f}',va='center',weight='bold',fontsize=9)
    if write:
        save(fig,'S8')
    else:
        return fig

def gas():
    """Figure 6. Reconcile the green-gas budget and the two sampling denominators."""
    import json
    board = json.loads(Path('../klimsta_v1_1_0/board.json').read_text())
    card = pd.read_csv('Table_S1.csv').set_index('id').loc['green_gas']
    amounts = [board['start_budget'], -card.cost, board['heating_budget'][3][0],
               board['grid_budget'][8], board['satisfaction_budget'][3]]
    assert amounts == [3,-2,-18,-1,3]
    fig = plt.figure(figsize=(7.35,2.24))
    a = fig.add_axes([.005,.19,.455,.655])
    b = fig.add_axes([.634,.19,.361,.655])
    fig.text(.005,.93,'A   Green gas alone in round one',weight='bold',size=10.4)
    fig.text(.515,.93,'B   Green gas bought at any time',weight='bold',size=10.4)
    a.axhline(0,lw=.8,color=muted)
    end = np.cumsum(amounts)
    for i,(v,start) in enumerate(zip(amounts+[end[-1]], [0,*end[:-1],0])):
        col = ink if i in (0,5) else red if v<0 else green
        a.bar(i,v,bottom=start,width=.63,color=col)
        if i<5:
            a.plot([i+.315,i+.685],[end[i]]*2,ls=':',lw=1,color=muted)
        sign = '+' if i and v>0 else ''
        a.text(i,start+v/2 if abs(v)>6 else (min(start,start+v)-(3 if i==1 else 2) if v<0 else max(start,start+v)+2),
               sign+str(v).replace('-','−'),ha='center',va='center',weight='bold',
               color='white' if abs(v)>6 else col)
    a.set(yticks=[],xticks=range(6),xticklabels=['Start','Card','Heat','Grid','Users','End'],ylim=(-21,7))
    a.tick_params(labelsize=8.7)
    a.text(.5,-.29,'Budget units',transform=a.transAxes,ha='center',color=muted)
    data = pd.read_csv(V/'cards.csv').query("id=='green_gas'").set_index('policy').loc[policies[:3]]
    for key,label,col,dy in [('occurrence','All starts',blue,-.17),('occurrence_finished','Completions',red,.17)]:
        b.barh(np.arange(3)+dy,data[key]*100,color=col,height=.29,label=label)
        for j,v in enumerate(data[key]*100):
            b.text(v+1.6,j+dy,f'{v:.2f}%',va='center',color=col,fontsize=8.6,weight='bold')
    b.set(xlim=(0,89),ylim=(2.49,-.49),yticks=range(3),yticklabels=short[:3],xticks=[])
    b.legend(loc='upper right',bbox_to_anchor=(1.03,-.028),fontsize=8.9,ncol=2,frameon=False,handlelength=1.1)
    save(fig,6)


def electricity(write=True):
    """Figure 8. Pair adjacent rounds and keep card identities fixed within a reversal."""
    src = Path(__file__).resolve().parent/'grid_v2/results'
    factors = pd.read_csv(src/'lookup.csv').pivot(index='path',columns='round',values='intensity')
    paths = ['board','AT_fast','AT_slow','DE_fast','DE_slow','PL_fast','PL_slow']
    labels = ['Printed','AT · fast','AT · slow','DE · fast','DE · slow','PL · fast','PL · slow']
    data = pd.read_csv(src/'orders.csv')
    valid = data[(data.second==data['first']+1)&data.demand.eq('printed')].dropna(subset=['saved'])
    pair = "pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil'"
    delta = valid.query(pair).pivot(index='path',columns='first',values='saved').loc[paths]
    initial = pd.read_csv(src.parents[1]/'heat_pump_v1/results/orders_printed.csv').query(pair+' and first_round==1')
    freq = valid.groupby('path').saved.agg(['count',lambda x:(x>0).sum(),lambda x:(x<0).sum()]).loc[paths]
    assert (freq['count']==85).all() and (freq.iloc[:,1]+freq.iloc[:,2]==85).all()
    fig=plt.figure(figsize=(7.42,5.25))
    for x,y,title in [(.008,.965,'A   Grid intensity (g CO₂e/kWh)'),(.525,.965,'B   Points saved by fitting the pump first'),
                      (.008,.461,'C   Same cards on the printed grid'),(.525,.461,'D   Lower score across 85 comparisons')]:
        fig.text(x,y,title,fontsize=10.15,weight='bold')
    a=fig.add_axes([.108,.577,.36,.317])
    matrix(a,factors.loc[paths].values,['R1','R2','R3','R4'],labels,lambda n:str(int(n)),
           colors=LinearSegmentedColormap.from_list('grid',['#eef3f8','#96b6cf','#20517b']),hi=640,fs=9.35)
    b=fig.add_axes([.528,.577,.464,.317])
    b.set(ylim=(6.5,-.5),xlim=(-.5,2.5),yticks=[],xticks=[0,1,2],xticklabels=['R1 → R2','R2 → R3','R3 → R4'])
    b.xaxis.tick_top()
    for (i,j),v in np.ndenumerate(delta.values):
        colour = green if v>0 else red
        b.add_patch(Rectangle((j-.5,i-.5),1,1,facecolor=colour,alpha=.07+.24*abs(v)/183,
                              edgecolor='white',linewidth=1.7))
        b.text(j,i,f'{v:+.0f}'.replace('-','−'),va='center',ha='center',weight='bold',color='#00524C' if v>0 else '#89320D')
    fig.text(.009,.528,'R1 → R2 means one purchase per round.',size=8.8,color=muted)
    fig.text(.529,.528,'+   Pump first',color=green,weight='bold',size=9.2)
    fig.text(.751,.528,'−   Insulation first',color=red,weight='bold',size=9.2)
    c=fig.add_axes([.073,.115,.39,.255])
    for key,col,offset,name in [('pump_first',green,-10,'Pump first'),('insulation_first',red,9,'Insulation first')]:
        c.plot(initial.initial,initial[key],marker='o' if key=='pump_first' else 's',lw=1.8,color=col,ms=4.2,label=name)
        for x,v in zip(initial.initial,initial[key]):
            c.text(x,v+offset*(1 if x!=4 else -1.28),f'{v:.0f}',color=col,weight='bold',va='center',ha='center',size=8.7)
    c.set(xlim=(-.25,4.25),ylim=(78,217),yticks=[100,150,200],xticks=range(5),xlabel='Starting protection')
    c.grid(axis='y',color=faint)
    fig.text(.008,.400,'Four-round totals for purchases in R1 and R2',size=8.8,color=muted)
    d=fig.add_axes([.632,.088,.36,.29])
    for i,(_,pump,ins) in enumerate(freq.values):
        d.barh(i,pump,height=.7,color=green)
        d.barh(i,ins,left=pump,height=.7,color=red)
        for count,start in [(pump,0),(ins,pump)]:
            if count:
                d.text(start+count/2,i,str(count),weight='bold',color='white',size=9.1,va='center',ha='center')
    d.set(yticks=range(7),yticklabels=labels,xticks=[],xlim=(0,85),ylim=(6.5,-.5))
    fig.text(.526,.400,'All card pairs and consecutive purchase rounds',size=8.8,color=muted)
    d.legend([Rectangle((0,0),1,1,color=c) for c in [green,red]],['Pump first','Insulation first'],
             ncol=2,frameon=False,loc='upper right',bbox_to_anchor=(1.04,-.05),handlelength=1,fontsize=9.25)
    if write:
        save(fig,8)
    else:
        return fig


if __name__=='__main__':
    first();technical();timing();outcomes();pairs();gas();contexts();electricity()
