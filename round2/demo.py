"""PitchWise one-command demo.

Live mode (default, about 1 minute): loads the EPL 2017-18 data, rebuilds the pre-kickoff features,
refits the best model (negative binomial GLM + broad role, settings from results/metrics.json) on
Aug 2017 - Mar 2018, and forecasts passes with 80% ranges for the 13 May 2018 matches.
Quick mode (--quick, a few seconds): prints the saved test results and demo table only.

Run from the round2 folder:
    python demo.py              (live; data folder defaults to ../data)
    python demo.py --quick
    python demo.py --data PATH  (folder holding events/, matches/, players.json, teams.json)
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)


def show_results():
    t = pd.read_csv(os.path.join(HERE, "results", "test_metrics_table.csv")).set_index("model")
    names = {"train_mean": "Constant mean", "season_mean": "Season-to-date mean", "last5_mean": "Last-5 mean",
             "knn": "KNN (k=80)", "nb_no_role": "NB GLM, no role", "nb_broad_role": "NB GLM + broad role",
             "nb_learned_role": "NB GLM + learned role"}
    out = pd.DataFrame({"Model": [names[i] for i in t.index], "MAE": t.mae.round(2), "RMSE": t.rmse.round(2),
                        "80% range coverage (%)": [("-" if pd.isna(v) else f"{v * 100:.1f}") for v in t.coverage_80]})
    print("\nTEST RESULTS, Apr-May 2018 (1,311 player-matches, each model scored once)")
    print(out.to_string(index=False))


def live(data_dir):
    import data as D
    import features as F
    import models as M
    m = json.load(open(os.path.join(HERE, "results", "metrics.json")))
    t0 = time.time()
    print(f"Loading EPL 2017-18 data from {os.path.abspath(data_dir)} ...")
    events, matches, players, teams = D.load_raw(data_dir)
    passes = D.pass_table(events); del events
    cohort, team_matches, _ = D.build_cohort(matches, players, teams, passes)
    df = F.add_features(cohort, team_matches)
    E = df[df.eligible].reset_index(drop=True)
    fit = (E.split != "test").values
    fill = {c: float(E.loc[(E.split == "train").values, c].mean()) for c in ["team_roll5", "opp_allowed_role", "rest_days"]}
    X = pd.concat([F.design_base(E, fill),
                   pd.get_dummies(E.role, prefix="role", dtype=float).drop(columns="role_Defender")], axis=1)
    y = E.recorded_passes.values.astype(float)
    pen, lam = m["tuning.nb_broad_role.penalty"], m["tuning.nb_broad_role.lambda"]
    print(f"Fitting negative binomial GLM + broad role ({pen}, lambda={lam:.4g}) on {fit.sum():,} player-matches before 1 Apr 2018 ...")
    model = M.NBGLM(pen, lam).fit(X[fit], y[fit])
    mu = model.predict(X)
    lo, hi = M.nb_interval(mu, model.alpha, 0.8)
    line = np.floor(E.p_mean_season) + 0.5
    p_over = M.nb_p_over(mu, model.alpha, line.values)
    te = ~fit
    mae = float(np.abs(y[te] - mu[te]).mean())
    print(f"Test MAE recomputed live: {mae:.2f} passes (saved result {m['test.nb_broad_role.mae']:.2f})")
    last = E.kickoff_utc.dt.date == pd.Timestamp("2018-05-13").date()
    D_ = E.loc[last, ["match_id", "player_name", "team_name", "opponent_name", "role"]].copy()
    D_["forecast"] = mu[last].round(1)
    D_["80% range"] = [f"{int(a)}-{int(b)}" for a, b in zip(lo[last], hi[last])]
    D_["SIMULATED line"] = line[last].values
    D_["P(More)"] = p_over[last].round(2)
    D_["actual"] = y[last].astype(int)
    D_ = D_.sort_values(["match_id", "forecast"], ascending=[True, False]).groupby("match_id").head(2)
    print("\nFORECASTS FOR 13 MAY 2018 (top 2 forecasts per match; lines are SIMULATED, not betting lines)")
    print(D_.drop(columns="match_id").to_string(index=False))
    print(f"\nDone in {time.time() - t0:.0f} s.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="print saved results only")
    ap.add_argument("--data", default=os.environ.get("PITCHWISE_DATA", os.path.join(HERE, "..", "data")))
    a = ap.parse_args()
    if a.quick:
        d = pd.read_csv(os.path.join(HERE, "results", "demo_table.csv"))
        print("\nSAVED DEMO, 13 May 2018 (NB + learned role; lines are SIMULATED)")
        print(d[["player_name", "team_name", "opponent_name", "pred_nb_learned_role", "pi80_low_nb_learned_role",
                 "pi80_high_nb_learned_role", "simulated_line", "p_over_nb_learned_role", "actual"]].round(2).to_string(index=False))
    else:
        live(a.data)
    show_results()
