"""Tests for kit/chunk_scope.py (KIT-CHUNK-SCOPED-BUILD-2: scope BY OWNER). Plain Python, seconds, hermetic: synthetic
specs for every rule, temp dirs for every write; the live Unit 3 / Unit 2 specs are only READ (integration cases).
Run: python3 kit/test_chunk_scope.py      (registered in kit/ci.py CHECKS as 'chunk-scope', film tier)
Case ids (cs-...) are literals the claim manifest points at."""
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import chunk_scope as C  # noqa: E402

FAIL = []


def ok(case, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + case + (' -- ' + str(detail)[:300] if detail and not cond else ''))
    if not cond:
        FAIL.append(case)


def refuses(case, fn, must):
    try:
        fn()
    except C.ScopeError as e:
        ok(case, re.search(must, str(e)) is not None, 'wrong reason: %s' % str(e)[:300]); return
    except Exception as e:                                            # a crash is not a refusal by name
        ok(case, False, 'crashed instead of refusing: %r' % e); return
    ok(case, False, 'did not refuse')


# ------------------------------------------------------------------ synthetic unit: 2 map arrows, 1 history rod,
# 2 leaders; galleon arrow drawn late (skipped in 1-100), canoe arrow drawn early (kept).
SPANS = {'Vector | galleon': [[500, 900]], 'Length | galleon': [[500, 900]], 'Head | galleon': [[500, 900]],
         'Shaft | galleon': [[500, 900]], 'Vector | canoe': [[10, 900]], 'Length | canoe': [[10, 900]],
         'Head | canoe': [[10, 900]], 'Shaft | canoe': [[10, 900]], 'Leader | galleon': [[20, 400]],
         'Leader thread | carrack': [[600, 900]], 'Bead | galleon': [[600, 610]], 'Sticker | canoe': [[1, 900]],
         'Word | galleon': [[1, 900]]}


def synth():
    return {
        'arrows': {'_status': 'synthetic', 'history_axis': [{'id': 'H1', 'material': {'shaft': 'Ink', 'head': 'Ink'}}],
                   'map_arrows': {'items': [
                       {'id': 'galleon', 'overlap': None, 'material': {'shaft': ['Sheen 01', 'Sheen 02'], 'head': 'Glow g'}},
                       {'id': 'canoe', 'overlap': None, 'material': {'shaft': 'Ink', 'head': 'Glow c'}}]},
                   'overlap_episodes': []},
        'boats_map': {'boats': [{'boat': 'galleon'}, {'boat': 'canoe'}]},
        'leaders': {'items': [{'id': 'Leader thread | carrack', 'from': {'obj': 'Head | galleon'},
                               'to': {'obj': 'Word | galleon'}, 'material': 'Thread mat'}],
                    'more_items': [{'id': 'Leader | galleon', 'from': {'obj': 'Sticker | canoe'},
                                    'to': {'obj': 'Word | galleon'}, 'material': 'Glow c'}]},
        'layout': {'objects': {'Bead | galleon': {'parent': 'Head | galleon', 'materials': ['Bead mat']},
                               'Bead core | galleon': {'parent': 'Bead | galleon'},
                               'Sticker | canoe': {'parent': None, 'materials': ['Paper']},
                               'Word | galleon': {'parent': None}},
                   'delta_objects': ['Bead | galleon', 'Sticker | canoe']},
        'anim': {'channels': [
            {'owner_kind': 'OBJECT', 'owner': 'Vector | galleon', 'path': 'scale'},
            {'owner_kind': 'OBJECT', 'owner': 'Vector | canoe', 'path': 'scale'},
            {'owner_kind': 'OBJECT', 'owner': 'Bead core | galleon', 'path': 'location'},
            {'owner_kind': 'MATERIAL', 'owner': 'Sheen 01', 'path': 'nodes'},
            {'owner_kind': 'MATERIAL', 'owner': 'Ink', 'path': 'nodes'}],
            'static': [{'owner_kind': 'OBJECT', 'owner': 'Leader thread | carrack', 'path': 'hide'}]},
        'look': {'params': [{'owner_kind': 'MATERIAL', 'owner': 'Glow g', 'path': 'a'},
                            {'owner_kind': 'MATERIAL', 'owner': 'Glow c', 'path': 'a'},
                            {'owner_kind': 'MATERIAL', 'owner': 'Bead mat', 'path': 'a'}]},
        'u9-hide-render': {'objects': {'Arrowhead | galleon': {'runs': [[500, 900]]},
                                       'Tether.A | Leader thread | carrack': {'runs': [[600, 900]]},
                                       'Sticker | canoe': {'runs': [[1, 900]]}},
                           'always_visible': ['Word | galleon', 'Shaft | galleon'],
                           'always_hidden': ['Length | galleon']},
        'fades': {'groups': [{'id': 'F1', 'control': 'Vector | galleon', 'members': ['Sticker | canoe']},
                             {'id': 'F2', 'control': 'Sticker | canoe', 'members': ['Head | galleon'],
                              'member_names': ['Head | galleon']},
                             {'id': 'F3', 'control': 'Sticker | canoe', 'members': ['Head | galleon', 'Word | galleon']}]},
        'intended-differences': {'differences': [{'id': 'D1', 'objects': ['Head | galleon', 'Arrowhead | galleon']},
                                                 {'id': 'D2', 'objects': ['Head | canoe', 'Head | galleon']}]},
        'assets': {'groups': {'g': {'members': ['Bead | galleon', 'Sticker | canoe'], 'animated': ['Bead core | galleon']}}},
        'render': {'look': 'ok', '_note': 'Vector | galleon in a note is ignored'},
    }


B = synth()
sp, rep = C.plan_scope(B, 1, 100, SPANS)
U, M = rep['unbuilt'], rep['unbuilt_materials']
dropped = {(r['file'], r['path']) for r in rep['owned_rows_dropped']}

# closure
ok('cs-closure-arrow-kit-names', {'Vector | galleon', 'Length | galleon', 'Shaft | galleon', 'Head | galleon',
                                  'Arrowhead | galleon'} <= set(U), sorted(U))
ok('cs-closure-leader-rig', {'Leader thread | carrack', 'Tether.A | Leader thread | carrack',
                             'Tether.B | Leader thread | carrack'} <= set(U), sorted(U))
ok('cs-closure-descendants', {'Bead | galleon', 'Bead core | galleon'} <= set(U), sorted(U))
ok('cs-closure-kept-not-unbuilt', not ({'Vector | canoe', 'Arrowhead | canoe', 'Leader | galleon', 'Sticker | canoe',
                                        'Word | galleon', 'H1'} & set(U)), sorted(U))
ok('cs-closure-materials-only-unbuilt', set(M) == {'Sheen 01', 'Sheen 02', 'Glow g', 'Thread mat'}, M)
# a descendant's own material (Bead mat) is NOT unbuilt: the kit creates no material for it; a linked library object
# brings its material with the collection, so its look rows still bind
# every layer, by owner
ok('cs-own-anim-object', ('anim', 'channels[0]') in dropped and ('anim', 'channels[2]') in dropped
   and [c['owner'] for c in sp['anim']['channels']] == ['Vector | canoe', 'Ink'], sp['anim'])
ok('cs-own-anim-material', ('anim', 'channels[3]') in dropped)
ok('cs-own-anim-static', sp['anim']['static'] == [])
ok('cs-own-look-material', [p['owner'] for p in sp['look']['params']] == ['Glow c', 'Bead mat'], sp['look'])
ok('cs-own-layout-key', set(sp['layout']['objects']) == {'Sticker | canoe', 'Word | galleon'}, sp['layout'])
ok('cs-own-layout-delta', sp['layout']['delta_objects'] == ['Sticker | canoe'])
ok('cs-own-hide-key', set(sp['u9-hide-render']['objects']) == {'Sticker | canoe'})
ok('cs-own-hide-lists', sp['u9-hide-render']['always_visible'] == ['Word | galleon']
   and sp['u9-hide-render']['always_hidden'] == [])
ok('cs-own-fades-control', [g['id'] for g in sp['fades']['groups']] == ['F3'], sp['fades'])
ok('cs-own-fades-emptied-group', ('fades', 'groups[1]') in dropped)
ok('cs-own-fades-partial-member', sp['fades']['groups'][0]['members'] == ['Word | galleon'])
ok('cs-own-intended-emptied', [d['id'] for d in sp['intended-differences']['differences']] == ['D2'])
ok('cs-own-intended-partial', sp['intended-differences']['differences'][0]['objects'] == ['Head | canoe'])
ok('cs-own-assets-members', sp['assets']['groups']['g'] == {'members': ['Sticker | canoe'], 'animated': []})
ok('cs-own-notes-ignored', sp['render'] == B['render'])
ok('cs-own-every-drop-declared', all(r.get('why') and r.get('file') for r in rep['owned_rows_dropped'])
   and rep['owned_rows_by_file'] == {f: sum(1 for r in rep['owned_rows_dropped'] if r['file'] == f)
                                     for f in rep['owned_rows_by_file']})
ok('cs-decide-kept-rows', [i['id'] for i in sp['arrows']['map_arrows']['items']] == ['canoe']
   and sp['boats_map']['boats'] == [{'boat': 'canoe'}] and [i['id'] for i in sp['leaders']['more_items']] == ['Leader | galleon']
   and sp['arrows']['history_axis'] == B['arrows']['history_axis'])
ok('cs-source-not-mutated', B == synth())
ok('cs-walk-empty', not list(C._naming(sp, dict(M, **U))))

# known-bads
b = copy.deepcopy(B); b['leaders']['more_items'][0]['from']['obj'] = 'Head | galleon'
refuses('cs-kb-kept-leader-anchored-to-unbuilt', lambda: C.plan_scope(b, 1, 100, SPANS),
        r"leaders\.more_items\[0\]\.from\.obj -> 'Head \| galleon'")
b = copy.deepcopy(B); b['anim']['channels'].append({'owner_kind': 'DATA', 'owner': 'Vector | galleon', 'path': 'x'})
refuses('cs-kb-data-owner-same-name-ambiguous', lambda: C.plan_scope(b, 1, 100, SPANS), r"anim\.channels\[\d+\]\.owner -> 'Vector \| galleon'")
b = copy.deepcopy(B); b['camera'] = {'rig': {'look_at': 'Arrowhead | galleon'}}
refuses('cs-kb-scalar-naming-unbuilt', lambda: C.plan_scope(b, 1, 100, SPANS), r"camera\.rig\.look_at")
real = C._drop_owned
C._drop_owned = lambda x, U, path, dropped, M=None: x                 # mutant: the dropper does nothing
try:
    b = copy.deepcopy(B); b['anim']['channels'].append({'owner_kind': 'OBJECT', 'owner': 'Vector | galleon', 'path': 'p'})
    refuses('cs-kb-planted-galleon-dropper-off', lambda: C.plan_scope(b, 1, 100, SPANS), r"Vector \| galleon")
finally:
    C._drop_owned = real
b = copy.deepcopy(B); b['leaders']['more_items'][0]['id'] = 'Leader | nosuch'
refuses('cs-kb-owner-unknown-to-dump', lambda: C.plan_scope(b, 1, 100, SPANS), r'not in the drawn-spans dump')
s2 = dict(SPANS, **{'Bead | galleon': [[50, 60]]})
refuses('cs-kb-unbuilt-but-drawn', lambda: C.plan_scope(B, 1, 100, s2), r"unbuilt object 'Bead \| galleon'.*drawn")
b = copy.deepcopy(B); b['render']['look'] = 'TODO_DUMP:x'
refuses('cs-kb-todo-in-range', lambda: C.plan_scope(b, 1, 100, SPANS), r'render\.look')
b = copy.deepcopy(B); b['layout']['objects']['Glow g'] = {'parent': None}
refuses('cs-kb-material-object-name-clash', lambda: C.plan_scope(b, 1, 100, SPANS), r'share a name')
for bad in ('842', '0-10', '10-5', 'a-b', ''):
    refuses('cs-kb-parse-range %r' % bad, lambda bad=bad: C.parse_range(bad), r'range')

# drawn spans: values, not shapes
import numpy as np  # noqa: E402
keys = ['a', 'b']
pres = np.ones((4, 2), np.uint8)
mw = np.zeros((4, 2, 3, 4), np.float32); mw[:, :, 0, 0] = mw[:, :, 1, 1] = mw[:, :, 2, 2] = 1.0
mw[2, 1, :3, :3] = 1e-4                                                 # b invisible-small at frame 3
ok('cs-spans-scale-threshold', C.spans_from_arrays(keys, pres, mw)['spans'] == {'a': [[1, 4]], 'b': [[1, 2], [4, 4]]})
for case, val in (('cs-spans-nan-refuses', np.nan), ('cs-spans-inf-refuses', np.inf)):
    m2 = mw.copy(); m2[3, 0, 1, 1] = val
    refuses(case, lambda m2=m2: C.spans_from_arrays(keys, pres, m2), r"non-finite world matrix for 'a' at frame 4")


def fake_dump(d, label, sha, keys, n, not_eval=None):
    json.dump(dict(eval_mode='depsgraph', keys=keys, n_frames=n, sha256_before=sha, source='x.blend',
                   not_evaluated=not_eval or [], unreadable={},
                   shapes={'pres.u8': [n, len(keys)], 'mw.f32': [n, len(keys), 12]}), open(os.path.join(d, label + '.json'), 'w'))
    np.ones((n, len(keys)), np.uint8).tofile(os.path.join(d, label + '.pres.u8'))
    m = np.zeros((n, len(keys), 3, 4), np.float32); m[:, :, 0, 0] = m[:, :, 1, 1] = m[:, :, 2, 2] = 1.0
    m.tofile(os.path.join(d, label + '.mw.f32'))


tmp = tempfile.mkdtemp(prefix='cs-test-')
try:
    dd, sd = os.path.join(tmp, 'dump'), os.path.join(tmp, 'spec')
    os.makedirs(dd); os.makedirs(sd)
    fake_dump(dd, 'alpha', 'aaa', ['a', 'ghost'], 3, not_eval=['ghost'])
    fake_dump(dd, 'beta', 'bbb', ['a'], 3)
    json.dump({'not': 'a dump'}, open(os.path.join(dd, 'other.json'), 'w'))
    json.dump({'reference': {'sha256': 'bbb'}}, open(os.path.join(sd, 'INDEX.json'), 'w'))
    ok('cs-label-reference-sha', C.dump_label(sd, dd) == 'beta')
    json.dump({'reference': {'sha256': 'zzz'}}, open(os.path.join(sd, 'INDEX.json'), 'w'))
    refuses('cs-label-none-refuses', lambda: C.dump_label(sd, dd), r'0 candidates')
    json.dump({'inputs': {'u/dump/alpha.json': 'x'}}, open(os.path.join(sd, 'INDEX.json'), 'w'))
    ok('cs-label-index-inputs', C.dump_label(sd, dd) == 'alpha')
    json.dump({'inputs': {'u/dump/alpha.json': 'x', 'u/dump/beta.json': 'y'}}, open(os.path.join(sd, 'INDEX.json'), 'w'))
    refuses('cs-label-many-refuses', lambda: C.dump_label(sd, dd), r'2 candidates')
    ds = C.drawn_spans(dd, 'alpha')
    ok('cs-spans-not-evaluated-unknown', 'ghost' not in ds['spans'] and ds['not_evaluated'] == ['ghost'])
    # U4-SPEC-MERGE: unreadable reads after the range end do not refuse; inside the range, unparseable, or
    # presence 255 inside the range still refuse by name (Unit 4 v3: 10 channels from f1865, C3 only)
    fake_dump(dd, 'late', 'lll', ['a', 'b#2'], 10)
    hm = json.load(open(os.path.join(dd, 'late.json')))
    hm['unreadable'] = {'b#2|body_hash': "KeyError@f8: 'b#2'"}; json.dump(hm, open(os.path.join(dd, 'late.json'), 'w'))
    pr = np.ones((10, 2), np.uint8); pr[7:, 1] = 255; pr.tofile(os.path.join(dd, 'late.pres.u8'))
    refuses('cs-unreadable-no-range-refuses', lambda: C.drawn_spans(dd, 'late'), r'not a clean depsgraph dump')
    refuses('cs-unreadable-in-range-refuses', lambda: C.drawn_spans(dd, 'late', upto=8), r'not a clean depsgraph dump')
    ok('cs-unreadable-after-range-ok', C.drawn_spans(dd, 'late', upto=7)['spans']['a'] == [[1, 10]])
    lm = np.fromfile(os.path.join(dd, 'late.mw.f32'), np.float32).reshape(10, 2, 3, 4); lm[7:, 1] = np.nan
    lm.tofile(os.path.join(dd, 'late.mw.f32'))
    lds = C.drawn_spans(dd, 'late', upto=7)
    ok('cs-nonfinite-after-range-unknown', lds['spans']['b#2'] == [[1, 7]] and lds['late_unknown'] == {'b#2': 8}, lds.get('late_unknown'))
    lm[6, 1] = np.nan; lm.tofile(os.path.join(dd, 'late.mw.f32'))
    refuses('cs-nonfinite-in-range-refuses', lambda: C.drawn_spans(dd, 'late', upto=7), r'non-finite world matrix')
    lm[6, 1] = 1.0; lm.tofile(os.path.join(dd, 'late.mw.f32'))
    hm2 = dict(hm); hm2['unreadable'] = {}; json.dump(hm2, open(os.path.join(dd, 'late.json'), 'w'))
    refuses('cs-nonfinite-late-without-unreadable-refuses', lambda: C.drawn_spans(dd, 'late', upto=7), r'non-finite world matrix')
    json.dump(hm, open(os.path.join(dd, 'late.json'), 'w'))
    pr[5, 1] = 255; pr.tofile(os.path.join(dd, 'late.pres.u8'))
    refuses('cs-presence-255-in-range-refuses', lambda: C.drawn_spans(dd, 'late', upto=7), r'presence 255')
    hm['unreadable'] = {'b#2|body_hash': 'some error'}; json.dump(hm, open(os.path.join(dd, 'late.json'), 'w'))
    refuses('cs-unreadable-unparseable-refuses', lambda: C.drawn_spans(dd, 'late', upto=3), r'has no frame')
    # writer on a synthetic unit: scoped copy, hashes, disk re-walk, never over the source
    w = os.path.join(tmp, 'w'); ws = os.path.join(w, 'spec'); wd = os.path.join(w, 'dump'); os.makedirs(ws); os.makedirs(wd)
    keys = sorted(SPANS)
    fake_dump(wd, 'ref', 'rrr', keys, 100)
    m = np.fromfile(os.path.join(wd, 'ref.mw.f32'), np.float32).reshape(100, len(keys), 3, 4)
    for j, k in enumerate(keys):                                          # draw exactly SPANS within 1-100
        drawn = np.zeros(100, bool)
        for r0, r1 in SPANS[k]:
            drawn[r0 - 1:min(r1, 100)] = True
        m[~drawn, j, :3, :3] = 0.0
    m.tofile(os.path.join(wd, 'ref.mw.f32'))
    for n, v in synth().items():
        json.dump(v, open(os.path.join(ws, n + '.json'), 'w'))
    json.dump({'reference': {'sha256': 'rrr'}}, open(os.path.join(ws, 'INDEX.json'), 'w'))
    src_before = {f: hashlib.sha256(open(os.path.join(ws, f), 'rb').read()).hexdigest() for f in os.listdir(ws)}
    seen, real_v = [], C.verify_scoped
    C.verify_scoped = lambda d: (seen.append(d), real_v(d))[1]
    try:
        out, wrep = C.scope_spec(ws, 1, 100, wd)
    finally:
        C.verify_scoped = real_v
    ok('cs-write-calls-disk-walk', seen == [out], seen)
    ok('cs-write-source-untouched', src_before == {f: hashlib.sha256(open(os.path.join(ws, f), 'rb').read()).hexdigest()
                                                   for f in os.listdir(ws)})
    ok('cs-record-scoped-hashes', all(wrep['scoped_inputs'][f] == hashlib.sha256(open(os.path.join(out, f), 'rb').read()).hexdigest()
                                      for f in wrep['scoped_inputs']) and wrep['dump']['label'] == 'ref'
       and json.load(open(os.path.join(out, 'SCOPE.json')))['scoped_inputs'] == wrep['scoped_inputs'])
    ok('cs-write-disk-walk-pass', C.verify_scoped(out) == len(wrep['scoped_inputs']))
    an = json.load(open(os.path.join(out, 'anim.json')))
    an['channels'].append({'owner_kind': 'OBJECT', 'owner': 'Vector | galleon', 'path': 'planted'})
    json.dump(an, open(os.path.join(out, 'anim.json'), 'w'))
    refuses('cs-kb-planted-galleon-on-disk', lambda: C.verify_scoped(out), r'changed after scoping')
    rep2 = json.load(open(os.path.join(out, 'SCOPE.json')))
    rep2['scoped_inputs']['anim.json'] = hashlib.sha256(open(os.path.join(out, 'anim.json'), 'rb').read()).hexdigest()
    json.dump(rep2, open(os.path.join(out, 'SCOPE.json'), 'w'))
    refuses('cs-kb-planted-galleon-rehashed', lambda: C.verify_scoped(out), r"anim\.json:channels\[\d+\]\.owner -> 'Vector \| galleon'")
    refuses('cs-kb-write-over-source', lambda: C.scope_spec(ws, 1, 100, wd, out_dir=ws), r'over the source')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# POST_BUILD rows are read by no kit module (else they must refuse like any TODO)
srcs = [os.path.join(ROOT, 'kit', p) for p in os.listdir(os.path.join(ROOT, 'kit'))
        if p.endswith('.py') and not p.startswith(('test_', 'chunk_scope'))]
hits = [(os.path.basename(p), k) for p in srcs for k in ('worst_px', 'intended_diff_frames')
        if re.search(r'''(\[\s*['"]%s['"]|get\(\s*['"]%s['"])''' % (k, k), open(p, encoding='utf-8', errors='replace').read())]
ok('cs-post-build-unread', not hits, hits)

# ------------------------------------------------------------------ integration (live specs, read only)
U3S = os.path.join(ROOT, 'unit3-build', 'spec')
FIX = os.path.join(ROOT, 'unit3-build', 'proof', 'chunk-drawn-spans-v6.json')


def load(d):
    return {f[:-5]: json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d))
            if f.endswith('.json') and f not in C.NOT_SPEC}


if os.path.exists(FIX) and os.path.isdir(U3S):
    fx = json.load(open(FIX))
    meta = json.load(open(os.path.join(ROOT, 'unit3-build', 'dump', fx['label'] + '.json')))
    ok('cs-u3-fixture-is-the-dump', fx['sha256'] == meta['sha256_before'] and fx['label'] == C.dump_label(U3S, os.path.join(ROOT, 'unit3-build', 'dump')))
    u3 = load(U3S)
    try:
        s3, r3 = C.plan_scope(u3, 1, 842, fx['spans'])
        rows = [x['row'] for x in r3['skipped']]
        ok('cs-u3-c1-skips-12-map-arrows', sum(x.startswith('arrows.map_arrows.items[') for x in rows) == 12, rows)
        # Leader | galleon was removed by story order (Hadi Dec 26 01:05): more_items stays empty
        ok('cs-u3-c1-keeps-history-hub-galleon-leader-removed', s3['leaders']['more_items'] == []
           and s3['arrows']['history_axis'] == u3['arrows']['history_axis']
           and not [n for n in r3['unbuilt'] if n.startswith(('History', 'Rod |', 'Hub', 'Grid'))])
        # U3-BEAD-ON-ARROW: arrow_children of skipped arrows drop by name, never plan-refuse
        ok('cs-u3-c1-drops-arrow-children-of-skipped-arrows',
           s3['arrows'].get('arrow_children') == []
           and any(x.startswith('arrows.arrow_children[') for x in rows), rows)
        D3 = dict(r3['unbuilt_materials'], **r3['unbuilt'])
        ok('cs-u3-c1-walk-empty', not [p for n in s3 for p, _ in C._naming(s3[n], D3)])
        planted = copy.deepcopy(u3)
        planted['anim']['channels'].append({'owner_kind': 'OBJECT', 'owner': 'Vector | galleon', 'path': 'planted'})
        s4, r4 = C.plan_scope(planted, 1, 842, fx['spans'])
        ok('cs-u3-c1-planted-galleon-dropped-declared', ('anim', 'channels[%d]' % (len(planted['anim']['channels']) - 1))
           in {(x['file'], x['path']) for x in r4['owned_rows_dropped']} and not any(
               c['owner'] == 'Vector | galleon' for c in s4['anim']['channels']))
    except C.ScopeError as e:
        ok('cs-u3-c1-scope', False, 'live Unit 3 spec refused for 1-842: %s' % str(e)[:400])
U2S = os.path.join(ROOT, 'unit2-build', 'spec')
if os.path.isdir(U2S):
    u2 = load(U2S)
    s2_, r2_ = C.plan_scope(u2, 1, 2748, {})
    ok('cs-u2-noop', s2_ == u2 and r2_['skipped'] == [] and r2_['owned_rows_dropped'] == [] and not r2_['post_build_rows'])
    ok('cs-u2-label-derived', C.dump_label(U2S, os.path.join(ROOT, 'unit2-build', 'dump')) == 'fix1')

print('TEST chunk_scope %s (%d failed)' % ('PASS' if not FAIL else 'FAIL', len(FAIL)))
sys.exit(1 if FAIL else 0)
