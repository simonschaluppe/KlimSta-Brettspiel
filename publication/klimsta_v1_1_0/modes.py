"""Card access only. No scoring or strategy logic."""
import random


class Cooperative:
    name = "cooperative"

    def __init__(self, cards, hands):
        self.hands = tuple(tuple(h) for h in hands)
        ids = [cid for hand in self.hands for cid in hand]
        if (len(self.hands) != 4 or any(len(h) != 12 for h in self.hands)
                or len(set(ids)) != len(ids) or set(ids) - cards.keys()):
            raise ValueError("Expected four disjoint hands of 12 known cards")

    def start(self, index):
        self.offer = self.hands[index]
        self.visible = self.offer

    def take(self, cid):
        self.visible = tuple(x for x in self.visible if x != cid)


class Creative:
    name = "creative"

    def __init__(self, cards):
        self.remaining = dict.fromkeys(cards)

    def start(self, index):
        self.offer = tuple(self.remaining)
        self.visible = self.offer

    def take(self, cid):
        del self.remaining[cid]
        self.visible = tuple(self.remaining)


class Expert:
    name = "expert"

    def __init__(self, cards, seed):
        self._piles = {}
        for cid, card in cards.items():
            self._piles.setdefault(card["slot"], []).append(cid)
        for slot, pile in self._piles.items():
            random.Random(f"pile:{seed}:{slot}").shuffle(pile)

    def start(self, index):
        self.visible = ()
        self.offer = ()
        self.draws = []

    def unseen(self):
        # Known inventory minus public discards. Never expose the shuffled order.
        return {slot: tuple(sorted(pile)) for slot, pile in self._piles.items() if pile}

    def draw(self, slot):
        if self.visible or not self._piles.get(slot):
            raise ValueError("Resolve the current offer or choose a nonempty pile")
        pile = self._piles[slot]
        self.visible = tuple(pile[:3])
        del pile[:3]
        self.offer += self.visible
        self.draws.append(dict(slot=slot, cards=self.visible, selected=None))
        return self.visible

    def take(self, cid):
        if not self.visible:
            raise ValueError("No current expert offer")
        self.draws[-1]["selected"] = cid
        self.visible = ()
