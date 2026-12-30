# When should a player wait for insulation?

[Notebook 11](../11_heat_pump_decisions.ipynb) · [Policies](results/scores.csv) · [Average effects](results/pooled.csv) · [Offer interventions](results/interventions.csv) · [Worked example](results/example.csv)

This exploratory follow-up tests why the order that minimises the score of two known purchases can perform differently as a rule for a whole game. It uses the [25-country heating model](../europe_v2/README.md), including the same local PV production, degree-day scaling, fixed COP levels, monetary rules and two grid paths. Cumulative CO₂ points are the outcome. A positive difference means the restriction costs points.

## Three distinct comparisons

| Comparison | Information and actions | Interpretation |
|---|---|---|
| Fixed pair | The two prescribed cards are bought in rounds 2 and 3, in either order. Other purchases are omitted. | The score difference comes from the intervening settlement. |
| Ordinary deals | Players see the current offer and known grid path. They make their own legal purchases in all four rounds. | A restriction can change the system chosen, the timing, the budget and later choices. |
| Controlled later offers | Repeat affected openings under four versions of rounds 2 and 3. Only the positions of specified cards change across versions. | How much does an earlier opportunity change the difference between the two policies? |

In [the existing fixed-pair data](../europe_v1/results/orders.csv.gz), use the climate-adjusted decentralised air-source pump (COP 2) and conventional passive-house insulation (+5). For common heating multiplier k and round 2 grid intensity F in g CO₂e/kWh, the unrounded difference between insulation first and pump first is k × (100 − F/2). The tables use the actual rounded values. This calculation is specific to those cards and that starting state.

## Ordinary deals

[Horizon and Card pairs](../europe_v2/README.md) maximise the projected saving from a single card or a plan of up to two current cards. Each purchase must be legal and leave enough money for all remaining settlements if the player stops buying. The pair search executes only the first card before deciding again. Installation points are paid once per card, including replacements. All eight policies finish all deals.

| Code | Decision rule |
|---|---|
| `horizon` | Unrestricted single-card reference. |
| `fabric` | Require an active dedicated insulation card before buying any pump. Same-round purchases are allowed. |
| `opening` | Apply that prerequisite in round 1 only. |
| `protection` | Permit a pump as soon as the protection marker is positive. |
| `visible` | If Horizon would select a pump without dedicated insulation, substitute the best visible, affordable dedicated insulation with a positive projected saving if one exists. |
| `running` | As above, but restrict alternatives to those with a lower current recurring score than the pump. Compare heating, operating and grid points, excluding installation for this one comparison. Include installation in the projected saving used to rank eligible cards. |
| `pair` | Unrestricted two-card reference. |
| `pair_gate` | Enforce the dedicated insulation prerequisite at each step of the pair search. |

The insulation prerequisite removes options. It neither compels a player to buy insulation nor promises a later heat pump. The visible alternatives choose among eligible cards by the same savings, price and tie-breaking rules as Horizon. Decision streams use a 5% chance of passing before a possible purchase. The policies observe no future offers. Two strategies can consume random draws at different times after their actions diverge.

[Scores](results/scores.csv) give four-round means, components, first-round means and counts of starts with any pump or insulation **purchase**, including cards replaced before settlement. Deltas compare each row with Horizon, except `pair_gate` which compares with `pair`. The output digest includes the fields in [manifest.json](results/manifest.json) in seed order as signed little-endian 32-bit integers. [Pooled estimates](results/pooled.csv) give equal weight to each setting. Average within seed before calculating the standard error. The 21-country sensitivity retains the previous CDD/HDD screen below 0.10.

### Where the first change happens

[Pathways](results/pathways.csv) groups matched starts by three separate classifications. Each classification sums to the same difference. Divide total_delta by all starts for a contribution or by the group count for its conditional mean.

- **Offer** records the first different action or change in the random choice stream when applying the prerequisite to Horizon at the very same state. A blocked pump is classified by the presence of a dedicated insulation card and whether it could be funded instead. A legal, affordable card need not be attractive or jointly affordable with the pump. Four original and two fresh starts have a separate tie-stream event.
- **Purchase** records whether the restricted player buys a pump in the same round, buys one later, or never buys one, split by insulation purchase. The latter groups describe consequences of play. Conditioning on these groups does not identify a causal effect.
- **Round** records the first intervention, with zero for unaffected starts. A first difference in round 1 can have consequences beyond that round. The `opening` policy separately estimates what happens if the restriction is actually lifted in round 2.

## Controlled offer experiment

Eligibility is fixed before editing any future offer. Require a pump blocked at the first divergence in round 1, plus at least one dedicated insulation and one pump card outside the initial twelve. There are 289,257 eligible original deal–setting combinations and 285,865 fresh combinations.

For each seed, retain the first offer and independently shuffle the 44 remaining cards using a separate offer stream. Select one pump and one insulation card from their respective remaining families. Choose twelve other cards from outside those families for the reference round 2 hand. The two designated cards start in round 3 with ten other cards. Swap neither, either, or both designated cards with separate positions in round 2. Use fixed random positions within each round. Other cards of those families may appear in rounds 3 and 4. All four versions share round 4, the reserve, passes and tie-breaking streams. The set of 48 cards is constant across the four versions, though it can differ from the original ordinary deal. Round 1 scores, money and heating system must match the ordinary opening exactly.

[Offer results](results/offers.csv) report counts and sums per setting and arm. Divide the score totals by n. The gap is Insulate first minus Horizon. `to_insulate` and `to_horizon` count strict changes of sign from the neither arm, excluding ties. `first_flip` gives the first eligible seed switching to insulation or zero if none does. The [example](results/example.csv) was selected after inspecting results, with a round 1 insulation purchase followed by a round 2 pump in the earlier-pump version. The exchanged window card and all downstream decisions are part of the treatment.

[Interventions](results/interventions.csv) averages the gap across eligible deal–setting combinations. The main effect of advancing a card averages its two contrasts across the timing of the other card. The interaction equals both minus pump minus insulation plus neither. These are effects of a controlled exchange, including the displaced card. They are conditional on an affected opening. The main full-game comparison instead weights all 50 settings equally and includes games with no blocked pump.

For the conditional estimates, group contributions by seed. Let S be each seed's sum of paired contrasts and M its number of eligible settings, allowing zeros. The estimate b is sum(S)/sum(M). The standard error is the sample standard deviation of S − bM divided by the square root of the seed count and the mean of M. Intervals use ±1.96 standard errors. They describe Monte Carlo uncertainty for fixed inputs, with no multiple-testing adjustment.

## Reproduction

The first sample uses the prior seeds 2,100,000–2,109,999. The second uses 6,100,000–6,109,999, separate from both earlier samples. The eight policies generate 8,000,000 ordinary starts. The four controlled arms under two policies add 4,600,976 replays. Only 20,000 distinct seeds underlie those totals.

From the repository root, use Linux with CPython 3.13.6 and g++ with C++17 and OpenMP for simulation. The notebook runs offline without a compiler on archived data.

```bash
cd publication/study_1
python -m pip install numpy==2.3.5 pandas==2.2.3 matplotlib==3.10.8 jupyterlab
python -B europe_v3/check.py
OMP_NUM_THREADS=8 python -B europe_v3/simulate.py
OMP_NUM_THREADS=2 python -B europe_v3/audit_decisions.py
python -B europe_v3/check.py
MPLBACKEND=Agg python -B europe_v3/figures.py
jupyter lab 11_heat_pump_decisions.ipynb
```

[decisions.cpp](decisions.cpp) uses the frozen cooperative rules and extends the previous search. [experiment.py](experiment.py) creates the paired schedules. [simulate.py](simulate.py) matches 150 earlier digests covering Horizon, Insulate first and Card pairs across 50 settings. [audit_decisions.py](audit_decisions.py) independently evaluates legal offers, settlement budgets, replacements, scores and first interventions in the Python game. Its 1,592 comparisons cover all 20 recorded fields, including matched future-offer tests where the audit sample contains an eligible opening. [example.py](example.py) verifies the four illustrative trajectories. [check.py](check.py) verifies hashes, group totals, identities and earlier results.

This is a test of simulated incentives. It does not establish an optimal strategy, human learning outcomes or national building-stock impacts. Country inputs and data licences are documented in the [preceding analysis](../europe_v2/README.md). The paper and printed model are unchanged.
