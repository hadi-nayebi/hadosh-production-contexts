# QUALITY AUDIT: job-type files vs our failure history (read-only audit, 2026-12-15 ~02:00 EST)

Scope: the history behind failures (hq/RAVI_MISTAKES.md 262 lines, hq/LESSONS.md 2,960 lines / 519 L-7xx–L-8xx refs, hq/CORE_RULES.md, plans/AGENTS.md, hq/PLAN_STATS.md, jobs/ledger last 400 of 1,254 batch files), checked against job_types/TEMPLATE.md, core/jobs/jobs.py + lane_wake.py + orch_wake.py, and the written files (6 JSON, 4 TLDR, 13 PDF by Noema).
Counts are grep hits across MISTAKES+LESSONS unless a row says otherwise. Nothing was edited apart from this file.

**Caveat:** the local pdf/ copies predate Noema's commit 32c4a5be. That commit added `instance_targeting` to the remote copies, and I checked PDF-05 on the remote. All other PDF fields are the same locally and remotely.

## 1. Checklist: failure class → what prevents it → carried?

| # | Failure class | Evidence | Field / step that prevents it | TEMPLATE | Ravi files | Noema PDF | Scripts |
|---|---|---|---|---|---|---|---|
| C1 | **Unclaimed work / deadline with no owner, re-dated instead of done** | M-04, 101 refs, the biggest class (e.g. 20435 unclaimed 346 min past its deadline, REV-2313); 35 "re-dat" hits; L-858 | `deadline` is valid only together with `claimed_by`; deadline-only re-dates refused; orch exception list shows CLAIMABLE items past their deadline | partial (deadline field, no rule) | no | no | orch_wake has no "past deadline unclaimed" exception |
| C2 | **Stale numbers / different denominators reported** | M-02, 51 refs (backlog 159/173/175/167); numbers_gate refuses numbers >20 min old | Every TLDR report step runs `context/numbers_gate.py` before quoting a number; one source per number | no | TLDR-MAIN/MANIFESTO lack it | n/a | none |
| C3 | **Wrong-lane ack / reply without exact id** | M-13, 49 refs; M-06, M-16; L-819, L-822, L-864 | Report/seal step: cite the `instance_id` and the addressee; an alarm closes only on the addressee's reply | no | TLDR-LIAISON/MAIN don't say so | partial ("seal to lead… readback") | none |
| C4 | **Queued ≠ landed; review before landing** | 135 hits; L-852 review-after-landing; L-788; M-24 sender-side proof | Seal = remote readback of commit sha + front matter; reviewer reads at the remote head sha; LANDED state | partial (readback named, what to verify isn't) | partial | partial ("readback") | seal does not record a remote sha; review doesn't require one |
| C5 | **Duplicate / colliding reviews; self-review** | M-07, 15 refs; L-800, L-803; CORE R18 | `review_claimed_by` + `review_claimed_at` lock before verifying; reviewer ≠ `claimed_by` | partial (reviewer: non-maker) | yes (field) | yes ("different worker") | review() refuses the maker ✅, no review-claim lock ❌ |
| C6 | **Hold without a named input / coincidental holds** | M-22: ~128 rows waited ~18 h, 16 A/B picks waited 63 h; M-19 dependencies unchecked; L-813, L-871 (depends on a rejected row) | `held_on` names an exact input; `depends_on_instances`; a dependency in REJECTED → follow its `-R` | yes | yes | depends_on empty in all 13 | readiness ✅; dependency on a REJECTED parent stays HELD forever ❌ (no -R follow) |
| C7 | **Citation / claim instead of artifact; flip claimed but not flipped** | L-700, L-712 (cite must resolve), L-746 (evidence grep, not status), M-11 line drift, L-880; CORE R6 | Done-check = a command plus expected output on the artifact; cites carry a token that greps ≥1 | yes (deterministic section) | mostly (check_all, scene_load) | **no**: "Acceptance test" is prose (e.g. "13 arrows where local space shows") | check ✅ files/paths only |
| C8 | **Stamp loss / front matter lost / duplicate keys** | M-03 (pusher stamp-loss "fixed" while still broken); L-776, L-797, L-834, L-871 | Seal readback verifies `lifecycle`, `done_at` and stamp trailers at remote; YAML lint refuses duplicate keys | no | no | no | yaml.safe_load silently keeps the last duplicate ❌ |
| C9 | **Stale head / 409 / retry chains / quota** | 13 hits; plans/AGENTS.md BATCH-LEDGER + circuit breaker <800; tonight's 409s on LIFECYCLE pushes | Claim and seal use merge-on-moved-head (re-read, re-apply, once); quota preflight: local-only if remaining <800 | partial ("fresh-head check") | partial | partial | none |
| C10 | **Missing provisioning (worktree, spool, render config, access)** | 27 hits; Noema VM lacked worktree/stage spool/render config (B072 reassigned) | Front matter `requires:` (tools, paths, access, quota); Start step preflights it → BLOCKED with that exact item | **no** | **no** | **no** | next_for ignores capability ❌ |
| C11 | **Oversized jobs / overrun** | 900 s wakes; 64% of first-pass JSON migrations failed; LAYER cycle median 1,235 min (PLAN_STATS) | `size_bucket`, `kill_at_minutes`, split rule | yes | yes | **no**: `estimated_minutes` is a dict `{min,peak,max}`, which jobs.py `bucket()` can't read | kill-scan ✅ |
| C12 | **Same-file parallel writes / clobber** | M-21 (HQ.json whole-file race); L-806 create-only; option C means one unit file per unit | `write_lock: <file>` (unit file) or stage_writer serialisation; one instance per unit-file write at a time | no | no (BEAT-* jobs on the same unit-NN.json can run together) | n/a | busy_scopes keys on (files, beat) → two beats of one unit file run concurrently ❌ |
| C13 | **Frozen spans claimed** | L-718; M-26 (2400 frozen B041–B048 named to Noema) | FROZEN lifecycle plus a freeze list checked in `next` | yes (state) | mentioned only in pick_when text | yes (B041–B048 text) | next_for doesn't read a freeze list ❌ |
| C14 | **Live pushed without a player load** | M-20: film broken ~50 min (4beaa6b7) | Every JSON write's done-check includes the `context/scene_load.js` load of the changed unit | n/a | VIDEO/UNIT-CREATE yes; BEAT-CREATE "empty-play"; BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL **no** | n/a | none |
| C15 | **Gate or tool named but not wired / missing** | M-03/M-09 fetch_gate unwired; L-752, L-779 | Front matter `tools:` lists every script a step runs; lint fails if a path doesn't exist | no | TLDR-MAIN names `hq/lane_throughput.json` (**missing**) and `job_types/lanes/` (**missing**) | names lane_queue/claim tooling generically | none |
| C16 | **Rework churn / repeated touches** | ledger: 374 of 1,844 job ids land in >1 batch (last 400 batches) | `attempts`, `redo_of`, and a CONDENSED stat per type | yes | yes | no | ✅ |
| C17 | **Restart orphans / ghost claims** | L-701 (claimed + expired waiting = ghost); CORE R37 | kill-scan at every wake; `claimed_by` worker id format `<lane>-<HHMM>` enforced | partial | TLDR-LANE yes | no | lane_wake matches "own" by `claimed_by` prefix, format not enforced ❌ |
| C18 | **Rule contradiction: overrun → raise limit** | CORE_RULES R12 "OVERRUN → RAISE THE LIMIT" vs Hadi's kill rule (01:35/01:39) | Retire R12 when the kill rule is approved | n/a | n/a | n/a | n/a |
| C19 | **Fake human gate** | M-22 (ear verdict held ~128 rows); L-809 | `gate: none|hadi` field; only Hadi-perceived deliverables (PDF stamp/final, unit stamp) may be `hadi` | no | AUD/ear correctly not a gate in AUDIO-LINK text | PDF-12 implicit | none |
| C20 | **Visual shown without aesthetic critique** | M-23; visual_show_gate.py | Visual-output types: done-check runs `context/visual_show_gate.py` (≥8 = checkpoint) | no | n/a | PDF-05/09/10/12 don't name it | none |

## 2. Script ↔ front-matter compatibility (the TLDR wakes depend on this)
jobs.py reads `type_id`, `version`, `kind`, `subgroup`, `default_lane`, `side_chats`, `filter_tags`, and `estimated_minutes` as an int. Noema's PDF files use:
- `id` (not `type_id`), so `type_path()` works by filename but the seal stamp gets `Job-Type: None`
- `estimated_minutes: {min,peak,max}`, so `mint` crashes in `bucket()`
- `owner_role` and `side_chats: [forward|execute]`, lane names that don't exist in Ravi's lanes
- `inputs`/`outputs` as dicts
- no `default_lane`
→ **No PDF type can be minted or picked by lane_wake today.** One schema has to win: the TEMPLATE keys, with `estimated_minutes` an int and peak/max moved to `timing:`.

## 3. Per-file gaps (concrete edits)

**All 6 JSON files (VIDEO-CREATE, UNIT-CREATE, BEAT-CREATE, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, UNIT-AUDIO-PASS)**
- `side_chats: [dispatcher, context, learning]` is a renderer default. Set real lanes per type (audio-line → dispatcher; containers → main/dispatcher).
- Add `requires:` (repo worktree at muse/sz-jobs + polish tree, python3+yaml, node for scene_load.js; quota ≥800) and `tools:` with real paths: `plans/core/compartments/check_all.py`, `plans/context/scene_load.js`, `plans/context/stage_writer.py`.
- Name check_all exit codes in the done-check: 0 pass; 1 findings; 2 config/bad JSON; 3 zero findings but missing/not c3 = FAIL.
- Add `write_lock: unit-NN.json` (C12). Writes reach staging only through stage_writer.py.
- The seal must verify at remote: commit sha, `lifecycle: SUBMITTED`, stamp trailers (C4/C8).
- **BEAT-AUDIO-LINK:** add a scene_load.js load to the done-check (C14). The retake-delta rule mints JSON-CHECK instances; say who mints them (OPS-INSTANCE-CREATE, not the worker).
- **UNIT-AUDIO-FEEL:** name the render/listen command, and output a pause-change table file as the review artifact. A reviewer "listening" has no deterministic artifact, so require the table with the before→after value and reason per beat.
- **BEAT-CREATE:** state that FROZEN beats (B041–B048) are created as containers but get `state: frozen`.
- **UNIT-AUDIO-PASS (composite):** give the child-minting rule (n = beat count, created at transcript lock by OPS-INSTANCE-CREATE). jobs.readiness has no composite logic: the parent must `depends_on_instances` all children explicitly.
- **VIDEO-CREATE:** `owner: lane` is wrong for a once-per-video system job. Should be main.

**TLDR files**
- **TLDR-MAIN:**
  - Step 1 uses `hq/lane_throughput.json`, which doesn't exist. Add a step or tool that writes it from the last 3 h of done instances.
  - Add numbers_gate before the report (C2), and orch exception "CLAIMABLE past deadline" (C1).
  - Rows/instances named to Noema must come from `lane_wake/lane_queue` output in the same turn (M-26).
  - Add the GitHub quota circuit breaker (<800 → local-only).
  - Add `gate:` and the pause rule: while FOCUS says LANES PAUSED, it reports planning progress (F0) only.
- **TLDR-LANE:**
  - est 3 min is the wake's own work; fine. Add a restart-orphan check (R37).
  - Enforce the `--worker <lane>-<HHMM>` format.
  - "Exit 3 → review" must take a review-claim lock first (C5).
  - `job_types/lanes/<lane>.md` overlays don't exist yet: list them as owed, or drop the reference.
- **TLDR-LIAISON:** add "classify by exact message id; an item is closed only by an addressee reply citing that id" (C3/M-13). The watermark file path is unnamed.
- **TLDR-MANIFESTO:** est 20 = bucket 20, kill at 40. Fine. Add numbers_gate. Add "time_of_day.py paging complete" (the 01:00 manifesto ran on incomplete paging).

**Noema PDF-01…13** (beyond Ravi's six change requests from 00:56)
- Migrate to TEMPLATE keys: `type_id`, int `estimated_minutes`, `size_bucket`, `kill_at_minutes`, `default_lane`, real lane names, `ready_when`, `output`, `reviewer`, `review_method`, `film_or_system`, `skills_to_load`, `instance_fill` (§2).
- "Acceptance test" → deterministic done-check with commands, e.g. PDF-02 segment count/beat coverage script; PDF-05 image exists, dimensions, balloon count ≤2 per panel from the layout JSON; PDF-10 `pdfscore.py <unit>` as the only score source (M-01).
- Visual types (05, 09, 10, 12): add `visual_show_gate.py` (C20).
- `shared_location` still points to the old `job-instructions/pdf/` duplicate.
- `depends_on`/`blocks` are empty in all 13 (C6).
- Seal names "readback" but not what is verified (C4/C8).
- `requires:` is missing, which is the class that hit her VM hardest (C10).

## 4. Top 10 template/script changes, ranked by failures prevented (refs = evidence count above)
1. **Deadline ↔ claim rule + "CLAIMABLE past deadline" exception in orch_wake** (C1, M-04 101 refs).
2. **numbers_gate step in every report-bearing type (TLDR-*, STAMP80, SCORE)** (C2, M-02 51 refs; M-01).
3. **Exact-id + addressee rule in Report/Seal** (C3, M-13/M-06/M-16 ≈60 refs).
4. **Seal verifies remote state (sha + front matter + trailers); review reads that sha; record `landed_sha`** (C4+C8, 135 + M-03).
5. **Review-claim lock (`review_claimed_by/at`) in TEMPLATE + jobs.review/lane_wake** (C5, M-07 15 refs + 104 done-unreviewed hits).
6. **One front-matter schema both writers use; lint script that refuses unknown/duplicate/missing keys and non-int estimates** (§2, C8, C15). Without it, half the catalog can't be minted.
7. **`requires:` + `tools:` fields, preflight in Start, and lint that every tool path exists** (C10, C15; 27 provisioning hits, the TLDR-MAIN missing file).
8. **`write_lock` per target file in next_for/busy_scopes** (C12, M-21; needed for option C unit files).
9. **Readiness follows `-R` when a dependency is REJECTED; freeze list checked in next_for** (C6, C13; M-22 ~128 rows held 18 h, L-718, M-26).
10. **Done-check must be command + expected output (no prose acceptance); JSON writes always include scene_load; visual types include visual_show_gate** (C7, C14, C20; L-700/L-712/L-746, M-20 50-min outage, M-23).

Also: retire CORE_RULES R12 "OVERRUN → RAISE THE LIMIT" once Hadi approves the kill rule (C18); add a `gate: none|hadi` field (C19).
