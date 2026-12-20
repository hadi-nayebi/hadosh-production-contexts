#!/usr/bin/env python3
"""job_times.py - per job-type wall-minute statistics (R-JOB-TIMING, Hadi 2026-12-20 14:34).

Sources merged into JOB_TIMES.json:
  1. timing/*.jsonl  - per-step stopwatch logs every worker appends:
       {"ev":"start"|"end","step":"<step>","type":"<job type>","kind":"active"|"wait","t":"<ISO>","job":"<id>","note":"..."}
     A start/end pair with the same (file, step) is one sample of type = record "type" or, if absent, the step name.
  2. JOB_TIMES_HISTORY.json - measured history snapshots (agent spawn->completion, factory frame logs,
     stage writer ledger, ...): {"types": {"<type>": {"samples_min":[...], "source": "...", ...}}}
Output per type: n, p50, p80, min, max (minutes), active_min / wait_min split when logs give it, sources.

usage: job_times.py            recompute and write JOB_TIMES.json
       job_times.py --selftest planted logs, asserts pairing, percentiles and wait/active split
"""
import json, os, sys, glob, math, datetime as D, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = max(0, math.ceil(q * len(xs)) - 1)
    return round(xs[k], 2)


def parse_t(s):
    return D.datetime.fromisoformat(s)


def read_logs(tdir):
    """-> {type: {"samples":[min], "active":[min], "wait":[min], "sources":set}}"""
    out = {}
    for f in sorted(glob.glob(os.path.join(tdir, '*.jsonl'))):
        open_ = {}
        for line in open(f, errors='ignore'):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            key = r.get('step')
            if r.get('ev') == 'start':
                open_[key] = r
            elif r.get('ev') == 'end' and key in open_:
                s = open_.pop(key)
                m = (parse_t(r['t']) - parse_t(s['t'])).total_seconds() / 60
                if m < 0:
                    continue
                typ = r.get('type') or s.get('type') or key
                kind = r.get('kind') or s.get('kind') or 'active'
                e = out.setdefault(typ, {'samples': [], 'active': [], 'wait': [], 'sources': set()})
                e['samples'].append(m)
                (e['wait'] if kind == 'wait' else e['active']).append(m)
                e['sources'].add(os.path.basename(f))
    return out


def build(base=HERE):
    tdir = os.path.join(base, 'timing')
    hist_p = os.path.join(base, 'JOB_TIMES_HISTORY.json')
    hist = json.load(open(hist_p)) if os.path.exists(hist_p) else {'types': {}}
    logs = read_logs(tdir) if os.path.isdir(tdir) else {}
    types = {}
    for typ, h in hist.get('types', {}).items():
        xs = h.get('samples_min') or []
        t = {'n': h.get('n', len(xs)), 'p50': h.get('p50', pct(xs, .5)), 'p80': h.get('p80', pct(xs, .8)),
             'min': h.get('min', min(xs) if xs else None), 'max': h.get('max', max(xs) if xs else None),
             'sources': [h.get('source', 'history')], 'note': h.get('note', '')}
        for k in ('active_min', 'wait_min', 'unit'):
            if k in h:
                t[k] = h[k]
        types[typ] = t
    for typ, e in logs.items():
        xs = e['samples']
        t = types.setdefault(typ, {'n': 0, 'sources': []})
        # stopwatch logs are the authoritative measurement: replace stats, keep history as a source
        t.update({'n_logged': len(xs), 'p50_logged': pct(xs, .5), 'p80_logged': pct(xs, .8),
                  'min_logged': round(min(xs), 2), 'max_logged': round(max(xs), 2),
                  'active_min_logged': round(sum(e['active']), 2), 'wait_min_logged': round(sum(e['wait']), 2)})
        t['sources'] = sorted(set(t.get('sources', [])) | {'timing/' + s for s in e['sources']})
    return {'generated': D.datetime.now().astimezone().isoformat(timespec='seconds'),
            'rule': 'R-JOB-TIMING (Hadi 2026-12-20 14:34): per-type p50/p80 drive ETA and worker count',
            'types': types}


def selftest():
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'timing'))
    L = [
        {'ev': 'start', 'step': 'a', 'type': 'asset_swap_2d', 't': '2026-12-20T10:00:00-05:00'},
        {'ev': 'end', 'step': 'a', 't': '2026-12-20T10:03:00-05:00'},
        {'ev': 'start', 'step': 'q', 'type': 'blender_queue_wait', 'kind': 'wait', 't': '2026-12-20T10:03:00-05:00'},
        {'ev': 'end', 'step': 'q', 'kind': 'wait', 't': '2026-12-20T10:13:00-05:00'},
        {'ev': 'end', 'step': 'orphan', 't': '2026-12-20T10:13:00-05:00'},
    ]
    open(os.path.join(d, 'timing', 'j1.jsonl'), 'w').write('\n'.join(json.dumps(x) for x in L) + '\nnot json\n')
    open(os.path.join(d, 'timing', 'j2.jsonl'), 'w').write('\n'.join(json.dumps(x) for x in [
        {'ev': 'start', 'step': 'a', 'type': 'asset_swap_2d', 't': '2026-12-20T11:00:00-05:00'},
        {'ev': 'end', 'step': 'a', 't': '2026-12-20T11:07:00-05:00'}]) + '\n')
    json.dump({'types': {'pdf_review': {'samples_min': [1, 2, 3, 4, 5], 'source': 'db'}}},
              open(os.path.join(d, 'JOB_TIMES_HISTORY.json'), 'w'))
    r = build(d)['types']
    assert r['asset_swap_2d']['n_logged'] == 2, r
    assert r['asset_swap_2d']['p50_logged'] == 3.0 and r['asset_swap_2d']['p80_logged'] == 7.0, r
    assert r['blender_queue_wait']['wait_min_logged'] == 10.0 and r['blender_queue_wait']['active_min_logged'] == 0, r
    assert 'orphan' not in r
    assert r['pdf_review']['p50'] == 3 and r['pdf_review']['p80'] == 4 and r['pdf_review']['n'] == 5, r
    print('SELFTEST OK 5/5')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
        sys.exit(0)
    res = build()
    p = os.path.join(HERE, 'JOB_TIMES.json')
    json.dump(res, open(p + '.tmp', 'w'), indent=1)
    os.replace(p + '.tmp', p)
    print('wrote', p, len(res['types']), 'types')
