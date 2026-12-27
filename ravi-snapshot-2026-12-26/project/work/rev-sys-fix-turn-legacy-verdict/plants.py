import sys, json, collections, re
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import throughput as T
OPS='/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops'
live=json.load(open(OPS+'/jobs.json'))
# live census: verdict spellings, legacy spellings, fix candidates w/o finish
mv=collections.Counter(str(j.get('method_verdict')) for j in live['jobs'] if j.get('method_verdict'))
print('method_verdict spellings:', dict(mv))
leg=[(j['id'],j.get('method_verdict'),j.get('review_verdicts')) for j in live['jobs']
     if 'legacy' in json.dumps({k:j.get(k) for k in ('id','method_verdict','review_verdicts')}).lower()]
print('legacy-marker live:', leg)
print('ids dup:', [k for k,v in collections.Counter(j['id'] for j in live['jobs']).items() if v>1])

FT0=T.parse_t('2026-12-25T00:00:00-05:00'); FT1=T.parse_t('2026-12-28T00:00:00-05:00')
def fix(jid, rb='REV-OWN', **kw):
    d=dict(id=jid,type='build',kind='video',unit='U2',status='done',redo_of='OLD',
           method_verdict='right way',reviewed_by=rb,
           started_at='2026-12-25T06:00:00-05:00',finished_at='2026-12-25T06:10:00-05:00')
    d.update(kw); return d
def rev(jid, fin, **kw):
    d=dict(id=jid,type='review',kind='video',unit='U2',status='done',finished_at=fin); d.update(kw); return d
def cell(jobs): 
    c=T.compute({'requests':[],'jobs':jobs},FT0,FT1); return c['fix_n'],c['fix_turn_med_min'],c['fix_turn_excluded']
ok=True
def chk(name, got, want):
    global ok; p = got==want; ok = ok and p; print(('PASS' if p else 'FAIL'),name,'got',got,'want',want)
# own review whose TASK mentions legacy: task never read -> counted
chk('task mentions legacy counted', cell([fix('FIX-A'),rev('REV-OWN','2026-12-25T06:30:00-05:00',task='review after REV-LEGACY-X backfill')]), (1,30.0,[]))
# verdict exactly at start: turn 0 counted (boundary, not negative)
chk('verdict == start counted 0', cell([fix('FIX-B'),rev('REV-OWN','2026-12-25T06:00:00-05:00')]), (1,0.0,[]))
# verdict 1s before start excluded
chk('verdict start-1s excluded', cell([fix('FIX-C'),rev('REV-OWN','2026-12-25T05:59:59-05:00')]), (0,None,['FIX-C']))
# lag 24h-1s counted; float neighbour over
chk('lag 24h-1s counted', cell([fix('FIX-D'),rev('REV-OWN','2026-12-26T06:09:59-05:00')])[0], 1)
# no finished_at on fix, reviewer verdict 2 days after start: lag rule cannot fire
print('INFO no-finish fix, verdict +48h:', cell([fix('FIX-E',finished_at=None),rev('REV-OWN','2026-12-27T06:00:00-05:00')]))
# legacy marker underscore spelling in verdict field
print('INFO underscore legacy marker:', cell([fix('FIX-F',rb='REV-B'),rev('REV-B','2026-12-25T15:00:00-05:00',method_verdict='not_reviewed_legacy')]))
print('INFO joined legacy id:', cell([fix('FIX-G',rb='REV-LEGACYVERDICT'),rev('REV-LEGACYVERDICT','2026-12-25T15:00:00-05:00')]))
# not-right-way verdict containing 'right'
print('INFO method_verdict not right way:', cell([fix('FIX-H',method_verdict='not right way'),rev('REV-OWN','2026-12-25T06:30:00-05:00')]))
# present non-review reviewed_by (pre-existing behaviour): counted by target finish
chk('non-review rb counted by target finish', cell([fix('FIX-I',rb='SOME-JOB'),dict(id='SOME-JOB',type='build',kind='video',unit='U2',status='done',finished_at='2026-12-25T09:00:00-05:00')]), (1,10.0,[]))
# two excluded sorted, one counted
chk('sorted excluded', cell([fix('FIX-Z',rb='REV-LEGACY-1'),fix('FIX-A2',rb='REV-MISS'),fix('FIX-M'),
    rev('REV-LEGACY-1','2026-12-25T15:00:00-05:00'),rev('REV-OWN','2026-12-25T06:30:00-05:00')]),
    (1,30.0,['FIX-A2','FIX-Z']))
# hostile reviewer record shapes in register (non-dict job entries are jobsdb-refused; verdict fields hostile)
chk('reviewer rv list hostile', cell([fix('FIX-J'),rev('REV-OWN','2026-12-25T06:30:00-05:00',review_verdicts=['legacy'])]), (1,30.0,[]))
print('PLANTS', 'PASS' if ok else 'FAIL')

# live candidate census (all time): shapes that reach the fix-turn loop
import re as _re
byid={j['id']:j for j in live['jobs']}
kind={}
for j in live['jobs']:
    kind[j['id']] = j.get('kind') or ('video' if _re.match(r'U\d|DAILY-U\d', j['id']) else 'system')
cand=[]
for j in live['jobs']:
    if kind[j['id']]!='video': continue
    is_fix = bool(j.get('redo_of')) or _re.search(r'FIX|REDO', str(j.get('id','')).upper()) or _re.match(r'\s*(fix|redo)\b', str(j.get('task') or ''), _re.I)
    if is_fix and 'right' in str(j.get('method_verdict') or '').lower():
        cand.append(j)
print('live fix candidates all-time:', len(cand))
print(' verdict not plain right/right-way:', [(j['id'],j.get('method_verdict')) for j in cand if str(j.get('method_verdict')).lower() not in ('right','right way','right-way')])
print(' no finished_at:', [j['id'] for j in cand if not T.t_finish(j)])
print(' no started_at:', [j['id'] for j in cand if not T.t_start(j)])
print(' reviewed_by missing/hostile:', [(j['id'],j.get('reviewed_by')) for j in cand if not isinstance(j.get('reviewed_by'),str) or j.get('reviewed_by') not in byid])
