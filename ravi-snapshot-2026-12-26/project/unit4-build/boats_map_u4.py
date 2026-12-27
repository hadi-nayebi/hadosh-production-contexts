"""U4-RIG-FILLS (boats map part): boats_map.boats rows for Unit 4, port of unit3-build/boats_map_fill.py (U3-BOATS-MAP).
Plain Python, no Blender. Writes unit4-build/spec-boats-map-fill.json and unit4-build/proof/boats-map-proof.json.

Source = the accepted v3 evaluated dump only (never story constants from notes): for each of the 13 kit-built boat
arrows (coordinator Dec 26 14:05: cutter included),
  angle_deg = azimuth of (arrowhead tip - Vector origin) on the tray plane, CCW from world +X; it must be constant on
              every drawn frame (v3: arrows tilt up out of the plane later but never change azimuth) and equal the
              Map pin's azimuth from the hub;
  length    = the arrow's in-plane settled length |tip - tail| (one length per arrow; kit/arrow_layer refuses a
              differing boats_map length); the tilt-up later is animation, not a second length;
  pin       = Map pin radius from the hub (recorded; pin sits pin_beyond_tip past the tip).
Hub = unit4-build/spec-hub-fill.json hub.point (hub_u4.py), read at run time.

Continuity: Unit 3 GEN's boats_map (unit3-build/spec-boats-map-fill.json) is compared row by row and every
difference is reported, not resolved: the join decision (continuity audit decision 3) belongs to GEN-INPUTS.
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DUMP = os.path.join(HERE, 'dump')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, HERE)
import hub_u4  # noqa: E402

ANG_TOL = 1e-3       # deg: azimuth constancy and head/pin agreement
U3_FILL = os.path.join(ROOT, 'unit3-build', 'spec-boats-map-fill.json')
N_BOATS = 13


def measure():
    M = hub_u4.measure()
    v = json.load(open(os.path.join(DUMP, 'v3.json')))
    N, K = v['n_frames'], len(v['keys'])
    ix = {k: i for i, k in enumerate(v['keys'])}
    mw = np.memmap(os.path.join(DUMP, 'v3.mw.f32'), dtype='<f4', mode='r', shape=(N, K, 12))
    pres = np.memmap(os.path.join(DUMP, 'v3.pres.u8'), dtype='u1', mode='r', shape=(N, K))
    g = json.load(open(os.path.join(DUMP, 'geom-v3.json')))
    hub = json.load(open(os.path.join(HERE, 'spec-hub-fill.json')))['hub']['point']

    def col(n):
        return np.asarray(mw[:, ix[n], :], float).reshape(N, 3, 4)

    def vis(n, Mx):
        return (np.asarray(pres[:, ix[n]]) > 0) & (np.linalg.norm(Mx[:, :, :3], axis=1).max(axis=1) > 1e-3)

    rows = {}
    for b, a in sorted(M['arrows'].items()):
        Hc, Vc, Pc = col(a['arrowhead']), col(a['vector']), col('Map pin | ' + b)
        hb = g['meshes'][a['arrowhead']]['evaluated']
        tip = Hc[:, :, 3] + Hc[:, :, 2] * hb['bbox_max'][2]
        tail = Vc[:, :, 3]
        dv = tip - tail
        L = np.linalg.norm(dv, axis=1)
        drawn = vis(a['shaft'], col(a['shaft'])) & vis(a['arrowhead'], Hc) & (np.linalg.norm(dv[:, :2], axis=1) > 1e-3)
        az = np.degrees(np.arctan2(dv[drawn, 1], dv[drawn, 0]))
        inpl = drawn & (np.abs(dv[:, 2]) < 1e-4)
        Lp = L[inpl]
        settled = float(Lp.max())
        plateau = int((np.abs(Lp - settled) < 1e-5).sum())
        pm = vis('Map pin | ' + b, Pc)
        pr = Pc[pm, :, 3][:, :2] - np.asarray(hub[:2])
        paz = np.degrees(np.arctan2(pr[:, 1], pr[:, 0]))
        prad = np.linalg.norm(pr, axis=1)
        rows[b] = dict(angle_deg=float(np.median(az)), az_spread=float(np.ptp(az)),
                       pin_angle_deg=float(np.median(paz)), pin_az_spread=float(np.ptp(paz)),
                       length=settled, length_plateau_frames=plateau,
                       pin_radius=float(np.median(prad)), pin_radius_spread=float(np.ptp(prad)),
                       tail_xy_off_hub=float(np.linalg.norm(tail[drawn, :2] - np.asarray(hub[:2]), axis=1).max()),
                       drawn_frames=int(drawn.sum()), in_plane_frames=int(inpl.sum()),
                       first_drawn=int(np.argmax(drawn)) + 1)
    return hub, rows


def derive(rows):
    """Rows exactly as kit/arrow_layer consumes them: {boat, angle_deg, length}."""
    out = []
    for b, r in sorted(rows.items()):
        if r['az_spread'] > ANG_TOL or r['pin_az_spread'] > ANG_TOL:
            raise ValueError('%s azimuth not constant (head %.2e, pin %.2e deg)' % (b, r['az_spread'], r['pin_az_spread']))
        if abs(r['angle_deg'] - r['pin_angle_deg']) > ANG_TOL:
            raise ValueError('%s head azimuth %.6f != pin azimuth %.6f' % (b, r['angle_deg'], r['pin_angle_deg']))
        if r['tail_xy_off_hub'] > 1e-4:
            raise ValueError('%s tail %.2e u off the hub' % (b, r['tail_xy_off_hub']))
        out.append({'boat': b, 'angle_deg': round(r['angle_deg'], 6), 'length': round(r['length'], 6)})
    if len(out) != N_BOATS:
        raise ValueError('%d boats measured, expected %d (13 kit-built arrows incl. cutter)' % (len(out), N_BOATS))
    return out


def validate(boats, rows):
    """Refuse by name anything that is not exactly the dump-derived rows."""
    if isinstance(boats, str) or not isinstance(boats, list):
        raise ValueError('boats_map.boats: not a list of rows: %r' % (boats,))
    seen = set()
    for b in boats:
        if not isinstance(b, dict) or set(b) != {'boat', 'angle_deg', 'length'}:
            raise ValueError('boats_map.boats: row keys must be {boat, angle_deg, length}: %r' % (b,))
        n = b['boat']
        if not isinstance(n, str) or 'TODO' in n or n not in rows:
            raise ValueError('boats_map.boats: %r is not a measured boat arrow' % (n,))
        if n in seen:
            raise ValueError('boats_map.boats: duplicate boat %r' % n)
        seen.add(n)
        for k in ('angle_deg', 'length'):
            x = b[k]
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                raise ValueError('%s %s not a finite number: %r' % (n, k, x))
        if abs(b['angle_deg'] - rows[n]['angle_deg']) > ANG_TOL:
            raise ValueError('%s angle %.6f != dump %.6f' % (n, b['angle_deg'], rows[n]['angle_deg']))
        if abs(b['length'] - rows[n]['length']) > 1e-5:
            raise ValueError('%s length %.6f != dump in-plane length %.6f (one length, never two)'
                             % (n, b['length'], rows[n]['length']))
    missing = sorted(set(rows) - seen)
    if missing:
        raise ValueError('boats_map.boats: missing boats %s' % missing)
    return True


def probe_arrows(boats):
    """A probe arrows.json from spec-hub-fill rows (seats) + these lengths, so the REAL consumer can be run.
    Materials are probes (the arrow merge owns them)."""
    hf = json.load(open(os.path.join(HERE, 'spec-hub-fill.json')))
    seats = {r['arrow']: r for r in hf['rows']['arrows.json.map_arrows.items[*] (12 boat arrows on the tray)']}
    for r in hf['rows']['arrows.json.map_arrows.items[*] (lifted-plane arrows, outside the hub max)']:
        seats[r['arrow']] = dict(r['proposed_rest'], clearance_if_unshrunk=r['proposed_rest']['clearance'])
    hub = hf['hub']
    items = []
    for b in boats:
        s = seats[b['boat']]
        items.append(dict(id=b['boat'], shaft_d=s['shaft_d'], length=b['length'], surface_z=hub['floor_z'],
                          clearance=s['clearance_if_unshrunk'], head='standard', sizing='world', overlap=None,
                          material={'shaft': 'probe-' + b['boat'], 'head': 'probe-' + b['boat']}))
    return {'map_arrows': {'defaults': {'seat': {'surface': 'tray', 'surface_z': hub['floor_z'], 'hub_z': hub['hub_z']},
                                        'sizing': 'world'}, 'items': items},
            'history_axis': [], 'history_axis_placement': {}, 'overlap_episodes': None}, tuple(hub['point'])


def consumer_check(boats):
    import arrow_layer
    arrows, hub = probe_arrows(boats)
    plans = arrow_layer.plan_arrows(arrows, {'boats': boats}, hub)
    by = {b['boat']: b for b in boats}
    n = 0
    for p in plans:
        if p['kind'] != 'map':
            continue
        n += 1
        assert tuple(p['tail']) == hub, (p['id'], p['tail'])
        got = math.degrees(math.atan2(p['dir'][1], p['dir'][0]))
        assert abs(got - by[p['id']]['angle_deg']) < 1e-9 and p['dir'][2] == 0.0, (p['id'], got)
        assert abs(p['length'] - by[p['id']]['length']) < 1e-12, p['id']
    assert n == N_BOATS, n
    return n


def known_bads(boats, rows):
    import arrow_layer
    arrows, hub = probe_arrows(boats)
    row = lambda b, n: next(r for r in b if r['boat'] == n)

    def mut(fn):
        b = copy.deepcopy(boats); fn(b); return b
    cases = [('angle off 1 deg', mut(lambda b: row(b, 'canoe').update(angle_deg=row(b, 'canoe')['angle_deg'] + 1)), False),
             ('U3 story angle for canoe (149)', mut(lambda b: row(b, 'canoe').update(angle_deg=149.0)), False),
             ('length off', mut(lambda b: row(b, 'galleon').update(length=1.30)), True),
             ('cutter missing', mut(lambda b: b.remove(row(b, 'cutter'))), True),
             ('photo row present', mut(lambda b: b.append({'boat': 'photo', 'angle_deg': 0.0, 'length': 1.0})), True),
             ('duplicate boat', mut(lambda b: b.append(dict(b[0]))), True),
             ('extra key', mut(lambda b: row(b, 'yacht').update(shrink=0.9)), False),
             ('TODO string', 'TODO_DUMP:boats', True)]
    out = []
    for label, bad, consumer_too in cases:
        checkers = [('validate', lambda x: validate(x, rows))]
        if consumer_too:
            checkers.append(('plan_arrows', lambda x: arrow_layer.plan_arrows(arrows, {'boats': x}, hub)))
        for who, fn in checkers:
            try:
                fn(bad)
            except Exception as e:  # noqa: BLE001 - refusal by name is the proof
                out.append('%s/%s refused: %s' % (label, who, str(e)[:120]))
            else:
                raise AssertionError('known-bad %s accepted by %s' % (label, who))
    return out


def u3_compare(boats, rows):
    if not os.path.exists(U3_FILL):
        return None
    u3 = {b['boat']: b for b in json.load(open(U3_FILL))['boats']}
    out = {}
    for b in boats:
        n = b['boat']
        if n not in u3:
            out[n] = dict(note='not in Unit 3 (new in Unit 4, first drawn f%d)' % rows[n]['first_drawn'])
            continue
        out[n] = dict(u3_angle=u3[n]['angle_deg'], u4_angle=b['angle_deg'],
                      d_angle=round(b['angle_deg'] - u3[n]['angle_deg'], 4),
                      u3_length=u3[n]['length'], u4_length=b['length'], d_length=round(b['length'] - u3[n]['length'], 4))
    return out


def main():
    hub, rows = measure()
    boats = derive(rows)
    validate(boats, rows)
    n_map = consumer_check(boats)
    bads = known_bads(boats, rows)
    cmp = u3_compare(boats, rows)
    jump = sorted(n for n, c in (cmp or {}).items() if 'd_angle' in c and (abs(c['d_angle']) > 1e-3 or abs(c['d_length']) > 1e-4))
    fill = {
        'job': 'U4-RIG-FILLS',
        'status': 'fill only; the Unit 4 spec merge copies `boats` into spec/boats_map.json (never edited here)',
        'hub': hub,
        'rule': 'angle = constant azimuth of (arrowhead tip - Vector origin) = Map pin azimuth from the hub; length = '
                'in-plane settled |tip - tail|; all from dump/v3 (no story constants, no camera input)',
        'boats': boats,
        'derivation': {
            'per_boat': {n: dict(r, pin_beyond_tip=round(r['pin_radius'] - r['length'], 6)) for n, r in rows.items()},
            'consumer': 'kit/arrow_layer.plan_arrows accepted %d map arrows on a probe arrows.json (seats from '
                        'spec-hub-fill.json, cutter at its proposed rest seat), tails at hub, dir = angle' % n_map,
            'unit3_compare': cmp,
            'continuity_flag': ('%d of 12 shared boats differ from Unit 3 GEN boats_map (%s): v3 Unit 4 map is not '
                                'the rebuilt Unit 3 map (canoe/kayak/speedboat/houseboat/hovercraft angles 2.8-3.1 deg '
                                'off, every length longer, pin 0.019 past the tip vs 0.091). Arrows would jump at the '
                                'Unit 3->4 join; GEN-INPUTS decides (continuity audit decision 3): animate from the Unit '
                                '3 end state or declare the cut. These rows are the v3 Unit 4 values as measured.'
                                % (len(jump), ', '.join(jump))) if jump else 'none',
        },
    }
    out = os.path.join(HERE, 'spec-boats-map-fill.json')
    with open(out + '.tmp', 'w') as fh:
        json.dump(fill, fh, indent=1); fh.write('\n')
    os.replace(out + '.tmp', out)
    os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
    proof = {'boats': boats, 'known_bads_refused': bads, 'consumer_map_arrows': n_map,
             'fill_sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest()}
    with open(os.path.join(HERE, 'proof', 'boats-map-proof.json'), 'w') as fh:
        json.dump(proof, fh, indent=1); fh.write('\n')
    for b in boats:
        r = rows[b['boat']]
        print('%-10s angle %11.6f length %.6f pin r %.6f (az spread %.1e, first f%d)'
              % (b['boat'], b['angle_deg'], b['length'], r['pin_radius'], r['az_spread'], r['first_drawn']))
    print('PASS boats=%d consumer=%d known_bads=%d refused; U3 differences: %s' % (len(boats), n_map, len(bads), jump))
    print('wrote', out)


if __name__ == '__main__':
    main()
