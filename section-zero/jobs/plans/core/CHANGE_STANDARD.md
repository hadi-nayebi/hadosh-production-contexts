# CHANGE_STANDARD: the one route for every change to a built video

Video-agnostic. Applies to every edit on every unit of every video, whether it comes from Hadi, a reviewer, a gap finder or the A/B era. Source: Hadi 2026-12-20 22:01, 22:09, 22:52 and 23:00 ("standard across all future updates").

## 1. Row
Every change is one row in the ledger or lock plan, filled in before anyone edits:
- **what:** the visible result
- **where:** unit, beat, node id
- **layer:** asset, JSON, audio or player
- **existing asset used:** a new asset only with a written reason that no existing one can serve
- **references:** every other node or beat that reads this object
- **anchor:** the word or audio pointer it times to

## 2. Investigate, ≤5 min
One worker, one row, read-only. It writes the exact field, old value and new value, then stops.
Before writing them, the worker runs `checks/dependents.py <scenes> <node>` on every node the row changes. Each dependent it finds goes into the row with its own old and new value, or into a written reason that it stays. It searches the whole unit and film files, not just the beat and its neighbours. The check finds four kinds of dependent:
- a copy of the same picture: same asset id or identical box anywhere, e.g. `u2-twice-token-b013/14/15/16`, where B016 is in U2-S3;
- a baked overlay or companion that shares ≥2 key times and overlaps the box of the node or of any copy;
- a `$ref`, `@anchor` or id-valued consumer;
- an A/B override keyed by the node's id.

A change that leaves a dependent behind comes apart in two places. Anatomy a5 N1 found this case: moving `u2-twice-token-b014` 40 px left `u2-twice-pulse-b014` behind. On U1–U4, 18 of 43 layer nodes have such a companion, all real pairs: token/pulse, keeper/shadow, token/link. `migration_acceptance.py` fails any case that leaves a dependent untouched (check a2). If the row turns out to be more than one change, split it into several rows. A worker that goes over 5 min stops and logs the cause.

## 3. Change, ≤5 min
One queue item per row, never a batch. Each item has a small builder script (`builder.py in out`) that applies only its own field change to the fresh live head, so one conflict blocks only its own row.

## 4. Gates, automatic, in the train
validator → object continuity (one identity per object) → timing (no stored film-time literals; times are pointers to audio words) → browser startup gate at the candidate sha (cold load + reload, 0 missing) → publish `force=false` → fresh-fetch read back → mirror the same change to staging in the same cycle.

## 5. Check
Real-player frames where the change is on screen, including its entry and exit. Then a non-maker look for anything that is taste.

## 6. Record
Log `u1u4-edits.jsonl`-style timing lines (start, end, step, commit), update the ledger row and LIVE_LOG, and report the applied/total count.

## Rules carried with it
- Audio is the only stored time source. Clips are split or regenerated with the current voice whenever the structure needs it; the clone voice only swaps files at the end.
- Rich but intentional: no added animation, stand-ins or duplicates.
- A taste question becomes one row that Hadi sees; it never travels inside an objective fix.
