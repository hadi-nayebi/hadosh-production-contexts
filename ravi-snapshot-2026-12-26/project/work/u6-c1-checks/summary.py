"""Print every number quoted in work/u6-c1-checks/README.md from the census report.
Run from PROJ: python3 work/u6-c1-checks/summary.py"""
import collections
import json

r = json.load(open('work/u6-c1-checks/screen-floors/report-gate-gen-0001-0702.json'))
stats = r['stats']
print('range 1-702 head violations', sum(1 for n, s in stats.items()
      if s['kind'] == 'head' and s['frames_below']))
print('census ok', r['ok'], 'problems', len(r['problems']),
      'elements', len(stats), 'excluded', len(r['excluded']))
print('judged elements', sum(1 for s in stats.values() if s['frames_judged']),
      'heads judged', sum(1 for s in stats.values() if s['kind'] == 'head' and s['frames_judged']),
      'lines judged', sum(1 for s in stats.values() if s['kind'] == 'line' and s['frames_judged']))
print('heads in table', sum(1 for s in stats.values() if s['kind'] == 'head'),
      'lines in table', sum(1 for s in stats.values() if s['kind'] == 'line'))
print('source_count', len(stats) + len(r['excluded']), 'judged_count', len(stats),
      'named_unjudged_count', len(r['excluded']))
print('excluded by reason', dict(collections.Counter(r['excluded'].values())))
for p in r['problems']:
    print('VIOLATION', p)
thin = min((s['min_width_px'], n) for n, s in stats.items()
           if s['kind'] == 'line' and s['frames_judged'] and s['frames_below'] == 0)
print('thinnest passing line px', thin)
