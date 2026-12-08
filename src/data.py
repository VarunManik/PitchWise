"""Load the Wyscout EPL 2017-18 files and build the working cohort.

One cohort row = one listed starting outfield player in one match.
Target recorded_passes = count of eventId 8 (Pass) events, successful or not.
eventId 3 (free kicks, corners, throw-ins, goal kicks) is excluded by construction.
"""
import json
import os
from collections import Counter

import numpy as np
import pandas as pd

PASS_EVENT_ID = 8
RESTART_EVENT_ID = 3
ACCURATE_TAG = 1801
SUBTYPES = ["Simple pass", "High pass", "Head pass", "Cross", "Launch", "Smart pass", "Hand pass"]


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _find(data_dir, name):
    """Find NAME.json in data_dir or a subfolder (events/, matches/), or inside NAME.zip."""
    import zipfile
    stem = name[:-5]
    sub = stem.split("_")[0]
    for d in (data_dir, os.path.join(data_dir, sub)):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return _load(p)
        z = os.path.join(d, stem + ".zip")
        if os.path.exists(z):
            with zipfile.ZipFile(z) as zf:
                with zf.open(name) as f:
                    return json.loads(f.read().decode("utf-8"))
    raise FileNotFoundError(f"{name} (or {stem}.zip) not found in {data_dir}")


def load_raw(data_dir, league="England"):
    """Wyscout public-dataset format: events_<League>.json, matches_<League>.json, players.json, teams.json
    (flat in data_dir, or in events/ and matches/ subfolders; events may be zipped as events_<League>.zip)."""
    events = _find(data_dir, f"events_{league}.json")
    matches = _find(data_dir, f"matches_{league}.json")
    players = _find(data_dir, "players.json")
    teams = _find(data_dir, "teams.json")
    return events, matches, players, teams


def raw_counts(events, matches):
    ids = Counter(e["eventId"] for e in events)
    return {
        "raw_event_rows": len(events),
        "pass_events_eventId8": ids[PASS_EVENT_ID],
        "restart_events_eventId3_excluded": ids[RESTART_EVENT_ID],
        "matches": len(matches),
    }


def pass_table(events):
    """One row per Pass event with the fields used for role profiles.
    Wyscout positions are percentages of pitch length/width, attacking left to right.
    """
    rows = []
    for e in events:
        if e["eventId"] != PASS_EVENT_ID:
            continue
        pos = e["positions"]
        x0, y0 = pos[0]["x"], pos[0]["y"]
        if len(pos) > 1:
            x1, y1 = pos[1]["x"], pos[1]["y"]
        else:
            x1, y1 = np.nan, np.nan
        rows.append((e["matchId"], e["playerId"], e["teamId"], e["subEventName"], x0, y0, x1, y1,
                     any(t["id"] == ACCURATE_TAG for t in e["tags"])))
    df = pd.DataFrame(rows, columns=["match_id", "player_id", "team_id", "subtype", "x0", "y0", "x1", "y1", "accurate"])
    # metres on a 105 x 68 pitch
    df["dx_m"] = (df.x1 - df.x0) * 1.05
    df["dy_m"] = (df.y1 - df.y0) * 0.68
    df["length_m"] = np.sqrt(df.dx_m ** 2 + df.dy_m ** 2)
    return df


def clean_name(name):
    """players.json stores some names double-escaped (e.g. 'M. \\u00d6zil')."""
    if "\\u" in name and name.isascii():
        import codecs
        return codecs.decode(name, "unicode_escape")
    return name


def build_cohort(matches, players, teams, passes):
    pl = {p["wyId"]: p for p in players}
    tm = {t["wyId"]: t for t in teams}
    counts = passes.groupby(["match_id", "player_id"]).size()
    team_counts = passes.groupby(["match_id", "team_id"]).size()
    rows, team_rows, null_subs, gk_starters = [], [], [], 0
    for mt in matches:
        td = mt["teamsData"]
        for tid, t in td.items():
            opp = [x for x in td if x != tid][0]
            subs = t["formation"].get("substitutions")
            if subs == "null":
                null_subs.append((mt["wyId"], clean_name(tm[int(tid)]["name"])))
            team_rows.append(dict(match_id=mt["wyId"], kickoff_utc=mt["dateutc"], team_id=int(tid),
                                  team_name=clean_name(tm[int(tid)]["name"]), opponent_id=int(opp),
                                  opponent_name=clean_name(tm[int(opp)]["name"]), was_home=t["side"] == "home",
                                  team_passes=int(team_counts.get((mt["wyId"], int(tid)), 0))))
            for s in t["formation"]["lineup"]:
                p = pl.get(s["playerId"])
                role = p["role"]["name"] if p else None
                if role == "Goalkeeper":
                    gk_starters += 1
                    continue
                rows.append(dict(
                    match_id=mt["wyId"], kickoff_utc=mt["dateutc"], player_id=s["playerId"],
                    player_name=clean_name(p["shortName"]) if p else str(s["playerId"]),
                    team_id=int(tid), team_name=clean_name(tm[int(tid)]["name"]),
                    opponent_id=int(opp), opponent_name=clean_name(tm[int(opp)]["name"]),
                    role=role, is_starter=True, was_home=t["side"] == "home",
                    recorded_passes=int(counts.get((mt["wyId"], s["playerId"]), 0)),
                ))
    df = pd.DataFrame(rows)
    df["kickoff_utc"] = pd.to_datetime(df.kickoff_utc)
    tdf = pd.DataFrame(team_rows)
    tdf["kickoff_utc"] = pd.to_datetime(tdf.kickoff_utc)
    df = df.sort_values(["kickoff_utc", "match_id", "team_id", "player_id"]).reset_index(drop=True)
    info = {"null_substitution_team_matches": len(null_subs), "null_substitution_records": null_subs,
            "goalkeeper_starters_excluded": gk_starters}
    return df, tdf.sort_values(["kickoff_utc", "match_id", "team_id"]).reset_index(drop=True), info


def cohort_counts(df):
    return {
        "rows": int(len(df)), "columns_core": 10, "players": int(df.player_id.nunique()),
        "matches": int(df.match_id.nunique()), "teams": int(df.team_name.nunique()),
        "first_kickoff": str(df.kickoff_utc.min()), "last_kickoff": str(df.kickoff_utc.max()),
        "target_mean": float(df.recorded_passes.mean()), "target_var": float(df.recorded_passes.var()),
        "target_var_over_mean": float(df.recorded_passes.var() / df.recorded_passes.mean()),
        "target_zeros": int((df.recorded_passes == 0).sum()),
    }
