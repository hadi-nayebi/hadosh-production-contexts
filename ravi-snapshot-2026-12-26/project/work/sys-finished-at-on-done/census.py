import json, sys
sys.path.insert(0, '.')
import jobsdb
d = json.load(open('jobs.json')); jobs = d['jobs']
done = [j for j in jobs if j.get('status') == 'done']
print('done', len(done), 'without valid finished_at',
      sum(1 for j in done if jobsdb._finish_state(j)[0] != 'valid'))
t0 = jobsdb._stamp_epoch('2026-12-26T03:39:00-05:00')
t1 = jobsdb._stamp_epoch('2026-12-26T05:39:00-05:00')
win = [j for j in done if t0 <= (jobsdb._start_time(j) or 0) <= t1]
print('window 03:39-05:39 done started in-window', len(win),
      'no finished_at field', sum(1 for j in win if not j.get('finished_at')))
