"""Round 2: reusable pipeline for the graduate-level analyses (G1-G5).

Same rules as round 1: features from strictly earlier kickoffs, >= 3 earlier starts, role pipeline
(standardise -> PCA 85% -> k-means k 3..8 by silhouette) fit on data before a cutoff only, NB GLM with
the same 2 penalties x 8 lambdas grid, selection on validation log score, test scored once.
"""
import numpy as np
import pandas as pd

import data as D
import features as F
import models as M
import roles as R


def prepare(data_dir, league):
    events, matches, players, teams = D.load_raw(data_dir, league)
    raw = D.raw_counts(events, matches)
    passes = D.pass_table(events)
    del events
    cohort, team_matches, qinfo = D.build_cohort(matches, players, teams, passes)
    df = F.add_features(cohort, team_matches)
    sums = R.match_sums(passes, cohort)
    info = {**raw, **D.cohort_counts(cohort), "null_substitution_team_matches": qinfo["null_substitution_team_matches"]}
    return cohort, df, sums, info


def role_features(cohort, sums, cutoff):
    """Fit the role pipeline on starts with kickoff < cutoff (strict); transform every row's prior profile."""
    tprof = R.train_profiles(cohort, sums, (cohort.kickoff_utc < cutoff).values)
    rp = R.RolePipeline().fit(tprof)
    pprof = R.prior_profiles(cohort, sums)
    S, lab = rp.transform(pprof)
    rf = pd.DataFrame(S, columns=[f"pc{i+1}" for i in range(rp.n_comp)])
    rf["learned_cluster"] = lab
    rf[["match_id", "player_id"]] = pprof[["match_id", "player_id"]].values
    return rp, rf


def design_sets(E, rp, fill):
    Xb = F.design_base(E, fill)
    broad = pd.get_dummies(E.role, prefix="role", dtype=float)
    broad = broad.drop(columns=[c for c in ["role_Defender"] if c in broad])
    clus = pd.get_dummies(E.learned_cluster, prefix="cl", dtype=float)
    clus = clus.reindex(columns=[f"cl_{c}" for c in range(1, rp.k)], fill_value=0.0)
    pcs = E[[f"pc{i+1}" for i in range(rp.n_comp)]]
    return {"no_role": Xb, "broad_role": pd.concat([Xb, broad], axis=1),
            "learned_role": pd.concat([Xb, pcs, clus], axis=1)}


def eligible_rows(df, rf):
    drop = [c for c in df.columns if c.startswith("pc") or c in ("learned_cluster", "learned_role")]
    E = df.drop(columns=drop).merge(rf, on=["match_id", "player_id"], how="left")
    E = E[E.eligible].copy().reset_index(drop=True)
    return E


def fixed_split(df, cohort, sums, n_boot=1000, seed=42):
    """Round-1 protocol on any league: returns metrics dict and test frame with predictions."""
    rp, rf = role_features(cohort, sums, F.TRAIN_END + pd.Timedelta(seconds=1))
    E = eligible_rows(df, rf)
    tr, va, te = (E.split == "train").values, (E.split == "val").values, (E.split == "test").values
    fill = {c: float(E.loc[tr, c].mean()) for c in ["team_roll5", "opp_allowed_role", "rest_days"]}
    SETS = design_sets(E, rp, fill)
    y = E.recorded_passes.values.astype(float)
    out = {"rows.eligible.train": int(tr.sum()), "rows.eligible.val": int(va.sum()), "rows.eligible.test": int(te.sum()),
           "test.matches": int(E.loc[te, "match_id"].nunique()), "roles.k": rp.k, "roles.pca_components": rp.n_comp,
           "rows.missing_role_eligible": int((E.learned_cluster < 0).sum())}
    T = E.loc[te, ["match_id", "role", "learned_cluster"]].copy()
    T["actual"] = y[te]
    T["season_mean"] = E.loc[te, "p_mean_season"].values
    for name, X in SETS.items():
        grid, best, _ = M.tune_nb(X[tr], y[tr], X[va], y[va])
        m = M.NBGLM(best.penalty, best.lam).fit(X[tr | va], y[tr | va])
        T[f"nb_{name}"] = m.predict(X[te])
        out[f"tuning.nb_{name}.penalty"] = best.penalty
        out[f"tuning.nb_{name}.lambda"] = float(best.lam)
        out[f"test.nb_{name}.mae"] = float(np.abs(T.actual - T[f"nb_{name}"]).mean())
        out[f"test.nb_{name}.nll"] = float(-M.nb_logpmf(T.actual.values, T[f"nb_{name}"].values, m.alpha).mean())
    out["test.season_mean.mae"] = float(np.abs(T.actual - T.season_mean).mean())
    cols = ["season_mean", "nb_no_role", "nb_broad_role", "nb_learned_role"]
    boot = M.block_bootstrap(T, cols, n_boot=n_boot, seed=seed)
    for a, b in [("nb_broad_role", "nb_no_role"), ("nb_learned_role", "nb_no_role"), ("nb_learned_role", "nb_broad_role")]:
        d = boot[a] - boot[b]
        k = f"compare.{a}_minus_{b}.mae"
        out[k + ".point"] = out[f"test.{a}.mae"] - out[f"test.{b}.mae"]
        out[k + ".ci95"] = [float(d.quantile(.025)), float(d.quantile(.975))]
    return out, T


def paired_delta(T, a, b, n_boot=1000, seed=42):
    boot = M.block_bootstrap(T, [a, b], n_boot=n_boot, seed=seed)
    d = boot[a] - boot[b]
    point = float(np.abs(T.actual - T[a]).mean() - np.abs(T.actual - T[b]).mean())
    return point, [float(d.quantile(.025)), float(d.quantile(.975))]
