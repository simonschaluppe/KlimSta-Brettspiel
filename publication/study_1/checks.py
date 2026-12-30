"""Controlled plays and explicit reference calculations, separate from simulations."""
import csv, sys, json, statistics
from pathlib import Path
from run import Game, CARDS, HERE
from game import BOARD as b
d=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'

def save(name,rows):
    with (d/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def play(plan):
    used=[c for cards in plan for c in cards]
    unused=iter(c for c in CARDS if c not in used)
    hands=[cards+[next(unused) for _ in range(12-len(cards))] for cards in plan]
    game=Game(hands)
    for cards in plan:
        for c in cards: game.play(c)
        r=game.end_round()
        assert r['budget']>=0
    assert game.completed
    return game

ins='insulation_standard_fossil'
records=[]
for name,A,B,pre in [('heat',ins,'biomass_boiler',[]),('pv','pv_minimal','BESS_small',[]),
                     ('pump','decentralized_air_source_heat_pump','low_temperature_radiator',[[ins]])]:
    games={}
    for label,steps in [('none',[[]]),('A',[[A]]),('B',[[B]]),('both',[[A,B]]),
                        ('AB',[[A],[B]]),('BA',[[B],[A]])]:
        plan=pre+steps+[[] for _ in range(4-len(pre)-len(steps))]
        g=games[label]=play(plan)
        for r in g.rounds:
            records.append(dict(pair=name,case=label,round=r['round'],played=' '.join(r['played']),
                **r['tracks'],heat=r['heat'],imports=r['grid_import'],heat_score=r['emissions']['heating'],
                grid_score=r['emissions']['grid'],install=r['emissions']['instant'],
                points=r['round_vp'],cumulative=r['vp'],budget=r['budget']))
    for k in ['tracks','active','slots','heat']:
        assert getattr(games['AB'],k)==getattr(games['BA'],k)==getattr(games['both'],k)
    for label,g in games.items():
        print(name,label,g.vp,[r['budget'] for r in g.rounds],[r['round_vp'] for r in g.rounds])
save('timing',records)

# Nominal inputs transcribed from the frozen design workbook (see provenance).
rows=[]
for fuel,factor,table in zip(['gas','biomass','district','green_gas'],[.2,.05,.05,0],b['heating_vp']):
    for w,val in enumerate(table):
        ref=(200-20*w)*factor*5
        assert val==round(ref)
        rows.append(dict(fuel=fuel,w=w,reference=ref,board=val))
save('heat',rows)
rows=[]
for i,factor in enumerate([.1,.05,.03,.015]):
    for g,v in enumerate(b['grid_vp'][i]):
        ref=25*factor*g
        assert abs(v-ref)<=.500001
        rows.append(dict(round=i+1,imports=g,reference=ref,board=v,error=v-ref))
save('grid',rows)
rows=[]
for e,cop in enumerate([2,2.5,3.333,4.54545,6.66],1):
    for w,v in enumerate(b['hp_grid'][e-1]):
        nominal=(200-20*w)/(5*cop)
        sheet=(180-20*w)/(5*cop)
        assert v==round(sheet)
        rows.append(dict(e=e,cop=cop,w=w,nominal=nominal,sheet=sheet,board=v,
                         total_error=v-nominal,rounding=v-sheet))
save('hp',rows)
print('hp',statistics.mean(abs(r['total_error']) for r in rows),max(abs(r['total_error']) for r in rows),
      max(abs(r['rounding']) for r in rows))
for seqs in (b['hp_grid'],zip(*b['hp_grid'])):
    diffs=[a-z for seq in seqs for a,z in zip(seq,seq[1:])]
    print('ties',diffs.count(0),len(diffs)); assert min(diffs)>=0
rows=[]
for pv in range(10):
    for s in range(10):
        for flexible in (0,1):
            credit=-b['production_grid'][pv]-b['storage_grid'][s if flexible else min(s,pv)]
            direct=pv//2
            bound=direct+min(s,pv-direct)
            rows.append(dict(pv=pv,storage=s,flexible=flexible,credit=credit,
                       ideal_pv_shift=bound,exceeds_pv=max(0,credit-pv)))
save('pv',rows)
print('excess',sum(r['exceeds_pv']>0 and not r['flexible'] for r in rows))
