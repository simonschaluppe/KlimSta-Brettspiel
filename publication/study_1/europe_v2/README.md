# Heating decisions across 25 EU countries

[Executed notebook](../10_european_transferability.ipynb) · [Input screen](results/countries.csv) · [Strategy means and quantiles](results/runs.csv) · [Paired comparisons](results/paired.csv) · [Replication](results/pooled.csv) · [Checksums](results/manifest.json)

The outcome is the **four-round CO₂ score**, with lower values preferred. Four new rules explicitly protect the budget through round four. The analysis retains six earlier policies for comparison. It uses no emissions cutoff. This version supersedes the [earlier notebook](https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/704f958be0e4f3f646cc2c3b986ff2ca14c30dd3/publication/study_1/10_european_transferability.ipynb) for exploratory analysis. The game, previous simulations and manuscript remain unchanged.

## Why these countries?

The game represents heating. It has no explicit cooling demand. We compare ten-year means from [Eurostat nrg_chdd_a](https://ec.europa.eu/eurostat/databrowser/view/nrg_chdd_a/default/table) for 2014–2023. [Cooling degree days](inputs/cdd.csv) accompany the [heating and PV inputs](../europe_v1/inputs/countries.csv). The main comparison includes countries with more heating than cooling degree days. Malta and Cyprus fall outside it. A narrower 21-country check requires CDD/HDD below 0.10, also omitting Greece, Portugal, Spain and Italy. This is a sensitivity assumption.

[Eurostat definitions](https://ec.europa.eu/eurostat/cache/metadata/en/nrg_chdd_esms.htm) use different reference temperatures and activation conditions for the two indices. These screens characterise exposure to outdoor temperatures. They cannot establish the contribution of cooling to actual energy use. A cooling extension would require a load model with solar gains, shading, cooling efficiency and PV coincidence. No cooling loads are imputed here.

## Experiments and controls

1. **Grid** (`grid`). Apply the 2023 electricity intensities for generation and net imports from [European Commission C(2025) 4674, Annex, Part C, Table 5](https://eur-lex.europa.eu/resource.html?format=PDF&uri=cellar%3Ab79d1008-5c2e-11f0-a9d0-01aa75ed71a1.0001.02%2FDOC_2#page=19). Multiply g CO₂e/MJ by 3.6 and by the assumed fraction for each round before rounding. Fast retains 100, 50, 30 and 15%. Slow retains 100, 80, 60 and 40%. Each grid unit represents 5 kWh/m² annually for five years. Grid points equal `round(imports * intensity / 40)`. These annual anchors include upstream effects. Direct heating uses a narrower boundary. Both trajectories are hypothetical.
2. **Heat demand** (`common`, `climate`). Retain the printed pump table in experiment 1. First use the same annual useful heat demand for every heater, Q = 200 − 20w for protection level w. Then multiply Q by the local HDD divided by the Austrian mean of 3,374.47. Gas receives Q points per round, biomass and district heating Q/4, green gas and pumps zero direct heating points. The pump adds `round(Q / (5 * COP))` grid units. COP stays fixed at 2, 2.5, 3.333, 4.54545 or 6.66 according to the efficiency track. Round demands only when forming the corresponding tables. Use ties to even. For controlled reversals we filter the existing [purchase orders](../europe_v1/results/orders.csv.gz) to included countries. Only the two prescribed cards are played. A missing result indicates an unaffordable order. PV does not enter these comparisons.
3. **Solar** (`pv`). Multiply the PV marker by local yield relative to Austria (1,221.5204 kWh/kWp per year), then round. Self-use is half the resulting production rounded down. Add storage up to that production, or the full storage marker under flexible charging. Retain the printed simplification even where credits exceed production. The extra `capped` run limits electricity costs above 35 units to the last printed price. Otherwise the cost is `floor((3g+10)/20)` for g units, continuing the printed pattern. The cap does not affect the emissions lookup.
4. **Planning**. Compare four new rules on the fully localised model. Repeat on a disjoint sample (`check`) and with the stricter climate screen. Rules also run at every preceding stage for direct comparisons. Prices, card prerequisites, slot replacements, satisfaction and other income rules are unchanged. Monetary costs continue to apply to green gas.

PV inputs are annual aggregations of 2010–2019 UTC hourly capacity factors for the existing national fleet, simulated with MERRA-2 by [Renewables.ninja](https://www.renewables.ninja/), distributed by [Open Power System Data, 2020-09-16](https://data.open-power-system-data.org/ninja_pv_wind_profiles/2020-09-16). The derived PV series and averages carry the [CC BY-NC 4.0 licence](https://creativecommons.org/licenses/by-nc/4.0/). See [Pfenninger and Staffell (2016)](https://doi.org/10.1016/j.energy.2016.08.060) and [Staffell and Pfenninger (2016)](https://doi.org/10.1016/j.energy.2016.08.068). The map reuses the public-domain [Natural Earth 1:50m](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-countries-2/) European extract in EPSG:3035.

## How the four policies decide

All four have the same current offer, pass process and information about future tariffs. They cannot inspect future offers. A proposed purchase must be legal immediately. Its post-purchase funds plus the projected income from remaining settlements must cover every round assuming no further purchases. The income schedule stays constant while the state is fixed, so an endpoint check suffices. The initial building can finish without purchases. Applying the same test to each next purchase preserves solvency even if a random pass intervenes.

| Rule | Selection |
|---|---|
| Horizon | Rank positive savings from one purchase over all remaining rounds, counting installation once. Break ties by lower cost. |
| Points per cost | Choose positive improvements with zero cost first. Otherwise rank savings divided by price, then absolute savings and lower cost. |
| Insulate first | Use Horizon and require an active card in the dedicated insulation slot before any pump. Windows alone do not qualify. Same-round purchases are allowed. |
| Card pairs | For each first card, evaluate its single-card plan and every legal ordered pair starting with it. Recheck legality and solvency after each action. Rank positive plans by total savings, then lower total price and then greater first-card savings. Play only the first card and replan. |

Any remaining ties use the common random choice stream over distinct first cards. A pair may begin with a card that saves nothing individually. The search is limited to the currently visible offer and does not guarantee an optimal game.

## Statistical interpretation

Each of the six stages uses 25 countries × 2 paths × 10 rules × 10,000 starts, totalling 30 million simulated starts across the stages. Those starts reuse just 20,000 distinct seeds. Original seeds are 2,100,000–2,109,999. Replication seeds are 5,100,000–5,109,999. Both sets were previously used for the original six rules. The four-round cooperative game offers twelve cards each round with a 0.05 pass probability per possible decision.

- [runs.csv](results/runs.csv) reports conditional means, standard deviation, median and 10th and 90th percentiles over completed deals. Components are available for the four planning rules. Pump counts refer to completed deals with a pump at settlement. Peak grid exceedances count all starts. Signed credits can produce negative totals.
- [paired.csv](results/paired.csv) compares each rule with Horizon on the same deals that both finish. [effects.csv](results/effects.csv) uses the same convention for changes between stages. In both files delta equals candidate minus reference. A negative change saves points. [paths.csv](results/paths.csv) includes the four intensities and the unrenovated score.
- [pooled.csv](results/pooled.csv) gives each country and grid path equal weight. Within each seed, average the paired differences across the settings first. Report the mean and ±1.96 standard errors of these seed-level differences. Lower, equal and higher count seed-level comparisons. Intervals describe simulation uncertainty for fixed inputs. They do not account for multiple comparisons, parameter uncertainty or player behaviour.
- [example.csv](results/example.csv) documents an illustrative deal chosen after inspection. It compares windows plus insulation with a single insulation card. The four-round contrast includes later choices.

## Reproduction

From the repository root, use Linux and CPython 3.13.6 for replay. Only a full simulation needs g++ with C++17 and OpenMP. The notebook and plots can use the archived results without a compiler or network access.

```bash
cd publication/study_1
python -m pip install numpy==2.3.5 pandas==2.2.3 matplotlib==3.10.8 jupyterlab
python -B europe_v2/check.py
OMP_NUM_THREADS=8 python -B europe_v2/simulate.py
python -B europe_v2/check.py
MPLBACKEND=Agg python -B europe_v2/figures.py
jupyter lab 10_european_transferability.ipynb
```

[engine.py](engine.py) uses the frozen input tables and CPython streams from the preceding study. [strategies.cpp](strategies.cpp) includes the unchanged cooperative engine and adds the four planning rules. [simulate.py](simulate.py) verifies 1,800 reference digests covering all 18 million starts of the original rules and 1,202 Python counterchecks of new decisions and components. Digests encode each rule's output by ascending seed as signed little-endian 32-bit integers in the field order recorded in the manifest.

To regenerate the CDD extract, download the [Eurostat JSON-stat response](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_chdd_a?lang=en&sinceTimePeriod=2014&untilTimePeriod=2023) and run `python -B europe_v2/extract_cdd.py eurodata.json`. This checks every HDD value against the archived input before accepting the corresponding country's CDD series. Subsequent revisions of the source may change the result.
