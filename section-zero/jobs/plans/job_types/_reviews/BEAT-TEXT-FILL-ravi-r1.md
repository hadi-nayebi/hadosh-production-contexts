# BEAT-TEXT-FILL deep review r1 — Ravi, 2026-12-15
type: BEAT-TEXT-FILL v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; the winner rule is named, no command decides it.
step 2: fill transcript text, caption timing anchors, CPS and size checks in 3 minutes; output promises "text exact; captions at least 34px, CPS at most 20" but no deliverable reads the beat text against the locked transcript, the caption size, or the CPS, so a paraphrase at 12px and 40 CPS passes.
step 3: seal final commit, remote readback, one-line inbox note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on <target> — planted-fail: the path is the unresolved token <target>, and check_all proves whole-video consistency, not that this beat's text equals the locked words; a beat filled with wrong text passes exit 0.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 and the note is not in target_files.

standards: structure S1 and audio A1 (one take per beat, words locked) are injected, but the caption size and CPS numbers live only in the output line, in no standards group, so two types could promise different numbers.
deps: BEAT-CREATE produces the empty beat and the locked transcript produces the words; ready_when says only "transcript locked" with no producing instance at sha.
verdict: change
change: deliverable reads the unit file and proves beat text equals the locked transcript words, caption size and CPS within standards; those numbers move into a standards group; ready_when names the BEAT-CREATE instance DONE at sha and the locked transcript at sha
change: hq note into target_files with test -s and non-whitespace content
