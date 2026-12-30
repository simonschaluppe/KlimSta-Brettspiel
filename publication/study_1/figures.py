"""Generate print figures from the protocol, scoring equations and tables."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
import pandas as pd
import numpy as np
plt.rcParams.update({'font.size':9,'text.color':'#142E46','axes.labelcolor':'#142E46','xtick.color':'#142E46','ytick.color':'#142E46','font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True})
out=Path('figures')
out.mkdir(exist_ok=True)
ink='#142E46';blue='#145D8A';green='#067468';red='#AF4525';light='#CEDDE7'
def save(i):
    plt.savefig(out/f'fig{i}.png',dpi=420,bbox_inches='tight',pad_inches=.05)
    plt.close()
def canvas(h):
    fig,ax=plt.subplots(figsize=(7,h))
    ax.set(xlim=(0,100),ylim=(0,100)); ax.axis('off')
    return ax
def box(x1,x2,y,h,head,sub,color=blue):
    ax.add_patch(Rectangle((x1,y-h/2),x2-x1,h,facecolor=color,alpha=.085))
    ax.plot([x1,x2],[y+h/2]*2,color=color,lw=1.6)
    ax.text((x1+x2)/2,y+h*.23,head,ha='center',va='center',color=color,weight='bold',size=9.6)
    ax.text((x1+x2)/2,y-h*.15,sub,ha='center',va='center',size=8.6)
def arrow(x1,y1,x2,y2):
    ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',lw=1,color=ink,shrinkA=1,shrinkB=1))
ax=canvas(1.70)
for i,(head,sub,col) in enumerate([('Offer','Reveal 12 cards\nfrom one deck',blue),('Purchase','Check conditions\nand pay now',blue),('Score','Count installation\nand operation',green),('Settle','Apply heat, grid\nand satisfaction',green)]):
    box(i*26,i*26+22,72,49,head,sub,col)
    if i:arrow(i*26-4,72,i*26,72)
ax.text(0,30,'Budget ≥ 0',color=green,weight='bold')
ax.text(18,30,'Carry funds and building forward. Finish after round 4.')
ax.text(0,8,'Budget < 0',color=red,weight='bold')
ax.text(18,8,'Stop at this settlement. No final score enters the comparison.')
save(1)
ax=canvas(2.4)
for i,(title,sub,col) in enumerate([('Insulation','Protection rises\nfrom 0 to 3',blue),('Heat demand','200 → 140\nkWh/m² per year',blue),('Gas heating','140 × 0.20 × 5\n= 140 points',green),('Round total','140 + 20 grid\n+ 20 install = 180',green),('Small PV','Generation rises\nfrom 0 to 2',blue),('Direct use','2 ÷ 2 = 1 unit\nof grid relief',blue),('Grid imports','7 × 0.10 × 5 × 5\n= 17.5 → 18 points',green),('Round total','200 gas + 18 grid\n= 218',green)]):
    y=77 if i<4 else 32
    x=i%4*26
    box(x,x+22,y,36,title,sub,col)
    if x:arrow(x-4,y,x,y)
ax.text(0,2,'Without either purchase the same building scores 200 for gas and 20 for electricity.',size=8.5)
save(2)
t=pd.read_csv('results/timing.csv')
fig,ax=plt.subplots(figsize=(6.8,2.38))
ax.set(xlim=(.94,4.7),ylim=(20,355),xticks=[1,2,3,4],xticklabels=['Round 1','Round 2','Round 3','Round 4'],yticks=[100,200,300],ylabel='Cumulative points')
ax.grid(axis='y',color='#DBE3E9',lw=.8)
ax.axhline(300,color=ink,ls='--',lw=1)
for case,col,m,label in [('AB',red,'o','Insulation first'),('BA',blue,'s','Biomass first')]:
    a=t[(t.pair=='heat')&(t['case']==case)]
    ax.plot(a['round'],a.cumulative,marker=m,color=col,lw=2,ms=5)
    for x,y in zip(a['round'],a.cumulative):
        if x<4: ax.text(x,y+(13 if case=='AB' else -16),str(y),color=col,ha='center',va='bottom' if case=='AB' else 'top',weight='bold')
        else: ax.text(4.09,y+(24 if case=='AB' else 0),str(y),weight='bold',color=col,va='center',size=11)
    ax.text(1.02,243 if case=='AB' else 117,label,color=col,weight='bold')
ax.tick_params(length=0,pad=6)
save(3)
a=pd.read_csv('results/summary.csv').iloc[:6].iloc[[5,1,0,2,3,4]]
fig,ax=plt.subplots(figsize=(6.8,2.4))
left=np.zeros(len(a))
for series,label,color,col in [(a.target,'Below 300',green,'white'),(a.completed-a.target,'300 or more',light,ink),(a.n-a.completed,'Insolvent',red,'white')]:
    val=series.to_numpy()/100
    ax.barh(range(6),val,left=left,color=color,height=.68,label=label)
    for i,x in enumerate(val):
        if x>8:ax.text(left[i]+x/2,i,f'{x:.1f}%',ha='center',va='center',color=col,weight='bold',size=8.5)
    left+=val
ax.set(yticks=range(6),yticklabels=['Screened carbon','Carbon','Random','Protection','Grid','Satisfaction'],xlim=(0,100),xticks=[])
ax.invert_yaxis(); ax.tick_params(length=0)
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,.965),frameon=False)
save(4)
