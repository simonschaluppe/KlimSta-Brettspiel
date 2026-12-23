"""Single-objective pilot policies. No access to future hands or pile order."""
import random

NAMES = ("random", "decarbonizer", "insulator", "electrician", "people_pleaser")


class Policy:
    def __init__(self, name, cards, seed):
        if name not in (*NAMES, "budget_check"):
            raise ValueError(name)
        self.name = name
        self.cards = cards
        self.tie = random.Random(f"choice:{seed}")
        self.pile = random.Random(f"category:{seed}")

    def gain(self, cid, game):
        trial = game.preview(cid)
        i = len(game.rounds)
        if self.name in ("decarbonizer", "budget_check"):
            if self.name == "budget_check" and trial.budget + sum(trial.balance(i)[1].values()) < 0:
                return 0
            # Compare frozen states through round four; pay installation CO2 once.
            change = -self.cards[cid]["instant"]
            for j in range(i, 4):
                before, after = game.balance(j)[0], trial.balance(j)[0]
                change += sum(before[k] - after[k] for k in ("grid", "operating", "heating"))
            return change
        if self.name == "electrician":
            return game.balance(i)[4] - trial.balance(i)[4]
        key = "ws" if self.name == "insulator" else "satisfaction"
        return trial.tracks[key] - game.tracks[key]

    def choose(self, options, game):
        if not options:
            return None
        if self.name == "random":
            return self.tie.choice(options)
        scores = {cid: (self.gain(cid, game), -self.cards[cid]["cost"]) for cid in options}
        best = max(scores.values())
        if best[0] <= 0:
            return None
        return self.tie.choice([cid for cid, value in scores.items() if value == best])

    def category(self, piles, game):
        scores = {}
        for slot, ids in piles.items():
            legal = [cid for cid in ids if game.allowed(self.cards[cid])]
            if not legal:
                continue
            if self.name == "random":
                scores[slot] = 1
            else:
                scores[slot] = sum(max(0, self.gain(cid, game)) for cid in legal) / len(ids)
        best = max(scores.values(), default=0)
        if best <= 0:
            return None
        return self.pile.choice([slot for slot, value in scores.items() if value == best])
