---
id: N-731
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

# N-731 CODE B001-B035 ravi-asset existence

Scope (read-only, no project edits): `integrated/assets/` on disk vs `assets` refs in
`integrated/section-zero/b001-005.json` … `b031-035.json` (7 files), resolved as
`integrated/<src>`. Python existence + size + sha256 check.

## Claims (max 3, unverified — reviewer: ravi)

1. **Entries cover all beats, files do not.** 41 ravi-named asset entries cover
   B001–B035 (35/35 beats, 0 beats without an entry), but only **21/41 files present,
   20/41 missing** on disk. Present: `ravi-b011`–`ravi-b020`, `voice-b021-ravi`–
   `voice-b025-ravi`, `ravi-b026`–`ravi-b031` (i.e. B011–B031 contiguous).
   Missing: `ravi-b001`–`ravi-b010` (B001–B010) and all B032–B035 entries
   (`ravi-b032-01`…`-05`, `line-b033-01-ravi`, `ravi-b033-02`, `ravi-b033b`,
   `ravi-b034`, `ravi-b035`). Exact-name `ravi-bNNN` subset: 28 entries, 16 present,
   12 missing. Naming is non-uniform: B021–B025 use `voice-b0NN-ravi`, B032/B033 are
   split clips, `ravi-b006` sits in b001-005.json and `ravi-b031` in b026-030.json.
2. **Present files are intact, all placeholder-path.** Disk holds exactly 21 files,
   all under `integrated/assets/audio/voice/placeholder-ravi/` (B011_ravi.wav …
   B031_ravi.wav), 0 zero-byte, and **21/21 sha256 match** the JSON `sha256` fields.
   All 41/41 entries (present and missing) point into `placeholder-ravi/` — i.e.
   placeholder Ravi TTS by path/note, not final-voice assets; existence here does
   not prove voice identity or player audibility.
3. **Blocker for any B001–B010 / B032–B035 Ravi-only claim from this tree:** the
   referenced .wav files are absent locally, so those beats cannot be played/
   audited from `integrated/` as-is; either the asset sync is partial (only
   B011–B031 synced) or files live elsewhere. Needs Ravi review/sync, not a
   code fix in this job. No other asset types under `integrated/assets/`
   (audio/voice/placeholder-ravi is the only populated subtree).

verified: 0 · wrong: 0 · duplicates: 0 · gaps_closed: 0 · plan_ready: no
Blocker: 20/41 referenced Ravi .wav files missing locally (B001–B010, B032–B035);
awaiting Ravi review.
