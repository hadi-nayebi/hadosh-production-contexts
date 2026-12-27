#!/usr/bin/env python3
"""U4-WHOLE-APPLY-BUILD: apply all Unit 4 fills to a spec copy (or live with --live).

Order: story, G11 head_z, labels-at-tips, CRT ending, photo02 guard, C3 rows
(cutter option A), houseboat glow material, print placement fix.
Every op checked against was/was_keys/was_sha256 where the fill carries one;
refuse by name on drift. Prints census of changed paths per fill.
"""
import copy, hashlib, json, os, sys

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
U4 = os.path.join(PROJ, 'unit4-build')

class Refused(Exception):
    pass

def load_spec(d):
    spec = {}
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.json'):
            with open(os.path.join(d, fn)) as fh:
                spec[fn] = json.load(fh)
    return spec

def sha_json(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()

def chan(spec, fn, sel):
    hit = [c for c in spec[fn].get('channels', [])
           if (c.get('owner'), c.get('path'), c.get('index')) == (sel['owner'], sel['path'], sel['index'])]
    if len(hit) != 1:
        raise Refused('channel %r in %s hits %d' % (sel, fn, len(hit)))
    return hit[0]

def diff_paths(a, b, path=''):
    out = []
    if type(a) is not type(b):
        return [path or '<root>']
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append('%s.%s' % (path, k) if path else k)
            else:
                out += diff_paths(a[k], b[k], '%s.%s' % (path, k) if path else k)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append('%s[len %d->%d]' % (path, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_paths(x, y, '%s[%d]' % (path, i))
    elif a != b:
        out.append(path)
    return out

def apply_entry(spec, e):
    op = e.get('op')
    target = e.get('target')
    if op == 'requirement':
        return 'requirement (no write): %s' % str(e.get('value'))[:120]
    fn = os.path.basename(target) if target else None
    if fn not in spec:
        raise Refused('target %r not in spec' % (target,))
    d = spec[fn]
    sel = e.get('select') or e.get('match') or {}
    if op == 'replace_runs':
        name = sel.get('object') or sel.get('owner')
        cur = d['objects'].get(name)
        if not isinstance(cur, dict):
            raise Refused('replace_runs %r missing in %s' % (name, fn))
        if 'was' in e and cur.get('runs') != e['was']:
            raise Refused('replace_runs %s was %r != live %r' % (name, e['was'], cur.get('runs')))
        cur['runs'] = copy.deepcopy(e['value'])
    elif op == 'replace_channel':
        # C3 semantics: appended if absent
        hit = [c for c in d.get('channels', [])
               if (c.get('owner'), c.get('path'), c.get('index')) == (sel['owner'], sel['path'], sel['index'])]
        if not hit:
            d['channels'].append(copy.deepcopy(e['value']))
            return 'replace_channel appended %r' % (sel,)
        if len(hit) != 1:
            raise Refused('channel %r hits %d' % (sel, len(hit)))
        cur = hit[0]
        if 'was_keys' in e and [k['co'] for k in cur['keys']] != e['was_keys']:
            raise Refused('replace_channel %r was_keys mismatch' % (sel,))
        if 'was_sha256' in e and sha_json(cur) != e['was_sha256']:
            raise Refused('replace_channel %r was_sha256 mismatch (drift)' % (sel,))
        d['channels'][d['channels'].index(cur)] = copy.deepcopy(e['value'])
    elif op == 'add_always_hidden':
        for n in e['value']:
            if n in d['always_hidden'] or n in d['objects'] or n in d['always_visible']:
                raise Refused('%s already declared in hide layer' % n)
        d['always_hidden'] = d['always_hidden'] + list(e['value'])
    elif op == 'set_arrows_item_field':
        items = d['map_arrows']['items']
        hit = [i for i in items if i.get('id') == sel['id']]
        if len(hit) != 1:
            raise Refused('arrows item %r hits %d' % (sel['id'], len(hit)))
        field = e['field']
        if hit[0].get(field) != e.get('was'):
            raise Refused('arrows %s.%s was %r != live %r' % (sel['id'], field, e.get('was'), hit[0].get(field)))
        hit[0][field] = copy.deepcopy(e['value'])
    elif op == 'set_layout_loc_xy':
        name = sel['object']
        cur = d['objects'].get(name)
        if cur is None:
            raise Refused('layout %r missing' % name)
        if cur.get('loc') != e.get('was'):
            raise Refused('layout %s loc was %r != live %r' % (name, e.get('was'), cur.get('loc')))
        cur['loc'] = copy.deepcopy(e['value'])
    elif op == 'remove_leaders_item':
        lst = d[sel['list']]
        hit = [i for i in lst if i.get('id') == sel['id']]
        if len(hit) != 1:
            raise Refused('leaders %s id %r hits %d' % (sel['list'], sel['id'], len(hit)))
        if 'was' in e and hit[0] != e['was']:
            raise Refused('leaders item %r was mismatch' % sel['id'])
        lst.remove(hit[0])
    elif op == 'add_difference':
        if any(x.get('id') == e['value']['id'] for x in d['differences']):
            raise Refused('difference id %r already present' % e['value']['id'])
        d['differences'].append(copy.deepcopy(e['value']))
    elif op == 'replace_dolly_tail':
        keys = d['rig']['dolly_keys']
        frames = [k['co'][0] for k in e['value']]
        if frames != list(range(sel['from_frame'], sel['to_frame'] + 1)):
            raise Refused('dolly tail frames not contiguous declared span')
        if 'was' in e:
            cur_tail = sorted([k for k in keys if sel['from_frame'] <= k['co'][0] <= sel['to_frame']],
                              key=lambda k: k['co'][0])
            # was may be the old tail keys; check if it looks like keys
            if isinstance(e['was'], list) and e['was'] and isinstance(e['was'][0], dict) and 'co' in e['was'][0]:
                if cur_tail != e['was']:
                    raise Refused('dolly tail was mismatch (drift)')
        keep = [k for k in keys if k['co'][0] not in frames]
        if len(keep) + len(frames) != len(keys):
            raise Refused('dolly tail replaces frames not present')
        d['rig']['dolly_keys'] = sorted(keep + copy.deepcopy(e['value']), key=lambda k: k['co'][0])
    elif op == 'add_object':
        if sel['owner'] in d['objects']:
            raise Refused('add_object already present: %s' % sel['owner'])
        d['objects'][sel['owner']] = copy.deepcopy(e['value'])
    elif op == 'add_group_member':
        g = d['groups'][sel['group']]
        if e['value'] in g['members']:
            raise Refused('group member already present')
        g['members'].append(e['value'])
        # B048 pattern: animated == members (override hierarchy); amber has anim
        # channels, so it must be animated too or its scale keys never land.
        if 'animated' in g and e['value'] not in g['animated']:
            g['animated'].append(e['value'])
            return 'add_group_member + animated %s' % e['value']
    elif op == 'add_runs':
        if sel['owner'] in d['objects']:
            raise Refused('add_runs owner already present')
        d['objects'][sel['owner']] = copy.deepcopy(e['value'])
    elif op == 'add_channels':
        for c in e['value']:
            if any(x['owner'] == c['owner'] and x['path'] == c['path'] and x['index'] == c['index']
                   for x in d['channels']):
                raise Refused('channel already present %s %s[%s]' % (c['owner'], c['path'], c['index']))
            d['channels'].append(copy.deepcopy(c))
    elif op == 'add_static':
        v = e['value']
        for pool in ('static', 'channels'):
            if any(x.get('owner') == v['owner'] and x.get('path') == v['path'] and x.get('index') == v['index']
                   for x in d.get(pool, [])):
                raise Refused('add_static %r already in %s' % (v, pool))
        d.setdefault('static', []).append(copy.deepcopy(v))
    elif op == 'set':
        path = sel['path']
        cur = d
        for p in path[:-1]:
            cur = cur[p]
        if 'was' in e and cur[path[-1]] != e['was']:
            raise Refused('set %r was mismatch' % (path,))
        cur[path[-1]] = copy.deepcopy(e['value'])
    elif op == 'splice_keys':
        cur = chan(spec, fn if 'channels' in d else fn, sel) if 'channels' in d else None
        if cur is None:
            # look.json params shape
            hit = [c for c in d.get('params', [])
                   if (c.get('owner'), c.get('path'), c.get('index')) == (sel['owner'], sel['path'], sel['index'])]
            if len(hit) != 1:
                raise Refused('splice_keys %r hits %d in %s' % (sel, len(hit), fn))
            cur = hit[0]
        w = e['window']
        kept = [k for k in cur['keys'] if not (w[0] <= k['co'][0] <= w[1])]
        cur['keys'] = sorted(kept + copy.deepcopy(e['value']), key=lambda k: k['co'][0])
    elif op == 'assert':
        path = sel['path']
        cur = d
        for p in path:
            cur = cur[p]
        if cur != e['value']:
            raise Refused('assert %r: %r != %r' % (path, cur, e['value']))
    else:
        raise Refused('unknown op %r' % (op,))
    return None

FILLS = [
    ('story', 'spec-rows-C1-story-fill.json'),
    ('g11', 'spec-g11-fill.json'),
    ('labels-tips', 'spec-rows-labels-tips-fill.json'),
    ('crt-ending', 'spec-rows-crt-ending-fill.json'),
    ('photo02', 'spec-rows-photo02-fill.json'),
    ('c3-rows', 'spec-rows-C3-fill.json'),
]

def apply_glow(spec):
    items = spec['arrows.json']['map_arrows']['items']
    hit = [i for i in items if i.get('id') == 'houseboat']
    if len(hit) != 1:
        raise Refused('houseboat arrows item hits %d' % len(hit))
    was = copy.deepcopy(hit[0]['material'])
    if was != {'shaft': 'Map | houseboat | line', 'head': 'Map | houseboat | line'}:
        raise Refused('houseboat material was %r (drift)' % (was,))
    hit[0]['material'] = {'shaft': 'Map | houseboat | line | glow C6',
                          'head': 'Map | houseboat | line | glow C6'}
    return was

def apply_print(spec):
    """Print placement: v3 parent is the camera (props census), local loc
    (-1.5428571477532387, 0.8292857932024049, -4.0) identity rot, scale keys
    1e-5->1 (keys-v3 B040 | PhotographAction). Layout extraction dropped the
    camera parent and stored a rest-frame loc/rot with scale x2.9666, so GEN
    placed the print at the camera-local coords in world space, off-frame."""
    lay = spec['layout.json']['objects']['B040 | Photograph']
    if lay.get('parent') is not None:
        raise Refused('print parent already %r' % lay.get('parent'))
    was = {k: copy.deepcopy(lay[k]) for k in ('parent', 'loc', 'rot_euler', 'scale')}
    lay['parent'] = 'Camera | Wide → Tray'
    lay['loc'] = [-1.5428571477532387, 0.8292857932024049, -4.0]
    lay['rot_euler'] = [0.0, 0.0, 0.0]
    lay['scale'] = [9.999999747378752e-06] * 3
    factor = 2.9666099548339844
    n = 0
    for c in spec['anim.json']['channels']:
        if c['owner'] == 'B040 | Photograph' and c['path'] == 'scale':
            for k in c['keys']:
                for part in ('co', 'hl', 'hr'):
                    k[part][1] /= factor
            n += 1
    if n != 3:
        raise Refused('print scale channels %d != 3' % n)
    return was

def main():
    src = sys.argv[1]
    dst = sys.argv[2]
    spec = load_spec(src)
    orig = copy.deepcopy(spec)
    for name, fn in FILLS:
        with open(os.path.join(U4, fn)) as fh:
            fill = json.load(fh)
        before = copy.deepcopy(spec)
        notes = []
        for e in fill['entries']:
            r = apply_entry(spec, e)
            if r:
                notes.append(r)
        changed = []
        for f in sorted(spec):
            changed += ['%s:%s' % (f, p) for p in diff_paths(before.get(f), spec[f])]
        print('%s: %d entries, %d changed paths' % (name, len(fill['entries']), len(changed)))
        for nt in notes:
            print('  note:', nt)
    before = copy.deepcopy(spec)
    print('glow was:', apply_glow(spec))
    print('print was:', apply_print(spec))
    changed = []
    for f in sorted(spec):
        changed += ['%s:%s' % (f, p) for p in diff_paths(before.get(f), spec[f])]
    print('glow+print: %d changed paths' % len(changed))
    for p in changed:
        print('  ', p)
    # DOF verify (already landed 19:13, do not duplicate)
    cam = spec['camera.json']
    print('DOF data.dof=%r fstop_keys=%r focus_keys=%r' % (
        cam['data'].get('dof'),
        cam.get('dof_settings', {}).get('fstop_keys'),
        cam.get('dof_settings', {}).get('focus_keys')))
    if cam['data'].get('dof') is not True or not cam.get('dof_settings'):
        raise Refused('DOF not on in camera.json')
    os.makedirs(dst, exist_ok=True)
    for fn, doc in spec.items():
        with open(os.path.join(dst, fn), 'w') as fh:
            json.dump(doc, fh, indent=1, ensure_ascii=False)
            fh.write('\n')
    total = []
    for f in sorted(spec):
        total += ['%s:%s' % (f, p) for p in diff_paths(orig.get(f), spec[f])]
    print('TOTAL changed paths vs source: %d' % len(total))
    with open(os.path.join(os.path.dirname(os.path.abspath(dst)), 'census-diff.txt'), 'w') as fh:
        fh.write('\n'.join(total) + '\n')
    print('wrote', dst)

if __name__ == '__main__':
    main()
