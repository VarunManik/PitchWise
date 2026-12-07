# PitchWise, Runner round 1
Role-aware soccer pass forecasts with calibrated uncertainty (Wyscout EPL 2017-18, Pappalardo et al., CC BY 4.0).
Start with `HANDOFF_H1.md`, then `RUN_REPORT.md`. Numbers: `results/metrics.json`. Charts: `figures/`.
Reproduce: `pip install -r requirements.txt`, then from this folder:
`PITCHWISE_DATA=../data jupyter nbconvert --to notebook --execute --inplace notebook.ipynb`
(on Windows PowerShell: `$env:PITCHWISE_DATA="..\data"` first).
