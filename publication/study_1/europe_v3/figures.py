"""Reproduce the timing figures from the archived summary tables."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm,LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
OUT = HERE/'figures'
INK, MUTED, LINE = '#182F43','#496175','#d4e0e5'
TEAL, RUST, VIOLET = '#007970','#b24b27','#665592'
LABELS = {'horizon':'Horizon','fabric':'Insulate first','opening':'Round 1 only',
          'protection':'Any protection','visible':'Visible insulation','running':'Lower running score',
          'pair':'Card pairs','pair_gate':'Pairs with prerequisite'}
PACE = {'fast':'Fast grid path','slow':'Slow grid path'}
PAIR = "pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil'"


def load():
    data = {n:pd.read_csv(HERE/'results'/(n+'.csv')) for n in
            ('scores','pathways','offers','interventions','pooled','example')}
    countries = pd.read_csv(HERE.parent/'europe_v2/results/countries.csv')
    data['countries'] = countries.query('included').sort_values('intensity').set_index('iso')
    orders = pd.read_csv(HERE.parent/'europe_v1/results/orders.csv.gz')
    data['orders'] = orders[orders.iso.isin(data['countries'].index)].query(
        "step=='climate' and first==2 and second==3")
    return data


def canvas(width,height,title,subtitle):
    fig = plt.figure(figsize=(width,height),facecolor='white')
    fig.text(.035,1-.28/height,title,size=17,weight='bold',color=INK,va='top')
    fig.text(.035,1-.67/height,subtitle,size=10.4,color=MUTED,va='top')
    return fig


def save(fig,file,note):
    OUT.mkdir(exist_ok=True)
    fig.text(.035,.18/fig.get_figheight(),note,va='bottom',size=9.4,color=MUTED,linespacing=1.5)
    path = OUT/(file+'.png')
    fig.savefig(path,dpi=148,facecolor='white')
    plt.close(fig)
    return path


def style(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,labelcolor=INK)


def timing(d):
    c = d['countries']
    case = d['orders'].query(PAIR)
    strict = d['scores'].query("sample=='original' and rule=='fabric'")
    fig = canvas(12.9,7,'Does a good purchase order make a good rule?',
                 'Extra CO₂ points from insulating first. Below zero, insulation first saves points. Above zero, it costs points.')
    for j,(tab,col,title) in enumerate([(case,'saved','Two fixed cards in rounds 2 and 3'),
                                        (strict,'delta','Full game with uncertain offers')]):
        ax = fig.add_axes([.081+.47*j,.265,.406,.504])
        ax.set_title(title,size=12.4,color=INK,pad=13,weight='bold')
        ax.set(xlim=(-15,680),ylim=(-165,183),xticks=range(0,651,100),yticks=range(-150,180,50))
        ax.grid(color=LINE,alpha=.72,lw=.7)
        ax.axhline(0,color=INK,lw=1)
        m = tab.pivot(index='iso',columns='pace',values=col).loc[c.index]
        ax.vlines(c.intensity,m.fast,m.slow,color=MUTED,alpha=.48,lw=1.3)
        for pace,colour,marker in [('fast',TEAL,'o'),('slow',RUST,'D')]:
            ax.scatter(c.intensity,m[pace],s=39,marker=marker,color=colour,
                       edgecolor='white',linewidth=.65,zorder=3)
        for iso in ['SE','AT','DE','PL']:
            x = c.at[iso,'intensity']
            y = m.loc[iso].max()
            ax.annotate(iso,(x,y),xytext=(4,6),textcoords='offset points',color=INK,
                        size=9.5,weight='bold')
        ax.set_xlabel('Initial grid intensity  ·  g CO₂e/kWh',labelpad=9,color=INK)
        if not j:
            ax.set_ylabel('Change in CO₂ points',labelpad=8,color=INK)
        style(ax)
    fig.text(.082,.13,'●  Fast grid path',color=TEAL,weight='bold',size=10.5)
    fig.text(.29,.13,'◆  Slow grid path',color=RUST,weight='bold',size=10.5)
    return save(fig,'01_order_and_rule','Left compares the same air-source pump (COP 2) and insulation (+5) in opposite orders. Right compares Insulate first with Horizon.\nEach line connects two paths for one country. The full-game points average 10,000 matched deals per setting.')


def pathways(d):
    p = d['pathways'].query("sample=='original'")
    fig = canvas(12.9,7.8,'Where does the difference arise?',
                 'Each section partitions the same original deals. A contribution equals the group’s share of starts multiplied by its mean score difference.')
    sections = [('offer','At the first decision affected by the rule',
                 {'absent':'No insulation on offer','unaffordable':'Insulation out of reach','available':'Insulation affordable'}),
                ('purchase','What happened under the prerequisite?',
                 {'same_round':'Pump in the same round','later_pump':'Pump in a later round',
                  'no_pump_after_ins':'Insulation, no pump','no_pump_no_ins':'Neither purchased'})]
    maxval = p.groupby(['axis','group']).total_delta.sum().abs().max()/500000
    for j,(axis,title,groups) in enumerate(sections):
        agg = p[p.axis==axis].groupby('group').sum(numeric_only=True)
        a = agg.loc[list(groups)]
        y = np.arange(len(a))
        ax = fig.add_axes([.275,.605-.43*j,.64,.19+.055*j])
        ax.set_title(title,loc='left',size=12,color=INK,weight='bold',pad=10)
        values = a.total_delta/agg.n.sum()
        ax.barh(y,values,color=[RUST if v>=0 else TEAL for v in values],height=.49)
        for i,v in enumerate(values):
            ax.text(max(0,v)+.016*maxval,i,f'{v:+.2f}',va='center',color=INK,weight='bold',size=10)
            ax.text(1.055,i,f'{a.n.iloc[i]/agg.n.sum():.1%}',transform=ax.get_yaxis_transform(),
                    ha='right',va='center',color=MUTED,size=10.5)
        ax.text(1.055,1.08,'Share of starts',transform=ax.transAxes,ha='right',color=MUTED,size=9.5)
        ax.axvline(0,color=INK,lw=.8)
        ax.set_yticks(y,list(groups.values()),fontsize=10.1)
        ax.set(xlim=(-.2*maxval,1.33*maxval),ylim=(len(a)-.5,-.5),xticks=[])
        style(ax)
    return save(fig,'02_pathways','Bars show CO₂ points per start from Insulate first minus Horizon. The two sections describe the same gap from different angles.\nOnly decisions where the rule blocks a pump are shown. Later purchases are outcomes of play, so these groups are descriptive.')


def offers(d):
    x = d['offers'].query("sample=='original'").copy()
    labels = ['Neither','Insulation','Pump','Both']
    arms = ['neither','insulation','pump','both']
    x['gap'] = (x.fabric-x.horizon)/x.n
    agg = x.groupby('cell').sum(numeric_only=True).loc[arms]
    gap = (agg.fabric-agg.horizon)/agg.n
    first = agg.r1_gap/agg.n
    fig = canvas(13.6,7.15,'What changes if the next offer arrives sooner?',
                 'Extra CO₂ points from Insulate first versus Horizon on deals where the rule first blocked a pump in round 1.')
    ax = fig.add_axes([.103,.258,.355,.52])
    ax.set_title('Mean across affected deals',size=12.4,color=INK,pad=14,weight='bold')
    ax.barh(range(4),first,color='#acbdca',height=.57,label='Round 1')
    ax.barh(range(4),gap-first,left=first,color=RUST,height=.57,label='Rounds 2–4')
    ax.set(yticks=range(4),yticklabels=labels,ylim=(3.55,-.55),xlim=(0,109),xticks=range(0,101,20))
    for j,value in enumerate(gap):
        ax.text(value+2,j,f'+{value:.1f}',va='center',color=INK,weight='bold',size=10)
        ax.text(first.iloc[j]/2,j,f'{first.iloc[j]:.1f}',va='center',ha='center',color=INK,size=10)
    ax.set_xlabel('Additional CO₂ points',labelpad=9,color=INK)
    ax.grid(axis='x',color=LINE,lw=.6)
    ax.set_axisbelow(True)
    style(ax)
    fig.text(.104,.145,'■  Round 1',color=MUTED,weight='bold',size=10)
    fig.text(.225,.145,'■  Rounds 2–4',color=RUST,weight='bold',size=10)
    mat = x.pivot(index=['iso','pace'],columns='cell',values='gap').loc[
        [(iso,pace) for iso in ('AT','DE','PL') for pace in PACE],arms]
    ax = fig.add_axes([.563,.258,.399,.52])
    ax.set_title('Selected countries and paths',size=12.4,color=INK,pad=12,weight='bold')
    norm = TwoSlopeNorm(0,-120,120)
    cmap = LinearSegmentedColormap.from_list('effects',[TEAL,'#fbf8f2',RUST])
    ax.imshow(mat,cmap=cmap,norm=norm,aspect='auto')
    ax.set_xticks(range(4),labels)
    ax.set_yticks(range(6),[f'{iso} · {pace}' for iso,pace in mat.index])
    for (i,j),v in np.ndenumerate(mat.to_numpy()):
        ax.text(j,i,f'{v:+.1f}',ha='center',va='center',size=10,
                color='white' if v>82 or v< -85 else INK)
    for i in (1.5,3.5):
        ax.axhline(i,color='white',lw=2)
    style(ax)
    fig.text(.565,.145,'Negative values favour Insulate first.',size=10,color=TEAL,weight='bold')
    return save(fig,'03_offers','Labels indicate which cards are offered in round 2. Each arrives in round 3 otherwise, exchanged with another card. Buying remains optional.\nThe left panel weights each affected deal–setting equally. The right panel shows conditional means within each setting.')


def rules(d):
    u = d['pooled'].query("pace=='both' and group=='main'")
    x = d['scores'].query("sample=='original'")
    order = ['fabric','opening','protection','visible','running','horizon','pair_gate','pair']
    fig = canvas(13.35,8.05,'Which restrictions still cost points?',
                 'Left shows average four-round scores across all 50 settings. Right shows the change against the same search strategy without a restriction.')
    y = np.arange(len(order))
    ax = fig.add_axes([.19,.235,.35,.55])
    ax.set_title('Mean CO₂ points',pad=14,size=12.5,color=INK,weight='bold')
    for s,off,col,m in [('original',-.13,TEAL,'o'),('fresh',.13,VIOLET,'D')]:
        v = u[u['sample']==s].set_index('rule').loc[order,'mean']
        ax.scatter(v,y+off,s=38,marker=m,color=col,zorder=3)
        if s=='original':
            for j,total in enumerate(v):
                ax.text(total+2.35,j,f'{total:.1f}',va='center',color=INK,size=9.6)
    ax.set(ylim=(7.55,-.55),xlim=(140,217),yticks=y,yticklabels=[LABELS[k] for k in order])
    ax.grid(axis='x',color=LINE,lw=.7)
    ax.grid(axis='y',color=LINE,alpha=.4)
    style(ax)
    ax = fig.add_axes([.618,.235,.338,.55])
    ax.set_title('Change vs unrestricted rule',pad=14,size=12.5,color=INK,weight='bold')
    for off,pace,col in [(-.14,'fast',TEAL),(.14,'slow',RUST)]:
        v = x.query('pace==@pace').groupby('rule').delta.mean().loc[order].copy()
        v.loc['pair']=0
        ax.barh(y+off,v,height=.26,color=col)
        for j,value in enumerate(v):
            if order[j] not in ('horizon','pair'):
                ax.text(value+1,j+off,f'{value:+.1f}',va='center',color=INK,size=8.6)
    for i in (5,7):
        ax.text(1,i,'Reference',va='center',color=MUTED,size=9.5)
    ax.axvline(0,color=INK,lw=.8)
    ax.set(ylim=(7.55,-.55),xlim=(-2,67),yticks=[])
    ax.grid(axis='x',color=LINE,lw=.6)
    ax.set_axisbelow(True)
    style(ax)
    fig.text(.19,.132,'●  Original deals',weight='bold',color=TEAL,size=10)
    fig.text(.36,.132,'◆  Fresh deals',weight='bold',color=VIOLET,size=10)
    fig.text(.62,.132,'■  Fast grid path',weight='bold',color=TEAL,size=10)
    fig.text(.8,.132,'■  Slow grid path',weight='bold',color=RUST,size=10)
    return save(fig,'04_rules','Lower scores are better. The first five rules modify Horizon. Pairs with prerequisite applies the same insulation requirement to Card pairs.\nRight panel uses the original deals. The bars measure extra CO₂ points, averaged over 25 countries per grid path.')


def example(d):
    x = d['example']
    fig = canvas(12.9,6.5,'One exchange reverses the better opening',
                 'Germany, slow grid path, deal 2,100,022. A decentralised air-source pump trades places with a window card between rounds 2 and 3.')
    for j,(cell,title) in enumerate([('neither','Air-source pump offered in round 3'),('pump','Air-source pump offered in round 2')]):
        ax = fig.add_axes([.09+.465*j,.277,.392,.475])
        ax.set_title(title,pad=14,color=INK,size=12.4,weight='bold')
        ax.set(ylim=(167,427),xlim=(.86,4.55),xticks=[1,2,3,4],yticks=[200,250,300,350,400])
        ax.set_xticklabels(['Round 1','Round 2','Round 3','Round 4'])
        ax.grid(axis='y',color=LINE,lw=.7)
        for rule,color,mark in [('horizon',TEAL,'o'),('fabric',RUST,'D')]:
            values = x[(x.cell==cell)&(x.rule==rule)].points.to_numpy()
            ax.plot([1,2,3,4],values,marker=mark,color=color,ms=6,lw=2.2)
            for i,v in enumerate(values):
                high = v>x[(x.cell==cell)&(x.rule!=rule)].points.iloc[i]
                if i==3:
                    ax.annotate(str(v),(4,v),xytext=(9,4 if high else -5),textcoords='offset points',
                                ha='left',va='center',color=color,weight='bold',size=11)
                else:
                    ax.annotate(str(v),(i+1,v),xytext=(0,12 if high else -12),textcoords='offset points',
                                ha='center',va='center',color=color,weight='bold',size=9.4)
        if not j:
            ax.set_ylabel('Cumulative CO₂ points',labelpad=9,color=INK)
        style(ax)
    fig.text(.09,.15,'●  Horizon opens with a wastewater heat pump',color=TEAL,weight='bold',size=10.4)
    fig.text(.555,.15,'◆  Insulate first opens with standard insulation',color=RUST,weight='bold',size=10.4)
    return save(fig,'05_example','The two rules see the same first offer in both versions. Lower scores are better. The round 2 exchange changes later purchases as well.\nThis example was selected after the simulation. The notebook reports how often the ranking reverses in either direction.')


def render():
    data = load()
    return [fn(data) for fn in (timing,pathways,offers,rules,example)]


if __name__=='__main__':
    render()
