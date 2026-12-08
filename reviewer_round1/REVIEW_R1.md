# REVIEW R1     Verdict: APPROVE (no Blocker, no Major; 7 Minor, 2 Nit open)     2026-12-07

Bottom line for the deadline (6:30 PM PT): the deck, script and report can be presented as they are. Every number on the timed slides was reproduced from a clean re-run of the notebook. No finding below blocks the presentation. The Minor findings are optional improvements; section "Deadline triage" says which ones are safe to apply before about 5:30 PM PT.

## Scope reviewed
- Runner round 1: `runner_bundle_round1.zip` contents (notebook.ipynb, notebook_src.py, src/*.py, results/*, figures/fig01..fig10, RUN_REPORT.md, HANDOFF_H1.md, DECISIONS_LOG.md, env.txt, audit/).
- Documenter round 1: `documenter_bundle_round1.zip` contents as of 23:45 UTC (presentation.pptx + .pdf, SCRIPT.docx, REPORT.md, NUMBER_PROVENANCE.md, notebook_documented.ipynb, HANDOFF_H2.md, build/). A citation fix was reported in progress in the Documenter thread; this review covers the files as they stood at 23:45 UTC.
- Against: PROJECT_DESCRIPTION (1).pdf, PROJECT_BRIEF.md (R-01..R-18, T1..T10, required charts), ROLE_REVIEWER.md, COURSE_AND_INSTRUCTOR_NOTES.md.

## What was re-executed and what could not be
- **Clean-kernel re-run: done.** `notebook.ipynb` executed with nbconvert in a fresh venv (Python 3.13.18, numpy 2.5.5, pandas 3.1.2, sklearn 1.9.1, statsmodels 0.15.0, scipy 1.18.1, matplotlib 3.11.2; env.txt has numpy 2.5.3 / pandas 3.0.5, patch-level differences only) on the user's raw files (events_England.json 188,888,614 bytes, same size as RUN_REPORT §2). Runtime 85 s, 0 errors.
- **metrics.json comparison: 210 of 210 leaf values identical** (tolerance 1e-6 relative); the only difference is `runtime_seconds_notebook` (76.5 vs 79.6 s). All 16 `results/*.csv` files are byte-identical (md5) to the Runner's. Headline comparison (with vs without role) therefore reproduces exactly.
- **Leakage perturbation test: done** (`reviewer/round1/leak_perturbation_test.py`). For cut days 2018-02-03, 2018-04-07 and 2018-05-13, every match on or after the cut day (including all same-day fixtures) had its target, team pass totals and pass-event coordinates and subtypes replaced with random values; the full feature and learned-role pipeline was rebuilt. Result: all features (player rolling / EWM / season means, earlier-start count, team rolling, rest days, opponent-allowed, PC scores, cluster) of every row before the cut AND of every row on the cut day itself are unchanged, and the fitted scaler / PCA / k-means are identical. This proves T1 (no same-match information), T2 (no same-day or future information) and T3 (role pipeline unaffected by val/test data).
- Cut day 2017-10-21 (inside training): history features unchanged, but PC scores and clusters of earlier training rows change, because the role pipeline is fit once on the whole training window. See F1-03 (Minor, no effect on validation or test).
- Notebook integrity: SHA-256 over code-cell sources + outputs is identical between the Runner notebook and `notebook_documented.ipynb` (13 code cells each; the documented copy has 7 extra markdown cells). Confirms HANDOFF_H2 §4.
- Not independently re-fetched: the Figshare version check (R-18) and the Sci Data DOI. I relied on the Runner's cited sources (RUN_REPORT §2); the citation text is consistent with them.
- Not checked: the deck in PowerPoint itself (reviewed via python-pptx text extraction and the PDF render).

## Checklist results
| Item | Result | One line |
|---|---|---|
| A. Requirement coverage | pass | R-01..R-18 all have evidence (table below). |
| B. Methodology | pass | Chronological split, tuning on Feb–Mar only, test scored once, same rows and same 2×8 grid for all role variants, baselines + KNN, bootstrap CIs. One within-train look-ahead in the role transform (F1-03, Minor). |
| C. Reproducibility | pass | Clean run reproduces all 210 metric values and all CSVs exactly. |
| D. Claim-evidence | pass | 40+ numbers checked against metrics.json / demo_table.csv (list below); all match. NUMBER_PROVENANCE.md keys exist and point to the right values. |
| E. Cross-artifact consistency | pass | Report, slides, script and cheat sheet agree on every number and name checked; notebook code unchanged. One citation wording nit (F1-08). |
| F. Presentation | pass | 8 timed slides; 583 words = 4:29 at 130 wpm; per presenter 1:07 / 1:07 / 1:08 / 1:08 (spread 2%); every timed slide has a script section and the slide numbers match. One figure legend is small (F1-05). |
| G. Writing and citations | pass | Only two references, both real and relevant; limitations stated; no overclaiming beyond F1-04. |
| H. Honesty | pass | Negative result (learned roles do not beat broad label) on slide 5 and in the script; over-coverage disclosed; unfinished work listed. One interpretation of D-12 not logged as a deviation (F1-02). |

### Script timing (130 wpm, words counted from SCRIPT.docx / build/script.json, hand-offs included)
| Presenter | Slides | Words | Time |
|---|---|---|---|
| Krupen Vekariya | 1–2 | 145 | 1:07 |
| Rohil Gajjar | 3–4 | 144 | 1:07 |
| Viren Kadam | 5–6 | 147 | 1:08 |
| Varun Manik | 7–8 | 147 | 1:08 |
| Total | 1–8 | 583 | 4:29 (inside 4:15–4:45) |

## Seeded requirements R-01..R-18
| Req | Result | Evidence |
|---|---|---|
| R-01 cohort 7,600 | pass | re-run `data.rows`=7600, players 439, matches 380, teams 20; audit assert in §1 |
| R-02 target eventId 8, eventId 3 excluded | pass | `data.pass_events_eventId8`=328657; `src/data.py` pass_table filters eventId 8 only; 36,423 eventId 3 excluded |
| R-03 pre-kickoff only | pass | perturbation test (above) |
| R-04 player and opponent history features | pass | `features.add_features`: p_mean_*, p_ewm, team_roll5, opp_allowed_role |
| R-05 ≥3 earlier starts, no zero imputation | pass | `eligible = p_n_prior >= 3`; 6,362 eligible; `features.filled_missing` all 0 |
| R-06 baselines | pass | constant, season-to-date, last-5, KNN k=80 |
| R-07 regularized models | pass | NB2 GLM, ridge/lasso × 8 λ, chosen by validation log score |
| R-08 PCA + clustering roles | pass | 5 PCs (0.900 cum.), k=6 (silhouette 0.308), fig03, fig04 |
| R-09 chronological test, error / calibration / uncertainty | pass | MAE, RMSE, NB log score, 50/80/90% coverage, PIT KS, Brier, reliability |
| R-10 demo, simulated, no profit claim | pass | slide 7 "LINES ARE SIMULATED", `simulated=True` in all 1,311 rows and 8 demo rows, slide 8 no-profit line |
| R-11 with vs without role, same rows and budget | pass | three sets on identical E rows, same grid; paired match-block bootstrap |
| R-12 'null' substitutions | pass (not triggered) | no minutes / subs used; 5 records listed |
| R-13 charts | pass | fig01..fig10 exist and map 1:1 to required charts 1–10 |
| R-14 concrete predictions | pass | predictions_test.csv 1,311 rows with all required columns; demo table 8 named rows; fig10 |
| R-15 course alignment table | pass with note | lists only techniques run, but "Bayesian decision theory (partial)" is a stretch (F1-04) |
| R-16 4–5 min deck, 4 presenters, .docx | pass | 4:29; balanced; SCRIPT.docx present |
| R-17 attribution | pass | Pappalardo & Massucco Figshare DOI, Sci Data 6:236, CC BY 4.0, "counts follow Wyscout definitions" on slide 8 and report |
| R-18 data currency | pass (not re-fetched) | RUN_REPORT §2: collection still v5, no errata |

## Traps T1..T10
| Trap | Result | Evidence |
|---|---|---|
| T1 same-match info | pass | perturbation test: cut-day rows unchanged when their own match is randomized |
| T2 strictly earlier / ties | pass | perturbation test with same-day fixtures randomized; asserts in add_features (no player/team has two fixtures at one kickoff) |
| T3 fit on train only | pass (val/test); Minor within train | scaler/PCA/k-means fit on profiles with kickoff ≤ 2018-01-31 (`train_profiles`, `RolePipeline.fit`); identical when val/test perturbed; see F1-03 |
| T4 chronological, test once | pass | tuning uses `X[tr]`, `X[va]` only; final refit on train+val, test scored once |
| T5 overdispersion | pass | var/mean 11.5; NB2 α ≈ 0.099; full distribution scored |
| T6 three role variants on identical rows | pass | `SETS` built on the same `E` |
| T7 same rows, rows lost reported | pass | 1,238 lost (1,129/60/49); rows_lost_by_team/player CSVs |
| T8 simulated line rule | pass with note | outcome-free rule; implemented as floor(mean)+0.5 vs decision text "nearest .5" (F1-02) |
| T9 lineups known shortly before kickoff | pass | slide 8, script slide 8, REPORT §6 |
| T10 no betting claims | pass | no accuracy / edge / profit claim in deck, script or report; Q&A answer explicitly disclaims |

## Numbers spot-checked (all match the re-run)
7,600 / 439 / 380 / 20; 643,150; 328,657; 36,423; 760; mean 39.0; var 450.0; 11.5×; 6,362; 1,238; 1,129/60/49; 66; 3,871/1,180/1,311; 68 matches; 348 players; 5 PCs, 90.0%, PC1 42.0%, PC2 23.4%; k=6, silhouette 0.31; KNN k=80; α 0.0997/0.0969/0.0987; MAE 16.27/10.63/10.79/10.33/10.14/10.01/10.05 and their CIs; RMSE 21.45/14.36/14.55/13.83/13.60/13.45/13.45; log score 3.912/3.901/3.906; Δ −0.13 [−0.25, −0.005], −0.09 [−0.16, −0.006], +0.04 [−0.08, +0.16], −0.49 [−0.92, −0.07]; coverage 85.0/92.5, 84.5/92.4, 84.6/92.3; PIT KS 0.034; Brier 0.232/0.230/0.233; 47.0% over; all 8 demo rows (forecast, PI, line, P(More), actual) incl. Henderson 88.7 → 124, line 75.5, P(More) 0.64.

## Findings
| ID | Severity | Route | Location | Problem | Evidence | Required fix | Acceptance test |
|---|---|---|---|---|---|---|---|
| F1-01 | Minor | DOCUMENTER (number from RUNNER) | Slide 7 "coin flip = 0.25"; script slide 7; REPORT §4.5; cheat sheet | The only Brier reference is a constant 0.5. Since 47.0% of rows went over, the base-rate forecast (always predict 0.47) scores 0.470 × 0.530 = 0.249, so the honest gain is 0.249 → 0.232, not 0.25 → 0.232. The statement is true as written but flatters slightly. | `sim.test_share_actual_over`=0.46987; `sim.constant_0.5.brier`=0.25 | Runner adds `sim.base_rate.brier` (Brier of a constant equal to the training+val over-rate, or the test over-rate labeled as such). Documenter may add "(base rate 0.249)" in REPORT §4.5; slide and script may stay as they are. | metrics.json has the key; REPORT §4.5 quotes it with its key in NUMBER_PROVENANCE. |
| F1-02 | Minor | USER, then RUNNER | DECISIONS_LOG D-12; HANDOFF_H1 §5 "Deviations: None" | D-12 says "rounded to nearest .5"; code uses floor(mean)+0.5 (to avoid pushes). Disclosed in RUN_REPORT §4 T8 but not logged as a deviation or confirmed. Slides state the implemented rule correctly. | RUN_REPORT §4 T8; slide 7 | User confirms the interpretation; Runner logs it as D-23 and lists it in H1 §5. | D-23 present with user's words; H1 §5 no longer says "None". |
| F1-03 | Minor | RUNNER (disclosure only for round 1) | `src/roles.py` RolePipeline fit once on all training-period profiles | Training rows' PC scores and clusters use a transform fit on the whole Aug–Jan window, so early-training rows see later-training style information. Validation and test rows are unaffected (proved), so the headline comparison stands, but the GLM is trained on slightly look-ahead role features. | perturbation test cut 2017-10-21: only pc1..pc5 and cl change for pre-cut rows | Round 1: add one sentence to RUN_REPORT §4 T3 and REPORT §6. Round 2 option: expanding-window refit. | Sentence present in both files. |
| F1-04 | Minor | DOCUMENTER (with RUNNER RUN_REPORT §8) | Slide 3 topic chip "Bayesian decision (partial)"; slide 13 row; REPORT §3 | R-15 says list only techniques actually run. No decision rule or loss was applied; only P(More) was computed. "Partial" discloses this, but an instructor may read it as an overclaim. | RUN_REPORT §8 note "no decision rule was scored" | Either remove the chip and row, or relabel as "Probabilistic prediction (P(More) from predictive distribution)". Do not score a betting decision rule (T10). | Slide 3, slide 13, REPORT §3 table and RUN_REPORT §8 agree on the new wording. |
| F1-05 | Minor | RUNNER (figure) then DOCUMENTER (re-embed) | Slide 4, fig04 legend | Legend text is about 9 pt at slide size, unreadable from the back of a room; the cluster names are the point of the slide. | Render of slide 4 at 110 dpi | Regenerate fig04 with legend font ≥ 14 pt (or names placed at cluster centroids). Same data, no number changes. | fig04 legend readable at 1280×720 render; slide numbers unchanged. |
| F1-06 | Minor | DOCUMENTER | Slide 6 title "Probabilities are well calibrated" | PIT KS 0.034 is below the 5% critical value (≈0.038 for n=1,311), but the broad-role model is at 0.037, the PIT histogram is visibly humped, and 80% intervals cover 85.0% (≈4.5 SE above 80%). "Close to calibrated, slightly conservative" is more accurate. | `test.*.pit_ks_stat`; `coverage_80`; slide 6 figure | Retitle, e.g. "Probabilities are close to calibrated; intervals run slightly wide". Script can stay. | Slide 6 title changed; no number changes. |
| F1-07 | Minor | USER | HANDOFF_H2 D-18..D-22; RUN_REPORT X-01..X-05 | Slide count, speaker split, theme, pace, report structure and five Runner implementation choices are defaults, not confirmed by the user. | H2 §6, H1 §6 | User confirms or changes (Questions 1–2 below). | Decisions logged with user's words. |
| F1-08 | Nit | DOCUMENTER | Slide 8 footer "Pappalardo, Massucco et al." | The Figshare collection is by Pappalardo and Massucco (two authors, as REPORT References and README say); "et al." mixes the dataset and the paper. | slide 8 text vs REPORT References | "Pappalardo and Massucco, Figshare doi:…; paper: Pappalardo et al., Sci Data 6:236 (2019)". | Slide 8 matches REPORT References. |
| F1-09 | Nit | DOCUMENTER | Slide 5 fig05 | Overlapping absolute-MAE CIs on the bars could suggest "no difference", while the paired CIs on the right show one. Already explained by the side panel. | slide 5 | Optional: add "paired difference CIs on the right" under the chart. | Caption present. |

## Deadline triage (presentation ~6:30 PM PT)
Safe before about 5:30 PM PT without making slides, script and report inconsistent:
1. F1-06 slide 6 title (Documenter, 2 min, title only).
2. F1-08 slide 8 citation wording (Documenter, 2 min; fold into the citation fix already in progress).
3. F1-04 rename or drop the "Bayesian decision (partial)" chip on slide 3 and row on slide 13, plus REPORT §3 (Documenter, 5 min; Rohil's script does not mention it, so timing is unchanged).
4. F1-05 bigger legend in fig04 (Runner regenerates one figure, Documenter re-embeds; about 15 min; no numbers change).
5. F1-03 one-sentence disclosure in REPORT §6 and RUN_REPORT (5 min, no slide change).

Leave for after the presentation (round 2): F1-01 (needs a new metric key and a number change across slide/script/report), F1-02 and F1-07 (need user decisions), F1-09, and any model improvement.

Ways to make the project better (round 2, not today): expanding-window role refit and walk-forward evaluation (fixes F1-03 properly); a second season or league from the same Figshare collection (the device already has France, Germany, Italy, Spain files) to test whether the role effect generalises; minutes-played model after auditing the 5 'null' records; hierarchical player effects. Changing results today would force the deck, script and provenance to be rebuilt and is not recommended.

## Questions for the user
1. Do you accept the Documenter defaults D-18..D-22 (8 timed + 5 backup slides; split Krupen 1–2, Rohil 3–4, Viren 5–6, Varun 7–8; no template; 130 wpm; report structure)?
2. Do you accept the Runner choices X-01..X-05 (RUN_REPORT §5), including the 13 style features without pass volume?
3. For the simulated line (D-12): keep floor(season mean) + 0.5 (no pushes), or switch to true nearest 0.5?
4. Which of the five "safe before 5:30 PM" fixes do you want applied today: all, some, or none?

Praise (brief): the experiment reproduces exactly from raw data, leakage controls hold under a perturbation test, the negative result is reported plainly, and the script lands at 4:29 with balanced speakers.
