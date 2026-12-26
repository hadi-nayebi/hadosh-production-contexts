"""Check baked origin-grid scenes for the inner-piece mask-step flag (REVIEW-kit-fade2 s1).

Run inside Blender with a baked scene open:
  blender -b <baked.blend> -t 1 --python-exit-code 1 -P check_masks.py -- <U5|U6> <out.json>

Baked alpha of segment i = A(f) * ms[i] * seg_fade(i), where A(f) is the capped line
alpha and ms the softened label/head mask. Inner segments are indices 96..103
(96 fade + 8 inner + 96 fade); their seg_fade is the constant a0. A(f) is recovered
as max(alpha_i / seg_fade_i) over segments 67..132 (fade >= ~0.3*a0): exact when any
sampled segment is unmasked, an underestimate (so mask steps are overestimated,
i.e. conservative) if every sampled segment is masked. Reports the worst adjacent
mask-factor step at boundaries touching an inner segment, per event.
"""
import sys, json
from pathlib import Path
import bpy

ROOT = Path('/home/hatch/workspace/projects/section-zero-blender')
sys.path.insert(0, str(ROOT / 'kit'))
import origin_grid as og

EVENTS = {
    'U5': [('U5 A1', 303, 537), ('U5 A2', 694, 880), ('U5 B', 1648, 1726), ('U5 C', 2895, 2990)],
    'U6': [('U6 D2', 505, 594)],
}
unit = sys.argv[sys.argv.index('--') + 1]
out_path = sys.argv[sys.argv.index('--') + 2]
# Piece layout from the kit (Dec 23 max-length pieces): check every adjacent pair whose pieces are
# at least 30% of the line's peak brightness factor (mask steps are only visible where the line is).
LAYOUT = {}
for lid, along, off, k, n, principal in og.LINES:
    fades = [og.seg_fade(along, off, i) for i in range(og.SEGMENTS)]
    a0 = max(fades)
    samp = [i for i in range(og.SEGMENTS) if a0 > 0 and fades[i] >= 0.3 * a0]
    den = [i for i in samp if fades[i] >= 0.9 * a0]
    pairs = [(i, i + 1) for i in samp if (i + 1) in samp]
    LAYOUT[lid] = (fades, samp, den, pairs)
SAMPLE = sorted({i for v in LAYOUT.values() for i in v[1]})

# alpha fcurves for sampled segments of every line
curves = {}
missing = []
for lid, along, off, k, n, principal in og.LINES:
    for i in SAMPLE:
        name = 'Origin grid | line %s | seg %d' % (lid, i)
        o = bpy.data.objects.get(name)
        fc = None
        if o is not None and o.animation_data and o.animation_data.action:
            for c in o.animation_data.action.fcurves:
                if c.data_path == 'color' and c.array_index == 3:
                    fc = c
                    break
        if fc is None:
            # _bake_rows skips a constant channel; with zero rows outside the event
            # that means alpha is identically 0 (fully masked at every frame)
            missing.append(name)
            curves[(lid, i)] = None
        else:
            curves[(lid, i)] = fc
print('MASKCHECK objects sampled', len(curves), 'missing', len(missing), missing[:5])

results = {}
for ev_name, appear, leave in EVENTS[unit]:
    worst = []          # (step, frame, line, seg_pair, ms_pair, peak_alpha)
    worst_vis = []      # same, peak_alpha >= 0.05
    inner_ms_min = 1.0
    n_inner_full = 0    # inner pieces with ms < 0.02
    n_inner_half = 0    # inner pieces with ms < 0.5
    n_line_frames = 0
    for f in range(appear, leave + 1):
        for lid, along, off, k, n, principal in og.LINES:
            fades, samp, den, pairs = LAYOUT[lid]
            if not samp:
                continue
            alphas = {i: (curves[(lid, i)].evaluate(f) if curves[(lid, i)] else 0.0) for i in samp}
            A = max(alphas[i] / fades[i] for i in den)
            if A <= 1e-6:
                continue
            n_line_frames += 1
            ms = {i: min(alphas[i] / (A * fades[i]), 1.0) for i in samp}
            for i in samp:
                inner_ms_min = min(inner_ms_min, ms[i])
                if ms[i] < 0.02: n_inner_full += 1
                if ms[i] < 0.5: n_inner_half += 1
            a0 = max(fades)
            for i, j in pairs:
                step = abs(ms[i] - ms[j])
                rec = (step, f, lid, (i, j), (round(ms[i], 4), round(ms[j], 4)), round(A * a0, 4))
                worst.append(rec)
                if A * a0 >= 0.05:
                    worst_vis.append(rec)
    worst.sort(reverse=True); worst_vis.sort(reverse=True)
    results[ev_name] = dict(
        frames=[appear, leave], line_frames=n_line_frames,
        worst_step=round(worst[0][0], 4) if worst else None,
        worst=dict(step=round(worst[0][0], 4), frame=worst[0][1], line=worst[0][2],
                   segs=worst[0][3], ms=worst[0][4], peak_alpha=worst[0][5]) if worst else None,
        top10=[dict(step=round(w[0], 4), frame=w[1], line=w[2], segs=w[3], ms=w[4],
                    peak_alpha=w[5]) for w in worst[:10]],
        worst_visible=dict(step=round(worst_vis[0][0], 4), frame=worst_vis[0][1],
                           line=worst_vis[0][2], segs=worst_vis[0][3], ms=worst_vis[0][4],
                           peak_alpha=worst_vis[0][5]) if worst_vis else None,
        inner_ms_min=round(inner_ms_min, 4),
        inner_fully_masked_pieces_frames=n_inner_full,
        inner_below_half_pieces_frames=n_inner_half,
    )
    print('MASKCHECK', ev_name, json.dumps(results[ev_name]['worst']),
          'inner_ms_min', results[ev_name]['inner_ms_min'],
          'full', n_inner_full, 'half', n_inner_half)

Path(out_path).write_text(json.dumps(
    dict(unit=unit, blend=bpy.data.filepath, missing=missing, events=results), indent=1))
print('MASKCHECK wrote', out_path)
LIMIT = 0.15
bad = {k: v['worst_visible'] for k, v in results.items() if v['worst_visible'] and v['worst_visible']['step'] > LIMIT}
if bad:
    print('MASKGATE FAIL', json.dumps(bad)); sys.exit(3)
print('MASKGATE PASS all events worst visible step <=', LIMIT)
