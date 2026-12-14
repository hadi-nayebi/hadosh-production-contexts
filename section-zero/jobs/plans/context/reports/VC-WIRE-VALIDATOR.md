# VC-WIRE-VALIDATOR report (row 51565, learning, 2026-12-14 13:45–13:56 EST)

Canonical staging tools/ is not in this sz-jobs checkout. Wiring = plans/context/compartment_visual_wire.py
(visual_block_errors call site + idempotent patch-staging lander) + test_compartment_visual_wire.py +
VC_CONTEXT_ROOT override in validate_visual_compartments.py. Staging landing, exact:
`python3 plans/context/compartment_visual_wire.py patch-staging <staging-tree>` copies
tools/validate_visual_compartments.py, tools/compartment_visual_wire.py,
tools/standards/TIMING_STANDARDS.json, tools/audio/onsets/ (195); patches tools/validate_compartments.py
(call site + info.visual_units_checked) and tools/test_compartments.py (good + PLANTS + tree cases).
Staging validation needs VC_CONTEXT_ROOT=<plans/context checkout> (src corpus; test defaults it).
Not yet landed on staging itself. Opt-in: unit.visual non-empty or beat visual.background; today's
placeholder {layers:[], why} does not opt in.

Measured: test_compartment_visual_wire.py on hardlink copy of work/compartments/wt = 10/10 PASS
(good passes; 38/38 plants REFUSED; placeholder no opt-in; opt-in placeholder beats ERROR;
patcher idempotent; patched validator unmodified copy 0 errors checked=[]; authored unit-05 skeleton
planted passes checked=[unit-05]; 3 tree plants REFUSED). Validator --selftest 38/38 after edit.

STATS new_items=3 sourced_items=3 duplicates=0 playbook_defects=1
CLAIMS:
1. All 38 planted visual cases refused, good sample passes. src: test_compartment_visual_wire.py run 13:55 EST, 10/10 PASS
2. Patched validate_compartments on unmodified staging copy: 0 errors, visual_units_checked=[]. src: same run, work/compartments/wt copy
3. Authored unit-05 skeleton planted in tree passes, checked=[unit-05]; absolute-time/missing-src/undeclared-carry tree plants refused. src: same run
4. Playbook defect: row check said 23 planted cases; validator now carries 38 (v2 timing-chain + src-resolve landed after minting) — wire carries PLANTS dynamically, never a typed count.
