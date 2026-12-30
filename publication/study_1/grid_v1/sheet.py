"""Generate the printable alternative grid-point table from the archived simulation inputs."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ink = '#172F47'
muted = '#435C70'
green = '#036D65'
blue = '#205484'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
fig = plt.figure(figsize=(210/25.4,297/25.4))
ax = fig.add_axes([0,0,1,1],xlim=(0,595),ylim=(842,0))
ax.axis('off')


def label(x,y,s,fs=9,col=ink,bold=False,align='left'):
    ax.text(x,y,s,fontsize=fs,color=col,ha=align,va='center',weight='bold' if bold else 'normal')


def box(x,y,w,h,fc):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=fc,lw=0))


with (HERE/'results/lookup.csv').open() as stream:
    values = {(r['path'],int(r['round'])):r for r in csv.DictReader(stream)}
label(27,30,'THE RENOVATION GAME     /     ELECTRICITY SCENARIOS',9,green,True)
label(568,30,'MODEL 1.1.0     •     OPTIONAL TABLE',8,muted,True,'right')
box(27,41,541,1,green)
label(27,62,'Grid imports to emissions points',18,ink,True)
label(27,84,'Choose one path for all four rounds. Find the grid import on the left, then read the round column.',10)
label(27,99,'Replace only the grid points on the scoring board. Keep the printed electricity bill and all other scores.',10)
groups = [('AT_fast','AT  /  Fast',green),('AT_slow','AT  /  Slow',green),
          ('PL_fast','PL  /  Fast',blue),('PL_slow','PL  /  Slow',blue)]
box(27,115,40,52,ink)
for y,s in [(125,'Grid'),(142,'import'),(158,'units')]:
    label(47,y,s,8.5,'white',True,'center')
for j,(key,name,col) in enumerate(groups):
    left=69+125*j
    box(left,115,123,20,col)
    box(left,135,123,32,'#e1f1ee' if j<2 else '#e4edf7')
    label(left+61.5,125,name,10,'white',True,'center')
    for r in range(1,5):
        x=left+(r-.5)*30.75
        label(x,144,'R'+str(r),9,col,True,'center')
        label(x,159,values[key,r]['intensity'],8.5,muted,False,'center')
for g in range(36):
    y=168+14.25*g
    emphasis = g in (8,26)
    box(27,y,40,14.25,ink if emphasis else '#d9e3eb')
    label(47,y+7,str(g),9.2,'white' if emphasis else ink,True,'center')
    for j,(key,name,col) in enumerate(groups):
        left=69+125*j
        box(left,y,123,14.25,'#fce4c7' if emphasis else ('#edf3f7' if g%2 else '#fafbfc'))
        if g and g%5==0:
            box(left,y,123,.48,'#a9bacc')
        for r in range(1,5):
            n=int(values[key,r]['g'+str(g)])
            assert n==round(g*int(values[key,r]['intensity'])/40)
            label(left+(r-.5)*30.75,y+7,str(n),9,ink,emphasis,'center')
label(27,702,'Try the two highlighted rows',11,green,True)
label(27,719,'Start with gas and no insulation. Deep insulation (+5) leaves 100 gas points and 8 grid units.',9.8)
label(27,733,'The decentralised air-source pump alone leaves 0 gas points and 26 grid units. Buy the other card',9.8)
label(27,747,'next round. Compare 100 plus row 8 with row 26. Which order saves points in R1? What about R3?',9.8)
box(27,763,541,.8,'#a9bacc')
label(27,777,'Small numbers below R1–R4 give g CO₂e/kWh. Table cells give points. Write large totals separately.',8.6,muted)
label(27,790,'AT and PL use 2023 starting values for Austria and Poland. Later intensities are illustrative scenarios.',8.6,muted)
label(27,803,'European Commission, C(2025) 4674 final, Annex, Table 5. Calculation and assumptions in Notebook 09.',8.6,muted)
fig.savefig(HERE/'Grid_Scenarios.pdf',metadata={'Title':'The Renovation Game | Optional electricity tables'})
plt.close(fig)
