# Electricity and purchase order · exploratory extension

The primary study, its cards and the printed game remain frozen. This analysis follows the heat-pump review. It tests a change to the final conversion of grid imports to points. It does not model a national renovation programme, assign future calendar years or change the energy use of a heat pump. All paths start from the same uninsulated, gas-heated building.

## External anchors and experimental assumptions

Source [European Commission, C(2025) 4674 final, Annex, Part C, Table 5, 8 July 2025](https://eur-lex.europa.eu/resource.html?format=PDF&uri=cellar%3Ab79d1008-5c2e-11f0-a9d0-01aa75ed71a1.0001.02%2FDOC_2). Use the 2023 column for electricity generated and net imported. These annual averages include upstream fuel emissions. They are proxies for the scale of grid intensity, with different boundaries from the game's direct heating factors. They are neither marginal factors nor end-use measurements. No adjustment of the gas factor or attribution of effects to individual technologies in the national mix is attempted.

| Country | g CO₂e/MJ | × 3.6 in g CO₂e/kWh |
|---|---:|---:|
| Austria | 43.8 | 157.68 |
| Poland | 174.8 | 629.28 |

Cross each anchor with two trajectories. The first retains 100%, 50%, 30% and 15% of the starting intensity, exactly the printed relative decline. The second retains 100%, 80%, 60% and 40%, a simple slower reduction of 20 percentage points of the initial level per round. Each value represents the mean for one five-year interval. The rates are sensitivity assumptions applied symmetrically to both anchors. The printed path of 100, 50, 30 and 15 g/kWh remains a separate reference. Round each scaled value to the nearest whole gram only after scaling. Round each total grid charge to the nearest point, ties to even. For the printed reference use the original table verbatim, including round 3 at import 18 (13 points). Neither the monetary grid charge nor any decision input other than emissions scoring changes.

## Outcomes

* Hold starting protection at zero. Reverse the five pump and six insulation cards in all six pairs of distinct rounds. Check both orders, all settlements and identical final card/technical states. Include only mutually feasible pairs. Report the three consecutive windows separately and keep the three longer gaps as sensitivity tests. Repeat with a common heat-demand row. Blanks mark unavailable orders. Positive differences favour the earlier pump. For a gap longer than one round, sum differences across all intervals before the second purchase. Later changes affect absolute totals equally. The full script exports the 0–35 import lookup for each round.
* Replay the 30,000 original no-surcharge policy paths on their actual hands. Those rules never read emissions points, so alternative intensities keep their choices, budgets and solvency unchanged. Compare scores and paired differences using all 10,000 deals per rule. Do not count rescoring as newly sampled deals. Contrast the two purchase priorities by matching their card IDs and dates. Their comparison also includes expired offers and alternative cards. The three rules ignore all other categories, including PV.
* Use the previous protection-level sweep as a separate check on the same pair of cards. The printed game remains the reference throughout. All results are in game units. No inference about player learning is made.
* After seeing the restricted strategies miss the cutoff on both high-intensity paths, rerun Carbon and Screened carbon with the entire deck and p = 0.05. These adaptive policies can react to the new tables. The board replay checks the 20,000 stored completion flags, scores, budgets and final heat systems. Four other paths add 80,000 starts on the same deals. Measure paired all-start target differences and pump use at the first settlement. Reprice each completed path a second time with the common pump demand and the physical cap on ordinary PV shifting together. Preserve actual cards, budgets, solvency and flexible management. This final diagnostic does not test a redesigned strategy or edition.
