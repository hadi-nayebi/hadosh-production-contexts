"""Animatic v6 working tool: draw film times as the film has them and with no clear-zone darkening (the reference),
then report the zone checks (zonekit) for each text in the frame. Run: python3.13 zone_try.py 2.6 4.0 142 [--out DIR]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'boards')))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')


def main():
    args = sys.argv[1:]
    out = '/tmp/zone'
    if '--out' in args:
        i = args.index('--out'); out = args[i+1]; del args[i:i+2]
    noref = '--noref' in args
    args = [a for a in args if a != '--noref']
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import moving_boards as M, timeline as TL, zonekit as Z, world as Wd
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    res = []
    for a in args:
        t = float(a)
        pa = os.path.join(out, f'z_{t:07.2f}.jpg'); pb = os.path.join(out, f'zref_{t:07.2f}.jpg')
        TL.ZONE_DISC = False; TL.RAIN_CULL = False
        cv = M.render_frame(t, pa)
        ms = [m for m in cv.measures if m['name'] in ('hero line', 'hamburger at rest', 'river', 'message')]
        if ms:      # the patch check runs round the text's whole box (the hero line's clear box, or every measure's union)
            hb = TL.hero_box(cv.cam, t) if t < 10 else TL.river_box(cv.cam, t)
            ub = [min(m_['box'][0] for m_ in ms), min(m_['box'][1] for m_ in ms), max(m_['box'][2] for m_ in ms), max(m_['box'][3] for m_ in ms)]
            if hb is not None:          # the clear box is the glyph box plus one em: take the em back off
                e_ = ms[0]['em']
                ub = [min(ub[0], hb[0]+e_), min(ub[1], hb[1]+e_), max(ub[2], hb[2]-e_), max(ub[3], hb[3]-e_)]
        if not noref:
            TL.ZONE_DISC = True; TL.RAIN_CULL = True
            M.render_frame(t, pb)
        A = Image.open(pa)
        for m in ms:
            r = Z.ring(A, m['box'])
            row = dict(t=t, name=m['name'], em=m['em'], box=[round(v, 1) for v in m['box']], ring=round(r[0], 2) if r else None, ring_p95=round(r[1], 4) if r else None,
                       core=round(r[2], 3) if r else None)
            if not noref:
                row['now'] = Z.patch_free(A, ub, m['em'], rain_check=t > 139)
                row['v5_zone'] = Z.patch_free(Image.open(pb), ub, m['em'], rain_check=t > 139)
            res.append(row)
            print(json.dumps(row), flush=True)
    json.dump(res, open(os.path.join(out, 'zone.json'), 'w'), indent=0)


if __name__ == '__main__':
    main()
