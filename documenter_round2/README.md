# PitchWise: Documenter bundle, round 2

Documentation, presentation and speaking script for the PitchWise project (does player-role information improve forecasts of passes attempted? Wyscout EPL 2017-18). Built only from the Runner bundles (`runner_bundle_round1.zip`, `runner_bundle_round2.zip`); no new experiments. Round 2 adds the five-league replication, Poisson vs NB, walk-forward, subgroup and ablation results.

## Files
| File | What it is |
|---|---|
| presentation.pptx | 9 timed slides (4:35) + 9 backup slides marked "Backup, not timed"; speaker notes carry the script |
| presentation.pdf | PDF render of the deck |
| SCRIPT.docx | Speaking script: split table, one section per slide with timings and hand-offs, Q&A owners, cheat sheet |
| REPORT.md | Markdown report |
| notebook_documented.ipynb | Runner notebook with added markdown interpretation cells; code cells and outputs unchanged (hash in HANDOFF_H2) |
| NUMBER_PROVENANCE.md | Every number -> where it appears -> metrics.json key or CSV |
| HANDOFF_H2.md | Handoff packet to the Reviewer |
| build/ | Generators: deck2.js (pptxgenjs), script2.json + script_docx2.js (docx), nb.py + nb2.py (notebook narrative + hash check) |

## Reproduce
Results: see the Runner bundle README (run `notebook.ipynb` in a clean kernel; Python 3.13, seed 42, about 7 min; raw Wyscout files for all five leagues in `data/`).
Documents: `cd build && NODE_PATH=<node_modules with pptxgenjs> node deck.js <pptx skill dir>`; `node script_docx.js`; `python3 nb.py <runner notebook> notebook_documented.ipynb`. Figure and result paths point at the Runner bundle.

## Data
Wyscout Soccer Match Event Dataset, Pappalardo and Massucco, Figshare doi:10.6084/m9.figshare.c.4415000.v5, CC BY 4.0. Counts follow Wyscout definitions.
