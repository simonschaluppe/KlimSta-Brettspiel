"""Cross-check choices, purchases, budgets and component scores in the Python game."""
from random import Random
import numpy as np
from experiment import (v1,game,climates,compile_engine,schedules,python_model,
                        PUMPS,INSULATION,COMPONENTS,RULES,SAMPLES)


def reference(seed,hand,policy,trace=None):
    g = game.Game([[v1.IDS[t] for t in row] for row in hand[:48].reshape(4,12)])
    passes = Random(f'pass:{seed}')
    choices = Random(f'choice:{seed}')
    first_change = event = pump = insulation = 0

    def operating(s,i):
        e = s.balance(i)[0]
        return e['heating']+e['grid']+e['operating']

    def future(s):
        return sum(operating(s,j) for j in range(r,4))+s.balance(r)[0]['instant']

    def safe(s):
        funds = s.budget
        for j in range(r,4):
            funds += sum(s.balance(j)[1].values())
            if funds<0:
                return False
        return True

    def forbidden(s,c):
        return c in PUMPS and not (INSULATION & s.active)

    def winner(ranks,rng):
        if not ranks:
            return None
        high = max(ranks.values())
        return rng.choice([c for c,v in ranks.items() if v==high])

    for r in range(4):
        while (visible:=g.choices()) and passes.random()>=.05:
            states = {c:g.preview(c) for c in visible}
            states = {c:a for c,a in states.items() if safe(a)}
            base = future(g)
            ranks = {}
            for c,a in states.items():
                if forbidden(g,c) and (policy in ('fabric','pair_gate') or
                        (policy=='opening' and r==0) or (policy=='protection' and g.tracks['ws']==0)):
                    continue
                gain = base-future(a)
                rank = (gain,a.budget,gain)
                if policy in ('pair','pair_gate'):
                    for z in g.access.visible:
                        if c==z or not a.allowed(game.CARDS[z]):
                            continue
                        if policy=='pair_gate' and forbidden(a,z):
                            continue
                        ab = a.preview(z)
                        if safe(ab):
                            rank = max(rank,(base-future(ab),ab.budget,gain))
                if rank[0]>0:
                    ranks[c] = rank
            old = choices.getstate()
            choice = winner(ranks,choices)
            if choice is None:
                break
            if policy=='horizon' and not first_change:
                probe = Random(0)
                probe.setstate(old)
                z = winner({c:v for c,v in ranks.items() if not forbidden(g,c)},probe)
                if choice!=z or probe.getstate()!=choices.getstate():
                    first_change = r+1
                    if choice not in PUMPS:
                        event = 4
                    elif INSULATION.intersection(states):
                        event = 3
                    elif INSULATION.intersection(g.access.visible):
                        event = 2
                    else:
                        event = 1
            if policy in ('running','visible') and forbidden(g,choice):
                alternatives = {c:v for c,v in ranks.items() if c in INSULATION and
                                (policy=='visible' or operating(states[c],r)<operating(states[choice],r))}
                if alternatives:
                    choices.setstate(old)
                    choice = winner(alternatives,choices)
            g.play(choice)
            if choice in PUMPS and not pump:
                pump = r+1
            if choice in INSULATION and not insulation:
                insulation = r+1
        row = g.end_round()
        if trace is not None:
            trace.append(dict(round=r+1,played=' '.join(row['played']),points=row['vp'],
                              budget=row['budget'],heat=row['heat'],protection=row['tracks']['ws']))
    imports = [t['grid_import'] for t in g.rounds]
    at_close = next((t['round'] for t in g.rounds if t['heat']=='WP'),0)
    first = g.rounds[0]
    return [g.vp,int(g.completed),sum(len(t['played']) for t in g.rounds),g.budget,
            game.HEAT.index(g.heat),at_close,len(imports),max(imports),sum(imports),
            *(sum(t['emissions'][k] for t in g.rounds) for k in COMPONENTS),
            first_change,event,pump,insulation,first['vp'],first['budget'],game.HEAT.index(first['heat'])]


def validate():
    run = compile_engine()
    n = 0
    for start in SAMPLES.values():
        initial = v1.streams(start,100)
        valid,arms = schedules(start,initial)
        for i,(iso,row) in enumerate(climates().query('included').iterrows()):
            for j,pace in enumerate(v1.SHARES):
                b = v1.tables(row,pace,'pv')
                idx = i*2+j
                with python_model(b):
                    result = run(b,initial)
                    for rule in RULES:
                        np.testing.assert_array_equal(result[rule][idx],reference(start+idx,initial[idx],rule))
                        n += 1
                    early = np.flatnonzero(valid&(result['horizon'][:,13]==1)&
                                           np.isin(result['horizon'][:,14],[1,2,3]))
                    if len(early):
                        t = early[0]
                        for deals in arms.values():
                            for rule,x in run(b,deals[t:t+1],2).items():
                                np.testing.assert_array_equal(x[0],reference(start+t,deals[t],rule))
                                n += 1
    print(f'{n} Python game replays agree on all fields.')


if __name__=='__main__':
    validate()
