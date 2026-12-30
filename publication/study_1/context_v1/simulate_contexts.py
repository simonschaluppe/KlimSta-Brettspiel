"""Re-evaluate policy decisions in four contexts. Run separately from other model versions."""
import csv, gzip, io, json, platform, sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
from run import MODEL, policies, sha
import game

CONTEXTS = ['reference', 'protected', 'clean_grid', 'gas_cost', 'tight']
BOARD = json.loads((MODEL / 'board.json').read_text())
PRINT_GAME = game.Game

class ContextGame(PRINT_GAME):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tracks['ws'] = 3

def configure(context):
    # Runs only inside the isolated worker. Restore the print defaults for every batch.
    game.Game = PRINT_GAME
    board = BOARD.copy()
    if context == 'protected':
        game.Game = ContextGame
    elif context == 'clean_grid':
        board['grid_vp'] = [BOARD['grid_vp'][3]] * 4
    elif context == 'gas_cost':
        board['heating_budget'] = [[x-2 for x in BOARD['heating_budget'][0]], *BOARD['heating_budget'][1:]]
    elif context == 'tight':
        board['start_budget'] = 2
    else:
        assert context == 'reference'
    game.BOARD = board
    assert board['heating_budget'][3] == BOARD['heating_budget'][3]
    assert board['heating_vp'][3] == [0] * 10

def block(args):
    context, start = args
    configure(context)
    rows = []
    for seed in range(start, start + 50):
        hands = game.deal(seed)
        for policy in policies:
            g = game.simulate(seed, policy, .05)
            assert g.hands == hands and g.completed == (len(g.rounds)==4 and g.budget>=0)
            parts = [sum(r['emissions'][k] for r in g.rounds) for k in ('heating','grid','operating','instant')]
            buys = [c for r in g.rounds for c in r['played']]
            assert sum(parts)==g.vp and len(set(buys))==len(buys)
            rows.append([context, seed, policy, int(g.completed), len(g.rounds), g.budget, g.heat,
                         len(buys), g.vp, *parts, int('green_gas' in buys)])
    return rows

def run(out):
    assert platform.python_version()=='3.13.6'
    assert __debug__
    source = STUDY/'results'/'starts.csv.gz'
    meta = json.loads((source.parent/'manifest.json').read_text())
    for name,value in meta['inputs'].items():
        assert sha((MODEL/name if (MODEL/name).exists() else STUDY/name)) == value
    out.mkdir(exist_ok=False)
    with gzip.open(source, 'rt') as f:
        baseline = [row[2:] for row in csv.reader(f) if row[0]=='cooperative' and float(row[1])==.05]
    assert len(baseline) == 60000
    jobs = [(c,s) for c in CONTEXTS for s in range(2100000,2110000,50)]
    dest = out/'panel.csv.gz'
    count = 0
    with Pool(8) as pool, dest.open('wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as z, io.TextIOWrapper(z,encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('context seed policy complete rounds budget heat buys score_to_stop heating grid operating instant bought_gg'.split())
        for batch in pool.imap(block,jobs):
            for row in batch:
                if row[0]=='reference':
                    assert list(map(str,row[1:-1])) == baseline[count]
                writer.writerow(row)
                count+=1
            if count%60000==0:
                print(count, batch[0][0], flush=True)
    assert count==300000
    inputs=[HERE/'design.md', HERE/'simulate_contexts.py',source,source.parent/'manifest.json',STUDY/'run.py']
    manifest=dict(version='context_v1', model='1.1.0', python=platform.python_version(), conditions=CONTEXTS,
                  policies=policies, seeds=[2100000,2109999],p=.05,reference_replays=60000,additional_starts=240000,
                  inputs={str(p.relative_to(STUDY)):sha(p) for p in inputs}, panel_sha256=sha(dest))
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
