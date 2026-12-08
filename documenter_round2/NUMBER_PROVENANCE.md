# NUMBER_PROVENANCE (Documenter round 1)
Locations: D = presentation.pptx slide N (B = backup), S = SCRIPT.docx slide section N or Q&A / cheat sheet (CS), R = REPORT.md section, N = notebook_documented.ipynb markdown. M = results/metrics.json key.

| Number as written | Where | Source |
|---|---|---|
| 7,600 rows; 439 players; 380 matches; 20 teams | D2, S2, CS, R2 | M data.rows, data.players, data.matches, data.teams; PROJECT_DESCRIPTION "Number of Rows" |
| 643,150 events; 328,657 passes | R2, N | M data.raw_event_rows, data.pass_events_eventId8 |
| 36,423 eventId 3 excluded | R2 | M data.restart_events_eventId3_excluded |
| 760 goalkeeper starters | R2 | M data.goalkeeper_starters_excluded |
| 5 'null' substitution team-matches | D8, R2, R7, Q&A | M data.null_substitution_team_matches; PROJECT_DESCRIPTION quality notes |
| mean 39.0; variance 450.0; 11.5× | D2, S2 ("about eleven times"), CS, R2, N | M data.target_mean, data.target_var, data.target_var_over_mean |
| 6,362 eligible; 1,238 lost | D2, S2, CS, R2, N, Q&A | M rows.eligible_total, rows.lost_3start_total |
| 1,129 / 60 / 49 lost by split; 66 never eligible | R2 | M rows.lost_3start.train/val/test, rows.lost_3start_players_never_eligible |
| 3,871 / 1,180 / 1,311 eligible rows; 68 test matches | D2, CS, R3, D5 | M rows.eligible.train/val/test, test.matches |
| train ≤ 31 Jan 2018, val Feb–Mar, test Apr–May | D2, S2, R3 | M config.train_end, config.val_end; DECISIONS_LOG D-08 |
| 13 style measures | D4, S4, R3 | RUN_REPORT §5 X-01 (count of listed measures) |
| 5 PCs; 90% (90.0%) variance; PC1 42.0%, PC2 23.4% | D4, S4, CS, R4.1 | M roles.pca_components, roles.pca_explained_variance_cum (0.8997), roles.pca_explained_variance |
| 85% target | D (backup fig03), R3, Q&A | DECISIONS_LOG D-11 |
| k = 6; silhouette 0.31; k range 3–8 | D4, CS, R4.1, Q&A | M roles.k, roles.silhouette_by_k["6"] (0.308) |
| 348 players profiled | D4, CS, R3 | M roles.players_profiled_train |
| six cluster names | D4, S4, R4.1 | M roles.cluster_labels |
| KNN k = 80 | D3, D5 (fig), B9, R3 | M tuning.knn.k |
| α ≈ 0.099 / about 0.10 | R3, Q&A | M model.nb_*.alpha_dispersion |
| MAE 16.27, 10.63, 10.79, 10.33, 10.14, 10.01, 10.05 | D5 (fig05), B9, S5 ("about 10.6", "10.1"), CS, R4.2 | M test.{train_mean,season_mean,last5_mean,knn,nb_no_role,nb_broad_role,nb_learned_role}.mae |
| MAE 95% CIs | B9, R4.2 | M test.*.mae_ci95 |
| RMSE values | B9, R4.2 | M test.*.rmse |
| log score 3.912 / 3.901 / 3.906 | B9, R4.2 | M test.nb_*.nll |
| −0.13 [−0.25, −0.005] | D5, S5, CS, R4.3, N, Q&A | M compare.nb_broad_role_minus_nb_no_role.mae.point, .ci95 |
| −0.09 [−0.16, −0.006] | D5, S5, CS, R4.3, N | M compare.nb_learned_role_minus_nb_no_role.mae.* |
| +0.04 [−0.08, +0.16] | D5, CS, R4.3, N, Q&A | M compare.nb_learned_role_minus_nb_broad_role.mae.* |
| −0.49 [−0.92, −0.07] | R4.3 | M compare.nb_no_role_minus_season_mean.mae.* |
| "about 1%" | D5, S5, R4.3, Q&A | derived: 0.09 to 0.13 / 10.14 = 0.9% to 1.3% |
| "about 1.6 passes" interval width | N (§7 reading) | derived: M test.nb_no_role.mae_ci95 (10.97 − 9.34) |
| 85.0% (80% PI), 92.5% (90% PI) | D6, S6 ("eighty-five percent"), CS, R4.4, B9 | M test.nb_learned_role.coverage_80, coverage_90 |
| 84.5/92.4, 84.6/92.3 | B9, R4.2 | M test.nb_no_role.coverage_*, test.nb_broad_role.coverage_* |
| "other NB variants within 1 point" | D6 | M test.nb_*.coverage_80 range 84.5–85.0 |
| PIT KS 0.034 | D6, CS, R4.4 | M test.nb_learned_role.pit_ks_stat |
| Brier 0.232 / 0.230 / 0.233; 0.25 | D7, S7, CS, R4.5, N, Q&A | M sim.nb_learned_role.brier, sim.nb_broad_role.brier, sim.nb_no_role.brier, sim.constant_0.5.brier |
| 47.0% over the line | CS, R4.5 | M sim.test_share_actual_over |
| Henderson 89 (88.7) → 124, P(More) 0.64, line 75.5 | D7, S7, CS, B10, R4.5 | results/demo_table.csv row J. Henderson |
| Other demo rows | B10, R4.5 | results/demo_table.csv |
| 1,000 resamples, seed 42 | B9, R3 | M bootstrap.n_resamples, config.seed |
| 76.5 s runtime; Python 3.13 | R Reproducibility, README | M runtime_seconds_notebook, env.python |
| Timing 4:29, 583 words, 130 wpm | S cover | script.json word counts; ROLE_DOCUMENTER addendum (130 wpm) |

## Round 2 additions (source: runner round 2 results/metrics.json, M2; all round 1 keys unchanged except runtime)
Round 2 deck numbering: slides 1–9 timed, 10–18 backup. Round 1 rows above refer to round 1 slide numbers; in round 2, old slide 6 (calibration) moved to backup 14, old 7 → 8, old 8 → 9, old backups 9–13 → 10–13 and 18.

| Number as written | Where | Source |
|---|---|---|
| 4 of 5 leagues (broad CI < 0) | D6, S6, CS, R4.6, N | M2 replication.<league>.compare.nb_broad_role_minus_nb_no_role.mae.ci95 (upper < 0 for England, Spain, Italy, France) |
| 1 of 5 leagues (learned CI < 0) | D6, R4.6 | M2 replication.<league>.compare.nb_learned_role_minus_nb_no_role.mae.ci95 |
| League table (test n, MAEs, Δ and CIs) | B15, R4.6 | M2 replication.<league>.rows.eligible.test, test.*.mae, compare.*; results/g1_replication_by_league.csv |
| Spain +0.12 [+0.03, +0.21]; France +0.10 [+0.002, +0.20] (learned − broad) | R4.6 | M2 replication.{Spain,France}.compare.nb_learned_role_minus_nb_broad_role.mae.* |
| k = 5, 3, 3, 6 | R4.6, Q&A | M2 replication.{Spain,Italy,Germany,France}.roles.k |
| Italy 11.01 vs 10.90; Germany 10.56 vs 10.36 | D6, D9, S6, CS, Q&A, R4.6 | M2 replication.{Italy,Germany}.test.nb_no_role.mae, test.season_mean.mae |
| var/mean 9.1 to 11.5 | R4.6 | M2 replication.<league>.target_var_over_mean |
| Germany 306 matches, Spain 2 zeros | R2 | M2 replication.Germany.matches, replication.Spain.target_zeros |
| 84.6% vs 51.9%; "fifty-two percent" | D7, S7, CS, Q&A, R4.6, N | M2 test.nb_broad_role.coverage_80, test.poisson_broad_role.coverage_80 |
| 92.3% vs 62.5% | R4.6 | M2 test.nb_broad_role.coverage_90, test.poisson_broad_role.coverage_90 |
| PIT KS 0.04 vs 0.19 | D7, R4.6, N | M2 test.nb_broad_role.pit_ks_stat (0.037), test.poisson_broad_role.pit_ks_stat (0.192) |
| log score 3.90 vs 4.78 | Q&A, R4.6 | M2 test.nb_broad_role.nll, test.poisson_broad_role.nll |
| MAE 10.01 vs 10.06 | D7, Q&A, R4.6, N | M2 test.nb_broad_role.mae, test.poisson_broad_role.mae |
| Walk-forward −0.13 [−0.25, −0.003]; −0.09 [−0.17, −0.004]; +0.04 [−0.09, +0.16] | D6, S6, CS, Q&A, R4.6, N | M2 walkforward.apr_may_clean.*.mae |
| Ablation +2.00 [+1.62, +2.41]; +0.56 [+0.07, +1.02]; +0.13 [+0.005, +0.25]; +0.05; −0.07 | D6, S6 ("two passes"), CS, Q&A, R4.6, N | M2 ablation.drop_*.delta_mae |
| Defenders −0.17 [−0.31, −0.02], −0.21 [−0.35, −0.07]; n = 549 | B17, Q&A, R4.6, N | M2 g4.role.Defender.*.mae; results/g4_heterogeneity.csv |
| 18 intervals | B17, R4.6, N | RUN_REPORT round 2 §9 G4 |
| Base rate 0.501 → Brier 0.250; oracle 0.249 (F1-01) | B14, R4.5 | M2 sim.base_rate.train_val_over_rate, sim.base_rate.brier, sim.base_rate_test_oracle.brier |
| KNN 10.3 (spoken) | S5 | M test.knn.mae |
| Timing 4:35, 594 words | S cover | build/script2.json word counts |
