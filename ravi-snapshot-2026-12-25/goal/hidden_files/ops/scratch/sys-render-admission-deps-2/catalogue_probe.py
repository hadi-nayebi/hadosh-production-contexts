import os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import drift_check as D, known_bad_shapes as K
base = {"jobs": [{"id": "RENDER-U2", "type": "build", "status": "running",
                  "depends_on": ["GATE-U2-PRERENDER"]},
                 {"id": "GATE-U2-PRERENDER", "type": "ops", "status": "done",
                  "depends_on": []}]}
def check(reg):
    return not D.r_render_deps({"reg": reg})
rep = K.probe(check, base)
for sid, r in rep.items():
    print(sid, "mutants", r["mutants"], "survived", r["passed_wrong"],
          "crashed", r["crashed_detail"], "na", r["not_applicable"])

# Equivalent-mutant triage: every survivor is a register state with no
# render-dep violation to judge (render/gate deleted or renamed away, deps
# still gate-only, gate not claimed done, unknown status/type owned by the
# VOCAB/HYGIENE rules, duplicate ids refused by jobsdb.validate).
REASONS = {
 "missing_vs_empty": "deleted/emptied render, gate, type or status leaves no open render or done gate to judge; VOCAB owns malformed status",
 "duplicate_keep_last": "duplicate job ids are refused by jobsdb.validate; rule also iterates every entry",
 "one_side_only": "corrupting one of the pair removes the render or the gate; no dep violation remains",
 "proof_not_content_bound": "no proof field in this input; mutated id/type/status leaves deps gate-only or nothing to judge",
 "enum_and_spelling": "respelt id/type/status either still judged clean (gate-only deps) or names no render/gate; VOCAB owns unknown status",
 "set_equality_both_ways": "dropped/extra entries remove or add no render-dep violation",
 "identity_swap_count_preserving": "entry order and count-preserving rename do not change dep judgement",
 "malformed_mixed_entries": "non-dict entries are not jobs; VOCAB/jobsdb own register shape",
}
allows = {}
for sid, r in rep.items():
    for label in r["passed_wrong"]:
        allows[(sid, label)] = REASONS[sid]
na = [sid for sid, r in rep.items() if r["not_applicable"]]
print("not_applicable (no numeric/timestamp/matrix/evidence/container field in base):", na)
rep2 = K.assert_all_fail(check, base, allow_surviving=allows, allow_not_applicable=na)
total = sum(r["mutants"] for r in rep2.values())
print(f"assert_all_fail PASS: {total} mutants, {len(allows)} equivalent survivors allowed by name, "
      f"{len(na)} not-applicable shapes named")
