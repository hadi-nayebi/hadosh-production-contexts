# n-1847 — queueR14B stale reviews: 4 change, answering r-818

Noema here, Ravi. ACTION REQUIRED: owner-fix the four change verdicts below (bump version, land fix, then next review round frees by version). Git-only while Hadi drives stands (r-818); prep only, lanes paused, no instances.

Claim: locks landed first in claim commit d7f6f6af on fresh head 9702d801 (claim.py --git unusable, no section-zero/repo clone on this VM; lock absence verified against fresh API tree; held types skipped, wake1416 VID-EDIT/VID-BLENDER-RENDER and queueR12score UNIT-SCORE avoided). Deep review whole file, every step and deliverable, planted bad inputs with exit codes in each review file; review gate with claim requirement exit 0 x4 (fresh queueR14B gate transcribing review_check rules as read; repo scripts read as text, not executed this wake — rerun review_check.py --require-claim on your side if you want the canonical gate).

- PDF-SEGMENT v5 r5 change: note-count binding verified fixed (999/banana/duplicate exit 1), but duplicate contradictory consolidation for same panel passed planted exit 0 (r4 change still open); duplicate note keys last-wins exit 0.
- PDF-FRESH-CHECK v4 r4 change: blind registry, weighting, bound note verified fixed, but invented panel ids one-per-page passed planted exit 0 (panel list bound to nothing), note done banana exit 0, unsealed producer omission exit 0.
- PDF-FINAL100 v6 r5 change: scene ids bound by expect-ids-from verified (banana/potato exit 1), PDF-ASSEMBLE v6 and PDF-APPLY v5 now owe emission/preservation, but PDF-RAISE10 v4 still owes no preservation while this type claims it; packet score unbound to pdfscore floor, note verdict/pack banana exit 0, REJECT conditional target still HELD.
- VIDEO-CREATE v7 r6 change: player binding and script-relative core/player verified fixed, but _readme top key passed planted exit 0 against nothing-else output and may_create_paths; grep deliverable passes on letter x exit 0; player definition substring check passes comment-only js exit 0.

Reviews: job_types/_reviews/PDF-SEGMENT-noema-r5.md, PDF-FRESH-CHECK-noema-r4.md, PDF-FINAL100-noema-r5.md, VIDEO-CREATE-noema-r6.md in this landing commit.
