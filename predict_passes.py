"""Predict passes attempted per starting outfield player, with a prediction range you choose.

Uses a model file written by train.py (default models/england_model.json) and the same data folder.
For the chosen match date it shows each player's forecast, the range, and (if the match is already
in the data) the actual count; it also reports how often that range caught the real count on the
model's whole test period, for the negative binomial model and the Poisson comparison model.

Examples (run from the repository root; Windows: py instead of python):
    py predict_passes.py                    # asks for range levels (Enter = 80, q = quit); date 13 May 2018
    py predict_passes.py --range 10         # one range level, then exit (any whole number 1-99)
    py predict_passes.py --date 2018-04-28 --all
    py predict_passes.py --quick            # saved study results only, no data needed
    py predict_passes.py --model models/spain_model.json --data D:/wyscout --league Spain
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_rows", 500)
LINE = "=" * 78


def predict_mean(part, X):
    Z = (X[part["columns"]].values - np.array(part["scaler_mean"])) / np.array(part["scaler_scale"])
    return np.exp(np.c_[np.ones(len(Z)), Z] @ np.array(part["coef"]))


def ranges(mu_nb, alpha, mu_po, level):
    a = (1 - level) / 2
    n = 1.0 / alpha
    p = n / (n + mu_nb)
    return (stats.nbinom.ppf(a, n, p), stats.nbinom.ppf(1 - a, n, p),
            stats.poisson.ppf(a, mu_po), stats.poisson.ppf(1 - a, mu_po))


def quick():
    t = pd.read_csv(os.path.join(HERE, "results", "test_metrics_table.csv")).set_index("model")
    names = {"train_mean": "Constant mean", "season_mean": "Season-to-date mean", "last5_mean": "Last-5 mean",
             "knn": "KNN (k=80)", "nb_no_role": "NB GLM, no role", "nb_broad_role": "NB GLM + broad role",
             "nb_learned_role": "NB GLM + learned role"}
    out = pd.DataFrame({"Model": [names[i] for i in t.index], "MAE": t.mae.round(2), "RMSE": t.rmse.round(2),
                        "80% range coverage (%)": [("-" if pd.isna(v) else f"{v * 100:.1f}") for v in t.coverage_80]})
    print(f"\n{LINE}\nSTUDY TEST RESULTS, EPL Apr-May 2018 (1,311 player-matches, each model scored once)\n{LINE}")
    print(out.to_string(index=False))
    c = pd.read_csv(os.path.join(HERE, "results", "g6_coverage_by_level.csv")).pivot(
        index="nominal_pct", columns="model", values=["coverage_pct", "mean_width_passes"])
    c.columns = [f"{b} {'caught %' if a == 'coverage_pct' else 'width'}" for a, b in c.columns]
    print(f"\n{LINE}\nRANGE LEVEL vs HOW OFTEN IT CAUGHT THE REAL COUNT (test set)\n{LINE}")
    print(c.rename_axis("range %").to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=os.path.join(HERE, "models", "england_model.json"))
    ap.add_argument("--data", default=os.path.join(HERE, "data", "england"))
    ap.add_argument("--league", default=None, help="defaults to the league stored in the model file")
    ap.add_argument("--date", default=None, help="match date YYYY-MM-DD (default: last date in the data)")
    ap.add_argument("--range", type=int, help="prediction range level in percent, 1-99 (default: ask; Enter = 80)")
    ap.add_argument("--all", action="store_true", help="show every starter, not just the top forecast per match")
    ap.add_argument("--quick", action="store_true", help="print the saved study results only (no data needed)")
    a = ap.parse_args()
    if a.quick:
        quick()
        return
    if a.range is not None and not 1 <= a.range <= 99:
        ap.error("--range must be a whole number from 1 to 99")

    import train as T
    mf = json.load(open(a.model))
    league = a.league or mf["league"]
    t0 = time.time()
    print(f"Loading {league} from {os.path.abspath(a.data)} and model {os.path.relpath(a.model)} ...")
    _, df = T.build(a.data, league, mf["train_end"], mf["val_end"])
    E = df[df.eligible].reset_index(drop=True)
    X = T.design(E, mf["fill_values"], [c for c in mf["negbin"]["columns"] if c.startswith("role_")])
    mu_nb, mu_po = predict_mean(mf["negbin"], X), predict_mean(mf["poisson"], X)
    alpha = mf["negbin"]["alpha"]
    y = E.recorded_passes.values.astype(float)
    te = (E.split == "test").values
    if te.any():
        print(f"Test MAE recomputed: {np.abs(y[te] - mu_nb[te]).mean():.2f} passes "
              f"(saved {mf['metrics']['test']['negbin_mae']:.2f})")
    day = pd.Timestamp(a.date).date() if a.date else E.kickoff_utc.max().date()
    on_day = (E.kickoff_utc.dt.date == day).values
    if not on_day.any():
        sys.exit(f"No eligible starters on {day}. Pick a match date from the data.")
    print(f"Ready in {time.time() - t0:.0f} s.")

    def show(level_pct):
        lo, hi, plo, phi = ranges(mu_nb, alpha, mu_po, level_pct / 100.0)
        inside = (y >= lo) & (y <= hi)
        Tb = pd.DataFrame({"match_id": E.match_id, "Player": E.player_name, "Team": E.team_name.str[:18],
                           "Opponent": E.opponent_name.str[:18], "Forecast": mu_nb.round(1),
                           f"{level_pct}% range": [f"{int(x)} - {int(z)}" for x, z in zip(lo, hi)],
                           "Actual": y.astype(int), "Inside?": np.where(inside, "yes", "no")})[on_day]
        Tb = Tb.sort_values(["match_id", "Forecast"], ascending=[True, False])
        if not a.all:
            Tb = Tb.groupby("match_id").head(1)
        print(f"\n{LINE}\n{level_pct}% PREDICTION RANGE, {league} matches on {day}"
              f"{'' if a.all else ' (top forecast in each match)'}\n{LINE}")
        print(Tb.drop(columns="match_id").to_string(index=False))
        if te.any():
            pin = (y >= plo) & (y <= phi)
            print(f"\nWhole test period ({te.sum():,} player-matches), {level_pct}% range:")
            print(f"  Negative binomial (our model): caught {inside[te].mean() * 100:5.1f}% of real counts, "
                  f"average width {np.mean(hi[te] - lo[te]):5.1f} passes")
            print(f"  Poisson (comparison):          caught {pin[te].mean() * 100:5.1f}% of real counts, "
                  f"average width {np.mean(phi[te] - plo[te]):5.1f} passes")
            print(f"  A perfectly calibrated {level_pct}% range would catch {level_pct}%.")

    if a.range is not None:
        show(a.range)
        return
    while True:
        try:
            s = input("\nRange level in % (1-99, Enter = 80, q = quit): ").strip()
        except EOFError:
            break
        if s.lower() in ("q", "quit", "exit"):
            break
        try:
            v = int(float(s)) if s else 80
            if not 1 <= v <= 99:
                raise ValueError
            show(v)
        except ValueError:
            print("Please type a whole number from 1 to 99, or q to quit.")


if __name__ == "__main__":
    main()
