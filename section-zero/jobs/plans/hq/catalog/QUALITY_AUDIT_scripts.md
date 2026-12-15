# QUALITY AUDIT — script contract for job-type files (2026-12-15 ~01:55 EST)

Scope: plans/core/jobs/{jobs.py, lane_wake.py, orch_wake.py} vs job_types/TEMPLATE.md and every written type file. Nothing in type files, crons or rows was edited. New files: `core/jobs/types_lint.py` (selftest 14/14), `core/jobs/lanes.example.yaml`. `jobs.py selftest` still 22/22.

## 1. Lint results (local tree, `python3 plans/core/jobs/types_lint.py plans/job_types`)

**37 type files · 1,066 findings · 28 files with findings · 9 clean.**

| Set | Files | Findings | Notes |
|---|---:|---:|---|
| Ravi's template files (VIDEO/UNIT/BEAT-CREATE, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, UNIT-AUDIO-PASS, TLDR-MAIN/MANIFESTO/LIAISON/LANE) | 10 | 1 | 9 clean; TLDR-LANE `default_lane: <lane>` placeholder |
| Ravi's superseded JSON v1 files (JSON-*.md, 14) | 14 | 532 | pre-template (own_minutes, lane, no instance fields, sections Purpose/Inputs). Retire or move to `json/_v1/` so they are not mintable |
| Noema's PDF-01…13 (local copy) | 13 | 533 | other schema; see §3 |

By code: INSTANCE_FIELD_MISSING 445 · MISSING 392 · ALIAS_FIELD 107 · SECTION_MISSING 68 · TYPE 26 · INSTANCE_FIELD_FILLED 14 · KIND 10 · COMPOSITE_NO_CHILDREN 3 · DEFAULT_LANE 1.

Local PDF copies predate Noema's commit 32c4a5be (instance_targeting). Re-linting remote PDF-01 still gives 42 findings: `instance_targeting` is a nested object `{target_files, target_paths, may_create_paths, rule}`, which jobs.py does not read (it reads top-level fields).

## 2. Field contract

**Read by scripts from type/instance front matter:**
- jobs.py: type_id, version, kind, subgroup, estimated_minutes (int, compared against buckets), default_lane, side_chats, filter_tags; instance: instance_id, type_version, lifecycle, history, held_on, objective, source[{path,sha}], scope{unit,segment,scene,beat}, target_files, target_paths, may_create_paths, depends_on_instances, deadline, claimed_by, claimed_at, kill_at, size_bucket, kill_at_minutes, done_at, own_minutes, attempts, redo_of, not_by, review, seal_output, killed_count, changes.
- lane_wake.py: lifecycle, claimed_by (prefix = lane name), instance_id, type_id, estimated_minutes, objective, target_files/paths, may_create_paths, source, kill_at(_minutes), redo_of, reviewer_cause.
- orch_wake.py: lifecycle, default_lane, estimated_minutes, history, held_on, instance_id.

**In TEMPLATE / written files but read by NO script:** title, group, status, children, owner, ready_when, pick_when, do_not_pick_when, inputs, output, reviewer, review_method, film_or_system, skills_to_load, instance_fill, written_by, reviewed_by, parent_instance, scope.video. Several of these should drive behaviour (see §4).

## 3. Mismatches and bugs (ranked)

1. **Noema's PDF schema is not loadable.** `id` (not type_id), `category`, `owner_role`, `kind: leaf`, `estimated_minutes: {min,peak,max}` (jobs.bucket() raises TypeError on a dict), `inputs`/`outputs` as dicts, no default_lane/size_bucket/kill_at, nested `instance_targeting`, body sections Purpose/How it starts/Acceptance test/Final stamp. Filenames `PDF-01-transcript-lock-check.md` ≠ type_id → `jobs.type_path()` (globs `<TYPE_ID>.md`) cannot find them. Her `side_chats` names (`forward`, `execute`) are not lanes any script knows. Fix: her types move onto TEMPLATE with names from MASTER_LIST (UNIT-PDF, PDF-SEGMENT…), `estimated_minutes` = int (her peak), min/max may survive as `estimate_range`.
2. **Redo breaks downstream dependencies.** A rejected instance A gets `A-R`, but dependants keep `depends_on_instances: [A]`, which stays REJECTED, so they are HELD forever (the selftest even asserts this). Fix: readiness treats a dep as satisfied when `dep` or its latest `dep-R…` is DONE/LANDED.
3. **BLOCKED deadlocks a lane.** lane_wake counts BLOCKED as "open own" and exits "FINISH OWN FIRST", but the only legal move from BLOCKED is →HELD, which no script performs. Fix: lane_wake moves own BLOCKED → HELD (held_on = note) and continues; or exclude BLOCKED from "open own".
4. **orch_wake vs next_for disagree on lanes.** orch_wake counts queue only by `default_lane`; next_for lets any lane in `side_chats` claim. Shared types show as zero queue for secondary lanes → false REFILL flags. Fix: both use the lane registry (§5).
5. **Source sha is never verified.** readiness checks only path existence; INVALIDATED is never produced. Fix: compute git blob sha (or sha256) of each `source.path` and compare with `source.sha`; mismatch → INVALIDATED + print "recreate".
6. **Composites have no minting rule.** Nothing creates children or links `parent_instance`; a parent becomes claimable immediately unless the minter manually fills depends_on_instances. Fix: `jobs.py mint-tree PARENT --fill` mints the parent HELD with children from `children:` (fill templates per child) and sets depends_on_instances/parent_instance.
7. **`status` ignored.** draft-for-review / retired types can be minted. Fix: mint refuses unless `status: agreed` (flag `--allow-draft` during planning).
8. **Injection omits fields side chats need.** lane_wake prints objective/targets/body but not `skills_to_load`, `review_method`, `film_or_system`, `do_not_pick_when`. Add them to the header.
9. **Worker naming coupling.** "own" jobs are detected by `claimed_by.startswith(lane)`; a worker named otherwise is invisible. Store `claimed_lane` at claim.
10. **SEALED never reached.** seal() stops at SUBMITTED; remote readback (SEALED/LANDED) has no command. Add `jobs.py landed <id> --commit <sha>` after readback.
11. **Machine-unreadable pick rules.** `ready_when`, `pick_when`, `do_not_pick_when` are prose. Keep prose, but readiness already encodes deps/sources; add structured `frozen_scopes` (e.g. B041–B048) checked in next_for.
12. **mint JSON-paths check** skips container subgroups via a fragile `startswith("containers") is False` expression; prefer `if any .json target and not (target_paths or may_create_paths): refuse` for all types (CREATE types use may_create_paths anyway).
13. TLDR-LANE `default_lane: <lane>` placeholder — fine as a type, but lint flags it; give it `default_lane: main` placeholder-free and let `--lane` supply the lane, or exempt `group: tldr`.

## 4. Fields to make operative
- `owner` → registry `owners` filter (main/adhoc never offered to side chats).
- `children` → mint-tree.
- `skills_to_load`, `review_method` → injection header.
- `film_or_system` → pre-fill Film-Delta/System-Delta trailer in seal stamp.
- `reviewer` → review() refuses reviewer from the same lane when value is `non-maker-lane`.

## 5. Lane registry proposal (`core/jobs/lanes.example.yaml`)
Per lane: `chat`, `groups`, `tags_any`, `tags_none`, `owners`, `max_claimed`, `overlay`, `throughput_rate`. A lane may claim an instance when its group ∈ groups (or `*`) or a tag ∈ tags_any, no tag ∈ tags_none, owner ∈ owners, and the lane holds < max_claimed. Type `side_chats` stays the author's suggestion; registry is authoritative.

Patch to jobs.py (described, not applied):
```python
LANES = os.environ.get("JOBS_LANES", "plans/core/jobs/lanes.yaml")
def lanes_cfg():
    return (yaml.safe_load(open(LANES)) or {}).get("lanes", {}) if os.path.exists(LANES) else {}
def lane_allows(lane, fm, cfg=None):
    cfg = cfg if cfg is not None else lanes_cfg(); L = cfg.get(lane)
    if L is None:   # no registry: old behaviour
        return lane in (fm.get("side_chats") or []) or fm.get("default_lane") == lane
    tags = set(fm.get("filter_tags") or [])
    if tags & set(L.get("tags_none", [])): return False
    if fm.get("owner", "lane") not in L.get("owners", ["lane"]): return False
    g = L.get("groups", [])
    return "*" in g or fm.get("group") in g or bool(tags & set(L.get("tags_any", [])))
def lane_load(lane):
    return sum(1 for _, fm, _ in all_inst() if fm.get("lifecycle") in ("CLAIMED","RUNNING") and fm.get("claimed_lane") == lane)
# next_for(): replace the side_chats/default_lane test with
#     if not lane_allows(lane, fm, cfg): continue
#   and return None early when lane_load(lane) >= cfg.get(lane,{}).get("max_claimed", 1)
# claim(): add param lane=None; set fm["claimed_lane"] = lane or by.split("-")[0]
# orch_wake.py: queue per lane = sum(estimated_minutes for CLAIMABLE where lane_allows(lane, fm));
#   rate = cfg[lane]["throughput_rate"]; overlay path read from cfg in lane_wake.
```
Note: with overlapping groups a CLAIMABLE minute counts in several lanes' queues; orch_wake should report both "claimable by lane" and "exclusive to lane" to avoid false "full".

## 6. Recommended next steps
1. Noema ports her types onto TEMPLATE (fixes ~530 findings); run types_lint before every push.
2. Retire JSON v1 files (move to `json/_v1/` with status: retired) once replacements exist.
3. Apply jobs.py fixes 2, 3, 5, 6 + registry, extend selftest with planted cases for each (redo-dependency, blocked lane, sha change, composite tree, registry filter).
4. Add `types_lint.py` to TLDR-LANE/TLDR-MAIN steps (lead runs it before minting; mint refuses lint-failing types).
