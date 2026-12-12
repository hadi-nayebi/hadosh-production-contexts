---
id: N-725
beat: B011-B015
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
verified: 0
wrong: 0
json_writes: 1
---

# N-725 CODE B011-B012+B015 Ravi-only audit+patch (proposal, not applied)

Context: Ravi-only = zero non-Ravi voice; one non-Ravi clip = hard FAIL.
Strict test: `asset == voices.ravi AND voices.hadi is null`.
Python-read `integrated/section-zero/b011-015.json` only; B013 (N-714) and
B014 (N-715) excluded. Integrated file NOT edited; no self-review.

## Claims (3 max)

1. **B011+B012 are default-asset traps (2/3 FAIL).** B011 `voice-11`:
   `asset:"voice-11-revised"`, `voices:{hadi:"voice-11-revised",ravi:"ravi-b011",previous:null}`,
   time `[50.986667,53.266667]`, gain `0.7021`. B012 `voice-12`:
   `asset:"voice-12"`, `voices:{hadi:"voice-12",ravi:"ravi-b012",previous:null}`,
   time `[54.178333,59.218333]`, gain `0.8785`. Default/fallback = Hadi take
   on both — hard FAIL in Ravi-only mode. Ravi assets exist in-file:
   `ravi-b011` (`assets/audio/voice/placeholder-ravi/B011_ravi.wav`,
   sha256 `87fbdc832a4e16f1b39528018000e25f59d500e72d70da21b04d614cef71eb69`),
   `ravi-b012` (`.../B012_ravi.wav`,
   sha256 `44777aa65cb0a601ee16bd9f850d8ed7a92163dafd72277663d941d7ec00b0f2`).
2. **B015 already strict PASS (1/3), no change.** `voice-15`:
   `asset:"ravi-b015"`, `voices:{hadi:null,ravi:"ravi-b015",previous:null}`,
   time `[74.911667,83.031667]`, gain `0.8759`. This is the pattern the
   B011/B012 patch mirrors.
3. **B015 'twice' picture token missing.** Narration/caption contain
   "twice" ("give anything twice yacht's number… That \"twice\" belongs…")
   but `on_screen_text:["galleon","yacht","anything","2","4","8"]` has no
   "twice" token. Flagged in patch file, not patched here (picture node
   not identified in this job).

## Patch written

`patch-B011-012-015-strict-n725.json` (valid JSON, `applied:false`):
B011 `asset→ravi-b011, voices.hadi→null`; B012 `asset→ravi-b012,
voices.hadi→null`; B015 no-op. Times/gains unchanged.

## Counts

audited 3 · strict_pass 1 (B015) · trap_fail 2 (B011,B012) ·
verified 0 · wrong 0 · duplicates 0 · gaps_closed 0 · plan_ready no

## Blocker

Ravi review + apply patch to live file, then player voice-identity and
timing/gain check for `ravi-b011`/`ravi-b012`; B015 'twice' picture token
needs a separate fix. Until applied, B011/B012 remain Ravi-only hard-FAIL
risks.
