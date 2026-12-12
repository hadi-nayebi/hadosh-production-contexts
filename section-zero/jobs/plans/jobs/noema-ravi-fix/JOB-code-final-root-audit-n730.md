---
id: N-730
beat: B001-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
claims: 3
verified: 0
wrong: 0
---

# N-730 CODE B001-B035 final-root audit

Source (only file read, Python `json.loads`): `integrated/section-zero-b001-035.final.json`
Method: recursive walk for dicts with `voices` key; strict = `asset == voices.ravi AND voices.hadi is null`; trap/other = any other `voices` entry. Case-insensitive string counts for captions.

## Claims (max 3)

1. **Voice entries in root file: 0 total — 0 strict, 0 trap/other.** No dict in this file has a `voices` key; strings `voices`, `voices.ravi`, `voices.hadi` each occur 0 times. This does NOT prove Ravi-only zero non-Ravi: beats (7) and audio (7) are `$include` pointers to `section-zero/b001-005.json` … `b031-035.json` (`#/beats`, `#/audio_runs/audio-1..7`), 32 `$include` values total, so the actual voice entries live in fragments not read here. Root `voice_modes`: `default: "mixed"`, `modes.ravi: {order: ["ravi"], expect: "ravi", strict: true}` — Ravi-only mode is wired but is not the default. Assets registry: 1,673 entries, 42 audio files (41 wav + 1 mp3) — registry presence alone is not a voice-entry audit.
2. **Captions wiring: absent in root.** `caption` string count 0, `subtitle` 0, no caption keys. Any captions would have to come from included fragments/player, not this root.
3. **Blocker:** Ravi-only verdict for B001–B035 cannot be issued from the final root alone; requires resolving the 7 beat/audio fragment includes and applying the strict test per entry there, plus player check. Until then: unproven, not PASS, plan_ready: no.

verified: 0 · wrong: 0 · duplicates: 0 · gaps_closed: 0 · reviewer: ravi
