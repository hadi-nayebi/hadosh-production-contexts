---
id: N-768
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

# N-768 CODE B001-B035 consolidated-fix verify (simulation only)

Verdict: **PASS (simulation)** — `patch-consolidated-fix-n762.json` ops 1+2 on top of
`patch-B001-035-consolidated-n743.json` (replacing its B010 op) reach Ravi-only
strict 41/41 in memory. Not applied, not player-verified, no self-review.
`integrated/` read-only; chunk SHA-256s identical before/after sim.

Strict rule: `asset == voices.ravi AND voices.hadi is null`.
Python-loaded 7 chunks `integrated/section-zero/b001-005.json`…`b031-035.json`
(41 voice entries with `voices`), deep-copied, simulated in memory only.

## Claims (3)

1. **All 3 n762 ops: targets exist, file/path exact, before-values match.**
   - op1 B010 `voice-10` at `b006-010.json audio_runs.audio-2[3]`:
     before `{asset: voice-10-revised, voices:{hadi: voice-10-revised, ravi: ravi-b010, previous: null}}` = actual ✓
     (fixes N-750 blocking conflict + default-asset trap; after `asset=ravi-b010, hadi=null` strict ✓).
   - op2 B031 `voice-031` at `b026-030.json audio_runs.audio-6[5]`:
     before `{asset: line-b031, voices:{hadi: line-b031, ravi: ravi-b031, previous: null}}` = actual ✓
     (after `asset=ravi-b031, hadi=null` strict ✓).
   - op3 conditional B007 `voice-07` at `b006-010.json audio_runs.audio-2[0]`:
     before `{asset: ravi-b007, voices:{hadi: null, ravi: ravi-b007, previous: voice-07-take}}` = actual ✓.
   After-assets `ravi-b010`/`ravi-b031`/`ravi-b007` all present in target chunk `assets` dicts
   (ravi-b031 src `assets/audio/voice/placeholder-ravi/B031_ravi.wav`, speech 0.115–2.053s in 2.1525s slot).
2. **Full sim: before 3/41 strict → after 41/41 strict, 0 conflicts.**
   Applied 38 (36 clean n743 ops + n762 ops 1+2), skipped 2 (n743 B010 replaced by op1;
   B015 `voice-15` no-op, already strict), conflicts 0, traps after: none.
   Previous-null variant: 40/41 after ops 1+2 (sole trap B007 `previous='voice-07-take'`);
   41/41 only if conditional op3 also approved/applied (39 applied).
3. **Blockers remain for Ravi (sim PASS ≠ film PASS).**
   - `integrated/assets/audio/voice/placeholder-ravi/B010_ravi.wav` file absent locally
     (asset entry + sha256 `f6562f96…` present in `b006-010.json`; B031 wav present) — ensure file ships.
   - B010 timing: ravi-b010 take 4.880s vs slot 46.0567–50.8117 (4.755s) — check overlap/retime in player.
   - `hadi:null` on B010/B031 breaks dual/Hadi mode unless selector overrides — confirm Ravi-only intent.
   - Rulings: B007 `previous` nulling (provenance loss), B031 entry living in `b026-030` chunk (op fixes in place, does not move).
   - Voice identity + timing require player check; Ravi to review/apply. verified 0.

## Counts
voice entries 41 · before strict 3/41 · n762 ops 3 (2 + 1 conditional), targets/before 3/3 match ·
sim applied 38 (39 with op3) · skipped 2 · conflicts 0 · after strict 41/41 ·
previous-null 40/41 (41/41 with op3) · verified 0 · wrong 0 · duplicates 0 · gaps_closed 0 · plan_ready no
