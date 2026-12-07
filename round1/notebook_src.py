# %% [markdown]
# # PitchWise, round 1: role-aware pass forecasts with calibrated uncertainty
# Runner notebook. Logic lives in `src/`; this notebook runs the whole experiment top to bottom.
# Data path: set the environment variable `PITCHWISE_DATA` (folder that holds `events/`, `matches/`, `players.json`, `teams.json`).

# %%
import json, os, sys, time, random, platform
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.abspath("src"))
import data as D, features as F, roles as R, models as M
SEED = 42
random.seed(SEED); np.random.seed(SEED)
RNG = np.random.default_rng(SEED)
DATA = os.environ.get("PITCHWISE_DATA", os.path.join("..", "data"))
os.makedirs("results", exist_ok=True); os.makedirs("figures", exist_ok=True)
METRICS = {"config.seed": SEED, "config.train_end": str(F.TRAIN_END), "config.val_end": str(F.VAL_END)}
T0 = time.time()
plt.rcParams.update({"figure.figsize": (12.8, 7.2), "figure.dpi": 100, "savefig.dpi": 150, "font.size": 15,
                     "axes.titlesize": 19, "axes.labelsize": 16, "legend.fontsize": 13,
                     "axes.spines.top": False, "axes.spines.right": False})
PAL = ["#2E5EAA", "#E07A1F", "#3A9E6B", "#B43C4C", "#7A5AA6", "#8C8C8C", "#C9A227", "#3FA7B5"]
def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join("figures", name)); plt.close(fig)

# %% [markdown]
# ## 1. Data audit (R-01, R-02): raw counts must reconcile with PROJECT_DESCRIPTION

# %%
events, matches, players, teams = D.load_raw(DATA)
raw = D.raw_counts(events, matches)
passes = D.pass_table(events); del events
cohort, team_matches, qinfo = D.build_cohort(matches, players, teams, passes)
cc = D.cohort_counts(cohort)
expected = {"raw_event_rows": 643150, "pass_events_eventId8": 328657, "rows": 7600, "players": 439, "matches": 380, "teams": 20}
got = {**raw, **cc}
audit = pd.DataFrame({"expected": expected, "observed": {k: got[k] for k in expected}})
audit["match"] = audit.expected == audit.observed
print(audit); print(qinfo)
assert audit["match"].all()
for k, v in got.items(): METRICS[f"data.{k}"] = v
METRICS["data.null_substitution_team_matches"] = qinfo["null_substitution_team_matches"]
METRICS["data.goalkeeper_starters_excluded"] = qinfo["goalkeeper_starters_excluded"]
METRICS["data.role_counts"] = cohort.role.value_counts().to_dict()

# %% [markdown]
# ## 2. Pre-kickoff features (R-03, R-04; traps T1, T2) and the 3-start rule (R-05, T7)
# History uses strictly earlier kickoffs per player / team / opponent. No minutes or substitution data are used, so the 'null' substitution audit (R-12) is not triggered.

# %%
df = F.add_features(cohort, team_matches)
# leakage spot-check: recompute season mean for 200 random rows directly from earlier kickoffs
chk = df.sample(200, random_state=SEED)
recomp = [cohort[(cohort.player_id == r.player_id) & (cohort.kickoff_utc < r.kickoff_utc)].recorded_passes.mean()
          for r in chk.itertuples()]
assert np.allclose(np.nan_to_num(recomp, nan=-1), chk.p_mean_season.fillna(-1).values)
METRICS["check.prior_mean_recomputed_rows"] = 200
lost = df[~df.eligible]
METRICS["rows.eligible_total"] = int(df.eligible.sum())
METRICS["rows.lost_3start_total"] = int(len(lost))
for s in ["train", "val", "test"]:
    METRICS[f"rows.all.{s}"] = int((df.split == s).sum())
    METRICS[f"rows.eligible.{s}"] = int(((df.split == s) & df.eligible).sum())
    METRICS[f"rows.lost_3start.{s}"] = int(((df.split == s) & ~df.eligible).sum())
METRICS["rows.lost_3start_players"] = int(lost.player_id.nunique())
METRICS["rows.lost_3start_players_never_eligible"] = int(len(set(lost.player_id) - set(df[df.eligible].player_id)))
lost_by_team = lost.groupby("team_name").size().sort_values(ascending=False)
lost_by_team.rename("rows_lost").to_csv("results/rows_lost_by_team.csv")
lost.groupby(["player_id", "player_name", "team_name"]).size().rename("rows_lost").sort_values(ascending=False).to_csv("results/rows_lost_by_player.csv")
print(METRICS["rows.eligible_total"], METRICS["rows.lost_3start_total"], {s: METRICS[f"rows.eligible.{s}"] for s in ["train","val","test"]})

# %% [markdown]
# ## 3. Learned roles (R-08; traps T3, T6): PCA + k-means fit on training-period profiles only, applied forward to strictly earlier passes

# %%
sums = R.match_sums(passes, cohort)
tprof = R.train_profiles(cohort, sums, (cohort.kickoff_utc <= F.TRAIN_END).values)
rp = R.RolePipeline().fit(tprof)
print("players profiled on train:", len(tprof), "components:", rp.n_comp, "k:", rp.k, rp.silhouette)
print(rp.labels)
# Readable names given after inspecting the automatic centroid labels above (deterministic with seed 42).
# Wyscout y runs 0-100 across the pitch; low y = left flank for the attacking team.
READABLE = {"low mean_y0, high mean_width": "Left-flank wide", "high mean_y0, high mean_width": "Right-flank wide",
            "high accuracy, high share_simple": "Short-pass circulator", "high mean_dx_m, high share_high": "Deep long-ball distributor",
            "high share_smart, high mean_x0": "Advanced creator", "high share_head, low mean_length_m": "Target / aerial forward"}
rp.labels = {c: READABLE.get(v.split(": ", 1)[1], v) for c, v in rp.labels.items()}
print(rp.labels)
pprof = R.prior_profiles(cohort, sums)
S, lab = rp.transform(pprof)
role_feats = pd.DataFrame(S, columns=[f"pc{i+1}" for i in range(rp.n_comp)])
role_feats["learned_cluster"] = lab
role_feats[["match_id", "player_id"]] = pprof[["match_id", "player_id"]].values
df = df.merge(role_feats, on=["match_id", "player_id"], how="left")
df["learned_role"] = df.learned_cluster.map(lambda c: rp.labels.get(c, "none (no earlier passes)"))
assert (df.loc[df.eligible, "learned_cluster"] >= 0).all()
METRICS["roles.players_profiled_train"] = int(len(tprof))
METRICS["roles.pca_components"] = rp.n_comp
METRICS["roles.pca_explained_variance"] = [float(v) for v in rp.pca.explained_variance_ratio_]
METRICS["roles.pca_explained_variance_cum"] = float(rp.pca.explained_variance_ratio_.sum())
METRICS["roles.k"] = rp.k
METRICS["roles.silhouette_by_k"] = {str(k): v for k, v in rp.silhouette.items()}
METRICS["roles.cluster_labels"] = {str(k): v for k, v in rp.labels.items()}
ct = pd.crosstab(df.loc[df.eligible, "learned_role"], df.loc[df.eligible, "role"])
ct.to_csv("results/learned_vs_broad_role.csv"); print(ct)
pd.DataFrame(rp.pca.components_.T, index=R.PROFILE_COLS, columns=[f"pc{i+1}" for i in range(rp.n_comp)]).to_csv("results/pca_loadings.csv")
rp.centroids_z.to_csv("results/cluster_centroids_z.csv")

# %% [markdown]
# ## 4. Design matrices: three feature sets on identical rows (R-11, T6, T7)

# %%
E = df[df.eligible].copy().reset_index(drop=True)
tr, va, te = (E.split == "train").values, (E.split == "val").values, (E.split == "test").values
fill = {c: float(E.loc[tr, c].mean()) for c in ["team_roll5", "opp_allowed_role", "rest_days"]}
METRICS["features.filled_missing"] = {c: int(E[c].isna().sum()) for c in ["team_roll5", "opp_allowed_role", "rest_days"]}
Xb = F.design_base(E, fill)
broad = pd.get_dummies(E.role, prefix="role", dtype=float).drop(columns="role_Defender")
clus = pd.get_dummies(E.learned_cluster, prefix="cl", dtype=float).iloc[:, 1:]
pcs = E[[f"pc{i+1}" for i in range(rp.n_comp)]]
SETS = {"no_role": Xb, "broad_role": pd.concat([Xb, broad], axis=1), "learned_role": pd.concat([Xb, pcs, clus], axis=1)}
y = E.recorded_passes.values.astype(float)
for k, X in SETS.items(): print(k, X.shape)
METRICS["features.sets"] = {k: list(X.columns) for k, X in SETS.items()}
METRICS["check.overdispersion_train_var_over_mean"] = float(y[tr].var() / y[tr].mean())

# %% [markdown]
# ## 5. Baselines (R-06) and KNN: tuned on validation only (T4)

# %%
preds = pd.DataFrame(index=E.index)
preds["train_mean"] = y[tr | va].mean()
preds["season_mean"] = E.p_mean_season.values
preds["last5_mean"] = E.p_mean_last5.values
knn_grid, knn_k = M.tune_knn(Xb[tr], y[tr], Xb[va], y[va])
knn_grid.to_csv("results/tuning_knn.csv"); print(knn_grid)
preds["knn"] = M.fit_knn(Xb[tr | va], y[tr | va], knn_k)(Xb)
METRICS["tuning.knn.k"] = knn_k

# %% [markdown]
# ## 6. Regularised negative binomial GLMs (R-07, D-10): ridge vs lasso and lambda chosen by validation log score
# Same grid (2 penalties x 8 lambdas) for every feature set. Final model refit on train+validation with the chosen setting; the test period is scored once.

# %%
alphas, chosen = {}, {}
for name, X in SETS.items():
    grid, best, a_tr = M.tune_nb(X[tr], y[tr], X[va], y[va])
    grid.to_csv(f"results/tuning_nb_{name}.csv")
    m = M.NBGLM(best.penalty, best.lam).fit(X[tr | va], y[tr | va])   # dispersion re-estimated on train+val
    preds[f"nb_{name}"] = m.predict(X)
    alphas[name] = m.alpha; chosen[name] = m
    METRICS[f"tuning.nb_{name}.penalty"] = best.penalty
    METRICS[f"tuning.nb_{name}.lambda"] = float(best.lam)
    METRICS[f"tuning.nb_{name}.val_nll"] = float(best.val_nll)
    METRICS[f"model.nb_{name}.alpha_dispersion"] = float(m.alpha)
    m.coef.to_csv(f"results/coefficients_nb_{name}.csv")
    print(name, best.penalty, best.lam, round(best.val_nll, 4), "alpha", round(m.alpha, 4))

# %% [markdown]
# ## 7. Test evaluation, once per final model (R-09): error, log score, interval coverage, PIT

# %%
MODELS = ["train_mean", "season_mean", "last5_mean", "knn", "nb_no_role", "nb_broad_role", "nb_learned_role"]
yt = y[te]; rows = []
pits = {}
for mname in MODELS:
    r = {"model": mname, **M.point_metrics(yt, preds.loc[te, mname].values)}
    for k, v in r.items():
        if k != "model": METRICS[f"test.{mname}.{k}"] = v
    if mname.startswith("nb_"):
        dm, pits[mname] = M.dist_metrics(yt, preds.loc[te, mname].values, alphas[mname[3:]], RNG)
        r.update(dm)
        for k, v in dm.items(): METRICS[f"test.{mname}.{k}"] = v
    rows.append(r)
for s, msk in [("val", va)]:
    for mname in MODELS:
        METRICS[f"{s}.{mname}.mae"] = M.point_metrics(y[msk], preds.loc[msk, mname].values)["mae"]
res = pd.DataFrame(rows).set_index("model"); res.to_csv("results/test_metrics_table.csv"); print(res.round(3))

# %% [markdown]
# ## 8. Central question (R-11): does role information help? Block bootstrap over test matches (D-14)

# %%
T = E.loc[te, ["match_id"]].copy(); T["actual"] = yt
for mname in MODELS: T[mname] = preds.loc[te, mname].values
boot = M.block_bootstrap(T, MODELS, n_boot=1000, seed=SEED)
boot.to_csv("results/bootstrap_mae.csv", index=False)
for mname in MODELS:
    METRICS[f"test.{mname}.mae_ci95"] = [float(boot[mname].quantile(.025)), float(boot[mname].quantile(.975))]
for a, b in [("nb_broad_role", "nb_no_role"), ("nb_learned_role", "nb_no_role"), ("nb_learned_role", "nb_broad_role"),
             ("nb_no_role", "season_mean")]:
    d = boot[a] - boot[b]
    key = f"compare.{a}_minus_{b}.mae"
    METRICS[key + ".point"] = float(res.loc[a, "mae"] - res.loc[b, "mae"])
    METRICS[key + ".ci95"] = [float(d.quantile(.025)), float(d.quantile(.975))]
    METRICS[key + ".share_boot_below_0"] = float((d < 0).mean())
    print(key, round(METRICS[key + ".point"], 3), np.round(METRICS[key + ".ci95"], 3))
METRICS["test.rows"] = int(te.sum()); METRICS["test.matches"] = int(T.match_id.nunique())
METRICS["bootstrap.n_resamples"] = 1000; METRICS["bootstrap.unit"] = "test match"

# %% [markdown]
# ## 9. Simulated More/Less lines (R-10, D-12, T8, T10). SIMULATED: line = floor(season-to-date mean) + 0.5, outcome never used

# %%
BEST = "nb_learned_role"
E["sim_line"] = np.floor(E.p_mean_season) + 0.5
for mname in [m for m in MODELS if m.startswith("nb_")]:
    E[f"p_over_{mname}"] = M.nb_p_over(preds[mname].values, alphas[mname[3:]], E.sim_line.values)
E["actual_over"] = (E.recorded_passes > E.sim_line).astype(int)
Tt = E[te]
METRICS["sim.test_share_actual_over"] = float(Tt.actual_over.mean())
for mname in [m for m in MODELS if m.startswith("nb_")]:
    p = Tt[f"p_over_{mname}"].clip(1e-6, 1 - 1e-6)
    METRICS[f"sim.{mname}.brier"] = float(((p - Tt.actual_over) ** 2).mean())
    METRICS[f"sim.{mname}.logloss"] = float(-(Tt.actual_over * np.log(p) + (1 - Tt.actual_over) * np.log(1 - p)).mean())
METRICS["sim.constant_0.5.brier"] = 0.25
bins = np.linspace(0, 1, 11)
rel = Tt.assign(b=pd.cut(Tt[f"p_over_{BEST}"], bins, include_lowest=True)).groupby("b", observed=True).agg(
    mean_p=(f"p_over_{BEST}", "mean"), obs=("actual_over", "mean"), n=("actual_over", "size")).reset_index()
rel.to_csv("results/reliability_p_over.csv", index=False)
print({k: v for k, v in METRICS.items() if k.startswith("sim.")})

# %% [markdown]
# ## 10. Prediction output (R-14): one row per test player-match, plus a demo table

# %%
lo80, hi80 = M.nb_interval(preds[BEST].values, alphas[BEST[3:]], 0.8)
E["pred_lo80"], E["pred_hi80"] = lo80, hi80
out = E.loc[te, ["match_id", "kickoff_utc", "player_id", "player_name", "team_name", "opponent_name", "role", "learned_role"]].copy()
out["actual"] = yt
for mname in MODELS: out[f"pred_{mname}"] = preds.loc[te, mname].values.round(2)
out["pi80_low_nb_learned_role"] = E.loc[te, "pred_lo80"].values
out["pi80_high_nb_learned_role"] = E.loc[te, "pred_hi80"].values
out["simulated_line"] = E.loc[te, "sim_line"].values
out["p_over_nb_learned_role"] = E.loc[te, f"p_over_{BEST}"].values.round(3)
out["p_over_nb_no_role"] = E.loc[te, "p_over_nb_no_role"].values.round(3)
out["simulated"] = True
out.to_csv("results/predictions_test.csv", index=False)
# demo selection rule (outcome-free): final matchday 2018-05-13, each of the first 8 matches by match_id,
# the starter with the highest learned-role forecast
last = out[out.kickoff_utc.dt.date == pd.Timestamp("2018-05-13").date()]
demo = (last.sort_values(["match_id", "pred_nb_learned_role"], ascending=[True, False])
        .groupby("match_id").head(1).head(8))
demo = demo[["player_name", "team_name", "opponent_name", "role", "learned_role", "pred_nb_learned_role",
             "pi80_low_nb_learned_role", "pi80_high_nb_learned_role", "simulated_line", "p_over_nb_learned_role", "actual", "simulated"]]
demo.to_csv("results/demo_table.csv", index=False); print(demo.to_string())
METRICS["demo.rule"] = "2018-05-13 fixtures, first 8 by match_id, top learned-role forecast per match"

# %% [markdown]
# ## 11. Figures (R-13): all saved to figures/ at 1920x1080

# %%
# Fig 1: target distribution overall and by broad role
fig, ax = plt.subplots(1, 2)
ax[0].hist(cohort.recorded_passes, bins=np.arange(0, 140, 4), color=PAL[0])
ax[0].set(title="All 7,600 starter-matches", xlabel="Passes attempted in match (count)", ylabel="Player-matches")
for i, r in enumerate(["Defender", "Midfielder", "Forward"]):
    ax[1].hist(cohort.loc[cohort.role == r, "recorded_passes"], bins=np.arange(0, 140, 4), histtype="step", lw=2.5, color=PAL[i], label=r)
ax[1].set(title="By broad role", xlabel="Passes attempted in match (count)"); ax[1].legend(frameon=False)
fig.suptitle(f"Target is overdispersed: mean {cc['target_mean']:.1f}, variance {cc['target_var']:.0f}", fontsize=20)
save(fig, "fig01_target_distribution.png")

# Fig 2: rolling feature example (player with most starts in demo teams)
pid = cohort.groupby("player_id").size().idxmax()
pp = df[df.player_id == pid]
fig, ax = plt.subplots()
ax.plot(pp.kickoff_utc, pp.recorded_passes, "o", color=PAL[5], label="Actual passes (that match)")
ax.plot(pp.kickoff_utc, pp.p_mean_last5, "-", lw=3, color=PAL[0], label="Last-5 mean (earlier starts only)")
ax.plot(pp.kickoff_utc, pp.p_mean_season, "-", lw=3, color=PAL[1], label="Season-to-date mean (earlier starts only)")
for d, c in [(F.TRAIN_END, "train | val"), (F.VAL_END, "val | test")]:
    ax.axvline(d, color="k", ls=":"); ax.text(d, ax.get_ylim()[1] * .97, " " + c, va="top")
ax.set(title=f"Pre-kickoff history features: {pp.player_name.iloc[0]} ({pp.team_name.iloc[-1]})", xlabel="Kickoff date", ylabel="Passes attempted (count)")
ax.legend(frameon=False, loc="lower left"); save(fig, "fig02_rolling_feature_example.png")

# Fig 3: PCA scree + loadings
fig, ax = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1, 1.4]})
ev = rp.pca_full.explained_variance_ratio_
ax[0].bar(range(1, len(ev) + 1), ev, color=[PAL[0] if i < rp.n_comp else PAL[5] for i in range(len(ev))])
ax[0].plot(range(1, len(ev) + 1), np.cumsum(ev), "o-", color=PAL[1]); ax[0].axhline(.85, ls=":", color="k")
ax[0].set(title=f"Scree: {rp.n_comp} PCs reach 85%", xlabel="Principal component", ylabel="Explained variance ratio")
L = pd.read_csv("results/pca_loadings.csv", index_col=0).iloc[:, :3]
im = ax[1].imshow(L.values, cmap="RdBu_r", vmin=-.7, vmax=.7, aspect="auto")
ax[1].set_yticks(range(len(L)), L.index); ax[1].set_xticks(range(3), L.columns); ax[1].set_title("Loadings, first 3 PCs")
fig.colorbar(im, ax=ax[1]); save(fig, "fig03_pca_scree_loadings.png")

# Fig 4: clusters in PC1-PC2 (training players)
fig, ax = plt.subplots()
broad_of = cohort.drop_duplicates("player_id").set_index("player_id").role
for c in range(rp.k):
    s = rp.train_scores[rp.train_labels == c]
    ax.scatter(s[:, 0], s[:, 1], s=40, color=PAL[c], alpha=.8, label=rp.labels[c] + f" (n={len(s)})")
ax.set(title=f"Learned passing roles: k-means (k={rp.k}) on training-period profiles", xlabel="PC1 score", ylabel="PC2 score")
ax.legend(frameon=False, fontsize=11, loc="best"); save(fig, "fig04_role_clusters.png")

# Fig 5: model comparison MAE with bootstrap 95% CI
fig, ax = plt.subplots()
lbl = {"train_mean": "Constant mean", "season_mean": "Season-to-date mean", "last5_mean": "Last-5 mean", "knn": f"KNN (k={knn_k})",
       "nb_no_role": "NB GLM, no role", "nb_broad_role": "NB GLM + broad role", "nb_learned_role": "NB GLM + learned role"}
mae = [res.loc[m, "mae"] for m in MODELS]
ci = np.array([METRICS[f"test.{m}.mae_ci95"] for m in MODELS])
cols = [PAL[5]] * 4 + [PAL[0], PAL[1], PAL[2]]
ax.barh(range(len(MODELS)), mae, xerr=[np.array(mae) - ci[:, 0], ci[:, 1] - np.array(mae)], color=cols, capsize=6)
ax.set_yticks(range(len(MODELS)), [lbl[m] for m in MODELS]); ax.invert_yaxis()
for i, v in enumerate(mae): ax.text(v + .3, i + .3, f"{v:.2f}", fontsize=13)
ax.set(title=f"Test MAE (Apr-May 2018, {int(te.sum())} player-matches), 95% match-block bootstrap CI", xlabel="Mean absolute error (passes)")
save(fig, "fig05_model_comparison_mae.png")

# Fig 6: predicted vs actual
fig, ax = plt.subplots(figsize=(9, 8))
hb = ax.hexbin(preds.loc[te, BEST], yt, gridsize=35, cmap="Blues", mincnt=1)
ax.plot([0, 130], [0, 130], "k--", lw=1.5); fig.colorbar(hb, label="Player-matches")
ax.set(title="Test period: forecast vs actual (NB + learned role)", xlabel="Forecast mean passes", ylabel="Actual passes (count)")
save(fig, "fig06_pred_vs_actual.png")

# Fig 7: reliability of P(over simulated line) + PIT histogram
fig, ax = plt.subplots(1, 2)
ax[0].plot([0, 1], [0, 1], "k--"); ax[0].plot(rel.mean_p, rel.obs, "o-", color=PAL[0], ms=8)
for r in rel.itertuples(): ax[0].annotate(str(r.n), (r.mean_p, r.obs), textcoords="offset points", xytext=(5, -14), fontsize=10)
ax[0].set(title="Reliability: P(More) at SIMULATED line", xlabel="Forecast probability of More", ylabel="Observed share More")
ax[1].hist(pits[BEST], bins=10, range=(0, 1), color=PAL[2], edgecolor="w"); ax[1].axhline(len(yt) / 10, ls="--", color="k")
ax[1].set(title="Randomised PIT (flat = calibrated)", xlabel="PIT value", ylabel="Player-matches")
save(fig, "fig07_calibration_reliability_pit.png")

# Fig 8: interval coverage
fig, ax = plt.subplots()
lv = [50, 80, 90]; w = .25
for j, mname in enumerate(["nb_no_role", "nb_broad_role", "nb_learned_role"]):
    ax.bar(np.arange(3) + (j - 1) * w, [METRICS[f"test.{mname}.coverage_{l}"] * 100 for l in lv], w, color=PAL[j], label=lbl[mname])
ax.scatter(np.arange(3), lv, marker="_", s=2500, color="k", zorder=5, label="Nominal")
ax.set_xticks(range(3), [f"{l}% interval" for l in lv]); ax.set(ylabel="Empirical coverage on test (%)", title="Prediction interval coverage (test)", ylim=(0, 100))
ax.legend(frameon=False, loc="upper left"); save(fig, "fig08_interval_coverage.png")

# Fig 9: residuals by month and by role
Tt2 = E[te | va].assign(resid=y[te | va] - preds.loc[te | va, BEST].values)
fig, ax = plt.subplots(1, 2)
mm = Tt2.groupby(Tt2.kickoff_utc.dt.to_period("M")).resid.agg(["mean", "sem"])
ax[0].errorbar(mm.index.astype(str), mm["mean"], yerr=1.96 * mm["sem"], fmt="o-", color=PAL[0], capsize=5)
ax[0].axhline(0, color="k", ls=":"); ax[0].set(title="Mean residual by month (val + test)", xlabel="Month", ylabel="Actual - forecast (passes)")
br = Tt2.groupby("role").resid.agg(["mean", "sem"])
ax[1].bar(br.index, br["mean"], yerr=1.96 * br["sem"], color=PAL[:3], capsize=6); ax[1].axhline(0, color="k")
ax[1].set(title="Mean residual by broad role", ylabel="Actual - forecast (passes)"); save(fig, "fig09_residuals.png")

# Fig 10: demo chart
fig, ax = plt.subplots()
d = demo.reset_index(drop=True)
yy = np.arange(len(d))
ax.hlines(yy, d.pi80_low_nb_learned_role, d.pi80_high_nb_learned_role, color=PAL[0], lw=6, alpha=.35, label="80% prediction interval")
ax.plot(d.pred_nb_learned_role, yy, "o", color=PAL[0], ms=11, label="Forecast mean")
ax.plot(d.simulated_line, yy, "|", color=PAL[1], ms=26, mew=3, label="SIMULATED line")
ax.plot(d.actual, yy, "x", color="k", ms=11, mew=2.5, label="Actual (revealed after)")
for i, r in d.iterrows():
    ax.text(ax.get_xlim()[1] if False else 132, i, f"P(More)={r.p_over_nb_learned_role:.2f}", va="center", fontsize=13)
ax.set_yticks(yy, [f"{r.player_name} ({r.team_name[:14]})" for r in d.itertuples()]); ax.invert_yaxis()
ax.set_xlim(0, 160); ax.set(xlabel="Passes attempted (count)", title="Historical demo, 13 May 2018: forecasts vs SIMULATED More/Less lines")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.12), ncol=4, fontsize=12); save(fig, "fig10_demo_predictions.png")
print(sorted(os.listdir("figures")))

# %% [markdown]
# ## 12. Save metrics.json (single source of numbers for the Documenter)

# %%
METRICS["runtime_seconds_notebook"] = round(time.time() - T0, 1)
METRICS["env.python"] = platform.python_version()
with open("results/metrics.json", "w") as f: json.dump(METRICS, f, indent=1, default=str)
print(len(METRICS), "metric keys saved")
