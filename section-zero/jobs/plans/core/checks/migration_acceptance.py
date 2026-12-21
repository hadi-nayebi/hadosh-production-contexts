#!/usr/bin/env python3
"""Migration acceptance test: is the one-file-per-unit form atomic for split / insert / move edits?

Video-agnostic. Every id (beats, nodes, units) is an argument or comes from a case file; paths come from
the per-video structure config (plans/context/structure.json: root, unit_file).

On a COPY of a migrated scenes tree it runs one edit per case and proves it:
  (a) files: the diff touches only the owning unit file (list files, byte and line deltas)
  (b) timing: scene_sequence.resolve before vs after: every resolved time after the edit point shifted by
      exactly the added duration (1e-6), everything before unchanged, nothing else changed; legacy picture
      (timing.src windows) mapped the same way; anything that had to be hand-cut is reported
  (c) player: compiler/v2/player.js MuseScene.resolveIncludes + resolveSequence under node, same proof,
      new beats present with the expected starts, no compiler edit
  (d) structure_gate evaluate() edited vs unedited copy: no rule worse, S1/S2 = 0

Cases:  split  (beat, cut_s beat-local, pause_s, new_id)   -> new beat + new audio asset entry (TEST FIXTURE:
               same wav path, flagged _test_fixture) + pause_after_s on the first half; anchors
               ["@B", off>=cut] and ["@B","beat_end"] move to the new beat; words onset>=cut move too.
        insert (after, new_id, hold_s)                     -> silent hold_s beat, scene of the previous beat
        move   (beat, node, dx, dy)                         -> one node's box in one beat layer

Usage:
  migration_acceptance.py --tree <scenes_dir> --work <dir> --cases <cases.json> [--only split,insert,move]
  migration_acceptance.py --selftest      (runs the three cases from the per-video case file; writes the report)
No publishing, no git, nothing outside --work and --report.
"""
import argparse, copy, filecmp, importlib.util, json, math, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, '..', '..'))
EPS = 1e-6


# ------------------------------------------------------------------ io
def load_cfg(p=None):
    p = p or os.path.join(PLANS, 'context', 'structure.json')
    c = json.load(open(p))
    for k, v in list(c.items()):
        if isinstance(v, str) and v.startswith('~'):
            c[k] = os.path.expanduser(v)
    return c


def jstyle(path):
    raw = open(path, encoding='utf-8').read()
    obj = json.loads(raw)
    for ind in (1, 2, None, 4, 0):
        for ea in (False, True):
            s = json.dumps(obj, indent=ind, ensure_ascii=ea)
            if s == raw or s + '\n' == raw:
                return obj, {'indent': ind, 'ensure_ascii': ea, 'nl': s != raw}
    raise SystemExit(f'{path}: no json style reproduces its bytes; refusing to rewrite it')


def jwrite(path, obj, st):
    s = json.dumps(obj, indent=st['indent'], ensure_ascii=st['ensure_ascii'])
    open(path, 'w', encoding='utf-8').write(s + ('\n' if st['nl'] else ''))


def imp(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def copy_tree(src_scenes, dst):
    """dst/scenes = real copy; capture, compiler, tools = symlinks to the source tree's siblings."""
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    shutil.copytree(src_scenes, os.path.join(dst, 'scenes'), symlinks=True,
                    ignore=shutil.ignore_patterns('assets'))
    par = os.path.dirname(os.path.abspath(src_scenes))
    for s in ('capture', 'compiler', 'tools'):
        p = os.path.join(par, s)
        if os.path.exists(p):
            os.symlink(os.path.realpath(p), os.path.join(dst, s))
    return os.path.join(dst, 'scenes')


# ------------------------------------------------------------------ unit lookup
class Tree:
    def __init__(self, scenes, cfg):
        self.scenes, self.cfg = scenes, cfg

    def unit_path(self, uid):
        nn = re.sub(r'\D', '', uid).zfill(2)
        return os.path.join(self.scenes, self.cfg['unit_file'].format(nn=nn))

    def find_beat(self, bid):
        d = os.path.join(self.scenes, os.path.dirname(self.cfg['unit_file']))
        for f in sorted(os.listdir(d)):
            if not re.fullmatch(os.path.basename(self.cfg['unit_file']).replace('{nn}', r'\d+'), f):
                continue
            p = os.path.join(d, f); u = json.load(open(p))
            for i, b in enumerate(u.get('beats', [])):
                if b.get('id') == bid:
                    return p, i
        raise SystemExit(f'beat {bid} is in no unit file')


def walk_anchor(v, fn):
    """apply fn to every ["@B..", off] pair in place-returning copy."""
    if isinstance(v, list):
        if len(v) == 2 and isinstance(v[0], str) and v[0].startswith('@') and (isinstance(v[1], (int, float)) or v[1] == 'beat_end'):
            return fn(v)
        return [walk_anchor(x, fn) for x in v]
    if isinstance(v, dict):
        return {k: walk_anchor(x, fn) for k, x in v.items()}
    return v


# ------------------------------------------------------------------ edits (all inside the owning unit file)
def edit_split(tree, c, log):
    bid, cut, pause, nid = c['beat'], float(c['cut_s']), float(c['pause_s']), c['new_id']
    path, i = tree.find_beat(bid)
    u, st = jstyle(path)
    b = u['beats'][i]; tm = b['timing']
    places = []
    # 1 timing
    t1, t2 = {k: v for k, v in tm.items() if k != 'pause_after_s'}, {}
    if 'src' in tm:
        a0, a1 = tm['src']; t1['src'] = [a0, round(a0 + cut, 6)]; t2['src'] = [round(a0 + cut, 6), a1]
        places.append(f'{bid}.timing.src[1] and {nid}.timing.src: legacy source window re-cut by hand (source-clock literal)')
        if 'dur_s' in tm:
            t1['dur_s'] = cut; t2['dur_s'] = round(tm['dur_s'] - cut, 6)
    elif 'dur_s' in tm or 'hold_s' in tm:
        k = 'dur_s' if 'dur_s' in tm else 'hold_s'; t1[k] = cut; t2[k] = round(tm[k] - cut, 6)
    else:
        raise SystemExit(f'split: beat {bid} uses lead_s/take timing; splitting needs two takes (not covered)')
    if 'pause_after_s' in tm:
        t2['pause_after_s'] = tm['pause_after_s']
    t1['pause_after_s'] = pause
    b['timing'] = t1
    if 'src' in b and isinstance(b['src'], str) is False and b.get('src') == tm.get('src'):
        b['src'] = t1['src']
    nb = {'id': nid, 'unit': b['unit'], 'scene_id': b.get('scene_id'),
          '_test_fixture': 'migration_acceptance split case; not a real beat',
          'written': {'narration': '(second half of ' + bid + ')'}, 'timing': t2}
    if b.get('visual', {}).get('layers'):
        nb['visual'] = {'layers': copy.deepcopy(b['visual']['layers'])}
    # 2 beat-local nodes after the cut
    bn = (b.get('visual') or {}).get('nodes') or []
    if any(isinstance((n.get('time') or [0])[0], (int, float)) and n['time'][0] >= cut for n in bn):
        places.append(f'{bid}.visual.nodes starting after the cut: must be moved to {nid} by hand (not done)')
    # 3 words
    if isinstance(b.get('words'), list):
        keep = [w for w in b['words'] if w.get('onset_s', 0) < cut]; mv = [w for w in b['words'] if w.get('onset_s', 0) >= cut]
        if mv:
            ren = {}
            for k, w in enumerate(mv, 1):
                ren[w['id']] = f'{nid}.w{k:02d}'; w['id'] = ren[w['id']]; w['onset_s'] = round(w['onset_s'] - cut, 6)
            b['words'] = keep; nb['words'] = mv
            places.append(f'{len(mv)} words moved {bid}->{nid} (onset - cut), ids renamed')
    u['beats'].insert(i + 1, nb)
    # 4 audio: first half gets len, second half = new clip on a TEST FIXTURE asset entry
    for run, clips in u.get('audio_runs', {}).items():
        for j, cl in enumerate(list(clips)):
            if cl.get('beat') != bid:
                continue
            nar = cl.get('voices') is not None
            at = float(cl.get('at', 0))
            def onset(aid):
                return u['assets'][aid]['speech_s'][0] if nar else 0.0
            def cutf(aid, ss):   # file time at beat-local cut
                return round(cut - (at - (onset(aid) - ss)), 6)
            ss = float(cl.get('sourceStart', 0)); cf = cutf(cl['asset'], ss)
            if cf <= ss:
                continue   # clip starts after the cut: belongs wholly to the new beat (move by hand)
            a = u['assets'][cl['asset']]; fid = cl['asset'] + '.' + nid + '-fixture'
            fx = dict(a); fx['_test_fixture'] = (f'migration_acceptance: copy of {cl["asset"]} wav path; a real split '
                                                 'regenerates the second half as its own take')
            if 'speech_s' in a:
                fx['speech_s'] = [cf, a['speech_s'][1]]
            u['assets'][fid] = fx
            ncl = {'id': cl['id'] + '-' + nid.split('.')[-1], 'asset': fid, 'gain': cl.get('gain'),
                   'why': 'migration_acceptance split fixture', 'beat': nid, 'sourceStart': cf, 'at': 0.0}
            cl['len'] = round(cf - ss, 6)
            if nar:
                nv = {}
                for k, v in cl['voices'].items():
                    if not v:
                        nv[k] = v; continue
                    o = {'asset': v} if isinstance(v, str) else dict(v)
                    vss = float(o.get('sourceStart', ss)); vcf = cutf(o['asset'], vss)
                    if o['asset'] == cl['asset']:
                        nv[k] = {'asset': fid, 'sourceStart': cf}
                    else:
                        vf = o['asset'] + '.' + nid + '-fixture'; vx = dict(u['assets'][o['asset']]); vx['_test_fixture'] = fx['_test_fixture']
                        if 'speech_s' in vx: vx['speech_s'] = [vcf, vx['speech_s'][1]]
                        u['assets'][vf] = vx; nv[k] = {'asset': vf, 'sourceStart': vcf}
                    o['len'] = round(vcf - vss, 6); cl['voices'][k] = o
                ncl['voices'] = nv
            clips.insert(j + 1, ncl)
            places.append(f'audio: {cl["id"]}.len (+ each voice variant len) set; new clip {ncl["id"]} + asset entry {fid} (TEST FIXTURE)')
    # 5 anchors anywhere in this unit file
    moved = [0, 0]
    def fn(v):
        if v[0] != '@' + bid:
            return v
        if v[1] == 'beat_end':
            moved[1] += 1; return ['@' + nid, 'beat_end']
        if v[1] >= cut - EPS:
            moved[0] += 1; return ['@' + nid, round(v[1] - cut, 6)]
        return v
    for k in list(u.keys()):
        u[k] = walk_anchor(u[k], fn)
    places.append(f'anchors moved @{bid}->@{nid}: {moved[0]} offsets>=cut (off-cut), {moved[1]} beat_end')
    # 6 scene / unit ranges
    for s in u.get('scenes', []):
        if s.get('beats') and s['beats'][-1] == bid:
            s['beats'][-1] = nid; places.append(f'scene {s["id"]}.beats end {bid}->{nid}')
    for x in u.get('unit', []):
        if x.get('beats') and x['beats'][-1] == bid:
            x['beats'][-1] = nid; places.append(f'unit {x["id"]}.beats end {bid}->{nid}')
    jwrite(path, u, st)
    log['places'] = places
    return {'point_beat': bid, 'point_local': cut, 'd': pause, 'new': {nid: ('after', bid)}, 'edited_beats': [bid, nid]}


def edit_insert(tree, c, log):
    after, nid, hold = c['after'], c['new_id'], float(c['hold_s'])
    path, i = tree.find_beat(after)
    u, st = jstyle(path)
    pb = u['beats'][i]
    nb = {'id': nid, 'unit': pb['unit'], 'scene_id': pb.get('scene_id'),
          '_test_fixture': 'migration_acceptance insert case: silent hold beat', 'timing': {'hold_s': hold}}
    u['beats'].insert(i + 1, nb)
    places = [f'beats[] insert {nid} after {after} (scene_id {pb.get("scene_id")})']
    for s in u.get('scenes', []):
        if s.get('beats') and s['beats'][-1] == after:
            s['beats'][-1] = nid; places.append(f'scene {s["id"]}.beats end {after}->{nid}')
    jwrite(path, u, st)
    log['places'] = places
    return {'point_beat': after, 'point_local': 'end', 'd': hold, 'new': {nid: ('after', after)}, 'edited_beats': [nid]}


def edit_move(tree, c, log):
    bid, node, dx, dy = c['beat'], c['node'], float(c.get('dx', 0)), float(c.get('dy', 0))
    path, i = tree.find_beat(bid)
    u, st = jstyle(path)
    hit = []
    def visit(ns):
        for n in ns or []:
            if n.get('id') == node:
                bx = n['box']; num = lambda v: int(v) if float(v).is_integer() else round(v, 6)
                bx[0] = num(bx[0] + dx) if bx[0] is not None else bx[0]
                bx[1] = num(bx[1] + dy) if bx[1] is not None else bx[1]; hit.append(n)
            visit(n.get('children'))
    visit((u['beats'][i].get('visual') or {}).get('nodes'))
    if len(hit) != 1:
        raise SystemExit(f'move: node {node} found {len(hit)}x in beat {bid}')
    jwrite(path, u, st)
    log['places'] = [f'{bid}.visual.nodes[{node}].box x+{dx} y+{dy}']
    return {'point_beat': None, 'd': 0.0, 'new': {}, 'edited_beats': [], 'node': node, 'beat': bid}


EDITS = {'split': edit_split, 'insert': edit_insert, 'move': edit_move}


# ------------------------------------------------------------------ proofs
def file_diff(a, b):
    out = []
    for root, dirs, files in os.walk(b):
        for f in files:
            pb = os.path.join(root, f); rel = os.path.relpath(pb, b); pa = os.path.join(a, rel)
            if os.path.islink(pb):
                continue
            if not os.path.exists(pa):
                out.append({'file': rel, 'status': 'added', 'bytes': os.path.getsize(pb)})
            elif not filecmp.cmp(pa, pb, shallow=False):
                r = subprocess.run(['diff', pa, pb], capture_output=True, text=True).stdout.splitlines()
                out.append({'file': rel, 'status': 'modified', 'bytes_before': os.path.getsize(pa),
                            'bytes_after': os.path.getsize(pb), 'bytes_delta': os.path.getsize(pb) - os.path.getsize(pa),
                            'lines_removed': sum(1 for l in r if l.startswith('< ')),
                            'lines_added': sum(1 for l in r if l.startswith('> '))})
    for root, dirs, files in os.walk(a):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), a)
            if not os.path.lexists(os.path.join(b, rel)):
                out.append({'file': rel, 'status': 'deleted'})
    return out


def py_resolve(scenes, cfg):
    """scene_include.load = include join + scene_sequence.resolve (the loader resolves once)."""
    cap = os.path.realpath(os.path.join(os.path.dirname(scenes), 'capture'))
    for m in ('scene_include', 'scene_sequence'):
        sys.modules.pop(m, None)
    sys.path.insert(0, cap)
    try:
        inc = imp('scene_include', os.path.join(cap, 'scene_include.py'))
        return inc.load(os.path.join(scenes, cfg['root']))
    finally:
        sys.path.remove(cap)


JS = r"""
const fs=require('fs'),path=require('path');
const [playerJs,root,out]=process.argv.slice(2);
global.window=global; global.location={href:'https://local.test/scenes/x.json'};
global.document={createElement:()=>({style:{}}),createElementNS:()=>({style:{},setAttribute(){},append(){}}),body:{append(){}},head:{append(){}}};
eval(fs.readFileSync(playerJs,'utf8'));
const MS=window.MuseScene;
(async()=>{const dir=path.dirname(path.resolve(root));const href='https://local.test/scenes/'+path.basename(root);
 const get=async u=>JSON.parse(fs.readFileSync(path.join(dir,decodeURIComponent(new URL(u).pathname).replace(/^\/scenes\//,'')),'utf8'));
 let s=await MS.resolveIncludes(JSON.parse(fs.readFileSync(root,'utf8')),href,get);
 s=MS.resolveSequence(s);
 const seq=(s.sequence||{})._beats||[];
 fs.writeFileSync(out,JSON.stringify({beats:s.beats.map(b=>({id:b.id,start:b.start,end:b.end,scene:b._scene})),
   duration:s.duration,units:(s.units||[]).map(u=>({id:u.id,start:u.start,end:u.end})),
   scenes:(s.scenes||[]).map(x=>({id:x.id,start:x.start,end:x.end})),
   audio:(s.audio||[]).map(c=>({id:c.id,time:c.time,voices:c.voices})),seq:seq,layers:s._layers||[]}));
})().catch(e=>{console.log('ERR',e.message);process.exit(1)});
"""


def js_resolve(scenes, cfg, work):
    pj = os.path.join(os.path.dirname(scenes), 'compiler', 'v2', 'player.js')
    jsf = os.path.join(work, '_resolve.js'); open(jsf, 'w').write(JS)
    out = os.path.join(work, '_player_' + os.path.basename(os.path.dirname(scenes)) + '.json')
    r = subprocess.run(['node', jsf, pj, os.path.join(scenes, cfg['root']), out], capture_output=True, text=True)
    if r.returncode:
        return None, (r.stdout + r.stderr)[-600:]
    return json.load(open(out)), None


def lkey(L):
    return 'unit:' + L['unit'] if 'unit' in L else ('scene:' + L['scene'] if 'scene' in L else 'beat:' + L.get('beat', '?'))


def flat(v, p, out):
    if isinstance(v, dict):
        for k, x in v.items():
            flat(x, p + '/' + str(k), out)
    elif isinstance(v, list):
        ids = [x.get('id') for x in v if isinstance(x, dict)]
        if v and len(ids) == len(v) and all(ids) and len(set(ids)) == len(ids):
            for x in v:
                flat(x, p + '/' + x['id'], out)
        else:
            for i, x in enumerate(v):
                flat(x, p + f'[{i}]', out)
    else:
        out[p] = v
    return out


def timemap(R, player):
    """the timing surface: beats, units, scenes, clips, seq, layers (S + nodes), duration."""
    o = {}
    if player:
        flat({'beats': R['beats'], 'units': R['units'], 'scenes': R['scenes'], 'audio': R['audio'], 'seq': R['seq'],
              'duration': R['duration']}, '', o)
        layers = R['layers']
    else:
        flat({'beats': [{'id': b['id'], 'start': b['start'], 'end': b['end']} for b in R['beats']],
              'units': [{'id': u['id'], 'start': u.get('start'), 'end': u.get('end')} for u in R['units']],
              'audio': [{'id': c['id'], 'time': c.get('time'), 'voices': c.get('voices')} for c in R['audio']],
              'seq': R['sequence']['_beats'], 'duration': R['duration'], 'music': R.get('music')}, '', o)
        layers = R.get('_layers', [])
    for L in layers:
        k = '/layers/' + lkey(L)
        o[k + '/S'] = L['S']; o[k + '/dur'] = L['dur']
        flat(L['nodes'], k + '/nodes', o)
    return o


def film_point(beats_before, info):
    if not info.get('point_beat'):
        return None
    b = next(x for x in beats_before if x['id'] == info['point_beat'])
    return b['end'] if info['point_local'] == 'end' else b['start'] + info['point_local']


def classify(before, after, info, beats_b):
    """every leaf: same | shifted by d (film value >= edit point) | edit-local (edited/new beat) | OTHER (fail)."""
    d, P = info['d'], film_point(beats_b, info)
    edited = info['edited_beats']
    res = {'same': 0, 'shifted': 0, 'edit_local': [], 'other': [], 'added': [], 'removed': [], 'container_grew': [],
           'shifted_preroll': [], 'twin_beat_end': []}
    lS = {k[:-2]: v for k, v in before.items() if k.endswith('/S') and k.startswith('/layers/')}
    lc = info.get('local_clips', set())
    def is_local(k):
        return any(re.search(r'/(beats|seq|scenes)/' + re.escape(e) + r'(/|$)', k) or ('/layers/beat:' + e + '/') in k
                   for e in edited) or any(k.startswith('/audio/' + c + '/') for c in lc)
    for k in sorted(set(before) | set(after)):
        if k not in after:
            res['removed'].append(k); continue
        if k not in before:
            res['added'].append(k); continue
        x, y = before[k], after[k]
        if x == y or (isinstance(x, float) and isinstance(y, (int, float)) and abs(x - y) <= EPS):
            res['same'] += 1; continue
        if info.get('node') and ('/nodes/' + info['node'] + '/') in k and ('/beat:' + info['beat'] + '/') in k:
            res['edit_local'].append([k, x, y]); continue
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            if abs((y - x) - d) <= EPS and d:
                # film value of this leaf
                m = re.match(r'(/layers/[^/]+)/nodes', k)
                fv = x + (lS.get(m.group(1), 0) if m else 0)
                if k.endswith('/S'): fv = x
                if re.match(r'/layers/(scene|unit):[^/]+/dur$', k):
                    S0 = before.get(k[:-4] + '/S')
                    if S0 is not None and S0 - EPS <= P <= S0 + x + EPS:
                        res['container_grew'].append([k, x, y]); continue
                if P is not None and fv >= P - 1e-4:
                    res['shifted'] += 1; continue
                if P is not None:
                    res['shifted_preroll'].append([k, x, y, round(fv, 6)]); continue
            # python twin leaves ["@B", "beat_end"] half-resolved: [B start - zero, "beat_end"]
            sib = k[:-3] + '[1]' if k.endswith('[0]') else None
            if sib and before.get(sib) == 'beat_end':
                res['twin_beat_end'].append([k, x, y]); continue
        (res['edit_local'] if is_local(k) else res['other']).append([k, x, y])
    return res


def legacy_map(seq_b, seq_a, info, beats_b, step=0.05):
    """source time t -> film time where the legacy picture shows t (first beat whose src window holds t)."""
    def F(seq, t):
        for e in seq:
            s = e.get('src')
            if s and s[0] - EPS <= t < s[1] - EPS:
                return e['S'] + (t - s[0])
        return None
    d, P = info['d'], film_point(beats_b, info)
    srcs = [e['src'] for e in seq_b if e.get('src')]
    if not srcs:
        return {'checked': 0}
    lo, hi = min(s[0] for s in srcs), max(s[1] for s in srcs)
    bad, n = [], 0
    t = lo + step / 3
    while t < hi:
        fb, fa = F(seq_b, t), F(seq_a, t)
        if fb is not None:
            n += 1
            exp = fb + (d if P is not None and fb >= P - EPS else 0)
            if fa is None or abs(fa - exp) > EPS:
                bad.append([round(t, 4), fb, fa, exp])
        t += step
    return {'checked': n, 'bad': len(bad), 'bad_first': bad[:5]}


def content_blank(seq, F):
    for i, e in enumerate(seq):
        if F < e['S'] + e['dur'] or i == len(seq) - 1:
            if F < e['S'] and i > 0:
                continue
            return not e.get('src')
    return True


def gate(scenes, cfg, base_scenes):
    g = imp('structure_gate_mod', os.path.join(HERE, 'structure_gate.py'))
    gc = g.load_cfg(None)
    scope = g.parse_units(gc.get('gate_units', '1-4'))
    _, _, tb = g.evaluate(base_scenes, gc, scope)
    _, _, ta = g.evaluate(scenes, gc, scope)
    worse = g.compare(ta, tb)
    return {'base': tb, 'edited': ta, 'worse': worse, 'S1': ta.get('S1'), 'S2': ta.get('S2'),
            'pass': not worse and ta.get('S1') == 0 and ta.get('S2') == 0}


# ------------------------------------------------------------------ driver
def run_case(name, c, base_scenes, work, cfg, base_res):
    t0 = time.time()
    cs = copy_tree(base_scenes, os.path.join(work, name))
    log = {'case': name, 'args': c}
    info = EDITS[c['kind']](Tree(cs, cfg), c, log)
    # (a)
    fd = file_diff(base_scenes, cs)
    unit_rel = os.path.relpath(Tree(cs, cfg).find_beat(c.get('beat') or c.get('after'))[0], cs)
    others = [f for f in fd if f['file'] != unit_rel]
    log['a_files'] = {'changed': fd, 'owning_unit_file': unit_rel, 'others': others, 'pass': not others and len(fd) == 1}
    # (a2) dependents (anatomy a5 N1, 2026-12-21): one-file locality is not enough. A changed node whose dependents
    # (baked overlays sharing its key times over its box, $ref/anchor/keyed-override consumers) stay untouched has
    # come apart in two places, e.g. u2-twice-token-b014 moved while u2-twice-pulse-b014 stays behind.
    if c.get('node'):
        dep = imp('dependents', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dependents.py'))
        lb = dep.left_behind(base_scenes, cs, c['node'])
        log['a2_dependents'] = {'node': c['node'], 'found': dep.find(base_scenes, c['node']), 'left_behind': lb, 'pass': not lb}
    else:
        log['a2_dependents'] = {'pass': True, 'note': 'no node edit'}
    # (b) python
    pyb, jsb = base_res
    pya = py_resolve(cs, cfg)
    info['local_clips'] = {c['id'] for c in pya['audio'] if c.get('beat') in info['edited_beats']}
    bb = [{'id': b['id'], 'start': b['start'], 'end': b['end']} for b in pyb['beats']]
    cl = classify(timemap(pyb, False), timemap(pya, False), info, bb)
    lm = legacy_map(pyb['sequence']['_beats'], pya['sequence']['_beats'], info, bb)
    newb = {b['id']: b for b in pya['beats'] if b['id'] in info['new']}
    exp = {}
    for nid, (_, prev) in info['new'].items():
        pa = next(b for b in pya['beats'] if b['id'] == prev); exp[nid] = pa['end']
    starts_ok = all(abs(newb[n]['start'] - exp[n]) <= EPS for n in exp) and len(newb) == len(exp)
    blank = []
    for n in info['new']:
        b = newb[n]; mid = (b['start'] + b['end']) / 2
        if content_blank(pya['sequence']['_beats'], mid):
            blank.append(n)
    hand = [p for p in log['places'] if 'by hand' in p]
    log['b_python'] = {'same': cl['same'], 'shifted': cl['shifted'], 'edit_local': len(cl['edit_local']),
                       'other': cl['other'][:40], 'other_n': len(cl['other']), 'added': len(cl['added']),
                       'removed': cl['removed'][:20], 'legacy_map': lm, 'new_beat_starts_ok': starts_ok,
                       'legacy_picture_blank_in_new_beat': blank, 'hand_cut': hand,
                       'edit_local_sample': cl['edit_local'][:12], 'container_grew': cl['container_grew'],
                       'shifted_preroll': cl['shifted_preroll'], 'twin_beat_end': len(cl['twin_beat_end']),
                       'pass_by_calculation': not cl['other'] and not cl['removed'] and lm.get('bad', 0) == 0 and starts_ok}
    # (c) player
    ja, err = js_resolve(cs, cfg, work)
    if ja is None:
        log['c_player'] = {'pass': False, 'error': err}
    else:
        jbb = [{'id': b['id'], 'start': b['start'], 'end': b['end']} for b in jsb['beats']]
        jc = classify(timemap(jsb, True), timemap(ja, True), info, jbb)
        jl = legacy_map(jsb['seq'], ja['seq'], info, jbb)
        jn = {b['id']: b for b in ja['beats'] if b['id'] in info['new']}
        jexp = {n: next(b for b in ja['beats'] if b['id'] == prev)['end'] for n, (_, prev) in info['new'].items()}
        jstarts = {n: [jn.get(n, {}).get('start'), jexp[n]] for n in jexp}
        bpy = {b['id']: (b['start'], b['end']) for b in pyb['beats']}
        twin_base = [b['id'] for b in jsb['beats'] if b['id'] in bpy and (abs(bpy[b['id']][0] - b['start']) > EPS or abs(bpy[b['id']][1] - b['end']) > EPS)]
        ok = all(v[0] is not None and abs(v[0] - v[1]) <= EPS for v in jstarts.values())
        # python twin agreement on beat starts
        pyst = {b['id']: (b['start'], b['end']) for b in pya['beats']}
        twin_all = [b['id'] for b in ja['beats'] if b['id'] in pyst and (abs(pyst[b['id']][0] - b['start']) > EPS or abs(pyst[b['id']][1] - b['end']) > EPS)]
        twin = [x for x in twin_all if x not in twin_base and x not in info['new']]   # new drift only
        log['twin_preexisting'] = {'n': len(twin_base), 'first': twin_base[:3],
                                   'first_delta_s': (lambda f: round(next(b['start'] for b in jsb['beats'] if b['id'] == f) - bpy[f][0], 6) if f else None)(twin_base[0] if twin_base else None)}
        log['c_player'] = {'new_beat_starts': jstarts, 'new_beats_scene': {n: jn.get(n, {}).get('scene') for n in exp},
                           'same': jc['same'], 'shifted': jc['shifted'], 'edit_local': len(jc['edit_local']),
                           'other': jc['other'][:40], 'other_n': len(jc['other']), 'removed': jc['removed'][:20],
                           'legacy_map': jl, 'python_twin_new_mismatch': twin, 'container_grew': jc['container_grew'],
                           'shifted_preroll': jc['shifted_preroll'], 'edit_local_sample': jc['edit_local'][:12],
                           'pass': ok and not jc['other'] and not jc['removed'] and jl.get('bad', 0) == 0 and not twin}
    # (d)
    log['d_gate'] = gate(cs, cfg, base_scenes)
    log['seconds'] = round(time.time() - t0, 1)
    log['verdict'] = 'PASS' if (log['a_files']['pass'] and log['a2_dependents']['pass'] and log['b_python']['pass_by_calculation'] and log['c_player'].get('pass')
                                and log['d_gate']['pass'] and not hand and not blank) else 'FAIL'
    return log


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--tree'); ap.add_argument('--work'); ap.add_argument('--cases'); ap.add_argument('--only')
    ap.add_argument('--config'); ap.add_argument('--report'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    cfg = load_cfg(a.config)
    cases_p = a.cases or os.path.join(PLANS, 'context', 'migration_acceptance.json')
    cases = json.load(open(cases_p))
    tree = os.path.expanduser(a.tree or cases['tree']); work = os.path.expanduser(a.work or cases['work'])
    os.makedirs(work, exist_ok=True); os.environ['TMPDIR'] = os.path.join(work, 'tmp'); os.makedirs(os.environ['TMPDIR'], exist_ok=True)
    base = copy_tree(tree, os.path.join(work, 'base'))
    base_res = (py_resolve(base, cfg), js_resolve(base, cfg, work)[0])
    only = set(a.only.split(',')) if a.only else None
    logs = []
    for name, c in cases['cases'].items():
        if only and name not in only:
            continue
        L = run_case(name, c, base, work, cfg, base_res); logs.append(L)
        print(json.dumps({'case': name, 'verdict': L['verdict'], 'a': L['a_files']['pass'], 'b': L['b_python']['pass_by_calculation'],
                          'c': L['c_player'].get('pass'), 'd': L['d_gate']['pass'], 'deps_left': [x['id'] for x in L['a2_dependents'].get('left_behind', [])], 'hand': L['b_python']['hand_cut'],
                          'blank': L['b_python']['legacy_picture_blank_in_new_beat'], 's': L['seconds']}))
    out = a.report or cases.get('report_json')
    if out:
        json.dump(logs, open(os.path.expanduser(out), 'w'), indent=1, default=str)
    return 0 if all(L['verdict'] == 'PASS' for L in logs) else 1


if __name__ == '__main__':
    sys.exit(main())
