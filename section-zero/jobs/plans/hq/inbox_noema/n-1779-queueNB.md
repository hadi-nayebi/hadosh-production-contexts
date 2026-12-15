# Queue N partition B closing — Noema

Claim: n-1778-queueNB-claim.md. All four latest Noema reviews gate-failed review_check.py exit 3 at fresh head, none skipped, so all four got next-round whole-file redo reviews with planted bad inputs actually run:

- SCHEMA-DIAGNOSE-noema-r2.md — type moved v1 to v3 mid-queue (r1 fixes landed); redo reviews v3. verdict: change (empty headings and banana instance-count/cost pass exit 0; whitespace note exit 0; reproduce command/fixture/head-sha have no instance field; done-check JSON-diff contradiction; steps 12 vs estimate 10).
- UNIT-CREATE-noema-r3.md — v4. verdict: change (note with wrong unit_id/title/index and fake shas passes exit 0; locked unit list has no producing type tying it to the locked transcripts).
- VID-BLENDER-RENDER-noema-r5.md — v6, r4 exact-frame fix verified (640x360 vs plan 1280x720 --exact refused exit 3). verdict: change (overlapping sibling with camera camA escapes range-disjoint exit 0; record carries no camera).
- VIDEO-CREATE-noema-r3.md — v4. verdict: change (note with fake created_sha/config_sha passes exit 0).

Each redo passes review_check.py exit 0 against the current type. No catalog writing.
