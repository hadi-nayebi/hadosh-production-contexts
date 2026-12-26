#!/usr/bin/env python3
"""U2-FADES-EXPORT (Dec 25 2026): turn the INV-U2-DUMP outputs into the JSON unit2-build/check_fades.py reads. No Blender.

Inputs are exactly what the dump session writes (unit2-build/run_u2_dump.sh):
  build-method dump   unit1-inventory/inv_method/dump_build.py   -> dump-FIX1.json (objects, parents, F-curve summaries,
                      drivers, materials incl. Attribute nodes, collections, scene; since U2-FADES-EXPORT also
                      scene.view_layers and materials' 'SZ fade |' node names)
  evaluated dump      unit1-build/gen_proof_dump.py --look auto  -> DIR/LABEL.json + LABEL.mw.f32 [F,N,12] / .col.f32 [F,N,4]
                      / .pres.u8 [F,N] (255 = key absent) / .ch.f32 [F,M]; since U2-FADES-EXPORT auto mode also has one
                      channel 'look|obj-prop|<object>|["sz_fade"]|0' per object with keyed/driven sz_fade.

FIX1 side = the EVALUATED truth, not the 'dissolves' custom prop (dump_build stores custom props as truncated strings):
  per render key, a fade = a maximal run of frames where object-colour alpha changes. Span [first, last] = last frame at the
  start value .. first frame at the end value (same layout as FIX1 'dissolves' triplets). kind exit if alpha falls, enter
  if it rises (entry fades are kept: the flying cards' glaze, walnut roll, era-ticket clip).
  Each fade is classified:
    active          shown (presence 1) with world scale > 1e-3 on some span frame -> goes into FIX1 'dissolves' (GEN must
                    reproduce it, or U2-DISSOLVE decides to drop it as an intended difference)
    masked_hidden   alpha moves but the object is render-hidden on every span frame -> leftover, invisible
    masked_scale0   shown only at world scale <= 1e-3 during the span (e.g. old exit fade under a v1 14-frame shrink)
  plus, for active entry fades, 'grow_overlap' when world scale also grows from < 50% to full inside the span
  (double entrance: glaze + grow-from-dot; INVENTORY-DRAFT asks U2-DISSOLVE to decide grow-only vs keep the fade).
Leftover report (what of the old dissolve is still in the file): 'Clear plate |' copies (count, shown or not), view
  layers, compositor mix nodes, colour-alpha F-curves that never change (stale), alpha curves whose changes are all
  masked, hide_viewport F-curves, objects still carrying a 'dissolves' custom prop.

GEN side: effective sz_fade per render key = its own sz_fade channel, else its driver source's, else its instancer's;
  hidden = presence transitions; driven_from from the build dump drivers; instanced_by from instance_collection
  membership (collections recursive); materials reads_sz_fade from Attribute(INSTANCER, sz_fade); add_zero from the
  'SZ fade | add0' node (ADD, 0); presence_curves from the hide_render F-curve interpolations.
  Not exported: bbox (C7 look flag needs a camera projection; judged on the U2-BENCH frame instead).

Usage:
  python3 unit2-build/export_fades_input.py fix1 INV.json EVALDIR LABEL OUT.json [--report LEFT.json] [--spec-draft SPEC.json]
  python3 unit2-build/export_fades_input.py gen  INV.json EVALDIR LABEL OUT.json [--view-layers "View Layer"]
  python3 unit2-build/export_fades_input.py --selftest
  (--view-layers only for build dumps made before view layers were recorded; the output marks it cli-asserted.)
"""
import copy, json, os, re, shutil, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import fades as F  # noqa: E402  (plain-Python part)

EPS = 1e-6
SCALE0 = 1e-3
MIX_NODES = ('CompositorNodeMixRGB', 'CompositorNodeAlphaOver', 'CompositorNodeMix')


# ------------------------------------------------------------------ readers
def load_eval(d, label):
    h = json.load(open(os.path.join(d, label + '.json')))
    s = h['shapes']
    a = {k: np.fromfile(os.path.join(d, '%s.%s' % (label, k)), np.uint8 if k.endswith('u8') else np.float32).reshape(s[k])
         for k in ('mw.f32', 'col.f32', 'pres.u8', 'ch.f32')}
    return h, a


def base(k):
    return k.split('#')[0]


def wscale(mw_row):
    """World scale of a 3x4 row-major matrix: smallest column length (an object at 0 on any axis shows nothing)."""
    m = np.asarray(mw_row, np.float64).reshape(3, 4)[:, :3]
    return float(np.min(np.linalg.norm(m, axis=0)))


def fcurves(o):
    return ((o.get('anim') or {}).get('fcurves') or [])


def drivers(o):
    return ((o.get('anim') or {}).get('drivers') or [])


# ------------------------------------------------------------------ FIX1
def fade_runs(alpha):
    """[(i_first, i_last, a_start, a_end)] maximal runs of change; indices into the frame axis."""
    ch = np.abs(np.diff(alpha)) > EPS                 # ch[i] = change between i and i+1
    ch &= np.isfinite(alpha[1:]) & np.isfinite(alpha[:-1])
    out, i, n = [], 0, len(ch)
    while i < n:
        if ch[i]:
            j = i
            while j + 1 < n and ch[j + 1]:
                j += 1
            out.append((i, j + 1, float(alpha[i]), float(alpha[j + 1])))
            i = j + 1
        else:
            i += 1
    return out


def export_fix1(inv, h, a):
    f0, f1 = h['frames']
    objs = {o['name']: o for o in inv['objects']}
    col, pres, mw = a['col.f32'], a['pres.u8'], a['mw.f32']
    out = dict(frames=[f0, f1], objects={})
    for o in inv['objects']:
        if o.get('in_scene', True):
            out['objects'][o['name']] = dict(dissolves=[], parent=o.get('parent'), measured=[])
    rep = dict(fades=[], counts={})
    for i, k in enumerate(h['keys']):
        for (s, e, va, vb) in fade_runs(col[:, i, 3]):
            span = range(s, e + 1)
            shown = [j for j in span if pres[j, i] == 1]
            big = [j for j in shown if wscale(mw[j, i]) > SCALE0]
            kind = 'exit' if va > vb else 'enter'
            cls = 'active' if big else ('masked_scale0' if shown else 'masked_hidden')
            row = dict(key=k, object=base(k), kind=kind, first=f0 + s, last=f0 + e, alpha=[round(va, 4), round(vb, 4)],
                       full=abs(abs(va - vb) - 1) < 1e-3, cls=cls)
            if cls == 'active' and kind == 'enter':
                sc = [wscale(mw[j, i]) for j in shown]
                if sc and sc[0] < 0.5 * max(sc):
                    row['grow_overlap'] = True
            rep['fades'].append(row)
            if cls == 'active':
                tgt = out['objects'].setdefault(k, dict(dissolves=[], parent=objs.get(base(k), {}).get('parent'), measured=[]))
                tgt.setdefault('measured', [])
                tgt['dissolves'] += [f0 + s, f0 + e, 1 if kind == 'enter' else 0]
                # U2-FADES-C2-MEASURED: keep the measured per-frame opacity + levels (C2's reference, never a formula)
                al = [float(col[j, i, 3]) for j in span]
                tgt['measured'].append(dict(first=f0 + s, last=f0 + e, kind=kind, alpha=al, levels=[al[0], al[-1]]))
                if row['full'] and len(al) >= 3:
                    hf, rf = F.fit_handle(F.normalise_measured(al, kind))
                    row['handle_fit'] = [round(hf, 6), round(rf, 6)]
    # leftovers of the old two-layer dissolve
    act = {(r['object']) for r in rep['fades'] if r['cls'] == 'active'}
    masked = {(r['object']) for r in rep['fades'] if r['cls'] != 'active'}
    plates = [n for n in objs if n.startswith('Clear plate')]
    kidx = {k: i for i, k in enumerate(h['keys'])}
    plates_shown = [n for n in plates if n in kidx and (pres[:, kidx[n]] == 1).any()]
    stale, moving_masked, hv, dprop = [], [], [], []
    for n, o in objs.items():
        for fc in fcurves(o):
            if fc['path'] == 'color' and fc['idx'] == 3:
                if not fc.get('intervals'):
                    stale.append(n)
                elif n not in act and n in masked:
                    moving_masked.append(n)
            if fc['path'] == 'hide_viewport':
                hv.append(n)
        if 'dissolves' in (o.get('custom_props') or {}):
            dprop.append(n)
    scn = inv.get('scene', {})
    comp_types = ((scn.get('compositor_nodes') or {}).get('types') or [])
    rep['leftovers'] = dict(
        clear_plate_copies=len(plates), clear_plate_copies_shown_in_render_layer=len(plates_shown),
        clear_plate_examples=plates[:5],
        view_layers=scn.get('view_layers', 'not recorded (pre-U2-FADES-EXPORT dump_build)'),
        compositor_on=bool(scn.get('compositor')), compositor_mix_nodes=[t for t in comp_types if t in MIX_NODES],
        stale_alpha_curves=len(stale), stale_alpha_examples=sorted(stale)[:5],
        masked_alpha_curves=len(moving_masked), masked_alpha_examples=sorted(moving_masked)[:5],
        hide_viewport_curves=len(hv), hide_viewport_examples=sorted(hv)[:5],
        dissolves_custom_prop=len(dprop))
    by = {}
    for r in rep['fades']:
        by.setdefault((r['cls'], r['kind']), set()).add(r['object'])
    rep['counts'] = {'%s %s' % kk: len(v) for kk, v in sorted(by.items())}
    rep['counts']['active enter with grow_overlap'] = len({r['object'] for r in rep['fades'] if r.get('grow_overlap')})
    return out, rep


def spec_draft(fix1):
    return dict(schema=F.SCHEMA, property=F.PROP, groups=F.groups_from_fix1(fix1['objects']),
                note='DRAFT from export_fades_input.py: asset_type/reason TODO from the ExitPlan; U2-DISSOLVE decides '
                     'grow_overlap entrances (grow only vs fade) before this becomes spec/fades.json')


# ------------------------------------------------------------------ GEN
def export_gen(inv, h, a, view_layers=None):
    f0, f1 = h['frames']
    objs = {o['name']: o for o in inv['objects']}
    pres, ch = a['pres.u8'], a['ch.f32']
    chi = {c: j for j, c in enumerate(h['channels'])}
    flags = []

    def own_chan(n):
        return chi.get('look|obj-prop|%s|["sz_fade"]|0' % n)
    # driven_from
    drv = {}
    for n, o in objs.items():
        for d in drivers(o):
            if d['path'] == '["sz_fade"]' and d.get('vars'):
                tg = (d['vars'][0][2] or [None])[0]
                drv[n] = tg
    # instanced_by: collection -> members (recursive children)
    cmem = {}
    for n, o in objs.items():
        for c, _lib in o.get('collections') or []:
            cmem.setdefault(c, set()).add(n)
    kids = {c['name']: c.get('children') or [] for c in inv.get('collections', [])}

    def members(c, seen=None):
        seen = seen or set()
        if c in seen:
            return set()
        seen.add(c)
        s = set(cmem.get(c, ()))
        for x in kids.get(c, []):
            s |= members(x, seen)
        return s
    inst = {}
    for n, o in objs.items():
        ic = (o.get('data') or {}).get('instance_collection')
        if ic:
            for m in members(ic[0]):
                inst.setdefault(m, []).append(n)
    out = dict(frames=[f0, f1], objects={}, presence_curves={}, materials={})
    scn = inv.get('scene', {})
    if scn.get('view_layers') is not None:
        out['view_layers'] = [dict(name=v[0], use=bool(v[1])) for v in scn['view_layers']]
    elif view_layers:
        out['view_layers'] = [dict(name=v, use=True) for v in view_layers]
        out['view_layers_source'] = 'cli-asserted (build dump predates view_layers field)'
        flags.append('view layers asserted on the command line, not read from the dump')
    else:
        out['view_layers'] = []
        flags.append('view layers not in the build dump: C4 will FAIL until the dump is remade with current dump_build.py')
    comp_types = ((scn.get('compositor_nodes') or {}).get('types') or [])
    out['compositor_mix'] = bool(scn.get('compositor')) and any(t in MIX_NODES for t in comp_types)
    for m, md in (inv.get('materials') or {}).items():
        nd = md.get('nodes') or {}
        reads = ['INSTANCER', 'sz_fade'] in (nd.get('attributes') or [])
        sz = {x[0]: x for x in nd.get('sz_fade_nodes') or []}
        add = sz.get(F.NODE['add'])
        out['materials'][m] = dict(reads_sz_fade=reads, add_zero=bool(add and add[2] == 'ADD' and abs(add[3] or 0) < 1e-9))
    for i, k in enumerate(h['keys']):
        n = base(k)
        o = objs.get(n, {})
        src = None; ib = None
        if own_chan(n) is not None:
            src = n
        elif n in drv:
            src = drv[n]
        elif n in inst:
            if len(inst[n]) == 1:
                ib = inst[n][0]; src = ib
            else:
                flags.append('%s instanced by %d empties %s: instancer ambiguous, not resolved' % (k, len(inst[n]), inst[n][:3]))
        fade = {}
        j = own_chan(src) if src else None
        if j is not None:
            v = ch[:, j]
            fade = {str(f0 + t): float(v[t]) for t in range(len(v)) if np.isfinite(v[t]) and v[t] > EPS}
        hid, prev = [], None
        for t in range(pres.shape[0]):
            hv = 0 if pres[t, i] == 1 else 1
            if hv != prev:
                hid.append([f0 + t, hv]); prev = hv
        szk = [fc for fc in fcurves(o) if fc['path'] == '["sz_fade"]']
        out['objects'][k] = dict(
            fade=fade, hidden=hid,
            hide_viewport_keyed=any(fc['path'] == 'hide_viewport' for fc in fcurves(o)),
            sz_fade_keys=[[None, None]] * (szk[0]['nkeys'] if szk else 0),
            driven_from=drv.get(n), instanced_by=ib, materials=[m for m in (o.get('materials') or []) if m], bbox={})
        pc = [fc for fc in fcurves(o) if fc['path'] == 'hide_render']
        if pc:
            out['presence_curves'][k] = dict(interp=list(pc[0].get('interp') or []))
    return out, flags


# ------------------------------------------------------------------ CLI
def main(argv):
    if '--selftest' in argv:
        return 0 if selftest() else 1
    def opt(name):
        if name in argv:
            i = argv.index(name); v = argv[i + 1]; del argv[i:i + 2]; return v
        return None
    rep_p, spec_p, vl = opt('--report'), opt('--spec-draft'), opt('--view-layers')
    if len(argv) != 6 or argv[1] not in ('fix1', 'gen'):
        print(__doc__); return 2
    _, side, inv_p, d, label, out_p = argv
    inv = json.load(open(inv_p)); h, a = load_eval(d, label)
    if side == 'fix1':
        out, rep = export_fix1(inv, h, a)
        json.dump(out, open(out_p, 'w'), indent=0)
        if rep_p:
            json.dump(rep, open(rep_p, 'w'), indent=1)
        if spec_p:
            json.dump(spec_draft(out), open(spec_p, 'w'), indent=1)
        print('FIX1 fades:', json.dumps(rep['counts']))
        print('LEFTOVERS:', json.dumps(rep['leftovers']))
    else:
        out, flags = export_gen(inv, h, a, [vl] if vl else None)
        json.dump(out, open(out_p, 'w'), indent=0)
        for x in flags:
            print('FLAG', x)
    print('EXPORT OK', side, out_p)
    return 0


# ------------------------------------------------------------------ selftest (synthetic dumps in the dump scripts' exact shapes)
def _write_eval(d, label, keys, mw, col, pres, chans, ch):
    os.makedirs(d, exist_ok=True)
    F_, N = pres.shape
    json.dump(dict(job='U1-GEN-EVALDUMP', label=label, frames=[1, F_], n_frames=F_, keys=keys, channels=chans,
                   eval_mode='depsgraph', not_evaluated=[],
                   shapes={'mw.f32': [F_, N, 12], 'col.f32': [F_, N, 4], 'pres.u8': [F_, N], 'ch.f32': [F_, len(chans)]}),
              open(os.path.join(d, label + '.json'), 'w'))
    mw.astype(np.float32).tofile(os.path.join(d, label + '.mw.f32'))
    col.astype(np.float32).tofile(os.path.join(d, label + '.col.f32'))
    pres.astype(np.uint8).tofile(os.path.join(d, label + '.pres.u8'))
    ch.astype(np.float32).reshape(F_, len(chans)).tofile(os.path.join(d, label + '.ch.f32'))


def _obj(name, parent=None, fcs=(), drv=(), mats=(), coll='Cards', props=None, data=None):
    return dict(name=name, type='MESH', lib='local', in_scene=True, collections=[[coll, 'local']], parent=parent,
                materials=list(mats), data=data or {'kind': 'MESH'}, custom_props=props or {},
                anim=(dict(fcurves=list(fcs), drivers=list(drv)) if (fcs or drv) else None))


def _fc(path, idx=0, nkeys=2, interp=('BEZIER',), intervals=((1, 2),)):
    return dict(path=path, idx=idx, nkeys=nkeys, span=[0, 0], interp=list(interp), intervals=[list(x) for x in intervals])


def _mat(fade_node):
    nd = dict(types=['ShaderNodeOutputMaterial'])
    if fade_node:
        nd['attributes'] = [['INSTANCER', 'sz_fade']]
        nd['sz_fade_nodes'] = [[F.NODE['attr'], 'ShaderNodeAttribute', None, None], [F.NODE['add'], 'ShaderNodeMath', 'ADD', 0.0],
                               [F.NODE['mix'], 'ShaderNodeMixShader', None, None]]
    return dict(lib='local', nodes=nd)


def selftest():
    import importlib.util
    cs = importlib.util.spec_from_file_location('check_fades', os.path.join(HERE, 'check_fades.py'))
    CF = importlib.util.module_from_spec(cs); cs.loader.exec_module(CF)
    work = os.path.join(HERE, 'scratch', 'export_fades_selftest')
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    res = []

    def t(name, cond, info=''):
        res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)

    N = 200
    I = np.tile(np.array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], np.float32), (N, 1))
    keys = ['Card canoe', 'Card canoe | word', 'Walnut roll', 'Old slip', 'Shrunk card', 'Clear plate | Old slip', 'Desk']
    K = len(keys)
    mw = np.repeat(I[:, None, :], K, axis=1).copy()
    col = np.ones((N, K, 4), np.float32); pres = np.ones((N, K), np.uint8)
    ss = lambda a, b, f: F.smoothstep((f - a) / float(b - a))
    # measured FIX1 shapes from the INDEPENDENT evaluator in check_fades (not fades.bezier_flat): cards h = 1/3, walnut
    # roll h = 0.3904 (stand-in for an auto-clamped curve; the real ratio is fitted from the real dump)
    H_CARD, H_WAL = 1.0 / 3.0, 0.3904
    ind = lambda a, b, f, h: CF.indep_flat_bezier(min(1.0, max(0.0, (f - a) / float(b - a))), h)
    for f in range(1, N + 1):
        t_ = f - 1
        # flying card enters 41-57: glaze alpha 0->1 AND grows from 3% dot (double entrance); hidden before 41
        for k in (0, 1):
            col[t_, k, 3] = ind(41, 57, f, H_CARD)
            s = 0.03 + 0.97 * ss(41, 49, f)
            mw[t_, k, [0, 5, 10]] = s
            pres[t_, k] = 0 if f < 41 else 1
        # walnut roll exits 120-140 by alpha (full scale)
        col[t_, 2, 3] = 1 - ind(120, 140, f, H_WAL); pres[t_, 2] = 1 if f <= 140 else 0
        # old Cut-13 exit dissolve 150-170 left on an object already hidden from 100 (v1 replaced it): masked_hidden
        col[t_, 3, 3] = 1 - ss(150, 170, f); pres[t_, 3] = 1 if f < 100 else 0
        # old exit dissolve 60-74 under a v1 14-frame shrink to 0 at 60: masked_scale0
        col[t_, 4, 3] = 1 - ss(60, 74, f); mw[t_, 4, [0, 5, 10]] = 1.0 if f < 60 else 0.0; pres[t_, 4] = 1 if f <= 74 else 0
        pres[t_, 5] = 0      # Clear plate copy: on the second layer only
    d = os.path.join(work, 'dump')
    _write_eval(d, 'fix1', keys, mw, col, pres, ['Window wash|energy'], np.zeros((N, 1)))
    inv = dict(frames=[1, N], scene=dict(compositor=True, compositor_nodes=dict(types=['CompositorNodeRLayers', 'CompositorNodeMixRGB']),
                                         view_layers=[['View Layer', True], ['Under the prints', True]]),
               collections=[dict(name='Cards', children=[])], materials={'M glaze': _mat(False)},
               objects=[_obj('Card canoe', fcs=[_fc('color', 3)], props={'dissolves': '<bpy id property array [3]>'}),
                        _obj('Card canoe | word', parent='Card canoe', fcs=[_fc('color', 3)]),
                        _obj('Walnut roll', fcs=[_fc('color', 3), _fc('hide_viewport')]),
                        _obj('Old slip', fcs=[_fc('color', 3)]), _obj('Shrunk card', fcs=[_fc('color', 3)]),
                        _obj('Stale tag', fcs=[_fc('color', 3, intervals=())]),
                        _obj('Clear plate | Old slip', fcs=[_fc('hide_viewport')]), _obj('Desk')])
    ip = os.path.join(work, 'dump-FIX1.json'); json.dump(inv, open(ip, 'w'))
    fx, rep = export_fix1(inv, *load_eval(d, 'fix1'))
    got = {r['object']: (r['kind'], r['first'], r['last'], r['cls'], r.get('grow_overlap', False)) for r in rep['fades']}
    t('entry fade kept: flying card enter 41-57, active, grow_overlap flagged',
      got.get('Card canoe') == ('enter', 41, 57, 'active', True) and got.get('Card canoe | word') == ('enter', 41, 57, 'active', True), got)
    t('exit fade at full scale: walnut roll exit 120-140 active', got.get('Walnut roll') == ('exit', 120, 140, 'active', False))
    t('old exit dissolve on a hidden object reported masked_hidden (not exported)',
      got.get('Old slip', ())[3:4] == ('masked_hidden',) and fx['objects']['Old slip']['dissolves'] == [])
    t('old exit dissolve under a shrink to 0 reported masked_scale0 (not exported)',
      got.get('Shrunk card', ())[3:4] == ('masked_scale0',) and fx['objects']['Shrunk card']['dissolves'] == [])
    t('FIX1 dissolves triplets = active fades only',
      fx['objects']['Card canoe']['dissolves'] == [41, 57, 1] and fx['objects']['Walnut roll']['dissolves'] == [120, 140, 0])
    lo = rep['leftovers']
    t('leftovers: 1 Clear plate copy (not shown), 2 layers, compositor mix, 1 stale + 2 masked alpha curves, 2 hide_viewport, 1 dissolves prop',
      lo['clear_plate_copies'] == 1 and lo['clear_plate_copies_shown_in_render_layer'] == 0 and len(lo['view_layers']) == 2
      and lo['compositor_mix_nodes'] == ['CompositorNodeMixRGB'] and lo['stale_alpha_curves'] == 1 and lo['masked_alpha_curves'] == 2
      and lo['hide_viewport_curves'] == 2 and lo['dissolves_custom_prop'] == 1, lo)
    sp = spec_draft(fx)
    t('spec draft: card group (control + word) enter, walnut exit; passes fades.check_spec once reasons filled',
      [(g['control'], g['members'], g['kind']) for g in sp['groups']] ==
      [('Card canoe', ['Card canoe', 'Card canoe | word'], 'enter'), ('Walnut roll', ['Walnut roll'], 'exit')]
      and not F.check_spec(dict(sp, groups=[dict(g, asset_type='card', reason='glaze entrance kept for now') for g in sp['groups']])))
    spec = dict(sp, groups=[dict(g, asset_type='card', reason='glaze entrance kept for now') for g in sp['groups']])
    hand = {g['control']: g.get('handle') for g in sp['groups']}
    t('measured per-frame opacity exported (walnut 21 frames, levels 1->0) and handles fitted from it (card 1/3, walnut 0.3904)',
      len(fx['objects']['Walnut roll']['measured'][0]['alpha']) == 21
      and [round(x, 4) for x in fx['objects']['Walnut roll']['measured'][0]['levels']] == [1.0, 0.0]
      and all(g['curve'] == 'bezier_flat' for g in sp['groups'])
      and abs(hand['Card canoe'] - H_CARD) < 2e-3 and abs(hand['Walnut roll'] - H_WAL) < 2e-3, hand)

    # ---- GEN built the right way: one layer, controls keyed sz_fade, word driven from card, material with ADD-0
    gkeys = ['Card canoe', 'Card canoe | word', 'Walnut roll', 'Old slip', 'Shrunk card', 'Desk']
    G = len(gkeys)
    gmw = np.repeat(I[:, None, :], G, axis=1).copy(); gcol = np.ones((N, G, 4), np.float32); gpres = np.ones((N, G), np.uint8)
    chans = ['look|obj-prop|Card canoe|["sz_fade"]|0', 'look|obj-prop|Card canoe | word|["sz_fade"]|0', 'look|obj-prop|Walnut roll|["sz_fade"]|0']
    gch = np.zeros((N, 3), np.float32)
    for f in range(1, N + 1):
        t_ = f - 1
        gch[t_, 0] = gch[t_, 1] = F.fade_value([(41, 57, 'enter', hand['Card canoe'])], f)
        gch[t_, 2] = F.fade_value([(120, 140, 'exit', hand['Walnut roll'])], f)
        for k in (0, 1):
            gpres[t_, k] = 0 if f < 41 else 1
        gpres[t_, 2] = 1 if f <= 140 else 0; gpres[t_, 3] = 1 if f < 100 else 0; gpres[t_, 4] = 1 if f < 60 else 0
    gd = os.path.join(work, 'gdump')
    _write_eval(gd, 'gen', gkeys, gmw, gcol, gpres, chans, gch)
    cst = ('CONSTANT',)
    ginv = dict(frames=[1, N], scene=dict(compositor=False, view_layers=[['View Layer', True]]),
                collections=[dict(name='Cards', children=[])], materials={'M glaze': _mat(True)},
                objects=[_obj('Card canoe', fcs=[_fc('["sz_fade"]'), _fc('hide_render', interp=cst)], mats=['M glaze']),
                         _obj('Card canoe | word', parent='Card canoe', fcs=[_fc('hide_render', interp=cst)], mats=['M glaze'],
                              drv=[dict(path='["sz_fade"]', idx=0, type='AVERAGE', expr='', vars=[['f', 'SINGLE_PROP', ['Card canoe']]])]),
                         _obj('Walnut roll', fcs=[_fc('["sz_fade"]'), _fc('hide_render', interp=cst)], mats=['M glaze']),
                         _obj('Old slip', fcs=[_fc('hide_render', interp=cst)]), _obj('Shrunk card', fcs=[_fc('hide_render', interp=cst)]),
                         _obj('Desk')])
    gi = os.path.join(work, 'dump-GEN.json'); json.dump(ginv, open(gi, 'w'))
    gen, flags = export_gen(ginv, *load_eval(gd, 'gen'))
    fl, _ = CF.check(fx, gen, spec)
    t('right-way GEN (synthetic dumps) -> check_fades PASS C1-C6', all(not v for v in fl.values()) and not flags,
      ({k: v[:2] for k, v in fl.items() if v}, flags))
    # known-bad 1: second view layer + Clear plate left (old two-layer dissolve kept)
    b1 = copy.deepcopy(ginv); b1['scene']['view_layers'].append(['Under the prints', True])
    b1['objects'].append(_obj('Clear plate | Card canoe'))
    gb, _ = export_gen(b1, *load_eval(gd, 'gen'))
    gb['objects']['Clear plate | Card canoe'] = copy.deepcopy(gb['objects']['Desk'])
    fb, _ = CF.check(fx, gb, spec)
    t('known-bad: 2nd view layer + Clear plate copy -> C4 FAIL', bool(fb['C4']), fb['C4'][:2])
    # known-bad 2: word not driven (its own channel missing) -> never fades -> C1/C2 FAIL
    b2 = copy.deepcopy(ginv); b2['objects'][1]['anim']['drivers'] = []
    gd2 = os.path.join(work, 'gdump-nodriver')      # no driver -> the dump has no sz_fade channel for the word
    _write_eval(gd2, 'gen', gkeys, gmw, gcol, gpres, [chans[0], chans[2]], gch[:, [0, 2]])
    gb2, _ = export_gen(b2, *load_eval(gd2, 'gen'))
    fb2, _ = CF.check(fx, gb2, spec)
    t('known-bad: member not driven -> C1 + C2 FAIL', bool(fb2['C1']) and bool(fb2['C2']), (fb2['C1'][:1], fb2['C2'][:1]))
    # known-bad 3: material without the ADD-0 node
    b3 = copy.deepcopy(ginv); b3['materials']['M glaze'] = _mat(False)
    gb3, _ = export_gen(b3, *load_eval(gd, 'gen'))
    fb3, _ = CF.check(fx, gb3, spec)
    t('known-bad: material lacks the sz_fade node -> C6 FAIL', bool(fb3['C6']), fb3['C6'][:1])
    # known-bad 4: dump without view_layers and no assertion -> C4 FAIL (never a silent pass)
    b4 = copy.deepcopy(ginv); del b4['scene']['view_layers']
    gb4, fl4 = export_gen(b4, *load_eval(gd, 'gen'))
    fb4, _ = CF.check(fx, gb4, spec)
    t('known-bad: view layers not recorded -> flagged and C4 FAIL', bool(fb4['C4']) and fl4, fl4[:1])
    # known-bad 5: hide_render keyed Bezier on a control
    b5 = copy.deepcopy(ginv); b5['objects'][2]['anim']['fcurves'][1]['interp'] = ['BEZIER']
    gb5, _ = export_gen(b5, *load_eval(gd, 'gen'))
    fb5, _ = CF.check(fx, gb5, spec)
    t('known-bad: hide_render Bezier -> C3 FAIL', bool(fb5['C3']), fb5['C3'][:1])

    # known-bad 6: walnut built as exact smoothstep while FIX1 measured the auto-clamped-like shape -> C2 FAIL
    gch6 = gch.copy()
    for f in range(1, N + 1):
        gch6[f - 1, 2] = F.fade_value([(120, 140, 'exit')], f)
    gd6 = os.path.join(work, 'gdump-smooth')
    _write_eval(gd6, 'gen', gkeys, gmw, gcol, gpres, chans, gch6)
    gb6, _ = export_gen(ginv, *load_eval(gd6, 'gen'))
    fb6, _ = CF.check(fx, gb6, spec)
    t('known-bad: GEN smoothstep vs measured FIX1 (h 0.39) -> C2 FAIL', bool(fb6['C2']) and not fb6['C1'], fb6['C2'][:1])

    # ---- Unit 1 reference: real dumps, no dissolves -> empty groups -> PASS
    u1e = os.path.join(ROOT, 'unit1-build', 'proof', 'evaldump')
    u1f = os.path.join(ROOT, 'unit1-inventory', 'inv_method', 'dump-FIX1.json')
    u1g = os.path.join(ROOT, 'unit1-inventory', 'recheck_gen', 'dump-GEN.json')
    if all(os.path.exists(p) for p in (u1f, u1g, os.path.join(u1e, 'fix1.json'), os.path.join(u1e, 'gen.json'))):
        ufx, urep = export_fix1(json.load(open(u1f)), *load_eval(u1e, 'fix1'))
        usp = spec_draft(ufx)
        ugen, uflags = export_gen(json.load(open(u1g)), *load_eval(u1e, 'gen'), view_layers=['View Layer'])
        ufl, _ = CF.check(ufx, ugen, dict(usp, groups=usp['groups']))
        t('Unit 1 reference dumps: 0 fades, empty groups, check_fades PASS (view layer cli-asserted: old dump)',
          not usp['groups'] and not [r for r in urep['fades'] if r['cls'] == 'active'] and all(not v for v in ufl.values()),
          (urep['counts'], {k: v[:2] for k, v in ufl.items() if v}, uflags))
    else:
        t('Unit 1 reference dumps present', False)
    ok = all(res)
    print('SELFTEST export_fades_input %s %d/%d' % ('PASS' if ok else 'FAIL', sum(res), len(res)))
    shutil.rmtree(work, ignore_errors=True)
    return ok


if __name__ == '__main__':
    sys.exit(main(list(sys.argv)))
