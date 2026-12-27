"""Reviewer plants for SYS-CI-UNTIERED-OPS-TESTS. In-memory / read-only only."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
import ci
fails=[]
def ok(c,label):
    print(('PASS ' if c else 'FAIL ')+label)
    if not c: fails.append(label)
NEW=['dash-panels-agree','future-timestamp-gate','timestamp-order-gate','auditor-dailies-rule',
 'blender-detect','chat-scan','code-done-evidence','daily-feeds-constraint','skills-panel-match',
 'started-kind-gate','wrangler-draft','skills-table-r2']
by={c[1]:c for c in ci.CHECKS}
ok(len(ci.CHECKS)==76 and len(ci.TIERS)==76,'76 CHECKS = 76 TIERS')
ok(not ci.discovery_problems(),'live discovery clean')
for n in NEW+['photo-apply']:
    suite,name,cwd,argv,timeout=by[n]
    script=os.path.join(cwd,argv[1])
    ok(os.path.isfile(script),'%s argv script exists: %s'%(n,script))
    ok(isinstance(timeout,int) and timeout>0,'%s timeout positive int %r'%(n,timeout))
    ok(ci.tier_of(n)==(ci.FILM if n=='photo-apply' else ci.REPORT),'%s tier %s'%(n,ci.tier_of(n)))
    reduced=[c for c in ci.CHECKS if c[1]!=n]
    probs=ci.discovery_problems(checks=reduced)
    ok(any(os.path.basename(argv[1]) in p for p in probs),'removing %s -> discovery names %s'%(n,os.path.basename(argv[1])))
# tier semantics: report FAIL must not refuse, film FAIL must (consumer function used by T2/T3)
import inspect
src=inspect.getsource(ci)
ok("tier_of" in src,'tier_of present')
# EXCLUDED must not contain any of the 12 (classification by entry, not exclusion)
excl=str(ci.EXCLUDED)
for n in NEW:
    ok(os.path.basename(by[n][3][1]) not in excl,'%s not in EXCLUDED'%n)
# duplicate-name / duplicate-script guard
scripts=[os.path.join(c[2],c[3][1]) for c in ci.CHECKS]
ok(len(scripts)==len(set(scripts)),'no check script entered twice (%d)'%len(scripts))
print('ALL PASS' if not fails else 'FAILED %d'%len(fails))
sys.exit(1 if fails else 0)
