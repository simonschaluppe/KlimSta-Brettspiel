import unittest

from game import Game, CARDS, simulate
from strategies import NAMES, Policy

FIRST = ("insulation_standard_fossil", "electric_stove", "shading")
SECOND = ("decentralized_air_source_heat_pump", "low_temperature_radiator")


class ModeTests(unittest.TestCase):
    def test_examples_all_modes(self):
        for mode, seed in (("cooperative", 3500), ("creative", 0), ("expert", 17)):
            game = Game(mode=mode, seed=seed)
            for actions in (FIRST, SECOND):
                for cid in actions:
                    if mode == "expert":
                        game.draw(CARDS[cid]["slot"])
                    game.play(cid)
                game.end_round()
            self.assertEqual([(r["vp"], r["budget"]) for r in game.rounds], [(177,4),(196,6)])

    def test_budget_screen(self):
        g = Game(mode="creative")
        self.assertGreater(Policy("decarbonizer", CARDS, 7).gain("green_gas", g), 0)
        self.assertEqual(Policy("budget_check", CARDS, 7).gain("green_gas", g), 0)
        self.assertEqual(g.budget, 3)

    def test_expert_pile(self):
        g = Game(mode="expert")
        self.assertFalse(g.choices())
        initial = g.draw("Dämmung")
        self.assertEqual(len(initial), 3)
        with self.assertRaises(ValueError):
            g.draw("Fenster")
        g.play(g.choices()[0])
        self.assertFalse(g.choices())
        self.assertFalse(set(initial) & set(g.draw("Dämmung")))
        g.decline()
        with self.assertRaises(ValueError):
            g.draw("Dämmung")
        g.draw("Lüftung")
        g.end_round()
        self.assertEqual(len(g.draw("Lüftung")), 1)

    def test_creative(self):
        g = Game(mode="creative")
        self.assertEqual(len(g.access.visible), 56)
        g.play("insulation_standard_fossil")
        g.end_round()
        g.play("conventional_facade_insulation_1")
        self.assertNotIn("insulation_standard_fossil", g.choices())
        self.assertEqual(len(g.access.visible), 54)

    def test_no_hidden_order(self):
        for name in NAMES:
            def first(seed):
                g = Game(mode="expert", seed=seed)
                return Policy(name, CARDS, 10).category(g.access.unseen(), g)
            self.assertEqual(first(2), first(99))

    def test_scoring_preferences(self):
        g = Game(mode="creative")
        self.assertEqual(Policy("electrician", CARDS, 7).choose(["electric_stove","led_lighting"],g),
                         "led_lighting")
        g.play("insulation_standard_fossil")
        self.assertEqual(Policy("insulator", CARDS, 7).gain("conventional_facade_insulation_1",g),1)
        self.assertEqual(g.tracks["ws"], 3)
        self.assertEqual(Policy("decarbonizer", CARDS, 7).gain("conventional_facade_insulation_1",g),50)

    def test_replays(self):
        for mode in ("cooperative","creative","expert"):
            for name in NAMES:
                for seed in range(5):
                    a = simulate(seed, name, mode=mode)
                    self.assertEqual(a.rounds, simulate(seed, name, mode=mode).rounds)
                    plays = [c for r in a.rounds for c in r["played"]]
                    self.assertEqual(len(set(plays)), len(plays))
                    if mode == "expert":
                        draws = [c for r in a.rounds for c in r["offer"]]
                        self.assertEqual(len(draws), len(set(draws)))
                        for r in a.rounds:
                            self.assertEqual(list(r["played"]), [d["selected"] for d in r["draws"]
                                                                  if d["selected"] is not None])


if __name__ == "__main__":
    unittest.main()
