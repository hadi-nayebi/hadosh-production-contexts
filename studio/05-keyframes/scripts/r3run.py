"""Round 3 key-frame renderer (05-keyframes): the layout world and the round-3 cameras (keys3.py) drawn with the style
bible's kit in Cycles (r3lib: painted light, the act's key with Toon shadows, the bible's one cloud, the bible's people).

Run (one Blender process per frame, so memory never accumulates on the shared CPU):
  MESA_SHADER_CACHE_DISABLE=true python3.13 r3run.py <id> [--res 960] [--spp 16] [--save]
Writes thumbs/KFnn_<mss.s>.png (the round-3 frame, at --res; 960x540 by default, stated in keyframes.md R3) and
measure3/KFnn.json (camera, every text's em at the 1080p frame and its title-safe box, render time).
What each frame shows: frames.py (round 2) for the world state, r3frames.py for the round-3 overrides (rooms, office,
people, cloud, texts).
"""
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
import r3lib as R                       # first: it puts the bible's scripts on the path
sys.path.insert(0, HERE)
import kfw as K, geo as G, world as W, sets as S, frames as F, keys3
import r3frames as RF

ROOT = K.ROOT
LAYOUT_DECK = ('deck_under', 'deck_top', 'deck_face', 'deck_bayface', 'deck_break')


def arg(name, default):
    if name in sys.argv:
        return type(default)(sys.argv[sys.argv.index(name) + 1])
    return default


def tname(t):
    m = int(t // 60); s = t - 60 * m
    return '%d%03d' % (m, int(round(s * 10)))


def probe(cam):
    """debug: name the object under a grid of image points"""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    tr, br, bl, tl = [cam.matrix_world @ p for p in cam.data.view_frame(scene=sc)]
    o = cam.matrix_world.translation
    for v in (0.95, 0.8, 0.65, 0.5, 0.35, 0.2):
        row = []
        for u in (0.1, 0.3, 0.5, 0.7, 0.9):
            q = bl.lerp(br, u).lerp(tl.lerp(tr, u), v)
            hit, loc, n, i, ob, m = sc.ray_cast(dg, o, (q - o).normalized())
            row.append('%s@%d' % (ob.name[:14], (loc - o).length) if hit else '-')
        print('PROBE v=%.2f' % v, ' | '.join(row), flush=True)


def main():
    fid = int(sys.argv[1])
    res_x = arg('--res', 960)
    spp = arg('--spp', 16)
    k = keys3.BY_ID[fid]
    act = R.act_for(k['t'])
    t0 = time.time()
    sc, look = R.setup(act, res=(res_x, res_x * 9 // 16), spp=spp, **RF.setup_kw(fid))
    if act <= 3:
        G.set_hero()                                    # Revision 8.4: one hero cloud in Acts 1-3 (keyframes.md R3-C1)
    W.build_all()
    S.build_all()
    S.CUMULUS_HOOK = RF.cumulus3
    R.timed('layout world', t0)
    f = dict(F.FRAMES[fid - 1])
    F.reset()
    F.resolve(f)
    pos = k['pos']
    f['cam'] = pos
    f['tgt'] = F.aim(pos, k['bearing'], k['pitch'], d=100.0)
    f['lens'] = k['lens']
    clip = f.get('clip', (0.02, 15000.0) if f.get('room') else (0.2, 30000.0) if pos[2] < 60 else (0.5, 60000.0))
    if fid in RF.ROOMS_HER:
        clip = (0.05, 30000.0)
    cam = K.set_camera(f['cam'], f['tgt'], f['lens'], clip=clip)
    # the frame's world state (round 2) unless round 3 replaces the whole frame function
    fn = RF.FN.get(fid, f['fn'])
    fn(f)
    bpy.data.objects['sky'].hide_render = True          # the act's sky is the world background (acts.sky)
    RF.after(fid, f, cam)                               # round-3 sets, people, cloud, texts
    deck_on = not bpy.data.objects['deck_under'].hide_render
    if deck_on and act <= 3:
        for n in LAYOUT_DECK:
            bpy.data.objects[n].hide_render = True
        t1 = time.time()
        R.hero(**RF.hero_kw(fid))
        R.timed('hero cloud', t1)
    elif deck_on and RF.bible_deck(fid):
        for n in LAYOUT_DECK:
            bpy.data.objects[n].hide_render = True
        t1 = time.time()
        R.deck(cam, **RF.deck_kw(fid, f))
        R.timed('deck', t1)
    elif deck_on:
        RF.paint_layout_deck()
    K.apply_haze(f['cam'], K.lin(f['haze'][0]), f['haze'][1])     # flat-emission meshes (words, threads) keep the layout's haze
    R.convert()
    bpy.context.view_layer.update()
    out = os.path.join(ROOT, 'thumbs', 'KF%02d_%s.png' % (fid, tname(k['t'])))
    sc.render.filepath = out
    if '--probe' in sys.argv:
        probe(cam); return
    t2 = time.time()
    bpy.ops.render.render(write_still=True)
    rt = time.time() - t2
    R.timed('render', t2)
    info = K.cam_info(f['cam'], f['tgt'], f['lens'])
    texts = []
    for n in S.TXT:
        ob = bpy.data.objects.get(n)
        if ob is None or ob.hide_render:
            continue
        bb = K.bbox_px(ob)
        texts.append(dict(name=n, em_px=round(K.em_px(ob), 1), bbox=[round(v) for v in bb], safe=K.title_safe(bb),
                          must=bool(ob.get('must'))))
    info.update(t=k['t'], line=k['line'], file=os.path.basename(out), res=[res_x, res_x * 9 // 16], spp=spp,
                render_s=round(rt, 1), total_s=round(time.time() - t0, 1), act=act,
                texts=[t for t in texts if t['must'] or not t['name'].startswith('w_')])
    os.makedirs(os.path.join(ROOT, 'measure3'), exist_ok=True)
    json.dump(info, open(os.path.join(ROOT, 'measure3', 'KF%02d.json' % fid), 'w'), indent=1)
    print('KF%02d done %.1f s  %s' % (fid, time.time() - t0, [(t['name'], t['em_px'], t['safe']) for t in info['texts'] if t['must']]), flush=True)
    if '--save' in sys.argv:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'bake', 'KF%02d.blend' % fid), compress=True)


main()
