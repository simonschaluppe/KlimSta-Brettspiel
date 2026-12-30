# Adding an intermediate electricity system and testing scenario targets

This is an exploratory extension after the Austrian and Polish cases. Keep game 1.1.0, the primary protocol, grid_v1 and their results unchanged. All claims concern simulated incentives. No player sample is involved.

## Electricity

Use the [European Commission, C(2025) 4674 final, Annex, Part C, Table 5, 2023 column](https://eur-lex.europa.eu/resource.html?format=PDF&uri=cellar%3Ab79d1008-5c2e-11f0-a9d0-01aa75ed71a1.0001.02%2FDOC_2#page=19). Germany supplies a real intermediate value near the midpoint of the two previous anchors. The comparison varies only the conversion of grid imports to emissions points. The factors cover generated and net imported electricity, including upstream fuel emissions. They are annual averages with different boundaries from the simplified direct heating factors.

| Reference | g CO₂e/MJ | g CO₂e/kWh | Fast | Slow |
|---|---:|---:|---|---|
| Austria | 43.8 | 157.68 | 158, 79, 47, 24 | 158, 126, 95, 63 |
| Germany | 103.8 | 373.68 | 374, 187, 112, 56 | 374, 299, 224, 149 |
| Poland | 174.8 | 629.28 | 629, 315, 189, 94 | 629, 503, 378, 252 |

Multiply by 3.6 and scale before rounding. Retain 100/50/30/15% or 100/80/60/40% in the four rounds. These hypothetical five-year interval means do not project national power systems. Preserve the printed lookup separately. Run the same controlled reversals, common-demand diagnostic and restricted-policy rescoring as in [grid_v1](../grid_v1/design.md).

## Calibration and separate simulation check

The manual's original challenge remains a solvent total strictly below 300. No strategy reads the target. For every path compare three criteria. Use all starts as the denominator, including insolvencies. Keep every monetary charge and all purchase rules fixed.

1. Keep the 300-point challenge across all settings.
2. Hold the fraction of the unrenovated score approximately constant. With no purchases the four rounds cost 800 gas points plus the grid entries at eight units. Multiply this total by 300/839 and round to the nearest ten. This compares reductions relative to the starting building within the game.
3. For an optional game challenge, match the reference success frequency of Random on the 10,000 original deals (3,242 successes). Search positive multiples of ten from 10 up to the untouched total. Minimise the absolute difference in success counts. Break ties by distance to 300 and then the lower target. Use no other rule and no new deals to fit these thresholds. Random is a reproducible reference that ignores emissions when selecting cards. This convention does not estimate player ability or establish an equally difficult game for every strategy.

Apply the fixed choices to a second set of 10,000 seeds, 5,100,000 through 5,109,999. Compare each scenario's Random rate with its printed-board rate on these same new deals. Report the paired difference and approximate 95% Monte Carlo interval. Count gains and losses separately. Use Protection and both carbon rules to check how well these choices carry across strategies. Repeat for all seven paths at p = 0.05. Random and Protection ignore grid points, so reuse each rule's realised imports and resources. Both carbon rules must choose anew for every path. Preserve the original benchmark results even if a different challenge gives closer agreement.

There are 40,000 new adaptive starts for Germany on the original deals, 140,000 adaptive starts on the new deals and 20,000 new starts for the two fixed policies. Replays, rescoring and constructed reversals add no sampled starts. This adds 200,000 starts to the previous 616,000. The separate seed set tests simulation stability only.
