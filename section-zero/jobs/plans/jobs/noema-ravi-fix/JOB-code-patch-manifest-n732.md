---
id: N-732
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

# N-732 CODE B001-B035 combined-patch manifest

Method: Python `json.load` on the 10 named patch files in this dir; canonical
entry list per file = `patches`/`changes`/`clips` array, or the single
before/after object (N-714/N-715/N-716). Voice id = entry `id`/`clip` or
`before.id`. `integrated/` not edited. No self-review; Ravi reviews.

## Per-file counts (38 listed entries, 37 effective changes)

| File | Entries | Beats / voice ids |
|---|---|---|
| patch-B001-005-strict-n718.json | 5 | B001-B005: voice-01..voice-05 |
| patch-B006-009-strict-n724.json | 3 | B006 voice-006, B008 voice-08, B009 voice-09 |
| patch-B010-voice-n716.json | 1 | B010 voice-10 |
| patch-B011-012-015-strict-n725.json | 3 | B011 voice-11, B012 voice-12, B015 voice-15 (`after:null`, "already strict PASS, no change") |
| patch-B013-strict-n714.json | 1 | B013 voice-13 (2 field changes) |
| patch-B014-strict-n715.json | 1 | B014 voice-14 |
| patch-B016-020-strict-n719.json | 5 | B016-B020: voice-16..voice-20 |
| patch-B021-025-strict-n720.json | 5 | B021-B025: voice-021..voice-025 |
| patch-B026-030-strict-n721.json | 5 | B026-B029 voice-026..voice-029, B030 take-30 |
| patch-B031-035-strict-n722.json | 9 | B032 voice-b032-01..05 (5), B033 voice-b033-02 + voice-033b (2), B034 voice-034, B035 voice-035 |
| **Total** | **38 listed / 37 effective** | B015 entry is a no-change record |

## Claims (3)

1. **No overlaps:** 38 listed entries carry 38 unique voice ids; 0 duplicate
   voice ids within or across the 10 files, so no two patches fight over the
   same clip. (Multi-entry beats are distinct clips: B032×5, B033×2.)
2. **Coverage 33/35 beats patched:** every beat B001-B035 has ≥1 effective
   patch entry except B007 and B031. B007 needs none per N-724 counts
   (scoped 4, strict 1, patches = the other 3; B007 itself unnamed in file).
   B015/B033 strict clips (voice-15, voice-b033-01) correctly have no
   effective patch.
3. **Sole coverage gap = B031:** N-722 marks voice-031/B031
   `unpatchable_in_file` (no entry/ravi asset in b031-035.json); N-721 lists
   the same voice-031 as out-of-scope spill in b026-030.json, still trap
   (asset/hadi `line-b031`). Combined manifest cannot reach Ravi-only PASS
   until Ravi rules where voice-031 is defined/patched. All 10 patches are
   proposals only (applied:false / "NOT applied" / json_writes to integrated
   = 0 where stated) — nothing here is integrated or player-verified.

Blocker: Ravi review/apply + B031 voice-031 ruling + player voice-identity
check. plan_ready: no.
