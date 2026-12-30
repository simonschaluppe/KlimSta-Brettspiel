"""Verify every replay output against the stored results, independent of gzip library."""
from pathlib import Path
import gzip,sys,csv
from run import HERE,MODEL
fresh=Path(sys.argv[1])
stored=HERE/'results'
assert fresh.resolve()!=stored.resolve()
assert sorted(p.name for p in fresh.iterdir())==sorted(p.name for p in stored.iterdir())
for path in stored.iterdir():
    def data(p):
        return gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes()
    assert data(path)==data(fresh/path.name),path.name
with (MODEL/'cards.csv').open(encoding='utf8') as f, (HERE/'Table_S1.csv').open(encoding='utf-8-sig') as s:
    a,b=list(csv.DictReader(f)),list(csv.DictReader(s))
    assert len(a)==len(b)==56
    assert all(r.items()<=t.items() and t['english'] for r,t in zip(a,b))
print('All replay tables, individual outcomes, manifest and Table S1 inputs match.')
