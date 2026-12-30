"""Ten additional publication plates. Run in study_1 after visual_analysis.py."""
from figures import plt, np, pd, ink, green, red, blue, faint, muted, cmap, Line2D, matrix, LinearSegmentedColormap
from visual_analysis import dataset, policies, short, names, V, groups
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import Normalize
from pathlib import Path
import sys
cards,a,R=dataset()
stats=pd.read_csv(V/'cards.csv')
profiles=pd.read_csv(V/'profiles.csv')
summary=pd.read_csv('results/summary.csv')
div=LinearSegmentedColormap.from_list('signed',['#984416','#F1BC91','#F6F7F9','#8ACCC0','#00615B'])
tints=[green,red,blue,'#675185','#9C6010','#316F91']
def sheet(i,heading,deck):
    f=plt.figure(figsize=(8.27,11.69))
    f.text(.058,.957,'THE RENOVATION GAME     /     SUPPLEMENTARY FIGURES',weight='bold',color=green,size=9)
    f.text(.943,.957,f'S{i}   /   S10',ha='right',size=9,color=green,weight='bold')
    f.add_artist(Line2D([.058,.943],[.944,.944],transform=f.transFigure,lw=.9,color=green))
    f.text(.057,.905,heading,weight='bold',size=17)
    f.text(.058,.875,deck,size=10.4,linespacing=1.42,va='top')
    f.add_artist(Line2D([.058,.943],[.056,.056],transform=f.transFigure,lw=.8,color=faint))
    f.text(.058,.033,'KLIMSTA    /    MODEL 1.1.0',size=8,weight='bold',color=muted)
    f.text(.943,.033,('Cooperative game     •     p = 0.05' if i in (1,2,3,4,6,7) else {5:'Rule and access comparisons',8:'Restricted purchases',9:'Electricity scenarios',10:'Held-out deals'}[i]),ha='right',size=8.5,color=muted)
    return f
def score_shapes():
    fig=sheet(1,'How much do scores vary within a strategy?',
        'Each curve counts only completed games. The open circle marks the median.\nThe red line marks 300 points. The grey line marks zero.')
    bins=np.arange(-100,901,10)
    for i,(pol,name,color) in enumerate(zip(policies,names,tints)):
        x=a.loc[(a.policy==pol)&(a.complete==1),'score']
        ax=fig.add_axes([.12,.728-.113*i,.81,.078])
        pct=np.histogram(x,bins)[0]/len(x)*100
        ax.stairs(pct,bins,fill=True,color=color,alpha=.27)
        ax.stairs(pct,bins,lw=1.2,color=color)
        ax.set(ylim=(0,35),xlim=(-100,900),yticks=[0,15,30])
        ax.set_xticks(np.arange(-100,901,100))
        ax.tick_params(labelbottom=i==5,labelsize=8.2)
        ax.axvline(300,color=red,ls='--',lw=1)
        ax.axvline(0,color=muted,lw=.7)
        ax.grid(axis='y',color=faint,lw=.6)
        ax.plot(x.median(),0,marker='o',ms=5,mfc='white',mec=ink,zorder=3,clip_on=False)
        ax.set_title(f'{name}    /    {len(x):,} completions',fontsize=10,color=color,pad=3)
        ax.text(1,1.04,f'Median {x.median():.0f}',transform=ax.transAxes,ha='right',fontsize=9)
        assert pct.max()<=35,pct.max()
    ax.set_xlabel('Final points in 10-point bins',size=9.6)
    fig.text(.05,.485,'Share of completions in each bin (%)',rotation=90,ha='center',va='center',size=10)
    fig.text(.06,.099,'Random and Protection have similar medians. Their interquartile ranges are 289 and 85 points.\nThe two carbon rules have similar distributions here, despite very different completion rates.',fontsize=9.6,linespacing=1.45)
    return fig
def profile():
    fig=sheet(2,'What did teams have at the end of round four?',
        'Only solvent finishes enter this comparison. The thick bar covers the middle half of\ngames, the line spans the 5th to 95th percentiles and the dot marks the median.')
    for j,(k,title) in enumerate([('budget','Budget units left'),('buys','Measures purchased'),('grid_to_stop','Final grid imports, units'),('score','Cumulative points')]):
        ax=fig.add_axes([.224+j%2*.389,.628-j//2*.232,.319,.149])
        p=profiles[profiles.metric.eq(k)].set_index('policy').loc[policies]
        for i,r in enumerate(p.itertuples()):
            col=tints[i]
            ax.plot([r.q5,r.q95],[i,i],color=col,lw=1.25)
            ax.plot([r.q25,r.q75],[i,i],color=col,lw=6,solid_capstyle='butt')
            ax.plot(r.q50,i,'o',mec=col,mfc='white',ms=4)
        ax.set_yticks(range(6),names if j%2==0 else ['']*6)
        ax.set_ylim(5.5,-.5)
        ax.set_xlim(left=-.6 if j!=3 else -80)
        ax.grid(axis='x',color=faint)
        ax.set_title(title,pad=9)
        if k=='score':ax.axvline(300,color=red,ls='--',lw=1)
    ax=fig.add_axes([.224,.143,.69,.15])
    m=profiles.pivot(index='policy',columns='metric',values='mean').loc[policies,['heating','grid','operating','instant','score']].values
    ax.set_title('Mean score by component, in points',pad=10)
    ax.imshow(np.sign(m)*np.sqrt(abs(m)),cmap=div.reversed(),vmin=-28.3,vmax=28.3,aspect='auto')
    ax.set_xticks(range(5),['Heat','Grid','Operating','Installation','Total']);ax.xaxis.tick_top()
    ax.set_yticks(range(6),names)
    for (i,j),v in np.ndenumerate(m):
        ax.text(j,i,f'{v:.1f}'.replace('-','−'),ha='center',va='center',color='white' if v>365 else ink,weight='bold' if j==4 else 'normal')
    ax.axvline(3.5,color='white',lw=3)
    fig.text(.06,.091,'Teal cells indicate credits and orange cells charges. Colour intensity follows the square root\nof the absolute value. Rounded components may differ from the displayed total by 0.1 point.',fontsize=9.4,linespacing=1.45)
    return fig
def cardpage(association=False):
    if not association:
        fig=sheet(3,'Which cards did each rule buy?',
             'Left, the percentage of all starts with a purchase of the card. Right, the percentage of\npurchase decisions that selected it when legal. Each rule has 10,000 starts.')
    else:
        fig=sheet(4,'Which cards appear in lower-scoring games?',
             'Left, mean points without the card minus mean points with it, within completed games.\nRight, prevalence among low-scoring Random games relative to all Random completions.')
    labels=['SC','C','R','P','G','S']
    mats=[('vp_lift',.362,.36,'Score difference  /  points'),('elite',.755,.185,'Random  /  ratio')] if association else [('occurrence',.357,.281,'Games  /  %'),('choice_rate',.663,.281,'When legal  /  %')]
    for j,(field,x,w,title) in enumerate(mats):
        ax=fig.add_axes([x,.16,w,.61])
        if field=='elite':
            frame=stats[stats.policy.eq('random')].set_index('id').loc[cards.index]
            m=frame[['enrichment_1','enrichment_5','enrichment_10']].values
            colors=div; z=np.clip(m-1,-1,1)
        else:
            d=stats.copy()
            if association:d.loc[d[['finished_with','finished_without']].min(axis=1)<50,field]=np.nan
            m=d.pivot(index='id',columns='policy',values=field).loc[cards.index,policies].values
            colors=div if association else cmap
            z=np.clip(m/150,-1,1) if association else np.sqrt(m)*2-1
        ax.imshow(z,cmap=colors,vmin=-1,vmax=1,aspect='auto',interpolation='nearest')
        ax.set_title(title,fontsize=9.6,pad=7)
        ax.set_xticks(range(m.shape[1]),labels if field!='elite' else ['1%','5%','10%'],fontsize=8)
        ax.xaxis.tick_top()
        ax.set_yticks(range(len(cards)),cards.english if j==0 else ['']*len(cards),fontsize=7.6)
        for i in np.where(cards.category.ne(cards.category.shift()))[0]:
            ax.axhline(i-.5,color=muted,lw=.7)
        for (i,k),v in np.ndenumerate(m):
            if np.isnan(v):txt='–'
            elif field=='elite':txt=f'{v:.2f}'
            elif association:txt=f'{v:+.0f}'.replace('-','−') if abs(v)>=.5 else '0'
            elif 0<v<.005:txt='<1'
            else:txt=f'{v*100:.0f}'
            fg='white' if (abs(z[i,k])>.70 if association else z[i,k]>.31) else ink
            ax.text(k,i,txt,ha='center',va='center',size=7.2,color=fg)
    fig.text(.059,.133,'SC   Screened carbon       C   Carbon       R   Random       P   Protection       G   Grid       S   Satisfaction',size=8.25,weight='bold')
    if association:
        note='Teal means lower scores with a card, or a ratio above 1. Orange means the reverse. Colour saturates\nat ±150 points and at ratios of 0 or 2. A dash means fewer than 50 games on either side. Percentile\ncutoffs include ties. Purchases reflect timing, budget and prior choices. Associations do not isolate effects.'
    else:
        note='Darker cells indicate higher rates. Values round to whole percentages. A dash means no legal purchase\nstep. A card can remain legal over several steps. A purchase counts even if the card is replaced later.\nRows follow Table S1, with horizontal rules separating the nine card categories.'
    fig.text(.059,.088,note,fontsize=8.45,linespacing=1.38)
    return fig
def context():
    fig=sheet(5,'What changes when the rules change?',
        'Read each column down to compare strategies under one set of rules. Both outcomes\nuse all starts. The lower panel requires both solvency and a score strictly below 300.')
    cols=['No pass','5% pass','25% pass','Cap of 1','Creative','Expert']
    for i,(key,title) in enumerate([('completed','A   Completion (%)'),('target','B   Completion below 300 (%)')]):
        ax=fig.add_axes([.211,.604-i*.311,.721,.18])
        data=[]
        for mode,p in [('cooperative',0),('cooperative',.05),('cooperative',.25),('cap',.05),('creative',.05),('expert',.05)]:
            x=summary.loc[summary['mode'].eq(mode)&summary.p.eq(p)].set_index('policy').loc[policies]
            data.append(100*x[key]/x.n)
        m=np.array(data).T
        matrix(ax,m,cols,names,lambda v:f'{v:.1f}',fs=9.2)
        ax.set_title(title,pad=11)
        ax.axvline(3.5,color='white',lw=4)
    fig.text(.059,.225,'The same cooperative deals underlie the first four columns.',weight='bold',size=11,color=blue)
    fig.text(.059,.17,'Each cooperative cell uses 10,000 starts. The first three columns vary the chance of passing\nbefore each decision. The fourth limits purchases to one per round at 5% passing. All four\nconditions favour the screened carbon rule on the joint outcome.',fontsize=9.8,linespacing=1.45)
    fig.text(.059,.095,'The last two columns each use 500 starts per rule at 5% passing. Creative mode exposes the\nwhole deck. Only choices, ties and passes vary. Expert mode uses category piles. These smaller\ncomparisons are descriptive and use separate seeds.',fontsize=9.8,linespacing=1.45)
    return fig
def thresholds():
    fig=sheet(6,'Does the benchmark change the ranking?',
        'Each point counts solvent games scoring strictly below the threshold, divided by all starts.\nOnly the threshold changes. The teams make exactly the same purchases at every threshold.')
    x=np.arange(-100,901)
    a1=fig.add_axes([.125,.526,.8,.24])
    a2=fig.add_axes([.125,.184,.8,.212])
    for ax,left,right,top in [(a1,-100,900,100),(a2,200,400,85)]:
        for i,(pol,name,color) in enumerate(zip(policies,names,tints)):
            if ax==a2 and i not in (1,2,3):continue
            v=a.loc[a.policy==pol,'score'].dropna().sort_values().values
            y=np.searchsorted(v,x,side='left')/100
            ax.step(x,y,where='post',color=color,lw=1.8,label=name,ls=['-','--','-','-.',':','--'][i])
            for mark in ([300] if ax==a1 else [250,300,350]):
                ax.plot(mark,y[mark+100],marker=['o','s','o','D','^','v'][i],mec='white',mew=.7,color=color,ms=5,zorder=4)
        ax.set(xlim=(left,right),ylim=(-1.5,top+2),ylabel='Starts finishing below threshold (%)',xlabel='Threshold (points)')
        ax.axvline(300,ls=':',lw=1.5,color=muted)
        ax.grid(axis='y',color=faint)
        ax.legend(loc='lower left',bbox_to_anchor=(0,1.016),ncol=3,fontsize=9.5,frameon=False,borderaxespad=0)
    a1.set_xticks(np.arange(-100,901,100))
    a2.set_xticks(np.arange(200,401,25))
    fig.text(.059,.825,'A    All six rules over the full score range',weight='bold',size=11)
    fig.text(.059,.446,'B    Three rules near the 300-point benchmark',weight='bold',size=11)
    fig.text(.059,.093,'At 250 points Carbon leads Random by 7.97 percentage points. At 300 the gap narrows to 0.86.\nAt 350 Random leads Carbon by 6.00 points, and Protection leads both with 55.50% of starts.\nThe vertical line marks the manual’s benchmark. Only that comparison was planned.',fontsize=9.9,linespacing=1.45)
    return fig

def embed(fig,plot):
    from io import BytesIO
    buf=BytesIO()
    plot.savefig(buf,format='png',dpi=330,bbox_inches='tight',pad_inches=.05)
    plt.close(plot)
    buf.seek(0)
    ax=fig.add_axes([.055,.365,.89,.45])
    ax.imshow(plt.imread(buf,format='png'))
    ax.axis('off')


def purchases():
    from figures import choices
    f=sheet(7,'What the strategies bought',
            'A purchase counts once per game, including a card subsequently replaced. A dash means\nno purchases. Categories can overlap. Panel B uses the same deals as Figure 6.')
    embed(f,choices())
    f.text(.059,.335,'Which options were available?',weight='bold',size=11)
    f.text(.059,.31,
           'In cooperative play Grid bought roof measures in 97.9% of starts and flexibility in 98.6%.\n'
           'It left gas heating unchanged. Its median final import was zero, yet direct heating still cost\n'
           '800 points. A low value on one track need not imply a low total.',va='top',size=10,linespacing=1.42)
    f.text(.059,.225,'Two additional modes in S5',weight='bold',size=11)
    f.text(.059,.20,
           'Creative mode exposes the entire deck and permits each card once. Carbon failed on all 500\n'
           'starts, each with green gas installed. Screened carbon achieved the benchmark on 496.\n'
           'Expert mode reveals up to three cards from a chosen category. Teams install at most one,\n'
           'discard the rest and may draw again. Directed rules rank piles by mean positive gain across\n'
           'remaining cards, assigning zero to illegal and unhelpful cards. Random chooses uniformly\n'
           'among piles with a legal option. Passing precedes pile choice. Carbon met the benchmark on\n'
           '116 starts and Screened carbon on 499. Each rule used 500 starts in each mode.',va='top',size=9.95,linespacing=1.42)
    return f


def prices():
    from figures import heat_pumps
    f=sheet(8,'Heat-pump timing and purchase prices',
            'A uses standard insulation (+3). B gives the continuous break-even grid intensity for each\n'
            'building and pump. C holds both cards fixed (+5 and COP 2). D allows offers to expire.')
    embed(f,heat_pumps(write=False))
    f.text(.059,.332,'Reading a tie',weight='bold',size=11)
    f.text(.059,.308,
           'Below a cell’s intensity, switching to the pump first saves points. Above it, insulation first\n'
           'saves points. The outlines show the same +5 card at starting protection zero and four.\n'
           'The vertical line in C marks 100 g CO₂e/kWh. The solid and dashed lines correspond to\n'
           'protection changes from 0 to 5 and from 4 to 9, respectively.',va='top',size=10,linespacing=1.42)
    f.text(.059,.207,'What if an early pump cost more?',weight='bold',size=11)
    f.text(.059,.182,
           'All five rules finished 10,000 deals each. The +1 and +2 cases charge extra budget units\n'
           'only when buying a pump below protection three. With +2, first-round pump purchases fell\n'
           'from 7,170 to 2,129. Relative to insulating first, the policy gained 883 successes and lost\n'
           '398. Its remaining advantage was 4.85 percentage points (95% interval 4.15 to 5.55).\n'
           'These prices are hypothetical. Neither rule that requires insulation pays the surcharge.\n'
           'See Notebook 08 for exact counts and alternative benchmark values.',va='top',size=10,linespacing=1.42)
    return f


def grids():
    from matplotlib.patches import Rectangle
    f=sheet(9,'Can the full deck still reach the target?',
            'Each row uses the same 10,000 deals. AT, DE and PL set the initial intensity.\n'
            'Fast and slow denote assumed declines. Prices stay fixed. All rates use all starts.')
    src=Path('grid_v2/results')
    full=pd.read_csv(src/'full_summary.csv').query("sample=='original'")
    scores=pd.read_csv(src/'summary.csv')
    paths=['board','AT_fast','AT_slow','DE_fast','DE_slow','PL_fast','PL_slow']
    labels=['Printed','AT fast','AT slow','DE fast','DE slow','PL fast','PL slow']
    def table(top,columns,rows):
        x=[.069,.263,.421,.582,.748,.926]
        for j,vals in enumerate([columns]+rows):
            y=top-j*.025
            fc=ink if j==0 else ('#e9f2f5' if j%2 else '#f7f9fa')
            f.add_artist(Rectangle((.058,y-.012),.884,.024,facecolor=fc,transform=f.transFigure))
            for k,(l,v) in enumerate(zip(x,vals)):
                f.text(l,y,str(v),size=9.3,color='white' if j==0 else ink,ha='left' if k==0 else 'right',
                       va='center',weight='bold' if j==0 or k==0 else 'normal')
    f.text(.059,.804,'A    Full deck with new purchase decisions',weight='bold',size=11.4)
    sc=full[full.rule=='budget_check'].set_index('path').loc[paths]
    c=full[full.rule=='decarbonizer'].set_index('path').loc[paths]
    def rate(n):return f'{n/100:.2f}%'
    table(.772,['Grid','Carbon','Screened','Difference','95% interval','Solvent¹'],
          [[name,rate(c.loc[k,'target']),rate(r.target),f'{r.difference_pp:.2f}',f'{r.lo:.2f} – {r.hi:.2f}',rate(r.finished)]
           for name,(k,r) in zip(labels,sc.iterrows())])
    f.text(.059,.568,'Carbon and Screened give solvent finishes below 300. Differences and paired Monte Carlo\n'
           'intervals use percentage points. ¹ Solvent includes every Screened carbon finish at any score.',
           fontsize=9.9,va='top',linespacing=1.4)
    f.text(.059,.501,'B    Restricted purchases with the original decisions held fixed',weight='bold',size=11.4)
    s=scores[scores.rule=='early'].set_index('path').loc[paths]
    q=scores[scores.rule=='insulate'].set_index('path').loc[paths]
    table(.469,['Grid','Pump first','Insulate first','Saving','95% interval','Pump wins'],
          [[name,f'{r["mean"]:.2f}',f'{q.loc[k,"mean"]:.2f}',f'{r.mean_saved:+.2f}'.replace('-','−'),
            f'{r.lo:.2f} to {r.hi:.2f}'.replace('-','−'),f'{int(r.lower):,}'] for name,(k,r) in zip(labels,s.iterrows())])
    f.text(.059,.265,'The first two columns are mean scores by purchase priority. Positive savings favour pump\n'
           'priority. The final column counts strictly lower scores for that rule. The cards may differ.\n'
           'The better mean score need not imply more wins on individual deals.',fontsize=9.9,va='top',linespacing=1.4)
    f.text(.059,.186,'C    Sensitivity to two accounting conventions',weight='bold',size=11.4)
    f.text(.059,.158,
           'Keep the full-deck purchases and budgets from A. Recalculate both the heat demand for\n'
           'pumps and the cap on ordinary PV shifting. The Screened carbon success rates become\n'
           +', '.join(rate(v) for v in sc.adjusted_target)+' in row order.\n'
           'Under PL slow, 650 starts had a pump at the first settlement, compared with 6,839 on the\n'
           'printed grid. Notebook 09 includes the additional waiting rule and longer purchase gaps.',
           fontsize=9.9,va='top',linespacing=1.4)
    return f


def challenges():
    from matplotlib.patches import Rectangle
    f=sheet(10,'What changes when the target moves?',
            'Optional targets were set using the original 10,000 deals. All success rates below use a\n'
            'separate set of 10,000 paired deals per rule at p = 0.05. Insolvent starts always fail.')
    src=Path('grid_v2/results')
    t=pd.read_csv(src/'targets.csv').set_index('path')
    u=pd.read_csv(src/'performance.csv').query("sample=='new'")
    labels=['Printed','AT fast','AT slow','DE fast','DE slow','PL fast','PL slow']
    types=['printed','relative','matched']
    random=u[u.rule=='random'].pivot(index='path',columns='criterion',values='hit').loc[t.index,types]/100
    matched=u[u.criterion=='matched'].pivot(index='path',columns='rule',values='hit').loc[t.index]/100
    f.text(.059,.806,'A    Three ways to set a challenge',weight='bold',size=11.4)
    f.text(.059,.778,'Scores must fall below the target',size=10,weight='bold',color=muted)
    f.text(.523,.778,'Random successes on new deals (%)',size=10,weight='bold',color=muted)
    cols=[.068,.252,.366,.49,.617,.764,.914]
    rows=[['Grid','Fixed','Relative','Matched','Fixed','Relative','Matched']]
    for name,k in zip(labels,t.index):
        rows.append([name,*map(str,t.loc[k,types]),*[f'{x:.2f}' for x in random.loc[k]]])
    for i,vals in enumerate(rows):
        y=.748-i*.026
        f.add_artist(Rectangle((.058,y-.0125),.884,.025,facecolor=ink if i==0 else
                     ('#e9f2f5' if i%2 else '#f7f9fa'),transform=f.transFigure))
        for j,(x,v) in enumerate(zip(cols,vals)):
            f.text(x,y,v,size=9.6,weight='bold' if i==0 or j in (0,3,6) else 'normal',
                   color='white' if i==0 else green if j in (3,6) else ink,ha='left' if j==0 else 'right',va='center')
    f.text(.059,.531,'Relative preserves approximately 300/839 of the untouched building’s score. Matched selects\n'
           'the multiple of ten closest in Random successes to the printed game’s 3,242 on the original\n'
           'deals. No other strategy entered this choice. Neither target changes what the rules buy.',
           fontsize=9.9,va='top',linespacing=1.4)
    f.text(.059,.45,'B    Does matching Random also match the other strategies?',weight='bold',size=11.3)
    f.text(.059,.421,'Share of all starts finishing below the matched target on the new deals (%)',size=10,color=muted)
    ax=f.add_axes([.197,.186,.738,.182])
    matrix(ax,matched[['random','insulator','decarbonizer','budget_check']].values,
           ['Random','Protection','Carbon','Screened'],labels,lambda n:f'{n:.2f}',fs=9.6)
    f.text(.059,.147,'In Germany the matched targets give Random similar rates on both paths. Protection reaches\n'
           '42.11% and 55.90%, compared with 23.48% on the printed grid. Even a close match in total\n'
           'success can mask changed outcomes. On DE slow, Random gained 774 successes and lost\n'
           '792 relative to the printed game on the same deals. These are simulated choices.',
           fontsize=9.9,va='top',linespacing=1.4)
    return f


if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Renovation_Game_National_Supplement.pdf')
    with PdfPages(dest,metadata={'Title':'The Renovation Game | Supplementary Figures S1–S10'}) as pdf:
        for plot in [score_shapes,profile,cardpage,lambda:cardpage(True),context,thresholds,purchases,prices,grids,challenges]:
            f=plot()
            pdf.savefig(f)
            plt.close(f)
