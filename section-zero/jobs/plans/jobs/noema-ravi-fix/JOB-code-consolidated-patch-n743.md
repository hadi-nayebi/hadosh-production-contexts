---
id: N-743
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

# N-743 CODE B001-B035 consolidated strict patch

Output: `patch-B001-035-consolidated-n743.json` (`applied: false`).
Method: Python `json.load` over the unique set of `patch-*-strict-*.json`
plus `patch-B010*.json`/`patch-B013*.json`/`patch-B014*.json` (B013/B014 are
already in the strict glob; deduped at file level) = 10 source files, per
`JOB-code-patch-manifest-n732.md`. Canonical entries = `patches`/`changes`/
`clips` array, or the single top-level before/after object (N-714/N-715/
N-716; N-714's field-level `changes` kept inside its entry, not counted as
entries). Merged sorted by (beat, id), deduped by (beat, id), each entry
carries `source_file`/`source_job` + original entry verbatim; per-file
metadata preserved under `source_file_metadata`. `integrated/` NOT edited.
No self-review; Ravi reviews. Ravi-only: zero non-Ravi, one clip = hard FAIL.

## Counts (re-parsed, matches N-732 manifest)

10 files; per-file entries 5+3+1+3+1+1+5+5+5+9 = 38 listed, 38 merged,
37 effective changes, 1 no-change (B015 voice-15, `after: null`, already
strict). Beats with an entry 33/35; beats with an effective change 32/35
(no effective change: B007, B015, B031).

## Claims (3)

1. **Zero duplicates, zero conflicts:** all 38 entries have unique
   (beat, id) keys; `duplicates_dropped: []`, `conflicts: []` in the
   consolidated file. No two source patches fight over the same clip
   (multi-entry beats are distinct clips: B032×5, B033×2).
2. **One strict failure survives consolidation — B010 voice-10:**
   `after.asset='voice-10-revised' != voices.ravi='ravi-b010'`
   (hadi:null, but default-asset trap remains; flagged in
   `strict_failures_in_after`, with N-716's reviewer flags preserved in the
   entry). The other 36 effective `after`s pass asset==voices.ravi AND
   voices.hadi==null. Consolidated patch is therefore NOT strict-clean
   as-is; Ravi must rule on B010 asset before apply.
3. **Coverage gap unchanged:** B007 has no entry (strict per N-724 counts,
   needs none) and B031 voice-031 remains unpatchable (N-722:
   `unpatchable_in_file`, no entry/ravi asset in b031-035.json; trap spill
   in b026-030.json per N-721). Until Ravi rules where voice-031 is
   defined/patched, B001-B035 cannot reach Ravi-only PASS.

Blocker: Ravi review/apply + B010 asset ruling + B031 voice-031 ruling +
player voice-identity check. plan_ready: no.
