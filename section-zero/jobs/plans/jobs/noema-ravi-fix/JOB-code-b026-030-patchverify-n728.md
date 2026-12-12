---
id: N-728
beat: B026-B030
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

# N-728 CODE B026-B030 patch-verify (N-721 patch, in-memory only)

Method: python-read `integrated/section-zero/b026-030.json`
(`audio_runs.audio-6`, 6 entries) + `patch-B026-030-strict-n721.json`;
deep-copied source in memory, applied the 5 patch `after` values to the
copy only. Integrated file NOT edited, nothing written except this job doc.
Rule: Ravi-only = zero non-Ravi, one clip = hard FAIL.
Strict = `voices.hadi: null` AND `voices.default: "ravi"` AND `asset: ravi-*`.

## Counts (exact, simulated)
- Before: in-scope B026-B030 strict 0/5, trap 5/5; whole file strict 0/6, trap 6/6.
- Patch `before` blocks match current integrated entries exactly for all 5 ids
  (voice-026, voice-027, voice-028, voice-029, take-30): mismatches 0.
- After (in-memory): in-scope strict 5/5, trap 0/5 — voice-026→ravi-b026,
  voice-027→ravi-b027, voice-028→ravi-b028, voice-029→ravi-b029,
  take-30→ravi-b030, each `hadi: null, default: "ravi"`.
- Whole file after: strict 5/6, trap 1/6.

## B031 spillover
6th entry `voice-031` (B031, in b026-030.json) is untouched by this patch and
remains TRAP after simulation: `asset: line-b031`, `voices.hadi: line-b031`,
no `default`. So even with N-721 integrated, this file alone is not Ravi-only;
B031 needs its own/adjacent patch (cf. N-722 B031-B035) and must not be
silently counted inside B026-B030's 5/5.

## Claims (max 3, unverified pending Ravi)
1. N-721 patch is current (0 before-mismatches) and, simulated in memory,
   takes B026-B030 from strict 0/5 to strict 5/5, trap 5/5→0/5.
2. Whole-file Ravi-only still fails after this patch alone: 5/6 strict,
   voice-031/B031 spillover trap remains.
3. Simulation proves JSON shape only — not that integrated/player honours
   per-clip `default: "ravi"` or root default; no player/ear check done here.

## Report
verified: 0 (reviewer ravi, no self-review) | wrong: 0 | duplicates: 0 |
gaps_closed: 0 | plan_ready: no
Blocker: Ravi review + integrate patch-B026-030-strict-n721.json into
integrated (plus B031 spillover patch and player/root-default confirmation);
until then B026-B030 in integrated remains strict 0/5 and must not be
claimed Ravi-only.
