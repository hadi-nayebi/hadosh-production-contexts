---
id: N-797
beat: B001-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-797 CODE B001-B035 voice blocker recheck — all still present, no apply

Python recheck of N-788's blockers against `integrated/section-zero/*.json`
and `patch-voice-gaps-n765.json`. No edit to `integrated/`, no apply.

## Claim 1 — cue/listen blocker: STILL PRESENT

Patch unchanged in substance: 40 entries, `apply:false`,
`integrated_untouched:true`; dispositions none 32 / hold 3 / trim 5.
Entry keys still only `prev/prev_time/next/next_time/delta_s/type/
disposition/reason/action`; action keys only `op/keep_gap_s/clip/from/to/
trim_s/gate` — zero asset, target-file, or cue (speech onset/offset,
lead-silence, threshold) fields. All 5 `set_clip_end` trims still gated on
Ravi/player listen, and integrated clip times still equal the untrimmed
`from` values (trims not applied): voice-006 [20.17, 23.85]→23.565,
voice-b032-01 [198.665, 201.625]→201.155, voice-b032-02
[201.155, 203.915]→203.75, voice-b032-03 [203.75, 206.75]→206.27,
voice-b032-04 [206.27, 209.43]→208.79. B032-05 spill also unchanged:
[208.79, 210.79], still past the 209.878 beat end cited in N-788, no trim
proposed. Measured speech-end + lead offset + listen verdict per clip
still owed by Ravi; nothing in `integrated/` supplies them.

## Claim 2 — asset/default blocker: STILL PRESENT

All 6 Ravi wavs still absent in both trees (python `exists=False`, 12/12):
`assets/audio/voice/placeholder-ravi/B006_ravi.wav` and
`B032-0{1..5}_ravi.wav` under both `ravi-fix/` and `ravi-fix/integrated/`
(other beats' Ravi wavs are present in integrated, these 6 are not), so
sha256/duration/sample-rate still unverifiable. Registry entries still
present 6/6 (`ravi-b006`, `ravi-b032-01..05`, each with `src`+`sha256`).
Default `asset`/`voices.hadi` still `line-b006` / `line-b032-01..05` with
no registry entry, 6/6 — Ravi still to confirm Ravi-only mode selects
`voices.ravi` / default unreachable, or remove/replace it (Hadi must not
supply these). Patch still lacks a target file per trim
(`b001-005.json` / `b031-035.json`).

## Claim 3 — closure: NOTHING CLOSED

No N-788 closure condition is met for any of the 6 clips: (a) wav absent,
(b) speech-end unmeasured, (c) no listen verdict on record in
`integrated/` or the patch. `apply:false` correctly stands,
gaps_closed 0, plan_ready no. Next step unchanged: Ravi supplies wavs +
speech-end/lead measures + listen verdicts; any audible tail goes to
Hadi's shift-vs-accept call. Ravi reviews.
