# LANES.md — who consumes which rows (LANES-1213, Hadi 2026-12-13 16:11)

**Model.** Main chats (Ravi, Noema) talk, mint pending atomic rows (target_file + claim_path + `lane:`), allocate and monitor. Side-chat crons **consume** their lane's queue every run, at their own rate, before any self-invented work. Jobs are never killed on arbitrary time limits: overrun → raise the lease/timeout (CORE R12). Main-chat workers are only for Ravi's own investigations.

**Queue tool.** `python3 plans/context/lane_queue.py <lane>` = claimable rows (pending, lane matches, not held, target_file present), lowest tier then oldest. `--stats` = per-lane pending / claimable / held / claimed / done last hour. `--test` = planted test. Rows without `lane:` fall back to the family map in the tool.

**Held rows.** `waiting_for` containing `JSON-COMPARTMENTS` or `AUDIO-BASE-100` (or status parked) are laned but never claimable until the gate lifts (one batch unpark job after the migration lands).

| Lane | Consumer (cron) | Families | Purpose | Rate · lease |
|---|---|---|---|---|
| context | sz-ctx-hourly-review | UPDF, UPDF-MATCH, UPDF-FIX, UPDF-VERIFY, UPDF-99, UPDF-DESC/COMIC/PANELS/FRAMES, REF, then GAP, GAPCLOSE, C, CTX, W, DOC, UALT, RECIPE-style | PDF line first, never starving; then context gaps | every 30 min · up to 3 rows/run (1 PDF row always), each row runs to done or its own redo; no clock kills |
| learning | sz-learning-loop | OBSERVE, TOOLS, CODE, JSONC/REDTEAM, STD (only when it serves a live breach) | learn the best way to do things — now: the objectively correct JSON compartment structure; red-team classes → planted-bad-case validator tests | every 30 min · up to 2 rows/run |
| reviews | sz-reviews-git-memory | REVIEW, VERIFY, UPDF-VERIFY re-checks, migration identity proofs, AUDIO-BASE-100 random-20 % recheck | independent re-checks from artifacts by a different worker; done-unreviewed queue | every 30 min · up to 3 rows/run |
| noema | Noema main + her side chats (runway = NOEMA_NEXT.md, generated from lane: noema) | ASSET (stamped panels Units 1–4), AUD/AUDIO takes/ASR/levels, TX, SKEL audio; later LAYER/APPLY/JSON once JSON-COMPARTMENTS lands | execution/build with existing context | her cycles · ≤5 GitHub calls/cycle; takeover rule in ALLOCATION.md still applies |
| teamwork | sz-teamwork-audit | HQ, ALLOC, TEAMWORK | cross-lane handoffs; measures each lane's consumption (claimed/finished per run vs queue) and flags starving or idle lanes to main chat | every 30 min · 1 row/run + the consumption table |
| dispatcher | sz-dispatch-5min | FIX, CLK and any unrouted family; overflow from a lane whose claimable queue > 3× its per-run lease | capacity filler only | every 5 min · SLOTS workers |
| main | Ravi main chat (manifesto/TLDR/converge crons) | MANIFESTO, TLDR, CONVERGE, DASH | mint, allocate, monitor; own investigations only | — |

**Report line (every lane cron):** `queue: claimed N / finished M / left K`. Self-minted work only when the lane's queue is empty, and then minted as a row with `lane:` before work starts.

**Snapshot 16:20 EST (lane_queue.py --stats, after relabel of 712 open/parked rows):** context 85 pending (85 claimable) · learning 16 · reviews 3 · noema 53 pending + 340 held · teamwork 1 · dispatcher 37 + 40 held · main 7. Before: 179 of 207 pending rows owned generic `ravi`, consumed only by the 4-slot dispatcher.

**Noema sublanes (n-911 proposal, adopted liaison 2026-12-13 16:30).** `lane: noema` rows carry `sublane: execute|forward|reviews|learning` (new rows required; existing rows derive from family in lane_queue.py: UPDF→forward, UPDF-APPLY/ASSET/AUD/TX/SKEL→execute, REVIEW/VERIFY/GAPCLOSE/REDTEAM-planted→reviews, OBSERVE/TOOLS/CODE/STD→learning; explicit sublane wins). Each Noema chat consumes only its sublane: `python3 plans/context/lane_queue.py noema-execute|noema-forward|noema-reviews|noema-learning`; `--stats` prints sublane claimable counts. Compound `lane: learning+reviews` = primary (learning), never family fallback (JSON-COMPARTMENTS was claimable as noema before this fix). Local check 16:32: execute 47 / forward 1 (21888; 12750+13342 claimed) / reviews 0 / learning 0 claimable — Reviews/Learning self-mint laned+sublaned rows (class-30 fixture, L-559) when empty, per r-338. Reserve-burn metric (n-912, adopted): every lane cycle's first HQ line carries `GH n/5` + reserve-burn cause if reserve spent; Teamwork consumption table flags ≥2 reserve burns/hour/lane as starving-by-waste (lane_queue --stats does not surface GH burns — checked 16:30).
