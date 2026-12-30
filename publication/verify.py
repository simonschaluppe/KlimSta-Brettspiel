"""Check the frozen KlimSta 1.1.0 paper baseline without writing results."""
import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE / "klimsta_v1_1_0"
RESULTS = MODEL / "results"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check_files():
    for name in ("IJSG_draft.docx", "IJSGtemplate.docx"):
        with zipfile.ZipFile(HERE / name) as doc:
            require("word/document.xml" in doc.namelist() and doc.testzip() is None, name)
    sources = json.loads((MODEL / "sources.json").read_text(encoding="utf-8"))
    book = sources["rulebook"]
    digest = hashlib.sha256((HERE.parent / book["path"]).read_bytes()).hexdigest()
    require(digest == book["sha256"], "Unexpected November manual")
    meta = json.loads((RESULTS / "manifest.json").read_text(encoding="utf-8"))
    require(meta["version"] == sources["version"] == "1.1.0", "Unexpected model version")
    for folder, hashes in ((MODEL, meta["inputs"]), (RESULTS, meta["outputs"])):
        for name, expected in hashes.items():
            path = folder / name
            data = path.read_text(encoding="utf-8").encode("utf-8")
            require(hashlib.sha256(data).hexdigest() == expected, f"Hash mismatch: {path}")
    return meta


def check_pilot(meta):
    with (RESULTS / "games.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = {(r["mode"], r["p"], r["strategy"], r["seed"]) for r in rows}
    require(len(keys) == len(rows) == meta["games"] == 3700, "Missing or duplicate runs")
    require(Counter(r["mode"] for r in rows) == dict(cooperative=3200, creative=250, expert=250),
            "Mode totals differ from the pilot design")
    groups = {}
    for row in rows:
        completed = int(row["rounds"]) == 4 and int(row["budget"]) >= 0
        require(int(row["completed"]) == completed, f"Completion mismatch: {row['seed']}")
        if row["mode"] == "cooperative" and float(row["p"]) == 0.05:
            groups.setdefault(row["strategy"], {})[row["seed"]] = row
    co2, screen = groups["decarbonizer"], groups["budget_check"]
    require(len(co2) == 200 and co2.keys() == screen.keys(), "Unmatched pilot seeds")
    paired = 0
    for seed, a in co2.items():
        b = screen[seed]
        require(a["hands"] and a["hands"] == b["hands"], f"Different deals: {seed}")
        if a["completed"] == b["completed"] == "1":
            paired += 1
            require(a["vp_to_stop"] == b["vp_to_stop"], f"Paired score mismatch: {seed}")
    finished = [sum(int(r["completed"]) for r in group.values()) for group in (co2, screen)]
    require(finished == [69, 198] and paired == 69, "Pilot counts differ from the handoff")
    print("Pilot OK: 3700 runs, 200 matched deals, 69 shared completions with identical scores",
          flush=True)


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=MODEL, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Repeat every pilot game")
    parser.add_argument("--audit", action="store_true", help="Compare Git sources and Excel data")
    args = parser.parse_args()
    meta = check_files()
    check_pilot(meta)
    run("-m", "unittest", "discover")
    if args.replay:
        require(platform.python_version() == meta["python"],
                f"Exact manifest replay requires Python {meta['python']}")
        run("pilot.py")
    if args.audit:
        run("audit.py")


if __name__ == "__main__":
    main()
