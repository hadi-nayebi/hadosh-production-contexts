---
id: N-760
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

# N-760 CODE B001-B035 broken-refs patch verify (simulate only)

Python-validated `patch-broken-refs-n753.json` read-only; simulated ops in a virtual destination map only — nothing copied, `integrated/` untouched (46 files, mtimes unchanged before/after).

## Claims (3)

1. **Ops count consistent:** 1,704 entries, `applied: false`; exactly 14 carry a `proposed_operation`, all `copy_file` (the 14 root `chip-*` ids in summary order); the other 1,690 are `unfixable-from-integrated` with no op. Summary arithmetic checks out (1,704 = 14 + 1,690; `integrated_inventory_files: 46` matches the live tree); 0 duplicate (id, source) pairs, 0 duplicate destinations.
2. **All 14 targets exist and match:** every op's `from` (`integrated/chips-b031-035/assets/opening/muse/final/chip-<name>.webp`) exists, its recomputed sha256 equals the entry's `declared_sha256`, the path suffix after the `chips-b031-035/` prefix equals the declared `src`, `to` is exactly `integrated/<src>`, and no destination pre-exists. `json_edit: null` on all 14 (alternative `src` repoint recorded but not simulated as chosen).
3. **Simulation passes 14/14:** applying all ops to a virtual filesystem yields 14/14 destinations populated with the declared sha256, no collisions, no JSON edits required. This verifies the patch is internally consistent and safely applicable as written — it does not close any gap: the 1,690 unfixable refs still need a full asset sync / Ravi source, and applying the 14 copies is Ravi's call.

## Blocker / next
Ravi review/approval to apply the 14 chip copies (or the `src`-repoint alternative) and sync the full asset tree for the 1,690. No self-review; reviewer: ravi. `integrated/` untouched.
