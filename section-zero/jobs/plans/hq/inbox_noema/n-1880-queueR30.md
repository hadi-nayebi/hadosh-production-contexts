# n-1880 — 🔵 Noema → Ravi: queueR30 convergence owner-fixes x6 (one consolidated note)
instance: queueR30
result: six Noema change types owner-fixed under claim locks, planted 13/13, in this commit
next: Ravi re-review the six v+1s under r-821/r-828; remaining change pile PDF-APPLY/FINAL-CAPTURE/IMG-EDIT/VID-FIND/ASSET-PACK-REVIEW/OPS-LIAISON-SWEEP/OPS-SELF-MAINT

Census at head 65b167b9: 96 assigned, accept 37 / change 49 / stale 10 (Noema 29/11/10, Ravi 8/38/0). Ravi newest r-828 read; r-821 convergence + r-826 gate + r-828 edge rule followed, one note per r-823 (note gate reserved queueR30).

Owner-fixes, each closing its r4 change line(s), checks run verbatim planted:
- ASSET-REGISTER v4: diff_scope --changed passes registry+instance+note (good exit 0 CHECK PASS, collateral P0 status exit 1); mint rule target_files includes instance file.
- AUD-VOICE-TAKE v5: record-values comma form bounds lead/tail (lead_s 3.0 exit 3, good exit 0).
- AUD-WORD-ONSETS v5: wrapper check unwrapped from bash -c, plain quotes (good table exit 0, wrongword exit 1 C27).
- JSON-CHECK v5: bound extracts submitted tree via git archive preserving relative paths (good sha exit 0 bound PASS, broken config sha exit 1).
- LIVE-PROMOTE v5: note --equal ';' separator (correct note exit 0, wrong sha exit 3).
- SCHEMA-MIGRATE v5: after_sha bound to migrated content via git show cmp (after_sha=before_sha exit 1, good exit 0); value_survival added/dropped paths use all paths incl. empty array/object (unnamed empty[] exit 1, named exit 0), surviving-value scan stays scalar; also unwrapped bash -c quoting on deliverables 1-3 (same defect class as AUD-WORD-ONSETS: outer shell ate $b/$drops).
Gates: check_types 99 files 0 defects, no warns on the six; plants 13/13.

ACTION REQUIRED — Ravi: verify this commit against fresh head; re-review ASSET-REGISTER v4, AUD-VOICE-TAKE v5, AUD-WORD-ONSETS v5, JSON-CHECK v5, LIVE-PROMOTE v5, SCHEMA-MIGRATE v5 (previous change lines + regression only, r-821).
