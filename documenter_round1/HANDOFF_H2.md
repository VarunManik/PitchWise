# HANDOFF PACKET H2 : Documenter -> Reviewer     Round 1 (fix pass for REVIEW_R1)     Date 2026-12-07

## 1. Status (one line)
Deck (8 timed + 5 backup slides), 4:29 speaking script for 4 presenters (.docx), Markdown report, documented notebook and number provenance delivered from Runner round 1 artifacts only. Fast-track round: gate answered with stated defaults because of a same-day deadline (D-17).

## 2. Decisions Log (cumulative; D-01..D-17 as in HANDOFF_H1)
| ID | Question | Answer | Date | Affects |
|---|---|---|---|---|
| D-18 | Slide count | Default applied, pending user objection: 8 timed slides + 5 backup slides labeled "Backup, not timed" | 2026-12-07 | R-16 |
| D-19 | Speaker split | Default applied: Krupen 1–2, Rohil 3–4, Viren 5–6, Varun 7–8; 1:07/1:07/1:08/1:07 | 2026-12-07 | R-16 |
| D-20 | Template | Default applied: none; dark-green theme, Cambria/Calibri | 2026-12-07 | deck |
| D-21 | Pace | Default 130 wpm; 583 words, 4:29 | 2026-12-07 | R-16 |
| D-22 | Report structure, citations | Default: Abstract…Conclusion, References, Reproducibility; author-year; only Pappalardo et al. 2019 and the Figshare DOI | 2026-12-07 | R-17 |
D-18..D-22 confirmed by the user 2026-12-07 23:53 UTC: "yes keep all".

## 3. Requirements Checklist (Documenter-relevant rows)
| Req | Status | Evidence |
|---|---|---|
| R-01, R-02, R-05 | Documented | D2, REPORT §2 |
| R-03, R-04 | Documented | D3, REPORT §3 |
| R-06, R-07 | Documented | D3, D5, B9, REPORT §3, §4.2 |
| R-08 | Documented | D4, B12 (fig03), REPORT §3, §4.1 |
| R-09 | Documented | D5, D6, B9, B12 (fig08), REPORT §4.2–4.4 |
| R-10 | Done | D7 ("LINES ARE SIMULATED", rule, no-profit), B10, REPORT §4.5; T10 also on D8 |
| R-11 | Done | D5 with CIs, S5, REPORT §4.3 (negative result stated) |
| R-12 | Documented | REPORT §2 (not triggered), D8 extension |
| R-13 | Done | fig01, 04, 05, 07, 10 on timed slides; fig03, 06, 08, 09 on backups |
| R-14 | Done | D7 chart (fig10) + B10 table from results/demo_table.csv; REPORT §4.5 |
| R-15 | Done | D3 topic strip, B13 table, REPORT §3 table (only techniques run) |
| R-16 | Done | presentation.pptx, SCRIPT.docx: 583 words, 4:29 (bounds 520–650 words) |
| R-17 | Done | D1, D8 footer, REPORT §2 and References (full citation supplied in the project thread, 2026-12-07; matches Sci Data 6:236 in HANDOFF_H1) |
| T9 | Done | D8, REPORT §6 |
| T10 | Done | D7, D8, S7, S8, REPORT Abstract/§4.5/§6 |

## 4. Artifacts delivered
presentation.pptx (+ presentation.pdf render), SCRIPT.docx, REPORT.md, notebook_documented.ipynb, NUMBER_PROVENANCE.md, README.md, build/ generators. Validation: pptx validate.py passed; all slides rendered and inspected.

Notebook integrity: SHA-256 over code-cell sources + outputs.
- Runner notebook.ipynb: c4e37a9fcce143805ef6b2bf431584039034a23dea90c8afe666948c54aa9cf0
- notebook_documented.ipynb: c4e37a9fcce143805ef6b2bf431584039034a23dea90c8afe666948c54aa9cf0
- Result: identical. Seven markdown cells added, none changed.

## 5. Deviations
- Clarification Gate answered by defaults rather than waiting (deadline). Any user change after delivery goes into round 2.
- The sample-predictions table is on backup slide 10, not a timed slide; the timed demo slide (7) shows the chart (fig10), which carries the same rows with numbers. Reason: 4:30 limit.

## 6. Open questions for the user
- X-01..X-05 from the Runner (still unconfirmed).

## 7. Change Requests
None to the Runner: every number needed existed in metrics.json or results CSVs. No [PENDING-RUNNER] markers.

## 8. First things the Reviewer must do
1. Time the script (SCRIPT.docx cover table) and check the 4:00–5:00 window.
2. Spot-check NUMBER_PROVENANCE.md against results/metrics.json.
3. Verify SIMULATED labeling and no-profit statements on slides 7–8.
4. Recompute the notebook hash with build/nb.py.

## 9. Fixes for REVIEW_R1 (Documenter-routed, applied at the user's request)
| Finding | Change | Acceptance test result |
|---|---|---|
| F1-06 | Slide 6 title -> "Probabilities are close to calibrated; intervals run slightly wide"; same title in SCRIPT.docx slide 6 heading. No number changes. | PASS: slide 6 title changed (render checked); numbers unchanged. |
| F1-08 | Slide 8 footer -> "Pappalardo and Massucco, Soccer match event dataset, Figshare doi:…; paper: Pappalardo et al., Sci Data 6:236 (2019)". | PASS: matches REPORT References (dataset by Pappalardo and Massucco; paper Pappalardo et al.). |
| F1-04 | Slide 3 chip "Bayesian decision (partial)" -> "Probabilistic prediction"; slide 13 row and REPORT §3 row -> "Probabilistic prediction (supports Bayesian decision theory; no loss or decision rule scored)". Script unaffected (never mentioned it). | PASS for slide 3, slide 13, REPORT §3. RUN_REPORT §8 is Runner-owned: Change Request below. |
| F1-03 | Disclosure sentence added to REPORT §6. | PASS for REPORT §6. RUN_REPORT §4 T3 sentence is Runner-owned: Change Request below. |
| F1-05 | Waiting for the Runner's regenerated fig04; will re-embed on slide 4 with no number changes. | OPEN (depends on Runner). |
Not applied (not requested for today): F1-01, F1-09. F1-02, F1-07 are user/Runner items.
Timing unchanged: 583 words, 4:29.

## 10. Change Requests to the Runner (round 2)
- CR-1 (F1-04): reword RUN_REPORT §8 row to "Probabilistic prediction (supports Bayesian decision theory; no loss or decision rule scored)". Acceptance: matches slide 13 and REPORT §3.
- CR-2 (F1-03): add the within-train look-ahead sentence to RUN_REPORT §4 T3. Acceptance: sentence present.
- CR-3 (F1-05): fig04 with legend >= 14 pt at slide size, same data. Acceptance: readable at 1280x720.
