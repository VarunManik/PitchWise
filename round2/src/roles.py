"""Learned role features (D-11): passing-style profiles -> standardise -> PCA (85% variance) -> k-means.

Fit: profiles aggregated over each player's TRAINING-period starts (>= 3 training starts).
Apply: for every cohort row, the player's profile from strictly earlier starts only, transformed
with the train-fitted scaler / PCA / k-means. Volume (passes per match) is deliberately NOT in the
profile, so the learned role describes style, not the target's level.
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

SUB = ["Simple pass", "High pass", "Head pass", "Cross", "Launch", "Smart pass"]
PROFILE_COLS = [f"share_{s.split()[0].lower()}" for s in SUB] + [
    "mean_x0", "mean_y0", "mean_width", "mean_length_m", "mean_dx_m", "forward_share", "accuracy"]
SEED = 42


def match_sums(passes, cohort):
    """Sufficient statistics of each starter's passes in each match (starts only)."""
    p = passes.merge(cohort[["match_id", "player_id"]], on=["match_id", "player_id"], how="inner").copy()
    p["width"] = (p.y0 - 50).abs()
    p["fwd"] = (p.dx_m > 0).astype(float)
    p["has_end"] = p.length_m.notna().astype(float)
    agg = {"n": ("x0", "size"), "sx0": ("x0", "sum"), "sy0": ("y0", "sum"), "swidth": ("width", "sum"),
           "slen": ("length_m", "sum"), "sdx": ("dx_m", "sum"), "sfwd": ("fwd", "sum"),
           "sacc": ("accurate", "sum"), "nend": ("has_end", "sum")}
    s = p.groupby(["match_id", "player_id"]).agg(**agg)
    for sub in SUB:
        s["c_" + sub] = p[p.subtype == sub].groupby(["match_id", "player_id"]).size()
    return s.fillna(0).reset_index()


def sums_to_profile(s):
    out = pd.DataFrame(index=s.index)
    n = s["n"].replace(0, np.nan)
    for sub, col in zip(SUB, PROFILE_COLS[:6]):
        out[col] = s["c_" + sub] / n
    out["mean_x0"] = s.sx0 / n
    out["mean_y0"] = s.sy0 / n
    out["mean_width"] = s.swidth / n
    ne = s.nend.replace(0, np.nan)
    out["mean_length_m"] = s.slen / ne
    out["mean_dx_m"] = s.sdx / ne
    out["forward_share"] = s.sfwd / ne
    out["accuracy"] = s.sacc / n
    return out


STAT_COLS = ["n", "sx0", "sy0", "swidth", "slen", "sdx", "sfwd", "sacc", "nend"] + ["c_" + s for s in SUB]


def prior_profiles(cohort, sums):
    """Per cohort row: profile from the player's strictly earlier starts."""
    d = cohort[["match_id", "player_id", "kickoff_utc"]].merge(sums, on=["match_id", "player_id"], how="left")
    d[STAT_COLS] = d[STAT_COLS].fillna(0)
    d = d.sort_values(["player_id", "kickoff_utc"])
    cum = d.groupby("player_id")[STAT_COLS].transform(lambda c: c.cumsum().shift(1))
    prof = sums_to_profile(cum)
    prof[["match_id", "player_id"]] = d[["match_id", "player_id"]]
    return prof


def train_profiles(cohort, sums, train_mask):
    d = cohort.loc[train_mask, ["match_id", "player_id"]].merge(sums, on=["match_id", "player_id"], how="left")
    d[STAT_COLS] = d[STAT_COLS].fillna(0)
    starts = d.groupby("player_id").size()
    tot = d.groupby("player_id")[STAT_COLS].sum()
    tot = tot[starts.reindex(tot.index) >= 3]
    return sums_to_profile(tot).dropna()


class RolePipeline:
    def __init__(self, var_target=0.85, k_range=range(3, 9)):
        self.var_target, self.k_range = var_target, list(k_range)

    def fit(self, prof):
        X = prof[PROFILE_COLS].values
        self.scaler = StandardScaler().fit(X)
        Z = self.scaler.transform(X)
        self.pca_full = PCA(random_state=SEED).fit(Z)
        cum = np.cumsum(self.pca_full.explained_variance_ratio_)
        self.n_comp = int(np.searchsorted(cum, self.var_target) + 1)
        self.pca = PCA(n_components=self.n_comp, random_state=SEED).fit(Z)
        S = self.pca.transform(Z)
        self.silhouette = {}
        for k in self.k_range:
            km = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit(S)
            self.silhouette[k] = float(silhouette_score(S, km.labels_))
        self.k = max(self.silhouette, key=self.silhouette.get)
        self.km = KMeans(n_clusters=self.k, n_init=20, random_state=SEED).fit(S)
        self.train_scores = S
        self.train_labels = self.km.labels_
        self.train_players = prof.index.values
        self.labels = self._name_clusters(prof)
        return self

    def _name_clusters(self, prof):
        """Readable label from each cluster's two most extreme standardised profile features."""
        z = pd.DataFrame(self.scaler.transform(prof[PROFILE_COLS].values), columns=PROFILE_COLS)
        z["c"] = self.train_labels
        cent = z.groupby("c").mean()
        names = {}
        for c, row in cent.iterrows():
            top = row.abs().sort_values(ascending=False).index[:2]
            names[c] = f"C{c}: " + ", ".join(("high " if row[t] > 0 else "low ") + t for t in top)
        self.centroids_z = cent
        return names

    def transform(self, prof):
        X = prof[PROFILE_COLS]
        ok = X.notna().all(axis=1).values
        S = np.full((len(X), self.n_comp), np.nan)
        lab = np.full(len(X), -1)
        if ok.any():
            S[ok] = self.pca.transform(self.scaler.transform(X.values[ok]))
            lab[ok] = self.km.predict(S[ok])
        return S, lab
