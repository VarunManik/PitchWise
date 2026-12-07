"""Pre-kickoff features. Every feature for a row uses only kickoffs strictly earlier than the row's kickoff.

Ties: a player or a team never has two fixtures at the same kickoff (asserted), so a per-player or
per-team shift(1) after sorting by kickoff is strictly earlier. Other fixtures sharing the same kickoff
are never used, because features are keyed on the player, the team or the opponent only.
"""
import numpy as np
import pandas as pd

TRAIN_END = pd.Timestamp("2018-01-31 23:59:59")   # D-08 option B
VAL_END = pd.Timestamp("2018-03-31 23:59:59")
EWM_HALFLIFE = 3   # fixed, not tuned
ROLL_TEAM = 5
ROLL_OPP = 5


def split_of(ts):
    return np.where(ts <= TRAIN_END, "train", np.where(ts <= VAL_END, "val", "test"))


def add_features(df, tdf):
    df = df.sort_values(["kickoff_utc", "match_id", "team_id", "player_id"]).reset_index(drop=True)
    assert not df.duplicated(["player_id", "kickoff_utc"]).any(), "player has two fixtures at one kickoff"
    assert not tdf.duplicated(["team_id", "kickoff_utc"]).any(), "team has two fixtures at one kickoff"

    g = df.groupby("player_id", sort=False)["recorded_passes"]
    df["p_n_prior"] = df.groupby("player_id").cumcount()
    df["p_mean_season"] = g.transform(lambda s: s.shift(1).expanding().mean())
    df["p_mean_last3"] = g.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    df["p_mean_last5"] = g.transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean())
    df["p_ewm"] = g.transform(lambda s: s.shift(1).ewm(halflife=EWM_HALFLIFE).mean())

    t = tdf.sort_values(["team_id", "kickoff_utc"]).copy()
    gt = t.groupby("team_id")
    t["team_roll5"] = gt["team_passes"].transform(lambda s: s.shift(1).rolling(ROLL_TEAM, min_periods=1).mean())
    t["rest_days"] = gt["kickoff_utc"].diff().dt.total_seconds() / 86400.0
    df = df.merge(t[["match_id", "team_id", "team_roll5", "rest_days"]], on=["match_id", "team_id"], how="left")

    # passes allowed by the opponent to starters of the same broad role, in the opponent's earlier matches
    a = (df.groupby(["match_id", "kickoff_utc", "opponent_id", "role"])["recorded_passes"].mean()
         .rename("allowed").reset_index().sort_values(["opponent_id", "role", "kickoff_utc"]))
    a["opp_allowed_role"] = a.groupby(["opponent_id", "role"])["allowed"].transform(
        lambda s: s.shift(1).rolling(ROLL_OPP, min_periods=1).mean())
    df = df.merge(a[["match_id", "opponent_id", "role", "opp_allowed_role"]],
                  on=["match_id", "opponent_id", "role"], how="left")
    df = df.sort_values(["kickoff_utc", "match_id", "team_id", "player_id"]).reset_index(drop=True)
    df["split"] = split_of(df.kickoff_utc)
    df["eligible"] = df.p_n_prior >= 3   # R-05: at least three earlier starts
    return df


BASE_FEATURES = ["log_p_mean_season", "log_p_mean_last3", "log_p_mean_last5", "log_p_ewm",
                 "log_n_prior", "log_team_roll5", "log_opp_allowed_role", "was_home", "rest_days_c"]


def design_base(df, fill_values):
    """Transform raw history features to model inputs. fill_values come from training rows only."""
    X = pd.DataFrame(index=df.index)
    for c in ["p_mean_season", "p_mean_last3", "p_mean_last5", "p_ewm"]:
        X["log_" + c] = np.log(df[c].clip(lower=1))
    X["log_n_prior"] = np.log1p(df.p_n_prior)
    X["log_team_roll5"] = np.log(df.team_roll5.fillna(fill_values["team_roll5"]))
    X["log_opp_allowed_role"] = np.log(df.opp_allowed_role.fillna(fill_values["opp_allowed_role"]).clip(lower=1))
    X["was_home"] = df.was_home.astype(float)
    X["rest_days_c"] = df.rest_days.fillna(fill_values["rest_days"]).clip(2, 14)
    return X
