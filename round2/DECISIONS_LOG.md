# Decisions Log (Runner, rounds 1-2) — continues D-01..D-07 from PROJECT_BRIEF.md
| ID | Question | Answer (user's words) | Date | Affects |
|---|---|---|---|---|
| D-08 | Chronological split | "1b" = train to 2018-01-31, validate Feb-Mar 2018, test Apr-May 2018 (eligible rows 3,871/1,180/1,311) | 2026-12-07 | R-09, R-11, T4 |
| D-09 | Extra features | "2 all" = player rolling/expanding/EWM passes, earlier starts, team rolling passes, opponent passes allowed by broad role, was_home, rest days; no minutes/subs | 2026-12-07 | R-03, R-04, R-12, T1, T2 |
| D-10 | Predictive distribution | "3a" = Negative binomial GLM with ridge/lasso tuned on validation | 2026-12-07 | R-07, R-09, T5 |
| D-11 | Learned role pipeline | "4ok" = train-period pass profiles, standardise, PCA 85% variance, k-means k 3-8 by silhouette, fit once on train, broad-role default for unseen players | 2026-12-07 | R-08, T3, T6 |
| D-12 | Simulated line rule | "5 A" = player's season-to-date mean passes before kickoff, rounded to nearest .5 | 2026-12-07 | R-10, T8 |
| D-13 | Libraries | "6A" = scikit-learn and statsmodels allowed for PCA, k-means, NB GLM | 2026-12-07 | R-07, R-08 |
| D-14 | Uncertainty on comparison | "7A" = block bootstrap over test matches, 1,000 resamples, seed 42 | 2026-12-07 | R-09, R-11 |
| D-15 | Non-parametric baseline | "8A" = add KNN regressor on history features | 2026-12-07 | R-06, R-15 |
| D-16 | Output location | "9 - commit and event push it right away" = write bundle to round1/, commit and push to remote | 2026-12-07 | delivery |
| D-17 | Priority | "Main concern is to create the presentation and within 3 hour even though project is little broken thats fine, but we need to let them know what we have done and small working model with their test results" | 2026-12-07 | scope |
| D-18..D-22 | Documenter defaults (slides, speaker split, theme, pace, report structure) | logged by the Documenter in HANDOFF_H2 | 2026-12-07 | R-16 |
| D-23 | Accept Documenter defaults D-18..D-22 (REVIEW_R1 Q1) | "yes keep all but make project better it looks like very simple , I need graduate level project findings" (read as yes) | 2026-12-07 | R-16 |
| D-24 | Accept Runner choices X-01..X-05 (Q2) | same message (read as yes) | 2026-12-07 | R-08 |
| D-25 | Simulated line: keep floor(season mean)+0.5 or true nearest 0.5 (Q3) | same message, "keep all" = keep floor(season-to-date mean) + 0.5, no pushes | 2026-12-07 | R-10, T8 |
| D-26 | Apply the five safe review fixes (Q4) | same message (read as all) | 2026-12-07 | F1-01..F1-05 |
| D-27 | Graduate-level findings | "make project better it looks like very simple , I need graduate level project findings"; analyses G1-G5 from REVIEW_R1, round 1 settings fixed, hand off by 5:15 PM PT | 2026-12-07 | R-09, R-11 |
