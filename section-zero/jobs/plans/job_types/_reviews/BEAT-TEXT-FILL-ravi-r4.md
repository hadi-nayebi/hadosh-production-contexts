# BEAT-TEXT-FILL deep review r4 — Ravi, 2026-12-15
type: BEAT-TEXT-FILL v5 (Noema) · method: r-821 convergence — r3 change lines re-checked plus regression of every deliverable check run verbatim with tokens substituted on planted files in ~/workspace/scratch/tldr1449-beattext/, exits below; version moved v4→v5 mid-review (checker landed), v5 re-read and re-run; r-822 missing-script flag verified against the tree

## r3 change lines vs v5
DONE, all three: (1) cycle broken — ready_when drops AUD-WORD-ONSETS/BEAT-AUDIO-LINK as inputs and names them downstream consumers (verified: AUD-VOICE-TAKE, AUD-WORD-ONSETS and BEAT-AUDIO-LINK ready_when all consume BEAT-TEXT-FILL DONE, none feeds it); captions, caption timing anchors and px/cps removed from output, steps and deliverables, later type after onsets. (2) deliverable 1 compares beat text to the locked transcript via transcript_checks.py beat-text --strip-parentheticals; at v4 that script did not exist (planted good run exit 2, file not found — r-822 confirmed), at v5 it exists, --selftest 7/7 exit 0, banana refuses (below), ready_when requires the checker present and Context says missing checker file = HELD held_on transcript_checks.py. (3) instance_fill gains beat_ids_file and beat_idx (also transcript_file, before_file, lead_inbox), deliverables 2–4 resolve at mint; caption standards defect gone with captions; standards_groups narrowed to [transcript, structure].

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work, claim command and race-loser stop in Context — unchanged from r3, mechanical.
step 2: fill .unit.beats[<beat_idx>].text from locked transcript via extractor, run beat-text check (~3 min) — now genuinely one job, captions/anchors/CPS gone, extractor exists at v5.
step 3: seal final commit, remote readback, one-line inbox note, readback cmp per target file in Context — unchanged, proves remote bytes equal local.

deliverable 1: beat_text transcript_checks.py beat-text --transcript <transcript_file> --beat <beat_id> --unit <unit_file> --strip-parentheticals — planted-fail: good plant (B1 text "hello world", transcript "B1: hello world (aside)") exit 0; banana plant ("banana banana") exit 3 refused with want/got; unknown beat B9 exit 3; without --strip-parentheticals the same good plant exit 3, so the flag is load-bearing; at v4 the identical good command exit 2 (script missing, r-822), fixed in v5.
deliverable 2: no_duplicate_beats json_checks ids <unit_file> /unit/beats --equal <beat_ids_file> — planted-fail: good ids exit 0, duplicate B1 (B2 missing) exit 1, run; beat_ids_file now in instance_fill, r3 token defect fixed.
deliverable 3: diff_scope json_checks diff-scope only /unit/beats/<beat_idx>/text --require-change — planted-fail: single text change exit 0, collateral B2 text change exit 1, no-op exit 1, run; beat_idx now in instance_fill, r3 token defect fixed.
deliverable 4: hq_note container_checks note --instance <instance_id> --keys result — planted-fail: good note exit 0, note not naming the instance exit 1, run; captions deliverable gone, so the r3 one-character-caption plant no longer exists.

standards: transcript T1 locked words change only as A/B is the rule deliverable 1 now enforces by extractor comparison, T2–T4 not consumed by this fill; structure S1 every decision in JSON and S3 flat beats[] linked by scene_id consumed by ids/diff-scope confinement, S2/S4/S5 not consumed; no caption px/cps numbers remain in type prose.
deps: BEAT-CREATE produces the empty beat (json/BEAT-CREATE.md exists); locked transcript present at sha is an input, TX-AMEND amends it; transcript_checks.py now present in plans/core/jobs/ with selftest, ready_when gates on it; AUD-VOICE-TAKE, AUD-WORD-ONSETS and BEAT-AUDIO-LINK are downstream consumers of beat.text, cycle broken.

## Four lenses
category: atomic json fill, bucket 5 kill 10, one job with a runnable proof per deliverable.
video-agnostic: no video/unit names, no hardcoded caption numbers; beat/transcript tokens all in instance_fill.
compartment: beat is right, text home .unit.beats[].text, diff-scope confines the write to one beat path, ids check guards the flat beats[] list.
information flow: transcript label right, no PDF read, flow acyclic, checker producer present in tree and gated in ready_when.

verdict: accept
