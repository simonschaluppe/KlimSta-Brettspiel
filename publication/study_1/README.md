# The Renovation Game • Supplement to the computational study

## WP9 · What Does The Renovation Game Reward?

[Manuscript](wp9/review/IJSG_WP9_Manuscript.pdf) · [Supplement](wp9/review/IJSG_WP9_Supplement.pdf) · [Notebook 12](12_diagnostic_decisions.ipynb) · [Data and replay](decision_checks/README.md)

Working version for author review, 1 January 2027. Supplement pages S20–S21 document opening-hand selection, a worked decision, random-choice controls and matched offers under two insulation rules. The analyses are exploratory. Human validation remains open.

## Earlier studies

National electricity scenarios for release 1, 30 December 2026. [Notebook 09](09_grid_sensitivity.ipynb) · [Supplement S1–S10](Renovation_Game_National_Supplement.pdf) · [A4 kit](../../print/Stromnetz/Stromnetz_A4.pdf) · [A3 overlays](../../print/Stromnetz/Stromnetz_A3.pdf) · [Figure 8](figures/fig8.pdf)

All outcomes are simulations. The primary condition is cooperative play at p = 0.05, with twelve fresh cards per round. The original study uses the unmodified KlimSta 1.1.0 game. Separate exploratory extensions examine four contexts in context_v1, heat-pump timing in heat_pump_v1 and electricity scenarios in [grid_v1](#electricity-system) and [grid_v2](#national-grids-and-targets). The archived source revision is [e4aece7](https://github.com/simonschaluppe/KlimSta-Brettspiel/tree/e4aece7ea2dd3221d57c9b1fed2a9cb90e23b991). The release contains the model inputs needed to execute the study. The linked repository also contains the manual, historical sources, pilot and template. Use the November print file for gameplay.

## Reproduction

The public study contains the model, simulation sources, results and supplementary analyses. The optional legacy Word builder requires a local manuscript.md.

From the extracted archive, work in study_1 with its sibling directory klimsta_v1_1_0 intact. In the repository both are under publication. CPython 3.13.6 is required for the frozen run. Replaying a game, running the main simulation, tracing exceptions and making technical checks require only the standard library. Run without Python optimisation so assertions remain enabled. The fresh output directory must not already exist.

```sh
cd study_1
python -B run.py fresh
python -B checks.py fresh
python -B exposure.py fresh
python -B exceptions.py fresh
python -B analyze.py fresh
python -B compare.py fresh
```

For analyze.py use pandas and NumPy (tested with pandas 2.2.3 and NumPy 2.3.5 on Python 3.12.16). That interpreter can also run compare.py, figures.py (Matplotlib 3.10.8), cards_en.py and build.py (python-docx 1.2.0). The plotting and card scripts reproduce the figures and Table S1 from the archived results. The optional Word builder uses the template in the parent folder and a separately held manuscript source. Study identifiers, seeds and the uncompressed CSV checksum are in results/manifest.json. Run commands with LF text files. For an individual main trajectory use the following from the study directory.

```python
from run import simulate
for r in simulate(2104465, 'decarbonizer', .05).rounds:
    print(r['played'], r['emissions'], r['income'], r['budget'])
```

## Input provenance and units

Supplementary Table S1 (Table_S1.csv) retains the original ID, German name, slot, print page and position, and September workbook row for every card. English labels and the flexible charging exception are added for reading. A leading asterisk on a slot permits multiple cards. The other slots allow one current card apiece. Empty conditions mean no restriction. requires_any is an OR list, excludes is a list of incompatible active IDs and min_ws is the minimum protection level. See the model input cards.csv for machine use.

| Variable | Unit and interpretation |
|---|---|
| cost, instant | Budget paid once and signed installation points charged once, even on replacement |
| ws, efficiency | Thermal protection 0–9 and heat-pump efficiency 0–5, with a working pump at 1–5 |
| demand, pv, storage | Changes to load, production and flexibility markers, each bounded at 0–9 |
| satisfaction, operating | Satisfaction contributes its level to each budget settlement. Operating contributes 5 × (level − 9) points every round |
| heat | Empty preserves supply. Gas, BIO, FW, GG and WP denote fossil gas, biomass, district heating, green gas and heat pump in board array order |

The source manifest in klimsta_v1_1_0 identifies the exact rulebook and workbook by digest. The workbook is Versionen/brettspiel-sept-final/game_data.xlsx at 22c02ca. The following crosswalk distinguishes design assumptions from independent calculations.

| Mechanism | Workbook location | Reference and boundary | Game lookup or action |
|---|---|---|---|
| Heat | Board Heiztabelle SP, rows 2–11. Mapping RealwerteSpielwerte rows 2–4 and 11 | Five years × (200 − 20w) × scenario factor, nominal kg CO₂e/m² | heating_vp. Standard insulation, measures row 48, adds three steps and 20 installation points |
| Heat pump | Board WP Netzbezug B2:H11, mapping rows 7 and 30–34 | Compare (200 − 20w)/(5 COP) with the sheet’s (180 − 20w)/(5 COP). COP is 2, 2.5, 3.333, 4.54545 or 6.66 | hp_grid. Measures rows 68 and 25 each add one efficiency level. The radiator requires w ≥ 3 |
| PV and storage | Mapping rows 8–10, measures rows 30 and 13, Board BaseValues | Small PV and battery each map 10 nominal units per m² to two marker steps. A PV-only shift cannot exceed remaining generation. Storage is an effective credit, without a physical dispatch model | production_grid and storage_grid. Flexible management lifts the PV cap. The grid floor always applies |
| Grid | Netzbezug Impact rows 2–37 and mapping rows 13–16 | 5 kWh/m² annually per unit × 5 years × scenario factor | grid_vp by round and non-negative import level |
| Budget and credits | Board Heiztabelle Budget, Netzbezug Impact, Board BaseValues | Use printed entries. No empirical cost, product LCA or floor-area conversion is inferred | heating_budget, grid_budget, satisfaction_budget, operating_vp |

## Outputs and interpretation

All data tables below are in results. Each starts.csv.gz row is one start, keyed by mode, p, policy and seed. cap means cooperative with at most one purchase per round. The labels random, insulator, electrician, people_pleaser, decarbonizer and budget_check correspond to Random, Protection, Grid, Satisfaction, Carbon and Screened carbon. A failed game's score_to_stop and its four additive components describe only the path up to termination. Filter complete = 1 for a final score. Target additionally requires score_to_stop < 300.

| Output | Source, filter and use |
|---|---|
| summary.csv | analyze.py groups starts by condition. Mean, quartiles and median use completed scores, quartiles linearly interpolated. Counts and mean purchases use all starts. Table 2 uses cooperative p = 0.05 |
| paired.csv | analyze.py aligns cooperative policy and base by seed. Difference is policy minus base. Binary results are in percentage points over all starts. Score rows use common completions. Higher and lower are numerical directions. Table 3 uses the target rows comparing budget_check with decarbonizer and rates from summary.csv |
| negative.csv | analyze.py filters completed scores below zero. Installation credit is the net sum over all purchases. Columns describe component signs and means |
| timing.csv | checks.py uses legal hands and six controlled schedules per pair. Table 1 selects round 4 cumulative scores. AB and BA are sequential, both means simultaneous. Pump schedules have an identical round 1. All remaining decisions are skipped |
| heat.csv, grid.csv, hp.csv, pv.csv | checks.py enumerates the scoring domains. The PV bound is evaluated before the grid floor. Restrict flexible to 0 for the ordinary rule. Combinations are equally enumerated, without frequency weights |
| diagnostic.csv | exposure.py replays all 13,209 Carbon and Screened carbon completions in the primary condition. Post hoc deltas add to score separately. No actions, budgets or pass decisions change. flex_rounds counts rounds exempt from the PV adjustment |
| exceptions.csv | exceptions.py replays both policies on the two primary seeds where only Carbon completes. Each row gives the hypothetical immediate settlement after a purchase or a round without purchases. Final balances are repeated within rounds |
| Figures 1–3 | Archived print material, heat.csv, grid.csv, hp.csv, pv.csv and the AB/BA heat trajectories in timing.csv. The ordinary PV check precedes the grid floor |
| Figures 4–6 | summary.csv gives the all-start breakdown and score distribution. failures.csv, transitions.csv, board.json, Table_S1.csv and cards.csv supply the settlement and purchase panels. Table 2 also uses paired.csv for common finishes vs Random |

## Visual analysis

From study_1, open [06_visual_analysis.ipynb](06_visual_analysis.ipynb) to explore any card ID or change the score threshold. The saved inputs suffice. The notebook requires IPython, pandas, NumPy and Matplotlib. The script sequence below rebuilds the figures without Jupyter. Only the first command requires CPython 3.13.6. It replays the original primary starts and writes paths and opportunities. Skip it to work directly with the supplied traces.

```sh
python -B trace_play.py
python -B visual_analysis.py
python -B figures.py
python -B visual_supplement.py
```

Figures are supplied as PNGs and PDFs. Print extracts are cached under print_assets. With Git history and Poppler installed, run `sh print_assets.sh` to re-extract the original German building board, scoring board and card from revision 22c02ca. The annotations in [Figure 1](figures/fig1.pdf) follow the gas-heated example with standard insulation. The A3 scoring sheet comes from website/assets/downloads/wertungsbogen-a3.pdf in the source manifest. Black dots are the printed starting positions. The numbered boxes identify the values read after the purchase. Run `python -B -c "from figures import first; first()"` from study_1 to regenerate just this figure. The script checks the score and budget against Table_S1.csv, board.json and the first round of heat/A in results/timing.csv. The overlay positions refer to this print layout.

The following files are in visual_data. No extra starts enter the analysis.

| File | Meaning |
|---|---|
| paths.csv.gz | One row per primary start keyed by policy and seed. Budget fields after failure are blank. grid_to_stop is the last import, which is the round-four value only on completion. card_rounds starts with x followed by 56 digits in Table S1 order. Zero means no purchase, 1–4 record the purchase round even for later replacements |
| opportunities.csv | Counts legal availability immediately before actual purchases. A legal card can count repeatedly until bought or discarded. No entry means no opportunity. Passes and stops do not enter this denominator |
| profiles.csv, failures.csv | Final distributions for completed games (S1–S2), plus solvent counts and newly failed games per round across all starts (Figure 5). Heating at failure is the active system |
| pairs.csv, transitions.csv | Scores on paired deals and separate 2 × 2 tables for completion and completion below 300. Missing scores remain undefined. Delta is screened minus unscreened |
| categories.csv, cards.csv | Any purchase per category, card counts by round, purchase rates over starts and completions, and purchases per legal step (Figures 6, S3 and S7). Fractions are 0–1 except any_pct, which is 0–100 |
| cards.csv, score associations | vp_lift is mean points without minus mean with the card among completions. Figure S4 requires 50 per group for that contrast. Enrichment divides prevalence in the lowest 1%, 5% or 10% of scores by prevalence in all completions of the same policy. Ties at the cutoff are included. S4 shows these ratios for Random. Rare purchases can produce unstable ratios |
| S5 and S6 | S5 compares conditions in results/summary.csv. S6 counts completed primary scores strictly below each integer threshold per 10,000 starts, with actions fixed. Only 300 was the planned benchmark |

The earlier rule-sensitivity notebooks (02), strategy comparison (04), context analysis (05) and exploratory card notebooks motivated distributions, component breakdowns, availability, prevalence, enrichment and scenario comparisons. Their historical results use different assumptions. S5 shows only conditions actually run in this study. No office-building or alternative carbon scenarios were imported.

The file protocol.md records the plan made after the pilot. Fixed-action rescoring, exception traces, the purchase and failure profiles and the threshold sweep are post hoc. There is no human sample. None of the scoring tables constitute a certified building assessment.

## Context experiment

[Design](context_v1/design.md) · [Notebook](07_context_sensitivity.ipynb) · [Proposed player exercise](context_v1/Renovation_Game_Player_Exercise.pdf)

The comparison revisits the ranking question in notebook 05 using the November game. The panel contains 60,000 verified reference starts and 240,000 additional starts in four settings. Together with the original 246,000 this gives 486,000 starts before the heat-pump experiment. The 10,000 deal identifiers are paired within the cooperative comparisons. Keep the two archives separate or drop context=reference before appending. The intervention changes one condition at a time. No green-gas value is varied.

Run these commands from study_1 in a fresh process. For simulation use CPython 3.13.6 without optimisation. The first two commands verify the panel against the archived gzip file on the same Python and zlib build. Use a new directory each time. The remaining commands use the supplied panel and standard analysis environment. The exercise additionally uses ReportLab 4.4.10 and Matplotlib's DejaVu Sans fonts.

```sh
python -B context_v1/simulate_contexts.py fresh_context
python -c "from pathlib import Path as P; assert all((P('fresh_context')/n).read_bytes()==(P('context_v1/results')/n).read_bytes() for n in ('panel.csv.gz','manifest.json'))"
python -B context_v1/analyze.py
python -B context_v1/exercise.py
python -B figures.py
```

| File in context_v1/results | Interpretation |
|---|---|
| manifest.json and panel.csv.gz | Input hashes, seeds, conditions, one record per context, policy and seed. bought_gg records any purchase. heat is the active system at termination. A score at failure is incomplete |
| summary.csv | Figure 7A uses target / starts. Rank one has the highest proportion of solvent finishes below 300. Ties share the lowest numerical rank. Medians use solvent finishes |
| paired.csv | Figure 7B selects metric=target and base=decarbonizer. Rows with base=reference compare the same rule across contexts. Differences and 95% Monte Carlo intervals use percentage points |
| outcomes.csv | Reference cross-tabulation by deal for Carbon and Screened carbon. GG and FW indicate failure with green gas and district heating respectively. The 6,328 and 107 newly successful deals in the below_300 column describe the states at failure |

Figure 2B sums four rounds at fixed protection. For the heat pump it subtracts points for the base load of eight units from points for the base load plus the pump. The calculation isolates operating points and does not model four solvent purchases. Table 4 connects the three design decisions to their tests. The earlier two-part exercise remains a proposal for a feasibility check. There are no participant observations.

## Heat-pump timing

[Notebook 08](08_heat_pump_timing.ipynb) · [Design](heat_pump_v1/design.md) · [Manifest](heat_pump_v1/results/manifest.json) · [Supplement S8](Renovation_Game_Supplement.pdf#page=8)

From study_1, run the seven notebook cells in order. Change initial protection, insulation gain, pump efficiency, grid intensity or the benchmark to explore alternatives. The last cell rebuilds the published settings in memory. The notebook reads the saved results, checks the simulation input and output hashes and requires IPython, pandas, NumPy and Matplotlib. The simulator uses a separate process and does not change model 1.1.0 or any previous result. Before the grid extension the combined count was 536,000 starts across conditions, including 50,000 new policy starts on the same 10,000 cooperative deals. Do not count the constructed pairs or their sensitivity replays as additional sampled starts.

For a fresh replay use a new directory. Use CPython 3.13.6 for simulate.py and the analysis environment above for the remaining commands. Run without optimisation. The check compares all nine files after gzip decompression. Running check.py alone verifies the archived contrasts. The final commands regenerate the figures and supplement.

```sh
python -B heat_pump_v1/simulate.py fresh_heat
python -B heat_pump_v1/analyze.py fresh_heat
python -B heat_pump_v1/check.py fresh_heat
python -B visual_supplement.py
```

| File in heat_pump_v1/results | Interpretation |
|---|---|
| orders_printed.csv and orders_common.csv | One row per starting level, first round, pump and insulation card. The 450 rows per table include 425 matched pairs. Blank fields mark unaffordable sequences. Positive saved values favour installing the pump earlier. The common table repeats settlements after changing only the heat-demand equation. |
| order_summary.csv | Counts of wins on points, ties and transitions across 300 for the 85 matched pairs per starting building. The marker levels above zero are hypothetical. |
| example_printed.csv and example_common.csv | Round scores, components, grid units and funds for the four schedules using standard insulation and a decentralised air-source pump. Figure S8A sums the printed components over rounds. |
| grid.csv | 60 analytical comparisons, crossing five starting levels, three insulation gains, two nominal COPs and two demand equations. Figure S8B–C uses printed demand and continuous grid intensity. Panel C uses the same +5 card at COP 2 with initial protection zero and four. |
| deals.csv.gz | One row per rule, surcharge and seed. Pump priority is early, Insulation first is insulate and Wait a round is next_round. A zero purchase round means the card was never installed. Surcharge is the scenario amount and paid is the amount incurred. |
| summary.csv | Figure S8D uses target divided by starts. Both denotes purchase of both card types. Gains, losses, differences and approximate 95% Monte Carlo intervals use the same seeds against insulate without a surcharge. The +1 and +2 cases change only the early pump price. |

## Electricity system

[Historical Notebook 09](https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/0581664/publication/study_1/09_grid_sensitivity.ipynb) · [Design and source](grid_v1/design.md) · [Manifest](grid_v1/results/manifest.json) · [Optional sheet](grid_v1/Grid_Scenarios.pdf) · [Supplement S9](Renovation_Game_Supplement.pdf#page=9)

The previous notebook reads the archived data and supports user-defined intensities for the three restricted rules. These rules ignore emissions when choosing cards. The full-deck rules use the emissions tables in their rankings and require a new simulation if the path changes. Start from the repository root or study_1 with IPython, pandas, NumPy and Matplotlib. The simulation changes only a process-local copy of the grid lookup. Do not mix simulations of different versions in a running notebook kernel.

For a replay of grid_v1, use the three commands below. The third compares all seven files after decompression. For the historical build of the article and figures use revision 0581664. The current build is documented below.

```sh
python -B grid_v1/run_grid.py fresh_grid
python -B grid_v1/full_deck.py fresh_grid
python -B grid_v1/check.py fresh_grid
```

| File in grid_v1/results | Interpretation |
|---|---|
| lookup.csv | Grid intensity and points for 0–35 imports, five paths and four rounds. The printed lookup remains authoritative for board. The other four paths cross the two 2023 anchors with assumed rates of decline. The optional sheet changes only these points. |
| orders.csv | 1,800 paired tests before affordability checks. In 1,650 both orders were feasible. First and second are distinct rounds. The saved column is insulation first minus pump first. Figure 8A–B uses the lookup and consecutive rounds for a decentralised air-source pump with conventional passive-house insulation at zero initial protection. C uses the same cards in heat_pump_v1/results/orders_printed.csv. D uses the 85 affordable consecutive pairs on each printed-demand grid. |
| scores.csv.gz | Components of 30,000 original restricted starts without surcharge, with totals by path. Other includes all points except grid emissions. Grid columns are units imported in each round. |
| summary.csv | All scores over the same 10,000 seeds per rule and grid. Positive mean_saved favours the named rule relative to insulate. The card-set check joins heat_pump_v1/results/deals.csv.gz on seed. All 3,682 sets matching between early and insulate also matched in dates. |
| full.csv.gz | Adaptive choices by seed, rule and path. Includes 20,000 reference replays and 80,000 additional starts. Points to stop include partial failures. Only completed games can qualify. Pump round is the first settlement with a pump in service, or zero. Adjusted is a fixed-action diagnostic using both the common pump demand and a cap on ordinary PV use. |
| full_summary.csv | Full-deck comparison at p = 0.05. Target counts solvent finishes below 300. Paired percentage-point differences use Screened carbon minus Carbon. Supplement S9 shows both rules, restricted priorities and the joint diagnostic. |

Before the German extension 616,000 starts reuse many of the same deals. This includes 246,000 in the original protocol, 240,000 context starts, 50,000 heat-pump starts and 80,000 new adaptive starts. Replays, rescoring and constructed reversals add no sampled starts. The electricity paths are exploratory sensitivity assumptions. The printed game is unchanged. No player data are included.

## National grids and targets

[Notebook 09](09_grid_sensitivity.ipynb) · [Figure 8](figures/fig8.pdf) · [Design](grid_v2/design.md) · [Manifest](grid_v2/results/manifest.json) · [Supplement S9–S10](Renovation_Game_National_Supplement.pdf#page=9)

Open Notebook 09 in the repository root or study_1. Run all eight code cells. Section 3 changes the four electricity intensities for the two fixed cards and the three restricted strategies. Section 6 changes a challenge threshold on new deals. A different grid for the full-deck carbon strategies requires a new simulation because electricity points affect their decisions.

Run the simulation from study_1 with CPython 3.13.6 without optimisation. The script imports the frozen grid_v1 functions in a separate process, verifies the original manifests and extends the lookup in memory. Give it a new output directory. Use the analysis environment above for the other commands. Printing additionally uses ReportLab 4.4.10, Matplotlib’s DejaVu Sans fonts and Poppler. The two optional PDFs are in print/Stromnetz at the repository root.

```sh
python -B grid_v2/simulate.py fresh_national
python -B grid_v2/analyze.py fresh_national
python -B grid_v2/check.py fresh_national
python -B grid_v2/print_tables.py
python -B grid_v2/check_print.py
python -B -c "from figures import electricity; electricity()"
python -B visual_supplement.py
```

| File in grid_v2/results | Unit and use |
|---|---|
| lookup.csv | 0–35 grid units by round for the printed board and six scenarios. DE starts at 103.8 × 3.6 g CO₂e/kWh before rounding. |
| orders.csv | Fixed building and identical card IDs within each reversal. Two demand assumptions × seven paths × six date pairs × 30 card pairs. Of 2,520 reversals, 2,310 were possible both ways. Figure 8 uses the 85 consecutive pairs on each printed-demand grid. Panel C still uses heat_pump_v1. |
| scores.csv.gz, summary.csv | The same 30,000 restricted starts and sign convention as grid_v1. All seven paths are scored on the same realised schedules. |
| fixed.csv.gz | Random and Protection on 10,000 original and 10,000 new deals each. These rules ignore emissions points. Unplayed intervals after insolvency have zero imports, and failed starts never meet a threshold. |
| full.csv.gz, full_summary.csv | Full deck for Carbon and Screened carbon. The first 100,000 rows reuse grid_v1, including 20,000 reference replays. The other 180,000 runs cover the two additional paths and seven paths on new deals. Differences compare the screened and unscreened policies at 300 within each path. |
| targets.csv | Printed threshold, target proportional to the untreated score, and optional game target fitted to Random on the original deals only. Smaller totals are better. Equality fails. |
| performance.csv | Seven paths × four policies × three thresholds × two sets of deals. Gains, losses and paired percentage-point differences compare each condition with the same rule on the printed board at 300 on the same seeds. |
| manifest.json | Parameter values, seed ranges, hashes and source dependencies. The clock-independent replay compares the output files after decompression. |

The two deal sets start at 2,100,000 and 5,100,000. The second set was used only after choosing the calibration method. The national extension adds 180,000 adaptive and 20,000 new Random and Protection starts to the previous 616,000. Controlled comparisons, fixed-action rescoring and reference replays are excluded. Results describe the game and do not validate learning or national trajectories.

The German overlays use the 9 mm column spacing of the A3 [scoring sheet](../../website/assets/downloads/wertungsbogen-a3.pdf) at revision 22c02ca. Print at actual size. Only the four rows of grid points change. Leave the green monetary charges exposed. The optional target printed on the left applies to the cumulative score. The fixed 300 comparison and the original rules remain available.
