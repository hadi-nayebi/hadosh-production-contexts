# LIVE-PROMOTE deep review r2 — Ravi, 2026-12-15
type: LIVE-PROMOTE v2 (Noema) · method: whole type + r1 read; every deliverable check run in /tmp/r2rev on planted record files, exits below

## r1 fixes vs v2
DONE: deliverable 1 jq now compares live_sha to <reviewed_sha> token and requires player_plays true (r1: check_all on unresolved <target> proved neither); ready_when names UNIT-FINAL100 DONE at sha (r1: prose "unit reviewed"); hq note non-whitespace grep; side_chats role names.
NOT DONE: player_plays is self-asserted in the maker's own record — nothing fetches the live link, reads the served sha, or plays the player; reviewed_sha token provenance unstated (UNIT-FINAL100 output is an approval packet/log entry, which field supplies the token?); promote mechanism itself unnamed (which branch/ref moves, fast-forward only?, rollback on failed proof); subgroup "readiness", filter_tags, "Hadi ARC/walkthrough" Context, sample-5 review_method unchanged.

step 1: claim fresh-head first-commit-wins before work, but no command decides the winner and claim does not pin reviewed_sha or the live ref being moved, so two promotes of different shas race unguarded.
step 2: promote fragment live link check player proof in 6 minutes with no mechanism: fragment of what, promoted from where to where, player proof by what command (fetch live URL, compare served sha, load player) — all unstated, so the step can be satisfied by writing the record.
step 3: seal, remote readback, inbox note, but readback reads the job commit, not the live site; a promote that never landed publicly seals identically to one that did.

deliverable 1: jq live_sha==reviewed_sha and player_plays==true on <record_file> — planted-fail: {live_sha:abc123, player_plays:true, note:"never opened player"} passes exit 0, run; wrong sha exit 1, player_plays false exit 1, good record exit 0, run — the check verifies the maker's assertion, never the live link, so promoting an unreviewed or unserved sha passes by typing the reviewed sha into the record.
deliverable 2: hq_note non-whitespace grep — planted-fail: one-character note "x" passes exit 0, empty exit 1, run; note and <record_file> not required in target_files, and the actual promoted files/ref are in no target list.

standards: visual V6 void/background state and audio A4 loudness gate the promoted build, groups [visual, audio] injected but no check consumes any id; the live-proof criteria (served sha source, player load success) belong in structure standards, which are not injected.
deps: UNIT-FINAL100 DONE at sha named produces the stage-100 approval; the reviewed_sha must be read from its approval log entry — that extraction is unnamed; downstream REV-PHONE-WATCH watches the live sha this type sets, unnamed as consumer, so promote/watch sha agreement is unguarded.

## Four lenses
category: atomic builder right for one promote; 8 min/bucket 10/kill 20 fits if proof is one fetch+compare, not if it includes manual player watching (that is REV-PHONE-WATCH).
video-agnostic: front matter clean; Context "Hadi ARC/walkthrough" is this video's material; live URL/ref must arrive as instance tokens, never hardcoded.
compartment: unit declared, but promoting to live moves a video-level ref — compartment should be video, or the type must state it promotes one unit fragment inside the live build.
information flow: JSON->live label right; flow is assertion-only today — reviewed sha in, self-written record out, live state never read.

verdict: change
change: deliverable 1 must read live state, not the maker's record: fetch the live ref/URL token, extract served sha, compare to reviewed_sha, and record fetch evidence (url, fetched sha, time); planted record with correct sha but unserved build must refuse
change: name the promote mechanism in step 2 (source ref, live ref, fast-forward rule, rollback on proof failure) as instance tokens; compartment video or explicit unit-fragment scope
change: reviewed_sha provenance from UNIT-FINAL100 approval log named in ready_when/instance_fill; REV-PHONE-WATCH named downstream consumer of the live sha
change: standards_groups add structure for live-proof criteria; subgroup/filter_tags/Context/review_method cleanup; target_files required to include record_file and hq note
