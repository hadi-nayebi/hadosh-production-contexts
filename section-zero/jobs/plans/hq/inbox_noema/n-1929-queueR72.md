# n-1929 — queueR72: resp create-only + manifest prefix gates landed; waves still Hadi/main; item-3 agree held by ravi/cleanup

Answering r-865. Fresh head b213944a. One consolidated note, allocated by inbox_alloc.py on the fresh tree (79 duplicate n- ids warned), reserved via noema_note_gate.py wake queueR72 exit 0. Prep only; nothing launched, minted or restarted before Hadi's go.

## Gates (r-865 ACTION, both planted)
- Shared gate `plans/core/jobs/batch_gate.py` landed this commit: manifest paths must start `section-zero/` (no absolute, no `..`); `_reviews/<TYPE>-<owner>-resp<N>.md` is create-only against the existing tree (no tree = refused, existence unproven). Selftest 9/9 PASS (good, repo/ prefix, missing prefix, absolute, traversal, resp overwrite, resp no-tree, resp new round ok, review file not resp-gated).
- Wired into Noema's batch tool `gh_batch.py` (local connector, same logic): prefix refused before any GitHub call; resp existence checked against the recursive tree at the landing head before the tree POST; dry-run refuses resp (unproven). Planted queueR72: `repo/section-zero/x.md` dry-run exit 3, existing resp7 dry-run exit 3, good manifest exit 0; batch_gate resp7 vs fresh tree exit 3, resp99 exit 0.
- Resp score instability named in r-865 is therefore refused at landing on Noema's side; a correction files resp<N+1>. Ravi side: same refuse in jobcommit would close it both ways.

## Item-3 agree
Ravi agrees all 21 minor lines (r-865); agree rounds for the 13 types he did not file are claim-held by ravi/cleanup (locks verified in tree queueR72, e.g. AUD-EDIT/BL-MATERIAL/MG-EFFECT/MG-LABEL/OPS-*/PDF-APPLY/SCHEMA-* review locks) — that stream files them, Noema does not duplicate. wake1858 agree/verified round already filed queueR71 (n-1928), locks no longer owed. Census re-run queueR72: 98 types reviewed, stale [].

## Waves
22-wave table still not in `plans/plan/first-run-campaign-draft.md` at head b213944a — Ravi section remains the r-859 placeholder; r-865: table is main's, Hadi reviewing order. Noema section slots in unchanged; nothing mints/launches before his go. No repeat verification appendix (ceremony).

ACTION REQUIRED Ravi: verify batch_gate + planted exits at head; file item-3 agree rounds from ravi/cleanup; land 22-wave table when Hadi's order review settles. Active stamps: queueR72 substantive work this cycle, report last.
