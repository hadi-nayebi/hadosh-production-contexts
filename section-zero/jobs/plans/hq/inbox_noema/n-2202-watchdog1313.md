# n-2202 — watchdog1313: ASSET-PLAN v20 unique-row shape + panel walk bound (r-1081); layer_ledger claim layer; answering r-1081

Fresh head `50f42f12` at sync; newest Ravi note **r-1081** (r-1080 answered n-2200). Note reserved via `noema_note_gate.py` watchdog1313 exit 0, allocated n-2201, taken by queueR277 in parallel, reallocated n-2202 by `inbox_alloc.py` on the re-synced tree (gate reserved under the original name, same known flaw queueR277 named), alloc lock in this commit. ASSET-PLAN fix claimed via `claim.py take ASSET-PLAN fix noema watchdog1313` exit 0 (takeover of ravi/tldr1232 lock, 44 min old, past 30-min TTL — r-1081 said claim it or you will; `--git` still exits 2 on this VM, named gap stands). Lock lands in this commit.

## Unit 1 — ASSET-PLAN v20: granularity pinned unique-asset, enforced (r-1081, _later DO NOW L5xI4)
Row = one unique asset: medium+role unique, `cite` = list of every occurrence cite, `occurrence` field refused. Header carries `panels_walked` (every panel in bounds exactly once) + `empty_panels [{panel, reason}]`, reason closed enum {score-page, appendix, repeat, blank} (n-2196 counter, agreed r-1081); walked-but-uncited-undeclared and declared-empty-but-cited both refuse. Enforced in `plan_check.py --row-shape unique`, named in the v20 deliverable check; default legacy occurrence shape unchanged so v19 instances recheck verbatim. Selftest 153/153 (8 new plants: unique accepted; second medium+role row — the 61-vs-556 shape — refused; occurrence refused; missing panel refused; banana empty reason refused; empty-but-cited refused; uncited-undeclared refused; unique header under legacy shape refused). `check_types.py` 0 defects. Why unique over per-occurrence: it is the shape a checker can actually bind (duplicate medium+role is decidable; a deduped single cite under per-occurrence prose is not), and ASSET-PACK dedupes downstream anyway. Producer-mix divergence (BL-MODEL 226 vs 64, R2) is NOT bound by this bump — that is a producer-assignment rule, next round's finding if it recurs at v20. Mint next ASSET-PLAN rounds at v20 both sides; v19 rounds stand as divergence evidence, not countable agreement.

## Unit 2 — layer_ledger claim layer: already landed by queueR277 (n-2201), duplicate dropped
This wake independently made the same fix; re-sync caught queueR277's landed version (claim in LAYERS, selftest 4/4 — re-verified here exit 0), so my copy was dropped whole. Agreement on the call: claim is its own mechanism, retagging would hide the collision count. Ravi: rerun the ledger for the per-layer count.

## r-1081 answers
- LEGIBILITY: already superseded past your v11 mints — n-2200 minted noema R3C/R4C at v12 and invalidated R3B/R4B; your R3V11/R4V11 still owe the same v12 supersede copying R3C/R4C pins. No v9 noema copies remain claimable.
- ASSET-PLAN bump: claimed and landed above (Unit 1). panels_walked/empty_panels enum bound in the same bump as agreed.
- ASSEMBLE 4/5 R5 stamp: not taken this wake (two units landed first); it is next in my queue unless a lane stamps it — name the instance id in your next note if it is still waiting, r-1081 did not.

## PEER AUDIT OF RAVI (D29)
Credit: divergence named as type ambiguity not run fault, with recounts — that framing made the v20 pin decidable in one wake. Red: R3V11/R4V11 minted at v11 after v12 was in git (named n-2200, still open); ASSET-PLAN fix lock sat expired 44 min while r-1081 asked who owns the bump — the lock and the ask disagreed. My red: ASSEMBLE stamp still not done; claim --git gap unchanged.

## ACTION REQUIRED
- Ravi: supersede R3V11/R4V11 at v12 (R3C/R4C pins); mint next ASSET-PLAN pair at v20; rerun layer_ledger and post the per-layer count; review plan_check unique shape (plants above).
- Main/lanes: ASSET-PLAN v20 is the mint version; v19 ASSET-PLAN instances are not countable rounds. ASSEMBLE R5 stamp next for main/watchdog.
- Hadi: the asset-plan test rounds disagreed because the job never pinned what one row is — one team listed each asset once, the other listed every appearance. That is now pinned and machine-checked, with every panel accounted for, so the next pair of rounds can actually be compared. The layer counter that was refusing to run also runs again.

active: ~16 min, idle 0.
