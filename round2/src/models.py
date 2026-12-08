"""Baselines, KNN and regularised negative binomial GLMs, plus shared metric code."""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler

SEED = 42
LAMBDAS = np.logspace(-4, -0.5, 8)          # same grid for every feature set (equal tuning budget)
PENALTIES = {"ridge": 0.0, "lasso": 1.0}    # statsmodels L1_wt
KNN_K = [5, 10, 20, 40, 80, 160]


# ---------- negative binomial helpers ----------
def nb_params(mu, alpha):
    n = 1.0 / alpha
    p = n / (n + mu)
    return n, p


def nb_logpmf(y, mu, alpha):
    n, p = nb_params(mu, alpha)
    return stats.nbinom.logpmf(y, n, p)


def nb_interval(mu, alpha, level):
    n, p = nb_params(mu, alpha)
    lo = stats.nbinom.ppf((1 - level) / 2, n, p)
    hi = stats.nbinom.ppf(1 - (1 - level) / 2, n, p)
    return lo, hi


def nb_p_over(mu, alpha, line):
    """P(Y > line) for a half-integer line."""
    n, p = nb_params(mu, alpha)
    return stats.nbinom.sf(np.floor(line), n, p)


def randomized_pit(y, mu, alpha, rng):
    n, p = nb_params(mu, alpha)
    lo = stats.nbinom.cdf(y - 1, n, p)
    hi = stats.nbinom.cdf(y, n, p)
    return lo + rng.uniform(size=len(y)) * (hi - lo)


# ---------- models ----------
def estimate_alpha(X, y):
    """ML estimate of NB2 dispersion with an unpenalised fit on the given (training) rows."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = sm.NegativeBinomial(y, sm.add_constant(X), loglike_method="nb2").fit(disp=0, maxiter=200)
    return float(np.asarray(res.params)[-1])


class NBGLM:
    def __init__(self, penalty, lam, alpha=None):
        self.penalty, self.lam, self.alpha = penalty, lam, alpha

    def fit(self, X, y):
        self.cols = list(X.columns)
        self.scaler = StandardScaler().fit(X.values)
        Z = sm.add_constant(self.scaler.transform(X.values), has_constant="add")
        if self.alpha is None:
            self.alpha = estimate_alpha(self.scaler.transform(X.values), y)
        pen = np.r_[0.0, np.full(Z.shape[1] - 1, self.lam)]   # intercept not penalised
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.res = sm.GLM(y, Z, family=sm.families.NegativeBinomial(alpha=self.alpha)).fit_regularized(
                alpha=pen, L1_wt=PENALTIES[self.penalty], maxiter=500)
        self.coef = pd.Series(self.res.params, index=["const"] + self.cols)
        return self

    def predict(self, X):
        Z = sm.add_constant(self.scaler.transform(X[self.cols].values), has_constant="add")
        return np.exp(Z @ self.coef.values)


def tune_nb(Xtr, ytr, Xva, yva):
    """Grid over penalty x lambda; selection by mean validation NB log score. Dispersion from train."""
    scaler = StandardScaler().fit(Xtr.values)
    alpha = estimate_alpha(scaler.transform(Xtr.values), ytr)
    rows = []
    for pen in PENALTIES:
        for lam in LAMBDAS:
            m = NBGLM(pen, lam, alpha).fit(Xtr, ytr)
            mu = m.predict(Xva)
            rows.append(dict(penalty=pen, lam=lam, val_nll=float(-nb_logpmf(yva, mu, alpha).mean()),
                             val_mae=float(np.abs(yva - mu).mean()), n_nonzero=int((m.coef.abs() > 1e-8).sum() - 1)))
    grid = pd.DataFrame(rows)
    best = grid.loc[grid.val_nll.idxmin()]
    return grid, best, alpha


def tune_knn(Xtr, ytr, Xva, yva):
    sc = StandardScaler().fit(Xtr.values)
    rows = []
    for k in KNN_K:
        knn = KNeighborsRegressor(n_neighbors=k).fit(sc.transform(Xtr.values), ytr)
        rows.append(dict(k=k, val_mae=float(np.abs(yva - knn.predict(sc.transform(Xva.values))).mean())))
    grid = pd.DataFrame(rows)
    return grid, int(grid.loc[grid.val_mae.idxmin(), "k"])


def fit_knn(X, y, k):
    sc = StandardScaler().fit(X.values)
    knn = KNeighborsRegressor(n_neighbors=k).fit(sc.transform(X.values), y)
    return lambda Xn: knn.predict(sc.transform(Xn[X.columns].values))


# ---------- metrics ----------
def point_metrics(y, yhat):
    e = y - yhat
    return {"mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean())), "bias": float(-e.mean())}


def dist_metrics(y, mu, alpha, rng):
    out = {"nll": float(-nb_logpmf(y, mu, alpha).mean())}
    for lvl in (0.5, 0.8, 0.9):
        lo, hi = nb_interval(mu, alpha, lvl)
        out[f"coverage_{int(lvl*100)}"] = float(((y >= lo) & (y <= hi)).mean())
        out[f"width_{int(lvl*100)}"] = float((hi - lo).mean())
    pit = randomized_pit(y, mu, alpha, rng)
    out["pit_ks_stat"] = float(stats.kstest(pit, "uniform").statistic)
    return out, pit


def block_bootstrap(df, cols, n_boot=1000, seed=SEED):
    """Resample test MATCHES with replacement; returns per-resample MAE for each prediction column."""
    rng = np.random.default_rng(seed)
    err = {c: (df.actual - df[c]).abs().values for c in cols}
    codes, uniq = pd.factorize(df.match_id)
    sums = {c: np.bincount(codes, weights=err[c]) for c in cols}
    cnt = np.bincount(codes)
    out = {c: np.empty(n_boot) for c in cols}
    for b in range(n_boot):
        idx = rng.integers(0, len(uniq), len(uniq))
        w = np.bincount(idx, minlength=len(uniq))
        for c in cols:
            out[c][b] = (w * sums[c]).sum() / (w * cnt).sum()
    return pd.DataFrame(out)


# ---------- round 2: Poisson GLM (G2) ----------
class PoissonGLM(NBGLM):
    def fit(self, X, y):
        self.cols = list(X.columns)
        self.scaler = StandardScaler().fit(X.values)
        Z = sm.add_constant(self.scaler.transform(X.values), has_constant="add")
        pen = np.r_[0.0, np.full(Z.shape[1] - 1, self.lam)]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.res = sm.GLM(y, Z, family=sm.families.Poisson()).fit_regularized(
                alpha=pen, L1_wt=PENALTIES[self.penalty], maxiter=500)
        self.coef = pd.Series(self.res.params, index=["const"] + self.cols)
        return self


def tune_poisson(Xtr, ytr, Xva, yva):
    rows = []
    for pen in PENALTIES:
        for lam in LAMBDAS:
            mu = PoissonGLM(pen, lam).fit(Xtr, ytr).predict(Xva)
            rows.append(dict(penalty=pen, lam=lam, val_nll=float(-stats.poisson.logpmf(yva, mu).mean())))
    grid = pd.DataFrame(rows)
    return grid, grid.loc[grid.val_nll.idxmin()]


def poisson_dist_metrics(y, mu, rng):
    out = {"nll": float(-stats.poisson.logpmf(y, mu).mean())}
    for lvl in (0.5, 0.8, 0.9):
        lo, hi = stats.poisson.ppf((1 - lvl) / 2, mu), stats.poisson.ppf(1 - (1 - lvl) / 2, mu)
        out[f"coverage_{int(lvl*100)}"] = float(((y >= lo) & (y <= hi)).mean())
        out[f"width_{int(lvl*100)}"] = float((hi - lo).mean())
    lo, hi = stats.poisson.cdf(y - 1, mu), stats.poisson.cdf(y, mu)
    pit = lo + rng.uniform(size=len(y)) * (hi - lo)
    out["pit_ks_stat"] = float(stats.kstest(pit, "uniform").statistic)
    return out, pit
