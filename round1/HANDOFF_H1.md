# HANDOFF PACKET H1 : Runner -> Documenter (and Reviewer)     Round 1     Date 2026-12-07

## 1. Status (one line)
Working model delivered: data audit reconciles exactly; baselines, KNN and three regularized negative binomial GLMs (no role / broad role / learned PCA+k-means role) evaluated once on Apr-May 2018 test; 10 charts, test predictions and demo table ready. Fast-track round for a same-day presentation.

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
| R-15 | Course alignment table, only techniques used (Instructor) | Both | Runner part Done | RUN_REPORT §8 |
| R-16 | 4-5 min deck for 4 presenters, .docx script (D-02, D-05) | Documenter | Open | n/a |
| R-17 | Attribution: Pappalardo & Massucco, CC BY 4.0, Wyscout definitions (Quality Notes) | Documenter | Open | cite: Pappalardo et al., Sci Data 6:236 (2019); Figshare 10.6084/m9.figshare.c.4415000.v5 |
| R-18 | Latest-data check before modeling (D-06) | Runner | Done | RUN_REPORT §2 |

## 4. Artifacts delivered
- `notebook.ipynb`: full experiment, executed in a clean kernel via nbconvert (76.5 s, 0 errors). Built from `notebook_src.py` by `build_nb.py`.
- `src/data.py, features.py, roles.py, models.py`: cohort, features, role pipeline, models and metrics.
- `results/metrics.json`: single source of every number (143 keys). Written by the last notebook cell.
- `results/predictions_test.csv`: one row per test player-match, all model forecasts, 80% PI, simulated line, P(More), simulated=True.
- `results/demo_table.csv`: 8 named demo rows (13 May 2018).
- `results/test_metrics_table.csv`, `bootstrap_mae.csv`, `tuning_*.csv`, `coefficients_nb_*.csv`, `pca_loadings.csv`, `cluster_centroids_z.csv`, `learned_vs_broad_role.csv`, `reliability_p_over.csv`, `rows_lost_by_team.csv`, `rows_lost_by_player.csv`.
- `figures/fig01..fig10*.png`: 1920x1080, generated in notebook §11.
- `audit/audit.py`, `audit/audit_output.txt`: the first standalone data audit.
- `env.txt`, `requirements.txt`, `RUN_REPORT.md`, `DECISIONS_LOG.md`, this file.

## 5. Deviations from PROJECT_DESCRIPTION
None from the description. Implementation choices not covered by a decision are listed as X-01..X-05 in RUN_REPORT §5 for the user and Reviewer.

## 6. Open questions and blockers for the user
- Confirm the X-01..X-05 implementation choices (can wait for round 2).
- Slide count and deadline are not given; the Documenter proposes them (presentation is today).

## 7. Change Requests to another agent
- Documenter: every number on slides must come from `results/metrics.json` or a `results/*.csv`. Acceptance: NUMBER_PROVENANCE.md maps each slide number to a key.
- Documenter: label all More/Less lines "SIMULATED"; state T9 (lineups known only shortly before kickoff) and T10 (no betting accuracy/profit claim). Acceptance: text present on the demo slide.
- Documenter: report the central-question result honestly. Role info helps slightly (broad −0.13 MAE, learned −0.09 MAE vs no role, both CIs below 0), and learned roles do not beat the broad label (+0.04, CI spans 0).

## 8. First things the next agent must do
1. Read RUN_REPORT.md §3 (headline results) and §8 (course alignment).
2. Use figures fig05 (central question), fig04 (learned roles), fig07/fig08 (calibration) and fig10 (demo) as the core slides.
3. Plan a 4:30 deck for 4 presenters from these artifacts only.
