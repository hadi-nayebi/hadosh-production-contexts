#!/usr/bin/env python3
"""Worker autoscaler (Hadi 2026-12-11 21:00). Run once per 5-min TLDR.
Effective speed = (non-REVIEW-N jobs finished last 30 min, per hour) x effective rate of last 3 h reviews.
Rule: baseline = speed when scaling started (9 workers). Each run: if last step raised speed (>+5%) and
GitHub remaining > 2000 and no timeouts flagged -> +2 workers. If the last step did not raise speed twice
in a row, or the effective rate fell >10 pts -> step back 2 and HOLD (that is the ceiling; run at ~80% of it).
Stop growing once speed >= 2x baseline. Target written to goal hidden_files/dispatcher/SLOTS (dispatchers read it).
Usage: scale.py [--gh-remaining N] [--timeouts N]"""
import json, os, sys, subprocess, datetime as dt
HERE=os.path.dirname(os.path.abspath(__file__))
G=os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dispatcher')
ST=os.path.join(G,'scale_state.json'); SL=os.path.join(G,'SLOTS'); LOG=os.path.join(G,'scale_log.md')
def arg(n,d):
    return int(sys.argv[sys.argv.index(n)+1]) if n in sys.argv else d
gh=arg('--gh-remaining',5000); to=arg('--timeouts',0)
sys.path.insert(0,HERE); import rolling
out=json.loads(subprocess.check_output([sys.executable,os.path.join(HERE,'rolling.py'),'--json']))
# 30-min finished rate from rolling internals
import glob
now=dt.datetime.now(rolling.TZ); n30=0
for p in glob.glob(os.path.join(rolling.JOBS,'*.md')):
    d=rolling.fm(p)
    if d and d.get('status') in rolling.DONE and (d.get('family') or '').upper()!='REVIEW-N':
        t=rolling.ptime(d.get('updated'))
        if t and now-dt.timedelta(minutes=30)<=t<=now: n30+=1
rate3=out['windows']['3h']['effective_pct']
speed=round(n30*2*(rate3 or 0)/100,1)
s=json.load(open(ST)) if os.path.exists(ST) else {'workers':9,'baseline':None,'last_speed':None,'flat':0,'hold':False,'rate':rate3}
if s['baseline'] is None: s['baseline']=speed
act='hold'
if s['hold']: act='hold (ceiling found)'
elif gh<2000 or to>=3: s['workers']=max(6,s['workers']-2); act=f'step back (gh {gh}, timeouts {to})'
elif s['baseline'] and speed>=2*s['baseline']: s['hold']=True; s['workers']=max(6,round(s['workers']*0.8)); act='doubled -> hold at 80%'
elif s['last_speed'] is None or speed>s['last_speed']*1.05:
    s['flat']=0; s['workers']+=2; act='+2 (speed rose)'
else:
    s['flat']+=1
    if s['flat']>=2 or (s['rate'] is not None and rate3 is not None and rate3<s['rate']-10):
        s['workers']=max(6,s['workers']-2); s['hold']=True; act='no gain twice -> back 2, hold'
    else: act='wait (no gain once)'
s['last_speed']=speed; s['rate']=rate3; s['updated']=now.strftime('%Y-%m-%d %H:%M')
json.dump(s,open(ST,'w'),indent=1); open(SL,'w').write(str(s['workers'])+'\n')
line=f"- {s['updated']} speed {speed} eff jobs/h (baseline {s['baseline']}, 2x={round(2*(s['baseline'] or 0),1)}) eff3h {rate3}% -> workers {s['workers']} [{act}]"
open(LOG,'a').write(line+'\n'); print(line)
