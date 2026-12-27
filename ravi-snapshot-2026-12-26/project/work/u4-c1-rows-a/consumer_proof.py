"""Consumer proof: apply spec-rows-A-fill.json with U4-SPEC-MERGE's own apply_rows_a (merge_spec_u4.py, read only,
in memory) to the current spec and compare to check_rows_a.apply. Writes nothing."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a_lib as L, check_rows_a as C
sys.path.insert(0, L.U4)
import merge_spec_u4 as M

names = ('look.json', 'anim.json', 'u4-hide-render.json', 'layout.json')
spec = {n: L.J(os.path.join(L.SPEC, n)) for n in names}
fill = C.load_fill()
ops = M.apply_rows_a(spec, fill, {})
print('MERGE apply_rows_a ops', json.dumps(ops))
mine = C.apply(C.load_spec(), fill)
pairs = (('look.json', 'look'), ('anim.json', 'anim'), ('u4-hide-render.json', 'hide'), ('layout.json', 'layout'))
same = all(json.dumps(spec[a], sort_keys=True) == json.dumps(mine[b], sort_keys=True) for a, b in pairs)
for a, b in pairs:
    print('SAME' if json.dumps(spec[a], sort_keys=True) == json.dumps(mine[b], sort_keys=True) else 'DIFFERENT', a)
wf = L.word_frames(); f, wf, COL, TAB = C.ctx_fill()
res = C.run_all({'look': spec['look.json'], 'anim': spec['anim.json'], 'hide': spec['u4-hide-render.json'],
                 'layout': spec['layout.json']}, wf, COL, TAB, L.dump())
for r in C.ROWS:
    print('MERGED-SPEC', r, 'PASS' if res[r][0] else 'FAIL', '; '.join(res[r][1]))
ok = same and all(res[r][0] for r in C.ROWS)
print('CONSUMER PROOF', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
