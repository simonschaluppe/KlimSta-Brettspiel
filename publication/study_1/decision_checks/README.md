# Which hands reveal a decision rule?

[Notebook 12](../12_diagnostic_decisions.ipynb) · [Manuscript](../wp9/review/IJSG_WP9_Manuscript.pdf) · [Supplement, pp. S20–S21](../wp9/review/IJSG_WP9_Supplement.pdf)

These exploratory simulations identify decisions a facilitator can ask about. They reuse the existing samples of deals. They do not measure how people reason or learn.

## What to inspect

1. **Find a hand.** Screened carbon checks the next bill. Green gas veto rejects one card. Both rank the remaining purchases by carbon savings. After inspecting their differences, we selected opening hands offering district heating without a pump. The rules made different opening purchases on 288 of 642 such hands and 288 of 10,000 hands overall. On the additional deals the corresponding counts were 275 of 676 and 275 of 10,000. The filter uses only the opening hand. Joint success is a separate, retrospective condition.
2. **Check the role of chance.** In [decisions.csv.gz](results/decisions.csv.gz), first_difference is the first round with different purchase sequences. first_set tracks the first difference between the sets of highest-ranked affordable options with positive gain after breaking ties on price, before drawing a pass or choosing a card. Zero means no difference. The repeat columns compare choices on identical hands after changing the streams for passes and ties. Each rule also serves as its own repeat control.
3. **Pause [deal 2,100,724](results/deal_2100724.csv).** After district heating, predict the balance if the team buys wallboxes and stops. Find the purchase that repairs the projected deficit. Both paths finish on 31 points. Each row gives the balance if settlement took place immediately after that purchase.
4. **Change the next offer.** [Original](results/offers_original.csv.gz) and [fresh](results/offers_fresh.csv.gz) tables aggregate over eligible settings within a deal. The n column counts contributions. Each rule column sums the restricted score minus Horizon. Divide sums across deals by the total eligible count. Use whole deals for Monte Carlo uncertainty. The schedules preserve all 48 cards. The two restrictions agree in round one, then one expires. Compare the reconstructed schedules with each other. The unedited schedule is descriptive.

## Reproduce

Run the notebook from publication/study_1 to verify the [hashes](manifest.json), recalculate the estimates and draw both charts. It reads the stored tables. For a full simulation run these commands from the repository root with Python, NumPy, pandas, Matplotlib, Jupyter and a C++17 compiler (g++ with OpenMP). Tested on Linux with CPython 3.12.16.

~~~sh
cd publication/study_1
python -B decision_checks/replay.py
~~~

By default the replay compares the four decoded tables byte for byte and checks the archived ordinary and controlled simulations. Use --only finance or --only offers to run one part. Use --write-to /path/to/empty-directory to save separate results. Hashes refer to the uncompressed CSV bytes. Leave Python assertions enabled. Keep the existing [European model](../europe_v3/README.md) and its inputs in place.
