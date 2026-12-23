"""KlimSta cooperative print edition. Python 3.10+, standard library only."""
import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "1.0.0"
BOARD = json.loads((HERE / "board.json").read_text(encoding="utf-8"))
HEAT = ("Gas", "BIO", "FW", "GG", "WP")
TRACKS = ("ws", "instant", "satisfaction", "demand", "pv", "storage", "efficiency", "operating")


def load_cards():
    cards = {}
    with (HERE / "cards.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            for key in (*TRACKS, "cost", "min_ws", "page", "position", "excel_row"):
                row[key] = int(row[key])
            for key in ("requires_any", "excludes"):
                row[key] = frozenset(row[key].split())
            if row["id"] in cards:
                raise ValueError(row["id"])
            cards[row["id"]] = row
    return cards


CARDS = load_cards()


def deal(seed):
    deck = list(CARDS)
    random.Random(seed).shuffle(deck)
    return tuple(tuple(deck[i:i+12]) for i in range(0, 48, 12))


class Game:
    def __init__(self, hands):
        hands = tuple(tuple(h) for h in hands)
        ids = [cid for hand in hands for cid in hand]
        if (len(hands) != BOARD["max_rounds"] or any(len(h) != 12 for h in hands)
                or len(set(ids)) != len(ids) or set(ids) - CARDS.keys()):
            raise ValueError("Expected four disjoint hands of 12 known cards")
        self.hands = hands
        self.rounds = []
        self.budget = BOARD["start_budget"]
        self.vp = BOARD["start_vp"]
        self.tracks = dict(ws=0, efficiency=0, demand=BOARD["demand_start"],
                           pv=BOARD["production_start"], storage=BOARD["storage_start"],
                           satisfaction=BOARD["satisfaction_start"], operating=BOARD["operating_start"])
        self.heat = "Gas"
        self.active = set()
        self.slots = {}
        self.actions = []

    @property
    def finished(self):
        return self.budget < 0 or len(self.rounds) == BOARD["max_rounds"]

    @property
    def completed(self):
        return self.finished and self.budget >= 0

    def choices(self):
        if self.finished:
            return []
        return [cid for cid in self.hands[len(self.rounds)]
                if cid not in self.actions and self.allowed(CARDS[cid])]

    def allowed(self, card):
        return (card["cost"] <= self.budget and card["min_ws"] <= self.tracks["ws"]
                and (not card["requires_any"] or bool(card["requires_any"] & self.active))
                and not (card["excludes"] & self.active))

    def play(self, cid):
        if cid not in self.choices():
            raise ValueError(f"Illegal action: {cid}")
        card = CARDS[cid]
        slot = card["slot"]
        previous = {}
        if not slot.startswith("*"):
            if slot in self.slots:
                old = self.slots[slot]
                self.active.remove(old)
                previous = CARDS[old]
            self.slots[slot] = cid
        self.budget -= card["cost"]
        self.actions.append(cid)
        self.active.add(cid)
        if card["heat"]:
            self.heat = card["heat"]
        for key, value in self.tracks.items():
            limit = 5 if key == "efficiency" else 9
            delta = card[key] - previous.get(key, 0)
            self.tracks[key] = max(0, min(limit, value + delta))

    def end_round(self):
        if self.finished:
            raise ValueError("Game over")
        t = self.tracks
        h, ws = HEAT.index(self.heat), t["ws"]
        wp = BOARD["hp_grid"][t["efficiency"] - 1][ws] if self.heat == "WP" else 0
        storage = t["storage"]
        if "flexible_battery_charging" not in self.active:
            storage = min(storage, t["pv"])
        raw = (BOARD["demand_grid"][t["demand"]] + wp
               + BOARD["production_grid"][t["pv"]] + BOARD["storage_grid"][storage])
        grid = max(0, raw)
        i = len(self.rounds)
        components = dict(heating=BOARD["heating_vp"][h][ws], grid=BOARD["grid_vp"][i][grid],
                          operating=BOARD["operating_vp"][t["operating"]],
                          instant=sum(CARDS[c]["instant"] for c in self.actions))
        income = dict(heating=BOARD["heating_budget"][h][ws], grid=BOARD["grid_budget"][grid],
                      satisfaction=BOARD["satisfaction_budget"][t["satisfaction"]])
        self.budget += sum(income.values())
        self.vp += sum(components.values())
        result = dict(round=i+1, offer=self.hands[i], played=tuple(self.actions),
                      tracks=self.tracks.copy(), heat=self.heat, wp=wp, raw_grid=raw,
                      grid_import=grid, surplus=max(0, -raw), emissions=components,
                      income=income, budget=self.budget, round_vp=sum(components.values()),
                      vp=self.vp, bankrupt=self.budget < 0)
        self.rounds.append(result)
        self.actions.clear()
        return result


def simulate(seed, choose=None, pass_probability=0.05):
    """Policy signature: choose(tuple_of_legal_ids, game, choice_rng) -> id or None."""
    if not 0 <= pass_probability <= 1:
        raise ValueError("Invalid pass probability")
    game = Game(deal(seed))
    passes = random.Random(f"pass:{seed}")
    choices = random.Random(f"choice:{seed}")
    while not game.finished:
        while options := game.choices():
            if passes.random() < pass_probability:
                break
            cid = choices.choice(options) if choose is None else choose(tuple(options), game, choices)
            if cid is None:
                break
            game.play(cid)
        game.end_round()
    return game


if __name__ == "__main__":
    sample = simulate(42)
    print(json.dumps(dict(version=VERSION, seed=42, completed=sample.completed,
                          rounds=sample.rounds), indent=2, ensure_ascii=False))
