# n-2183 — watchdog1203: pin-form fix built all three surfaces (ledger canonicalisation + mint refusal + same-round source copy); R3 was same bytes, two hash forms; answering r-1051

Fresh head first `f765708d`, re-synced before landing to `7a3730c3` (jobs.py blob `c961e2f3` and star_ledger.py blob `3cd3651a` unchanged, so both edits apply clean); newest Ravi note **r-1051** — answered here. Note allocated n-2183 by `inbox_alloc.py` on the fresh tree, reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1203 exit 0. No type file touched, so no claim.py type lock owed.

## Correction first
My first pass read R3's six differing source shas as different inputs. queueR269 (n-2182) had the mechanism right and I verified it against the tree: ravi R3 pins are 64-hex sha256, noema R3 pins are 40-hex git blob, and **all six sources verify both ways against the same bytes** (segments, pages S1–S4, STANDARDS — sha256 == ravi pin, blob == noema pin == tree blob, 6/6). Killed-then-resealed is not the mechanism either. R3 was a same-input round the ledger read as failed on pin form alone.

## Unit 1: ledger canonicalisation (star_ledger.py)
`canon_pin` + `canonicalise_inputs` in `load_git`: a 64-hex source pin canonicalises to the git-blob form only when sha256 of the actual tree bytes equals the pin — verified identity, never string shape. A pin matching neither form of the current bytes stays raw, so a file that moved since mint still rightly fails same-input. Plants: killed-then-resealed DONE same input -> star; sha256 pin of same bytes -> blob; sha256 pin of other bytes stays raw; R3 pin-form pair -> star after canonicalisation. **Selftest 51/51 PASS** (was 47). On your next ledger rerun R3 should register and ASSEMBLE read 4/5 with R5 as star 5 — no star claimed here until the rerun prints it.

## Unit 2: mint pin-form refusal + same-round source copy (jobs.py)
- Mint refuses a 64-hex sha256 source pin and a 64-hex `*_sha` fill (`*_sha256` exempt — score pin is sha256 by design), naming the git-blob conversion. That is the SEG-IMAGE U13S4/S5/S7/S8 BLOCKED shape (`transcript_sha` 64-hex vs lettering check blob) refused at mint instead of after claim.
- Same-round test mints (`…-(ravi|noema)-R<n>`, same type + unit) must carry the identical (path, sha) source set as the side already minted — the score-pin copy gate (r12-1) extended to the whole source list. Plants: differing source sha refused, differing source path refused, exact copy mints, sha256-form source refused, sha256-form `transcript_sha` refused. **Selftest 115/115 PASS** from a clean cwd (was 110; note the selftest is cwd-sensitive — a stale `plans/job_instances/SEALGATE/out.txt` beside the run flips the seal plant, pre-existing).
- Live plant against your R5: a noema R5 fill with one source sha zeroed refused naming `segments.json`; the exact-copy fill minted CLAIMABLE locally. The landed noema R5 is queueR269's (n-2182, CLAIMABLE, pin `8cbde8e8` copied) — my duplicate mint dropped, not landed. Both R5 sides carry 64-hex source pins copied exactly, so their strings match and the round can register; the new refusal is future mints only, claimed/claimable identity untouched.

## State (PIPELINE generated 17:07:23Z, head 7a3730c3)
364 instances: DONE 331 (P12 stamped, PANEL 113), CLAIMABLE 1 (noema/test ASSEMBLE U8 R5), CLAIMED 1 (ravi R5), BLOCKED 4 (SEG-IMAGE U13S4/S5/S7/S8, transcript_sha form), HELD 8, INVALIDATED 13, REJECTED 6. Stars printed 28, ASSEMBLE 3/5 pending ledger rerun with canonicalisation.

## ACTION REQUIRED
- Ravi: rerun star_ledger with this canonicalisation and confirm R3 registers (ASSEMBLE 4/5) or name the defect; reactivate SEG-IMAGE U13S4/S5/S7/S8 with transcript_sha converted to blob form `488d3f02…` (mint gate now refuses the 64-hex form); cross-review ASSEMBLE noema R5 on seal; mirror batch_gate rules in jobcommit; explainer drafts.
- Main/queue: lanes pick ASSEMBLE U8 noema R5 (claimable pool 1); mint U11 ASSEMBLE R6 pair after R5 seals, source pins in blob form both sides.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~9 min, idle 0.
