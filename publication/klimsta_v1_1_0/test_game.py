import unittest

from game import BOARD, CARDS, Game, deal, simulate


def fixture(*rounds):
    used = {c for hand in rounds for c in hand}
    rest = iter(c for c in CARDS if c not in used)
    hands = []
    for i in range(4):
        hand = list(rounds[i]) if i < len(rounds) else []
        hands.append(hand + [next(rest) for _ in range(12-len(hand))])
    return Game(hands)


class PrintRules(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(CARDS), 56)
        self.assertEqual(len({c["slot"] for c in CARDS.values()}), 9)
        for i, card in enumerate(CARDS.values()):
            self.assertEqual((card["page"], card["position"]), (1+2*(i//9), 1+i%9))
            self.assertTrue(card["requires_any"] <= CARDS.keys())
            for other in card["excludes"]:
                self.assertIn(card["id"], CARDS[other]["excludes"])

    def test_rulebook_pages_13_to_17(self):
        one = ["insulation_standard_fossil", "electric_stove", "shading"]
        two = ["decentralized_air_source_heat_pump", "low_temperature_radiator"]
        game = fixture(one, two)
        for cid in one:
            game.play(cid)
        self.assertEqual(game.budget, 0)
        first = game.end_round()
        self.assertEqual(first["emissions"], dict(heating=140, grid=22, operating=-5, instant=20))
        self.assertEqual((first["grid_import"], first["vp"], first["budget"]), (9, 177, 4))
        for cid in two:
            game.play(cid)
        second = game.end_round()
        self.assertEqual(second["income"], dict(satisfaction=3, heating=4, grid=-3))
        self.assertEqual((second["wp"], second["grid_import"], second["round_vp"],
                          second["vp"], second["budget"]), (10, 19, 19, 196, 6))

    def test_replacement_page_9(self):
        old, new = "insulation_standard_fossil", "conventional_facade_insulation_1"
        game = fixture([old], [new])
        game.play(old)
        self.assertEqual(game.end_round()["emissions"]["instant"], 20)
        before = game.budget
        game.play(new)
        self.assertEqual(game.budget, before-3)
        self.assertEqual(game.tracks["ws"], 4)
        self.assertNotIn(old, game.active)
        self.assertEqual(game.end_round()["emissions"]["instant"], 30)
        self.assertEqual(game.end_round()["emissions"]["instant"], 0)

    def test_prerequisites_and_exclusions(self):
        for first, other in [("ev_wallboxes","ev_charging_infrastructure"),
                             ("ev_charging_infrastructure","ev_wallboxes")]:
            game = fixture([first, other, "bidirectional_charging", "low_temperature_radiator"])
            self.assertNotIn("low_temperature_radiator", game.choices())
            self.assertNotIn("bidirectional_charging", game.choices())
            game.play(first)
            self.assertNotIn(other, game.choices())
            game.play("bidirectional_charging")

    def test_old_heat_is_not_active(self):
        game = fixture(["decentralized_air_source_heat_pump","district_heating_connection",
                        "thermal_flexibility"])
        game.play("decentralized_air_source_heat_pump")
        self.assertIn("thermal_flexibility", game.choices())
        game.play("district_heating_connection")
        self.assertNotIn("thermal_flexibility", game.choices())
        self.assertEqual(game.end_round()["wp"], 0)

    def test_storage_and_surplus(self):
        game = fixture(["BESS_large"], ["flexible_battery_charging","flexible_load_management"])
        game.play("BESS_large")
        self.assertEqual(game.end_round()["grid_import"], 8)
        game.play("flexible_battery_charging")
        game.play("flexible_load_management")
        game.tracks["demand"] = 0
        result = game.end_round()
        self.assertEqual((result["raw_grid"], result["grid_import"], result["surplus"]), (-5,0,5))
        self.assertEqual(result["income"]["grid"], 0)

    def test_clip_and_replacement(self):
        game = fixture(["pv_large","BIPV","pv_minimal"])
        game.budget = 7
        for cid in ("pv_large","BIPV","pv_minimal"):
            game.play(cid)
        self.assertEqual(game.tracks["pv"], 3)

    def test_no_redraw(self):
        game = fixture(["shading", "insulation_passivehouse_eco"])
        with self.assertRaises(ValueError):
            game.play("insulation_passivehouse_eco")
        game.play("shading")
        self.assertNotIn("shading", game.choices())
        self.assertTrue(set(game.choices()) <= set(game.hands[0]))
        game.end_round()
        self.assertFalse(set(game.choices()) & set(game.hands[0]))
        hands = deal(17)
        with self.assertRaises(ValueError):
            Game([hands[0]] * 4)

    def test_bankruptcy(self):
        for i in (0,3):
            game = fixture(*([[]]*i + [["green_gas"]]))
            for _ in range(i):
                game.end_round()
            game.play("green_gas")
            self.assertTrue(game.end_round()["bankrupt"])
            self.assertTrue(game.finished)
            self.assertFalse(game.completed)
            self.assertFalse(game.choices())
            with self.assertRaises(ValueError):
                game.end_round()

    def test_pass_and_replay(self):
        idle = simulate(8, pass_probability=1)
        self.assertTrue(idle.completed)
        self.assertEqual(idle.budget, 11)
        self.assertEqual(idle.vp, 800 + 20 + 10 + 6 + 3)
        for seed in range(100):
            game = simulate(seed)
            self.assertEqual(game.hands, deal(seed))
            self.assertEqual(game.rounds, simulate(seed).rounds)
            self.assertEqual(game.vp, sum(r["round_vp"] for r in game.rounds))
            self.assertTrue(all(0 <= r["grid_import"] <= 35 for r in game.rounds))


if __name__ == "__main__":
    unittest.main()
