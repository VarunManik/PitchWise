# PitchWise: role-aware soccer pass forecasts with calibrated uncertainty

PitchWise predicts how many passes each starting outfield player will attempt in a match, using only information available before kickoff. It gives a full probability distribution, not just one number, so every forecast comes with a prediction range (for example 80%) and the chance of going over a line.

Team: Krupen Vekariya, Rohil Gajjar, Viren Kadam, Varun Manik. Graduate Pattern Recognition course project.

**Central question:** does player-role information improve forecasts of passes attempted?

## Key results (English Premier League 2017-18, test = Apr-May 2018, 1,311 player-matches, scored once)

| Model | Mean absolute error (passes) | 80% range caught |
|---|---|---|
| Season-to-date average (baseline) | 10.63 | n/a |
| KNN regression (k=80) | 10.33 | n/a |
| Negative binomial GLM, no role | 10.14 | 84.5% |
| **Negative binomial GLM + broad role (final model)** | **10.01** | 84.6% |
| Negative binomial GLM + learned role (PCA + k-means) | 10.05 | 85.0% |

- **Role helps a little, and it replicates.** Adding the broad role (Defender / Midfielder / Forward) lowers error in 4 of 5 leagues (England, Spain, Italy, France; Germany about zero), with 95% match-block bootstrap intervals below zero. The gain holds with monthly walk-forward refits.
- **Simple roles beat learned ones.** Roles learned with PCA + k-means help in England only and do not generalise to the other leagues.
- **The player's own history carries most of the signal** (removing it adds 2.0 passes of error; the opponent adds 0.56; role 0.13).
- **Modelling overdispersion matters.** Pass counts have variance about 11 times the mean. A Poisson model's 80% ranges catch only 52% of outcomes; the negative binomial's catch 85%.
- Full details: `docs/RUN_REPORT.md`; every number is in `results/metrics.json`.

More/Less lines in this project are SIMULATED for demonstration. Nothing here claims betting accuracy or profit.

## Quick start (Windows: use `py`; macOS/Linux: `python3`)

```
py -m pip install --user -r requirements.txt
py predict_passes.py            # about 10 s, then type a range level: 10, 50, 80 ... (Enter = 80, q = quit)
```

The repository already contains the EPL 2017-18 data (`data/england/`) and the trained model (`models/england_model.json`), so this works right after cloning.

## Project skeleton

```
PitchWise/
├── README.md                  this file
├── requirements.txt           Python packages (numpy, pandas, scipy, scikit-learn, statsmodels, matplotlib, nbformat, nbconvert)
├── train.py                   train the model on any league in Wyscout format; writes models/<league>_model.json
├── predict_passes.py          load a trained model and predict passes with a chosen prediction range
├── src/
│   ├── data.py                load Wyscout JSON (plain or zipped); build one row per starting outfield player per match; target = Pass events (eventId 8)
│   ├── features.py            pre-kickoff features from strictly earlier matches: player rolling/season/EWM passes, team form, opponent passes allowed by role, home, rest days; chronological split; 3-earlier-starts rule
│   ├── roles.py               learned roles: passing-style profile per player -> standardise -> PCA (85% variance) -> k-means (k by silhouette), fitted on training data only
│   ├── models.py              negative binomial and Poisson GLMs with ridge/lasso, tuning on validation, KNN baseline, prediction ranges, PIT, block bootstrap
│   └── pipeline.py            reusable end-to-end run for any league (used for the cross-league and walk-forward analyses)
├── data/
│   ├── README.md              source, licence and file format
│   └── england/               EPL 2017-18: events_England.zip, matches_England.json, players.json, teams.json, eventid2name.csv
├── models/
│   ├── england_model.json     trained final model: coefficients, scaler, dispersion, settings, test metrics
│   └── england_predictions_test.csv   forecasts and 80% ranges for every test player-match
├── notebooks/
│   └── pitchwise_analysis.ipynb   full study: data audit, features, roles, all models, calibration, bootstrap, 16 figures, five-league replication
├── results/                   metrics.json (every reported number) and the CSV tables behind each figure
├── figures/                   fig01-fig16 charts used in the presentation (1920x1080 PNG)
└── docs/                      presentation (pptx, pdf), speaking script (docx), report, run report
```

## Predict

```
py predict_passes.py                               # interactive: type range levels, q to quit
py predict_passes.py --range 10                    # one range level, then exit (any whole number 1-99)
py predict_passes.py --range 80 --date 2018-04-28 --all   # every starter on another match date
py predict_passes.py --quick                       # saved study results, no data needed
```

For each range level it prints the forecast, the range, the actual count and whether it fell inside, for the matches on that date, plus how often that range caught the real count over the whole test period for the negative binomial model and the Poisson comparison model. A 10% range is about 3 passes wide and catches about 16% of outcomes; an 80% range is about 35 passes wide and catches about 85%.

## Train on a new dataset

1. Put the data in the Wyscout public-dataset format in one folder:
   - `events_<League>.json` (or `events_<League>.zip` containing it): one object per event with `eventId`, `subEventName`, `matchId`, `playerId`, `teamId`, `positions`, `tags`
   - `matches_<League>.json`: one object per match with `wyId`, `dateutc` and `teamsData` (side, formation lineup)
   - `players.json` (`wyId`, `shortName`, `role.name`) and `teams.json` (`wyId`, `name`)
   The other 2017-18 leagues (Spain, Italy, Germany, France) and two international tournaments are in the same Figshare collection (see `data/README.md`).
2. Choose the chronological split: the training period ends at `--train-end`, validation ends at `--val-end`, everything later is the test period.
3. Train:
   ```
   py train.py --data D:/wyscout --league Spain --train-end 2018-01-31 --val-end 2018-03-31
   ```
   This builds the cohort and features, tunes ridge/lasso on the validation period, refits on train + validation, scores the test period once and writes `models/spain_model.json` and `models/spain_predictions_test.csv`.
4. Predict with it:
   ```
   py predict_passes.py --model models/spain_model.json --data D:/wyscout --range 80
   ```

To reproduce the whole study (all figures and `results/metrics.json`), run the notebook from the repository root: `py -m jupyter nbconvert --to notebook --execute --inplace notebooks/pitchwise_analysis.ipynb` (about 7 minutes; section 17 needs all five leagues in `data/full/`, see `data/README.md`).

## Method in one paragraph

One row is a starting outfield player in one match (7,600 rows, 439 players, 380 matches). Features use only matches that kicked off strictly earlier, and a row needs at least three earlier starts (6,362 rows). Train Aug 2017-Jan 2018, validate Feb-Mar, test Apr-May. A negative binomial GLM with a log link is fitted by maximum likelihood with a ridge or lasso penalty chosen on the validation log score, then refit on train + validation and scored once on test. Uncertainty is checked with interval coverage, PIT histograms and reliability of over/under probabilities; model comparisons use a paired bootstrap over test matches.

Course topics used: parameter estimation (maximum likelihood), linear/logistic-family regression (GLM), regularization (ridge, lasso), PCA, clustering (k-means), KNN, error estimation (chronological holdout, bootstrap), model goodness (MAE, log score, calibration), probabilistic prediction.

## Data and attribution

Pappalardo, L. and Massucco, E. Soccer match event dataset. Figshare, doi:10.6084/m9.figshare.c.4415000.v5, licence CC BY 4.0. Paper: Pappalardo et al., "A public data set of spatio-temporal match events in soccer competitions", Scientific Data 6:236 (2019). Counts follow Wyscout event definitions, not any betting provider's settlement rules.

The full history of the project (all working rounds, reviews and handoffs) is kept under the git tag `archive-rounds`.
