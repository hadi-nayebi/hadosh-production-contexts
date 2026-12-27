"""U4-RIG-FILLS (hub part): one common hub for Unit 4, port of unit3-build/hub_height.py (U3-HUB-HEIGHT-2, reviewed).
Plain Python, read-only on the accepted v3 dump (unit4-build/dump/); writes unit4-build/spec-hub-fill.json only.

Rule (section_zero_standards; same as Unit 3): hub_z = tray floor z (world, under the arrows) + the largest REST head
base radius among every arrow lying in the grid plane WHILE THAT PLANE RESTS ON THE TRAY, where the rest head is
arrow_seat.expected_head(shaft_d, length, overlap) -- the same function the builder (plan_arrow) and the gate use.

What Unit 4's dump shows (measured below, never copied from notes):
  * tray `B008 | Tray • fluted stoneware` world z 0.001 every frame, identity basis; inner floor cap n-gon local
    z 0.082 -> floor 0.083 (same tray as Unit 3).
  * every boat arrow's tail (Vector | <boat> origin) is at hub XY (0.1, -0.58) on every drawn frame (13 boats,
    cutter from f566).
  * the XY plane the arrows lie in is `B037 | Suspended XY`: it rests at z 0.12 from f1, then LIFTS (v3 f129-200 to
    z 1.384) so the Z axis can measure heights; boat arrows tilt out of it later (speedboat ~f207 ... trireme f585).
    While it rests on the tray, the 12 Unit 3 boats lie in it with shaft_d 0.018 -> standard rest head r 0.0612.
    The cutter (shaft_d 0.0293) first appears at f566 in the LIFTED plane (z 1.384): no floor under it, so it
    cannot sink and does not count toward the seat (counted, it would force the hub to 0.1826 and float every
    boat head 0.04 above the tray floor). Membership is decided from the dump (plane rest frames x arrow drawn
    in-plane frames), not by name.
  * hub = 0.083 + 0.0612 = 0.1442: the SAME hub as Unit 3 GEN (unit3-build/spec-hub-fill.json), so the arrow tails
    do not jump at the Unit 3 -> Unit 4 join. v3's 0.124 / 0.12 tail heights are the pre-rebuild values.
  * Z axis (`B036 | Speed axis`, story introduces it at B036, drawn from f58): a vertical arrow on the hub XY,
    v3 base z 0.102 (Spindle | inlay rod d 0.018, centred z 1.292 +/- 1.19), v3 head (non-standard, base d 0.172,
    len 0.216) tip z 2.58. Coordinator decision (Dec 26 14:05): the Z axis is
    this v3 story asset as it stands (u4_props.blend), kit grid z_axis false, no kit Z arrow. The fill only records
    it (on hub XY, vertical, v3 geometry); it is not in the grid plane, so it never sets the hub height.
  * history axis: in Unit 4 it is part of the tray grid (Major axis meshes, flat), not 3D rods -> no history_axis
    rows (Unit 3 had B023 rods).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DUMP = os.path.join(HERE, 'dump')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'origin-grid', 'stability'))
import arrow_seat as S  # noqa: E402

TRAY = 'B008 | Tray \u2022 fluted stoneware'
PLANE = 'B037 | Suspended XY'
ZAXIS = 'B036 | Speed axis'
HUB_XY_TOL = 1e-4
N_FRAMES, N_OBJ = 1962, 1516
REQUIRED_BLEND_SHA = 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901'
U3_HUB_FILL = os.path.join(ROOT, 'unit3-build', 'spec-hub-fill.json')


def g9_limits():
    import motion_audit as MA
    hu, hp = MA.FLIM['hub_u'], MA.FLIM['hub_px']
    if hu != 1e-4 or hp != 1.0:
        raise ValueError('G9 tolerance changed in motion_audit.FLIM (hub_u %r, hub_px %r)' % (hu, hp))
    return hu, hp


def hub_height(floor_z, entries):
    rs = [S.expected_head(e['shaft_d'], e.get('length'), e.get('overlap'), e['id'])[1] / 2.0 for e in entries]
    return floor_z + max(rs)


def clearance_for(entry, hub_z, floor_z):
    r = S.expected_head(entry['shaft_d'], entry.get('length'), entry.get('overlap'), entry['id'])[1] / 2.0
    c = hub_z - floor_z - r
    if c < -S.TOL_SEAT:
        raise ValueError('%s: rest head r %.4f exceeds hub %.4f - floor %.4f (head would sink)' % (entry['id'], r, hub_z, floor_z))
    return max(0.0, c)


def check_seats(entries, hub_z, floor_z):
    """Each hub arrow planned by the builder's own planner must ride at hub_z and never sink below the floor."""
    bad = []
    if not entries:
        return ['seats: no hub arrows (empty evidence)']
    for e in entries:
        try:
            p = S.plan_arrow(e)
        except ValueError as ex:
            bad.append('seats: %s' % ex); continue
        if abs(p['axis_z'] - hub_z) > S.TOL_SEAT or abs(p['rod_z'] - hub_z) > S.TOL_SEAT:
            bad.append('seats: %s axis z %.5f != hub %.5f' % (p['id'], p['axis_z'], hub_z))
        if floor_z - (p['axis_z'] - p['head_base_d'] / 2.0) > S.TOL_SEAT:
            bad.append('seats: %s head sinks below the tray floor' % p['id'])
    return bad


_M = None


def measure(dump=DUMP):
    """All inputs from the accepted v3 dump (vectorised over 1,962 frames). Cached."""
    global _M
    if _M is not None and dump == DUMP:
        return _M
    import numpy as np
    v = json.load(open(os.path.join(dump, 'v3.json')))
    if v.get('sha256_before') != REQUIRED_BLEND_SHA or v.get('sha256_after') != REQUIRED_BLEND_SHA:
        raise ValueError('dump is not of the accepted v3 blend')
    if v.get('n_frames') != N_FRAMES or len(v['keys']) != N_OBJ:
        raise ValueError('dump shape %r/%r != accepted v3 %d/%d' % (v.get('n_frames'), len(v['keys']), N_FRAMES, N_OBJ))
    ix = {k: i for i, k in enumerate(v['keys'])}
    mw = np.memmap(os.path.join(dump, 'v3.mw.f32'), dtype='<f4', mode='r', shape=(N_FRAMES, N_OBJ, 12))
    pres = np.memmap(os.path.join(dump, 'v3.pres.u8'), dtype='u1', mode='r', shape=(N_FRAMES, N_OBJ))
    g = json.load(open(os.path.join(dump, 'geom-v3.json')))
    d = json.load(open(os.path.join(dump, 'dump-v3.json')))
    ch = {}
    for o in d['objects']:
        ch.setdefault(o['parent'], []).append(o['name'])

    def col(n):
        return np.asarray(mw[:, ix[n], :], float).reshape(N_FRAMES, 3, 4)

    def vis(n, M):
        return (np.asarray(pres[:, ix[n]]) > 0) & (np.linalg.norm(M[:, :, :3], axis=1).max(axis=1) > 1e-3)

    def runs(mask):
        fr = np.nonzero(mask)[0] + 1
        out = []
        for f in fr:
            if out and f == out[-1][1] + 1:
                out[-1][1] = int(f)
            else:
                out.append([int(f), int(f)])
        return out

    T = col(TRAY)
    tz = sorted(set(np.round(T[:, 2, 3], 6).tolist()))
    if len(tz) != 1 or not np.allclose(T[:, :, :3], np.eye(3), atol=1e-6):
        raise ValueError('tray moves/rotates/scales (z set %r)' % tz)
    surf = g['surfaces'][TRAY]
    V = np.array(surf['verts'])
    floor_caps = [p for p in surf['polys'] if len(p) != 4 and V[p, 2].min() > 0.01]
    if len(floor_caps) != 1 or np.ptp(V[floor_caps[0], 2]) > 1e-6:
        raise ValueError('tray inner floor cap not found / not flat (%d candidates)' % len(floor_caps))
    fc = floor_caps[0]
    floor_local = float(V[fc, 2][0])
    cap_half = (float(np.abs(V[fc, 0]).max()), float(np.abs(V[fc, 1]).max()))
    floor_z = float(T[0, 2, 3]) + floor_local
    tray_xy = (float(T[0, 0, 3]), float(T[0, 1, 3]))

    # the XY plane the arrows lie in, and when it rests on the tray
    Pl = col(PLANE)
    if not np.allclose(Pl[:, :, :3], np.eye(3), atol=1e-6):
        raise ValueError('%s rotates/scales: not a flat XY plane' % PLANE)
    pz = Pl[:, 2, 3]
    rest_z = float(pz[0])
    rest = np.abs(pz - rest_z) < 1e-6
    rest_runs = runs(rest)
    lifted_z = float(pz[-1])
    moving = np.zeros(N_FRAMES, bool); moving[1:] = np.abs(np.diff(pz)) > 1e-7
    lift = runs(moving)           # frames whose plane z differs from the previous frame's
    off_rest = runs(~rest)
    plane_xy = [float(Pl[0, 0, 3]), float(Pl[0, 1, 3])]

    boats = sorted(k.split('| ', 1)[1] for k in ix if k.startswith('Shaft | '))
    arrows = {}
    for b in boats:
        sh, vec = 'Shaft | ' + b, 'Vector | ' + b
        ah = [c for c in ch.get('Head | ' + b, []) if c.startswith('Arrowhead')]
        if len(ah) != 1:
            raise ValueError('%s: expected one Arrowhead under Head | %s, got %r' % (b, b, ah))
        ah = ah[0]
        Sc, Hc, Vc = col(sh), col(ah), col(vec)
        m = vis(sh, Sc) & vis(ah, Hc)
        mb, hb = g['meshes'][sh]['evaluated'], g['meshes'][ah]['evaluated']
        tail = Vc[:, :, 3]
        tip = Hc[:, :, 3] + Hc[:, :, 2] * hb['bbox_max'][2]
        dv = tip - tail
        L = np.linalg.norm(dv, axis=1)
        sd = 2 * mb['bbox_max'][0] * np.linalg.norm(Sc[:, :, 0], axis=1)
        inplane = m & (np.abs(dv[:, 2]) < 1e-4) & (np.abs(tail[:, 2] - pz) < 0.01) & (L > 1e-3)
        on_tray = inplane & rest
        tx = tail[m][:, :2]
        arrows[b] = dict(shaft=sh, arrowhead=ah, vector=vec, drawn=runs(m), in_plane=runs(inplane),
                         in_plane_on_tray=runs(on_tray), n_on_tray=int(on_tray.sum()),
                         tail_xy=[float(np.median(tx[:, 0])), float(np.median(tx[:, 1]))],
                         tail_xy_spread=float(np.linalg.norm(tx - np.median(tx, axis=0), axis=1).max()),
                         tail_minus_plane_z=sorted(set(np.round(tail[inplane, 2] - pz[inplane], 5).tolist())),
                         shaft_d_on_tray=sorted(set(np.round(sd[on_tray], 6).tolist())),
                         shaft_d_in_plane=sorted(set(np.round(sd[inplane], 6).tolist())),
                         settled_length=float(L[inplane].max()) if inplane.any() else None,
                         v3_tail_z_first=float(tail[np.argmax(m), 2]))
    # Z axis: vertical arrow on the hub XY
    Zc = col(ZAXIS)
    rod = [c for c in ch[ZAXIS] if c.startswith('Spindle')]
    zh = [c for c in ch[ZAXIS] if c.startswith('Arrowhead')]
    if len(rod) != 1 or len(zh) != 1:
        raise ValueError('Z axis: expected one Spindle and one Arrowhead under %s, got %r %r' % (ZAXIS, rod, zh))
    Rc, Zh = col(rod[0]), col(zh[0])
    zm = vis(ZAXIS, Zc) & vis(rod[0], Rc)
    full = zm & (np.abs(np.linalg.norm(Zc[:, :, 2], axis=1) - 1) < 1e-6) & (np.abs(np.linalg.norm(Rc[:, :, 0], axis=1) - 1) < 1e-6)
    hm = vis(zh[0], Zh) & full & (np.abs(np.linalg.norm(Zh[:, :, 0], axis=1) - 1) < 1e-6)
    rb, hb = g['meshes'][rod[0]]['evaluated'], g['meshes'][zh[0]]['evaluated']
    fz = np.nonzero(hm)[0]
    if not len(fz):
        raise ValueError('Z axis never drawn at full size')
    f = fz[0]
    zdir = Zc[f, :, 2] / np.linalg.norm(Zc[f, :, 2])
    zaxis = dict(object=ZAXIS, rod=rod[0], arrowhead=zh[0], drawn=runs(zm), full_size=runs(full),
                 head_drawn_full=runs(hm), first_drawn=int(np.argmax(zm)) + 1,
                 base_world=[float(x) for x in np.round(Zc[f, :, 3], 6)],
                 dir_world=[float(x) for x in np.round(zdir, 6)],
                 xy_off_hub=None,
                 rod_d=float(2 * rb['bbox_max'][0]),
                 rod_world_z=[float(Rc[f, 2, 3] + rb['bbox_min'][2]), float(Rc[f, 2, 3] + rb['bbox_max'][2])],
                 v3_head=[float(hb['bbox_max'][2] - hb['bbox_min'][2]), float(2 * hb['bbox_max'][0])],
                 tip_world_z=float(Zh[f, 2, 3] + hb['bbox_max'][2]),
                 frame_measured=int(f + 1))
    gname = 'Grid \u2022 size and history'
    G = col(gname)
    gm = vis(gname, G)
    _M = dict(floor_z=floor_z, floor_local=floor_local, tray_world_z=tz[0], tray_xy=tray_xy, floor_cap_half=cap_half,
              plane=dict(object=PLANE, xy=plane_xy, rest_z=rest_z, rest_frames=rest_runs, lift_frames=lift, off_rest_frames=off_rest,
                         lifted_z=lifted_z, lift_delta=lifted_z - rest_z),
              tray_grid=dict(object=gname, drawn=runs(gm), z=sorted(set(np.round(G[gm, 2, 3], 6).tolist()))),
              arrows=arrows, zaxis=zaxis)
    return _M


def build_fill(M):
    hu, hp = g9_limits()
    arrows = M['arrows']
    xs = [arrows[b]['tail_xy'] for b in sorted(arrows)]
    hx = sum(p[0] for p in xs) / len(xs); hy = sum(p[1] for p in xs) / len(xs)
    at_hub = sorted(b for b in arrows if math.dist(arrows[b]['tail_xy'], (hx, hy)) <= HUB_XY_TOL
                    and arrows[b]['tail_xy_spread'] <= HUB_XY_TOL)
    if at_hub != sorted(arrows):
        raise ValueError('not every boat tail is at the hub: %r' % sorted(set(arrows) - set(at_hub)))
    if math.dist(M['plane']['xy'], (hx, hy)) > HUB_XY_TOL:
        raise ValueError('%s origin XY %r is not the hub %r' % (PLANE, M['plane']['xy'], (hx, hy)))
    hx, hy = round(hx, 6), round(hy, 6)
    floor = round(M['floor_z'], 6)
    on_tray = sorted(b for b in arrows if arrows[b]['n_on_tray'] > 0)
    for b in on_tray:
        if len(arrows[b]['shaft_d_on_tray']) != 1:
            raise ValueError('%s shaft_d changes while on the tray: %r' % (b, arrows[b]['shaft_d_on_tray']))
    entries = [dict(id='Arrow | ' + b, shaft_d=arrows[b]['shaft_d_on_tray'][0], length=round(arrows[b]['settled_length'], 6),
                    surface_z=floor, head='standard', sizing='world', overlap=None) for b in on_tray]
    hub_z = round(hub_height(floor, entries), 6)
    bad = check_seats([dict(e, clearance=clearance_for(e, hub_z, floor)) for e in entries], hub_z, floor)
    if bad:
        raise ValueError('; '.join(bad))
    lifted_only = sorted(set(arrows) - set(on_tray))
    rows = []
    for e, b in zip(entries, on_tray):
        hl, hb = S.expected_head(e['shaft_d'], e['length'], None, e['id'])
        a = arrows[b]
        rows.append(dict(arrow=b, spec_row='arrows.json map_arrows.items[id ~ %s]' % b, shaft=a['shaft'],
                         tail=[hx, hy, hub_z], axis_z=hub_z, rod_z=hub_z, surface_z=floor, shaft_d=e['shaft_d'],
                         clearance_if_unshrunk=round(clearance_for(e, hub_z, floor), 6),
                         rest_head_unshrunk=[round(hl, 6), round(hb, 6)],
                         v3=dict(tail_z_first=a['v3_tail_z_first'], in_plane=a['in_plane'],
                                 in_plane_on_tray=a['in_plane_on_tray'], shaft_d_in_plane=a['shaft_d_in_plane']),
                         source='dump/v3.mw.f32 + v3.pres.u8 (%s, %s, %s every drawn frame), geom-v3.json'
                                % (a['vector'], a['shaft'], a['arrowhead'])))
    lifted_rows = []
    for b in lifted_only:
        a = arrows[b]
        e = dict(id='Arrow | ' + b, shaft_d=max(a['shaft_d_in_plane']) if a['shaft_d_in_plane'] else None,
                 length=round(a['settled_length'], 6) if a['settled_length'] else None)
        r_if = None if e['shaft_d'] is None else S.expected_head(e['shaft_d'], e['length'], None, e['id'])[1] / 2
        sdl = a['shaft_d_in_plane']
        lifted_rows.append(dict(arrow=b, drawn=a['drawn'], in_plane=a['in_plane'],
                                shaft_d_in_plane_min_max=[min(sdl), max(sdl)] if sdl else None,
                                not_in_hub_max='never in the plane while it rests on the tray (no floor under it)',
                                hub_z_if_counted=None if r_if is None else round(floor + r_if, 6),
                                kit_built=True,
                                proposed_rest=dict(tail=[hx, hy, hub_z], axis_z=hub_z, rod_z=hub_z, surface_z=floor,
                                                   shaft_d=0.018, length=e['length'],
                                                   clearance=round(clearance_for(dict(e, shaft_d=0.018), hub_z, floor), 6),
                                                   reason='kit-built like the other 12 (coordinator Dec 26 14:05): '
                                                          'built at the rest hub with the same rest shaft_d 0.018 as '
                                                          'every boat arrow; v3 grows its thickness from 0 to %.4f '
                                                          'while drawn in the lifted plane, which is draw-on '
                                                          'animation, not rest size. With its v3 settled thickness '
                                                          'as rest size its head (r %.4f) would sink below the '
                                                          'floor at the rest hub and arrow_layer would refuse it. '
                                                          'GEN-INPUTS decision; flagged.' % (max(sdl), r_if))))
    Z = M['zaxis']
    Z['xy_off_hub'] = round(math.dist(Z['base_world'][:2], (hx, hy)), 6)
    if Z['xy_off_hub'] > HUB_XY_TOL or max(abs(Z['dir_world'][0]), abs(Z['dir_world'][1])) > 1e-6:
        raise ValueError('Z axis not vertical on the hub XY: %r' % Z)
    pl = M['plane']
    u3 = json.load(open(U3_HUB_FILL))['hub']['point'] if os.path.exists(U3_HUB_FILL) else None
    out = {
        'job': 'U4-RIG-FILLS', 'dump': 'unit4-build/dump (v3, Picture-04-Ravi-v3.blend %s)' % REQUIRED_BLEND_SHA,
        'status': 'code-done; fill for the Unit 4 spec merge to copy (this job never edits spec/)',
        'hub': {'name': 'Hub | tray', 'point': [hx, hy, hub_z], 'hub_z': hub_z,
                'rule': 'tray floor z + max rest head base radius over every arrow lying in the XY plane while that '
                        'plane rests on the tray (membership from the dump, not by name)',
                'floor_z': floor, 'max_rest_head_r': round(hub_z - floor, 6),
                'arrows_at_hub': at_hub, 'arrows_in_hub_max': on_tray, 'arrows_lifted_only': lifted_only,
                'unit3_hub_point': u3,
                'equals_unit3_hub': bool(u3 is not None and math.dist(u3, [hx, hy, hub_z]) < 1e-9),
                'life': 'rest value; the XY plane lift (below) carries the hub up as animation, never a re-seat'},
        'plane_lift': dict(pl, gen_lifted_hub_z_if_delta_kept=round(hub_z + pl['lift_delta'], 6),
                           note='v3 lifts %s from z %.4f to %.4f over frames %s. GEN keeps the rest hub at %.4f; '
                                'whether the lift keeps the v3 delta (%.4f -> lifted hub %.4f) or the v3 absolute '
                                'height (%.4f) is a GEN-INPUTS decision; the hub point and every tail move together.'
                                % (PLANE, pl['rest_z'], pl['lifted_z'], pl['lift_frames'], hub_z, pl['lift_delta'],
                                   hub_z + pl['lift_delta'], pl['lifted_z'])),
        'tray_grid_v3': M['tray_grid'],
        'rows': {
            'sets.json.tray.top_z': dict(value=floor, source='dump/v3.mw.f32 %s world z %g (all frames, identity) + '
                                         'geom-v3.json inner floor cap local z %g (|x|<=%.3f |y|<=%.3f about %s)'
                                         % (TRAY, M['tray_world_z'], M['floor_local'], M['floor_cap_half'][0],
                                            M['floor_cap_half'][1], list(M['tray_xy']))),
            'sets.json.grid.instance.origin': dict(value=[hx, hy, hub_z], source='= hub point (one hub, G9)'),
            'arrows.json.map_arrows.defaults.seat': dict(value={'surface': 'tray', 'surface_z': floor, 'hub_z': hub_z,
                                                                'clearance': 'per arrow: hub_u4.clearance_for'}),
            'arrows.json.map_arrows.items[*] (12 boat arrows on the tray)': rows,
            'arrows.json.map_arrows.items[*] (lifted-plane arrows, outside the hub max)': lifted_rows,
            'arrows.json.history_axis': dict(value=[], source='Unit 4 history axis is the flat tray-grid Major axis '
                                             '(Major axis.001 under History axis), not 3D rods'),
            'z_axis': dict(object=Z['object'], route='v3 story asset kept as it stands (u4_props.blend); NOT a kit '
                           'arrow and NOT the kit grid spindle (sets grid.instance z_axis false) -- coordinator '
                           'decision Dec 26 14:05', on_hub_xy=True, xy_off_hub=Z['xy_off_hub'],
                           vertical=True, first_drawn=Z['first_drawn'],
                           story='B036 introduces the Z axis (drawn from f%d)' % Z['first_drawn'],
                           v3=dict(base_world=Z['base_world'], rod_d=round(Z['rod_d'], 6), rod_world_z=Z['rod_world_z'],
                                   head=Z['v3_head'], tip_world_z=round(Z['tip_world_z'], 6), drawn=Z['drawn'],
                                   full_size=Z['full_size'], head_drawn_full=Z['head_drawn_full']),
                           hub_role='not in the XY plane, so it never sets the hub height; it stands on the hub XY '
                                    'exactly (offset %.1e u). Its v3 base z %.4f sits %.4f below the rest hub %.4f '
                                    '(below the arrow tails, above the tray floor %.3f): reported, not changed here.'
                                    % (Z['xy_off_hub'], Z['base_world'][2], hub_z - Z['base_world'][2], hub_z, floor)),
        },
        'g9': {'hub_u': hu, 'hub_px': hp, 'source': 'origin-grid/stability/motion_audit.py FLIM (unchanged)'},
    }
    return out, entries


def main():
    M = measure()
    out, _ = build_fill(M)
    p = os.path.join(HERE, 'spec-hub-fill.json')
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, p)
    print('hub', out['hub']['point'], 'floor', out['hub']['floor_z'], 'max r', out['hub']['max_rest_head_r'],
          'in max', len(out['hub']['arrows_in_hub_max']), 'lifted-only', out['hub']['arrows_lifted_only'],
          'equals U3 hub', out['hub']['equals_unit3_hub'])
    z = out['rows']['z_axis']
    print('z axis (v3 asset as it stands) on hub xy', z['on_hub_xy'], 'base', z['v3']['base_world'], 'tip z', z['v3']['tip_world_z'])
    print('plane lift', out['plane_lift']['lift_frames'], 'delta', round(out['plane_lift']['lift_delta'], 6))
    return out


if __name__ == '__main__':
    main()
