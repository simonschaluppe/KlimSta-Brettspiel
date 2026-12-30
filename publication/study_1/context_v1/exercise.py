"""Generate two independent half-page prompts and an answer sheet from the printed rules."""
from pathlib import Path
import csv, json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.font_manager import findfont, FontProperties

base=Path(__file__).resolve().parents[2]/'klimsta_v1_1_0'
board=json.loads((base/'board.json').read_text())
with (base/'cards.csv').open(encoding='utf-8-sig') as f:
    cards={r['heat']:int(r['cost']) for r in csv.DictReader(f) if r['heat'] in ['GG','FW']}
def balance(heat,w,b):
    h=3 if heat=='GG' else 2
    return b-cards[heat]+board['heating_budget'][h][w]+board['grid_budget'][8]+board['satisfaction_budget'][3]
assert [balance('GG',w,3) for w in [0,7,8]]==[-15,-1,1]
assert [balance('FW',w,2) for w in [3,0]]==[1,-1]
assert board['heating_vp'][2][3]==35
for font,weight in [('Regular','normal'),('Bold','bold')]:
    pdfmetrics.registerFont(TTFont(font,findfont(FontProperties(family='DejaVu Sans',weight=weight))))
w,h=A4
navy='#183048'
teal='#006E65'
blue='#1A5480'
pale='#E9F4F2'
muted='#465D70'
c=Canvas(str(Path(__file__).with_name('Renovation_Game_Player_Exercise.pdf')),pagesize=A4,invariant=1)
c.setTitle('The Renovation Game | Can we pay the next bill?')
c.setAuthor('KlimSta | The Renovation Game')
def text(y,s,size=10,colour=navy,bold=False,x=38):
    font='Bold' if bold else 'Regular'
    assert pdfmetrics.stringWidth(s,font,size)+x<w-27,s
    c.setFillColor(HexColor(colour))
    c.setFont(font,size)
    c.drawString(x,h-y,s)
def rule(y,col='#C3D2D8'):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(.65)
    c.line(38,h-y,w-38,h-y)
def card(y,case,question,desc,labels,values,prompt):
    text(y+31,'THE RENOVATION GAME     /     '+case,9,teal,True)
    rule(y+41,teal)
    text(y+70,question,18,navy,True)
    text(y+93,desc)
    text(y+111,'Buy only this card. Pay its price now. Then add the three signed entries to what is left.')
    c.setFillColor(HexColor(pale))
    c.rect(38,h-y-174,w-76,47,stroke=0,fill=1)
    for i,(l,v) in enumerate(zip(labels,values)):
        x=47+i*103
        text(y+144,l,8.5,teal,True,x)
        text(y+164,v,13,navy,True,x)
    text(y+196,'1    Can you buy the card? How much money remains immediately after the purchase?',10,navy,True)
    rule(y+225)
    text(y+246,'2    Show your balance after the bill. Can you keep playing? Zero is enough.',10,navy,True)
    rule(y+278)
    text(y+299,'3    '+prompt,10,navy,True)
    rule(y+330)
    rule(y+357)
    text(y+385,'Use budget units for money. The score counts emissions points separately. Answer on your own.',9,muted)
labels=['Starting funds','Card price','Heating','Electricity','Satisfaction']
card(0,'A     /     BEFORE PLAY','Can we pay for green gas?',
     'Protection is 0. Switching to green gas gives zero direct heating points this round.',
     labels,['3','2','−18','−1','+3'],'Why can a card with zero direct heating points still leave a team short of money?')
c.setDash(4,4)
rule(h/2)
c.setDash()
card(h/2,'B     /     AFTER PLAY','Should we connect to district heating?',
     'A different building has protection 3. District heating gives 35 direct heating points this round.',
     labels,['2','1','−2','−1','+3'],'At protection 0, heating would cost 4 instead of 2. What changes and why?')
c.showPage()
text(42,'THE RENOVATION GAME     /     FACILITATOR GUIDE',9,teal,True)
rule(53,teal)
text(89,'Can we pay the next bill?',22,navy,True)
text(114,'A short feasibility exercise for the cooperative board game',11,blue,True)
text(150,'How to use the two slips',13,teal,True)
for i,s in enumerate([
    'Cut the first sheet in half. Give out A before play and collect it before group discussion.',
    'During play, let the team explain a bill aloud before the table lookup. After play, give each',
    'player B individually. Hold the answer key until both tasks are finished. A calculator is fine.']):
    text(172+i*16,s)
text(245,'A    Green gas',13,teal,True)
text(269,'3 − 2 = 1 remaining.       1 − 18 − 1 + 3 = −15 after the bill.',12,navy,True)
text(292,'The purchase is legal. The team runs out of money at settlement. The zero on the emissions')
text(308,'track does not pay the heating bill. The high charge is a deliberate game assumption.')
text(351,'B    District heating',13,teal,True)
text(375,'2 − 1 = 1 remaining.       1 − 2 − 1 + 3 = +1 after the bill.',12,navy,True)
text(399,'The team can continue. At protection 0 the same calculation gives 1 − 4 − 1 + 3 = −1.')
text(415,'Higher heat demand increases the recurring charge. The price of the connection stays fixed.')
text(456,'What to record for each response',13,teal,True)
for i,(l,s) in enumerate([
    ('Purchase','Gives the correct price and the funds left before settlement.'),
    ('Balance','Includes all three entries with the correct signs and total.'),
    ('Decision','Predicts correctly whether the team can continue after settlement.'),
    ('Explanation','A separates points and money. B explains why protection changes the bill.')]):
    text(483+i*27,l,10,blue,True)
    text(483+i*27,s,9.3,x=139)
text(603,'Mark each item separately as correct, incorrect or missing. A good explanation can accompany')
text(619,'an arithmetic slip. Note where the player needed help or a term was unclear.')
rule(647)
text(674,'Debrief',13,teal,True)
text(698,'Keep A’s other entries fixed. A protection level of 7 gives a heating charge of 4 and a final')
text(714,'balance of −1. At level 8 the charge falls to 2 and the balance becomes +1. Ask the team to')
text(730,'explain the change. These hypothetical cases use the printed budget table.')
text(767,'The two prompts differ in difficulty. They test whether the task is understandable and elicit',9.5,muted)
text(782,'reasoning. A difference in scores alone cannot establish that the game caused learning.',9.5,muted)
rule(798,teal)
text(817,'KLIMSTA     /     MODEL 1.1.0                                    PROPOSED EXERCISE     /     NO PARTICIPANT DATA',8,teal,True)
c.save()
