# HANDOFF PACKET H1 : Runner -> Documenter (and Reviewer)     Round 2     Date 2026-12-07

## 1. Status (one line)
Round 2: review fixes F1-01, F1-02, F1-03, F1-04, F1-05 done; graduate-level analyses G1-G5 done (cross-league replication, Poisson vs NB, walk-forward, subgroup effects, ablation). All round 1 numbers unchanged. Player random effects not attempted (cutoff).

## 2. Decisions Log (full, cumulative)
| ID | Question | Answer (user's words) | Date | Affects |
|---|---|---|---|---|
| D-01 | Output form | Running model with charts and real predictions (PROJECT_BRIEF) | pre-2026-12-07 | R-13, R-14 |
| D-02 | Documentation form | Markdown report + Jupyter notebook; PowerPoint deck; speaking script .docx split among 4 (PROJECT_BRIEF) | pre | R-16 |
| D-03 | Platform | Three Claude Projects, max 3 review rounds (PROJECT_BRIEF) | pre | all |
| D-04 | Instructor expectation | Make clear which ML/PR techniques and how applied; room for extensions (PROJECT_BRIEF) | pre | R-15 |
| D-05 | Time limit | 4 to 5 min, target 4:30, 4 presenters (PROJECT_BRIEF) | pre | R-16 |
| D-06 | Data | User uploads data; Runner checks for newer data, no switch without approval (PROJECT_BRIEF) | pre | R-18 |
| D-07 | Runner proposals | Split dates, extra features, distribution, PCA/clustering, simulated-line rule need approval (PROJECT_BRIEF) | pre | R-08..R-11 |
| D-08 | Chronological split | "1b": train ≤ 2018-01-31, validate Feb-Mar 2018, test Apr-May 2018 | 2026-12-07 | R-09, R-11, T4 |
| D-09 | Extra features | "2 all": player rolling/expanding/EWM passes, earlier starts, team rolling passes, opponent passes allowed by broad role, was_home, rest days; no minutes/subs | 2026-12-07 | R-03, R-04, R-12 |
| D-10 | Predictive distribution | "3a": negative binomial GLM, ridge/lasso tuned on validation | 2026-12-07 | R-07, T5 |
| D-11 | Learned roles | "4ok": train-period profiles, standardize, PCA 85%, k-means k 3-8 by silhouette, fit once on train | 2026-12-07 | R-08, T3 |
| D-12 | Simulated line | "5 A": season-to-date mean before kickoff, rounded to nearest .5 | 2026-12-07 | R-10, T8 |
| D-13 | Libraries | "6A": scikit-learn and statsmodels allowed | 2026-12-07 | R-07, R-08 |
| D-14 | Uncertainty | "7A": block bootstrap over test matches, 1,000 resamples, seed 42 | 2026-12-07 | R-11 |
| D-15 | KNN baseline | "8A": add KNN regressor | 2026-12-07 | R-06 |
| D-16 | Output location | "9 - commit and event push it right away": write to round1/, commit and push | 2026-12-07 | delivery |
| D-17 | Priority | "Main concern is to create the presentation and within 3 hour even though project is little broken thats fine, but we need to let them know what we have done and small working model with their test results" | 2026-12-07 | R-16, scope |
| D-18..D-22 | Documenter defaults (slides, speaker split, theme, pace, report structure) | logged by the Documenter in HANDOFF_H2 | 2026-12-07 | R-16 |
| D-23 | Accept Documenter defaults D-18..D-22 (REVIEW_R1 Q1) | "yes keep all but make project better it looks like very simple , I need graduate level project findings" (read as yes) | 2026-12-07 | R-16 |
| D-24 | Accept Runner choices X-01..X-05 (Q2) | same message (read as yes) | 2026-12-07 | R-08 |
| D-25 | Simulated line: keep floor(season mean)+0.5 or true nearest 0.5 (Q3) | same message, "keep all" = keep floor(season-to-date mean) + 0.5, no pushes | 2026-12-07 | R-10, T8 |
| D-26 | Apply the five safe review fixes (Q4) | same message (read as all) | 2026-12-07 | F1-01..F1-05 |
| D-27 | Graduate-level findings | "make project better it looks like very simple , I need graduate level project findings"; analyses G1-G5 from REVIEW_R1, round 1 settings fixed, hand off by 5:15 PM PT | 2026-12-07 | R-09, R-11 |

## 3. Requirements Checklist (full, cumulative)
| Req | Requirement (source) | Owner | Status | Evidence |
|---|---|---|---|---|
| R-01 | EPL 2017-18 starter outfield rows, 7,600 (Description, Number of Rows) | Runner | Done | `data.rows`=7600, `data.players`=439, `data.matches`=380, `data.teams`=20 |
| R-02 | Target eventId 8, eventId 3 excluded (Description) | Runner | Done | `data.pass_events_eventId8`=328657; `src/data.py` |
| R-03 | Pre-kickoff information only (Description p2) | Runner | Done | RUN_REPORT §4 T1/T2; notebook §2 assert |
| R-04 | Historical player and opponent features (Description p1) | Runner | Done | `features.sets` |
| R-05 | ≥3 earlier starts; no zero imputation (Quality Notes) | Runner | Done | `rows.eligible_total`=6362, `rows.lost_3start_total`=1238 |
| R-06 | Historical baselines (Description p2) | Runner | Done | `test.season_mean.*`, `test.last5_mean.*`, `test.train_mean.*`, `test.knn.*` |
| R-07 | Regularized statistical models (Description p2) | Runner | Done | `tuning.nb_*`, `test.nb_*` |
| R-08 | Role features via PCA + clustering from earlier passes (Description p2) | Runner | Done | `roles.*`, fig03, fig04 |
| R-09 | Chronological test; error, calibration, uncertainty (Description p2) | Runner | Done | `test.*.mae/rmse/nll/coverage_*/pit_ks_stat`, fig07, fig08 |
| R-10 | Demo with SIMULATED More/Less, no market/profit claim (Description p2) | Both | Done (Runner part) | `results/demo_table.csv`, fig10, `sim.*` |
| R-11 | With vs without role, same rows and budget (Description p2) | Both | Done (Runner part) | `compare.*` |
| R-12 | 'null' substitutions audited if playing time used (Quality Notes) | Runner | Done: not triggered (no playing time used); 5 records listed | `data.null_substitution_team_matches`=5 |
| R-13 | Charts (User D-01) | Runner | Done | figures/fig01..fig10 |
| R-14 | Concrete test predictions, table + charts (D-01) | Runner | Done | `results/predictions_test.csv` (1,311 rows), fig06, fig10 |
| R-15 | Course alignment table, only techniques used (Instructor) | Both | Runner part Done (F1-04: "Probabilistic prediction") | RUN_REPORT §8 |
| R-16 | 4-5 min deck for 4 presenters, .docx script (D-02, D-05) | Documenter | Open | n/a |
| R-17 | Attribution: Pappalardo & Massucco, CC BY 4.0, Wyscout definitions (Quality Notes) | Documenter | Open | cite: Pappalardo et al., Sci Data 6:236 (2019); Figshare 10.6084/m9.figshare.c.4415000.v5 |
| R-18 | Latest-data check before modeling (D-06) | Runner | Done | RUN_REPORT §2 |
| R-19 | G1 cross-league replication (REVIEW_R1, D-27) | Runner | Done | `replication.<league>.*`, fig15, RUN_REPORT §9 |
| R-20 | G2 Poisson vs NB (REVIEW_R1, D-27) | Runner | Done | `test.poisson_*`, fig11 |
| R-21 | G3 walk-forward refits (REVIEW_R1, D-27) | Runner | Done | `walkforward.*`, fig14 |
| R-22 | G4 subgroup role effects (REVIEW_R1, D-27) | Runner | Done | `g4.*`, fig12 |
| R-23 | G5 feature-group ablation (REVIEW_R1, D-27) | Runner | Done | `ablation.*`, fig13 |

## 4. Artifacts delivered
- `notebook.ipynb`: full experiment sections 1-18, executed in a clean kernel via nbconvert (about 7 min, 0 errors). Built from `notebook_src.py` by `build_nb.py`. Needs events/matches files for all five leagues.
- `src/data.py, features.py, roles.py, models.py`: cohort, features, role pipeline, models and metrics.
- `results/metrics.json`: single source of every number. Written by the last notebook cell (§18).
- `results/predictions_test.csv`: one row per test player-match, all model forecasts, 80% PI, simulated line, P(More), simulated=True.
- `results/demo_table.csv`: 8 named demo rows (13 May 2018).
- `results/test_metrics_table.csv`, `bootstrap_mae.csv`, `tuning_*.csv`, `coefficients_nb_*.csv`, `pca_loadings.csv`, `cluster_centroids_z.csv`, `learned_vs_broad_role.csv`, `reliability_p_over.csv`, `rows_lost_by_team.csv`, `rows_lost_by_player.csv`.
- `figures/fig01..fig10*.png`: 1920x1080, generated in notebook §11 (fig04 regenerated for F1-05: 15 pt legend).
- NEW `figures/fig11_g2_poisson_vs_nb.png` (§13), `fig12_g4_heterogeneity.png` (§14), `fig13_g5_ablation.png` (§15), `fig14_g3_walkforward.png` (§16), `fig15_g1_replication_forest.png` (§17).
- NEW `results/g1_replication_by_league.csv`, `g2_poisson_vs_nb.csv`, `g3_walkforward_by_month.csv`, `g4_heterogeneity.csv`, `g5_ablation.csv`; `src/pipeline.py` (league-generic pipeline); `metrics.json` now 414 keys (all round 1 keys identical).
- `audit/audit.py`, `audit/audit_output.txt`: the first standalone data audit.
- `env.txt`, `requirements.txt`, `RUN_REPORT.md`, `DECISIONS_LOG.md`, this file.

## 5. Deviations from PROJECT_DESCRIPTION
- D-25 (F1-02): simulated line implemented as floor(season-to-date mean) + 0.5 (nearest half-integer, no pushes) where D-12 said "rounded to nearest .5"; confirmed by the user.
- D-27: round 2 adds analyses on France, Germany, Italy and Spain 2017-18 from the same Figshare collection. The headline model and all slides' round 1 numbers remain EPL 2017-18 as the description defines; the other leagues are a replication check only.
- X-01..X-05 accepted by the user (D-24).

## 6. Open questions and blockers for the user
- None blocking. Player random effects (hierarchical model) not attempted before the cutoff.

## 7. Change Requests to another agent
Fix-round items for the Documenter (from REVIEW_R1 routing):
- F1-01: REPORT §4.5 add base-rate references: `sim.base_rate.brier` = 0.250 (train+val over-rate 0.501, the honest pre-kickoff reference) and `sim.base_rate_test_oracle.brier` = 0.249 (test over-rate, oracle). Acceptance: both keys in NUMBER_PROVENANCE.
- F1-03: one sentence in REPORT §6 (same wording as RUN_REPORT §4 T3).
- F1-04: "Probabilistic prediction" replaces "Bayesian decision (partial)" on slide 3, slide 13, REPORT §3 (RUN_REPORT §8 now uses it).
- F1-05: re-embed the new fig04 on slide 4.
- D-27: graduate findings. Suggested single timed slide: fig15 (G1 forest plot) with the 4-point summary from RUN_REPORT §9 "What these add up to"; backup slides fig11 (G2), fig13 (G5), fig14 (G3), fig12 (G4). Every new number from `metrics.json` keys `replication.*`, `test.poisson_*`, `walkforward.*`, `ablation.*`, `g4.*`. Keep talk 4:15-4:45. Report negative results as stated (learned roles do not replicate; NB does not beat the season mean in Italy and Germany). G4 and G5 must be called exploratory.

## 8. First things the next agent must do
1. Read RUN_REPORT.md §9 (round 2 findings) and the "What these add up to" list.
2. Re-embed fig04; add fig15 as the one new timed slide; move fig11-fig14 to backup.
3. Re-time the script and update NUMBER_PROVENANCE.md with the new keys.
