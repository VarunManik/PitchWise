"""Train the PitchWise pass-count model on any league in the Wyscout public-dataset format.

Pipeline (same rules as the study):
  1. one row per starting outfield player per match; target = number of Pass events (Wyscout eventId 8)
  2. pre-kickoff features from strictly earlier matches only; a row needs >= 3 earlier starts
  3. chronological split: train <= --train-end < validation <= --val-end < test
  4. negative binomial GLM (+ broad role) with ridge/lasso; penalty and lambda chosen on validation log score
  5. refit on train + validation, score the test period once; also fit the Poisson comparison model
Saves a small JSON model file (coefficients, scaler, dispersion, settings) and test metrics/predictions.

Examples (run from the repository root; Windows: py instead of python):
    py train.py                                    # EPL 2017-18 from data/england (reproduces MAE 10.01)
    py train.py --data D:/wyscout --league Spain   # another league, same split dates
    py train.py --data my_data --league MyLeague --train-end 2023-12-31 --val-end 2024-02-29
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
import data as D          # noqa: E402
import features as F      # noqa: E402
import models as M        # noqa: E402

FILL_COLS = ["team_roll5", "opp_allowed_role", "rest_days"]


def build(data_dir, league, train_end, val_end):
    F.TRAIN_END = pd.Timestamp(train_end) + pd.Timedelta(hours=23, minutes=59, seconds=59)
    F.VAL_END = pd.Timestamp(val_end) + pd.Timedelta(hours=23, minutes=59, seconds=59)
    events, matches, players, teams = D.load_raw(data_dir, league)
    passes = D.pass_table(events)
    del events
    cohort, team_matches, _ = D.build_cohort(matches, players, teams, passes)
    df = F.add_features(cohort, team_matches)
    return cohort, df


def design(E, fill, roles=None):
    Xb = F.design_base(E, fill)
    dummies = pd.get_dummies(E.role, prefix="role", dtype=float)
    roles = roles or [c for c in ["role_Forward", "role_Midfielder"] if c in dummies]
    return pd.concat([Xb, dummies.reindex(columns=roles, fill_value=0.0)], axis=1)


def export(model, kind):
    return {"kind": kind, "penalty": model.penalty, "lambda": float(model.lam),
            "alpha": float(model.alpha) if kind == "negbin" else None,
            "columns": model.cols, "scaler_mean": model.scaler.mean_.tolist(),
            "scaler_scale": model.scaler.scale_.tolist(), "coef": model.coef.tolist()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.join(HERE, "data", "england"))
    ap.add_argument("--league", default="England")
    ap.add_argument("--train-end", default="2018-01-31")
    ap.add_argument("--val-end", default="2018-03-31")
    ap.add_argument("--out", default=os.path.join(HERE, "models"))
    a = ap.parse_args()
    t0 = time.time()
    print(f"Loading {a.league} from {os.path.abspath(a.data)} ...")
    cohort, df = build(a.data, a.league, a.train_end, a.val_end)
    E = df[df.eligible].reset_index(drop=True)
    tr, va, te = (E.split == "train").values, (E.split == "val").values, (E.split == "test").values
    print(f"Rows: {len(cohort):,} starters, {len(E):,} with >= 3 earlier starts "
          f"(train {tr.sum():,} / validation {va.sum():,} / test {te.sum():,})")
    if tr.sum() == 0 or va.sum() == 0:
        sys.exit("Train or validation period is empty: check --train-end and --val-end against the match dates.")
    fill = {c: float(E.loc[tr, c].mean()) for c in FILL_COLS}
    X = design(E, fill)
    y = E.recorded_passes.values.astype(float)

    grid, best, _ = M.tune_nb(X[tr], y[tr], X[va], y[va])
    nb = M.NBGLM(best.penalty, best.lam).fit(X[tr | va], y[tr | va])
    gridp, bestp = M.tune_poisson(X[tr], y[tr], X[va], y[va])
    po = M.PoissonGLM(bestp.penalty, bestp.lam).fit(X[tr | va], y[tr | va])
    print(f"Chosen on validation: NB {best.penalty} lambda={best.lam:.4g}; Poisson {bestp.penalty} lambda={bestp.lam:.4g}")

    metrics = {"league": a.league, "train_end": a.train_end, "val_end": a.val_end,
               "rows": {"starters": int(len(cohort)), "eligible": int(len(E)), "train": int(tr.sum()),
                        "val": int(va.sum()), "test": int(te.sum())}}
    os.makedirs(a.out, exist_ok=True)
    tag = a.league.lower()
    if te.sum() > 0:
        yt = y[te]
        mu, mup = nb.predict(X[te]), po.predict(X[te])
        lo, hi = M.nb_interval(mu, nb.alpha, 0.8)
        metrics["test"] = {
            "season_mean_mae": float(np.abs(yt - E.loc[te, "p_mean_season"]).mean()),
            "negbin_mae": float(np.abs(yt - mu).mean()),
            "negbin_log_score": float(-M.nb_logpmf(yt, mu, nb.alpha).mean()),
            "negbin_coverage_80": float(((yt >= lo) & (yt <= hi)).mean()),
            "poisson_mae": float(np.abs(yt - mup).mean()),
        }
        out = E.loc[te, ["match_id", "kickoff_utc", "player_id", "player_name", "team_name", "opponent_name", "role"]].copy()
        out["actual"] = yt
        out["forecast"] = mu.round(2)
        out["range80_low"], out["range80_high"] = lo, hi
        out.to_csv(os.path.join(a.out, f"{tag}_predictions_test.csv"), index=False)
        print(f"Test ({te.sum():,} player-matches): MAE {metrics['test']['negbin_mae']:.2f} passes "
              f"(season-average baseline {metrics['test']['season_mean_mae']:.2f}); "
              f"80% range caught {metrics['test']['negbin_coverage_80'] * 100:.1f}%")
    model_file = {"league": a.league, "train_end": a.train_end, "val_end": a.val_end, "fill_values": fill,
                  "negbin": export(nb, "negbin"), "poisson": export(po, "poisson"), "metrics": metrics}
    path = os.path.join(a.out, f"{tag}_model.json")
    with open(path, "w") as f:
        json.dump(model_file, f, indent=1)
    print(f"Saved {path}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
