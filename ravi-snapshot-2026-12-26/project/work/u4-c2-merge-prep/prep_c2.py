"""U4-C2-PREP-RERUN (rerun of U4-C2-MERGE-PREP): copy unit4-build/spec ->
work/u4-c2-merge-prep/spec-c2/, apply in order: NE-1 fill (spec-rows-NE1-fill.json via
work/u4-kit-grid-axes/ne1_lib.apply_fill) + REV-U4-KIT-GRID-AXES must-fix (10 B023
EARLIER/RECENT rod objects always_hidden; intended-difference text exact) + NE4 pulse fill
(spec-rows-NE4-pulse-fill.json via ne1_lib.apply_fill, after NE-1: its tag channels carry the
NE-1 keys plus the B043 pulses) + NE4 speed declaration (spec-rows-NE4-speed-fill.json,
entries []: validated, no spec write) + redone C2 fill (spec-c2-fill.json via
work/u4-c2-rows/c2lib.apply, the applier check_c2.py uses; glow pulse restored, cutter hold
at the C2/C3 boundary). Live spec/ is read only. Census: every fill entry present in the copy
with the same value, nothing else changed vs live spec except declared entries, and a
per-frame numpy census f1-1962 (anim channels+static, look params, hide runs) whose diffs
fall only in declared windows (C1: NE-1 only; C2: NE-1/C2/NE-4; C3: NE-1 shrink tail only,
no cutter leak), unjudged 0. Known-bad probes run on in-memory mutants.
cwd PROJ: render-slot/cpulock --job U4-C2-PREP-RERUN -- nice -n 15 python3 work/u4-c2-merge-prep/prep_c2.py
"""
import copy, hashlib, json, os, shutil, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
U4 = os.path.join(PROJ, 'unit4-build')
LIVE = os.path.join(U4, 'spec')
COPY = os.path.join(HERE, 'spec-c2')
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-kit-grid-axes'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-c2-rows'))
import ne1_lib, c2lib

B023 = ['%s | B023 %s' % (p, s) for p in ('Rod', 'Arrowhead', 'History vector', 'History length', 'History head')
        for s in ('EARLIER', 'RECENT')]
# REV-U4-KIT-GRID-AXES archive prose fix, exact frames from ne1_lib (exit 1299-1313, register word 1324)
TEXT_FIX = {'what_from': 'exit by shrink before the B045 register builds (f1327)',
            'what_to': 'exit by shrink f1299-1313 before the B045 register builds (f1324)',
            'proof_from': 'titles/axes drawn f94-1312, gone by f1326',
            'proof_to': 'titles/axes drawn f94-1312, gone from f1313'}


def J(p):
    with open(p) as fh:
        return json.load(fh)


def W(p, d):
    with open(p, 'w') as fh:
        json.dump(d, fh, indent=1, ensure_ascii=False)
        fh.write('\n')


def sha_tree(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            out[os.path.relpath(p, root)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out


def load_all(root):
    return {fn: J(os.path.join(root, fn)) for fn in sorted(os.listdir(root)) if fn.endswith('.json')}


def build_copy():
    if os.path.exists(COPY):
        shutil.rmtree(COPY)
    shutil.copytree(LIVE, COPY, ignore=shutil.ignore_patterns('__pycache__'))
    ne1_fill = J(os.path.join(U4, 'spec-rows-NE1-fill.json'))
    ne4_fill = J(os.path.join(U4, 'spec-rows-NE4-pulse-fill.json'))
    speed_fill = J(os.path.join(U4, 'spec-rows-NE4-speed-fill.json'))
    c2_fill = J(os.path.join(U4, 'spec-c2-fill.json'))
    for name, fill in (('NE-1', ne1_fill), ('NE4 pulse', ne4_fill), ('C2', c2_fill)):
        if not isinstance(fill.get('entries'), list) or not fill['entries']:
            raise AssertionError('%s fill entries missing/empty: refusing to build spec-c2' % name)
    # speed fill is a declaration: entries must be exactly [] and the declaration present,
    # never silently dropped or turned into a spec write here
    if speed_fill.get('entries') != []:
        raise AssertionError('NE4 speed fill entries %r, want [] (declaration only)'
                             % (speed_fill.get('entries'),))
    if not isinstance((speed_fill.get('values') or {}).get('speed_glow_existing'), dict):
        raise AssertionError('NE4 speed fill values.speed_glow_existing declaration missing')
    # (a) NE-1 via ne1_lib.apply_fill on the copy's five files
    five = ('sets.json', 'anim.json', 'u4-hide-render.json', 'intended-differences.json', 'layout.json')
    spec = {n: J(os.path.join(COPY, n)) for n in five}
    spec = ne1_lib.apply_fill(spec, ne1_fill)
    for n in five:
        W(os.path.join(COPY, n), spec[n])
    # (b) NE4 B043 axis pulses via the same applier, AFTER NE-1 (its was_keys carry NE-1)
    spec = {n: J(os.path.join(COPY, n)) for n in five}
    spec = ne1_lib.apply_fill(spec, ne4_fill)
    for n in five:
        W(os.path.join(COPY, n), spec[n])
    # (c) NE4 speed declaration: no entries, no write (validated in census against the copy)
    # REV must-fix: 10 B023 rods always_hidden (already in live spec; add if absent) + text exact
    hide = J(os.path.join(COPY, 'u4-hide-render.json'))
    added = [n for n in B023 if n not in hide['always_hidden']]
    hide['always_hidden'] = sorted(set(hide['always_hidden']) | set(B023)) if added else hide['always_hidden']
    if added:
        W(os.path.join(COPY, 'u4-hide-render.json'), hide)
    idf = J(os.path.join(COPY, 'intended-differences.json'))
    d = [x for x in idf['differences'] if x['id'] == 'axes-kept-past-f93']
    assert len(d) == 1
    assert TEXT_FIX['what_from'] in d[0]['what'] and TEXT_FIX['proof_from'] in d[0]['proof'], d[0]
    d[0]['what'] = d[0]['what'].replace(TEXT_FIX['what_from'], TEXT_FIX['what_to'])
    d[0]['proof'] = d[0]['proof'].replace(TEXT_FIX['proof_from'], TEXT_FIX['proof_to'])
    W(os.path.join(COPY, 'intended-differences.json'), idf)
    # (d) redone C2 rows via c2lib.apply (the applier check_c2.py applies them with);
    # no identity overlap with NE-1/NE4 (census declared_paths would name a clash as a
    # value mismatch), so this order cannot overwrite the axis pulses
    specs = {t: J(os.path.join(COPY, t)) for t in c2lib.TARGETS}
    specs = c2lib.apply(c2_fill['entries'], specs)
    for t in c2lib.TARGETS:
        W(os.path.join(COPY, t), specs[t])
    # INDEX counts follow anim/look (merge_spec_u4.py formula; check_skeleton judges them)
    idx = J(os.path.join(COPY, 'INDEX.json'))
    anim = J(os.path.join(COPY, 'anim.json')); look = J(os.path.join(COPY, 'look.json'))
    before = {k: idx['counts'][k] for k in ('anim_channels', 'static', 'look')}
    idx['counts']['anim_channels'] = len(anim['channels'])
    idx['counts']['static'] = len(anim['static'])
    idx['counts']['look'] = len(look['params'])
    after = {k: idx['counts'][k] for k in ('anim_channels', 'static', 'look')}
    if before != after:
        W(os.path.join(COPY, 'INDEX.json'), idx)
    return ne1_fill, ne4_fill, speed_fill, c2_fill, added, before, after


# ---------------------------------------------------------------- census
def chan_map(lst):
    out = {}
    for c in lst:
        k = (c['owner'], c['path'], c['index'])
        assert k not in out, ('duplicate channel identity', k)
        out[k] = c
    return out


def declared_paths(ne1_fill, ne4_fill, c2_fill):
    """(file, path-tuple) prefixes a fill entry is allowed to change. Identity lists use
    ('channels'|'static'|'params', owner, path, index)."""
    decl = set()
    for e in ne1_fill['entries']:
        op = e['op']
        if op == 'set_grid_axes':
            decl.add(('sets.json', ('grid', 'instance', 'axes')))
        elif op == 'replace_channel':
            s = e['select']
            for lst in ('channels', 'static'):
                decl.add(('anim.json', (lst, s['owner'], s['path'], s['index'])))
        elif op == 'replace_runs':
            decl.add(('u4-hide-render.json', ('objects', e['match']['object'], 'runs')))
        elif op == 'set_replaced_by':
            decl.add(('intended-differences.json', ('replaced_by', e['match']['v3'])))
        elif op == 'set_difference_objects':
            decl.add(('intended-differences.json', ('differences', e['match']['id'], 'objects')))
    # declared REV text fix + always_hidden guard
    decl.add(('intended-differences.json', ('differences', 'axes-kept-past-f93', 'what')))
    decl.add(('intended-differences.json', ('differences', 'axes-kept-past-f93', 'proof')))
    decl.add(('u4-hide-render.json', ('always_hidden',)))
    decl.add(('INDEX.json', ('counts', 'anim_channels')))
    decl.add(('INDEX.json', ('counts', 'static')))
    decl.add(('INDEX.json', ('counts', 'look')))
    for e in ne4_fill['entries']:
        if e['op'] != 'replace_channel':
            raise AssertionError(('undeclared op in NE4 pulse fill', e['op']))
        s = e['select']
        for lst in ('channels', 'static'):
            decl.add(('anim.json', (lst, s['owner'], s['path'], s['index'])))
    for e in c2_fill['entries']:
        op, t, s = e['op'], e.get('target'), e.get('select') or {}
        if op == 'replace_channel':
            decl.add((t, ('channels', s['owner'], s['path'], s['index'])))
        elif op == 'add_static':
            decl.add((t, ('static', s['owner'], s['path'], s['index'])))
        elif op == 'replace_runs':
            decl.add((t, ('objects', s['object'], 'runs')))
        elif op == 'set':
            decl.add((t, tuple(s['path'])))
        elif op == 'splice_keys':
            decl.add((t, ('params', s['owner'], s['path'], s['index'])))
        elif op == 'add_difference':
            decl.add((t, ('differences', e['value']['id'])))
        elif op in ('assert', 'requirement'):
            pass
        else:
            raise AssertionError(('undeclared op in census', op))
    return decl


def diff_paths(a, b, path=()):
    """Changed leaf paths; identity lists (channels/static/params/differences) by identity."""
    if a == b:
        return []
    if path and path[-1] in ('channels', 'static', 'params') and isinstance(a, list) and isinstance(b, list):
        ma, mb = chan_map(a), chan_map(b)
        out = []
        for k in sorted(set(ma) | set(mb), key=str):
            if ma.get(k) != mb.get(k):
                out.append(path + k)
        return out
    if path and path[-1] == 'differences' and isinstance(a, list) and isinstance(b, list):
        ma = {x['id']: x for x in a}; mb = {x['id']: x for x in b}
        out = []
        for k in sorted(set(ma) | set(mb)):
            out += diff_paths(ma.get(k), mb.get(k), path + (k,))
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += diff_paths(a.get(k), b.get(k), path + (k,))
        return out
    return [path]


FRAMES = np.arange(1, 1963)
TOL = 1e-9


def eval_np(chan):
    """Channel value at every frame 1..1962 (numpy). Static: its value. Keys: CONSTANT
    extrapolation (every live channel declares extend CONSTANT; census refuses others),
    segment ipo CONSTANT/LINEAR/BEZIER with handles clamped into the segment, as Blender."""
    if chan is None:
        return np.full(len(FRAMES), np.nan)
    keys = chan.get('keys')
    if not keys:
        return np.full(len(FRAMES), float(chan.get('value') or 0.0))
    x = np.array([k['co'][0] for k in keys], float)
    y = np.array([k['co'][1] for k in keys], float)
    f = FRAMES.astype(float)
    seg = np.clip(np.searchsorted(x, f, side='right') - 1, 0, len(keys) - 2) if len(keys) > 1 \
        else np.zeros(len(f), int)
    out = np.where(f <= x[0], y[0], np.where(f >= x[-1], y[-1], np.nan))
    mid = np.isnan(out)
    if len(keys) > 1 and mid.any():
        i = seg[mid]; fm = f[mid]
        x0, x3, y0, y3 = x[i], x[i + 1], y[i], y[i + 1]
        ipo = np.array([keys[j].get('ipo', 'BEZIER') for j in i])
        vals = np.empty(len(fm))
        const = (ipo == 'CONSTANT') | (x3 == x0)
        vals[const] = y0[const]
        lin = ipo == 'LINEAR'
        vals[lin] = y0[lin] + (y3[lin] - y0[lin]) * (fm[lin] - x0[lin]) / (x3[lin] - x0[lin])
        bez = ~(const | lin)
        if bez.any():
            j = i[bez]
            bx0, bx3, by0, by3, bf = x0[bez], x3[bez], y0[bez], y3[bez], fm[bez]
            x1 = np.clip([keys[t].get('hr', keys[t]['co'])[0] for t in j], bx0, bx3)
            y1 = np.array([keys[t].get('hr', keys[t]['co'])[1] for t in j], float)
            x2 = np.clip([keys[t + 1].get('hl', keys[t + 1]['co'])[0] for t in j], bx0, bx3)
            y2 = np.array([keys[t + 1].get('hl', keys[t + 1]['co'])[1] for t in j], float)
            lo, hi = np.zeros(len(bf)), np.ones(len(bf))
            for _ in range(60):
                t = (lo + hi) / 2
                bx = (1 - t) ** 3 * bx0 + 3 * (1 - t) ** 2 * t * x1 \
                    + 3 * (1 - t) * t ** 2 * x2 + t ** 3 * bx3
                lo = np.where(bx < bf, t, lo); hi = np.where(bx < bf, hi, t)
            t = (lo + hi) / 2
            vals[bez] = (1 - t) ** 3 * by0 + 3 * (1 - t) ** 2 * t * y1 \
                + 3 * (1 - t) * t ** 2 * y2 + t ** 3 * by3
        out[mid] = vals
    return out


def declared_windows(ne1_fill, ne4_fill, c2_fill):
    """(kind, identity) -> [(source, lo, hi)]: frames where a diff vs live is declared.
    kind anim/look identity (owner,path,index); kind hide identity object name.
    NE-1 tag/axis lifetime ends at the shrink (leave 1313, drawn to 1312); NE4 pulse
    windows from the fill's own values.pulses; C2 diffs declared 681-1298 only (a splice
    window reaching 1299 carries the hold key whose value must equal live at 1299, so a
    diff at 1299+ is a leak, not declared). Speed declaration declares no diff."""
    win = {}

    def add(kind, ident, src, lo, hi):
        win.setdefault((kind, ident), []).append((src, lo, hi))

    for e in ne1_fill['entries']:
        if e['op'] == 'replace_channel':
            s = e['select']
            add('anim', (s['owner'], s['path'], s['index']), 'NE-1', 1, 1313)
        elif e['op'] == 'replace_runs':
            add('hide', e['match']['object'], 'NE-1', 1, 1312)
    pulses = (ne4_fill.get('values') or {}).get('pulses') or {}
    for e in ne4_fill['entries']:
        s = e['select']
        lo, hi = pulses[s['owner']]['window']
        add('anim', (s['owner'], s['path'], s['index']), 'NE-4', lo, hi)
    for e in c2_fill['entries']:
        op, s = e['op'], e.get('select') or {}
        if op == 'replace_channel':
            add('anim', (s['owner'], s['path'], s['index']), 'C2', 681, 1298)
        elif op == 'add_static':
            add('anim', (s['owner'], s['path'], s['index']), 'C2', 681, 1298)
        elif op == 'replace_runs':
            add('hide', s['object'], 'C2', 681, 1298)
        elif op == 'splice_keys':
            add('look', (s['owner'], s['path'], s['index']), 'C2', 681, 1298)
    return win


def frame_census(live, copy_, ne1_fill, ne4_fill, c2_fill):
    """Per-frame numpy census f1-1962, copy vs live. Every anim channel+static, look
    param and hide object in either spec is judged (identical entries diff 0 by exact
    equality; differing entries evaluated per frame). Returns (problems, stats)."""
    problems, win = [], declared_windows(ne1_fill, ne4_fill, c2_fill)
    stats = {'judged': 0, 'diff_identities': 0, 'diff_frames': 0,
             'by_chunk': {'C1': {}, 'C2': {}, 'C3': {}}, 'cutter_c3_diff_frames': 0,
             'glow_peak': {}, 'max_outside': 0.0}
    chunks = (('C1', 1, 680), ('C2', 681, 1298), ('C3', 1299, 1962))

    def judge(kind, ident, a, b):
        stats['judged'] += 1
        if a == b:
            return
        if kind == 'hide':
            va = np.zeros(len(FRAMES), bool); vb = np.zeros(len(FRAMES), bool)
            for lo, hi in (a or []):
                va[max(lo, 1) - 1:min(hi, 1962)] = True
            for lo, hi in (b or []):
                vb[max(lo, 1) - 1:min(hi, 1962)] = True
            diff = va != vb
        else:
            for c in (a, b):
                if c is not None and c.get('extend') not in (None, 'CONSTANT'):
                    problems.append('%s %s extend %r not CONSTANT: frame census cannot judge'
                                    % (kind, ident, c.get('extend')))
                    return
            d = np.abs(eval_np(a) - eval_np(b))
            diff = ~(d <= TOL)          # NaN (missing side) counts as diff, named below
            if diff.any():
                stats['max_outside'] = max(stats['max_outside'],
                                           float(np.nanmax(d[diff])) if np.isfinite(d[diff]).any() else 0.0)
        if not diff.any():
            return
        stats['diff_identities'] += 1
        stats['diff_frames'] += int(diff.sum())
        decl = win.get((kind, ident), [])
        for name, lo, hi in chunks:
            m = diff[lo - 1:hi]
            if not m.any():
                continue
            frames = FRAMES[lo - 1:hi][m]
            srcs = sorted({src for src, wlo, whi in decl
                           if ((frames >= wlo) & (frames <= whi)).any()})
            stats['by_chunk'][name]['%s %s' % (kind, ident)] = \
                (int(m.sum()), int(frames.min()), int(frames.max()), srcs)
            bad = [int(fr) for fr in frames
                   if not any(wlo <= fr <= whi for _, wlo, whi in decl)]
            if bad:
                problems.append('%s %s diff outside declared windows in %s: %d frames, '
                                'first f%d last f%d (declared %s)'
                                % (kind, ident, name, len(bad), bad[0], bad[-1], decl))
            if name == 'C1' and srcs != ['NE-1']:
                problems.append('C1 diff not NE-1 only: %s %s sources %s' % (kind, ident, srcs))
            if name == 'C3' and (srcs != ['NE-1'] or frames.max() > 1313):
                problems.append('C3 diff beyond NE-1 shrink tail: %s %s sources %s f%d-f%d'
                                % (kind, ident, srcs, frames.min(), frames.max()))
            if name == 'C3' and kind == 'look' and str(ident[0]).startswith('Map | cutter'):
                stats['cutter_c3_diff_frames'] += int(m.sum())
                problems.append('cutter leak into C3: %s diff %d frames f%d-f%d'
                                % (ident, int(m.sum()), frames.min(), frames.max()))

    la = dict(chan_map(live['anim.json']['channels'])); la.update(chan_map(live['anim.json']['static']))
    ca = dict(chan_map(copy_['anim.json']['channels'])); ca.update(chan_map(copy_['anim.json']['static']))
    for ident in sorted(set(la) | set(ca), key=str):
        judge('anim', ident, la.get(ident), ca.get(ident))
    ll, cl = chan_map(live['look.json']['params']), chan_map(copy_['look.json']['params'])
    for ident in sorted(set(ll) | set(cl), key=str):
        judge('look', ident, ll.get(ident), cl.get(ident))
    lo_, co = live['u4-hide-render.json']['objects'], copy_['u4-hide-render.json']['objects']
    for name in sorted(set(lo_) | set(co)):
        judge('hide', name, (lo_.get(name) or {}).get('runs'), (co.get(name) or {}).get('runs'))
    # restored glow pulse: both boat lines' glow C6 Bounce peak in the copy, f1059-1073
    for owner in ('Map | houseboat | line | glow C6', 'Map | cutter | line | glow C6'):
        for i in range(3):
            c = cl.get((owner, 'nodes["Bounce"].inputs[0].default_value', i))
            v = eval_np(c)[1059 - 1:1073] if c else np.array([])
            stats['glow_peak']['%s[%d]' % (owner, i)] = float(v.max()) if len(v) else None
            live_v = eval_np(ll.get((owner, 'nodes["Bounce"].inputs[0].default_value', i)))[1059 - 1:1073]
            if not len(v) or abs(float(v.max()) - float(live_v.max())) > 1e-6:
                problems.append('glow pulse not restored: %s Bounce[%d] copy peak %r live peak %r'
                                % (owner, i, stats['glow_peak']['%s[%d]' % (owner, i)],
                                   float(live_v.max()) if len(live_v) else None))
    stats['unjudged'] = 0
    return problems, stats


def census(live, copy_, ne1_fill, ne4_fill, speed_fill, c2_fill):
    """Returns (problems, changed) — problems named; changed = declared changed paths."""
    problems = []
    decl = declared_paths(ne1_fill, ne4_fill, c2_fill)
    changed = []
    for fn in sorted(set(live) | set(copy_)):
        if fn not in live or fn not in copy_:
            problems.append('file %s %s' % (fn, 'missing in copy' if fn in live else 'extra in copy'))
            continue
        for p in diff_paths(live[fn], copy_[fn]):
            changed.append((fn, p))
            if not any(fn == df and p[:len(dp)] == dp for df, dp in decl):
                problems.append('undeclared change %s %s' % (fn, p))
    # every fill entry present with the same value
    def walk(d, path):
        for p in path:
            d = d[p]
        return d
    ne4_by_ident = {(e['select']['owner'], e['select']['path'], e['select']['index']): e
                    for e in ne4_fill['entries']}
    for e in ne1_fill['entries']:
        op = e['op']
        if op == 'set_grid_axes':
            got = copy_['sets.json']['grid']['instance'].get('axes')
        elif op == 'replace_channel':
            s = e['select']; ident = (s['owner'], s['path'], s['index'])
            got = chan_map(copy_['anim.json']['channels']).get(ident)
            if ident in chan_map(copy_['anim.json']['static']):
                problems.append('NE-1 %s still in static' % (s,))
            if ident in ne4_by_ident:
                # NE4 pulse fill applied after NE-1 supersedes this channel; it must carry
                # every NE-1 key (co) and be the value in the copy (checked below as NE4)
                ne4_keys = {(k['co'][0], k['co'][1]) for k in ne4_by_ident[ident]['value']['keys']}
                missing = [(k['co'][0], k['co'][1]) for k in e['value']['keys']
                           if (k['co'][0], k['co'][1]) not in ne4_keys]
                if missing:
                    problems.append('NE4 channel %s drops NE-1 keys %s' % (ident, missing))
                continue
        elif op == 'replace_runs':
            got = copy_['u4-hide-render.json']['objects'][e['match']['object']]['runs']
        elif op == 'set_replaced_by':
            got = copy_['intended-differences.json']['replaced_by'].get(e['match']['v3'])
        elif op == 'set_difference_objects':
            got = [x for x in copy_['intended-differences.json']['differences']
                   if x['id'] == e['match']['id']][0]['objects']
        if got != e['value']:
            problems.append('NE-1 entry %s %s value differs in copy' % (op, e.get('select') or e.get('match')))
    for e in ne4_fill['entries']:
        s = e['select']; ident = (s['owner'], s['path'], s['index'])
        got = chan_map(copy_['anim.json']['channels']).get(ident)
        if got != e['value']:
            problems.append('NE4 pulse entry %s value differs in copy' % (ident,))
        if ident in chan_map(copy_['anim.json']['static']):
            problems.append('NE4 pulse %s still in static' % (ident,))
    # NE4 speed declaration: entries [] and the declared existing glow present in the copy
    if speed_fill.get('entries') != []:
        problems.append('NE4 speed fill entries %r, want [] (declaration only)'
                        % (speed_fill.get('entries'),))
    decl_speed = (speed_fill.get('values') or {}).get('speed_glow_existing')
    if not isinstance(decl_speed, dict):
        problems.append('NE4 speed declaration values.speed_glow_existing missing')
    else:
        ch = decl_speed['channel']; lo, hi = decl_speed['window']
        for i in ch['indices']:
            c = chan_map(copy_['look.json']['params']).get((ch['owner'], ch['path'], i))
            if c is None:
                problems.append('speed glow channel %s %s[%d] missing in copy'
                                % (ch['owner'], ch['path'], i))
                continue
            v = eval_np(c)
            peak_frames = [int(f) for f in FRAMES[lo - 1:hi]
                           if abs(v[f - 1] - decl_speed['peak_rgb'][i]) <= 1e-6]
            want = list(range(decl_speed['peak_plateau'][0], decl_speed['peak_plateau'][1] + 1))
            if peak_frames != want:
                problems.append('speed glow %s[%d] peak plateau %s, declared %s'
                                % (ch['owner'], i, peak_frames, want))
            if abs(v[lo - 1] - decl_speed['base_rgb'][i]) > 1e-6:
                problems.append('speed glow %s[%d] base at f%d %r, declared %r'
                                % (ch['owner'], i, lo, float(v[lo - 1]), decl_speed['base_rgb'][i]))
        member_runs = copy_['u4-hide-render.json']['objects'][decl_speed['member']]['runs']
        if not any(a <= decl_speed['word_frame'] <= b for a, b in member_runs):
            problems.append('speed member %s not drawn at word f%d (runs %s)'
                            % (decl_speed['member'], decl_speed['word_frame'], member_runs))
    for e in c2_fill['entries']:
        op, t, s = e['op'], e.get('target'), e.get('select') or {}
        if op == 'requirement':
            continue
        if op == 'replace_channel':
            got = chan_map(copy_[t]['channels']).get((s['owner'], s['path'], s['index']))
            if got != e['value']:
                problems.append('C2 entry %s replace_channel %s value differs' % (e['row'], s))
        elif op == 'add_static':
            got = chan_map(copy_[t]['static']).get((s['owner'], s['path'], s['index']))
            if got != e['value']:
                problems.append('C2 entry %s add_static %s value differs' % (e['row'], s))
        elif op == 'replace_runs':
            if copy_[t]['objects'][s['object']]['runs'] != e['value']:
                problems.append('C2 entry %s replace_runs %s value differs' % (e['row'], s['object']))
        elif op in ('set', 'assert'):
            if walk(copy_[t], s['path']) != e['value']:
                problems.append('C2 entry %s %s %s value differs' % (e['row'], op, s['path']))
        elif op == 'splice_keys':
            hit = chan_map(copy_[t]['params']).get((s['owner'], s['path'], s['index']))
            lo, hi = e['window']
            want = [k for k in chan_map(live[t]['params'])[(s['owner'], s['path'], s['index'])]['keys']
                    if not (lo <= k['co'][0] <= hi)] + e['value']
            want = sorted(want, key=lambda k: k['co'][0])
            if hit is None or hit['keys'] != want:
                problems.append('C2 entry %s splice_keys %s keys differ (window %s)' % (e['row'], s, e['window']))
        elif op == 'add_difference':
            got = [x for x in copy_[t]['differences'] if x['id'] == e['value']['id']]
            if got != [e['value']]:
                problems.append('C2 entry %s add_difference %s differs' % (e['row'], e['value']['id']))
    # REV must-fix + NE-1 headline facts, read from the copy
    ah = copy_['u4-hide-render.json']['always_hidden']
    for n in B023:
        if n not in ah:
            problems.append('B023 rod %r not in always_hidden' % n)
    d = [x for x in copy_['intended-differences.json']['differences'] if x['id'] == 'axes-kept-past-f93'][0]
    if TEXT_FIX['what_to'] not in d['what'] or TEXT_FIX['proof_to'] not in d['proof'] \
            or 'always_hidden' not in d['what']:
        problems.append('intended-difference axes-kept-past-f93 text not exact: %r / %r' % (d['what'], d['proof']))
    axes = copy_['sets.json']['grid']['instance'].get('axes')
    if not axes or axes.get('leave') != 1313 or axes.get('exit') != 'shrink' or axes.get('exit_len') != 14:
        problems.append('grid axes object wrong: %r' % axes)
    for tag, peak, ne4_peak in (('Tag | SIZE', 490, 1104), ('Tag | EARLIER', 503, 1118),
                                ('Tag | RECENT', 503, 1118)):
        for i in range(3):
            c = chan_map(copy_['anim.json']['channels']).get((tag, 'scale', i))
            pts = [(k['co'][0], k['co'][1]) for k in c['keys']] if c else []
            pk = max(pts, key=lambda p: p[1]) if pts else None
            if not pk or pk[0] != peak or abs(pk[1] - 1.12) > 1e-9:
                problems.append('%s scale[%d] pulse peak %r, want f%d 1.12' % (tag, i, pk, peak))
            if (float(ne4_peak), 1.12) not in pts:
                problems.append('%s scale[%d] NE4 B043 pulse peak f%d 1.12 missing, keys %s'
                                % (tag, i, ne4_peak, pts))
            if pts[-2:] != [(1299.0, 1.0), (1313.0, 1e-05)]:
                problems.append('%s scale[%d] shrink tail %r, want 1299->1313' % (tag, i, pts[-2:]))
        runs = copy_['u4-hide-render.json']['objects'][tag]['runs']
        if runs != [[1, 1312]]:
            problems.append('%s runs %r, want [[1, 1312]] (kept f1-1312)' % (tag, runs))
    return problems, changed

# ---------------------------------------------------------------- promote
# REV-U4-C2-MERGE-PREP must-fix / worker_build rule 14: promoting spec-c2 over
# live spec/ is a destructive write. --promote refuses unless (a) a dated
# backup dir is named and created+hash-verified BEFORE any live write,
# (b) live and copy still hash-match the prep-time state prep wrote on a
# census PASS (spec-c2.prep-state.json; any drift refuses by file name --
# rerun prep, never cp over drift), and (c) after copying the JSON layers,
# live JSON identity-diffs against spec-c2 at zero paths. Dry runs are the
# caller's next step (README); a stale-but-buildable spec passes a dry run,
# so identity, not dryrun, is the promote verify.
PREP_STATE = os.path.join(HERE, 'spec-c2.prep-state.json')


class PromoteRefused(Exception):
    pass


def _refuse(msg):
    raise PromoteRefused(msg)


def identity_diff(live_root, copy_root):
    """[(file, path-tuple)] JSON identity diff, live vs copy (parsed values,
    identity lists by identity via diff_paths). Missing/extra JSON files are
    named paths too."""
    live, copy_ = load_all(live_root), load_all(copy_root)
    out = []
    for fn in sorted(set(live) | set(copy_)):
        if fn not in live or fn not in copy_:
            out.append((fn, ('<file %s>' % ('missing in live' if fn in copy_ else 'extra in live'),)))
            continue
        out += [(fn, p) for p in diff_paths(live[fn], copy_[fn])]
    return out


def _hash_drift(label, want, root):
    """Named drift between prep-time hashes and the tree now on disk."""
    if not isinstance(want, dict) or not want:
        _refuse('promote refused: prep-state %s hashes missing/empty' % label)
    now = sha_tree(root)
    drift = sorted(k for k in set(want) | set(now) if want.get(k) != now.get(k))
    if drift:
        _refuse('promote refused: %s drift since prep in %s (rerun prep; '
                'never cp over drift)' % (label, ', '.join(drift)))
    return now


def _write_sha256sums(backup_dir):
    lines = []
    for dp, dns, fns in os.walk(backup_dir):
        dns[:] = [d for d in dns if d != '__pycache__']
        for fn in sorted(fns):
            if fn == 'SHA256SUMS':
                continue
            p = os.path.join(dp, fn)
            lines.append('%s  ./%s' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(),
                                       os.path.relpath(p, backup_dir)))
    with open(os.path.join(backup_dir, 'SHA256SUMS'), 'w') as fh:
        fh.write('\n'.join(sorted(lines)) + '\n')
    return len(lines)


def promote(live=LIVE, copy_root=COPY, backup_dir=None, prep_state=PREP_STATE):
    """Backup -> drift-refuse -> copy JSON layers -> identity verify.
    Returns stats dict. Raises PromoteRefused (named, live untouched) on any
    refusal before the copy step."""
    if not backup_dir:
        _refuse('promote refused: backup missing (--backup <dated-dir> is required; '
                'no backup, no promote)')
    for label, root in (('live', live), ('copy', copy_root)):
        if not isinstance(root, str) or not os.path.isdir(root):
            _refuse('promote refused: %s spec dir missing: %r' % (label, root))
        if not [fn for fn in os.listdir(root) if fn.endswith('.json')]:
            _refuse('promote refused: %s spec dir has no JSON layers: %s' % (label, root))
    live_abs, copy_abs, backup_abs = (os.path.abspath(x) for x in (live, copy_root, backup_dir))
    if live_abs == copy_abs:
        _refuse('promote refused: live and copy are the same dir: %s' % live_abs)
    for label, root in (('live', live_abs), ('copy', copy_abs)):
        if backup_abs == root or backup_abs.startswith(root + os.sep):
            _refuse('promote refused: backup dir inside %s spec: %s' % (label, backup_abs))
    if os.path.lexists(backup_abs):
        _refuse('promote refused: backup dir already exists (refusing to reuse/overwrite): %s'
                % backup_abs)
    if not prep_state or not os.path.isfile(prep_state):
        _refuse('promote refused: prep-state missing: %r (rerun prep; it writes '
                'spec-c2.prep-state.json on census PASS)' % (prep_state,))
    try:
        state = J(prep_state)
    except Exception as exc:
        _refuse('promote refused: prep-state malformed JSON %s: %s' % (prep_state, exc))
    if not isinstance(state, dict):
        _refuse('promote refused: prep-state is not an object: %s' % prep_state)
    live_hashes = _hash_drift('live spec', state.get('live_sha256'), live_abs)
    copy_hashes = _hash_drift('spec-c2 copy', state.get('copy_sha256'), copy_abs)
    # non-JSON layers stay live-owned, so they must already be byte-identical;
    # a difference here means the copy is not the prep of this live spec
    non_json = sorted(k for k in set(live_hashes) | set(copy_hashes)
                      if not k.endswith('.json'))
    differ = [k for k in non_json if live_hashes.get(k) != copy_hashes.get(k)]
    if differ:
        _refuse('promote refused: non-JSON layers differ live vs copy: %s' % ', '.join(differ))
    # dated backup FIRST, hash-verified, before any live write
    try:
        os.makedirs(backup_abs)
        shutil.copytree(live_abs, os.path.join(backup_abs, 'live-spec-before-promote'),
                        ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(copy_abs, os.path.join(backup_abs, 'spec-c2-promoted'),
                        ignore=shutil.ignore_patterns('__pycache__'))
        n_sums = _write_sha256sums(backup_abs)
    except Exception as exc:
        _refuse('promote refused: backup creation failed (%s: %s); live untouched'
                % (backup_abs, exc))
    if sha_tree(os.path.join(backup_abs, 'live-spec-before-promote')) != live_hashes:
        _refuse('promote refused: backup live-spec hashes do not match live; live untouched')
    if sha_tree(os.path.join(backup_abs, 'spec-c2-promoted')) != copy_hashes:
        _refuse('promote refused: backup spec-c2 hashes do not match copy; live untouched')
    # copy JSON layers only, each via temp file + replace in the live dir
    json_files = sorted(fn for fn in copy_hashes if fn.endswith('.json'))
    for fn in json_files:
        tmp = os.path.join(live_abs, '.promote-%s.tmp' % fn)
        shutil.copyfile(os.path.join(copy_abs, fn), tmp)
        os.replace(tmp, os.path.join(live_abs, fn))
    diff = identity_diff(live_abs, copy_abs)
    if diff:
        _refuse('promote FAILED identity verify: live JSON vs spec-c2 diff %d paths %s; '
                'restore from backup %s' % (len(diff), diff, backup_abs))
    after = sha_tree(live_abs)
    non_json_after = {k: after.get(k) for k in non_json}
    if non_json_after != {k: live_hashes.get(k) for k in non_json}:
        _refuse('promote FAILED: non-JSON live layers changed; restore from backup %s'
                % backup_abs)
    return {'backup_dir': backup_abs, 'backup_files': n_sums,
            'json_copied': len(json_files), 'identity_diff_paths': 0,
            'live_files': len(live_hashes), 'copy_files': len(copy_hashes)}


def verify_identity(live=LIVE, copy_root=COPY, allow=()):
    """Post-promote identity verify. allow: exact 'file:path.dotted' strings
    for named bookkeeping paths (retroactive 17:50 check); anything else,
    and any allowed path that is NOT actually differing, is a problem."""
    diff = identity_diff(live, copy_root)
    named = ['%s:%s' % (fn, '.'.join(str(x) for x in p)) for fn, p in diff]
    allow = list(allow)
    problems = ['identity diff not allowed: %s' % n for n in named if n not in allow]
    problems += ['allowed bookkeeping path not differing (stale allow): %s' % a
                 for a in allow if a not in named]
    return named, problems


def _cli(argv):
    """--promote --backup DIR [--live DIR --copy DIR --prep-state FILE]
    --verify-only [--live DIR --copy DIR] [--allow file:path.dotted]..."""
    opts, allow, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        if a in ('--promote', '--verify-only'):
            opts[a] = True; i += 1
        elif a in ('--backup', '--live', '--copy', '--prep-state', '--allow'):
            if i + 1 >= len(argv):
                print('REFUSED: %s needs a value' % a); return 2
            if a == '--allow':
                allow.append(argv[i + 1])
            else:
                opts[a] = argv[i + 1]
            i += 2
        else:
            print('REFUSED: unknown argument %r (want --promote --backup DIR, or --verify-only)' % a)
            return 2
    if opts.get('--promote') and opts.get('--verify-only'):
        print('REFUSED: --promote and --verify-only together'); return 2
    live = opts.get('--live', LIVE); copy_root = opts.get('--copy', COPY)
    try:
        if opts.get('--verify-only'):
            named, problems = verify_identity(live, copy_root, allow)
            print('identity verify live %s vs copy %s' % (live, copy_root))
            print('identity diff paths %d' % len(named))
            print('json files judged %d' % len(set(load_all(live)) | set(load_all(copy_root))))
            for n in named:
                print('  diff %s%s' % (n, ' (allowed bookkeeping)' if n in allow else ''))
            if problems:
                for p in problems:
                    print('PROBLEM', p)
                print('IDENTITY VERIFY FAIL')
                return 1
            print('IDENTITY VERIFY PASS: diff paths %d, allowed bookkeeping %d, unallowed 0'
                  % (len(named), len(allow)))
            return 0
        stats = promote(live, copy_root, opts.get('--backup'),
                        opts.get('--prep-state', PREP_STATE))
    except PromoteRefused as exc:
        print(str(exc))
        return 1
    print('PROMOTE PASS: backup %s (SHA256SUMS files %d), JSON layers copied %d, '
          'identity diff paths %d' % (stats['backup_dir'], stats['backup_files'],
                                      stats['json_copied'], stats['identity_diff_paths']))
    print('next: dry runs on live spec (README promote step), both must PASS')
    return 0


def main():
    if os.path.lexists(PREP_STATE):
        os.remove(PREP_STATE)  # stale state must never authorise a promote
    live_sha_before = sha_tree(LIVE)
    ne1_fill, ne4_fill, speed_fill, c2_fill, added, idx_before, idx_after = build_copy()
    live, copy_ = load_all(LIVE), load_all(COPY)
    problems, changed = census(live, copy_, ne1_fill, ne4_fill, speed_fill, c2_fill)
    fproblems, fstats = frame_census(live, copy_, ne1_fill, ne4_fill, c2_fill)
    problems += fproblems
    # known-bad probes on in-memory mutants of the copy (never the files)
    probes = []

    def probe(name, mut, needle, frame=False, speed=None):
        if frame:
            p, _ = frame_census(live, mut, ne1_fill, ne4_fill, c2_fill)
        else:
            p, _ = census(live, mut, ne1_fill, ne4_fill, speed or speed_fill, c2_fill)
        probes.append((name, any(needle in x for x in p)))

    mut = copy.deepcopy(copy_)
    mut['anim.json']['channels'] = [c for c in mut['anim.json']['channels']
                                    if not (c['owner'] == 'Tag | SIZE' and c['path'] == 'scale' and c['index'] == 0)]
    probe('drop NE-1 Tag | SIZE scale[0] channel', mut, 'Tag | SIZE')
    mut = copy.deepcopy(copy_)
    mut['u4-hide-render.json']['objects']['Tag | EARLIER']['runs'] = [[1, 36]]
    probe('revert NE-1 Tag | EARLIER runs to [[1,36]]', mut, 'Tag | EARLIER')
    mut = copy.deepcopy(copy_)
    mut['photo.json']['capture_frame'] = mut['photo.json']['capture_frame'] + 1
    probe('change C2 IMG capture_frame value', mut, 'capture_frame')
    mut = copy.deepcopy(copy_)
    mut['render.json']['_probe_undeclared'] = 1
    probe('undeclared key in render.json', mut, 'undeclared change render.json')
    mut = copy.deepcopy(copy_)
    mut['u4-hide-render.json']['always_hidden'] = [n for n in mut['u4-hide-render.json']['always_hidden']
                                                   if n != 'Rod | B023 EARLIER']
    probe('drop Rod | B023 EARLIER from always_hidden', mut, 'Rod | B023 EARLIER')
    # NE4 pulse dropped: tag channel back to the NE-1-only value (no B043 pulse)
    mut = copy.deepcopy(copy_)
    ne1_tag = [e['value'] for e in ne1_fill['entries'] if e['op'] == 'replace_channel'
               and e['select'] == {'owner': 'Tag | SIZE', 'path': 'scale', 'index': 0}][0]
    mut['anim.json']['channels'] = [copy.deepcopy(ne1_tag) if (c['owner'], c['path'], c['index'])
                                    == ('Tag | SIZE', 'scale', 0) else c
                                    for c in mut['anim.json']['channels']]
    probe('drop NE4 B043 pulse (Tag | SIZE back to NE-1 only)', mut, 'NE4')
    # cutter leak into C3: shift a cutter look key past the boundary hold
    mut = copy.deepcopy(copy_)
    for c in mut['look.json']['params']:
        if c['owner'] == 'Map | cutter | line' and c['index'] == 0:
            c['keys'] = sorted(c['keys'] + [{'co': [1400.0, c['keys'][-1]['co'][1] + 0.5],
                                             'hl': [1399.0, c['keys'][-1]['co'][1] + 0.5],
                                             'hr': [1401.0, c['keys'][-1]['co'][1] + 0.5],
                                             'ipo': 'CONSTANT', 'h1': 'FREE', 'h2': 'FREE'}],
                               key=lambda k: k['co'][0])
    probe('cutter colour leak into C3 at f1400', mut, 'cutter leak into C3', frame=True)
    # glow pulse deleted again (the REV-U4-C2-ROWS must-fix): flatten Bounce in f1059-1073
    mut = copy.deepcopy(copy_)
    for c in mut['look.json']['params']:
        if 'glow C6' in c['owner'] and 'Bounce' in c['path']:
            base = [k['co'][1] for k in c['keys'] if k['co'][0] == 1059.0]
            for k in c['keys']:
                if base and 1059.0 <= k['co'][0] <= 1073.0:
                    k['co'][1] = k['hl'][1] = k['hr'][1] = base[0]
    probe('glow C6 Bounce pulse deleted f1059-1073', mut, 'glow pulse not restored', frame=True)
    # C2 change leaking into C1
    mut = copy.deepcopy(copy_)
    for c in mut['anim.json']['channels']:
        if (c['owner'], c['path'], c['index']) == ('B040', 'scale', 0):
            c['keys'][0]['co'] = [100.0, 0.5]
    probe('C2 B040 scale change at f100 (C1)', mut, 'outside declared windows in C1', frame=True)
    # speed declaration dropped / turned into an entry
    probe('speed declaration missing', copy_, 'speed declaration',
          speed={'entries': [], 'values': {}})
    probe('speed fill carries an entry', copy_, 'declaration only',
          speed={'entries': [{'op': 'replace_channel'}],
                 'values': speed_fill['values']})
    for name, caught in probes:
        print('probe %-52s %s' % (name, 'CAUGHT' if caught else 'MISSED'))
        if not caught:
            problems.append('known-bad probe missed: %s' % name)
    live_sha_after = sha_tree(LIVE)
    if live_sha_before != live_sha_after:
        problems.append('LIVE spec/ changed during prep: %s' %
                        [k for k in live_sha_before if live_sha_before[k] != live_sha_after.get(k)])
    # list-order note (identity census above; order itself is not a value change)
    order = {}
    for lst in ('channels', 'static'):
        a = [(c['owner'], c['path'], c['index']) for c in live['anim.json'][lst]]
        b = [(c['owner'], c['path'], c['index']) for c in copy_['anim.json'][lst]]
        order[lst] = sum(1 for x, y in zip(a, b) if x != y)
    # dry-run mirror: dryrun_build.py wants the spec's parent to hold dump/ etc (unit4-build layout);
    # mirror unit4-build with symlinks, spec -> ../spec-c2 (the copy above). Rebuilt every run, so
    # reapplying a redone fill is: rerun this script, rerun the two dry runs (README).
    dry = os.path.join(HERE, 'dry')
    if os.path.lexists(dry):
        shutil.rmtree(dry)
    os.makedirs(dry)
    for n in os.listdir(U4):
        if n != 'spec' and not n.startswith('spec-chunk-'):   # dryrun recreates scoped chunk specs
            os.symlink(os.path.join(U4, n), os.path.join(dry, n))
    os.symlink(COPY, os.path.join(dry, 'spec'))
    ne4 = [e for e in c2_fill['entries'] if e['row'] == 'NE-4']
    print('NE-4 entries in redone C2 fill: %d (splice_keys %d, requirement %d; glow pulse '
          'restored, cutter hold at f1298/f1299)' %
          (len(ne4), sum(1 for e in ne4 if e['op'] == 'splice_keys'),
           sum(1 for e in ne4 if e['op'] == 'requirement')))
    reqs = [(e['row'], e['value']['owner']) for e in c2_fill['entries'] if e['op'] == 'requirement']
    print('C2 fill entries total: %d, requirement entries: %d' % (len(c2_fill['entries']), len(reqs)))
    print('headline: axes kept f1-1312, SIZE pulse peak f490, EARLIER/RECENT pulse peak f503, '
          'NE4 B043 SIZE peak f1104, EARLIER/RECENT peak f1118, speed glow peak plateau '
          'f1139-1141 (existing, declaration entries 0), shrink exit f1299-1313, '
          'B023 rods hidden all Unit 4: 10')
    print('apply order: NE-1 (%d entries) -> NE4 pulse (%d entries) -> NE4 speed declaration '
          '(0 entries) -> redone C2 (%d entries)' %
          (len(ne1_fill['entries']), len(ne4_fill['entries']), len(c2_fill['entries'])))
    print('NE-1 entries applied: %d' % len(ne1_fill['entries']))
    print('NE4 pulse entries applied: %d' % len(ne4_fill['entries']))
    print('NE4 speed declaration entries applied: 0 (existing glow validated in copy)')
    print('C2 entries applied: %d (requirement entries not applied, owners: %s)' %
          (len(c2_fill['entries']) - len(reqs), reqs))
    print('frame census f1-1962: judged %d identities (anim channels+static, look params, '
          'hide objects), unjudged %d, diff identities %d, diff identity-frames %d, '
          'cutter C3 diff frames %d' %
          (fstats['judged'], fstats['unjudged'], fstats['diff_identities'],
           fstats['diff_frames'], fstats['cutter_c3_diff_frames']))
    for chunk in ('C1', 'C2', 'C3'):
        rows = fstats['by_chunk'][chunk]
        srcs = sorted({s for _, _, _, ss in rows.values() for s in ss})
        print('frame census %s: diff identities %d, diff identity-frames %d, sources %s' %
              (chunk, len(rows), sum(r[0] for r in rows.values()), srcs))
        for ident, (n, lo, hi, ss) in sorted(rows.items()):
            print('  %s diff %s %s frames %d f%d-f%d' % (chunk, ident, ss, n, lo, hi))
    print('glow C6 Bounce peaks f1059-1073 in copy: %s' %
          {k: round(v, 6) for k, v in sorted(fstats['glow_peak'].items())})
    # diff vs the pre-rerun copy, when the backup is present (never written here)
    before_dir = os.path.join(HERE, 'spec-c2.before-rerun')
    if os.path.isdir(before_dir):
        before_spec = load_all(before_dir)
        bchanged = []
        for fn in sorted(set(before_spec) | set(copy_)):
            if before_spec.get(fn) != copy_.get(fn):
                bchanged += [(fn, p) for p in diff_paths(before_spec.get(fn), copy_.get(fn))]
        print('diff vs spec-c2.before-rerun: files differing %s, changed paths %d' %
              (sorted({fn for fn, _ in bchanged}), len(bchanged)))
        for fn, p in bchanged:
            print('  before-rerun changed %s %s' % (fn, p))
    print('B023 always_hidden added by prep: %s (already in live spec: %s)' %
          (added, len(B023) - len(added)))
    print('INDEX counts before %s after %s' % (idx_before, idx_after))
    print('declared changed paths vs live spec: %d' % len(changed))
    for fn, p in changed:
        print('  changed %s %s' % (fn, p))
    print('anim list positions differing by order only: %s' % order)
    print('live spec files hashed: %d, unchanged during prep: %s' %
          (len(live_sha_before), live_sha_before == live_sha_after))
    if problems:
        print('CENSUS FAIL %d problems:' % len(problems))
        for x in problems:
            print('  PROBLEM', x)
        return 1
    W(PREP_STATE, {'live_sha256': live_sha_before, 'copy_sha256': sha_tree(COPY),
                   'note': 'prep-time hashes; --promote refuses on any drift vs these'})
    print('prep-state written: %s (live files %d, copy files %d)'
          % (PREP_STATE, len(live_sha_before), len(sha_tree(COPY))))
    print('CENSUS PASS: every NE-1 (%d) + NE4 pulse (%d) + speed declaration (0 entries) + '
          'C2 (%d applied) fill entry present same value; no undeclared change; frame census '
          'f1-1962 judged %d unjudged %d; probes %d/%d caught' %
          (len(ne1_fill['entries']), len(ne4_fill['entries']),
           len(c2_fill['entries']) - len(reqs), fstats['judged'], fstats['unjudged'],
           len(probes), len(probes)))
    return 0


if __name__ == '__main__':
    sys.exit(_cli(sys.argv[1:]) if sys.argv[1:] else main())
