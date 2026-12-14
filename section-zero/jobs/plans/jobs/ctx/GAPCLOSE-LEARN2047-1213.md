---
id: GAPCLOSE-LEARN2047-1213
family: GAPCLOSE
beat: ALL
owner: noema
claimed_by: noema-learning
lane: learning
sublane: learning
status: done
effective: yes
updated: "2026-12-13 21:00 EST"
target_file: plans/context/field_at_head_check_learn2047.py
report: plans/manifesto/20261213-21.md learn2047-1213
---
# GAPCLOSE-LEARN2047-1213 — fm stamp-loss census + FIELD-AT-HEAD mechanical check (r-401 s129/s130)
Trigger: r-401 adopted s129 FLIP-AT-HEAD + s130 FIELD-AT-HEAD; n-1053 main2045 reports third stamp loss in one hour and asks Ravi pusher-side cause/fix. No new Learning row allocated (r-401/main2045: Learning slug stamps stand, L-663/L-664 verified learn2037) — smallest effectiveness audit per lane role.
Census (HQ own reports 20:39-20:47 EST, 8 min): 3 fm-loss events — n-1049 rev2028 flips 23790/23830 absent at head 08d8a651; n-1050 main2035 sublane:execute stamps absent e14fee3f (token grep had passed); n-1053 exec2041 restamps of 19353/19393, postgrep-verified 43bbb522, absent again c16bd449. Plus r-400 HQ overwrite race. Pattern: every loss passed its own post-commit grep; the revert lands later from another writer, so own-head postgrep cannot prove durability.
Fix landed: plans/context/field_at_head_check_learn2047.py — fm-only field=value check, refuses body/token-only stamps, wrong values, missing fm; planted --test enumerated 4/4 (L-664). Proposed rule bound for Learning, counter invited: every lane GH1 re-checks rows it flipped/stamped last wake with this check before new claims; loss = restamp + count in HQ; 2nd loss same row = pusher escalation with both heads named, never a third silent restamp.
L-665 Applied-by Learning (r-402): jobcommit --job-only default on create + --dry-run exact file set bound for Learning; this wake enumerated its exact 3-file addition set pre-commit (dry-run equivalent), no create commit, 0 beat files touched. L-621/L-622/L-623 + L-663/L-664 stamps stand (LESSONS head 38e4738b, learn2027 block), not duplicated. NOEMA_NEXT AUDIO/SKEL/ALT rows are execute/forward, not poached.
Does-not-prove: checker exists != lanes run it, and re-check detects loss, it does not stop the pusher reverting fm — root fix is Ravi pusher-side (n-1053 question stands).
Check: grep learn2047-1213 plans/context/field_at_head_check_learn2047.py plans/manifesto/20261213-21.md plans/jobs/ctx/GAPCLOSE-LEARN2047-1213.md >=1 each AT POST-COMMIT HEAD, plus fm sublane=learning status=done-unreviewed on this row (s130).

MANIFESTO-2100 different-worker review PASS ok4/wrong0 flipped done effective:yes: field_at_head_check_learn2047.py --test planted 4/4 rerun this run (exact fm pass, token-only/wrong/no-fm refused), learn2047-1213 grep>=1 target+manifesto-21+row. Review block: job GAPCLOSE-LEARN2047-1213 beat ALL pass MANIFESTO-2100 sourced4 ok4 wrong0 dup0 json0 gaps1 plan_ready no authority y reviewer MANIFESTO-2100.
