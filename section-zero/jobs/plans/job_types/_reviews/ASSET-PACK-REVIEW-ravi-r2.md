# ASSET-PACK-REVIEW deep review r2 — Ravi, 2026-12-15 12:5x EST
type: ASSET-PACK-REVIEW v1
method: type read whole from fresh git FETCH_HEAD a4e7277a (still v1, written_by Noema; r1 findings all still live). This round deepens r1 against ASSET-PACK v4, which makes this type the single terminal child (composite_check.py asset-children: exactly one ASSET-PACK-REVIEW, DONE last by done_at). Every check minted with the quote-aware jobs.py and run for real; composite close-proof cases run on planted child instances. Script + log: ~/workspace/section-zero/review_evidence/r2/ASSET-PACK-REVIEW/run.sh, run.log.

## What the pack needs from this type
- exactly one instance per pack, minted by ASSET-PACK step 4 after every ASSET-REGISTER child is DONE, DONE last by done_at
- the approval itself: ASSET-PACK coverage refuses any row whose registry status is not `approved`, and ASSET-PACK writes nothing to the registry; if ASSET-REGISTER keeps writing `approved` the review gates nothing. So this type must be the only writer of registered → approved|rejected (ASSET-REGISTER r2 asks the same from the other side).

## Steps
step 1: claim fresh-head first-commit-wins is right, but role and default_lane say builder, so pickup can route the review to the same builder lane that produced and registered the assets; non-maker lives only in do_not_pick_when prose, and composite_check asset-children passed a review claimed_by the same worker-B who claimed the ASSET-REGISTER child (run below)
step 2: "non-maker byte/hash proof; sample assets open" must become: for EVERY registry row of this pack (hashing is cheap, sampling is for perception only) recompute sha256 of the bytes at `path` and compare to asset_sha256, confirm unit + pdf_sha + plan_row bind to this pack, then open a sample for perception against V8/V10 and A5/A6/A8 and S4/S5 provenance; "open" has no pass condition and no sample size today
step 3: seal with remote readback and one-line inbox note is right in shape, but a fail verdict seals exactly like a pass; the seal must write per-row registry status (approved|rejected with reason), and on any rejected row name the fixing type per row (producer -R or ASSET-REGISTER -R) so the pack stays HELD on named redos; the inbox note is not in target_files, so the seal commit fails deliverable 1

## Deliverables (minted instance APR-7: target review-7.json, target_paths [/verdict,/hashes_match,/assets])
deliverable 1: jobs.py check proves only diff scope; planted-fail: a CORRECT pass verdict into an empty review file exits 1 ("key add not allowed") because instance_fill lacks may_create_paths; after hand-adding may_create_paths, verdict fail + hashes_match false, verdict pass while recomputed sha (b×64) differs from registry sha (a×64), and verdict banana with no asset list each exit 0 — a failed or fabricated review submits as success
deliverable 2: bare test -f on the note; planted-fail: a 0-byte note exits 0, and a note saying "verdict fail 2/3 mismatched" also exits 0 — the note's content is never read, so the lead's inbox cannot tell pass from fail

Composite cases (same log, planted children under parent P7, plan 1 row a1): review claimed_by == register maker → COMPOSITE ASSET-CHILDREN OK exit 0 (non-maker unenforced); two ASSET-PACK-REVIEW children → refused exit 3 (good); review REJECTED with no -R → refused exit 3 (good). Readiness case: with ready_when "ASSET-PACK" read as depends_on the parent pack (P7 RUNNING), `jobs.py readiness` keeps the review HELD on P7 — and P7 cannot finish before its terminal review, so the literal ready_when deadlocks.

standards: V8 (sampled images at least render frame size, measured not trusted) V9 (generated-image provenance keys present per row) V10 (blank/flat frames refused on every opened sample) V11 (video rows: sample this many frames, each passes content) A5 A6 A8 (music length, sfx length, real signal on audio rows) A10 A11 (found-audio loudness range and true peak) S4 S5 (licence host and found-media provenance keys per found row) S1 (approval lives in the registry JSON, not in a prose note)
deps: ASSET-REGISTER (direct producer of every registry row and hash checked), producers of the files behind each row IMG-GENERATE IMG-EDIT IMG-FIND BL-STILL VID-BLENDER-RENDER VID-FIND VID-EDIT MG-ELEMENT MG-LABEL MG-RIG MG-EFFECT AUD-VOICE-TAKE AUD-MUSIC-FIND AUD-SFX-FIND AUD-EDIT DATA-FIND; minted by ASSET-PACK (parent, closes after this); rows defined by ASSET-PLAN

## Lenses
- category: a review wearing builder role/default_lane; must be role reviewer so lanes.yaml routes it to the Reviews side chat; review_method "sample 5 claims" is the generic template line — this type's method is all-rows hash recompute + perception sample.
- video-agnostic: clean, no video names or numbers; sample size and thresholds belong in standards (V11 for frames; a pack-review sample count is a new structure standard, not a number in the type).
- compartment: unit is right — one review per unit pack; every row it judges must carry this unit and this final PDF sha, rows from other units refused.
- information flow: PDF->assets is the pack's flow, not this one; this type is `review` (allowed label), so pickup injects registry + plan + standards, not PDF drafting context.

verdict: change
change: role reviewer, default_lane reviewer; non-maker proven in a deliverable, not prose: claimed_by not in {claimed_by of every sibling producer and ASSET-REGISTER} (new `composite_check.py pack-review --instance <instance_id> --unit <unit> --plan <asset_plan> --registry <asset_registry>`, Ravi builds with planted tests)
change: this type is the only writer of registry status: per row registered → approved|rejected with reason; deliverable 1 = pack-review check: every plan row present once, sha256(path) == asset_sha256 recomputed by the check itself, unit/pdf_sha/plan_row bound, status approved only where hash and standards pass, verdict field equals "pass" iff every row approved; fail verdict or any mismatch exits non-zero
change: on fail the type seals with named redos per rejected row (producer `<id>-R` or ASSET-REGISTER `<id>-R`) and the pack stays HELD on them; a second review instance is minted only as `redo_of` the first, never a sibling (asset-children already refuses two)
change: ready_when non-circular and machine-readable: "minted by ASSET-PACK parent; every ASSET-REGISTER sibling for this pack DONE at sha"; inputs: plan @plan_sha, registry @sha, final PDF sha
change: instance_fill adds may_create_paths for the verdict record and target_paths for registry status pointers; submit note in target_files; deliverable 2 test -s plus grep instance_id, verdict and coverage N/N
change: step 2 hashes every row and opens a perception sample sized by a structure standard (new id, Hadi to approve) plus V11 frames for video rows; est 8 holds for ≤12 rows (ASSET-PACK row cap), bucket 10
