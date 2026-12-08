import json, sys, collections, pandas as pd
d = sys.argv[1]
ev = json.load(open(d+'/events/events_England.json'))
m = json.load(open(d+'/matches/matches_England.json'))
pl = {p['wyId']: p for p in json.load(open(d+'/players.json'))}
tm = {t['wyId']: t for t in json.load(open(d+'/teams.json'))}
print('raw events', len(ev))
print('pass eventId8', sum(e['eventId']==8 for e in ev))
print('eventId3', sum(e['eventId']==3 for e in ev))
print('matches', len(m))
# starters
rows=[]; nullsubs=0; gk=0
pc = collections.Counter((e['matchId'], e['playerId']) for e in ev if e['eventId']==8)
for mt in m:
    td = mt['teamsData']
    for tid, t in td.items():
        if t['formation'].get('substitutions')=='null': nullsubs+=1
        opp=[x for x in td if x!=tid][0]
        for s in t['formation']['lineup']:
            p = pl.get(s['playerId'])
            role = p['role']['name'] if p else None
            if role=='Goalkeeper': gk+=1; continue
            rows.append(dict(match_id=mt['wyId'], kickoff=mt['dateutc'], player_id=s['playerId'],
                 team=tm[int(tid)]['name'], opp=tm[int(opp)]['name'], role=role, home=t['side']=='home',
                 passes=pc.get((mt['wyId'], s['playerId']),0)))
df=pd.DataFrame(rows)
print('null-subs team-matches', nullsubs, 'GK starters', gk)
print('rows', len(df), 'players', df.player_id.nunique(), 'matches', df.match_id.nunique(), 'teams', df.team.nunique())
print('dates', df.kickoff.min(), df.kickoff.max())
print('missing player meta', df.role.isna().sum())
print(df.role.value_counts())
print('passes mean/var', df.passes.mean(), df.passes.var(), 'zeros', (df.passes==0).sum())
print(df[df.match_id==2499719].sort_values('passes',ascending=False).head(5))
starters_per_tm = df.groupby(['match_id','team']).size().value_counts(); print(starters_per_tm)
# kickoff ties per team? same-day fixtures
k=df[['match_id','kickoff']].drop_duplicates(); print('distinct kickoffs', k.kickoff.nunique(), 'matches sharing kickoff', k.kickoff.duplicated(keep=False).sum())
df['kickoff']=pd.to_datetime(df.kickoff); df=df.sort_values('kickoff')
# earlier starts strictly before kickoff
df['prior']=df.groupby('player_id').cumcount()
print('rows with >=3 earlier starts', (df.prior>=3).sum())
mm=pd.json_normalize(m)[['wyId','gameweek','dateutc']]; mm['dateutc']=pd.to_datetime(mm.dateutc)
g=mm.groupby('gameweek').dateutc.agg(['min','max']); print(g.to_string())
df['ym']=df.kickoff.dt.to_period('M'); print(df.groupby('ym').agg(n=('passes','size'), elig=('prior',lambda s:(s>=3).sum())))
# same player twice same kickoff?
print('dup player-kickoff', df.duplicated(['player_id','kickoff']).sum())
