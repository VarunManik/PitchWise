# PitchWise, Runner round 2
Round 1 experiment (EPL 2017-18, numbers unchanged) plus graduate-level analyses G1-G5: cross-league replication (Spain, Italy, Germany, France), Poisson vs negative binomial, walk-forward refits, subgroup role effects, feature ablation.
Start with `HANDOFF_H1.md`, then `RUN_REPORT.md` §9. Numbers: `results/metrics.json`. Charts: `figures/` (fig11-fig15 are new).
**See the working model (one command, about 1 minute):** from this folder run `python demo.py` (needs `pip install -r requirements.txt` and the data in `..\data`). It refits the best model, re-checks the test MAE (10.01) and prints forecasts with 80% ranges and SIMULATED More/Less probabilities for the 13 May 2018 matches, then the test results table. `python demo.py --quick` prints the saved results in a few seconds without the data.

Reproduce everything: `pip install -r requirements.txt`, then from this folder:
`PITCHWISE_DATA=../data jupyter nbconvert --to notebook --execute --inplace notebook.ipynb` (about 7 minutes)
(Windows PowerShell: `$env:PITCHWISE_DATA="..\data"` first).
Data: Pappalardo and Massucco, Soccer match event dataset, Figshare doi:10.6084/m9.figshare.c.4415000.v5, CC BY 4.0. Counts follow Wyscout definitions.
