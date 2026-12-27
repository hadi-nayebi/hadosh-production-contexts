"""U3-DUMP: read-only diff of the Unit 3 v6 and v9 build-method dumps (dump_build.py output), plain Python.

  python3 unit3-build/diff_v6_v9.py unit3-build/dump/dump-v6.json unit3-build/dump/dump-v9.json \
      unit3-build/spec/intended-differences.json unit3-build/dump/v6-vs-v9.md

Compares objects (added/removed; per object: parent, constraints, modifiers, materials, shadow visibility,
rest loc/scale, data incl. font/body/size/dims, the set of animated F-curves and each curve's keys/span/values),
materials, fonts and scene settings. Every change is classified against the seven declared intended differences
by the object class it touches (FIX-PATTERNS P1-P5) or marked NEW (needs a named intended difference or a
decision). Classification is by name grammar + field, written per row so a reviewer can check each one.
"""
import json, re, sys

ARROW = re.compile(r'(?i)arrowhead|arrow ?shaft|\| arrow|^arrow')
ANNOT = re.compile(r'^(Leader( thread)?( \| .+)?|Tether\.[AB]( \| .+)?|B\d{3} \| Copper line|Tether( \| .+)?)$')
PRINT = re.compile(r'(?i)print|photo|polaroid')
HIST = re.compile(r'(?i)earlier|recent|history')
BOAT = re.compile(r'(?i)canoe|kayak|houseboat|speedboat|carrack|boat|pin')


def rnd(v, n=5):
    if isinstance(v, float):
        return round(v, n)
    if isinstance(v, list):
        return [rnd(x, n) for x in v]
    if isinstance(v, dict):
        return {k: rnd(x, n) for k, x in v.items()}
    return v


def fsig(fc):
    return rnd(dict(nkeys=fc.get('nkeys'), span=fc.get('span'), vmin=fc.get('vmin'), vmax=fc.get('vmax'),
                    v_first=fc.get('v_first'), v_last=fc.get('v_last'), intervals=fc.get('intervals')), 4)


def fcs(o):
    a = o.get('anim') or {}
    return {'%s[%s]' % (f['path'], f['idx']): fsig(f) for f in a.get('fcurves') or []}


def classify(name, field):
    if field.startswith('font') or field in ('data.font', 'data.font_path') or field == 'fonts':
        return 'NEW: font change (v8 U34-APPLY2 lineage) -> needs a named intended difference or confirmation it is superseded'
    if ANNOT.match(name):
        if 'shadow' in field:
            return 'thread-shadows-off'
        return 'tether-live-anchor'
    if ARROW.search(name):
        if field.startswith('fcurve:scale') or field.startswith('fcurve:delta_scale'):
            return 'arrow-world-size'
        if HIST.search(name):
            return 'axis-head-size-lift'
        return 'boat-head-lift'
    if PRINT.search(name):
        return 'print-world'
    if BOAT.search(name) and (field.startswith('loc') or field.startswith('fcurve:location')):
        return 'map-true-xy'
    return 'NEW: unclassified -> needs a named intended difference or a decision'


def main(a, b, idp, out):
    A, B = json.load(open(a)), json.load(open(b))
    ids = [d['id'] for d in json.load(open(idp))['differences']]
    rows = []
    oa = {o['name']: o for o in A['objects']}
    ob = {o['name']: o for o in B['objects']}
    for n in sorted(set(ob) - set(oa)):
        rows.append((n, 'object added in v9', '', ob[n]['type'], classify(n, 'added')))
    for n in sorted(set(oa) - set(ob)):
        rows.append((n, 'object removed in v9', oa[n]['type'], '', classify(n, 'removed')))
    for n in sorted(set(oa) & set(ob)):
        x, y = oa[n], ob[n]
        for f in ('parent', 'parent_type', 'constraints', 'modifiers', 'materials', 'hide_render', 'loc', 'scale',
                  'cycles_vis', 'in_scene'):
            if rnd(x.get(f)) != rnd(y.get(f)):
                fld = 'shadow' if f == 'cycles_vis' else f
                rows.append((n, f, json.dumps(rnd(x.get(f)))[:90], json.dumps(rnd(y.get(f)))[:90], classify(n, fld)))
        dx, dy = x.get('data') or {}, y.get('data') or {}
        for k in sorted(set(dx) | set(dy)):
            if k in ('users', 'anim'):
                continue
            if rnd(dx.get(k)) != rnd(dy.get(k)):
                rows.append((n, 'data.' + k, json.dumps(rnd(dx.get(k)))[:90], json.dumps(rnd(dy.get(k)))[:90],
                             classify(n, 'data.' + k)))
        fa, fb = fcs(x), fcs(y)
        for k in sorted(set(fa) | set(fb)):
            if fa.get(k) != fb.get(k):
                st = 'added' if k not in fa else 'removed' if k not in fb else 'changed'
                rows.append((n, 'fcurve:%s (%s)' % (k, st), json.dumps(fa.get(k))[:90], json.dumps(fb.get(k))[:90],
                             classify(n, 'fcurve:' + k)))
    ma, mb = A.get('materials', {}), B.get('materials', {})
    for k in sorted(set(ma) | set(mb)):
        if rnd(ma.get(k)) != rnd(mb.get(k)):
            st = 'added' if k not in ma else 'removed' if k not in mb else 'changed'
            rows.append(('material ' + k, st, '', '', classify(k, 'material')))
    fa = sorted((f['name'], f['path']) for f in A.get('fonts', []))
    fb = sorted((f['name'], f['path']) for f in B.get('fonts', []))
    if fa != fb:
        rows.append(('fonts', 'font datablocks', json.dumps(fa)[:200], json.dumps(fb)[:200], classify('fonts', 'fonts')))
    for k in sorted(set(A['scene']) | set(B['scene'])):
        if k in ('anim',):
            continue
        if rnd(A['scene'].get(k)) != rnd(B['scene'].get(k)):
            rows.append(('scene', k, json.dumps(rnd(A['scene'].get(k)))[:90], json.dumps(rnd(B['scene'].get(k)))[:90],
                         'NEW: scene setting -> decide'))
    cls = {}
    for r in rows:
        key = r[4] if r[4] in ids else r[4].split(' ->')[0]
        cls.setdefault(key, set()).add(r[0])
    with open(out, 'w') as fh:
        fh.write('# Unit 3 v6 vs v9 (read-only build-method diff, U3-DUMP Dec 25 2026)\n\n')
        fh.write('v6 = reference (rendered, watched by Hadi Dec 24). v9 = unrendered patch-script session file '
                 '(v7 heads/tether/shadows FA-J19..21, v8 fonts U34-APPLY2, v9 tether RD-J20).\n')
        fh.write('Source dumps: %s, %s. Frames v6 %s, v9 %s.\n\n' % (a, b, A.get('frames'), B.get('frames')))
        fh.write('## Summary by class (%d changed fields)\n\n' % len(rows))
        for k in sorted(cls, key=lambda k: (k not in ids, k)):
            tag = 'intended difference' if k in ids else 'NOT covered'
            fh.write('- **%s** (%s): %d objects -- %s\n' % (k, tag, len(cls[k]), ', '.join(sorted(cls[k]))[:600]))
        fh.write('\n## Rows\n\n| object | field | v6 | v9 | class |\n|---|---|---|---|---|\n')
        for r in rows:
            fh.write('| %s |\n' % ' | '.join(str(c).replace('|', '/') for c in r))
    print('DIFF OK rows', len(rows), {k: len(v) for k, v in cls.items()})


if __name__ == '__main__':
    main(*sys.argv[1:5])
