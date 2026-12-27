"""Own probe: each newly classified file is classified by its CHECKS entry,
not by a discovery skip pattern -- removing the entry makes discovery name
the file again. photo-apply is film; the 12 ops checks are report."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
import ci

NEW = {
    'dash-panels-agree': 'ops/test_dash_panels_agree.py',
    'future-timestamp-gate': 'ops/test_future_timestamp_gate.py',
    'timestamp-order-gate': 'ops/test_timestamp_order_gate.py',
    'auditor-dailies-rule': 'ops/test_auditor_dailies_rule.py',
    'blender-detect': 'ops/test_blender_detect.py',
    'chat-scan': 'ops/test_chat_scan.py',
    'code-done-evidence': 'ops/test_code_done_evidence.py',
    'daily-feeds-constraint': 'ops/test_daily_feeds_constraint.py',
    'skills-panel-match': 'ops/test_skills_panel_match.py',
    'started-kind-gate': 'ops/test_started_kind_gate.py',
    'wrangler-draft': 'ops/roles/test_wrangler_draft.py',
    'skills-table-r2': 'ops/skills-audit/round2/test_table_r2.py',
}
fails = []
def ok(cond, label):
    print(('PASS ' if cond else 'FAIL ') + label)
    if not cond:
        fails.append(label)

ok(not ci.discovery_problems(), 'live discovery clean')
for name, key in sorted(NEW.items()):
    ok(ci.tier_of(name) == ci.REPORT, '%s report tier' % name)
    reduced = [c for c in ci.CHECKS if c[1] != name]
    probs = ci.discovery_problems(checks=reduced)
    ok(any(key in p for p in probs), 'removing %s entry -> discovery names %s' % (name, key))
ok(ci.tier_of('photo-apply') == ci.FILM, 'photo-apply film tier')
names = [c[1] for c in ci.CHECKS]
ok(set(ci.TIERS) == set(names) and len(names) == len(set(names)),
   'TIERS keys == CHECKS names, unique (%d)' % len(names))
print('ALL PASS' if not fails else 'FAILED %d' % len(fails))
sys.exit(1 if fails else 0)
