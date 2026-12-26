"""U3-HUB-HEIGHT-2 (G1, Dec 25 2026): one common hub height for every arrow lying in the tray grid plane,
derived from the accepted Unit 3 v6 dump (unit3-build/dump/, accepted 19:27 EST). Plain Python, read-only on the
dump; writes unit3-build/spec-hub-fill.json only (U3-SPEC-FILL owns spec/).

Round 1 was judged shortcut (REV-U3-HUB-HEIGHT): the rule counted only arrows whose tails sit at the hub point,
leaving the EARLIER/RECENT history axis -- children of the same origin as the boats, lying on the grid's Y line
while the grid is on (f98-4084, one height) -- 0.034 u off the grid plane for its 174 drawn frames. Plane
membership, not tail position, decides who shares the height.

Rule (section_zero_standards line 121 + lesson 17:48; SCREENSHOT-TRACE G1 "Chosen"):
  hub_z = tray floor z (world, under the arrows) + the largest REST head base radius among every arrow in the
  grid plane during the grid's life (12 boat arrows + 2 history rods),
  where the rest head is arrow_seat.expected_head(shaft_d, length, overlap) -- the same function the builder
  (arrow_seat.plan_arrow) and the gate (arrow_pair.check_unit_arrows -> check_arrow) use, so the hub can never be
  computed from a different head than the one built and judged. Every hub arrow: tail = hub point, rod + head
  axis at hub_z. The seat check is an equality (floor + clearance, 1e-4), so each arrow carries
  clearance = hub_z - floor_z - its own rest base radius (>= 0; 0 for the largest heads). The grid master
  instance origin = the same hub point. G9 (motion_audit FLIM hub_u 1e-4 u / hub_px 1 px) is unchanged.

Measured, never copied (see measure() and spec-hub-fill.json 'sources'):
  * tray floor: object `B008 | Tray • fluted stoneware` world z 0.001 on every frame (identity rot/scale) + its
    inner floor cap (n-gon, ring 13, all 40 verts local z 0.082, |x|<=1.975 |y|<=1.315 about the tray origin)
    = world 0.083. 0.086 is NOT the floor: it is the v6 grid z (origin empties 0.084 + grid local 0.002) and a
    bevel ring at |x| 2.005 near the wall, outside every head footprint.
  * hub point XY (0.1, -0.58): all 12 boat shaft tails within 7e-8 u in XY on every drawn frame.
  * boat shaft_d 0.018 (mesh r 0.009 x world scale 1), settled lengths 0.78..1.43 (all > 0.437, so the kit
    35% length cap never binds and every unshrunk rest head is head_dims(0.018) = (0.153, 0.1224), r 0.0612).
  * history rods: v6 mesh d 0.028 (the audit's 0.014 is the radius), start 0.083 u off the hub along +/-Y at
    z 0.107, drawn f451-555 / f573-641, never with a boat arrow. Ravi's decision (Dec 25 20:24, register
    decision_ravi): declared shaft_d 0.018, same as the boat shafts -- same kind of thing (3D arrows in one
    grid plane, same origin), already told apart by the reserved axis colour; 0.028 would force hub 0.1782 and
    float every boat head 0.034 above the floor. Declared as an intended difference vs v6. Hub stays 0.1442.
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
import arrow_seat as S  # noqa: E402  builder planner + expected_head (single source of the head)

TRAY = 'B008 | Tray \u2022 fluted stoneware'
HUB_XY_TOL = 1e-4          # tails must share the hub XY to G9's own unit tolerance to count as "at the hub"
N_FRAMES, N_OBJ = 4084, 1766
REQUIRED_BLEND_SHA = 'a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a'  # Picture-03-Ravi-v6.blend, accepted dump 19:27 (proof/u3-dump-accept-1927.log)
HISTORY_SHAFT_D = 0.018   # Ravi decision Dec 25 20:24: same as boat shafts (v6 mesh measured 0.028; intended diff)
HISTORY_DECISION = ('Ravi 20:24 Dec 25: history rod thickness 0.018 (same as boat shafts). EARLIER/RECENT and '
                    'the boat arrows are the same kind of thing (3D arrows lying in one grid plane, same origin); '
                    'the axis is already told apart by its reserved axis colour, so a thicker rod adds no '
                    'information and would force every boat head to float 0.034 above the tray floor.')


def g9_limits():
    """The ONLY tolerance source: motion_audit FLIM (G9 hub). Refuses a loosened copy by name."""
    import motion_audit as MA
    hu, hp = MA.FLIM['hub_u'], MA.FLIM['hub_px']
    if hu != 1e-4 or hp != 1.0:
        raise ValueError('G9 tolerance changed in motion_audit.FLIM (hub_u %r, hub_px %r): never loosen the hub check' % (hu, hp))
    return hu, hp


def check_one_hub(grid_origin, tails, tol=None):
    """Strict one-hub check, G9 geometry in 3D: every assigned tail == grid origin within FLIM hub_u.
    tol may only be None or exactly FLIM hub_u (a loosened tolerance is refused by name, never applied)."""
    hu, _ = g9_limits()
    if tol is not None and tol != hu:
        return ['one-hub: tolerance %r refused; G9 tolerance is motion_audit FLIM hub_u %r (never loosened)' % (tol, hu)]
    bad = []
    try:
        o = [float(c) for c in grid_origin]
        if len(o) != 3 or not all(math.isfinite(c) for c in o):
            raise ValueError
    except (TypeError, ValueError):
        return ['one-hub: grid origin malformed (%r)' % (grid_origin,)]
    if not isinstance(tails, dict) or not tails:
        return ['one-hub: no assigned tails (empty evidence)']
    for k, t in sorted(tails.items()):
        try:
            p = [float(c) for c in t]
            if len(p) != 3 or not all(math.isfinite(c) for c in p):
                raise ValueError
        except (TypeError, ValueError):
            bad.append('one-hub: tail %s malformed (%r)' % (k, t)); continue
        d = math.dist(o, p)
        if d > hu:
            bad.append('one-hub: %s tail %.4f u off the grid origin (dz %.4f; limit %g)' % (k, d, p[2] - o[2], hu))
    return bad


def check_seats(entries, hub_z, floor_z):
    """Each hub arrow planned by the builder's own planner (arrow_seat.plan_arrow) must ride at hub_z exactly
    (rod_z == axis_z == hub_z within the seat tolerance) and its cone's lowest point must be >= floor_z."""
    bad = []
    if not entries:
        return ['seats: no hub arrows (empty evidence)']
    for e in entries:
        try:
            p = S.plan_arrow(e)
        except ValueError as ex:
            bad.append('seats: %s' % ex); continue
        if abs(p['axis_z'] - hub_z) > S.TOL_SEAT or abs(p['rod_z'] - hub_z) > S.TOL_SEAT:
            bad.append('seats: %s axis z %.5f != hub %.5f (tails at two heights at one hub)' % (p['id'], p['axis_z'], hub_z))
        low = p['axis_z'] - p['head_base_d'] / 2.0
        if floor_z - low > S.TOL_SEAT:
            bad.append('seats: %s head sinks %.4f u below the tray floor' % (p['id'], floor_z - low))
    return bad


def hub_height(floor_z, entries):
    """floor + max rest base radius over every arrow in the grid plane (expected_head of each spec entry)."""
    rs = [S.expected_head(e['shaft_d'], e.get('length'), e.get('overlap'), e['id'])[1] / 2.0 for e in entries]
    return floor_z + max(rs)


def clearance_for(entry, hub_z, floor_z):
    """Seat clearance that puts this arrow's axis on the common hub: hub - floor - own rest base radius."""
    r = S.expected_head(entry['shaft_d'], entry.get('length'), entry.get('overlap'), entry['id'])[1] / 2.0
    c = hub_z - floor_z - r
    if c < -S.TOL_SEAT:
        raise ValueError('%s: rest head r %.4f exceeds hub %.4f - floor %.4f (head would sink)' % (entry['id'], r, hub_z, floor_z))
    return max(0.0, c)


def _sha(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def measure(dump=DUMP):
    """All inputs from the accepted v6 dump (numpy, vectorised over 4,084 frames)."""
    import numpy as np
    v = json.load(open(os.path.join(dump, 'v6.json')))
    if v.get('sha256_before') != REQUIRED_BLEND_SHA or v.get('sha256_after') != REQUIRED_BLEND_SHA:
        raise ValueError('dump is not of the accepted v6 blend (sha_before %r / after %r)' % (v.get('sha256_before'), v.get('sha256_after')))
    if v.get('n_frames') != N_FRAMES or len(v['keys']) != N_OBJ:
        raise ValueError('dump shape %r/%r != accepted v6 %d/%d' % (v.get('n_frames'), len(v['keys']), N_FRAMES, N_OBJ))
    ix = {k: i for i, k in enumerate(v['keys'])}
    mw = np.memmap(os.path.join(dump, 'v6.mw.f32'), dtype='<f4', mode='r', shape=(N_FRAMES, N_OBJ, 12))
    pres = np.memmap(os.path.join(dump, 'v6.pres.u8'), dtype='u1', mode='r', shape=(N_FRAMES, N_OBJ))
    g = json.load(open(os.path.join(dump, 'geom-v6.json')))
    d = json.load(open(os.path.join(dump, 'dump-v6.json')))
    ch = {}
    for o in d['objects']:
        ch.setdefault(o['parent'], []).append(o['name'])

    def col(n):
        return np.asarray(mw[:, ix[n], :], float).reshape(N_FRAMES, 3, 4)

    def vis(n, M):
        return (np.asarray(pres[:, ix[n]]) > 0) & (np.linalg.norm(M[:, :, :3], axis=1).max(axis=1) > 1e-3)

    T = col(TRAY)
    tz = sorted(set(np.round(T[:, 2, 3], 6).tolist()))
    if len(tz) != 1 or not np.allclose(T[:, :, :3], np.eye(3), atol=1e-6):
        raise ValueError('tray moves/rotates/scales in v6 (z set %r): a fixed floor cannot be read' % tz)
    surf = g['surfaces'][TRAY]
    V = np.array(surf['verts'])
    caps = [p for p in surf['polys'] if len(p) != 4]
    floor_caps = [p for p in caps if V[p, 2].min() > 0.01]          # the top (inner floor) n-gon, not the base at z 0
    if len(floor_caps) != 1 or np.ptp(V[floor_caps[0], 2]) > 1e-6:
        raise ValueError('tray inner floor cap not found / not flat (%d candidates)' % len(floor_caps))
    fc = floor_caps[0]
    floor_local = float(V[fc, 2][0])
    cap_half = (float(np.abs(V[fc, 0]).max()), float(np.abs(V[fc, 1]).max()))
    floor_z = float(T[0, 2, 3]) + floor_local
    tray_xy = (float(T[0, 0, 3]), float(T[0, 1, 3]))

    boats = sorted(k.split('| ', 1)[1] for k in ix if k.startswith('Shaft | '))
    arrows = {}
    for b in boats:
        sh, hd = 'Shaft | ' + b, 'Head | ' + b
        ah = [c for c in ch.get(hd, []) if c.startswith('Arrowhead')]
        if len(ah) != 1:
            raise ValueError('%s: expected one Arrowhead under %s, got %r' % (b, hd, ah))
        ah = ah[0]
        Sc, Hc = col(sh), col(ah)
        m = vis(sh, Sc) & vis(ah, Hc)
        mb, hb = g['meshes'][sh]['evaluated'], g['meshes'][ah]['evaluated']
        Sv, Hv = Sc[m], Hc[m]
        e0 = Sv[:, :, 3] + Sv[:, :, 2] * mb['bbox_min'][2]
        e1 = Sv[:, :, 3] + Sv[:, :, 2] * mb['bbox_max'][2]
        tip = Hv[:, :, 3] + Hv[:, :, 2] * hb['bbox_max'][2]
        far1 = np.linalg.norm(e1 - tip, axis=1) > np.linalg.norm(e0 - tip, axis=1)
        tail = np.where(far1[:, None], e1, e0)
        sd = 2 * mb['bbox_max'][0] * np.linalg.norm(Sv[:, :, 0], axis=1)
        hr = hb['bbox_max'][0] * np.linalg.norm(Hv[:, :, 0], axis=1)
        L = np.linalg.norm(tip - tail, axis=1)
        full = hr >= 0.999 * hr.max()
        fr = np.nonzero(m)[0] + 1
        arrows[b] = dict(shaft='Shaft | ' + b, arrowhead=ah, frames=[int(fr[0]), int(fr[-1])],
                         tail_xy=[float(np.median(tail[:, 0])), float(np.median(tail[:, 1]))],
                         tail_xy_spread=float(np.linalg.norm(tail[:, :2] - np.median(tail[:, :2], axis=0), axis=1).max()),
                         tail_z_v6=sorted(set(np.round(tail[:, 2], 5).tolist())),
                         shaft_d=float(sd.max()), settled_length=float(L[full].max()),
                         v6_head_r=float(hr.max()), v6_head_len=float(hb['bbox_max'][2] - hb['bbox_min'][2]),
                         v6_head_shrunk_in_mesh=bool(abs(hb['bbox_max'][2] + hb['bbox_min'][2]) > 1e-6),
                         footprint_local_absmax=[float(np.abs(tip[:, 0] - tray_xy[0]).max() + hr.max()),
                                                 float(np.abs(tip[:, 1] - tray_xy[1]).max() + hr.max())])
    gname = 'Grid \u2022 size and history'
    G = col(gname)
    grid_z = sorted(set(np.round(G[:, 2, 3], 6).tolist()))
    grid_frames = {}
    for gn in (gname, 'Grid \u2022 divisions'):
        gm = vis(gn, col(gn)); gfr = np.nonzero(gm)[0] + 1
        grid_frames[gn] = [int(gfr[0]), int(gfr[-1]), int(gm.sum())] if len(gfr) else None
    hist = {}
    for rh, lab in (('B023 | Read history', 'B023 EARLIER'), ('B023 | Read history.001', 'B023 RECENT')):
        Rc = col(rh); m = vis(rh, Rc); fr = np.nonzero(m)[0] + 1
        start = Rc[m][:, :, 3]
        cue = [c for c in ch[rh] if c.startswith('History cue')][0]
        head = [c for c in ch[rh] if c.startswith('Arrowhead')][0]
        cb, hb = g['meshes'][cue]['evaluated'], g['meshes'][head]['evaluated']
        cue_loc = next(o for o in d['objects'] if o['name'] == cue)['loc']
        head_loc = next(o for o in d['objects'] if o['name'] == head)['loc']
        boat_on = np.zeros(N_FRAMES, bool)
        for b in boats:
            boat_on |= vis('Shaft | ' + b, col('Shaft | ' + b))
        hist[lab] = dict(object=rh, parent=next(o for o in d['objects'] if o['name'] == rh)['parent'],
                         frames=[int(fr[0]), int(fr[-1])], n=int(m.sum()),
                         start_world=[float(x) for x in np.round(start[0], 6)],
                         start_constant=bool(np.ptp(start, axis=0).max() < 1e-6),
                         start_off_hub_xy=None, rod_mesh_d=float(2 * cb['bbox_max'][0]),
                         rod_local_span=[float(cue_loc[1] - cb['bbox_max'][2]), float(cue_loc[1] + cb['bbox_max'][2])],
                         v6_head_r=float(hb['bbox_max'][0]), v6_head_len=float(hb['bbox_max'][2] - hb['bbox_min'][2]),
                         tip_local=float(abs(head_loc[1]) + hb['bbox_max'][2]),
                         frames_with_boat_arrows=int((m & boat_on).sum()))
    return dict(floor_z=floor_z, floor_local=floor_local, tray_world_z=tz[0], tray_xy=tray_xy, floor_cap_half=cap_half,
                grid_z_v6=grid_z, grid_frames=grid_frames, arrows=arrows, history=hist)


def build_fill(M):
    hu, hp = g9_limits()
    arrows = M['arrows']
    hub_xy = [arrows[b]['tail_xy'] for b in sorted(arrows)]
    hx = sum(p[0] for p in hub_xy) / len(hub_xy); hy = sum(p[1] for p in hub_xy) / len(hub_xy)
    at_hub = sorted(b for b in arrows if math.dist(arrows[b]['tail_xy'], (hx, hy)) <= HUB_XY_TOL
                    and arrows[b]['tail_xy_spread'] <= HUB_XY_TOL)
    if at_hub != sorted(arrows):
        raise ValueError('not every boat tail is at the hub: %r' % sorted(set(arrows) - set(at_hub)))
    hx, hy = round(hx, 6), round(hy, 6)
    floor = round(M['floor_z'], 6)
    # rest head per arrow from the kit standard; overlap left None here (declared by U3-SPEC-FILL; a static shrink
    # only lowers that arrow's r, so it changes its clearance, never the hub: the hub uses the max)
    entries = [dict(id='Arrow | ' + b, shaft_d=round(arrows[b]['shaft_d'], 6), length=round(arrows[b]['settled_length'], 6),
                    surface_z=floor, head='standard', sizing='world', overlap=None) for b in at_hub]
    # plane membership: the history axis lies in the same grid plane (same origin, grid on f98-4084 at one
    # height), so its rest head counts toward the hub max exactly like a boat arrow's.
    hist_entries = [dict(id=lab, shaft_d=HISTORY_SHAFT_D, length=round(M['history'][lab]['tip_local'], 6),
                         surface_z=floor, head='standard', sizing='world', overlap=None)
                    for lab in sorted(M['history'])]
    hub_z = round(hub_height(floor, entries + hist_entries), 6)
    rows = []
    for e, b in zip(entries, at_hub):
        hl, hb = S.expected_head(e['shaft_d'], e['length'], None, e['id'])
        rows.append(dict(arrow=b, spec_row='arrows.json map_arrows.items[id ~ %s]' % b, shaft=arrows[b]['shaft'],
                         tail=[hx, hy, hub_z], axis_z=hub_z, rod_z=hub_z, surface_z=floor,
                         clearance_if_unshrunk=round(clearance_for(e, hub_z, floor), 6),
                         rest_head_unshrunk=[round(hl, 6), round(hb, 6)],
                         clearance_rule='clearance = hub_z - surface_z - expected_head(shaft_d, length, overlap)[1]/2 '
                                        '(hub_height.clearance_for); a static overlap shrink raises clearance by r*(1-factor)',
                         v6=dict(tail_z=arrows[b]['tail_z_v6'], head_r=round(arrows[b]['v6_head_r'], 6),
                                 head_len=round(arrows[b]['v6_head_len'], 6),
                                 head_r_over_v6_standard=round(arrows[b]['v6_head_r'] / 0.062, 4),
                                 frames=arrows[b]['frames']),
                         source='dump/v6.mw.f32 + v6.pres.u8 (%s, %s every drawn frame), geom-v6.json meshes' % (arrows[b]['shaft'], arrows[b]['arrowhead'])))
    H = M['history']
    hist_rows = {}
    for lab, h in H.items():
        off = math.dist(h['start_world'][:2], (hx, hy))
        h['start_off_hub_xy'] = round(off, 6)
        L = h['tip_local']
        e = next(x for x in hist_entries if x['id'] == lab)
        hl, hb = S.expected_head(e['shaft_d'], L, None, lab)
        v6d = round(h['rod_mesh_d'], 6)
        _, v6hb = S.expected_head(v6d, L, None, lab)
        hist_rows[lab] = dict(starts_at_boat_hub=off <= HUB_XY_TOL, parent=h['parent'],
                              start_world=[h['start_world'][0], h['start_world'][1], hub_z],
                              start_off_hub_xy=round(off, 6), axis_z=hub_z, rod_z=hub_z,
                              frames=h['frames'], frames_with_boat_arrows=h['frames_with_boat_arrows'],
                              shaft_d=HISTORY_SHAFT_D, shaft_d_decision=HISTORY_DECISION,
                              length_start_to_tip=round(L, 6), rest_head=[round(hl, 6), round(hb, 6)],
                              surface_z=floor, clearance=round(clearance_for(e, hub_z, floor), 6),
                              intended_difference_vs_v6='history rod thickness 0.018 declared vs v6 mesh %.6f; '
                              'axis z %.4f (grid plane) vs v6 %.3f; head is the kit standard head, not v6 '
                              '[%.3f, %.3f]' % (h['rod_mesh_d'], hub_z, h['start_world'][2],
                                                h['v6_head_len'], 2 * h['v6_head_r']),
                              v6=dict(start_world=h['start_world'], rod_mesh_d_measured=h['rod_mesh_d'],
                                      head=[round(h['v6_head_len'], 6), round(2 * h['v6_head_r'], 6)],
                                      own_seat_axis_z_if_kept=round(floor + v6hb / 2, 6),
                                      note='keeping v6 thickness 0.028 would set hub 0.1782 and float every '
                                           'boat head 0.034 above the floor; rejected by the decision above'),
                              source='dump/v6.mw.f32 (%s world start every drawn frame), dump-v6.json parent/child '
                                     'locs, geom-v6.json History cue/Arrowhead bbox' % h['object'])
    out = {
        'job': 'U3-HUB-HEIGHT-2', 'gap': 'G1', 'dump': 'unit3-build/dump (accepted 19:27 EST; v6.json sha256_before/after = Picture-03-Ravi-v6.blend %s)' % REQUIRED_BLEND_SHA,
        'status': 'code-done; fill for U3-SPEC-FILL to copy into spec/ (this job never edits spec/)',
        'hub': {'name': 'Hub | tray', 'point': [hx, hy, hub_z], 'hub_z': hub_z,
                'rule': 'tray floor z + max rest head base radius over every arrow in the grid plane during the '
                        'grid life (12 boats + 2 history rods; plane membership, not tail position)',
                'floor_z': floor, 'max_rest_head_r': round(hub_z - floor, 6),
                'arrows_at_hub': at_hub, 'arrows_in_plane': at_hub + sorted(M['history']),
                'grid_frames_drawn_v6': M['grid_frames'],
                'life': 'fixed for the hub life (grid f98-4084); never re-lifted per frame'},
        'rows': {
            'sets.json.tray.top_z': dict(value=floor, source='dump/v6.mw.f32 %s world z %g (all 4084 frames, identity rot/scale) + geom-v6.json surfaces[%s] inner floor cap n-gon local z %g (|x|<=%.3f |y|<=%.3f about tray origin %s)'
                                         % (TRAY, M['tray_world_z'], TRAY, M['floor_local'], M['floor_cap_half'][0], M['floor_cap_half'][1], list(M['tray_xy'])),
                                         note='same floor under the history axis and under the boats: one flat cap; every boat head footprint within |x|<=%.3f |y|<=%.3f'
                                         % (max(a['footprint_local_absmax'][0] for a in arrows.values()), max(a['footprint_local_absmax'][1] for a in arrows.values()))),
            'sets.json.grid.instance.origin': dict(value=[hx, hy, hub_z], source='= hub point (one hub: grid master instance origin == hub, G9)',
                                                   v6=dict(z=M['grid_z_v6'], note='v6 grid at 0.086: 0.0582 u below the new hub (the G1 defect)')),
            'arrows.json.map_arrows.defaults.seat': dict(value={'surface': 'tray', 'surface_z': floor, 'hub_z': hub_z,
                                                                'clearance': 'per arrow: hub_height.clearance_for (hub - floor - own rest r)'},
                                                         source='derived: floor + max rest r; consumer arrow_seat.plan_arrow / check_arrow seat equality'),
            'arrows.json.map_arrows.items[*] (12 boat arrows)': rows,
            'arrows.json.history_axis[*]': hist_rows,
        },
        'answer_history_rods': 'Yes, they ride the hub height. EARLIER/RECENT start %.3f u off the hub along +/-Y '
                               '(start XY kept, outside the 0.057 origin pin) but lie in the grid plane: same '
                               'origin as the boats (%s), on the grid Y line, drawn %d frames while the grid is on '
                               'at one height (f98-4084). Their axis z = hub %.4f like every boat arrow; declared '
                               'shaft_d 0.018 (Ravi decision; v6 mesh 0.028 is an intended difference). Round 1 '
                               'left them at their own seat, 0.034 off the plane -- the shortcut REV-U3-HUB-HEIGHT '
                               'caught.'
                               % (hist_rows['B023 EARLIER']['start_off_hub_xy'],
                                  hist_rows['B023 EARLIER']['parent'],
                                  H['B023 EARLIER']['n'] + H['B023 RECENT']['n'], hub_z),
        'g9': {'hub_u': hu, 'hub_px': hp, 'source': 'origin-grid/stability/motion_audit.py FLIM (unchanged)'},
        'consumers': {
            'kit/build_unit.py': 'reads no arrows.json / sets.json.grid / hub field today (grep: no arrow/grid/seat/clearance/surface); GEN arrow + grid placement is not yet wired in the builder',
            'kit/arrow_seat.py plan_arrow SPEC_KEYS': sorted(S.SPEC_KEYS),
            'kit/arrow_seat.py check_arrow seat': 'axis_z - head_base_d/2 == surface_z + clearance (+/- TOL_SEAT 1e-4); dip > 1e-4 fails',
            'kit/arrow_pair.py': 'BOUND shaft_d, length, overlap; SEAT_BOUND surface_z, clearance (default 0.0); TODO_DUMP refused',
            'kit/grid_asset.py from_spec/place': "occurrence origin must equal its Hub point (ff.TOL_POS); Hub object translation only, scale 1",
            'origin-grid/stability/motion_audit.py G9': "grid origin vs assigned shaft tails (tail = shaft end farther from head), <= 1e-4 u and <= 1 px; u3 spec grid name 'Grid \u2022 divisions', shaft regex '^Shaft \\| ' (boat arrows only) -- history rods are NOT matched, and the seat gate alone cannot catch a floated history axis (clearance makes it self-consistent, test KB16); U3-GATE-SPEC must wire hub-equality (hub_height.check_seats) over all 14 plane arrows",
        },
    }
    return out, entries + hist_entries


def main():
    sha = _sha(os.path.join(DUMP, 'dump-v6.json'))
    M = measure()
    out, _ = build_fill(M)
    out['dump_sha_dump_v6_json'] = sha
    p = os.path.join(HERE, 'spec-hub-fill.json')
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, p)
    print('hub', out['hub']['point'], 'floor', out['hub']['floor_z'], 'max r', out['hub']['max_rest_head_r'])
    print(out['answer_history_rods'])
    return out


if __name__ == '__main__':
    main()
