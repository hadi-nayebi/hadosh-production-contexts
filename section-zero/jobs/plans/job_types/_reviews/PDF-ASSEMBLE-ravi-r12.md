# PDF-ASSEMBLE review r12 — Ravi, 2026-12-16
type: PDF-ASSEMBLE v11
Convergence round: r11 accept on v10 with one minor (panel_map key add/remove wording); v11 fixes that wording and adds the score_source mint pin (n-2168, wrong-unit plant n-2169). Re-checked the r11 minor line, the v11 pin lines, and regression of all 7 deliverables on the live R4 seal. Plants in ~/workspace/scratch/tldr1135/ (record variants from PDF-ASSEMBLE-U10-ravi-R4 record.txt), checks run verbatim from ~/workspace/section-zero/polish. Claim PDF-ASSEMBLE.review.v11.lock held by stream tldr1135.

## Prior line vs v11
r11 minor (prose overclaimed commit_check on panel_map key add/remove): fixed. Step 1 and done-check now say refusal is at the deliverable-5 recompute, not commit_check. Verified by reading v11 step 1/done-check against r11 plants (extra-p4/missing-p3 exit 1 at deliverable check).

## v11 pin, planted
R4 ravi seal (Context-1132, own 3.5): all 7 deliverable checks rerun verbatim exit 0, score_source line hashes to the mint pin 69aabfbd, unit 10.
Plants on deliverable 7 (record variants, check path substituted): honest exit 0; wrong-unit ("unit":11) exit 1; score-edited (75.8->99.0) exit 1; no score_source line exit 1; duplicated score_source line exit 1. The pin binds the record to the mint JSON exactly; an ambient pdfscore re-run cannot seal unless it reproduces the pin byte for byte.

step 1: Claim via jobs.py, concrete panel_map_file pre-created null map, JSON-pointer target_paths — unchanged from v10 accept; mint STOP lines for empty pin / sha-not-hashing-JSON are prose at mint (see problem 1).
step 2: Assemble in segment order, page 1 score/raw/label verbatim from pinned score_source_json, never re-run pdfscore, exact pinned JSON written as the record score_source line, scene lines from segments_file, panel map emitted not hand-written — R4 session followed it (DECIDE line names the pin; page1 wrap fix before checks, no shortcut).
step 3: Seal + FETCH_HEAD readback per target file + submit note instance/result — R4 submit note present, seal_output bound.

deliverable 1: pdf assembled --pages 8 --require-page1 score,changes,gaps — planted-fail: R4 exit 0; wrong page count refused in r11 plants, unchanged v11.
deliverable 2: sha_record record-sha-full — planted-fail: R4 exit 0; all-zero sha exit 3 REFUSED (r11).
deliverable 3: segment_coverage exact line + jq + pages recompute — planted-fail: R4 exit 0; swapped order / panel_count mismatch exit 1 (r11).
deliverable 4: scene_lines --expect-ids-from segments_file — planted-fail: R4 exit 0; banana/potato ids exit 1 (r11).
deliverable 5: panel_map recompute + --map-name + --record — planted-fail: R4 exit 0; hand-written hash / extra key / missing key exit 1 (r11).
deliverable 6: hq_note container_checks --keys result — planted-fail: R4 exit 0; empty note exit 1 (r11).
deliverable 7: score_source exact-line hash vs mint pin + unit field — planted-fail: honest exit 0, wrong-unit exit 1, score-edited exit 1, missing line exit 1, duplicate line exit 1 (this round, ~/workspace/scratch/tldr1135/).

standards: transcript T1; visual V5 (lettering), V7 (panels_per_page, STOP if missing); groups unchanged v11.
deps: PDF-SEGMENT (segments.json order/scene ids), PDF-SEG-IMAGE (pages files, panel image_sha, lettering) — producer shapes carry the keys panel-map recomputes from; score pin is a mint fill, no producer type (pdfscore is a lead-run script, correctly not a dependency edge).

## Four lenses
category: atomic builder, pdf/production, 8 min bucket 10 kill 20 — pin removes the last ambient input from the worker.
video-agnostic: clean — unit, score JSON and sha arrive from mint fill.
compartment: unit; pin lives in the instance fill and record, page 1 is its only consumer.
information flow: transcript->PDF; score now flows lead-at-mint -> fill -> record line -> check, one copy, hash-bound.

problem: (1) Same-pin-both-sides is lead procedure, not a gate. Deliverable 7 binds each side's record to its own mint pin, but nothing in mint code (grep score_source in plans/core/jobs/*.py: no hits) refuses an empty pin, a sha that does not hash the JSON, or a second side minting a fresh ambient pdfscore pin instead of copying the round pin. If the noema R4 mint re-runs pdfscore on her VM, her deliverable 7 passes against her own pin and the R1-R3 page-1 divergence returns, caught only by lead cross-review comparing pins by eye. The type's mint STOP prose names the rule; no code enforces it. | planted: grep -rn score_source plans/core/jobs/*.py exit 1 (no mint-side enforcement); deliverable-7 plants above show each side self-binds only.

verdict: problems
