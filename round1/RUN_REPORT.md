# RUN REPORT: PitchWise, Runner round 1 (2026-12-07)

Fast-track round: the user asked (2026-12-07 23:30 UTC) for a small working model with test results within 3 hours so the deck can be built today. Everything below was executed; nothing listed as unfinished was faked.

## 1. What ran
| Step | Code | Runtime | Evidence |
|---|---|---|---|
| Data audit, cohort build | `src/data.py`, notebook §1 | ~35 s (JSON load) | `metrics.json` `data.*`; `audit/audit_output.txt` |
| Pre-kickoff features, 3-start rule | `src/features.py`, §2 | <5 s | `rows.*`, `results/rows_lost_by_*.csv` |
| Learned roles (PCA + k-means) | `src/roles.py`, §3 | ~5 s | `roles.*`, `results/pca_loadings.csv`, `results/cluster_centroids_z.csv`, `results/learned_vs_broad_role.csv` |
| Baselines + KNN | `src/models.py`, §5 | <5 s | `tuning.knn.k`, `results/tuning_knn.csv` |
| NB GLMs (ridge / lasso), 3 feature sets | `src/models.py`, §6 | ~15 s | `tuning.nb_*`, `results/tuning_nb_*.csv`, `results/coefficients_nb_*.csv` |
| Test evaluation, bootstrap | §7, §8 | ~5 s | `test.*`, `compare.*`, `results/test_metrics_table.csv`, `results/bootstrap_mae.csv` |
| Simulated More/Less, predictions, demo | §9, §10 | <2 s | `sim.*`, `results/predictions_test.csv`, `results/demo_table.csv`, `results/reliability_p_over.csv` |
| Figures | §11 | ~10 s | `figures/fig01..fig10` |
Whole notebook, clean kernel (`jupyter nbconvert --execute --inplace`): 76.5 s (`runtime_seconds_notebook`), 13 code cells, 0 errors.

## 2. Data audit (R-01, R-02, R-18)
All six reconciliation counts match PROJECT_DESCRIPTION exactly: 643,150 raw events; 328,657 Pass events (eventId 8); 7,600 starter outfield rows; 439 players; 380 matches; 20 teams; 2017-08-11 18:45 to 2018-05-13 14:00 UTC. Sample rows reproduce (Xhaka 93, Özil 80, Kolašinac 69, Elneny 68, Holding 59). 36,423 eventId 3 events exist and are excluded. 760 goalkeeper starters excluded. 5 team-matches with 'null' substitutions (2500039 Crystal Palace, 2499990 Arsenal, 2499992 Burnley, 2499980 Crystal Palace, 2499941 Crystal Palace). Target mean 39.0, variance 450.0, variance/mean 11.5, no zero counts.
Latest-data check: Figshare collection 10.6084/m9.figshare.c.4415000 is still at v5 (2020-01-28; v1 2019-02-26). Events item shows only its 2019-02-26 posting. Sci Data paper (2019, 6:236) has no erratum. No errata found. Files used: events_England.json 188,888,614 bytes; matches_England.json 1,694,720 bytes; players.json 1,737,347; teams.json 27,404. Sources: https://figshare.com/collections/_/4415000 , https://figshare.com/articles/Events/7770599 , https://pmc.ncbi.nlm.nih.gov/articles/PMC6817871

## 3. Results (test = Apr-May 2018, 1,311 player-matches, 68 matches; scored once per final model)
| Model | MAE | RMSE | NB log score | 80% PI coverage | 90% PI coverage |
|---|---|---|---|---|---|
| Constant mean | 16.27 | 21.45 | | | |
| Season-to-date mean | 10.63 | 14.36 | | | |
| Last-5 mean | 10.79 | 14.55 | | | |
| KNN (k=80) | 10.33 | 13.83 | | | |
| NB GLM, no role (lasso) | 10.14 | 13.60 | 3.912 | 84.5% | 92.4% |
| NB GLM + broad role (lasso) | 10.01 | 13.45 | 3.901 | 84.6% | 92.3% |
| NB GLM + learned role (ridge) | 10.05 | 13.45 | 3.906 | 85.0% | 92.5% |
Central question (R-11), MAE differences with 95% match-block bootstrap CI (1,000 resamples):
- broad role − no role: −0.13 [−0.25, −0.005]
- learned role − no role: −0.09 [−0.16, −0.006]
- learned role − broad role: +0.04 [−0.08, +0.16] (no detectable difference)
- NB no role − season-mean baseline: −0.49 [−0.92, −0.07]
Reading: role information gives a small but consistent improvement (~1% of MAE). The learned PCA + k-means roles do not beat the broad Defender/Midfielder/Forward label. Negative result reported as is.
Calibration: PIT KS statistic 0.034 (learned). Central intervals over-cover slightly (80% → 85%, 90% → 92.5%) partly because discrete NB intervals include both endpoints. Simulated More/Less (line = floor(season-to-date mean) + 0.5): Brier 0.232 (learned), 0.230 (broad), 0.233 (no role) vs 0.25 for a constant 0.5; 47.0% of test rows went over the line.

## 4. Requirements and traps
| Trap | Status | Evidence |
|---|---|---|
| T1 same-match info | OK. No minutes, substitutions or same-match passes in features. Learned-role profile for every row uses only strictly earlier starts (`roles.prior_profiles`, cumsum then shift(1)). | `src/features.py`, `src/roles.py`; notebook §2 recomputes `p_mean_season` for 200 random rows from earlier kickoffs (assert passes) |
| T2 strictly earlier kickoffs / ties | OK. Assert: no player and no team has two fixtures at one kickoff, so per-entity shift(1) is strictly earlier. 221 of 380 matches share a kickoff with another match; features never read other fixtures at the same time. Splits by date, not gameweek (gameweeks 21-22, 31, 35 overlap). | `features.add_features` asserts |
| T3 fit on train only | OK. Scaler, PCA, k-means fit on training-period (≤ 2018-01-31) profiles of 348 players with ≥ 3 training starts; fixed, applied forward (D-11). GLM scalers/dispersion refit on train+val for the final model (see deviation X-02). | `roles.RolePipeline` |
| T4 chronological, test used once | OK. Penalty, lambda and KNN k chosen on validation (Feb-Mar). Test scored once per final model. | `tuning_*.csv` |
| T5 overdispersion | Checked: var/mean 11.5 overall, 11.2 on train; NB2 dispersion α ≈ 0.099. Full predictive distribution assessed (log score, PIT, coverage). | `check.overdispersion_*`, `model.*.alpha_dispersion` |
| T6 no role / broad / learned on identical rows | OK. Three NB feature sets, same 6,362 rows, same grid. | `features.sets`, §4 |
| T7 same rows, rows lost | OK. 1,238 rows lost to the 3-start rule (1,129 train, 60 val, 49 test); 66 players never reach eligibility. | `rows.*`, `results/rows_lost_by_team.csv`, `results/rows_lost_by_player.csv` |
| T8 simulated line rule | OK. floor(season-to-date mean before kickoff) + 0.5 (D-12; "nearest .5" interpreted as nearest half-integer so no pushes). Outcome not used. `simulated=True` in every output row. | §9 |
| T9 lineups known shortly before kickoff | Limitation to state on slides: the cohort conditions on the official starting XI. | n/a |
| T10 no betting claims | No accuracy, edge or profit claims are made. Brier is a calibration score, not a betting result. | n/a |

## 5. Implementation choices not covered by a decision (flag for user / reviewer)
- X-01 Learned-role profile = 13 style features (shares of Simple / High / Head pass, Cross, Launch, Smart pass; mean start x, mean y, mean |y−50|, mean length (m), mean forward progression (m), forward share, accuracy). Pass volume deliberately excluded so the role is style, not the target level. Players need ≥ 3 training starts to enter the PCA/k-means fit.
- X-02 Final GLMs and KNN are refit on train + validation with the validation-chosen settings, then scored once on test. Dispersion α is re-estimated on train + val.
- X-03 PCA: 85% target needs 5 components (cumulative 0.900; 4 gave < 0.85). k-means k = 6 chosen by silhouette (0.308). Cluster names were given by hand from the centroid table (deterministic with seed 42).
- X-04 Fixed, untuned settings: EWM half-life 3 starts; team rolling window 5; opponent rolling window 5; rest days clipped to [2, 14]. Rest days come from league fixtures only (cup/European matches are not in the data).
- X-05 Demo row rule (outcome-free): the 8 lowest match_ids on 2018-05-13, the starter with the highest learned-role forecast in each.

## 6. Not done in round 1 (honest list)
- No walk-forward refits (D-08 chose a fixed split).
- KNN and simple baselines have point forecasts only (no predictive distribution).
- No player-level residual deep-dive, no multiple k-means seeds (D-14 chose option A).
- Poisson reference model not run (D-10 option A).
- `src/` has no unit tests beyond the asserts in the notebook.

## 7. Figures (all 1920 x 1080 PNG, notebook §11 cell)
fig01_target_distribution, fig02_rolling_feature_example, fig03_pca_scree_loadings, fig04_role_clusters, fig05_model_comparison_mae, fig06_pred_vs_actual, fig07_calibration_reliability_pit, fig08_interval_coverage, fig09_residuals, fig10_demo_predictions. Required charts 1-10 of the brief map one to one to these files.

## 8. Course alignment (R-15, only techniques actually run)
| Technique used | Syllabus topic |
|---|---|
| Negative binomial GLM fitted by maximum likelihood (dispersion α) | Parameter estimation; linear / logistic regression (GLM family) |
| Ridge and lasso penalties, chosen on validation | Regularization |
| PCA on standardized passing profiles | PCA (dimensionality reduction) |
| k-means, k by silhouette | Clustering |
| KNN regressor baseline | Non-parametric methods / KNN |
| P(More) computed from the full predictive distribution (input to a More/Less decision; no decision rule was scored) | Bayesian decision theory (partial) |
| Chronological holdout, match-block bootstrap CIs | Error estimation |
| MAE, RMSE, log score, PIT, interval coverage, Brier, reliability | Model goodness |
