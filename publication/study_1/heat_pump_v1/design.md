# When does it pay to wait for insulation?

Exploratory extension to study 1, 30 December 2026. The comparison of orders, the three purchase rules and the common-demand diagnostic follow an initial inspection of these results. The price and grid variations are illustrative tests of the incentives. None was part of the original protocol. The frozen 1.1.0 game, green-gas assumptions and original six decision rules remain unchanged.

## 1. Hold the final building fixed

Start with gas, protection zero and three budget units. Cross five pumps with six insulation cards and the three consecutive windows 1–2, 2–3 and 3–4. Offer one focal card per specified round, transpose them in the reverse order, keep disjoint filler cards fixed and buy nothing else. Settle all four rounds. Check legality, solvency, final cards, slots, heating and technical markers. Funds may differ. In the five cases with insulation costing four in the opening round the reverse path is unaffordable. Leave unaffordable paths blank. With the common heat demand, the wastewater pump also leaves too little money for this four-unit card in round two. Each of the remaining 85 pairs counts once. Their frequencies have no probabilistic interpretation.

The example uses the decentralised air-source pump and the conventional standard insulation card. Also replay both together in round one, and the pump alone. Recompute the controlled games with the common annual heat demand of 200 − 20w instead of the pump worksheet’s 180 − 20w. Retain the five printed efficiency levels and round grid units to the nearest integer, as in exposure.py. Rerun the settlements in memory. All shuffled deals use the printed table.

## 2. Change the grid intensity during the interval of disagreement

Define saved points as insulation-first total minus pump-first total. Once both cards are installed, operating scores agree. Each path incurs the same installation entries once. Let H be gas points after insulation and U the extra grid imports of the uninsulated pump in the first of the two rounds. The exact difference at the printed grid factor is H minus the difference of the two grid table entries. For a continuous intensity f in g CO₂e/kWh it is H − 25 U f / 1000. Solve for zero to get the crossover. Retain integer pump demand and waive only the rounding of grid points. No prices or later grid tables change.

We repeat the controlled sequences and vary inherent prior protection w from 0 to 4, the added protection from 3 to 5 and the pump efficiency level from 1 to 2, the levels supplied directly by pump cards. Inherent protection uses no slot or budget. Read H at w plus the improvement and U at w. The upper bound 4 avoids clipping even at a gain of five. We added the four higher starting levels after inspecting the crossover calculation. The grid calculation isolates operating points and the replays check affordability and exact scoring. They do not measure deal frequencies or predict electricity supply.

## 3. Let hands expire

Use cooperative seeds 2100000–2109999. Each rule seeks at most one pump and one insulation card over the entire game. Ignore other cards. In each round scan each unfilled category once, choosing the first legal and affordable option in hand order. No replacements, look-ahead or random passes. Settle all four rounds. A purchase round of zero means the category was never bought. Compare solvent scores strictly below 300 using all starts, pairing by seed. The two orders may now select different cards or leave different buildings.

* Early tries a pump, then insulation. If no pump is affordable it may still buy insulation.
* Insulate tries insulation, then a pump at protection 3 or higher, including protection just installed.
* Next round also tries insulation first but requires protection 3 at the start of the round to buy a pump.

For a separate price sensitivity, add one or two budget units to pump purchase cost below protection 3. Check affordability before buying and deduct the extra charge immediately. Leave installation points, efficiency and settlement tables unchanged. This tests a hypothetical cost of installing before renovation. It is not a calibrated sizing or cost model. The two rules requiring prior insulation are unaffected by construction, so their reference rows are reused. The three reference rules add 30,000 starts, the two extra Early runs add 20,000. Controlled paths and analytical grid changes are outside that count. No participants or historical simulations enter these comparisons.
