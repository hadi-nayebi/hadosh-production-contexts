"""RD-SET-U1 comparator (plain Python, no Blender): Unit 1 FIX1 in-file workshop vs kit/workshop_set.blend.

Input: proof/dump-set.json, proof/dump-fix1.json (from set_dump.py). Output: proof/set-map.json + printed summary.
Classes for every object in the 8 set collections of Unit 1:
  LINK      - same name in the set, static in Unit 1, world matrix / geometry / materials / visibility equal
  OVERRIDE  - same name in the set, animated in Unit 1 (object, data or shape-key action): keeps Unit 1's
              own action on an editable library override (manual: assign a local Action to the override)
  LOCAL     - not in the set (Unit 1 beat props such as the lamp, rays, Google): stays local, re-parented
              to the override of its old parent
  MISMATCH  - same name, static, but differs from the set (listed with the measured difference; never
              silently overridden: WORKSHOP_SET.md forbids per-unit overrides of the set look)
  SET_ONLY  - in the set but not in Unit 1 (would appear in Unit 1's picture)
Materials: every animated material used by a set object is listed with its rest value in the set
(-> parameter exposed through an Attribute node, type View Layer; Unit 1 animates the scene property).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'proof')
SET_COLLS = ['00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench', '03  •  Brush jar',
             '04  •  B001–02   /   English dictionary', '05  •  Terminal & keyboard',
             '06  •  B007   /   The idea', '10  •  B008   /   Ceramic tray']
UNIT_CAMERA = 'Camera | Wide → Tray'   # Unit 1 keeps its own camera (WORKSHOP_SET.md step 2)
TOL = 2e-5


def maxdiff(a, b):
    return max(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))


def main():
    S = json.load(open(os.path.join(P, 'dump-set.json')))
    U = json.load(open(os.path.join(P, 'dump-fix1.json')))
    sf = S['per_frame'][str(S['frames'][0])]
    frames = [str(f) for f in U['frames']]
    uobj = U['objects']
    in_set_colls = {n for n, o in uobj.items() if any(c in SET_COLLS for c in o['collections'])}
    animated = {n for n, o in uobj.items()
                if (o['anim'] and o['anim']['action']) or (o['data_anim'] and o['data_anim']['action'])
                or (o.get('shape_keys') and o['shape_keys']['anim'] and o['shape_keys']['anim']['action'])}

    def moves(n):  # changes between dumped frames (anim through parent counts too)
        mws = [U['per_frame'][f]['objects'][n]['mw'] for f in frames if n in U['per_frame'][f]['objects']]
        hs = {U['per_frame'][f]['objects'][n]['hide'] for f in frames if n in U['per_frame'][f]['objects']}
        gs = {str(U['per_frame'][f]['objects'][n]['geo']) for f in frames if n in U['per_frame'][f]['objects']}
        return any(maxdiff(mws[0], m) > TOL for m in mws[1:]) or len(hs) > 1 or len(gs) > 1

    cls, notes = {}, {}
    for n in sorted(in_set_colls):
        if n == UNIT_CAMERA:
            cls[n] = 'UNIT_CAMERA'; continue
        if n not in S['objects']:
            cls[n] = 'LOCAL'; continue
        if n in animated:
            cls[n] = 'OVERRIDE'; continue
        so, uo = S['objects'][n], uobj[n]
        diffs = []
        su, uu = sf['objects'].get(n), U['per_frame'][frames[0]]['objects'].get(n)
        if so['parent'] != uo['parent']:
            diffs.append('parent %s vs %s' % (uo['parent'], so['parent']))
        if su and uu:
            d = maxdiff(su['mw'], uu['mw'])
            if d > TOL: diffs.append('matrix %.2e' % d)
            if su['geo'] != uu['geo']: diffs.append('geometry %s vs %s' % (uu['geo'], su['geo']))
            if su['hide'] != uu['hide']: diffs.append('hide_render %s vs %s' % (uu['hide'], su['hide']))
        if [m[0] for m in so['mats']] != [m[0] for m in uo['mats']]:
            diffs.append('materials')
        if moves(n):
            # static object moved by an animated parent (e.g. children of the tray drop): rides the override parent
            cls[n] = 'LINK_FOLLOWS_PARENT' if not diffs else 'MISMATCH'
        else:
            cls[n] = 'MISMATCH' if diffs else 'LINK'
        if diffs: notes[n] = diffs
    set_only = sorted(n for n in S['objects'] if n not in uobj)

    # materials used by linked/overridden set objects: equal node values at Unit 1 frame 1?
    used = set()
    for n, c in cls.items():
        if c.startswith('LINK') or c in ('OVERRIDE', 'MISMATCH'):
            used.update(m[0] for m in uobj[n]['mats'] if m[0])
    mat_rows = {}
    for m in sorted(used):
        um, sm = U['materials'].get(m), S['materials'].get(m)
        anim_m = bool(um and ((um['anim'] and um['anim']['action']) or (um['tree_anim'] and um['tree_anim']['action'])))
        row = dict(animated=anim_m, in_set=sm is not None, diffs={})
        if sm is not None:
            sv = sf['materials'][m].get('nodes', {})
            for f in frames:
                uv = U['per_frame'][f]['materials'][m].get('nodes', {})
                for node, nd in uv.items():
                    for k, v in nd['inputs'].items():
                        w = sv.get(node, {}).get('inputs', {}).get(k)
                        if w != v:
                            row['diffs'].setdefault(node + '/' + k, {})[f] = [v, w]
            if sf['materials'][m].get('links') != U['per_frame'][frames[0]]['materials'][m].get('links'):
                row['links_differ'] = True
        mat_rows[m] = row

    summary = {}
    for c in cls.values():
        summary[c] = summary.get(c, 0) + 1
    res = dict(summary=summary, classes=cls, notes=notes, set_only=set_only, materials=mat_rows,
               static_mat_mismatch=[m for m, r in mat_rows.items() if r['diffs'] and not r['animated']],
               animated_set_materials=[m for m, r in mat_rows.items() if r['animated']])
    json.dump(res, open(os.path.join(P, 'set-map.json'), 'w'), indent=1)
    print('SUMMARY', summary)
    print('SET_ONLY', set_only)
    print('MISMATCH', {n: notes[n] for n, c in cls.items() if c == 'MISMATCH'})
    print('ANIMATED SET MATERIALS', res['animated_set_materials'])
    print('STATIC MATERIAL MISMATCH', res['static_mat_mismatch'])
    print('OVERRIDE', sorted(n for n, c in cls.items() if c == 'OVERRIDE'))
    print('LOCAL', sorted(n for n, c in cls.items() if c == 'LOCAL'))


if __name__ == '__main__':
    main()
