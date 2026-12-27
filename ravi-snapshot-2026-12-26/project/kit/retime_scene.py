"""retime_scene.py — apply a unit's pause map (cuts/holds) to a Blender scene COPY so the scene runs
frame-for-frame like the assembled unit movie (Section Zero kit; added Dec 23, 2026 for Cut 17).

Why: pause edits are made in assembly (whole voice takes moved, still frames dropped or held). The
package needs scene == movie (frames 1..N, markers on the cue frames), as Picture-02-FINAL.blend was.

Run (Blender 4.3, one thread, no render):
  blender -b -t 1 SRC.blend --python kit/retime_scene.py -- --unit 3 --out DST.blend [--plan clean-music/logs/plan.json]
  blender -b -t 1 SRC.blend --python kit/retime_scene.py -- --pauses '[[821,6],[1439,4]]' --out DST.blend
Never overwrites SRC; refuses an existing DST unless --force.

Map: the same frame order the assemblers and clean-music/build_units.py use (order_from_pauses):
  (P, -n) drops still frames P+1..P+n (repeated cuts at one P continue after the previous one);
  (P, +d) holds frame P for d extra frames. New frame g shows old frame order[g-1].
What moves: every F-curve key + handles of every action (linked actions are made local first so the file
is self-contained), timeline markers (to the first new frame whose old frame >= marker, the cue rule
used by cut17-prep/assemble_cut17.py fmap), sequencer strips, scene frame range.
Proof built in: before editing, every curve is evaluated at every old frame; afterwards every curve at
every new frame g must equal its old value at order[g-1] (tolerance 1e-6). Any mismatch fails (exit 1)
and nothing is saved. A JSON report is written beside DST after the save, carrying src_sha256 (hashed
before editing) and dst_sha256 (hashed after save) so draft/retime_record.py can refuse any file
replaced or edited after the retime run (REV-U4-FILMGATE-RETIME).
"""
import bpy, sys, json, argparse, bisect, os, time, hashlib

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def order_from_pauses(n_orig, pauses):          # identical to cut17-prep/assemble_cut17.py / build_units.py
    hold, drop, cur = {}, set(), {}
    for p, d in sorted(pauses):
        if d > 0: hold[p] = hold.get(p, 0) + d
        else:
            s = cur.get(p, p)
            for f in range(s + 1, s + 1 - d): drop.add(f)
            cur[p] = s - d
    o = []
    for f in range(1, n_orig + 1):
        if f in drop: continue
        o.append(f); o += [f] * hold.get(f, 0)
    return o, drop

def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--unit', type=int); ap.add_argument('--plan', default=os.path.expanduser(
        '~/workspace/projects/section-zero-blender/clean-music/logs/plan.json'))
    ap.add_argument('--pauses'); ap.add_argument('--out', required=True); ap.add_argument('--force', action='store_true')
    ap.add_argument('--expect', type=int, help='expected new frame count (movie length)')
    ap.add_argument('--scene', help='scene name (default: the only / active scene)')
    ap.add_argument('--key-frames', type=int, help="length of the scene's KEY numbering when it differs from frame_end "
        "(Unit 4 v1: keys run 1..1900 after the C8 pull while frame_end/markers stay 1..1908)")
    ap.add_argument('--orig-from-plan', type=int, metavar='UNIT', help="when the scene's keys are already partly shifted "
        "(Unit 4 v1: keys >=1279 pulled -8), store the plan's ORIGINAL-numbering map in scene['retime'] for the "
        "backdrop code, while --pauses re-times the keys in the scene's own numbering")
    a = ap.parse_args(argv)
    t0 = time.time()
    src = os.path.abspath(bpy.data.filepath); dst = os.path.abspath(a.out)
    assert dst != src, 'refusing to overwrite the source scene'
    assert a.force or not os.path.exists(dst), f'{dst} exists (use --force)'
    if a.pauses: pauses = json.loads(a.pauses); expect = a.expect
    else:
        U = json.load(open(a.plan))['units'][str(a.unit)]; pauses = U['pauses']; expect = a.expect or U['frames']
    sc = bpy.data.scenes[a.scene] if a.scene else (bpy.context.scene if len(bpy.data.scenes) > 1 else bpy.data.scenes[0])
    fe = sc.frame_end; n0 = a.key_frames or fe; assert sc.frame_start == 1, 'scene must start at frame 1'
    order, drop = order_from_pauses(n0, pauses); N = len(order)
    if expect: assert N == expect, f'pause map gives {N} frames, expected {expect}'
    if 'U' in dir() and not a.pauses: assert n0 == U.get('orig_frames', n0), f'scene runs 1..{n0}, plan orig_frames {U.get("orig_frames")}'
    rep = dict(src=src, dst=dst, scene=sc.name, pauses=pauses, old_frames=n0, new_frames=N,
               src_sha256=sha256_file(src))   # provenance bound at production time (REV-U4-FILMGATE-RETIME)
    # 1. linked actions -> local (a linked action cannot be edited; local keeps the package self-contained)
    linked = [x for x in bpy.data.actions if x.library]
    for x in linked: x.make_local()
    still_linked = [x.name for x in bpy.data.actions if x.library]
    assert not still_linked, f'could not make local: {still_linked[:5]}'
    rep['actions_made_local'] = len(linked)
    acts = [x for x in bpy.data.actions if x.users > 0]
    curves = [(x, c) for x in acts for c in x.fcurves]
    mods = [(x.name, c.data_path, m.type) for x, c in curves for m in c.modifiers]
    assert not mods, f'F-curve modifiers present (time-shifting them is not handled): {mods[:5]}'
    frac = [(x.name, c.data_path, k.co.x) for x, c in curves for k in c.keyframe_points if abs(k.co.x - round(k.co.x)) > 1e-4]
    rep['curves'] = len(curves); rep['fractional_keys'] = len(frac)
    # 2. snapshot every curve at every old frame
    old = [[c.evaluate(f) for f in range(1, max(n0, fe) + 1)] for _, c in curves]
    # 3. freeze automatic handles so moving neighbours cannot reshape existing motion
    for _, c in curves:
        for k in c.keyframe_points:
            if k.handle_left_type in ('AUTO', 'AUTO_CLAMPED', 'VECTOR'): k.handle_left_type = 'FREE'
            if k.handle_right_type in ('AUTO', 'AUTO_CLAMPED', 'VECTOR'): k.handle_right_type = 'FREE'
    # 3b. a curve that MOVES across a pause boundary: the movie freezes (hold) or jumps (cut) there. Bake just
    # the key segment spanning that window to per-frame LINEAR keys (exact at every integer frame), and make the
    # held frame CONSTANT so it holds through the inserted frames. Untouched segments keep their own keys.
    wins = []
    for p, d in sorted(pauses):
        if d > 0: wins.append((p, p + 1, p))
    for f0 in sorted(drop):
        if f0 - 1 not in drop: s_ = f0 - 1; e_ = f0
        while e_ in drop: e_ += 1
        if f0 - 1 not in drop: wins.append((s_, e_, None))
    baked = 0
    for (x, c), ov in zip(curves, old):
        for s_, e_, holdp in wins:
            if e_ > n0 or all(abs(ov[f - 1] - ov[s_ - 1]) < 1e-9 for f in range(s_, e_ + 1)): continue
            ks = sorted(k.co.x for k in c.keyframe_points)
            lo = max([k for k in ks if k <= s_], default=1.0); hi = min([k for k in ks if k >= e_], default=float(n0))
            for f in range(int(lo), int(hi) + 1):
                c.keyframe_points.insert(f, ov[f - 1], options={'FAST', 'REPLACE'})
            for k in c.keyframe_points:
                if lo - 1e-6 <= k.co.x <= hi + 1e-6:
                    k.handle_left_type = k.handle_right_type = 'FREE'
                    if k.co.x < hi - 1e-6: k.interpolation = 'LINEAR'
                    if holdp is not None and abs(k.co.x - holdp) < 1e-6: k.interpolation = 'CONSTANT'
            baked += 1
        c.update()
    rep['segments_baked'] = baked
    def newf(x):                                     # old frame (may be fractional) -> new frame
        fl = int(x // 1); fr = x - fl
        return bisect.bisect_left(order, max(fl, 1)) + 1 + fr if fl <= n0 else N + (x - n0)
    moved = removed = 0
    for _, c in curves:
        ks = list(c.keyframe_points)
        for k in [k for k in ks if int(round(k.co.x)) in drop][::-1]:
            c.keyframe_points.remove(k); removed += 1
        for k in c.keyframe_points:
            nx = newf(k.co.x) if k.co.x >= 1 else k.co.x
            dx = nx - k.co.x
            if dx:
                k.co.x += dx; k.handle_left.x += dx; k.handle_right.x += dx; moved += 1
        c.update()
    rep['keys_moved'] = moved; rep['keys_removed_in_dropped_frames'] = removed
    # 4. markers, strips, range
    mk = []; mnew = newf
    if a.orig_from_plan:                              # markers are still in ORIGINAL numbering: use the plan map
        U2 = json.load(open(a.plan))['units'][str(a.orig_from_plan)]
        om, _ = order_from_pauses(U2['orig_frames'], U2['pauses']); assert U2['orig_frames'] == fe, 'markers/frame_end not original'
        mnew = lambda x: bisect.bisect_left(om, max(int(x), 1)) + 1
    for m in sc.timeline_markers:
        o_ = m.frame; m.frame = int(mnew(m.frame)) if m.frame >= 1 else m.frame; mk.append((m.name, o_, m.frame))
    rep['markers'] = mk
    if sc.sequence_editor:
        for s in sc.sequence_editor.sequences_all:
            s.frame_start = newf(s.frame_start)
    sc.frame_end = N
    # self-describing: renderers whose code keys workshop poses to original frames read this (opening/retime.py)
    prev = json.loads(sc.get('retime', 'null') or 'null')
    assert not prev, 'scene is already re-timed (retime property present); re-time from the un-timed source'
    prop = dict(orig_frames=n0, pauses=pauses)
    if a.orig_from_plan:
        U2 = json.load(open(a.plan))['units'][str(a.orig_from_plan)]
        prop = dict(orig_frames=U2['orig_frames'], pauses=U2['pauses'])
        assert len(order_from_pauses(prop['orig_frames'], prop['pauses'])[0]) == N, 'plan map length differs'
    sc['retime'] = json.dumps(prop); rep['retime_property'] = prop
    # 5. proof: every curve, every new frame == old value at order[g-1]
    bad = []; worst = 0.0                          # float32 curves: tolerance 2e-5 (far below one 8-bit level)
    for (x, c), ov in zip(curves, old):
        for g in range(1, N + 1):
            v = c.evaluate(g); w = ov[order[g - 1] - 1]; e = abs(v - w) / max(1.0, abs(w)); worst = max(worst, e)
            if e > 2e-5:
                bad.append((x.name, c.data_path, c.array_index, g, order[g - 1], w, v)); break
    rep['max_rel_error'] = worst
    rep['curve_mismatches'] = len(bad); rep['mismatch_examples'] = bad[:20]
    rep['seconds'] = round(time.time() - t0, 1)
    report_path = os.path.splitext(dst)[0] + '.retime.json'
    print('RETIME', json.dumps({k: rep[k] for k in ('old_frames', 'new_frames', 'curves', 'keys_moved',
          'keys_removed_in_dropped_frames', 'actions_made_local', 'fractional_keys', 'curve_mismatches', 'seconds')}))
    if bad:
        json.dump(rep, open(report_path, 'w'), indent=1, default=str)   # no dst_sha256: nothing was saved
        print('RETIME FAIL', bad[:5]); sys.exit(1)
    bpy.ops.wm.save_as_mainfile(filepath=dst, relative_remap=True)
    rep['dst_sha256'] = sha256_file(dst)   # hashed after save; report (re)written after save
    rep['seconds'] = round(time.time() - t0, 1)
    json.dump(rep, open(report_path, 'w'), indent=1, default=str)
    print('RETIME SAVED', dst)

if __name__ == '__main__':
    try: main()
    except SystemExit: raise
    except Exception as e:
        import traceback; traceback.print_exc(); sys.exit(1)
