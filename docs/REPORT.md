# PitchWise: Role-Aware Soccer Passing Forecasts with Calibrated Uncertainty
Round 2 report (adds cross-league replication, Poisson vs NB, walk-forward refits, subgroups and ablation). Krupen Vekariya, Rohil Gajjar, Viren Kadam, Varun Manik. Pattern Recognition final project, 7 December 2026.

## Abstract
We ask whether player-role information improves forecasts of the number of passes a starting outfield player attempts in a Premier League match. Using public Wyscout event data for 2017-18 and only information available before kickoff, we compare historical baselines, a K-nearest-neighbours regressor and regularized negative binomial GLMs with no role, a broad role label, or learned roles from PCA and k-means. On a chronological test set (April–May 2018, 1,311 player-matches) the best model reaches a mean absolute error (MAE) of 10.01 passes against 10.63 for the season-to-date average. Role information lowers MAE by 0.09 to 0.13 passes (about 1%), with 95% bootstrap intervals below zero; learned roles do not beat the broad label. The broad-role gain replicates in 4 of 5 European leagues (2017-18) and survives monthly walk-forward refits, while the learned roles do not transfer. An ablation shows that the player's own passing history carries most of the signal. Negative binomial predictive distributions are close to calibrated; a Poisson model with the same features is badly overconfident (80% intervals cover 51.9%). A small historical demonstration shows forecasts and SIMULATED More/Less probabilities; no betting accuracy or profit is claimed.

## 1. Introduction and problem
Central question (PROJECT_DESCRIPTION): "This project studies whether player-role information improves forecasts of soccer passes attempted." The task is a count forecast per player-match, evaluated on point error, probability calibration and uncertainty, as the description requires.

## 2. Data
Source: Wyscout Soccer Match Event Dataset (Pappalardo et al., 2019; Figshare collection doi:10.6084/m9.figshare.c.4415000.v5), licensed CC BY 4.0. Counts follow Wyscout definitions, not sportsbook settlement rules.

- Cohort: one row per listed starting outfield player per match. 7,600 rows, 439 players, 380 matches, 20 teams, 11 Aug 2017 to 13 May 2018, derived from 643,150 raw events including 328,657 Pass events. All counts reconcile exactly with the description.
- Target: count of Wyscout Pass events (eventId 8), successful or not; 36,423 restart events (eventId 3) excluded. Mean 39.0, variance 450.0, variance/mean 11.5, no zeros.
- Exclusions: 760 goalkeeper starters. The 5 team-matches whose substitutions are encoded as 'null' did not need an audit because playing time is not used.
- 3-start rule: a row is evaluated only if the player has at least three earlier starts. This keeps 6,362 rows and removes 1,238 (1,129 train, 60 validation, 49 test); 66 players never become eligible. Missing history is never imputed as zero.
- Replication data (round 2 only): the 2017-18 seasons of Spain, Italy, Germany and France from the same Figshare collection, processed with the identical cohort rules. Germany has 306 matches (18 teams); Spain has 2 starter rows with zero passes, kept as genuine zeros.
- Latest-data check: the Figshare collection is still v5 (2020-01-28) and no erratum was found.

Figure 1 (`figures/fig01_target_distribution.png`): passes per player-match overall and by broad role; the right tail and the spread by role motivate an overdispersed count model.

## 3. Methods
**Features (pre-kickoff only).** Player season-to-date, last-3, last-5 and exponentially weighted (half-life 3 starts) pass means; number of earlier starts; team rolling passes (5 matches); passes the opponent allowed to the player's broad role (5 matches); home flag; rest days (clipped to 2–14). All use strictly earlier kickoffs per player and team; minutes and substitutions are not used.

**Role variants (same rows).** (a) no role; (b) broad label Defender/Midfielder/Forward; (c) learned role: each player's passing style in the training period (13 measures: shares of simple, high, head, cross, launch and smart passes, mean start x and y, mean |y−50|, mean length, mean forward progression, forward share, accuracy; pass volume deliberately excluded) is standardized, reduced by PCA to the components needed for 85% variance, and clustered by k-means with k chosen from 3 to 8 by silhouette. Scaler, PCA and k-means are fit once on training-period profiles (348 players) and applied forward using only earlier passes. Rows enter as 5 PC scores plus cluster dummies.

**Models.** Baselines: constant training mean, season-to-date mean, last-5 mean, KNN regressor (k = 80 chosen on validation). Main model: negative binomial (NB2) GLM fitted by maximum likelihood with a ridge or lasso penalty; penalty type and λ chosen by validation log score on a grid of 2 × 8. The dispersion α is about 0.10 for every variant.

**Evaluation.** Train up to 31 Jan 2018 (3,871 eligible rows), validate Feb–Mar (1,180), test Apr–May (1,311 rows, 68 matches). Final models are refit on train plus validation with the chosen settings and scored once on test. Metrics: MAE, RMSE, NB log score, central interval coverage (50/80/90%), randomized PIT, and for the simulated More/Less probability the Brier score, log loss and a reliability curve. Model differences use a match-block bootstrap over test matches (1,000 resamples, seed 42).

**Course alignment.**
| Technique used | Syllabus topic |
|---|---|
| NB GLM by maximum likelihood (dispersion α) | Parameter estimation; linear / logistic regression (GLM family) |
| Ridge and lasso penalties chosen on validation | Regularization |
| PCA on standardized passing profiles | PCA |
| k-means, k by silhouette | Clustering |
| KNN regressor baseline | Non-parametric methods / KNN |
| P(More) from the full NB predictive distribution (no decision rule applied) | Probabilistic prediction (supports Bayesian decision theory; no loss or decision rule scored) |
| Chronological holdout, match-block bootstrap CIs | Error estimation |
| MAE, RMSE, log score, PIT, coverage, Brier, reliability | Model goodness |
| Poisson vs NB likelihood comparison (round 2) | Parameter estimation; model goodness |
| Five-league replication, walk-forward refits, drop-one-group ablation (round 2) | Error estimation; model goodness |

## 4. Results
### 4.1 Learned roles
Five components explain 90.0% of the variance (PC1 42.0%, PC2 23.4%). k = 6 has the best silhouette (0.31). Hand-assigned cluster names: left-flank wide, short-pass circulator, deep long-ball distributor, right-flank wide, advanced creator, target / aerial forward. Figures 3 and 4 (`fig03_pca_scree_loadings.png`, `fig04_role_clusters.png`).

### 4.2 Test performance
| Model | MAE [95% CI] | RMSE | Log score | 80% cov. | 90% cov. |
|---|---|---|---|---|---|
| Constant mean | 16.27 [14.90, 17.72] | 21.45 | – | – | – |
| Season-to-date mean | 10.63 [9.68, 11.56] | 14.36 | – | – | – |
| Last-5 mean | 10.79 [9.79, 11.78] | 14.55 | – | – | – |
| KNN (k = 80) | 10.33 [9.53, 11.10] | 13.83 | – | – | – |
| NB GLM, no role (lasso) | 10.14 [9.34, 10.97] | 13.60 | 3.912 | 84.5% | 92.4% |
| NB GLM + broad role (lasso) | 10.01 [9.20, 10.84] | 13.45 | 3.901 | 84.6% | 92.3% |
| NB GLM + learned role (ridge) | 10.05 [9.25, 10.88] | 13.45 | 3.906 | 85.0% | 92.5% |

Source: `results/test_metrics_table.csv`, `results/metrics.json` `test.*`. Figure 5 (`fig05_model_comparison_mae.png`).

### 4.3 Central question
Paired MAE differences, match-block bootstrap 95% CI:
- broad role − no role: −0.13 [−0.25, −0.005]
- learned role − no role: −0.09 [−0.16, −0.006]
- learned role − broad role: +0.04 [−0.08, +0.16]
- NB no role − season-to-date mean: −0.49 [−0.92, −0.07]

Role information gives a small, consistent improvement (about 1% of MAE). The learned PCA + k-means roles show no detectable difference from the broad label. Most of the gain over the season average comes from the regularized GLM on history features, not from role.

### 4.4 Calibration and uncertainty
The randomized PIT histogram is close to flat (KS statistic 0.034 for the learned-role model). Central intervals over-cover slightly: 80% intervals contain 85.0% of outcomes and 90% intervals 92.5%, partly because discrete NB intervals include both endpoints. Figures 7 and 8.

### 4.5 Simulated More/Less demonstration
Line rule (decided before seeing outcomes): floor(season-to-date mean before kickoff) + 0.5. These lines are SIMULATED. On all test rows 47.0% went over the line. Brier scores: 0.232 (learned role), 0.230 (broad role), 0.233 (no role), against 0.25 for a constant 0.5. A pre-kickoff base-rate forecast (the train+validation over-rate, 0.501) also scores 0.250; the test over-rate used as an oracle constant scores 0.249. The gain is therefore about 0.02, modest (no interval computed). Demo table (13 May 2018, eight player-matches chosen without outcomes), from `results/demo_table.csv`:

| Player | Team | Opponent | Forecast | 80% PI | Sim. line | P(More) | Actual |
|---|---|---|---|---|---|---|---|
| A. Surman | AFC Bournemouth | Burnley | 51.7 | 30–75 | 52.5 | 0.44 | 55 |
| L. Milivojević | Crystal Palace | West Bromwich Albion | 53.1 | 31–77 | 43.5 | 0.68 | 61 |
| G. Xhaka | Arsenal | Huddersfield Town | 78.9 | 47–114 | 80.5 | 0.43 | 50 |
| J. Henderson | Liverpool | Brighton & Hove Albion | 88.7 | 54–128 | 75.5 | 0.64 | 124 |
| D. Blind | Manchester United | Watford | 60.6 | 36–88 | 57.5 | 0.52 | 48 |
| Azpilicueta | Chelsea | Newcastle United | 71.5 | 43–103 | 73.5 | 0.43 | 84 |
| A. Laporte | Manchester City | Southampton | 83.0 | 50–120 | 87.5 | 0.40 | 77 |
| T. Carroll | Swansea City | Stoke City | 48.6 | 29–71 | 43.5 | 0.58 | 94 |

Figure 10 (`fig10_demo_predictions.png`).

### 4.6 Round 2: robustness and generalisation
Round 1 settings were held fixed (same split dates, 3-start rule, role rules, 2 × 8 grid, bootstrap 1,000 resamples over matches, seed 42); every test period was scored once per model. G1, G2 and G3 were specified before running; G4 and G5 are exploratory.

**G1, cross-league replication** (`results/g1_replication_by_league.csv`, `fig15_g1_replication_forest.png`). The unchanged pipeline was run on each league's 2017-18 season from the same Figshare collection, each tuned on its own Feb–Mar and tested once on its own Apr–May.

| League | Test n | Season mean | NB no role | NB + broad | NB + learned | broad − none [95% CI] | learned − none [95% CI] |
|---|---|---|---|---|---|---|---|
| England | 1,311 | 10.63 | 10.14 | 10.01 | 10.05 | −0.129 [−0.251, −0.005] | −0.088 [−0.165, −0.006] |
| Spain | 1,666 | 9.68 | 9.42 | 9.26 | 9.38 | −0.167 [−0.266, −0.072] | −0.044 [−0.090, +0.004] |
| Italy | 1,661 | 10.90 | 11.01 | 10.91 | 10.92 | −0.100 [−0.190, −0.010] | −0.097 [−0.240, +0.037] |
| Germany | 1,081 | 10.36 | 10.56 | 10.55 | 10.64 | −0.009 [−0.065, +0.047] | +0.076 [+0.009, +0.151] |
| France | 1,522 | 9.96 | 9.96 | 9.85 | 9.95 | −0.117 [−0.215, −0.028] | −0.019 [−0.061, +0.024] |

The broad-role gain has a CI below zero in 4 of 5 leagues (all but Germany). The learned-role gain does not replicate: its CI is below zero only in England, it is worse than the broad label in Spain (+0.12 [+0.03, +0.21]) and France (+0.10 [+0.002, +0.20]), and worse than no role in Germany. Silhouette selects k = 5, 3, 3, 6 in Spain, Italy, Germany and France, so the learned partition is not stable across leagues. Negative result: in Italy and Germany the NB GLM does not beat the season-to-date mean (11.01 vs 10.90; 10.56 vs 10.36). Overdispersion holds everywhere (variance/mean 9.1 to 11.5).

**G2, Poisson vs negative binomial** (`results/g2_poisson_vs_nb.csv`, `fig11_g2_poisson_vs_nb.png`). With the same features and grid, Poisson point error is almost the same (broad role MAE 10.06 vs 10.01), but its predictive distribution is far too narrow: 80% intervals cover 51.9% (NB 84.6%), 90% intervals 62.5% (NB 92.3%), log score 4.78 vs 3.90, PIT KS 0.19 vs 0.04 with a U-shaped PIT. Modelling overdispersion matters more for probability quality than any feature group.

**G3, walk-forward refits** (`results/g3_walkforward_by_month.csv`, `fig14_g3_walkforward.png`). The role pipeline and GLMs were refit before each of Feb, Mar, Apr and May on all earlier data. Clean out-of-sample Apr–May: broad − none −0.13 [−0.25, −0.003]; learned − none −0.09 [−0.17, −0.004]; learned − broad +0.04 [−0.09, +0.16]. The round 1 conclusion holds.

**G4, subgroups (exploratory)** (`results/g4_heterogeneity.csv`, `fig12_g4_heterogeneity.png`). The gain is clearest for defenders (n = 549; broad −0.17 [−0.31, −0.02], learned −0.21 [−0.35, −0.07]); midfielders and forwards show no detectable gain. Eighteen intervals are shown, so about one may exclude zero by chance.

**G5, drop-one-group ablation (exploratory)** (`results/g5_ablation.csv`, `fig13_g5_ablation.png`), NB + broad role with penalty and λ fixed. Increase in test MAE when a group is removed: player passing history +2.00 [+1.62, +2.41]; opponent passes allowed +0.56 [+0.07, +1.02]; broad role +0.13 [+0.005, +0.25]; home and rest +0.05 [−0.12, +0.23]; team form −0.07 [−0.19, +0.07].

## 5. Discussion
The regularized NB GLM on pre-kickoff history is a clear improvement over simple averages, and its predictive distribution is usable for probability statements. Role adds little because a player's own passing history already encodes much of what a role implies about volume; the ablation quantifies this (2.00 passes for history vs 0.13 for role). The learned roles, built from style rather than volume, separate players sensibly (Figure 4) but do not add forecast skill beyond the three-way label, and they do not transfer across leagues. Simple, hand-made labels generalise better than the unsupervised partition here. Residuals by month and by role are in Figure 9; predicted vs actual in Figure 6.

## 6. Limitations
- The cohort conditions on the official starting XI, which is known only shortly before kickoff.
- One season per league; walk-forward refits were run (G3) but only within 2017-18.
- In Italy and Germany the model does not beat the season-to-date mean.
- A hierarchical / player random-effects model was not attempted before the round 2 cutoff.
- G4 and G5 are exploratory and have no multiple-testing correction.
- The role pipeline (scaler, PCA, k-means) is fit once on the whole training window, so the role features of early training rows use style information from later training matches. Validation and test rows are unaffected (confirmed by the Reviewer's perturbation test), so the headline comparison stands; an expanding-window refit would remove this.
- KNN and simple baselines give point forecasts only.
- A single k-means seed; only England clusters are named.
- Counts follow Wyscout definitions, not any sportsbook's settlement rules. More/Less lines are SIMULATED; we make no claim of betting accuracy, edge or profit.
- Implementation choices X-01 to X-05 (Runner RUN_REPORT §5) are not yet confirmed by the team.

## 7. Conclusion and extensions
Role information improves pass-count forecasts only slightly, but the broad-role gain is real: it survives walk-forward refits and replicates in 4 of 5 leagues. Learned roles match the broad label in England but do not transfer. Modelling overdispersion is essential for calibrated probabilities. Extensions: a hierarchical player random-effects model, causal (per-row) role refits, more seasons, a minutes-played model after auditing the 5 'null' substitution records, and scoring an explicit More/Less decision rule.

## References
- Pappalardo, L., Cintia, P., Rossi, A., Massucco, E., Ferragina, P., Pedreschi, D., and Giannotti, F. (2019). A public data set of spatio-temporal match events in soccer competitions. *Scientific Data*, 6, 236. doi:10.1038/s41597-019-0247-7.
- Pappalardo, L. and Massucco, E. Soccer match event dataset. Figshare collection, doi:10.6084/m9.figshare.c.4415000.v5. CC BY 4.0.

## Reproducibility
See README.md. Python 3.13, seed 42; the round 2 notebook (sections 1-18, five leagues) runs in about 7 minutes in a clean kernel.
