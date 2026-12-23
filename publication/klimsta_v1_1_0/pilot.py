"""Run the pilot in memory. Default action verifies the frozen results."""
import argparse
import csv
import hashlib
import io
import json
import platform
from statistics import mean, median
from game import HERE, VERSION, simulate
from strategies import NAMES

START = 1100000
DESIGN = [("cooperative", 200, p) for p in (0.05, 0.0, 0.25)] + [
    ("creative", 50, 0.05), ("expert", 50, 0.05)]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def sample(mode, prob, seed, name):
    game = simulate(seed, name, prob, mode)
    played = [cid for r in game.rounds for cid in r["played"]]
    if len(played) != len(set(played)) or not game.finished:
        raise ValueError((mode, seed, name))
    if game.vp != sum(sum(r["emissions"].values()) for r in game.rounds):
        raise ValueError("CO2 mismatch")
    return dict(mode=mode, p=prob, strategy=name, seed=seed, completed=int(game.completed),
                rounds=len(game.rounds), final_heat=game.heat, vp_to_stop=game.vp, budget=game.budget,
                purchases=len(played), replacements=len(played)-len(game.active),
                first_round_draws=len(game.rounds[0].get("draws", [])) if mode == "expert" else "",
                hands=digest(json.dumps(game.hands).encode())[:16] if mode == "cooperative" else "",
                trace=digest(json.dumps(game.rounds, sort_keys=True).encode()))


def average(values):
    return round(mean(values), 3) if values else ""


def pilot():
    rows, summary = [], []
    for mode, n, prob in DESIGN:
        extra = ("budget_check",) if mode == "cooperative" and prob == 0.05 else ()
        for name in NAMES + extra:
            group = [sample(mode, prob, s, name) for s in range(START, START+n)]
            if name == "random":
                baseline = group
            if mode == "cooperative" and any(a["hands"] != b["hands"] for a,b in zip(group,baseline)):
                raise ValueError("Mismatched offers")
            vp = [r["vp_to_stop"] for r in group if r["completed"]]
            paired = [r["vp_to_stop"]-b["vp_to_stop"] for r,b in zip(group,baseline)
                      if r["completed"] and b["completed"]] if mode == "cooperative" else []
            summary.append(dict(mode=mode, p=prob, strategy=name, n=n, completed=len(vp),
                                mean_vp=average(vp), median_vp=median(vp) if vp else "",
                                completed_below_300=sum(v < 300 for v in vp),
                                mean_purchases_all=average([r["purchases"] for r in group]),
                                paired_n=len(paired) if mode == "cooperative" else "",
                                paired_delta_vs_random=average(paired)))
            rows.extend(group)
    files = {"games.csv":table(rows), "summary.csv":table(summary)}
    inputs = ["board.json", "cards.csv", "sources.json", "game.py", "strategies.py",
              "modes.py", "pilot.py"]
    meta = dict(version=VERSION, python=platform.python_version(), seed_start=START,
                design=DESIGN, strategies=NAMES, games=len(rows),
                exploratory="budget_check on cooperative p=0.05 only, added after initial pilot",
                inputs={f:digest((HERE/f).read_text(encoding="utf-8").encode()) for f in inputs},
                outputs={f:digest(data.encode()) for f,data in files.items()})
    files["manifest.json"] = json.dumps(meta, indent=2) + "\n"
    return files


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=str, help="New directory for an independent run")
    args = cli.parse_args()
    files = pilot()
    folder = HERE / (args.out or "results")
    if args.out:
        folder.mkdir(parents=True, exist_ok=False)
    for name, body in files.items():
        path = folder / name
        if args.out:
            path.write_text(body, encoding="utf-8", newline="\n")
        elif path.read_text(encoding="utf-8") != body:
            raise ValueError(f"Replay differs: {name}. Check Python version and inputs.")
    print("Pilot OK", folder)
