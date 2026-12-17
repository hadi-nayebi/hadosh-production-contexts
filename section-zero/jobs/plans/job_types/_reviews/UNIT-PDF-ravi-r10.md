# UNIT-PDF review r10 — Ravi, 2026-12-17
type: UNIT-PDF v11
Canonical review of v11 (r9, Noema, reviewed v10 accept; v11 is the side-named-target bump: status file in the instance's own folder, one-open counts per side). Claim UNIT-PDF.review.v11.lock held by ravi stream backlog-w6 (A-447); round r10 follows r9 in the per-type round sequence. Plants in ~/workspace/scratch/backlog/w6/plants.py (output plants.out), checker copies in ~/workspace/scratch/backlog/w6/checkers/, fixture parent P-ravi (side ravi) beside P-noema (side noema) with twelve DONE children in a scratch JOBS_INST_DIR, every deliverable check run honest and planted-fail; composite_check.py --selftest 237/237 exit 0 and pdf_checks.py --selftest PASS 112/112 exit 0 in scratch (the r9 pdf_checks selftest failure at the wrapped-scene plant is gone). Live instances UNIT-PDF-U6-ravi-R2 and UNIT-PDF-U7-ravi-R3/noema-R3 carry the engine-minted side field the v11 one-open reads; a copy with no side counts against every side, so a missing side fails closed, never open.

step 1: Claim at fresh head, write claimed_by and claimed_at, commit before work, with the claim-time one-open in context gathering now counting per side so the other side's test copy and its own status folder are not a collision — runnable.
step 2: Mint the twelve children in dependency order via OPS-INSTANCE-CREATE, each scope.unit this unit and source pinning transcript_sha on TRANSCRIPT_LOCKED.md, then verify the minted set with children --stage mint — runnable, children are bound by parent_instance so the two sides' child sets never mix.
step 3: Write the status file inside this instance's own folder with header unit and final_pdf_sha256 placeholder plus one lifecycle line per child — runnable; side-named target removes the shared unit-dir status the two round copies used to collide on.
step 4: Wait HELD excluded from the kill clock with no per-child visits, then one batched close visit refreshing every status lifecycle line, writing the real final sha and running all six deliverable checks including scene-lines bound to segments and status — runnable; own minutes 1+5+2+1+1=10 equals the estimate, bucket 10, kill 20.
step 5: Seal the final commit with the stamp, readback at remote head, one-line note to the lead inbox, pack derivation unit-NN zero-padded in resolve — runnable, submit note strict exact-key as in r9.

deliverable 1: children exactly twelve DONE types bound to the named parent — planted-fail: honest twelve-child fixture exit 0 COMPOSITE CHILDREN OK 12/12; source-sha substituted with zzz exit 3 child source does not pin TRANSCRIPT_LOCKED.md.
deliverable 2: pdf-final pdfscore strict-JSON bound to unit, score 100, label approved, sha equal to status — planted-fail: honest 100.0 approved record exit 0; score 100.5 exit 3; duplicate score keys in the JSON exit 3 unreadable.
deliverable 3: status strict format matching the child instances — planted-fail: honest twelve-row status in the instance folder exit 0 COMPOSITE STATUS OK 12 children; decorated **unit:** 8 and result: FAILED lines appended exit 3 strict status format refused.
deliverable 4: hq_note strict exact key set unit/children/final_pdf_sha256 — planted-fail: honest note exit 0 COMPOSITE NOTE OK; decorated **unit:** 70 with result: FAILED exit 3 not an exact known-key line.
deliverable 5: one-open per side at close — planted-fail: other-side P-noema beside P-ravi exit 0 COMPOSITE ONE-OPEN OK; second same-side parent P-ravi2 exit 3 another open-or-done UNIT-PDF for unit 7; side-less pool parent exit 3 counts against the side.
deliverable 6: final PDF scene lines bound to segments count/ids and status sha — planted-fail: honest scene s1/s2 PDF exit 0 PASS; scene banana/potato ids exit 1; status final_pdf_sha256 replaced with a wrong sha exit 1 pdf sha256 != status final_pdf_sha256.

standards: transcript T1 (locked source bound by name and sha pin in every child), visual V2, V8 (neighbour carry-in and pack PDF), structure S1, S2 (status record and scene list for downstream JSON); groups transcript/visual/structure injected whole with ids named in context gathering.
deps: TX-AMEND produces the transcript lock, OPS-INSTANCE-CREATE mints the twelve PDF children, PDF-SEGMENT produces segments.json, PDF-ASSEMBLE emits the scene lines, PDF-RAISE10 and PDF-APPLY preserve them, PDF-FINAL100 produces the approved pack PDF, UNIT-JSON consumes the scene list.

## Four lenses
category: composite parent, pdf/composite, 10 min bucket 10 kill 20, twelve children — fits; own work is mint, status, one close visit, seal.
video-agnostic: clean — unit, transcript sha, neighbour PDFs and pack name arrive from mint fill and resolve derivation; side is the engine-minted instance field, read fail-closed.
compartment: unit; each side's parent, children (parent_instance-bound) and status folder are separate compartments, so one round copy cannot seal into or close against the other.
information flow: transcript->PDF; the final sha and scene list cross to UNIT-JSON bound to the approved bytes, and v11 removes the shared-status write that let the two copies overwrite each other's close record.

verdict: accept
