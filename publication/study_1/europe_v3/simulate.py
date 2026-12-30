"""Estimate policy contrasts, first affected decisions and future-offer interventions."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd
from experiment import (HERE, OLD, RULES, FIELDS, CELLS, N, SAMPLES, COMPONENTS,
                        v1, climates, compile_engine, schedules)

OUT = HERE/'results'


def hash_array(x):
    return sha256(x.astype('<i4').tobytes()).hexdigest()


def contrast(diff):
    delta = diff.mean()
    half = 1.96*diff.std(ddof=1)/np.sqrt(len(diff))
    return dict(delta=delta,lo=delta-half,hi=delta+half,lower=(diff<0).sum(),
                tied=(diff==0).sum(),higher=(diff>0).sum())


def pathways(key,h,f):
    """Exposure at the first changed decision, then observed outcomes under the gate."""
    d = f[:,0]-h[:,0]
    event = h[:,14]
    exposure = np.isin(event,[1,2,3])
    assert (d[event==0]==0).all()
    assert (h[exposure,13]==h[exposure,15]).all()
    assert ((f[exposure,15]==0)|(f[exposure,15]>=h[exposure,15])).all()
    never = f[:,15]==0
    outcome = np.select([event==0,event==4,never&(f[:,16]==0),never,f[:,15]==h[:,15]],
                        ['unchanged','tie','no_pump_no_ins','no_pump_after_ins','same_round'],
                        default='later_pump')
    for axis,groups in [('offer',{'unchanged':event==0,'tie':event==4,'absent':event==1,
                                 'unaffordable':event==2,'available':event==3}),
                        ('purchase',{name:outcome==name for name in
                                     ['unchanged','tie','same_round','later_pump','no_pump_no_ins','no_pump_after_ins']}),
                        ('round',{str(i):h[:,13]==i for i in range(5)})]:
        for group,mask in groups.items():
            yield dict(**key,axis=axis,group=group,n=mask.sum(),total_delta=d[mask].sum(),
                       total_r1=(f[mask,17]-h[mask,17]).sum(),ins_bought=(f[mask,16]>0).sum(),
                       pump_bought=(f[mask,15]>0).sum(),lower=(d[mask]<0).sum(),
                       higher=(d[mask]>0).sum())


def offer_test(key,b,engine,valid,arms,h,f,counts,total,records):
    eligible = (h[:,13]==1)&np.isin(h[:,14],[1,2,3])
    take = eligible&valid
    n = take.sum()
    assert n>0
    counts[take]+=1
    initial = None
    for cell,stream in arms.items():
        a,z = engine(b,stream[take],2).values()
        for rerun,original in [(a,h),(z,f)]:
            np.testing.assert_array_equal(rerun[:,17:],original[take,17:])
        assert np.all(a[:,15]==1)
        total[cell][take,:] += np.column_stack([a[:,0],z[:,0],(z[:,15]>0),(z[:,16]>0)])
        gap = z[:,0]-a[:,0]
        if initial is None:
            initial = gap
        to_insulate = (initial>0)&(gap<0)
        to_horizon = (initial<0)&(gap>0)
        records.append(dict(**key,cell=cell,exposed=eligible.sum(),n=n,
                            favour_gate=(gap<0).sum(),tie=(gap==0).sum(),
                            to_insulate=to_insulate.sum(),to_horizon=to_horizon.sum(),
                            first_flip=(SAMPLES[key['sample']]+np.flatnonzero(take)[to_insulate][0]
                                        if to_insulate.any() else 0),
                            horizon=a[:,0].sum(),fabric=z[:,0].sum(),gate_pump=(z[:,15]>0).sum(),
                            gate_insulation=(z[:,16]>0).sum(),r1_gap=(z[:,17]-a[:,17]).sum(),
                            sha256=hash_array(np.stack([a,z]))))


def intervention_summary(sample,counts,total):
    # Ratios of sums cluster repeated settings of the same deal by seed.
    gap = {name:(v[:,1]-v[:,0]) for name,v in total.items()}
    a,i,p,b = (gap[name] for name in CELLS)
    contrasts = dict(**gap,ins_only=i-a,pump_only=p-a,both_vs_neither=b-a,
                     interaction=b-i-p+a,ins_average=(i-a+b-p)/2,pump_average=(p-a+b-i)/2)
    for name,num in contrasts.items():
        estimate = num.sum()/counts.sum()
        residual = num-estimate*counts
        half = 1.96*residual.std(ddof=1)*np.sqrt(N)/counts.sum()
        yield dict(sample=sample,contrast=name,eligible=counts.sum(),seeds=(counts>0).sum(),
                   delta=estimate,lo=estimate-half,hi=estimate+half)


def run():
    countries = climates().query('included')
    old = pd.read_csv(OLD/'results/runs.csv').set_index(['iso','pace','step','rule'])
    engine = compile_engine()
    runs, routes, pooled, offers, contrasts = [],[],[],[],[]
    for sample,start in SAMPLES.items():
        draws = v1.streams(start,N)
        valid,arms = schedules(start,draws)
        scores = {}
        counts = np.zeros(N,dtype=np.int64)
        total = {name:np.zeros((N,4),dtype=np.int64) for name in CELLS}
        for iso,row in countries.iterrows():
            for pace in v1.SHARES:
                key = dict(sample=sample,iso=iso,pace=pace)
                b = v1.tables(row,pace,'pv')
                results = engine(b,draws)
                h,f = results['horizon'],results['fabric']
                assert (h[h[:,13]!=1,0]==results['opening'][h[:,13]!=1,0]).all()
                scores[iso,pace] = np.stack([v[:,0] for v in results.values()])
                for rule,x in results.items():
                    if sample=='original' and rule in ('horizon','fabric','pair'):
                        assert hash_array(x[:,:13])==old.loc[(iso,pace,'pv',rule),'sha256']
                    if rule in ('fabric','pair_gate'):
                        assert np.all((x[:,15]==0)|((x[:,16]>0)&(x[:,16]<=x[:,15])))
                    base = results['pair'] if rule=='pair_gate' else h
                    runs.append(dict(**key,rule=rule,n=N,mean=x[:,0].mean(),r1=x[:,17].mean(),
                                     pump=(x[:,15]>0).sum(),insulation=(x[:,16]>0).sum(),
                                     **dict(zip(COMPONENTS,x[:,9:13].mean(axis=0),strict=True)),
                                     **contrast(x[:,0]-base[:,0]),sha256=hash_array(x)))
                routes.extend(pathways(key,h,f))
                offer_test(key,b,engine,valid,arms,h,f,counts,total,offers)
            print(sample,iso,flush=True)
        for group,members in [('main',countries.index),('strict',countries.query('strict').index)]:
            for path in ['both','fast','slow']:
                panel = np.stack([v for (i,p),v in scores.items() if i in members and path in ('both',p)])
                for idx,rule in enumerate(RULES):
                    ref = RULES.index('pair') if rule=='pair_gate' else 0
                    change = (panel[:,idx]-panel[:,ref]).mean(axis=0)
                    pooled.append(dict(sample=sample,group=group,pace=path,rule=rule,cases=len(panel),
                                       mean=panel[:,idx].mean(),**contrast(change)))
        contrasts.extend(intervention_summary(sample,counts,total))
    from example import trace_case
    return dict(scores=runs,pathways=routes,pooled=pooled,offers=offers,interventions=contrasts,
                example=trace_case())


def save(data):
    sources = [HERE/name for name in ('decisions.cpp','experiment.py','simulate.py','example.py','audit_decisions.py')]
    sources += [OLD/name for name in ('engine.py','strategies.cpp','inputs/cdd.csv','results/runs.csv')]
    sources += [v1.HERE/name for name in ('replay.py','replay.cpp','inputs/countries.csv','results/orders.csv.gz')]
    sources += [v1.MODEL/name for name in ('cards.csv','board.json','game.py','modes.py','strategies.py')]
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        tmp=Path(tmp)
        for name,rows in data.items():
            pd.DataFrame(rows).to_csv(tmp/(name+'.csv'),index=False,float_format='%.11g')
        manifest = dict(version='europe_v3',model='1.1.0',python='CPython 3.13.6',n=N,
                        starts=len(data['scores'])*N,controlled_replays=2*sum(int(z['n']) for z in data['offers']),
                        seeds=SAMPLES,fields=FIELDS,rules=RULES,pass_probability=.05,cop=v1.COP,
                        input_hashes={str(p.relative_to(HERE,walk_up=True)):sha256(p.read_bytes()).hexdigest()
                                      for p in sources},
                        results={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(tmp.glob('*.csv'))})
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        OUT.mkdir(exist_ok=True)
        for path in tmp.iterdir():
            path.replace(OUT/path.name)


if __name__=='__main__':
    save(run())
