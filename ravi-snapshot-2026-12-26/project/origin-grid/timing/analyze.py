"""T1: grid event envelopes (pure kit numbers, no Blender) laid against the delivered narration words.
  python3 analyze.py   -> events.json, TIMING-TABLE rows printed, timeline-u5.png / timeline-u6.png / timeline-u4.png
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import origin_grid as og

FPS = 30
# Delivered specs (copied from origin-grid/prep/bake_u5.py, bake_u6.py, build-final/v5b_fix.py)
EVENTS = [
    dict(unit=5, name='A1', appear=303, word=482, leave=537, allow_long=True, z=False,
         serves='"That third number lifted some arrows above the plane and sent others below it." (f417-530)'),
    dict(unit=5, name='A2', appear=694, word=713, leave=880, allow_long=True, z=False, quiet=[(772, 833)],
         serves='"Size, history, and speed show how one differs from the next." (f627-717)'),
    dict(unit=5, name='B', appear=1648, word=1676, leave=1726,
         serves='"Or bend them at the local origin." (f1584/1650-1690)'),
    dict(unit=5, name='C', appear=2895, word=2923, leave=2990,
         serves='"Now look back down that arrow, toward the local origin." (f2841-2928)'),
    dict(unit=6, name='D2', appear=505, word=543, leave=594, z=False, quiet=[(358, 428)],
         serves='"We chose three because we can picture three dimensions at once." (f507-583)'),
]

def envelope(e):
    sp = og.Spec((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 1., e['appear'], e['word'], e['leave'],
                 z_axis=e.get('z', True), quiet=e.get('quiet', ()), name=e['name'], allow_long=e.get('allow_long', False))
    rows = []
    for f in range(e['appear'] - 5, e['leave'] + 6):
        st = og.state(f, sp)
        if not st: rows.append((f, 0., 0.)); continue
        tot = sum(l['alpha'] * l['grow'] * l['gauge'] for l in st['lines'].values())
        ring = st['ring']['alpha'] * st['ring']['thick'] if st['ring'] else 0.
        rows.append((f, tot, ring))
    m = max(r[1] for r in rows) or 1
    rows = [(f, g / m, r) for f, g, r in rows]
    return sp, rows

def stats(e, sp, rows):
    vis = [f for f, g, r in rows if g > .05]
    full = [f for f, g, r in rows if g >= .9]
    out = dict(name='U%d %s' % (e['unit'], e['name']), appear=e['appear'], leave=e['leave'],
               total_frames=e['leave'] - e['appear'], total_s=round((e['leave'] - e['appear']) / FPS, 2),
               first_visible=vis[0] if vis else None, gone=vis[-1] + 1 if vis else None,
               full_from=full[0] if full else None, full_to=full[-1] if full else None,
               hold_frames=len(full), hold_s=round(len(full) / FPS, 2),
               open_frames=(full[0] - e['appear']) if full else None,
               exit_start=sp.exit0, fade_frames=e['leave'] - sp.exit0,
               word=e['word'], peak=sp.peak, ring=(sp.ring0, sp.ring1), serves=e['serves'])
    return out

def words(u, voice=True):
    try: return json.load(open('words-voice-u%d.json' % u if voice else 'words-u%d.json' % u))
    except FileNotFoundError: return json.load(open('words-u%d.json' % u))

if __name__ == '__main__':
    res = []
    curves = {}
    for e in EVENTS:
        sp, rows = envelope(e)
        s = stats(e, sp, rows); res.append(s); curves[s['name']] = rows
        print(json.dumps(s))
    json.dump(dict(events=res, curves=curves), open('events.json', 'w'))
