"""REV-SYS-CLAIMPROOF-QUALITY-U3-2 probe: does cpq_enum's census see every review
that finished in the window, whatever spelling finished_at uses (ISO text or epoch)?"""
import sys, datetime as dt
OPS='/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops'
sys.path.insert(0, OPS); sys.path.insert(0, OPS+'/scratch/claimproof-quality-u3-2')
import jobsdb, cpq_enum as C
tz=dt.timezone(dt.timedelta(hours=-5))
def ts(v):
    if isinstance(v,(int,float)) and not isinstance(v,bool): return float(v)
    try: return dt.datetime.fromisoformat(v).timestamp()
    except Exception: return None
d=jobsdb.read(); W0,W1=C.W0.timestamp(),C.W1.timestamp()
mine=[j for j in d['jobs'] if C.gave_verdict(j) and (t:=ts(j.get('finished_at'))) and W0<=t<=W1]
seen={j['id'] for j in d['jobs'] if C.gave_verdict(j) and C.in_window(j)}
dropped=[j for j in mine if j['id'] not in seen]
print(f"reviews finishing in window (ISO or epoch): {len(mine)}; cpq_enum sees {len(seen)}; dropped {len(dropped)}")
for j in dropped:
    print(' DROPPED', j['id'], dt.datetime.fromtimestamp(ts(j['finished_at']),tz).strftime('%H:%M'), (C.verdict(j) or '?')[:20])
sc=[j['id'] for j in dropped if (C.verdict(j) or '').startswith('shortcut')]
print(f"dropped shortcut reviews: {len(sc)} -> census 32 shortcut should be {32+len(sc)}")
print("HOLE: in_window() returns False for epoch finished_at (fromisoformat fails) -- a live value spelling (class e) the census never enumerated")
