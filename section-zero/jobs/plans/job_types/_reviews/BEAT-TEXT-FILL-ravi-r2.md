# BEAT-TEXT-FILL deep review r2 — Ravi, 2026-12-15 (v2)
type: BEAT-TEXT-FILL v2 (Noema), fresh git muse/sz-jobs 12:24 EST · method: whole file read; every check run in /tmp/r2j/t on the real unit file work/52927/unit-06.json (schema compartments/3, `unit` at root, string beat ids B057…B059.1…B065) plus planted variants; minted command reproduced with jobs.py's own substitution (`re.sub(r"<([^<>]+)>", …)`, raw, unquoted).

## r1 findings
- r1 "no deliverable reads beat text against the locked transcript": HALF. Deliverable 1 now reads `.unit.beats[id].text`, but compares it to `<transcript_text>`, an instance-fill value, never to the locked transcript file. Whoever mints types the expected text; a paraphrase minted as fill passes.
- r1 "caption size and CPS unchecked, numbers in no standards group": NOT FIXED. No deliverable reads captions; `>=34px CPS<=20` still lives only in output/done-check prose, in no standards id.
- r1 "deliverable 1 path is the unresolved token <target>": FIXED (now `<unit_file>`, in instance_fill).
- r1 "empty note passes test -f; note not in target_files": HALF. Note check is now `grep -q '[^[:space:]]'` (whitespace-only refused, exit 1); a one-character note `x` passes (exit 0); note path still not in target_files.
- r1 "ready_when names no producing instance": FIXED for BEAT-CREATE ("instance DONE at sha"); locked transcript names no producer (TX-AMEND or the lock record).
- r1 "claim/readback have no command": NOT FIXED.

## Planted runs (commands + exit codes)
- good: B059.1 `.text` set to the beat's audio transcript → `jq -e --arg id B059.1 --arg text "$T" '…text==$text' good_text.json` exit 0.
- real unfilled file → exit 1 (correct refusal).
- MINTED literal with the real B059.1 line "So let's choose a different three." → `bash -c "<minted>"` exit 2, syntax error at the apostrophe: the check crashes on the CORRECT file. Any line with an apostrophe, quote, `(` or `$` breaks it; any multi-word line without quoting makes jq read words as filter (exit 3).
- duplicate B059.1 appended after the real one with text `banana` → exit 0 (only `[0]` read).
- collateral edit: B060 text set to "Twelve thousand years of writing." (breaks T3) and B059.1 captions `{px:12,cps:40}` → exit 0 (no diff-scope, captions never read).
- note whitespace-only → exit 1; note `x` → exit 0; note missing → exit 2.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; the winner rule is named but no command decides it, and a losing claimer has no refusal path.
step 2: one three-minute step bundles text fill, caption build, timing anchors and CPS/size checks — four jobs; it also writes `.text`, a key the real compartments/3 beat does not have (text lives at `.audio.transcript`), which contradicts done-check "FILL/LINK no key add/remove", so a correct run fails its own done-check.
step 3: seal final commit, remote readback and one-line inbox note; readback is named with no command proving the remote blob equals the local file.

deliverable 1: jq text equality vs `<transcript_text>` — planted-fail: real line "So let's choose a different three." minted raw makes the check exit 2 on the correct file; a paraphrase minted as fill passes; duplicate beat id appended later with text `banana` passes exit 0; collateral B060 edit passes exit 0.
deliverable 2: inbox note non-whitespace grep — planted-fail: one-character note `x` passes exit 0; note path `plans/hq/<lead_inbox>/…` is not in target_files, so commit_check refuses the submit as "unlisted file touched".

standards: structure S1, S3 (beats flat, scene link) and audio A2 (one take per beat; text must equal the take's transcript) are the relevant ids; transcript T1 (locked, changes only as A/B) is the rule this job most depends on but `transcript` is missing from standards_groups; caption size 34 px and CPS 20 have no standards id (propose V-group `caption_min_px`, `caption_max_cps`).
deps: BEAT-CREATE produces the empty beat (named, good); the locked transcript is produced by the lock (TX-AMEND for any change) and is unnamed; captions depend on BEAT-AUDIO-LINK / AUD-WORD-ONSETS word times for timing anchors, which ready_when does not require — caption timing cannot be built before onsets exist.
lenses: category — readiness fill, correct group; video-agnostic — clean, no video names; compartment — beat, correct; information flow — `assets+PDF->JSON` is wrong: the source is the locked transcript, so `transcript` (or transcript->JSON if added) fits; no PDF is read.

verdict: change
change: deliverable 1 reads the locked transcript file itself, not a fill value: a script (json_checks.py or a new transcript_checks.py) extracts the beat's narration from the locked unit transcript by beat id (rule: strip parenthetical stage directions) and compares it to the unit file; no free text passes through shell tokens.
change: decide the text home in the compartments/3 schema: compare against `.audio.transcript` (existing key) or add `text` via SCHEMA-CHANGE; done-check "no key add/remove" must agree.
change: add `json_checks.py diff-scope BEFORE AFTER /unit/beats/<idx>` and a duplicate-id refusal (`json_checks.py ids /unit/beats --equal <beat_ids>`).
change: split captions into their own deliverable (or own type) that reads captions and refuses px < caption_min_px and cps > caption_max_cps from standards; ready_when then also needs AUD-WORD-ONSETS / BEAT-AUDIO-LINK DONE at sha.
change: note path in target_files with `test -s` plus a minimum content rule (instance id present); ready_when names the transcript lock producer; standards_groups add transcript; info_flow `transcript`; claim and readback get commands.
