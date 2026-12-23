# Analysis plan, fixed before the main runs

- Rules: `classify.py`, `parse.py`, `baselines.py` as listed in `FROZEN.sha256`. They were written with the development runs only (`plan.py dev`).
- Main runs: `plan.py main`, 450 runs, 5 paths x 3 manipulation levels x 30. Control: `plan.py control`, 30 runs without a key change, used only to check collection.
- A run that fails for technical reasons is listed and repeated with a new seed.
- RQ1: share of runs with each trace, per path and manipulation level, exact 95% intervals.
- RQ2, primary: share of runs with the right path at L0; share of path D runs blamed on the host at L0. Exact 95% intervals.
- RQ2, comparison: right side (host or guest) for the frozen rules against each simple rule, McNemar exact, Holm over the two tests. An undetermined answer counts as not right.
- RQ3: right path at L0 against L1, L2 and L3, McNemar exact, Holm over the three tests; paired differences with 95% bootstrap intervals over runs (10,000 resamples, seed 1).
- Wrong and undetermined answers are always reported separately.
- Anything else is labelled as an additional analysis.
