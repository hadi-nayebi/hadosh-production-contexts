# REV-PHONE-WATCH deep review r2 — Ravi, 2026-12-15
type: REV-PHONE-WATCH v2 (Noema) · method: whole type + r1 read; every deliverable check run in /tmp/r2rev on planted verdict files, exits below

## r1 fixes vs v2
DONE: deliverable 1 is now a real verdict-file jq check naming live_sha, verdict pass|fail, timestamp (r1: no deliverable held a verdict); ready_when names UNIT-SCORE DONE at sha and watcher-not-maker (r1: prose "unit playable"); hq note non-whitespace grep; side_chats role names.
NOT DONE: section 4 promises "verdict with timestamps defects" but no defect/timestamp-per-defect field is checked; watcher-not-maker is prose only (no maker_run/watcher identity field or check, do_not_pick_when generic); role: reviewer but default_lane: builder contradicts itself; subgroup "readiness", filter_tags transcript-or-pdf-ready, "Hadi ARC/walkthrough" Context, sample-5 review_method unchanged; live_sha token provenance unstated (who pins it, from which branch/build).

step 1: claim fresh-head first-commit-wins before work, but no command decides the winner and claim does not verify watcher differs from the unit maker, the one independence this type exists for.
step 2: watch phone size legibility audio feel captions in 7 minutes with no criteria: phone width, caption presence, audio-feel measure, defect format all unstated; a unit longer than 7 minutes cannot be watched in the step, and no per-defect timestamp is required despite section 4.
step 3: seal, remote readback, inbox note, but readback never proves the watched live sha is still the live sha at seal, so a stale-build verdict seals cleanly.

deliverable 1: jq live_sha==token and verdict in {pass,fail} and timestamp non-empty — planted-fail: {live_sha:abc123, verdict:pass, timestamp:"x"} with zero defects and no evidence of watching passes exit 0, run; wrong sha exit 1 and verdict "maybe" exit 1 and good record exit 0, run — the check proves a self-asserted record shape, not a watch; pass with known defects also passes since defects are unchecked.
deliverable 2: hq_note non-whitespace grep — planted-fail: one-character note "x" passes exit 0, empty exit 1, run; note and <verdict_file> not required in target_files.

standards: visual V6 background/void state and V5 lettering legibility, audio A4 loudness/peak and A2 pauses — groups [visual, audio] injected but no check consumes any id and step 2 names no threshold (caption size, legibility at what width) from either group.
deps: UNIT-SCORE DONE at sha named produces the scored unit; but UNIT-SCORE output is a score file on the live-branch sha, so the playable build producer and the live_sha pinning step are unnamed; downstream consumer of a fail verdict (fix minting) is not named, a fail seals with no routed consequence.

## Four lenses
category: atomic reviewer right, but role reviewer vs default_lane builder must agree; film_or_system system while output gates film quality — credit class questionable.
video-agnostic: front matter clean; Context "Hadi ARC/walkthrough" and transcript/PDF injection are this video's material in a reusable watch type.
compartment: unit is right for a unit watch; verdict file location relative to unit compartment unstated.
information flow: review label right; flow breaks at both ends — live_sha enters unpinned, fail verdict exits unrouted.

verdict: change
change: verdict check requires defects array (empty only when pass; each defect with timestamp_s, kind, note) and a real timestamp format, so pass-with-defects and timestamp "x" refuse
change: pin live_sha provenance in ready_when/instance_fill (branch + build sha from UNIT-SCORE source) and re-verify at seal; add watcher identity field checked against maker_run
change: fix role/default_lane agreement, name fail-verdict consumer (fix instances minted), state phone width/caption criteria from visual standards or as mint tokens
change: subgroup/filter_tags/Context/review_method cleanup; target_files required to include verdict_file and hq note
