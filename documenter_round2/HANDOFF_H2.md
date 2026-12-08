# HANDOFF PACKET H2 : Documenter -> Reviewer     Round 2     Date 2026-12-07 (PT)

## 1. Status (one line)
Round 2 deck (9 timed + 9 backup slides, 4:35 / 594 words), speaking script, report, provenance and documented notebook updated with the Runner's G1–G5 results; review fixes F1-01, F1-03, F1-04, F1-05, F1-06, F1-08 closed on the Documenter side.

## 2. Decisions Log (cumulative; D-01..D-27 as in Runner HANDOFF_H1 round 2)
| ID | Question | Answer | Date | Affects |
|---|---|---|---|---|
| D-18..D-22 | Documenter defaults (slides, split, theme, pace, report structure) | Confirmed: "yes keep all" (D-23) | 2026-12-07 | R-16 |
| D-28 | Round 2 slide plan | Coordinator relay of the user's direction: one new timed slide from the league comparison chart, talk 4:15–4:45. Applied: new slide 6 (fig15 + walk-forward + ablation), slide 7 now Poisson vs NB (fig11); old calibration slide (fig07) to backup 14 | 2026-12-07 | R-16, R-19..R-23 |
| D-29 | Speaker split, round 2 | Documenter choice to keep balance with 9 slides: Krupen 1–3 (1:12), Rohil 4–5 (1:09), Viren 6–7 (1:07), Varun 8–9 (1:07). Not yet confirmed by the user; flagged in the thread | 2026-12-07 | R-16 |

## 3. Requirements Checklist (Documenter-relevant rows)
| Req | Status | Evidence |
|---|---|---|
| R-01..R-09 | Documented | D2–D5, D7, backups 10, 13, 14; REPORT §2–§4.4 |
| R-10 | Done | D8 ("LINES ARE SIMULATED", rule, no profit), B11, B14; REPORT §4.5 incl. base-rate Brier (F1-01) |
| R-11 | Done | D5, D6, REPORT §4.3, §4.6 |
| R-13, R-14 | Done | fig01, 04, 05, 10, 11, 15 timed; fig03, 06, 07, 08, 09, 12, 13, 14 backup; B11 demo table |
| R-15 | Done | D3 strip, B18 table, REPORT §3 (two round 2 rows added) |
| R-16 | Done | 594 words, 4:35 (window 4:15–4:45 per relay; 4:00–5:00 hard) |
| R-17 | Done | D1, D9 footer, REPORT §2 and References |
| R-19 G1 | Done | D6, B15, REPORT §4.6 |
| R-20 G2 | Done | D7, REPORT §4.6 |
| R-21 G3 | Done | D6 note, B16, REPORT §4.6 |
| R-22 G4 | Done, labeled exploratory | B17, REPORT §4.6 |
| R-23 G5 | Done, labeled exploratory | D6 stat card, B16, REPORT §4.6 |
| T9, T10 | Done | D9, S9, REPORT §6 |

## 4. Artifacts delivered
presentation.pptx (+ .pdf), SCRIPT.docx, REPORT.md, NUMBER_PROVENANCE.md (round 2 section added), notebook_documented.ipynb (on the round 2 notebook), README.md, build/ (deck2.js, script2.json, script_docx2.js, nb.py, nb2.py). pptx validate.py passed; all 18 slides rendered and inspected.

Notebook integrity (SHA-256 over code-cell sources + outputs):
- Runner round 2 notebook.ipynb: 0a404c2ad1c34254f3323287562c4af1724e8fac21bdadeab6c94ea99a9e95bb
- notebook_documented.ipynb: 0a404c2ad1c34254f3323287562c4af1724e8fac21bdadeab6c94ea99a9e95bb
- Result: identical. 12 markdown cells added, none changed.

## 5. Deviations
- Speaker split changed from D-19 to D-29 to keep four balanced parts with 9 slides.
- Round 2 per-presenter times: 1:12 / 1:09 / 1:07 / 1:07 (Krupen 7% above the lowest; within 10%).

## 6. Open questions for the user
- Confirm the round 2 speaker split (D-29).

## 7. Change Requests
None outstanding. Round 1 CR-1..CR-3 (RUN_REPORT §8 wording, F1-03 sentence, fig04 legend) were done by the Runner in round 2.

## 8. Fixes for REVIEW_R1 (Documenter side), cumulative
| Finding | Result |
|---|---|
| F1-01 | PASS: REPORT §4.5 quotes sim.base_rate.brier 0.250 (train+val rate 0.501) and sim.base_rate_test_oracle.brier 0.249; both in NUMBER_PROVENANCE. Slide wording now "always 50/50 = 0.25". |
| F1-03 | PASS: REPORT §6 sentence (round 1 fix kept). |
| F1-04 | PASS: "Probabilistic prediction" on slide 3, slide 18, REPORT §3; matches Runner RUN_REPORT §8. |
| F1-05 | PASS: new fig04 (15 pt legend) on slide 4; numbers unchanged. |
| F1-06 | PASS: calibration claim reads "close to calibrated"; slide 7 title now about overdispersion, no "well calibrated" wording anywhere. |
| F1-08 | PASS: slide 9 footer separates dataset (Pappalardo and Massucco) and paper (Pappalardo et al.). |
| F1-09 | Not applied (optional). |

## 9. First things the Reviewer must do
1. Time SCRIPT.docx (cover table) against 4:15–4:45.
2. Check the round 2 rows of NUMBER_PROVENANCE.md against runner round 2 metrics.json.
3. Check that G4 and G5 are labeled exploratory wherever they appear and the Italy/Germany negative result is stated on slide 6 and in the report.
