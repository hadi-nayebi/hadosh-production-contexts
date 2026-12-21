#!/usr/bin/env python3
"""Planted tests for the content edit-ops (swap_asset, add_asset, add_object, add_object_state, retime_to_word,
camera_key) on a FRESH asset-free copy of the live scenes tree (Units 1-4 real ids from
plans/context/edit_ops_content_cases.json). Video-agnostic: paths from plans/context/structure.json.

Per case: copy base -> run the op CLI -> assert (a) only the intended files changed (sha of every file under scenes/),
(b) player.js resolveIncludes+resolveSequence under node still resolves (and the case's own probe holds), (c) the Python
twin (capture/scene_include.load) resolves, (d) object_continuity errors do not grow, (e) structure_gate evaluate() no
rule worse than base. Refusal cases assert the exit code and that NOTHING changed.

  python3 edit_ops/tests/test_content_ops.py [--sha <commit>] [--work <dir>] [--only name,...]
Writes nothing outside --work (default <scratch>/editops-content/test). No git writes, no publish.
"""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys, struct, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(HERE)
PLANS = os.path.abspath(os.path.join(OPS, '..', '..'))
CHECKS = os.path.join(PLANS, 'core', 'checks')
sys.path.insert(0, OPS); sys.path.insert(0, CHECKS)
import _content_helpers as H  # noqa: E402


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m); return m


MA = imp('migration_acceptance', os.path.join(CHECKS, 'migration_acceptance.py'))
OC = imp('object_continuity', os.path.join(CHECKS, 'object_continuity.py'))
SG = imp('structure_gate', os.path.join(CHECKS, 'structure_gate.py'))


def png(path, rgb):
    """tiny valid PNG (1x1) so swap/add have real distinct bytes."""
    raw = b'\x00' + bytes(rgb)
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    b = b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(b); return path


def extract(cfg, sha, dest):
    mirror = os.path.expanduser(cfg['mirror'])
    sysdir = os.path.dirname(cfg['repo_scenes'])
    if os.path.isfile(os.path.join(dest, '.complete')) and open(os.path.join(dest, '.complete')).read() == sha:
        return os.path.join(dest, 'system')
    shutil.rmtree(dest, ignore_errors=True); os.makedirs(dest)
    paths = [cfg['repo_scenes'], cfg['repo_capture'], sysdir + '/compiler/v2/player.js']
    a = subprocess.run(['git', '-C', mirror, 'archive', sha] + paths, capture_output=True, check=True).stdout
    subprocess.run(['tar', '-x', '-C', dest, '--exclude=*/scenes/assets/*', '--exclude=*.png', '--exclude=*.mp4',
                    '--exclude=*.wav', '--exclude=*.webp', '--exclude=*.jpg'], input=a, check=True)
    out = os.path.join(dest, 'system'); os.rename(os.path.join(dest, sysdir), out)
    open(os.path.join(dest, '.complete'), 'w').write(sha)
    return out


def snapshot(scenes):
    h = {}
    for d, _, fs in os.walk(scenes):
        for f in fs:
            p = os.path.join(d, f)
            h[os.path.relpath(p, scenes)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return h


def changed(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


class Ctx:
    def __init__(self, cfg, base_sys, work):
        self.cfg, self.base_sys, self.work = cfg, base_sys, work
        self.base_scenes = os.path.join(base_sys, 'scenes')
        self.base_snap = snapshot(self.base_scenes)
        self.base_js, err = MA.js_resolve(self.base_scenes, cfg, work)
        assert self.base_js, f'base player resolve failed: {err}'
        self.base_oc = self.oc(base_sys)
        g = SG.load_cfg(None); self.scope = SG.parse_units(g.get('gate_units', '1-4')); self.gcfg = g
        _, _, self.base_sg = SG.evaluate(self.base_scenes, g, self.scope)

    def oc(self, sysdir):
        spec = OC.resolve(self.cfg['root'], OC.reader_tree(sysdir))
        e, _ = OC.check(spec)
        return e

    def fresh(self, name):
        d = os.path.join(self.work, 'cases', name)
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        shutil.copytree(self.base_scenes, os.path.join(d, 'scenes'))
        for s in ('capture', 'compiler'):
            os.symlink(os.path.join(self.base_sys, s), os.path.join(d, s))
        return d

    def run(self, op, sysdir, *args):
        r = subprocess.run([sys.executable, os.path.join(OPS, op), '--tree', os.path.join(sysdir, 'scenes')] + list(args),
                           capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        return r.returncode, r.stdout + r.stderr

    def proofs(self, sysdir, base_snap=None):
        sc = os.path.join(sysdir, 'scenes'); out = {}
        js, err = MA.js_resolve(sc, self.cfg, self.work)
        out['player'] = (js is not None, err or 'resolves')
        try:
            MA.py_resolve(sc, self.cfg); out['twin'] = (True, 'resolves')
        except Exception as x:
            out['twin'] = (False, repr(x)[:300])
        e = self.oc(sysdir)
        new = [x for x in e if x not in self.base_oc]
        out['object_continuity'] = (not new, f'{len(e)} fail (base {len(self.base_oc)})' + ('; NEW: ' + ' | '.join(new[:3]) if new else ''))
        _, _, tot = SG.evaluate(sc, self.gcfg, self.scope)
        worse = SG.compare(tot, self.base_sg)
        out['structure_gate'] = (not worse, ('worse ' + ','.join(f'{r} {self.base_sg[r]}->{tot[r]}' for r in worse)) if worse else 'no-regress ' + json.dumps(tot))
        return js, out


def layer_node(js, nid):
    for L in js['layers']:
        stack = list(L['nodes'])
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                if n.get('id') == nid:
                    return L, n
                stack.extend(n.get('children') or [])
    return None, None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sha'); ap.add_argument('--work'); ap.add_argument('--only')
    ap.add_argument('--cases', default=os.path.join(PLANS, 'context', 'edit_ops_content_cases.json'))
    a = ap.parse_args()
    cfg = MA.load_cfg(); C = json.load(open(a.cases))
    work = os.path.abspath(os.path.expanduser(a.work or '~/workspace/scratch/u1u4lock/editops-content/test'))
    os.makedirs(work, exist_ok=True); os.environ['TMPDIR'] = work
    mirror = os.path.expanduser(cfg['mirror'])
    sha = a.sha or subprocess.run(['git', '-C', mirror, 'rev-parse', C['base_ref']], capture_output=True, text=True, check=True).stdout.strip()
    base_sys = extract(cfg, sha, os.path.join(work, 'base'))
    X = Ctx(cfg, base_sys, work)
    files = os.path.join(work, 'files')
    f1, f2, f3, f4 = (png(os.path.join(files, f'edop-{i}.png'), c) for i, c in
                      enumerate([(201, 17, 33), (17, 201, 33), (33, 17, 201), (99, 99, 1)]))
    results = []

    def record(name, ok, detail, status=None):
        results.append((name, status or ('PASS' if ok else 'FAIL'), detail)); print(f'[{results[-1][1]}] {name}: {detail}')

    def expect_change(name, d, before, want_prefixes, probe=None):
        ch = changed(before, snapshot(os.path.join(d, 'scenes')))
        extra = [c for c in ch if not any(c == w or c.startswith(w) for w in want_prefixes)]
        missing = [w for w in want_prefixes if not any(c == w or c.startswith(w) for c in ch)]
        js, pr = X.proofs(d)
        okp = all(v[0] for v in pr.values())
        pok, pdet = (probe(js) if (probe and js) else (True, ''))
        record(name, not extra and not missing and okp and pok,
               f'changed={ch}' + (f' EXTRA={extra}' if extra else '') + (f' MISSING={missing}' if missing else '')
               + ' | ' + '; '.join(f'{k}:{"ok" if v[0] else "FAIL"} {v[1][:160]}' for k, v in pr.items()) + (f' | probe: {pdet}' if pdet else ''))

    def expect_refuse(name, d, before, rc, out, code):
        ch = changed(before, snapshot(os.path.join(d, 'scenes')))
        last = [l for l in out.strip().split('\n') if l.startswith(('REFUSED', 'BLOCKED'))]
        record(name, rc == code and not ch, f'exit {rc} (want {code}), changed={ch}, {last[-1][:260] if last else out[-260:]}',
               status=('BLOCKED-by-B0.4' if code == 3 and rc == 3 and not ch else None))

    want = set(a.only.split(',')) if a.only else None
    sel = lambda n: want is None or n in want

    # ---- swap_asset
    if sel('swap_asset'):
        c = C['swap_unit']; d = X.fresh('swap_unit'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('swap_asset.py', d, '--asset', c['asset'], '--file', f1)
        def probe(js, aid=c['asset']):
            s = json.load(open(os.path.join(d, 'scenes', H.Tree(os.path.join(d, 'scenes')).asset_owner(aid))))['assets'][aid]
            return (s['sha256'] == H.sha256_file(f1) and os.path.isfile(os.path.join(d, 'scenes', s['src'])), f'{aid} -> {s["src"]}')
        if rc: record('swap_asset unit-owned', False, out[-400:])
        else:
            ow = H.Tree(os.path.join(d, 'scenes')).asset_owner(c['asset'])
            ent = json.load(open(os.path.join(d, 'scenes', ow)))['assets'][c['asset']]
            expect_change('swap_asset unit-owned', d, b, [ow, ent['src']], probe)
        c = C['swap_shared']; d = X.fresh('swap_shared_refused'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('swap_asset.py', d, '--asset', c['asset'], '--file', f2)
        expect_refuse('swap_asset shared without --shared refused', d, b, rc, out, 2)
        d = X.fresh('swap_shared_ok'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('swap_asset.py', d, '--asset', c['asset'], '--file', f2, '--shared')
        if rc: record('swap_asset shared with --shared', False, out[-400:])
        else:
            ow = H.Tree(os.path.join(d, 'scenes')).asset_owner(c['asset'])
            ent = json.load(open(os.path.join(d, 'scenes', ow)))['assets'][c['asset']]
            expect_change('swap_asset shared with --shared (owner ' + ow + ')', d, b, [ow, ent['src']])
        d = X.fresh('swap_dry'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('swap_asset.py', d, '--asset', C['swap_unit']['asset'], '--file', f1, '--dry-run')
        record('swap_asset --dry-run writes nothing', rc == 0 and not changed(b, snapshot(os.path.join(d, 'scenes'))), out.strip().split('\n')[-1][:200])

    # ---- add_asset
    if sel('add_asset'):
        c = C['add_asset_unit']; d = X.fresh('add_asset_unit'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('add_asset.py', d, '--id', c['id'], '--file', f3, '--owner', c['owner'],
                        '--reason', 'planted test: no registered asset carries these test bytes for this unit')
        if rc: record('add_asset unit', False, out[-400:])
        else: expect_change('add_asset unit', d, b, [H.Tree(os.path.join(d, 'scenes')).unit_files()[c['owner']], 'assets/' + c['owner'].lower() + '/'])
        d = X.fresh('add_asset_noreason'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('add_asset.py', d, '--id', c['id'], '--file', f3, '--owner', c['owner'])
        expect_refuse('add_asset without --reason refused', d, b, rc, out, 2)
        d = X.fresh('add_asset_dupbytes'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('add_asset.py', d, '--id', c['id'], '--file', f3, '--owner', c['owner'], '--reason', 'first copy of the planted test bytes here')
        b2 = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('add_asset.py', d, '--id', c['id'] + '-2', '--file', f3, '--owner', c['owner'], '--reason', 'second copy of the same bytes must be refused')
        expect_refuse('add_asset same bytes twice refused (reuse)', d, b2, rc, out, 2)
        c = C['add_asset_film']; d = X.fresh('add_asset_film'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('add_asset.py', d, '--id', c['id'], '--file', f4, '--owner', 'film',
                        '--reason', 'planted test: film-level asset with bytes no registered asset has')
        if rc: record('add_asset film (root, surgical)', False, out[-400:])
        else: expect_change('add_asset film (root, surgical)', d, b, [cfg['root'], 'assets/film/'])

    # ---- add_object (+ add_object_state on the same tree)
    if sel('add_object') or sel('add_object_state'):
        c = C['add_object']; d = X.fresh('add_object'); b = snapshot(os.path.join(d, 'scenes'))
        args = ['--id', c['id'], '--kind', c['kind'], '--state', f"{c['state']}={c['asset']}", '--default', c['state'],
                '--level', 'unit', '--unit', c['unit'], '--why', 'planted test: one identity for the twice token']
        rc, out = X.run('add_object.py', d, *args)
        ok_unwired = rc == 2 and not changed(b, snapshot(os.path.join(d, 'scenes')))
        rc2, out2 = X.run('add_object.py', d, *args, '--wire-root')
        ok_noadopt = rc2 == 2 and 'adopt' in out2 and not changed(b, snapshot(os.path.join(d, 'scenes')))
        record('add_object refuses without --wire-root / --adopt', ok_unwired and ok_noadopt, f'exits {rc},{rc2}; {out2.strip().splitlines()[-1][:200]}')
        rc, out = X.run('add_object.py', d, *args, '--wire-root', '--adopt')
        def probe(js):
            L, n = layer_node(js, c['probe_node'])
            return (bool(n) and n.get('asset') == c['asset'] and n.get('object_id') == c['id'], f"{c['probe_node']} asset={n and n.get('asset')} object_id={n and n.get('object_id')}")
        if rc: record('add_object (file + index + adopt)', False, out[-500:])
        else:
            od = 'objects/'
            expect_change('add_object (file + index + adopt)', d, b, [od + c['id'] + '.json', od + '_index.json', cfg['root'], c['unit_file']], probe)
            print('   ', out.strip().replace('\n', '\n    ')[:1200])
        if sel('add_object_state') and not rc:
            s = C['add_object_state']
            rc, out = X.run('add_asset.py', d, '--id', s['new_asset'], '--file', f4, '--owner', s['unit'],
                            '--reason', 'planted test: lit state of the twice token, no existing asset has it')
            b = snapshot(os.path.join(d, 'scenes'))
            rc, out = X.run('add_object_state.py', d, '--object', c['id'], '--state', s['state'], '--asset', s['new_asset'])
            if rc: record('add_object_state new state', False, out[-400:])
            else: expect_change('add_object_state new state', d, b, ['objects/' + c['id'] + '.json'])
            b = snapshot(os.path.join(d, 'scenes'))
            rc, out = X.run('add_object_state.py', d, '--object', c['id'], '--state', s['state'], '--node', s['node'], '--in', s['in'])
            def probe2(js):
                L, n = layer_node(js, s['node'])
                bt = [x for x in json.load(open(os.path.join(d, 'scenes', c['unit_file'])))['beats'] if x['id'] == s['in']][0]
                st = [x for x in bt['visual']['nodes'] if x.get('id') == s['node']][0]
                ok = bool(n) and n.get('asset') == s['new_asset'] and 'asset' not in st and st.get('object_state') == s['state']
                return ok, f"{s['node']} stored keys {[k for k in st if k in ('asset', 'object_id', 'object_state')]} -> player asset {n and n.get('asset')}"
            if rc: record('add_object_state node switch (object_state only)', False, out[-400:])
            else: expect_change('add_object_state node switch (object_state only)', d, b, [c['unit_file']], probe2)
            b = snapshot(os.path.join(d, 'scenes'))
            rc, out = X.run('add_object_state.py', d, '--object', 'u3-runabout', '--state', 'x', '--asset', s['new_asset'])
            expect_refuse('add_object_state on a root-inline object refused', d, b, rc, out, 2)

    # ---- retime_to_word
    if sel('retime_to_word'):
        c = C['retime']; d = X.fresh('retime'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('retime_to_word.py', d, '--in', c['in'], '--node', c['node'], '--track', c['track'],
                        '--key', str(c['key']), '--word', c['word'], '--offset', str(c['offset']))
        def probe(js):
            _, n0 = layer_node(X.base_js, c['node']); L, n1 = layer_node(js, c['node'])
            same = n0 is not None and json.dumps(n0.get('tracks'), sort_keys=True) == json.dumps(n1.get('tracks'), sort_keys=True)
            u = json.load(open(os.path.join(d, 'scenes', c['unit_file'])))
            k = [x for x in u['beats'] if x['id'] == c['in']][0]['visual']['nodes']
            k = [x for x in k if x['id'] == c['node']][0]['tracks'][c['track']][c['key']]
            if not same:
                # resolved values may differ only by the dict-form wrapper; compare played times + values
                def tv(n): return [[x['at'], x['value']] if isinstance(x, dict) else x[:2] for x in n['tracks'][c['track']]]
                same = tv(n0) == tv(n1)
            return (same and k['at'][0] == '@' + c['word'].rsplit('.w', 1)[0], f'stored at={k["at"]} word={k.get("word")}; resolved keys identical to base={same}')
        if rc: record('retime_to_word (key -> word pointer, frame-identical)', False, out[-400:])
        else: expect_change('retime_to_word (key -> word pointer, frame-identical)', d, b, [c['unit_file']], probe)
        d = X.fresh('retime_literal'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('retime_to_word.py', d, '--in', c['in'], '--node', c['node'], '--track', c['track'],
                        '--key', str(c['key']), '--word', c['word'], '--at', str(c['film_literal']))
        expect_refuse('retime_to_word film-second literal refused', d, b, rc, out, 2)

    # ---- camera_key
    if sel('camera_key'):
        c = C['camera']; d = X.fresh('camera'); b = snapshot(os.path.join(d, 'scenes'))
        rc, out = X.run('camera_key.py', d, '--camera', c['camera'], '--beat', c['beat'], '--offset', str(c['offset']), '--scale', '1.05')
        expect_refuse('camera_key on a beat pointer', d, b, rc, out, 3)

    print('\nSUMMARY base', sha[:11])
    for n, s, _ in results:
        print(f'  {s:16s} {n}')
    rep = os.path.join(work, 'REPORT.json')
    json.dump({'base': sha, 'results': [{'case': n, 'status': s, 'detail': dt} for n, s, dt in results]}, open(rep, 'w'), indent=1)
    print('report', rep)
    return 1 if any(s == 'FAIL' for _, s, _ in results) else 0


if __name__ == '__main__':
    sys.exit(main())
