"""One-shot patch of extract_spec_u6.py for U6-SPEC-FILL-C2 (exact replacements, count==1)."""
import pathlib
p = pathlib.Path('unit6-build/extract_spec_u6.py')
s = p.read_text()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)

rep("""--out DIR (PROJ-relative) writes the whole fill under DIR (spec jsons, TODO-FILL.tsv,
u6-arrows-pending.json, proof.json) instead of live spec/ + spec-pending/, so a later
chunk fill never disturbs a build reading spec/ (U6-SPEC-FILL-C2, GEN 2323).
--camera-rig-fill PATH preserves that job's rig verbatim as camera.json rig (an extract
rerun must never overwrite U6-CAM-RIG's fill); coverage beyond the fill is a named TODO.
MF3 applied when house objects are in scope: nothing house drawn before 'house.'
(GEN 1892); entrance alpha compressed/shifted, later sync preserved (see mf3_alpha).
Run from PROJ: render-slot/cpulock --job U6-SPEC-FILL-C2 -- nice -n 15 python3 unit6-build/extract_spec_u6.py --end 2323 --out unit6-build/spec-pending/spec-full-2323 --camera-rig-fill unit6-build/spec-pending/camera-rig-fill.json""",
"""--spec-dir/--pending-dir stage the fill away from live spec/ + spec-pending/, so a
later chunk fill never disturbs a build reading spec/ (U6-SPEC-FILL-C2, GEN 2323).
--camera-rig-fill PATH preserves that file's rig verbatim as camera.json rig (an extract
rerun must never overwrite U6-CAM-RIG's merged rig in spec/camera.json); rig coverage
beyond GEN 1319 is a named TODO (owner U6-CAM-RIG-C34).
MF3 applied when house objects are in scope: nothing house drawn before 'house.'
(GEN 1892); entrance alpha compressed/shifted, later sync preserved (see mf3_alpha).
Run from PROJ: render-slot/cpulock --job U6-SPEC-FILL-C2 -- nice -n 15 python3 unit6-build/extract_spec_u6.py --end 2323 --spec-dir unit6-build/spec-pending/spec-full-2323 --pending-dir unit6-build/spec-pending/spec-full-2323-pending --camera-rig-fill unit6-build/spec/camera.json""")

rep("END = int(sys.argv[sys.argv.index('--end') + 1]) if '--end' in sys.argv else 702",
    "END = int(sys.argv[sys.argv.index('--end') + 1]) if '--end' in sys.argv else 702\n"
    "CAM_FILL = sys.argv[sys.argv.index('--camera-rig-fill') + 1] if '--camera-rig-fill' in sys.argv else None")

# MF3 alpha transform, applied in the kept loop
rep("""GROW5 = ['Follow cutter', 'Follow houseboat', 'Voyage', 'Destination', 'Boatness']  # MF5 fade->grow""",
"""GROW5 = ['Follow cutter', 'Follow houseboat', 'Voyage', 'Destination', 'Boatness']  # MF5 fade->grow
HOUSE_WORD_GEN = W(1927)   # 'house.' v5g f1927 (findings story_order)
CLUSTER_GEN = W(2188)      # 'cluster.' v5g f2188; Home drawings 1.2 s early move with MF3
mf3 = {}
def mf3_alpha(n, alpha):
    \"\"\"MF3 story order on the GEN alpha curve. House mean point + home pins reach
    alpha>0.01 at GEN 1714-1717, 5.0-5.5 s before 'house.' GEN 1892: nothing house
    drawn before the word. Ramp already complete before the word (mean point):
    shift the entrance to the word, plateau/exit unchanged (min of shifted/original).
    Ramp still rising at the word (home pins, alpha 0.46 there, 1.0 at GEN 2323):
    compress [first, END] onto [word, END], end alpha/sync preserved. Home NN
    drawings: shift so alpha10 lands on 'cluster.', plateau/end unchanged.\"\"\"
    a = alpha.copy(); drawn = np.flatnonzero(a > 0.01)
    if len(drawn) == 0: return a
    g0 = int(drawn[0]) + 1
    if n.startswith('Home pin ') or n in ('House mean point', 'House mean point \\u2022 core'):
        if g0 >= HOUSE_WORD_GEN: return a
        if a[:HOUSE_WORD_GEN-1].max() >= 0.99:
            d = HOUSE_WORD_GEN - g0
            shifted = np.zeros_like(a); shifted[d:] = a[:-d]
            out = np.minimum(shifted, a); how = 'entrance shifted +%df to house word, plateau/exit unchanged' % d
        else:
            xs = np.linspace(g0, END, END - HOUSE_WORD_GEN + 1)
            out = np.zeros_like(a); out[HOUSE_WORD_GEN-1:] = np.interp(xs, np.arange(1, END+1), a)
            how = 'alpha ramp compressed GEN %d-%d onto %d-%d, end alpha preserved' % (g0, END, HOUSE_WORD_GEN, END)
        mf3[n] = dict(first_drawn_before=g0, first_drawn_after=int(np.flatnonzero(out > 0.01)[0]) + 1, method=how)
        return out
    if re.match(r'^Home \\d\\d \\|', n):
        a10 = np.flatnonzero(a >= 0.1)
        if len(a10) == 0: return a
        d = CLUSTER_GEN - (int(a10[0]) + 1)
        if d <= 0: return a
        shifted = np.zeros_like(a); shifted[d:] = a[:-d]
        out = np.minimum(shifted, a)
        mf3[n] = dict(first_drawn_before=g0, first_drawn_after=int(np.flatnonzero(out > 0.01)[0]) + 1,
                      method='entrance shifted +%df so alpha10 lands on cluster word GEN %d, plateau/end unchanged' % (d, CLUSTER_GEN))
        return out
    return a""")

rep("""    tr = dict(location=M[:, :, 3].copy(), rotation_quaternion=q, scale=s, color=col[GV, kidx[n]].copy())""",
"""    tr = dict(location=M[:, :, 3].copy(), rotation_quaternion=q, scale=s, color=col[GV, kidx[n]].copy())
    tr['color'][:, 3] = mf3_alpha(n, tr['color'][:, 3])  # MF3, no-op outside house/home scope
    vis = (pres[GV, kidx[n]] > 0) & (tr['color'][:, 3] > 0.01)""")

# later tip arrows (house 12 + house mean + mean + step), MF3/MF6 declared
rep("""# camera reference path + holds + angle off mean arrow axis (MF9 evidence)""",
"""def tip_track(head, shaft, start_min=None):
    t = mw[GV, kidx[head], :, 3]; vis = gen_vis(shaft); tr = {}
    for idx in range(3):
        keys, val, err = refit(GF, hold_hidden(t[:, idx], vis), TOL['location'])
        tr[('x','y','z')[idx]] = keys if keys is not None else round(val, 9)
    runs = runs_of(vis)
    if start_min and runs and runs[0][0] < start_min:  # MF3: not drawn before the word
        runs = [[max(a, start_min), b] for a, b in runs if b >= start_min]
    return dict(head_object_v5g=head, shaft_object_v5g=shaft, drawn_runs=runs, tip_keys=tr,
                shaft_radius_scale=round(float(np.linalg.norm(mw[99, kidx[shaft], :, 0])), 9))
LATER_ARROWS = [('house %02d' % i, 'House %02d \\u2022 head' % i, 'House %02d \\u2022 shaft' % i, HOUSE_WORD_GEN) for i in range(12)] + [
    ('house mean', 'House mean \\u2022 head', 'House mean \\u2022 shaft', HOUSE_WORD_GEN),
    ('mean', 'Mean \\u2022 head', 'Mean \\u2022 shaft', None),
    ('step original', 'Step \\u2022 original \\u2022 head', 'Step \\u2022 original \\u2022 shaft', None)]
later_tips = [dict(id=i, hub='Hub | local',
                   alpha=('MF3 entrance alpha compressed/shifted to house word GEN %d like home pins/mean point; '
                          'drawn_runs start clamped there' % HOUSE_WORD_GEN) if sm else
                         ('MF6 Mean shaft/tip edge pop-out v5g f1357 gets a fade exit in the arrow layer'
                          if i == 'mean' else 'alpha as v5g'),
                   **tip_track(h, sh, sm)) for i, h, sh, sm in LATER_ARROWS]
def drawn_span(names):
    fr = [g for n in names for g in range(1, END+1) if gen_vis(n)[g-1]]
    return [min(fr), max(fr)] if fr else None
# camera reference path + holds + angle off mean arrow axis (MF9 evidence)""")

rep("STATUS = 'C1-complete U6-SPEC-FILL Dec 26 2026 from accepted v5g dump (2346f -> GEN 2323f, scope GEN 1-%d); owned TODO rows name their job' % END",
    "STATUS = 'spec fill Dec 26 2026 from accepted v5g dump (2346f -> GEN 2323f, scope GEN 1-%d); owned TODO rows name their job' % END")

rep("""    open(os.path.join(HERE, 'spec-hub-fill.json'), 'w'), indent=1, ensure_ascii=False)""",
    """    open(os.path.join(SPEC if '--spec-dir' in sys.argv else HERE, 'spec-hub-fill.json'), 'w'), indent=1, ensure_ascii=False)""")

rep("""    library_job=(todo_rows.append(('assets.json.library', 'extract props blend from ref, C1 layout objects, MF10 facing, MF8 drum clearance, MF12 line width', 'U6-PROPS-LIB')), 'U6-PROPS-LIB extract props blend from unit6-build/ref/u6-v5g-build-ref.blend: only %d C1 layout objects,""",
    """    library_job=(todo_rows.append(('assets.json.library', 'extract props blend from ref, %d layout objects, MF10 facing, MF8 drum clearance, MF12 line width' % len(layout), 'U6-PROPS-LIB-2' if END > 1319 else 'U6-PROPS-LIB')), ('U6-PROPS-LIB-2' if END > 1319 else 'U6-PROPS-LIB') + ' extract props blend from unit6-build/ref/u6-v5g-build-ref.blend: only %d layout objects,""")

# camera rig preservation
rep("""todo_rows.append(('camera.json.rig.mf9', 'MF9 move camera >=25deg off arrow axis (reference angle 0.0deg C1) ; rig fitted to reference path in scope', 'U6-CAM-RIG'))""",
"""if CAM_FILL:  # preserve U6-CAM-RIG's merged rig verbatim; extract must never overwrite it
    rig = load(CAM_FILL)['rig']
    todo_rows.append(('camera.json.rig.c3c4', 'rig fill covers GEN 1-1319 (MF9 -25deg orbit, preserved verbatim from %s); extend fit to C3 1320-1835 + C4 1836-2323, dolly ends GEN 1319 until then' % CAM_FILL, 'U6-CAM-RIG-C34'))
else:
    todo_rows.append(('camera.json.rig.mf9', 'MF9 move camera >=25deg off arrow axis (reference angle 0.0deg C1) ; rig fitted to reference path in scope', 'U6-CAM-RIG'))""")
rep("""    proof=dict(tol_px=0.05, worst_px=None, by='U6-CAM-RIG (MF9 off-axis move changes picture by design)')))""",
    """    proof=dict(tol_px=0.05, worst_px=None, by='U6-CAM-RIG rig preserved verbatim from %s (GEN 1-1319); C3/C4 extension owner U6-CAM-RIG-C34' % CAM_FILL if CAM_FILL else 'U6-CAM-RIG (MF9 off-axis move changes picture by design)')))""")

# pending arrows: later items, sweep runs, spans, current kit text
rep("""write_pending('u6-arrows-pending.json', dict(layer='arrows', kit='kit/arrow_layer.py has no 3D tip-arrow layer (grep tip_arrow: none); MF11 pending like Unit 5',""",
    """write_pending('u6-arrows-pending.json', dict(layer='arrows', kit='kit/arrow_layer.py tip_arrows (U5-ARROW-3D): items need id/shaft_d/material/hub_spans/drawn_runs/tip_keys; shaft_d + material + hub_spans owed by U5-ARROW-3D, tracks/runs declared here',""")
rep("""    later_arrows='house 12 + house-mean + mean + step arrows: tip tracks in C2+ fill, hidden until house GEN %d (MF3); Mean shaft/tip edge pop-out v5g f1357 gets fade exit (MF6)' % house_word_gen,""",
    """    later_arrows=dict(items=[dict(shaft_d=todo('spec-pending/u6-arrows-pending.json.later_arrows.items[%d].shaft_d' % i, 'kit standard shaft diameter, head ~2x old (MF11), line >=1.5px (MF12)', 'U5-ARROW-3D'), **t) for i, t in enumerate(later_tips)],
                      mean_edge_fade=todo('spec-pending/u6-arrows-pending.json.later_arrows.mean_edge_fade', 'MF6 Mean shaft/tip edge pop-out v5g f1357 (GEN 1353) gets fade exit', 'U5-ARROW-3D')),""")
rep("""    axis_dashes=dict(objects=sorted(n for n, c in cls.items() if c == 'axis_dash'), method='MF13 GN screen-constant dashes',""",
    """    axis_dashes=dict(objects=sorted(n for n, c in cls.items() if c == 'axis_dash'), drawn_span_gen=drawn_span([n for n, c in cls.items() if c == 'axis_dash']), method='MF13 GN screen-constant dashes',""")
rep("""    arcs=dict(objects=sorted(n for n, c in cls.items() if c == 'arc'),""",
    """    arcs=dict(objects=sorted(n for n, c in cls.items() if c == 'arc'), drawn_span_gen=drawn_span([n for n, c in cls.items() if c == 'arc']),""")
rep("""    light_sweep=dict(objects=sorted(n for n, c in cls.items() if c == 'light_sweep'),
                     method='MF6 one travelling sweep with fades, no pops',""",
    """    light_sweep=dict(objects=sorted(n for n, c in cls.items() if c == 'light_sweep'),
                     drawn_runs_gen={n: runs_of(gen_vis(n)) for n in sorted(n for n, c in cls.items() if c == 'light_sweep')},
                     method='MF6 one travelling sweep with fades, no pops (28 segments pop in/out v5g f1883-1927; Hadi call, build recommended)',""")

rep("""entries.append(dict(object='house fan/pins/mean (later chunks)', channel='presence+color.alpha',
                    span_gen=[1, house_word_gen-1], kind='must_not_draw_gen',
                    reason='MF3 nothing house before house. GEN %d; alpha ramp compressed to preserve later sync in C2+ fill' % house_word_gen))""",
"""entries.append(dict(object='house fan/pins/mean', channel='presence+color.alpha',
                    span_gen=[1, house_word_gen-1], kind='must_not_draw_gen',
                    reason='MF3 nothing house before house. GEN %d; entrance alpha compressed/shifted in extract (mf3_alpha), end/plateau sync preserved; %d library objects transformed' % (house_word_gen, len(mf3))))""")

for old, new in [
 ("'MF3': 'declared: house hidden until GEN %d, applied in C2+ fill (C1 has no house)' % house_word_gen,",
  "'MF3': 'applied in extract when in scope: house hidden until GEN %d, entrance alpha compressed/shifted (mf3_alpha, %d library objects + house arrows drawn_runs clamped); Home drawings alpha10 on cluster GEN %d' % (house_word_gen, len(mf3), CLUSTER_GEN),"),
 ("'MF5': 'applied C1: Follow labels grow-from-dot; Voyage/Destination/Boatness in later scope; FONT world-placed',",
  "'MF5': 'applied: Follow/Voyage/Destination/Boatness labels grow-from-dot when in scope; FONT world-placed',"),
 ("'MF6': 'declared pending: light sweep + mean edge fade (later chunks)',",
  "'MF6': 'declared pending: light sweep owner U6-LIGHT-SWEEP (28 objects, drawn runs in pending), mean edge fade owner U5-ARROW-3D; Outside hull gone with MF4 leaders',"),
 ("'MF9': 'C1 rig exact static reference; off-axis move owned U6-CAM-RIG (reference angle 0.0deg)',",
  "'MF9': 'rig preserved verbatim from U6-CAM-RIG fill GEN 1-1319 (-25deg orbit) when --camera-rig-fill given; C3/C4 extension owner U6-CAM-RIG-C34',"),
 ("'MF11': 'declared pending: tip tracks spec-pending, kit has no 3D tip layer, owner U5-ARROW-3D',",
  "'MF11': 'declared pending: fleet 13 + house 12 + house-mean + mean + step tip tracks in spec-pending, shaft_d/material/hub_spans owner U5-ARROW-3D (kit tip_arrows landed)',"),
]:
    rep(old, new)

rep("""todo('spec/later-chunks', '%d library objects first drawn after GEN %d plus house/mean/step arrows, arcs, sweep: C2 703-1319 then C3/C4 fill' % (len(later), END), 'U6-SPEC-FILL-C2')""",
    """if later: todo('spec/later-chunks', '%d library objects first drawn after GEN %d plus house/mean/step arrows, arcs, sweep: C2 703-1319 then C3/C4 fill' % (len(later), END), 'U6-SPEC-FILL-C2')""")

rep("""              cam_angle_deg=[round(float(ang.min()),2), round(float(ang.max()),2)],""",
    """              cam_angle_deg=[round(float(ang.min()),2), round(float(ang.max()),2)],
              mf3_objects=len(mf3), later_arrows=len(later_tips), camera_rig_fill=CAM_FILL,""")
rep("""os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
json.dump(report, open(os.path.join(HERE, 'proof', 'u6-spec-extract.json'), 'w'), indent=1, ensure_ascii=False)""",
    """_proof = os.path.join(SPEC, 'proof.json') if '--spec-dir' in sys.argv else os.path.join(HERE, 'proof', 'u6-spec-extract.json')
os.makedirs(os.path.dirname(_proof), exist_ok=True)
json.dump(report, open(_proof, 'w'), indent=1, ensure_ascii=False)""")

p.write_text(s)
print('patched ok', len(s))
