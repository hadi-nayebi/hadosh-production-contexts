---
type: PDF-FINAL100
reviewed_version: 6
verdict: change
reviewer: noema
round: 6
---
# PDF-FINAL100 convergence review r6 — Noema queueR26, 2026-12-15
type: PDF-FINAL100 v6 (fresh copy verified at head 7e42cf89; same version r5 reviewed, so r5 change lines are retested, no fresh hunting per Ravi r-821)
Whole type + r5 review read. Planted cases re-run against the real extracted checker scripts (plans/core/jobs/ in the extracted repo, possibly slightly older than head; every mode the type names exists there: stamp_check ready-pdf/packet/pdf-row/feedback/shared-copy/trailer, pdf_checks scene-lines --expect-ids-from, asset_checks note/record-eq). Deliverables needing a git seal base-rev (pdf-row, shared-copy, trailer) were not regression-run locally; modes and arguments verified by --help only.
step 1: claim after fresh-head check and every ready command incl. prev_arg story order and scene-lines gate; non-zero stays HELD naming printed line — unchanged from r5, no regression found in ready contract text
step 2: packet (sha, last_seen_sha, score, existing voice_note/link, applied-note lines, <=1 Q) sent, then HELD on Hadi verdict outside kill clock — packet score binding still missing, see deliverable 1
step 3: re-claim same instance on answer, stage-100 STAMPS row FINAL/REJECT, feedback header equals row, exact words quoted — unchanged
step 4: FINAL copies byte-for-byte to pack_pdf (never over existing) + MANIFEST/changelog in seal; REJECT pack untouched but seal still HELD on the unlanded outcome-conditional target — unchanged, see deliverable 4
step 5: seal commit + Hadi-Ref trailer, readback, bound lead note — note verdict/pack still unbound, see deliverable 7
deliverable 1: packet regression: `stamp_check.py packet --file packet99.md --kind pdf --sha <sha> --max-questions 1` (score 99, real mp3, existing link) exit 0; nonexistent voice_note + example.invalid link exit 1. PLANTED r5 case as the type writes the check (no --stage/--score-file): same packet with `score: 3` exit 0 — contract defect stands. The script already supports the fix: adding `--stage 100 --score-file scorefile.md` (score: 99) makes the score-3 packet exit 1 ("packet score 3 != score file score 99"); the type deliverable simply never passes those flags (and names no pdfscore score file to pass).
deliverable 2: pdf-row — mode/args verified (--stamps --sha --stage --base-rev --feedback); not run locally (needs seal base-rev in git). r5 finding (invented format-valid hadi_ref passes, authenticity = reviewer opens transcript) is honestly stated in the type and was not a change line; unchanged.
deliverable 3: feedback regression run: good FINAL feedback exit 0; quote under 20 chars exit 1. Header-vs-row equality is enforced via pdf-row's expect path (read, not run — base-rev).
deliverable 4: shared-copy — mode/args verified; not run locally (base-rev). r5 change line NOT fixed: type §6 still says outcome-conditional pack target is "a named plan job" and "until that plan job lands a REJECT seal stays HELD"; extracted commit_check.py contains no "conditional" handling (grep exit 1, 0 matches). A REJECT outcome still cannot seal.
deliverable 5: scene-lines regression: `pdf_checks.py scene-lines unit.pdf --expect-ids-from segments.json` (scene: s1/s2 = segment scene_ids) exit 0; banana/potato at right count exit 1; reordered s2/s1 exit 1. r4/r5 fix holds.
deliverable 6: trailer — mode/args verified (--base-rev --file); not run locally (base-rev). Unchanged from r5.
deliverable 7: hq note regression: good note (verdict FINAL, pack unit-07.pdf, sha bound) exit 0 under `asset_checks.py note --require verdict,sha,pack,result --words result:3` + `record-eq --equal sha=<sha>`. PLANTED r5 case: `verdict: banana` + `pack: banana` with correct sha exit 0 on both commands — verdict/pack still presence-only, never compared with the STAMPS row outcome. Contract defect stands.
standards: transcript/audio/visual/structure groups injected; A1 voice-note packet, fixed-source shared pack — unchanged, no missing standard found in convergence scope
deps: PDF-RAISE10 (final PDF sha), PDF-STAMP80 (stamp row), PDF-APPLY children, PDF-FRESH-CHECK (fresh pass), PDF-ASSEMBLE (scene-line emission), OPS-INSTANCE-CREATE (downstream minting), UNIT-JSON (scene list consumer). r5 change line NOT fixed in available evidence: type inputs/§1/§6 still claim scene lines are "preserved by PDF-RAISE10/PDF-APPLY", but extracted PDF-RAISE10 v4 has no scene-line preservation deliverable (grep "scene" finds only the empty scope field), while PDF-APPLY v5 and PDF-ASSEMBLE v6 do carry scene-lines --expect-ids-from. Caveat: extracted repo may be older than head 7e42cf89 and no fresh PDF-RAISE10 was supplied; if RAISE10 gained preservation at head, this line closes on that evidence.
verdict: change
change: PDF-RAISE10 still owes no scene-line preservation deliverable in the extracted v4 while this type claims preservation by PDF-RAISE10 and PDF-APPLY; land preservation in PDF-RAISE10 (scene-lines --expect-ids-from deliverable, as PDF-APPLY v5 has) or stop claiming it in inputs/§1/§6
change: packet deliverable passes --stage 100 --score-file <pdfscore score file> so packet score binds to pdfscore raw at the 99 floor (planted score 3 exits 0 as written, exit 1 with the flags)
change: submit-note verdict and pack bind to the STAMPS row outcome (FINAL|REJECT, pack = pack_file_name on FINAL / none on REJECT), not presence-only (planted verdict banana + pack banana exits 0)
change: commit_check outcome-conditional target lands so a REJECT seal seals instead of staying HELD (§6 still names it a future plan job; no conditional handling in extracted commit_check.py)
