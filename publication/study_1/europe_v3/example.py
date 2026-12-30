"""Reproduce the selected German classroom example and check each purchase path."""
import pandas as pd
import numpy as np
from experiment import HERE, SAMPLES, climates, v1, schedules, python_model, compile_engine
from audit_decisions import reference


def trace_case():
    start = SAMPLES['original']
    seed = start+22
    valid,arms = schedules(start,v1.streams(start,23))
    assert valid[-1]
    a,b = (arms[k][-1] for k in ('neither','pump'))
    i,j = np.flatnonzero(a!=b)
    assert 12<=i<24 and 24<=j<36 and a[i]==b[j] and b[i]==a[j]
    assert (v1.IDS[a[i]],v1.IDS[b[i]])==('window_repl_wood_alu','decentralized_air_source_heat_pump')
    table = v1.tables(climates().loc['DE'],'slow','pv')
    run = compile_engine()
    rows = []
    with python_model(table):
        for cell,stream in [('neither',a),('pump',b)]:
            for rule,result in run(table,stream[None,:],2).items():
                trace = []
                np.testing.assert_array_equal(result[0],reference(seed,stream,rule,trace))
                for row in trace:
                    rows.append(dict(seed=seed,iso='DE',pace='slow',cell=cell,rule=rule,**row))
    return pd.DataFrame(rows)


if __name__=='__main__':
    trace_case().to_csv(HERE/'results/example.csv',index=False)
