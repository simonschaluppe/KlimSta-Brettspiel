"""Check the reported contrasts and optionally compare a full replay with the archive."""
import csv
import gzip
import json
from pathlib import Path
import sys

ARCHIVE = Path(__file__).resolve().parent / 'results'


def read(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def check(folder):
    assert __debug__
    for table, limits, end, totals in [('printed', (55,130), (80,3,2), [118,133,228,127]),
                                       ('common', (50,128), (80,0,5), [127,142,232,136])]:
        all_orders = read(folder/f'orders_{table}.csv')
        assert len({(r['initial'],r['first_round'],r['pump'],r['insulation']) for r in all_orders}) == 450
        for level in range(5):
            matched = [r for r in all_orders if int(r['initial'])==level and r['saved']]
            diffs = [int(r['insulation_first'])-int(r['pump_first']) for r in matched]
            assert len(diffs) == 85 and diffs == [int(r['saved']) for r in matched]
            directions = (sum(x>0 for x in diffs), diffs.count(0), sum(x<0 for x in diffs))
            assert directions == ((85,0,0) if level < 4 else end)
            if level == 0:
                assert (min(diffs),max(diffs)) == limits
                assert sum(int(r['pump_first'])<300<=int(r['insulation_first']) for r in matched) == (
                    22 if table=='printed' else 19)
            for r in matched:
                assert int(r['saved']) == int(r['gas']) - int(r['extra_grid'])
                assert int(r['extra_units']) > 0
                assert abs(float(r['crossover_g'])*int(r['extra_units'])/40-int(r['gas'])) < 1e-8
        paths = read(folder/f'example_{table}.csv')
        assert [int(r['cumulative']) for r in paths if r['round']=='4'] == totals
        for r in paths:
            assert sum(int(r[k]) for k in ('heating','grid','instant','operating')) == int(r['points'])
    with gzip.open(folder/'deals.csv.gz','rt') as f:
        outcomes = {}
        for r in csv.DictReader(f):
            pump, ins, fee = (int(r[k]) for k in ('pump_round','insulation_round','surcharge'))
            assert int(r['funds']) >= 0
            assert bool(pump) == bool(r['pump']) and bool(ins) == bool(r['insulation'])
            if r['rule']=='insulate' and pump:
                assert 0 < ins <= pump
            if r['rule']=='next_round' and pump:
                assert 0 < ins < pump
            assert int(r['paid']) == (fee if pump and (not ins or pump<=ins) else 0)
            group = outcomes.setdefault((r['rule'],fee),{})
            seed = int(r['seed'])
            assert seed not in group
            group[seed] = int(r['points']) < 300
    meta = json.loads((folder/'manifest.json').read_text())
    assert len(outcomes)==5 and sum(map(len,outcomes.values()))==meta['additional_starts']==50000
    base = outcomes['insulate',0]
    for r in read(folder/'summary.csv'):
        group = outcomes[r['rule'],int(r['surcharge'])]
        assert set(group) == set(range(2100000,2110000))
        assert sum(group.values()) == int(r['target'])
        assert sum(group[s] and not base[s] for s in group) == int(r['gained'])
        assert sum(base[s] and not group[s] for s in group) == int(r['lost'])
    assert [sum(outcomes[name,fee].values()) for name,fee in meta['rules_and_surcharges']] == [
        9553,7564,5735,9352,8049]
    print('Heat-pump checks passed for both demand tables and all five policy conditions.')


if __name__ == '__main__':
    check(ARCHIVE)
    if len(sys.argv)>1:
        fresh = Path(sys.argv[1])
        assert fresh.resolve()!=ARCHIVE
        assert {p.name for p in fresh.iterdir()} == {p.name for p in ARCHIVE.iterdir()}
        for p in ARCHIVE.iterdir():
            def data(path):
                return gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes()
            assert data(p)==data(fresh/p.name), p.name
        print('Replay matches every archived file after gzip decompression.')
