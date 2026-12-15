# Queue O5 fragment A — exact fix pack: AUD-VOICE-TAKE, AUD-WORD-ONSETS, AUD-EDIT, IMG-EDIT (all v2 → v3)

Prep only. No git commits, no catalog edits made. For Noema main to author v3 of each type herself.
Sources read whole: the four v2 type files + four Ravi r2 reviews (`_reviews/*-ravi-r2.md`, all verdict
`change` at v2), prior pack n-1743-queueI + corrections n-1744/n-1745, TEMPLATE.md, check_types.py,
types_lint.py, STANDARDS.draft.json, BEAT-AUDIO-LINK v4 / AUD-MUSIC-FIND v7 (shell models),
UNIT-AUDIO-PASS v3 children, ASSET-REGISTER v2. Src copies are byte-identical to the mirror copies.

## Checker inventory — verified in mirror `plans/core/jobs/` before naming any command

`asset_checks.py` modes that EXIST (usage docstring + `main()` dispatch read; exit 0 proven / 3 refused / 2 usage):
`duration, dims, provenance, signal, content, loudness, record-sha, ssim, edit-record, still-format,
motion, aspect, record-values, record-sha-full, record-eq, min-words, candidates, still-ext,
provenance-strict, edit-record-strict, segment-match, streams, render-record, range-disjoint,
blend-file, note`. Modes that DO NOT exist: `audio`, `image`, `alpha`, `anchor`, `onsets` — each exits 2
on every input (re-run this fragment: `asset_checks.py audio tone.wav` → 2, `image x.png` → 2, `alpha good.png` → 2).
Record modes (`record-sha*`, `record-eq`, `record-values`, `provenance`, `note`) parse **`key: value`
lines only, never JSON** (n-1745, confirmed in source). `record-values` syntax:
`--numeric k:lo:hi[,k:lo:hi] --pattern 'k=regex[;k=regex]'` (exists in dispatch, absent from docstring).
`note <file> --instance ID --require k,.. --words k:n` exists. Also present: `audio_checks.py`
(beat-index/ready-link/link/ready-unit/pauses/render), `jobs.py` (claim/check/seal/invalidate/…),
`plans/core/compartments/compartments_core.py check <unit.json> [--take-root D]` (exit 0 clean / 1 findings;
word checks C02/C03/C04/C05/C18/C19/C26/C27 read in source; conf is NOT read by core).
No forced aligner is installed in this VM (`whisper/whisperx/MFA/aeneas` absent).

Standards keys that EXIST in STANDARDS.draft.json: `audio_min_mean_db=-45` (A8), `current_voice=ravi-tts`
(A13), `music_min_seconds` (A5), `sfx_max_seconds` (A6), `found_audio_lufs=[-30,-8]` (A10),
`found_audio_tp_max=0` (A11), `image_min_px=[1920,1080]` (V8), `image_min_std=12` (V10),
`image_provenance_keys` (V9), `found_provenance_keys` (S5), `licence_allow` (S4).
Keys that DO NOT exist yet: take loudness bounds (A4 is prose only: "about -23 LUFS, peak -1 dBTP"),
`onset_min_confidence`, aligner tolerance, edit `delta_threshold_s`, alpha fractions. Any token resolving
to a missing key = STOP at mint (below), never a typed-in number in the type.

## Planted evidence run for this fragment (/tmp/o5a, ffmpeg fixtures, exits recorded)

- signal: tone `--min-db -45` → 0; silent → 3. loudness `[-25,-21] tp -1`: good sine (-23.8 LUFS) → 0; hot → 3.
- duration `--min 1 --max 5` → 0; `--min 10` → 3.
- record-sha-full: matching record → 0; swapped file → 3. record-eq `voice=ravi-tts;beat_id=b1`: good → 0;
  `voice: clone-hadi` record → 3. record-values numeric+pattern: good → 0; out-of-range → 3.
- note check (`test -s … && asset_checks.py note … --instance I-1 --require result,next --words result:3,next:3`):
  good note → 0; `x` note → 3; wrong-instance note → 3; empty/missing → 1.
- dims 1920×1080: good → 0, 640×360 → 3, fully-transparent 1920×1080 → 0 (dims alone passes erased subject).
  content `--min-std 12`: good → 0, transparent → 3, flat opaque → 3. still-ext: real png → 0, png-bytes-named-.jpg → 3.
  **Opaque photographic copy passes dims+content+still-ext all → 0: the alpha gap is real, no existing mode refuses it.**
- AUD-EDIT delta jq (below): sane record → 0; `{before:2, after:99, flag:false, operations:[loop], kind:voice}` → 1;
  zero-delta record lying `delta_flag:true` → 1. sha-tie bash: matching file → 0, swapped → 1.
- Onsets one-beat wrapper + `compartments_core.py check --take-root`: good table → 0; t0=99 past end → 1 (C02);
  empty items → 1 (C27); wrong word → 1 (C27); stale take_sha256 → 1 (C19); overlapping onsets → 1 (C04/C05);
  conf=7 → 0 in core (core ignores conf) and → 1 under the conf-floor jq; good conf jq → 0, empty items jq → 1.
  Wrapper must carry `unit.visual.background` or core adds a C17 finding and even the good table exits 1.

## Shared shell fixes (all four types, exact current → new)

Current shell is identical in all four files except the per-type fields in each section below.

1. `version: 2` → `version: 3`. Report trailer `@v2` → `@v3` (per type, §5 line).
2. `subgroup: readiness` → per type below (`audio` / `audio` / `audio` / `image`, matching AUD-MUSIC-FIND/IMG-FIND).
3. `filter_tags: [asset, execute, transcript-or-pdf-ready]` → per type below (drop team/prose tags).
4. Delete `role: builder` (not in TEMPLATE; AUD-MUSIC-FIND/BEAT-AUDIO-LINK carry no `role` field).
   `side_chats: [builder, reviewer]` → `side_chats: ["builder"]` (reviewer is the `reviewer:` field, not a claim role;
   both shell models do this). `default_lane: builder` unchanged.
5. `review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"` → per type below
   (every deliverable command exits 0 + named planted refusals re-run by the non-maker).
6. Add after `deliverables:` line: `hadi_verdict: false` and
   `git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default` (replacing bare `git_schema: {}`).
7. Instance-field block: replace `writer: Noema` / `reviewer_writer: Ravi` with `written_by: Noema` /
   `reviewed_by: ""` moved above the instance block (shell-model position), and add the missing instance
   fields `maker_run: ""`, `held_since: ""`, `held_minutes: 0` (TEMPLATE). Keep all other instance fields empty.
8. `## 2. Context` → `## 2. Context gathering (before any change)` (types_lint requires "Context gathering";
   check_types' `## 2. Context` substring still matches). Body of §2 replaced per type — current text
   `Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.`
   is deleted in all four (no PDF/ARC injection for asset work).
9. §1 Start: current one-liner (quoted per type) → shell form: what the job is, then
   "If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`,
   `held_on: <exact input>`, seal a BLOCKED note, take other claimable work." plus per-type HELD conditions.
10. §3 step 1 (all four, current: `1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)`)
    → `1. Claim (1 min): fresh-head check (CLAIMABLE, unclaimed, sources present at sha, not FROZEN) →
    python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>; loser (claimed_by != self at fresh head)
    takes other work. Then verify <per-type source sha> before any work.`
11. §3 last step (all four, current: `3. Seal final commit, remote readback, one-line inbox note. (~1 min)`)
    → per type: run every deliverable check + planted refusals, seal
    (`jobs.py seal <instance_id> --output <path>`), readback at remote head recomputing sha256 (and
    duration/dims where named) of the fetched blob — a 200 proves nothing for a binary — then the inbox note.
12. hq_note deliverable (all four, current check `grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md`)
    → `test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3`
    Note file format: `key: value` lines `instance: <instance_id>`, `result: …`, `next: …` (≥3 distinct words each).
    Planted: `x` → 3, wrong instance → 3, empty → 1, good → 0 (run above). Note path is in `target_files` (below).
13. `instance_fill` → shell-model form: `["scope.…", "source=[… @sha]", "target_files=[…]",
    "resolve={token=source, …, lead_inbox}"]`. Every `<token>` in any check appears in `resolve`;
    an unresolvable token (missing standard) stops the mint. `target_files` always includes the job
    instance file `plans/job_instances/<instance_id>.md`, every deliverable path, and the hq note —
    §4 "commit touches exactly target_files" then cannot pass a commit omitting a deliverable.
14. §4 first bullet (all four, current: `- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.`)
    → `- Commit touches exactly \`target_files\`; the JSON diff stays inside \`target_paths\`; no key added or removed.`
    plus per-type bullets naming each deliverable check and its planted refusal.
15. §6 Failure (all four, current one-liner) → shell bullets: checker refusal fix once, second → FAILED
    with cause; kill at `kill_at_minutes` from claim, never merge partial, OPS-QUEUE-REPAIR finds step+cause,
    something changes, reactivate (never unchanged), killed twice → ESCALATED; review no → REJECTED,
    `<id>-R` for a different worker, second failure → ESCALATED (type vs input); plus per-type HELD exits.
16. Steps' minutes sum to `estimated_minutes`; estimate/bucket/kill per type below (types_lint:
    bucket = estimate rounded up to 5/10/20/30/60, kill = 2×bucket).

Decision flags that touch all four are collected at the end (D1 info_flow, D2 standards keys, D3 cross-type edits).

---

## 1. AUD-VOICE-TAKE v2 → v3 (beat, est 6 / bucket 10 / kill 20 — keep)

Ravi r2 change lines 1–5 all unapplied in v2; this section applies n-1743 §1 + n-1744 parent correction.

Exact field replacements:
- `title: "One beat voice take"` → `title: "Generate one beat voice take from the locked beat text"`
- `subgroup: readiness` → `subgroup: audio`
- `ready_when: "depends_on ASSET-PLAN instance DONE at sha naming beat and locked text"` →
  `ready_when: "BEAT-TEXT-FILL instance for this beat DONE at source sha (beat.text = locked transcript words) AND parent UNIT-AUDIO-PASS instance minted this row AND audio standards carry current_voice (A13) and take loudness bounds; ASSET-PLAN row alone is NOT ready (it carries no locked text)"`
- `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` →
  `do_not_pick_when: "beat text missing or sha-mismatched; current_voice or take loudness standard missing (STOP at mint, HELD on the standards-keys job D2); a take for this beat already DONE at the same transcript sha; clone/final-run voice before Hadi calls the final run (current_voice decides)"`
- `filter_tags: [asset, execute, transcript-or-pdf-ready]` → `filter_tags: ["asset", "audio", "voice", "take", "beat"]`
- `inputs: ["ASSET-PLAN DONE at sha"]` →
  `inputs: ["unit file @sha with beat.text filled by BEAT-TEXT-FILL", "audio standards (A1, A2, A4, A8, A13)", "transcript group (T1: speak the locked words exactly)"]`
- `output: "voice take audio non-silent, no clipping, loudness in range, provenance recorded"` →
  `output: "take_file WAV speaking exactly this beat's locked text, no baked leading/trailing pause (pauses are JSON lead_s/tail_s), plus take_record (key: value lines) {beat_id, voice, tool, format, duration_s, transcript_sha, sha256} for ASSET-REGISTER / BEAT-AUDIO-LINK manifest entry"`
- `review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"` →
  `review_method: "every deliverable command exits 0; non-maker re-runs the planted refusals (silent take, hot take, clone voice in record, swapped take file) and confirms each refuses; voice identity is mechanical against current_voice, ear verdict stays final-run only"`
- `standards_groups: [audio]` → `standards_groups: ["audio", "transcript", "structure"]` (T1 exact words; S2 audio is the only stored time)
- `instance_fill: [objective, source, scope, target_files, target_paths, audio_file, lead_inbox]` →
  `instance_fill: ["scope.unit", "scope.beat", "source=[<unit_file> @sha]", "target_files=[<take_file>, <take_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit_file, beat_id=scope.beat, transcript_sha=sha256 of beat.text at mint, take_file=<video assets dir>/audio/takes/<beat_id>.wav, take_record=<video assets dir>/audio/takes/<beat_id>.take.yaml, current_voice=standards.audio.current_voice (A13), audio_min_mean_db=standards.audio.audio_min_mean_db (A8), take_lufs_min=standards.audio.take_lufs[0], take_lufs_max=standards.audio.take_lufs[1], take_tp_max=standards.audio.take_tp_max, min_duration_s, max_duration_s (mint bounds from beat word count, named on the UNIT-AUDIO-PASS row, never chosen by the worker), lead_inbox}"]`
- `info_flow: "PDF->assets"` → `"transcript->assets"` **only with D1** (not in check_types FLOWS today).
- `compartment: beat` keep. `estimated_minutes: 6 / size_bucket: 10 / kill_at_minutes: 20` keep.

Deliverables — current line 31 whole-line replacement:
Current: `deliverables: [{"kind": "audio", "path": "<audio_file>", "check": "python3 plans/core/jobs/asset_checks.py audio <audio_file>"}, {"kind": "hq_note", …grep…}]`
(`asset_checks.py audio` does not exist: good tone and silent take both exit 2 — run above.)
New:
```yaml
deliverables: [
 {"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py signal <take_file> --min-db <audio_min_mean_db>"},
 {"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py loudness <take_file> --lufs-min <take_lufs_min> --lufs-max <take_lufs_max> --tp-max <take_tp_max>"},
 {"kind": "file", "path": "<take_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <take_file> --min <min_duration_s> --max <max_duration_s>"},
 {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <take_record> sha256 <take_file>"},
 {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <take_record> --equal 'voice=<current_voice>;beat_id=<beat_id>;transcript_sha=<transcript_sha>'"},
 {"kind": "file", "path": "<take_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <take_record> --numeric duration_s:<min_duration_s>:<max_duration_s> --pattern 'format=^wav$'"},
 {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "<shared note check, shell fix 12>"}]
```
Planted-fail → must refuse / good → must pass (all run above): silent WAV signal → 3, tone → 0;
hot WAV loudness → 3, -23.8 LUFS take → 0; duration outside bounds → 3; swapped take file record-sha-full → 3;
record `voice: clone-hadi` record-eq → 3 (clone refused mechanically pre-final, A1/A13); sane record → 0.
take_record MUST be `key: value` lines (record modes do not parse JSON). `tool:` line records the TTS tool
name/version for provenance; no check reads it — reviewer confirms it names the A1 tool.

Body replacements:
- §1 current: `One beat voice take. Ready when: transcript locked. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.`
  → shell Start + "One take per beat (A2). The ASSET-PLAN row names this type as producer; the words come
  from BEAT-TEXT-FILL at sha, never from the plan row."
- §2 → `1. the audio standards group (A1 voice stage, A2 one take/no baked pauses, A4 loudness gate, A8 silence floor, A13 current_voice) 2. this beat's locked text in the unit file at source sha 3. transcript group T1`
- §3 current steps 2–3 (`2. generate/record take; duration; voice identity check Ravi-only zero. (~4 min)` /
  `3. Seal final commit, remote readback, one-line inbox note. (~1 min)`) →
  `2. Generate (4 min): run the TTS tool named by the audio standards at voice <current_voice> on exactly
  beat.text (no added/changed words, T1); write WAV to <take_file>; trim baked lead/tail silence to the
  mint bounds (pauses become JSON lead_s/tail_s at link time, A2/S1); write <take_record> key: value lines
  {beat_id, voice, tool, format: wav, duration_s measured, transcript_sha, sha256 of the take file}.
  Never record a human/clone take; "Ravi-only zero" is deleted — voice is the A13 standard, not a person name in the type.`
  `3. Check + seal (1 min): run every deliverable check and the planted refusals; seal; readback at remote
  head recomputing sha256 and ffprobe duration of the fetched take; inbox note naming take sha + duration.`
  Step 1 adds: verify beat.text sha256 == <transcript_sha> before generating (text changed after mint = HELD).
- §4 current bullet 2 (`- take duration; voice_id verified; sha.`) → bullets naming signal/loudness/duration
  bounds, record-sha-full tie, voice == current_voice, transcript_sha tie; consumers named:
  AUD-WORD-ONSETS (take at sha), ASSET-REGISTER (manifest entry), BEAT-AUDIO-LINK (provenance voice == A13).
- §5 → `Subject: \`<instance_id> voice take for <beat_id>\``; trailers `Job-Type: AUD-VOICE-TAKE@v3` + shell set.
- §6 → shell bullets + "Missing current_voice/take-loudness standard at claim: HELD held_on the standards-keys
  job (D2), never invent bounds."

HELD condition: instances are HELD until D2 lands `take_lufs`/`take_tp_max` keys (A4 prose → keyed values);
the check commands above are runnable the moment the tokens resolve — no fake check is named meanwhile.

---

## 2. AUD-WORD-ONSETS v2 → v3 (beat; est 4 / bucket 5 / kill 10 keep ONLY with pinned aligner, else HELD)

Applies n-1745 (compartments/3 table, core validation) over n-1743 §2's separate-file jq gate, per Ravi r2.

Exact field replacements:
- `title: "Word timings from take"` → `title: "Word onset table for one beat take, forced-aligned to the locked text"`
- `subgroup: readiness` → `subgroup: audio`
- `ready_when: "depends_on AUD-VOICE-TAKE instance DONE at sha"` →
  `ready_when: "AUD-VOICE-TAKE instance for this beat DONE at source sha AND BEAT-TEXT-FILL instance DONE at source sha (locked words the table must match, C27) AND parent UNIT-AUDIO-PASS instance minted this row AND a pinned forced aligner is installed (OPS-INFRA-REPAIR aligner job DONE) AND audio standards carry onset_min_confidence"`
- `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` →
  `do_not_pick_when: "aligner not installed/pinned (HELD on the OPS-INFRA-REPAIR aligner job — no instance mints before it); onset_min_confidence standard missing (STOP at mint, D2); take sha mismatched; beat silent by the approved plan"`
- `filter_tags: [asset, execute, transcript-or-pdf-ready]` → `filter_tags: ["asset", "audio", "onsets", "beat"]`
- `inputs: ["AUD-VOICE-TAKE DONE at sha"]` →
  `inputs: ["take_file + take_record @sha from AUD-VOICE-TAKE", "unit file @sha with beat.text (locked words)", "audio standards (A2 one word table per take keyed by take sha, A4 machine gate)", "transcript + structure groups (T1, S2, S3)"]`
- `output: "word onsets ordered, within take duration, take sha pinned"` →
  `output: "words_file JSON {take_sha256, items[{id, w, t0, t1, conf}]} — the compartments/3 table destined for beat.audio.words via the manifest (BEAT-AUDIO-LINK copies it inline; words_ref is refused, C18); word ids beat-local w1..wn in locked-text order; below-floor word = HELD naming the word id, never an invented onset"`
- `review_method: …sample 5…` →
  `review_method: "every deliverable command exits 0; non-maker re-runs the aligner command recorded in the note and confirms onsets reproduce within the standards aligner tolerance, and re-runs the planted refusals (past-end, empty, wrong word, stale sha, conf out of range)"`
- `standards_groups: [audio]` → `standards_groups: ["audio", "transcript", "structure"]`
- `instance_fill: [objective, source, scope, target_files, target_paths, onsets_file, take_sha, lead_inbox]` →
  `instance_fill: ["scope.unit", "scope.beat", "source=[<take_file> @sha, <unit_file> @sha]", "target_files=[<words_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "depends_on_instances=[<AUD-VOICE-TAKE instance>, <BEAT-TEXT-FILL instance>]", "resolve={unit_file, beat_id=scope.beat, take_file, take_name=basename of take_file, take_root=dir holding take_file, take_sha256=from take_record at mint, take_duration_s=from take_record at mint, words_file=<video assets dir>/audio/takes/<beat_id>.words.json, confidence_floor=standards.audio.onset_min_confidence, lead_inbox}"]`
  (`depends_on_instances` is what makes an AUD-EDIT/new take sha invalidate this instance — see §3.)
- `info_flow: "PDF->assets"` → `"transcript->assets"` only with D1. `compartment: beat` keep.

Deliverables — current line 31 whole-line replacement. Current d1 jq
(`jq -e --arg sha <take_sha> '.take_sha==$sha and ([.words[].onset_s]==([.words[].onset_s]|sort))' <onsets_file>`)
is deleted as the gate: zero words, fieldless words, negative/past-end onsets, conf 7, duplicate onsets all
pass it (Ravi r2 planted), and its schema is not what BEAT-AUDIO-LINK consumes. New:
```yaml
deliverables: [
 {"kind": "file", "path": "<words_file>", "check": "bash -c \"jq --slurpfile w <words_file> --arg bid <beat_id> --arg take <take_name> --arg sha <take_sha256> --argjson dur <take_duration_s> '{schema:\\\"compartments/3\\\",unit:{id:\\\"wrapper\\\",visual:{background:{asset:\\\"wrapper-bg\\\"}},scenes:[],beats:[{id:$bid,audio:{take:$take,take_sha256:$sha,take_dur_s:$dur,lead_s:0,tail_s:0,transcript:([.unit.beats[]|select(.id==$bid)][0].text),words:$w[0]}}]}}' <unit_file> > /tmp/<instance_id>-wrapper.json && python3 plans/core/compartments/compartments_core.py check /tmp/<instance_id>-wrapper.json --take-root <take_root>\""},
 {"kind": "file", "path": "<words_file>", "check": "jq -e --argjson floor <confidence_floor> '(.items|length>0) and all(.items[]; (.conf>=$floor and .conf<=1 and (.id|type==\"string\") and (.w|type==\"string\")))' <words_file>"},
 {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "<shared note check, shell fix 12, --require aligner,result,next --words result:3,next:3>"}]
```
Notes for main: (a) the wrapper's `unit.visual.background` is load-bearing — without it core emits C17 and
the good table exits 1 (run above). (b) `--take-root` makes C19 recompute the real take sha/duration, so
pinning is no longer self-asserted. (c) core does not read `conf`; the jq is the confidence-floor gate only.
(d) If main prefers not to embed the wrapper jq in the type, the alternative is a named script gap —
`audio_checks.py words <words_file> --unit <unit_file> --beat <beat_id> --take-root <take_root> --floor <confidence_floor>`
as an OPS-INFRA-REPAIR job, type HELD on it; do not name that command in deliverables until it exists.
Planted-fail → refuse / good → pass (run above): t0 past take end → core 1; empty items → core 1 + jq 1;
wrong word vs locked text → core 1 (C27); stale take_sha256 → core 1 (C19); overlapping onsets → core 1;
conf 7 → jq 1; good table → core 0 + jq 0.

Body replacements:
- §1 current: `Word timings from take. Ready when: AUD-VOICE-TAKE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.`
  → shell Start + HELD-on-aligner statement.
- §2 → `1. take_record (take sha/duration) 2. beat.text locked words 3. audio/transcript/structure standards`
- §3 current step 2 (`2. extract onsets with ids/confidence. (~2 min)`) →
  `2. Align (2 min): run the pinned forced aligner (name/version/command recorded in the note) against
  exactly the locked beat text — forced alignment, never free transcription; map items to beat-local ids
  w1..wn in text order with t0/t1 take-local seconds and conf in [0,1]; any word below <confidence_floor>
  = HELD held_on that word id, never seal an invented onset. Stressed-onset flag for MG-EFFECT (V3) is NOT
  in this schema — flag D5.`
  Step 1 adds: recompute `sha256sum <take_file>` == <take_sha256> before aligning.
  Step 3: checks + planted refusals; readback re-runs the wrapper core check at the sealed sha; note records
  aligner name/version/command + invalidation fan-out (take sha change invalidates this instance and BEAT-AUDIO-LINK).
- §4 current bullet 2 (`- onset per word; confidence stated.`) → bullets: core C02–C05/C18/C19/C26/C27 on the
  wrapper, conf floor jq, consumers ASSET-REGISTER/BEAT-AUDIO-LINK manifest `words{take_sha256, items}`.
- §5 trailers `Job-Type: AUD-WORD-ONSETS@v3`. §6 shell + aligner/confidence HELD exits.

HELD conditions (named plan jobs, instances do not mint before them):
OPS-INFRA-REPAIR instance "install + pin forced aligner (name/version/command) for AUD-WORD-ONSETS";
standards-keys job D2 for `onset_min_confidence` + aligner tolerance. Estimate 4/5/10 is credible only
after the aligner job lands; until then the bucket is fiction (Ravi r2) and the type says so in do_not_pick_when.

---

## 3. AUD-EDIT v2 → v3 (parameterised by kind; est 5→7 / bucket 5→10 / kill 10→20, proposed)

Exact field replacements:
- `title: "Edit audio trim/loop/loudness"` → `title: "Edit one audio asset: trim, bar-edit/loop (music only), loudness-match"`
- `subgroup: readiness` → `subgroup: audio`
- `ready_when: "depends_on ASSET-PLAN instance DONE at sha naming edit brief"` →
  `ready_when: "producer instance DONE at source sha for the kind — AUD-VOICE-TAKE (voice) | AUD-MUSIC-FIND (music) | AUD-SFX-FIND (sfx) — AND ASSET-PLAN row naming the edit brief (operations, target duration) AND audio standards carry the kind's bounds; a brief with no source file at sha is NOT ready"`
- `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` →
  `do_not_pick_when: "source sha mismatched; kind bounds standard missing (STOP at mint, D2); loop requested for kind voice (A2 forbids — re-mint as retake, never loop a voice take); ducking baked into a music edit (A2: ducking is a JSON/mix decision)"`
- `filter_tags: [asset, execute, transcript-or-pdf-ready]` → `filter_tags: ["asset", "audio", "edit"]`
- `inputs: ["ASSET-PLAN DONE at sha"]` →
  `inputs: ["source audio file @sha from the kind's producer", "ASSET-PLAN edit brief row", "audio + structure standards (A2, A4, A5, A6, A8, S1, S2)"]`
- `output: "edited audio duration delta flagged, signal and loudness checks pass"` →
  `output: "output_file edited per brief + edit_record JSON {kind, input_sha256, output_sha256, duration_before, duration_after, delta_flag, operations[], ffmpeg_cmd, lead_s, tail_s, dependents[]} where delta_flag is computed against the standards threshold, never asserted"`
- `estimated_minutes: 5 / size_bucket: 5 / kill_at_minutes: 10` → `7 / 10 / 20` (steps below sum to 7;
  three kinds + re-measure + invalidation fan-out do not fit the old 5 — flag D4 if main keeps 5, then steps must shrink on paper honestly).
- `review_method: …sample 5…` →
  `review_method: "every deliverable command exits 0; non-maker replays ffmpeg_cmd from the record and confirms output sha/duration, and re-runs planted refusals (hot output, delta lie, voice loop, swapped output)"`
- `standards_groups: [audio]` → `standards_groups: ["audio", "structure"]` (S2 audio is the only stored time; S1 trimmed silence → lead_s/tail_s JSON values)
- `instance_fill: [objective, source, scope, target_files, target_paths, audio_file, record_file, lead_inbox]` →
  `instance_fill: ["scope.asset", "source=[<source_file> @sha, <asset_plan> @sha]", "target_files=[<output_file>, <edit_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={audio_kind=voice|music|sfx from plan row, source_file, source_sha256, output_file, edit_record, lufs_min, lufs_max, tp_max (kind bounds: voice=standards.audio.take_lufs/take_tp_max, music/sfx=found_audio_lufs/found_audio_tp_max), audio_min_mean_db=standards.audio.audio_min_mean_db, dur_min_s, dur_max_s (brief target duration ± tolerance named at mint; sfx also <= standards.audio.sfx_max_seconds, music >= standards.audio.music_min_seconds), delta_threshold_s=standards.audio.delta_threshold_s, lead_inbox}"]`
- `compartment: beat` → keep `beat` in the type with mint rule in §1: compartment follows kind at mint
  (voice/sfx beat, music video) written into the instance copy — **flag D4**: if commit_check forbids an
  instance compartment differing from the type, split AUD-EDIT-MUSIC instead; do not silently ship beat-for-music.
- `info_flow: "PDF->assets"` → `"assets->assets"` only with D1 (edit flows asset→asset; PDF never read).

Deliverables — current line 31 whole-line replacement. Current d1 `asset_checks.py audio` (nonexistent,
good/hot both exit 2) and d2 `jq -e '.duration_delta_flagged==true' <record_file>` (bare boolean:
`{flagged:true, before:2, after:99}` passes, no-delta edit forced to lie) are both deleted. New:
```yaml
deliverables: [
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py loudness <output_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>"},
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py signal <output_file> --min-db <audio_min_mean_db>"},
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <output_file> --min <dur_min_s> --max <dur_max_s>"},
 {"kind": "file", "path": "<edit_record>", "check": "jq -e --arg src <source_sha256> --argjson thr <delta_threshold_s> --argjson dmin <dur_min_s> --argjson dmax <dur_max_s> '(.kind|IN(\"voice\",\"music\",\"sfx\")) and (.input_sha256==$src) and (((.duration_after-.duration_before)|fabs) as $d | ($d<=$thr or .delta_flag==true) and (.delta_flag==($d>$thr))) and (.duration_after>=$dmin and .duration_after<=$dmax) and (.kind!=\"voice\" or (.operations|index(\"loop\")|not)) and (.lead_s>=0 and .tail_s>=0) and (.ffmpeg_cmd|startswith(\"ffmpeg \"))' <edit_record>"},
 {"kind": "file", "path": "<edit_record>", "check": "bash -c \"test \\\"$(sha256sum <output_file> | cut -d' ' -f1)\\\" = \\\"$(jq -r .output_sha256 <edit_record>)\\\"\""},
 {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "<shared note check, shell fix 12>"}]
```
(duration_after is tied to the real file by the duration-bounds check on <output_file> with the same
mint bounds the jq enforces on the record; output_sha256 is tied by the sha bash check. edit_record is
JSON because operations[]/dependents[] are arrays — record-* modes cannot read it, hence jq/bash.)
Planted-fail → refuse / good → pass (run above): hot output loudness → 3, good → 0; silent output signal → 3;
delta record `{before:2, after:99, flag:false, voice+loop}` jq → 1; zero-delta `flag:true` lie jq → 1;
sane record jq → 0; swapped output sha-tie → 1, matching → 0.

Body replacements:
- §1 current: `Edit audio trim/loop/loudness. Ready when: audio file. …` → shell Start + kind/compartment
  mint rule + "AUD-EAR-VERDICT retake is a trigger for a voice edit, named in the instance objective."
- §2 → `1. edit brief row (operations, targets) 2. source record/provenance 3. audio+structure standards`
- §3 current step 2 (`2. trim loop loudness-match; retake duration-delta flag. (~3 min)`) →
  `2. Edit (4 min): per kind — voice: trim only, loop forbidden (A2), trimmed silence written back as
  lead_s/tail_s in the record (S1); music: bar-edit/loop at recorded bar points, ducking never baked;
  sfx: trim to <= sfx_max_seconds. Loudness-match to the kind bounds. Record every operation + the exact
  ffmpeg_cmd, duration_before/after measured, delta_flag computed vs <delta_threshold_s>.`
  Step 1 adds: verify `sha256sum <source_file>` == <source_sha256> and kind fixed at claim.
  Step 3 (2 min): re-measure sealed output (loudness/peak/duration/sha), checks + planted refusals,
  **fan-out**: voice edit invalidates that beat's AUD-WORD-ONSETS + BEAT-AUDIO-LINK instances
  (`jobs.py invalidate <id> --reason source-sha-changed`, listed in edit_record dependents[]; n-1744),
  seal + readback recomputing sha/duration of fetched output, note.
- §4 current bullet 2 (`- loudness/duration measured; delta flag if retake.`) → bullets per deliverable above.
- §5 trailers `Job-Type: AUD-EDIT@v3`. §6 shell + kind-bounds HELD exit.

HELD condition: `delta_threshold_s` (and voice take bounds, D2) must exist as standards keys before mint;
music/sfx bounds already exist (A5/A6/A10/A11).

---

## 4. IMG-EDIT v2 → v3 (one operation; est 5→7 / bucket 5→10 / kill 10→20, proposed; alpha HELD)

Exact field replacements:
- `title: "Edit image cutout/variant"` → `title: "Edit one image: cutout, cleanup, or crop (one named operation)"`
- `subgroup: readiness` → `subgroup: image`
- `ready_when: "depends_on ASSET-PLAN instance DONE at sha naming edit brief"` →
  `ready_when: "IMG-FIND or IMG-GENERATE instance DONE at pinned source sha (registered approved source) AND ASSET-PLAN row naming the one operation (cutout|cleanup|crop) and anchor AND asset_checks alpha/anchor modes landed (OPS-INFRA-REPAIR alpha job DONE) for cutout/cleanup operations"`
- `do_not_pick_when: "held_on input missing, frozen span, maker would review own work"` →
  `do_not_pick_when: "alpha/anchor checker modes missing for a cutout/cleanup instance (HELD on the OPS-INFRA-REPAIR alpha job — dims/content cannot refuse an opaque copy, planted below); source sha mismatched; device variants requested (player scales; smaller variant breaks V8, duplicate breaks V2 — never mint variants)"`
- `filter_tags: [asset, execute, transcript-or-pdf-ready]` → `filter_tags: ["asset", "image", "edit"]`
- `inputs: ["ASSET-PLAN DONE at sha"]` →
  `inputs: ["source image @sha + its provenance record from IMG-FIND/IMG-GENERATE", "ASSET-PLAN edit brief row (operation, panel cite, sticker?)", "visual + structure standards (V2, V4, V8, V9, V10, S1, S4, S5)"]`
- `output: "edited image dimensions and content variance pass, provenance recorded"` →
  `output: "output_file with the one named operation applied (cutout: alpha criterion per alpha mode; V4 die-cut sticker treatment when the plan row says sticker), anchor preserved within tolerance, plus edit_record (key: value) carrying source provenance forward + operation + source/output sha256 + anchor_x/anchor_y"`
- `estimated_minutes: 5 / size_bucket: 5 / kill_at_minutes: 10` → `7 / 10 / 20` (flag D4 with AUD-EDIT).
- `review_method: …sample 5…` →
  `review_method: "every deliverable command exits 0; non-maker opens output over a contrasting background and confirms the cut-out/anchor, and re-runs planted refusals (opaque copy, fully transparent, shifted anchor, small image)"`
- `standards_groups: [visual]` → `standards_groups: ["visual", "structure"]` (S5/S4 provenance+licence carried; S1 anchor as JSON value)
- `instance_fill: [objective, source, scope, target_files, target_paths, image_file, width, height, lead_inbox]` →
  `instance_fill: ["scope.asset", "source=[<source_file> @sha, <asset_plan> @sha]", "target_files=[<output_file>, <edit_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={operation=cutout|cleanup|crop from plan row, source_file, source_sha256, output_file, edit_record, frame_w=standards.visual.image_min_px[0], frame_h=standards.visual.image_min_px[1], min_std=standards.visual.image_min_std, provenance_keys=found_provenance_keys (S5) for IMG-FIND source | image_provenance_keys (V9) for IMG-GENERATE source, licence_allow=standards.structure.licence_allow, anchor_x, anchor_y, anchor_tol (from plan row; anchor = normalised point that must survive the edit), lead_inbox}"]`
  (old `width`/`height` tokens deleted — they had no stated standard source; V8 tokens replace them.)
- `compartment: scene` → keep `scene` for v3, **flag D6**: n-1743 proposed `unit` to match ASSET-REGISTER's
  manifest compartment; ASSET-REGISTER is itself v2/broken, so decide when it is rewritten — anchor
  coordinates must mean one thing, and the type must state which. Do not change silently in this bump.
- `info_flow: "PDF->assets"` → `"assets->assets"` only with D1.

Deliverables — current line 31 whole-line replacement. Current d1
`asset_checks.py image <image_file> --width <width> --height <height>` (nonexistent mode; good cut-out and
opaque copy both exit 2) deleted. New (every mode verified present):
```yaml
deliverables: [
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <output_file> --min-w <frame_w> --min-h <frame_h>"},
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py content <output_file> --min-std <min_std>"},
 {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <output_file>"},
 {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <edit_record> --require <provenance_keys> --licences <licence_allow>"},
 {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <edit_record> output_sha256 <output_file>"},
 {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <edit_record> --equal 'operation=<operation>;source_sha256=<source_sha256>'"},
 {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <edit_record> --numeric anchor_x:<anchor_x_min>:<anchor_x_max>,anchor_y:<anchor_y_min>:<anchor_y_max>"},
 {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "<shared note check, shell fix 12>"}]
```
(`anchor_x_min/max`, `anchor_y_min/max` = anchor ± anchor_tol computed at mint, added to resolve;
record-values takes literal bounds, it cannot subtract a tolerance token.)
For IMG-GENERATE sources the provenance check drops `--licences` (V9 keys, no licence) — mint chooses the
form by source kind and says so in the instance; main decides whether that is one type or a resolve-time switch (flag D6).
Planted-fail → refuse / good → pass (run above): small image dims → 3; fully-transparent content → 3
(dims alone → 0, which is why dims is never the only check); flat opaque content → 3; png-bytes-named-.jpg
still-ext → 3; missing provenance keys → 3; swapped output record-sha-full → 3; anchor outside bounds
record-values → 3; sane record/image → 0 on all.
**Alpha gap, stated not faked:** an opaque photographic copy passes dims+content+still-ext (all → 0, run
above). No existing mode refuses it or a shifted-anchor cut-out with clean alpha. Therefore cutout/cleanup
instances are HELD on the named plan job below; the v3 type must not claim alpha proven by dims/content,
and no `asset_checks.py alpha …` command appears in deliverables until the mode exists.

Named plan job (HELD): OPS-INFRA-REPAIR instance "asset_checks alpha + anchor modes" —
`alpha <file> --max-semi-frac <token> --min-opaque-frac <token>` (semi-transparent fraction = fringe
measure; opaque fraction refuses emptied cut-out; feasibility planted in n-1743: dirty fringe semi 0.0591 /
opaque 0.0 vs clean disc semi 0.0 / opaque 0.5017) and anchor verification against source within tolerance,
with planted cases opaque copy / fully transparent / shifted anchor in `--selftest`. When it lands, IMG-EDIT
v4 adds the alpha deliverable and drops the HELD condition; crop-only instances may mint before it
(crop needs no alpha) if main agrees — flag D6.

Body replacements:
- §1 current: `Edit image cutout/variant. Ready when: image asset. …` → shell Start + one-operation rule +
  alpha HELD statement + consumers ASSET-REGISTER (registers result), BEAT-VISUAL-ADD (places it).
- §2 → `1. cited panel / plan row (operation, sticker?, anchor) 2. source provenance record 3. visual+structure standards`
- §3 current step 2 (`2. cut-out transparency cleanup variants phone/desktop. (~3 min)`) →
  `2. Edit (4 min): apply the one named operation only — cutout (alpha cleanup to the alpha-mode criterion;
  V4 cream/shadow/float sticker treatment when the plan row says sticker), cleanup, or crop. No phone/desktop
  variants. Preserve the anchor point within <anchor_tol>. Write edit_record key: value lines carrying every
  source provenance key forward unchanged (S5/V9) plus operation, source_sha256, output_sha256, anchor_x, anchor_y.`
  Step 1 adds: verify `sha256sum <source_file>` == <source_sha256> (claim fixes which approved image is edited).
  Step 3 (2 min): checks + planted refusals; readback re-opens the sealed image and re-runs dims/content/
  still-ext + sha256 on fetched bytes; note.
- §4 current bullet 2 (`- alpha clean; variants sized; anchor preserved.`) → bullets per deliverable +
  explicit "alpha proven only by the alpha mode (HELD job), never by dims/content".
- §5 trailers `Job-Type: IMG-EDIT@v3`. §6 shell + alpha HELD exit.

---

## Decision flags for main / leads (nothing below is silently decided in the pack)

- **D1 info_flow:** `transcript->assets` (VOICE, ONSETS) and `assets->assets` (AUD-EDIT, IMG-EDIT) are not
  in check_types.py FLOWS `{conversation->standards, transcript, transcript->PDF, PDF->assets, assets->JSON,
  assets+PDF->JSON, JSON->live, A/B, review, ops}`. Authoring v3 with the honest labels defects check_types
  unless FLOWS is extended in the same commit (checker edit, lead decision). Alternative: keep `PDF->assets`
  and keep the mislabel Ravi flagged twice. Recommendation: extend FLOWS (precedent: `assets+PDF->JSON`
  added r-686) in the same commit as the four v3 files.
- **D2 standards keys job:** add keyed values for A4 take loudness (`take_lufs`, `take_tp_max`),
  `onset_min_confidence`, aligner tolerance, `delta_threshold_s` (and alpha fractions with the alpha job).
  Until then VOICE/ONSETS/AUD-EDIT-voice instances STOP at mint on unresolvable tokens. Values are a
  leads/Hadi standards decision; the pack names no numbers in types.
- **D3 cross-type edits not in these four files:** UNIT-AUDIO-PASS v3 children
  `[BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, JSON-CHECK]` must gain AUD-VOICE-TAKE +
  AUD-WORD-ONSETS before BEAT-AUDIO-LINK (nothing mints them today; BEAT-AUDIO-LINK ready_when already
  waits on both DONE). That is a UNIT-AUDIO-PASS version bump by its owner, listed here so the four v3s
  do not land orphaned.
- **D4 AUD-EDIT/IMG-EDIT estimate + compartment:** est 7/bucket 10/kill 20 proposed for both (steps sum
  honestly); AUD-EDIT compartment-follows-kind at mint vs splitting AUD-EDIT-MUSIC needs commit_check
  confirmation. Either decision changes front matter, so main settles before authoring, not after.
- **D5 stressed onsets:** MG-EFFECT consumes stressed onsets (V3); the compartments/3 items schema has no
  stress flag. Adding one is a schema/core decision, not an ONSETS v3 field invention.
- **D6 IMG-EDIT open points:** compartment scene vs unit (decide with ASSET-REGISTER rewrite);
  provenance check form switch by source kind (found vs generated); whether crop-only instances mint
  before the alpha job lands.
- **D7 onsets wrapper embedding:** the wrapper-jq deliverable is runnable as written (planted above) but
  long; alternative is the `audio_checks.py words` script gap + HELD. Main picks; pack recommends shipping
  the wrapper (no new script dependency) and filing the script job as cleanup, not a blocker.

Order for main: VOICE-TAKE → WORD-ONSETS (sha chain; ONSETS instances HELD on aligner+D2 regardless),
AUD-EDIT (D4 first), IMG-EDIT last (alpha HELD). All four v3 files + D1 FLOWS extension in one commit,
check_types + types_lint clean, planted refusals re-run at authoring time.
