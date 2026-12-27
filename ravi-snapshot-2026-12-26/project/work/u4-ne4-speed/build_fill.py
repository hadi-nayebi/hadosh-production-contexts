"""U4-NE4-SPEED-PULSE: census drawn speed-axis members at B043 'speed' f1139 in the
spec-c2 copy and write unit4-build/spec-rows-NE4-speed-fill.json.

Finding (derived below, nothing typed from notes): the drawn speed member
Spindle | inlay (material 'Speed grid | Spindle') already carries a v3 glow
pulse in look.json params, peak plateau on the word frame, same grammar as the
size/history axis glows. So the fill declares the existing pulse and adds no
entry: a second 14+14 pulse peaking f1143 would double-acknowledge / retime
the axis-glow grammar its siblings use, and scaling the data axis is refused.
"""
import json, os

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BASE = os.path.join(PROJ, 'work/u4-c2-merge-prep/spec-c2')
OUT = os.path.join(PROJ, 'unit4-build/spec-rows-NE4-speed-fill.json')
WORD = 1139
GLOW = 'nodes["Glow"].inputs[0].default_value'


def J(p):
    return json.load(open(p))


def ancestors(objs, n):
    out, seen = [], set()
    while objs.get(n, {}).get('parent') and objs[n]['parent'] not in seen:
        n = objs[n]['parent']; seen.add(n); out.append(n)
    return out


def main():
    lay = J(os.path.join(BASE, 'layout.json'))['objects']
    hide = J(os.path.join(BASE, 'u4-hide-render.json'))['objects']
    look = J(os.path.join(BASE, 'look.json'))['params']
    anim = J(os.path.join(BASE, 'anim.json'))

    def runs(n):
        return (hide.get(n) or {}).get('runs')

    def drawn(n, f=WORD):
        return any(a <= f <= b for a, b in (runs(n) or []))

    # membership: speed axis subtree + SPEED tag family + grid lines (rule 10)
    members = []
    for n in sorted(lay):
        anc = ancestors(lay, n)
        if n == 'B036 | Speed axis' or 'B036 | Speed axis' in anc:
            fam = 'speed axis subtree'
        elif n == 'Tag | SPEED' or 'Tag | SPEED' in anc:
            fam = 'SPEED tag family'
        elif n.startswith('B037 | Parallel to ') or n.startswith('Principal measure'):
            fam = 'grid lines'
        else:
            continue
        members.append({'name': n, 'family': fam, 'type': lay[n]['type'],
                        'parent': lay[n].get('parent'), 'materials': lay[n].get('materials') or [],
                        'runs': runs(n), 'drawn_at_word': drawn(n)})
    print('census members', len(members))
    for m in members:
        if m['family'] != 'grid lines' or m['name'].startswith('Principal'):
            print('member', m['family'], repr(m['name']), m['type'], 'runs', m['runs'],
                  'drawn', m['drawn_at_word'], 'mats', m['materials'])
    grid = [m for m in members if m['family'] == 'grid lines']
    print('grid lines', len(grid), 'drawn', sum(m['drawn_at_word'] for m in grid))

    def glow(owner):
        out = {}
        for p in look:
            if p['owner'] == owner and p['path'] == GLOW:
                out[p['index']] = [(k['co'][0], k['co'][1]) for k in p['keys']]
        return out

    def pulse(owner, lo, hi):
        g = glow(owner)
        assert sorted(g) == [0, 1, 2], (owner, sorted(g))
        base = [dict(g[i])[lo] for i in range(3)]
        peak = [max(v for f, v in g[i] if lo <= f <= hi) for i in range(3)]
        plateau = sorted({f for i in range(3) for f, v in g[i]
                          if lo <= f <= hi and v == peak[i]})
        return {'owner': owner, 'window': [lo, hi], 'base_rgb': base, 'peak_rgb': peak,
                'peak_over_base': [peak[i] / base[i] for i in range(3)],
                'peak_plateau': [int(min(plateau)), int(max(plateau))]}

    speed = pulse('Speed grid | Spindle', 1135, 1147)
    size = pulse('Speed grid | Principal axes', 1095, 1109)
    hist = pulse('Speed grid | History axis', 1109, 1123)
    for p in (speed, size, hist):
        print('glow pulse', p['owner'], 'window', p['window'], 'plateau', p['peak_plateau'],
              'base', [round(x, 6) for x in p['base_rgb']],
              'peak', [round(x, 6) for x in p['peak_rgb']],
              'ratio', [round(x, 3) for x in p['peak_over_base']])
    # material users of the spindle material, drawn or not
    users = [(m['name'], m['runs'], m['drawn_at_word']) for m in members
             if 'Speed grid | Spindle' in m['materials']]
    print('spindle material users', users)
    # anim channels on the drawn speed member: no scale pulse invented
    print('anim channels+static', len(anim['channels']), len(anim['static']),
          'look params', len(look))

    fill = {
        'job': 'U4-NE4-SPEED-PULSE',
        'basis': '1962-frame build basis; base work/u4-c2-merge-prep/spec-c2 (NE-1 applied); '
                 'apply AFTER NE-1 fill + NE4 pulse fill',
        'status': 'code-done candidate; declaration only, no spec write; never written to '
                  'spec/ or spec-c2 by this job',
        'rows': ['NE-4'],
        'apply': {
            'schema': 'entries[] same shape as spec-rows-NE4-pulse-fill.json',
            'order': 'NE-1 fill first, then NE4 pulse fill, then this fill',
            'note': 'entries is empty by decision: the speed acknowledgment already exists '
                    'as a glow pulse on the drawn speed axis member (values.speed_glow_existing). '
                    'No second pulse, no axis scaling.',
        },
        'values': {
            'speed_glow_existing': {
                'word': ['B043', 'speed'],
                'word_frame': WORD,
                'declaration': 'EXISTING GLOW PULSE: Spindle | inlay, the drawn member of '
                               'B036 | Speed axis at f1139, already pulses its material glow '
                               'on the word (v3 keys in look.json), peak plateau f1139-1141, '
                               'same axis-glow grammar as size (Principal axes, plateau '
                               'f1100-1102 on size f1100) and history (History axis, plateau '
                               'f1114-1116 on history f1114). NE-4 speed third is fulfilled in '
                               'the picture; Tag | SPEED is undrawn then (runs [[84, 514]]). '
                               'Adding the briefed 14+14 glow pulse peaking f1143 would '
                               'double-acknowledge speed and retime it off the sibling '
                               'axis-glow grammar, so no entry is added. Hadi judges the '
                               'strength/timing in the C2 chunk watch.',
                'member': 'Spindle | inlay',
                'axis': 'B036 | Speed axis',
                'material': 'Speed grid | Spindle',
                'channel': {'target': 'look.json', 'owner': 'Speed grid | Spindle',
                            'path': GLOW, 'indices': [0, 1, 2]},
                'window': speed['window'],
                'peak_plateau': speed['peak_plateau'],
                'base_rgb': speed['base_rgb'],
                'peak_rgb': speed['peak_rgb'],
                'peak_over_base': speed['peak_over_base'],
                'amplitude_mapping': 'tag pulse is 1.12x scale; existing glow peak/base is '
                                     'far above a 1.12x brightness mapping on every channel '
                                     '(see peak_over_base), so no amplitude is added',
                'siblings': {'size': size, 'history': hist},
                'material_users': [{'name': n, 'runs': r, 'drawn_at_word': d}
                                   for n, r, d in users],
            },
            'census': {
                'word_frame': WORD,
                'members': members,
                'grid_lines_drawn': sum(m['drawn_at_word'] for m in grid),
                'grid_lines_total': len(grid),
            },
        },
        'entries': [],
    }
    with open(OUT, 'w') as f:
        json.dump(fill, f, indent=1)
        f.write('\n')
    print('wrote', os.path.relpath(OUT, PROJ), 'entries', len(fill['entries']))


if __name__ == '__main__':
    main()
