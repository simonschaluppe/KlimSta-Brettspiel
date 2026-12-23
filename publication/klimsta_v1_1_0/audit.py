"""Reconcile the frozen CSV and board with the baseline in local Git history."""
import hashlib
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path

from game import BOARD, CARDS, HERE, VERSION

ROOT = HERE.parents[1]
META = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))


def baseline(path):
    data = subprocess.check_output(["git", "-C", str(ROOT), "show", META["baseline"] + ":" + path])
    if hashlib.sha256(data).hexdigest() != META["sha256"][path]:
        raise ValueError(f"Source hash mismatch: {path}")
    return data


def check():
    if META["version"] != VERSION:
        raise ValueError("Version mismatch")
    rulebook = META["rulebook"]
    if hashlib.sha256((ROOT / rulebook["path"]).read_bytes()).hexdigest() != rulebook["sha256"]:
        raise ValueError("Authoritative rulebook mismatch")
    sources = {path: baseline(path) for path in META["sha256"]}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "game_data.xlsx").write_bytes(sources["Versionen/brettspiel-sept-final/game_data.xlsx"])
        script = folder / "game.py"
        script.write_bytes(sources["model/game.py"])
        spec = importlib.util.spec_from_file_location("legacy", script)
        legacy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(legacy)
        data = legacy.load_game_data(folder)

    board = data["board"]
    board["operating_start"] = board.pop("embodied_start")
    board["operating_vp"] = board.pop("embodied_vp")
    if board["start_budget"] != 4 or BOARD != dict(board, start_budget=3):
        raise ValueError("Unexplained board change")
    columns = dict(name="Name", slot="Slot/Stapel", cost="Kosten", ws="Wärmeschutz",
                   instant="SofortCO2", satisfaction="Zufriedenheit", demand="Strombedarf",
                   pv="Stromproduktion", storage="Stromspeicher", efficiency="Wärmepumpen-Effizienz",
                   operating="BauEmissionen", min_ws="min_thermal_protection",
                   requires_any="requires_cards", excludes="excludes_cards")
    if len(data["cards"]) != 56 or {c["card_id"] for c in data["cards"]} != CARDS.keys():
        raise ValueError("Inventory mismatch")
    changes = {}
    for old in data["cards"]:
        cid = old["card_id"]
        current = CARDS[cid]
        if old["SofortBudget"] or old["Count"] != 1:
            raise ValueError(cid)
        for key, column in columns.items():
            value = old[column]
            if key == "name":
                value = value.strip()
            if value != current[key]:
                changes[cid, key] = (value, current[key])
        heat = old["Heizsystem"]
        if current["heat"] != (heat if isinstance(heat, str) else ""):
            raise ValueError(cid)
    expected = {
        ("conventional_facade_insulation_1", "cost"): (2, 3),
        ("elevator_installation", "cost"): (2, 1),
        ("bidirectional_charging", "requires_any"): (
            {"ev_charging_infrastructure"}, {"ev_charging_infrastructure", "ev_wallboxes"}),
    }
    if changes != expected:
        raise ValueError(changes)
    print(f"KlimSta {VERSION}: {len(sources)} baseline hashes + authoritative rulebook, 56 cards, board and documented differences OK")


if __name__ == "__main__":
    check()
