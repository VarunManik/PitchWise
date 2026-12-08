# RUN REPORT: PitchWise, Runner round 2 (2026-12-07)

Sections 1-8 are the round 1 report (numbers unchanged, re-verified by the round 2 clean run), with fixes F1-01, F1-03, F1-04, F1-05 marked. Section 9 is new: graduate-level analyses G1-G5 (D-27).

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
Calibration: PIT KS statistic 0.034 (learned). Central intervals over-cover slightly (80% → 85%, 90% → 92.5%) partly because discrete NB intervals include both endpoints. Simulated More/Less (line = floor(season-to-date mean) + 0.5): Brier 0.232 (learned), 0.230 (broad), 0.233 (no role) vs 0.25 for a constant 0.5; 47.0% of test rows went over the line. **F1-01:** base-rate references: constant = train+val over-rate 0.501 gives Brier 0.250 (`sim.base_rate.brier`); the test over-rate (oracle, not available before kickoff) gives 0.249 (`sim.base_rate_test_oracle.brier`).

## 4. Requirements and traps
| Trap | Status | Evidence |
|---|---|---|
| T1 same-match info | OK. No minutes, substitutions or same-match passes in features. Learned-role profile for every row uses only strictly earlier starts (`roles.prior_profiles`, cumsum then shift(1)). | `src/features.py`, `src/roles.py`; notebook §2 recomputes `p_mean_season` for 200 random rows from earlier kickoffs (assert passes) |
| T2 strictly earlier kickoffs / ties | OK. Assert: no player and no team has two fixtures at one kickoff, so per-entity shift(1) is strictly earlier. 221 of 380 matches share a kickoff with another match; features never read other fixtures at the same time. Splits by date, not gameweek (gameweeks 21-22, 31, 35 overlap). | `features.add_features` asserts |
| T3 fit on train only | OK. Scaler, PCA, k-means fit on training-period (≤ 2018-01-31) profiles of 348 players with ≥ 3 training starts; fixed, applied forward (D-11). GLM scalers/dispersion refit on train+val for the final model (see deviation X-02). **F1-03:** the role pipeline is fit once on the whole training window (Aug-Jan), so the role features of early training rows use a transform that has seen later training-period passing style; validation and test rows are unaffected (Reviewer perturbation test), and G3 (walk-forward, §9) refits monthly. | `roles.RolePipeline` |
| T4 chronological, test used once | OK. Penalty, lambda and KNN k chosen on validation (Feb-Mar). Test scored once per final model. | `tuning_*.csv` |
| T5 overdispersion | Checked: var/mean 11.5 overall, 11.2 on train; NB2 dispersion α ≈ 0.099. Full predictive distribution assessed (log score, PIT, coverage). | `check.overdispersion_*`, `model.*.alpha_dispersion` |
| T6 no role / broad / learned on identical rows | OK. Three NB feature sets, same 6,362 rows, same grid. | `features.sets`, §4 |
| T7 same rows, rows lost | OK. 1,238 rows lost to the 3-start rule (1,129 train, 60 val, 49 test); 66 players never reach eligibility. | `rows.*`, `results/rows_lost_by_team.csv`, `results/rows_lost_by_player.csv` |
| T8 simulated line rule | OK. floor(season-to-date mean before kickoff) + 0.5 (D-12, interpretation confirmed by the user as D-25; listed as a deviation in HANDOFF_H1 §5). Outcome not used. `simulated=True` in every output row. | §9 |
| T9 lineups known shortly before kickoff | Limitation to state on slides: the cohort conditions on the official starting XI. | n/a |
| T10 no betting claims | No accuracy, edge or profit claims are made. Brier is a calibration score, not a betting result. | n/a |

## 5. Implementation choices not covered by a decision (flag for user / reviewer)
- X-01 Learned-role profile = 13 style features (shares of Simple / High / Head pass, Cross, Launch, Smart pass; mean start x, mean y, mean |y−50|, mean length (m), mean forward progression (m), forward share, accuracy). Pass volume deliberately excluded so the role is style, not the target level. Players need ≥ 3 training starts to enter the PCA/k-means fit.
- X-02 Final GLMs and KNN are refit on train + validation with the validation-chosen settings, then scored once on test. Dispersion α is re-estimated on train + val.
- X-03 PCA: 85% target needs 5 components (cumulative 0.900; 4 gave < 0.85). k-means k = 6 chosen by silhouette (0.308). Cluster names were given by hand from the centroid table (deterministic with seed 42).
- X-04 Fixed, untuned settings: EWM half-life 3 starts; team rolling window 5; opponent rolling window 5; rest days clipped to [2, 14]. Rest days come from league fixtures only (cup/European matches are not in the data).
- X-05 Demo row rule (outcome-free): the 8 lowest match_ids on 2018-05-13, the starter with the highest learned-role forecast in each.

## 6. Not done in round 1 (honest list)
- No walk-forward refits in round 1 (D-08 chose a fixed split); done in round 2, §9 G3.
- KNN and simple baselines have point forecasts only (no predictive distribution).
- No player-level residual deep-dive, no multiple k-means seeds (D-14 chose option A).
- Poisson reference model not run in round 1 (D-10 option A); done in round 2, §9 G2.
- `src/` has no unit tests beyond the asserts in the notebook.

## 7. Figures (all 1920 x 1080 PNG, notebook §11 cell; fig04 regenerated for F1-05 with a 15 pt legend beside the plot and larger markers, same data)
fig01_target_distribution, fig02_rolling_feature_example, fig03_pca_scree_loadings, fig04_role_clusters, fig05_model_comparison_mae, fig06_pred_vs_actual, fig07_calibration_reliability_pit, fig08_interval_coverage, fig09_residuals, fig10_demo_predictions. Required charts 1-10 of the brief map one to one to these files.

## 8. Course alignment (R-15, only techniques actually run)
| Technique used | Syllabus topic |
|---|---|
| Negative binomial GLM fitted by maximum likelihood (dispersion α) | Parameter estimation; linear / logistic regression (GLM family) |
| Ridge and lasso penalties, chosen on validation | Regularization |
| PCA on standardized passing profiles | PCA (dimensionality reduction) |
| k-means, k by silhouette | Clustering |
| KNN regressor baseline | Non-parametric methods / KNN |
| P(More) computed from the full predictive distribution (no decision rule was scored) | Probabilistic prediction |
| Chronological holdout, match-block bootstrap CIs | Error estimation |
| MAE, RMSE, log score, PIT, interval coverage, Brier, reliability | Model goodness |

## 9. Round 2: graduate-level analyses (D-27; specified in REVIEW_R1 before running)
Rules: round 1 settings fixed (same split dates, 3-start rule, role rules, 2 × 8 grid, bootstrap 1,000 resamples over matches, seed 42); test periods scored once per model; nothing re-tuned on test. G1, G2, G3 are pre-specified; G4 and G5 are exploratory and descriptive. Whole notebook (sections 1-18) runs in a clean kernel in about 7 minutes; every round 1 metric key is unchanged (checked key by key).

### G2 Poisson vs negative binomial (`test.poisson_*`, `results/g2_poisson_vs_nb.csv`, fig11)
Same features, same grid, Poisson tuned on its own validation log score. Point error is almost the same (broad role: MAE 10.06 Poisson vs 10.01 NB) but the Poisson predictive distribution is far too narrow: 80% intervals cover 51.9% (NB 84.6%), 90% cover 62.5% (NB 92.3%), log score 4.78 vs 3.90, PIT KS 0.19 vs 0.04 with U-shaped PIT. Conclusion: the overdispersion (variance about 11 × mean) must be modeled; a Poisson model would give badly overconfident P(More).

### G4 Where role helps (`g4.*`, `results/g4_heterogeneity.csv`, fig12)
Paired ΔMAE vs the no-role model on test, by subgroup (all n ≥ 89; none flagged < 50):
- Defenders (n=549): broad −0.17 [−0.31, −0.02], learned −0.21 [−0.35, −0.07]. The gain is concentrated here.
- Midfielders (n=533) and forwards (n=229): no detectable gain (CIs span 0).
- Learned clusters: learned roles help "Left-flank wide" (−0.24 [−0.42, −0.05]) and hurt "Target / aerial forward" (+0.17 [+0.03, +0.31], n=89).
Exploratory: 18 intervals are shown, so 1 of them can exclude 0 by chance; read as patterns, not confirmed effects.

### G5 Drop-one-group ablation of NB + broad role (`ablation.*`, `results/g5_ablation.csv`, fig13)
Increase in test MAE when a group is removed (penalty and λ fixed): player passing history +2.00 [+1.62, +2.41]; opponent passes allowed +0.56 [+0.07, +1.02]; broad role +0.13 [+0.005, +0.25]; home + rest +0.05 [−0.12, +0.23]; team form −0.07 [−0.19, +0.07]. The player's own history carries almost all the signal, which explains why role adds only about 1%: a player's history already encodes their role.

### G3 Walk-forward monthly refits (`walkforward.*`, `results/g3_walkforward_by_month.csv`, fig14)
Role pipeline and GLMs refit before each of Feb, Mar, Apr, May on everything earlier (k stays 6 and PCA stays 5 components in every refit). Clean out-of-sample Apr-May (n=1,311): broad − none −0.13 [−0.25, −0.003]; learned − none −0.09 [−0.17, −0.004]; learned − broad +0.04 [−0.09, +0.16]. Feb-May pooled (n=2,491, includes the round 1 validation months): −0.10 [−0.19, −0.02], −0.09 [−0.14, −0.04]. The round 1 conclusion holds with monthly refits. Note: inside each refit the role transform is still fit on the whole window before the cut, so F1-03's within-training look-ahead remains for training rows; scored rows never see it.

### G1 Cross-league replication (`replication.<league>.*`, `results/g1_replication_by_league.csv`, fig15)
Unchanged pipeline on each league's 2017-18 season (each tuned on its own Feb-Mar, scored once on its own Apr-May). England re-run through the same function reproduces sections 6-8 exactly (assert).
| League | Matches | Rows | Test n | var/mean | Season-mean MAE | NB no role | NB + broad | NB + learned | broad − none [95% CI] | learned − none [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| England | 380 | 7,600 | 1,311 | 11.5 | 10.63 | 10.14 | 10.01 | 10.05 | −0.13 [−0.25, −0.005] | −0.09 [−0.16, −0.006] |
| Spain | 380 | 7,600 | 1,666 | 9.1 | 9.68 | 9.42 | 9.26 | 9.38 | −0.17 [−0.27, −0.07] | −0.04 [−0.09, +0.004] |
| Italy | 380 | 7,600 | 1,661 | 10.3 | 10.90 | 11.01 | 10.91 | 10.92 | −0.10 [−0.19, −0.01] | −0.10 [−0.24, +0.04] |
| Germany | 306 | 6,121 | 1,081 | 9.9 | 10.36 | 10.56 | 10.55 | 10.64 | −0.01 [−0.06, +0.05] | +0.08 [+0.01, +0.15] |
| France | 380 | 7,600 | 1,522 | 9.2 | 9.96 | 9.96 | 9.85 | 9.95 | −0.12 [−0.21, −0.03] | −0.02 [−0.06, +0.02] |
Findings:
- The broad-role gain replicates: CI below 0 in 4 of 5 leagues (England, Spain, Italy, France), about zero in Germany.
- The learned-role gain does not replicate: CI below 0 only in England; it is worse than the broad label in Spain (+0.12 [+0.03, +0.21]) and France (+0.10 [+0.002, +0.20]) and worse than no role in Germany. Silhouette picks k = 5, 3, 3, 6 in Spain, Italy, Germany, France, so the learned partition is not stable across leagues.
- Negative result: in Italy and Germany the NB GLM does not beat the simple season-to-date mean on MAE (11.01 vs 10.90; 10.56 vs 10.36). In England, Spain and France it does.
- Overdispersion is universal (variance/mean 9.1 to 11.5 in every league).
- Germany has 306 matches (18 teams), as documented in the dataset paper. Spain has 2 starter rows with zero passes (genuine zeros, kept).

### What these add up to (for the deck)
1. Role information helps a little, and the effect is real: it survives walk-forward refits and replicates in 4 of 5 leagues.
2. Simple beats clever: the hand-made broad role label generalises; the unsupervised PCA + k-means roles do not.
3. Most of the predictability is the player's own history (ablation), so roles mainly help defenders, whose history is less informative about their usage.
4. Modeling the overdispersion matters more for probabilities than any feature: Poisson intervals cover about half of what they claim.

### Not done in round 2
Hierarchical / player random-effects model (not attempted within the cutoff); multiple-testing correction for G4; per-league cluster naming (only England clusters are named).

### G6 Prediction-range level vs coverage (user request 2026-12-08; `coverage_levels.*`, `results/g6_coverage_by_level.csv`, fig16; script `coverage_levels.py`)
Same fixed NB and Poisson + broad role models (refit reproduces the round 1 / G2 test MAE exactly, asserted). Central ranges on the Apr-May test set (n=1,311):
| Range level | NB coverage | NB mean width | Poisson coverage | Poisson mean width |
|---|---|---|---|---|
| 10% | 15.6% | 3.4 passes | 8.7% | 1.6 |
| 25% | 30.9% | 8.7 | 16.1% | 3.9 |
| 50% | 58.0% | 18.4 | 30.1% | 8.4 |
| 80% | 84.6% | 35.2 | 52.0% | 15.9 |
| 90% | 92.3% | 45.2 | 62.5% | 20.4 |
| 95% | 96.6% | 54.0 | 70.7% | 24.3 |
A 10% range is only about 3 passes wide and catches 16% of outcomes, so it is too narrow to be useful for planning; NB stays slightly conservative at every level (partly because discrete endpoints are included), Poisson is overconfident at every level.
