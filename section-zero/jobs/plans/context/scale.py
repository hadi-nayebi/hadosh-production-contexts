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
# TLDR-0134: rolling.py is the expensive half (full job scan); a caller that just ran it
# passes --rolling-json <file> and scale reuses it instead of re-scanning under load
# (scale timed out at 60s two TLDRs running while rolling output already existed).
_rj=sys.argv[sys.argv.index('--rolling-json')+1] if '--rolling-json' in sys.argv else None
out=json.load(open(_rj)) if _rj else json.loads(subprocess.check_output([sys.executable,os.path.join(HERE,'rolling.py'),'--json']))
# 30-min finished rate from rolling internals
import glob
# FIX-2136 (Hadi 21:33 "are we more or less effective"): speed 111->351 was 85 SKEL jobs landing at once,
# and last-hour reviewed was 0, so "doubled, ceiling found" was not real.
# Speed now: last-30-min finishes EXCLUDING bulk-landed families (SKEL, or any family with >30 finishes in
# one 5-min window), x LAST-HOUR effective rate. Fewer than 10 last-hour reviews -> never grow ("quality unmeasured").
now=dt.datetime.now(rolling.TZ); fin=[]
for p in glob.glob(os.path.join(rolling.JOBS,'*.md')):
    d=rolling.fm(p)
    if d and d.get('status') in rolling.DONE and (d.get('family') or '').upper()!='REVIEW-N':
        t=rolling.ptime(d.get('updated'))
        if t and now-dt.timedelta(minutes=60)<=t<=now: fin.append(((d.get('family') or '?').upper(),t))
bulk={'SKEL'}
for f in {f for f,_ in fin}:
    ts=sorted(t for g,t in fin if g==f)
    for i,t in enumerate(ts):
        if len([u for u in ts[i:] if u-t<=dt.timedelta(minutes=5)])>30: bulk.add(f); break
n30=len([1 for f,t in fin if f not in bulk and t>=now-dt.timedelta(minutes=30)])
w1=out['windows']['1h']; rate1=w1.get('effective_pct'); rev1=w1.get('reviewed') or 0
rate3=rate1
unmeasured=rev1<10
if unmeasured: rate3=out['windows']['3h'].get('effective_pct')   # display only, never grows on it
speed=round(n30*2*((rate3 if unmeasured else rate1) or 0)/100,1)
s=json.load(open(ST)) if os.path.exists(ST) else {'workers':9,'baseline':None,'last_speed':None,'flat':0,'rate':rate3}
# FIX-2306 (Hadi 23:03: "why back to eight? use the maximum workers at ~80% capacity as long as you're not
# slowing down; iterate every 5 min"). The old rule set a PERMANENT hold after two no-gain steps at 21:59 -
# steps measured while GitHub quota was pausing saves, so the "ceiling" was the quota, not workers - and never
# re-probed (8 workers for 65 min). New rule, every run: machine/quota guard -> -2; slowed >10% or quality
# fell >10 pts -> -2 and remember the ceiling; otherwise (not slowing) -> +2. After a step back, re-probe up
# after 15 min. "80% capacity" = never above 80% of the machine (memory used <80%, load/CPU <0.8*4) and run
# at the highest worker count that did not slow down. Hard cap 24.
s.pop('hold',None); s.pop('hold_real',None)
if s['baseline'] is None: s['baseline']=speed
try:
    # FIX-1957 (Hadi 19:55 "are you making up your capacity stats"): the old line divided load by
    # 4 CPUs and again by 4 (= load/16) and used whole-VM memory. This cell's real budget is the
    # shared CPU quota (RAVI_CPUS, runtime cell_shared_cpus=1.5) and its shared memory (6 GiB).
    cpus=float(os.environ.get('RAVI_CPUS','1.5'))
    la=os.getloadavg()[1]/cpus           # 5-min load vs the real CPU quota
    mi={l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
    memlim=float(os.environ.get('RAVI_MEM_KB',str(6*1024*1024)))
    memused=(mi['MemTotal']-mi['MemAvailable'])/memlim
except Exception: la,memused=0,0
cap=max(la,memused)   # utilisation vs the cell's real limits (CPU quota, shared memory)
w=s['workers']; since=s.get('since_back',99)
if unmeasured:
    act=f'hold - quality unmeasured ({rev1} reviews last hour, need 10)'
elif gh<1500 or to>=3:
    s['workers']=max(4,w-2);  # TLDR-1438 floor was 6, never shed load
    act=f'-2 (gh {gh}, timeouts {to})'
elif cap>0.8:
    s['workers']=max(4,w-2);  # TLDR-1438 floor was 6, never shed load
    act=f'-2 (machine at {round(cap*100)}% > 80%)' if w>4 else f'at floor 4 (machine {round(cap*100)}%, cpu {round(la*100)}%, mem {round(memused*100)}%; -2 blocked by floor)'
elif s['last_speed'] and (speed<s['last_speed']*0.9 or (s['rate'] is not None and rate1 is not None and rate1<s['rate']-10)):
    s['ceiling']=w; s['workers']=max(4,w-2);  # TLDR-1438 floor was 6, never shed load
    s['since_back']=0; act=f'-2 (slowed {s["last_speed"]}->{speed}; ceiling {w})'
elif since<3 and s.get('ceiling') and w+2>=s['ceiling']:
    s['since_back']=since+1; act=f'hold below ceiling {s["ceiling"]} (re-probe in {15-5*(since+1)} min)'
elif w>=24: act='at hard cap 24'
else:
    s['workers']=w+2; s['since_back']=since+1; act=f'+2 (not slowing {s["last_speed"]}->{speed}, machine {round(cap*100)}%)'
if not unmeasured: s['last_speed']=speed
s['rate']=rate1 if not unmeasured else rate3; s['updated']=now.strftime('%Y-%m-%d %H:%M')
json.dump(s,open(ST,'w'),indent=1); open(SL,'w').write(str(s['workers'])+'\n')
line=f"- {s['updated']} speed {speed} eff jobs/h (baseline {s['baseline']}, 2x={round(2*(s['baseline'] or 0),1)}) eff1h {rate1}% on {rev1} reviews -> workers {s['workers']} [{act}]"
open(LOG,'a').write(line+'\n'); print(line)
