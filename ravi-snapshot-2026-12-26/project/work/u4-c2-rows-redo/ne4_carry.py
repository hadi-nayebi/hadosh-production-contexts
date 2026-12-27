"""U4-C2-ROWS-REDO: carry the pinned baseline's own events and the after-window hold into an NE-4 splice.

Source of every baseline value: work/u4-spec-merge/spec-before/look.json (pinned pre-merge copy of the v3-derived
spec; never the live spec/, which the merge rewrites). Used by work/u4-c2-rows/build_c2.py (NE-4 section) and by
work/u4-c2-rows-redo/redo_fill.py (rewrites the stored fill's NE-4 entries the same way).

Rules (worker_build rule 10, REV-U4-C2-ROWS must-fix 1+2):
- event = a maximal run of >= 3 baseline keys inside the window spaced exactly 1 frame apart (a baked pulse; in v3 the
  glow C6 Bounce "it comes close" pulse f1059-1073). Each event is re-based onto the new plan: value(f) =
  P(f) + t(f) * (peak - P(f)), t(f) = (v3(f) - b0) / (peak - b0), b0 = v3 plateau at the run's first key, peak = the
  run's extreme key. The plan must hold constant over the event span (else refused by name). Where the plan state equals
  v3's (cutter in focus) this reproduces v3 exactly; the absolute peak is v3's peak on every channel.
- after-window hold: if the planned value at hi differs from the baseline at hi+1, add a CONSTANT key at hi (planned
  value) and a key at hi+1 (baseline value), and widen the entry window to [lo, hi+1] so the merge stays rerunnable.
  Baseline keys after hi+1 on the channel are refused by name (none exist on the 48 NE-4 channels; census in redo log).
"""
import copy, json, os, sys

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
BASE_LOOK = os.path.join(PROJ, 'work/u4-spec-merge/spec-before/look.json')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import sparse_keys as S

TOL = 1e-6


class Refused(Exception):
    pass


def base_look():
    with open(BASE_LOOK) as fh:
        return json.load(fh)


def find(params, owner, path, index):
    h = [c for c in params if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(h) != 1:
        raise Refused('%d baseline params for %s %s %d' % (len(h), owner, path, index))
    return h[0]


def events(base_keys, lo, hi):
    """Maximal runs (>= 3 keys) of baseline keys inside [lo, hi] spaced exactly 1 frame apart."""
    ks = [k for k in base_keys if lo <= k['co'][0] <= hi]
    runs, cur = [], []
    for k in ks:
        if cur and abs(k['co'][0] - cur[-1]['co'][0] - 1.0) < 1e-6:
            cur.append(k)
        else:
            if len(cur) >= 3:
                runs.append(cur)
            cur = [k]
    if len(cur) >= 3:
        runs.append(cur)
    return runs


def _handles(out):
    """Plan keys (BEZIER, AUTO_CLAMPED) get flat handles a third of the way to their merged neighbours (keys_from rule)."""
    fs = [k['co'][0] for k in out]
    for i, k in enumerate(out):
        if k.get('_plan'):
            dl = (fs[i] - fs[i - 1]) / 3.0 if i else 1.0
            dr = (fs[i + 1] - fs[i]) / 3.0 if i + 1 < len(fs) else 1.0
            k['hl'] = [fs[i] - dl, k['co'][1]]
            k['hr'] = [fs[i] + dr, k['co'][1]]
    for k in out:
        k.pop('_plan', None)
    return out


def carry(plan_keys, base_keys, lo, hi, what=''):
    """plan_keys: kit key dicts of the word-timed plan (keys_from). Returns (keys, window, notes)."""
    if any(not (lo <= k['co'][0] <= hi) for k in plan_keys):
        raise Refused('%s plan key outside window %d-%d' % (what, lo, hi))
    after = [k['co'][0] for k in base_keys if k['co'][0] > hi + 1]
    if after:
        raise Refused('%s baseline keys after f%d not carried by this rule: %s' % (what, hi + 1, after))
    out = [dict(copy.deepcopy(k), _plan=True) for k in plan_keys]
    notes = []
    for run in events(base_keys, lo, hi):
        f0, f1 = run[0]['co'][0], run[-1]['co'][0]
        b0 = run[0]['co'][1]
        if abs(run[-1]['co'][1] - b0) > TOL:
            raise Refused('%s event f%g-%g does not return to its plateau (%g vs %g)' % (what, f0, f1, b0, run[-1]['co'][1]))
        peak = max((k['co'][1] for k in run), key=lambda v: abs(v - b0))
        if abs(peak - b0) < TOL:
            raise Refused('%s event f%g-%g is flat' % (what, f0, f1))
        pvals = {S.eval_fcurve(plan_keys, f) for f in range(int(f0), int(f1) + 1)}
        if max(pvals) - min(pvals) > TOL:
            raise Refused('%s plan changes inside event f%g-%g; the re-base rule needs a held plan state' % (what, f0, f1))
        nb = pvals.pop()
        if any(f0 <= k['co'][0] <= f1 for k in plan_keys):
            raise Refused('%s plan key inside event f%g-%g' % (what, f0, f1))
        def rb(v):
            return nb + (v - b0) / (peak - b0) * (peak - nb)
        for k in run:
            nk = copy.deepcopy(k)
            nk['co'] = [k['co'][0], rb(k['co'][1])]
            nk['hl'] = [k['hl'][0], rb(k['hl'][1])]
            nk['hr'] = [k['hr'][0], rb(k['hr'][1])]
            out.append(nk)
        notes.append({'event': [f0, f1], 'v3_plateau': b0, 'peak': peak, 'plan_state': nb, 'keys': len(run)})
    out.sort(key=lambda k: k['co'][0])
    out = _handles(out)
    window = [lo, hi]
    v_hi = S.eval_fcurve(out, hi)
    v_base = S.eval_fcurve(base_keys, hi + 1)
    if abs(v_hi - v_base) > TOL:
        if out[-1]['co'][0] >= hi:
            raise Refused('%s plan already keys f%d; hold rule cannot add its CONSTANT key' % (what, hi))
        # the previous last key's right handle now reaches toward hi (flat, value held)
        last = out[-1]
        last['hr'] = [last['co'][0] + (hi - last['co'][0]) / 3.0, last['co'][1]]
        out.append({'co': [float(hi), float(v_hi)], 'hl': [hi - (hi - last['co'][0]) / 3.0, float(v_hi)],
                    'hr': [hi + 1.0 / 3.0, float(v_hi)], 'ipo': 'CONSTANT', 'h1': 'FREE', 'h2': 'FREE'})
        out.append({'co': [float(hi + 1), float(v_base)], 'hl': [hi + 1 - 1.0 / 3.0, float(v_base)],
                    'hr': [hi + 2.0, float(v_base)], 'ipo': 'CONSTANT', 'h1': 'FREE', 'h2': 'FREE'})
        window = [lo, hi + 1]
        notes.append({'hold': [hi, hi + 1], 'planned_at_hi': v_hi, 'baseline_after': v_base})
    S.validate_keys(out, what)
    return out, window, notes
