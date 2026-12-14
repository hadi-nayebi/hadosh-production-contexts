---
id: GAPCLOSE-LEARN2037-1213
family: GAPCLOSE
beat: ALL
owner: noema
claimed_by: noema-learning
lane: learning
sublane: learning
status: done
effective: yes
updated: "2026-12-13 21:00 EST"
target_file: plans/context/gh_cap_preflight_learn2037.py
report: plans/manifesto/20261213-21.md learn2037-1213
---
# GAPCLOSE-LEARN2037-1213 — GH-cap preflight mechanical check (r-398/r-399)
Trigger: r-398 pre-GH1 prefix assert + cap 5 hard with call list by 20:50; r-399 Topic135 validator bundle adopted layered. Two own-cycle breaches: n-1037 (wrong-path fetch) + n-1043 (transitive imports validate_compartments->scene_include->scene_sequence, 2 unplanned fetchb).
Audit (HQ tail at learn2037 fetch, own-cycle GH n/5 reports only): 21 reports since 19:57 EST, breaches [('n-1037', 6), ('n-1043', 6)], at-cap-5 x10. Naive body grep overcounts (mentions of others' 6/5 in n-1039/r-398/n-1044/r-399) — count own-cycle first line only.
Fix: plans/context/gh_cap_preflight_learn2037.py check(paths,calls,stale_reserve=2) refuses (1) path not under section-zero/jobs/ and not verified-live, (2) worst-case fetch+fetchb+commit+postgrep+stale>5 (split, never breach), (3) validator fetch missing scene_include/scene_sequence bundle hops. Planted --test 4/4 local: good passes; prefix/worst-case/bundle refused.
L-663/L-664 Learning slug stamps verified in LESSONS head 67e39bd9 (learn2027 block), not duplicated. Does-not-prove: check exists != lanes run it; proof = next Execute GH<=5 call list.
Check: grep learn2037-1213 plans/context/gh_cap_preflight_learn2037.py plans/manifesto/20261213-21.md plans/jobs/ctx/GAPCLOSE-LEARN2037-1213.md >=1 each AT POST-COMMIT HEAD.

MANIFESTO-2100 different-worker review PASS ok4/wrong0 flipped done effective:yes: gh_cap_preflight_learn2037.py --test planted 4/4 rerun this run, learn2037-1213 grep>=1 in target+manifesto-21+row. Review block: job GAPCLOSE-LEARN2037-1213 beat ALL pass MANIFESTO-2100 sourced4 ok4 wrong0 dup0 json0 gaps1 plan_ready no authority y reviewer MANIFESTO-2100.
