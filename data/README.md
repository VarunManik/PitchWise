# Data

Source: Pappalardo, L. and Massucco, E. Soccer match event dataset, Figshare collection
https://doi.org/10.6084/m9.figshare.c.4415000.v5 (version 5, 2020-01-28). Licence: CC BY 4.0, which allows
redistribution with attribution. Paper: Pappalardo et al., Scientific Data 6:236 (2019).

## Included: `england/` (English Premier League 2017-18)
| File | What it is |
|---|---|
| `events_England.zip` | `events_England.json` (643,150 events, 189 MB) zipped to fit GitHub's 100 MB file limit; the loader reads it directly |
| `matches_England.json` | 380 matches with kickoff time, home/away and starting line-ups |
| `players.json` | all players in the collection (name, role) |
| `teams.json` | all teams in the collection |
| `eventid2name.csv` | Wyscout event and sub-event names |

Unchanged from the Figshare files except for the zip compression. Checked counts: 643,150 events, 328,657 Pass events (eventId 8), 7,600 starting outfield player-matches, 439 players, 380 matches, 20 teams.

## Not included: other leagues
Spain, Italy, Germany and France 2017-18 (used for the cross-league replication) are about 150-190 MB each.
Download `events.zip`, `matches.zip`, `players.json` and `teams.json` from the Figshare collection above, unzip them into
`data/full/` (files `events/events_<League>.json`, `matches/matches_<League>.json`, `players.json`, `teams.json`),
then train with `py train.py --data data/full --league Spain`. `data/full/` is ignored by git.
