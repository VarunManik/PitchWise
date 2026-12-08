import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/rev/run/src")
import data as D, features as F, roles as R
DATA="/mnt/user-data/uploads/PitchWise/data"
ev, ma, pl, te_ = D.load_raw(DATA)
passes = D.pass_table(ev); del ev
cohort, tm, q = D.build_cohort(ma, pl, te_, passes)
FEAT=["p_n_prior","p_mean_season","p_mean_last3","p_mean_last5","p_ewm","team_roll5","rest_days","opp_allowed_role","eligible"]
def pipeline(coh, tmm, ps):
    df = F.add_features(coh, tmm)
    sums = R.match_sums(ps, coh)
    tprof = R.train_profiles(coh, sums, (coh.kickoff_utc <= F.TRAIN_END).values)
    rp = R.RolePipeline().fit(tprof)
    pp = R.prior_profiles(coh, sums)
    S, lab = rp.transform(pp)
    rf = pd.DataFrame(S, columns=[f"pc{i+1}" for i in range(rp.n_comp)]); rf["cl"]=lab
    rf[["match_id","player_id"]] = pp[["match_id","player_id"]].values
    df = df.merge(rf, on=["match_id","player_id"], how="left")
    return df.set_index(["match_id","player_id"]).sort_index(), rp
base, rp0 = pipeline(cohort, tm, passes)
cols = FEAT+[c for c in base.columns if c.startswith("pc")]+["cl"]
rng = np.random.default_rng(0)
mk = cohort[["match_id","kickoff_utc"]].drop_duplicates()
for cut in ["2017-10-21","2018-02-03","2018-04-07","2018-05-13"]:
    t = pd.Timestamp(cut)
    fut = set(mk[mk.kickoff_utc.dt.normalize() >= t].match_id)   # matches on/after cut day (includes same-day fixtures)
    c2 = cohort.copy(); m = c2.match_id.isin(fut)
    c2.loc[m,"recorded_passes"] = rng.integers(1,200,m.sum())
    t2 = tm.copy(); mt = t2.match_id.isin(fut); t2.loc[mt,"team_passes"] = rng.integers(100,900,mt.sum())
    p2 = passes.copy(); mp = p2.match_id.isin(fut)
    for c in ["x0","y0","x1","y1"]:
        p2[c]=p2[c].astype(float); p2.loc[mp,c] = rng.uniform(0,100,mp.sum())
    p2.loc[mp,"subtype"] = rng.choice(["Cross","Launch","Head pass"], mp.sum())
    p2["dx_m"]=(p2.x1-p2.x0)*1.05; p2["dy_m"]=(p2.y1-p2.y0)*.68; p2["length_m"]=np.sqrt(p2.dx_m**2+p2.dy_m**2)
    new, rp1 = pipeline(c2, t2, p2)
    keep = base.index.get_level_values("match_id").isin(fut)
    a, b = base.loc[keep, cols], new.loc[keep, cols]   # rows ON/AFTER the cut: their own match perturbed
    eq = np.isclose(a.astype(float).fillna(-999), b.astype(float).fillna(-999)).all()
    ap, bp = base.loc[~keep, cols], new.loc[~keep, cols]
    eqp = np.isclose(ap.astype(float).fillna(-999), bp.astype(float).fillna(-999)).all()
    # first-day rows only: features on the cut day must be unchanged although their own match and same-day matches changed
    day = base.loc[keep & (base.kickoff_utc.dt.normalize()==t).values, cols]; dayn = new.loc[day.index, cols]
    eqd = np.isclose(day.astype(float).fillna(-999), dayn.astype(float).fillna(-999)).all()
    same_pca = np.allclose(rp0.pca.components_, rp1.pca.components_) and np.allclose(rp0.km.cluster_centers_, rp1.km.cluster_centers_)
    print(f"cut {cut}: perturbed {len(fut)} matches; rows before cut unchanged={eqp}; cut-day rows ({len(day)}) unchanged={eqd}; PCA/kmeans identical={same_pca}")
