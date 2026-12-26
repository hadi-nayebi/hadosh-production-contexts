"""Mutants of the round-2 gate fixes; each must make kit/test_ci_tiers fail (run via runpy with ci patched)."""
import os, sys, runpy, io, contextlib
KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
sys.path.insert(0, KIT)
import ci
orig_fk, orig_gd, orig_tiers, orig_scan = ci.film_keys, ci.gate_decision, dict(ci.TIERS), dict(ci.SCAN)

def old_film_keys(checks=None, tiers=None, kit_dir=ci.KIT):     # round-1 rule: subtract report closure
    checks = checks or ci.CHECKS
    film = ci.film_checks(checks, tiers); report = [c for c in checks if ci.tier_of(c[1], tiers) == ci.REPORT]
    fin = ci._film_closure(film)
    rin = set(ci.check_inputs(report)) | set(ci.check_scripts(report)) if report else set()
    return (set(ci.kit_hashes(kit_dir)) | fin) - (rin - fin)

def nodup_gd(rep, now, keys, problems, checks=None, tiers=None):  # last-row-wins
    k = rep.get('kit') or {}
    res = k.get('results') or []
    seen = {}
    for r in res: seen[r['name']] = r
    rep = dict(rep, kit=dict(k, results=list(seen.values())))
    return orig_gd(rep, now, keys, problems, checks, tiers)

MUT = {
 'film_keys round-1 rule': lambda: setattr(ci, 'film_keys', old_film_keys),
 'duplicates last-row-wins': lambda: setattr(ci, 'gate_decision', nodup_gd),
 'arrow-logic tiered report': lambda: ci.TIERS.__setitem__('arrow-logic', ci.REPORT),
 'draft-selftest tiered report': lambda: ci.TIERS.__setitem__('draft-selftest', ci.REPORT),
 'draft/ not a discovery root': lambda: ci.SCAN.pop(os.path.join(ci.ROOT, 'draft')),
}
def run():
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(os.path.join(KIT, 'test_ci_tiers.py'), run_name='__main__')
        return 0, buf.getvalue()
    except SystemExit as e:
        return e.code, buf.getvalue()
code, out = run()
print('baseline exit', code)
bad = 0
for name, apply in MUT.items():
    ci.film_keys, ci.gate_decision = orig_fk, orig_gd
    ci.TIERS.clear(); ci.TIERS.update(orig_tiers); ci.SCAN.clear(); ci.SCAN.update(orig_scan)
    apply()
    code, out = run()
    fails = [l for l in out.splitlines() if l.startswith('FAIL')]
    print('%-30s %s  %s' % (name, 'CAUGHT' if code else 'SURVIVED', fails[:2]))
    bad += not code
print('MUTANTS SURVIVED', bad)
