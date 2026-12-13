# ATOM-B012-EASE-KIND (row 6078) — 59.35->80.2 s ease linear -> standard

- DONE (JSON only, 1 line): staging `system/scenes/section-zero/b011-015.json`
  track `$.nodes.in-teaching-surface-1[3].children[4].children[2].children[1].tracks.opacity`
  destination key [80.2, 1.0, "linear"] -> [80.2, 1.0, "standard"]
  (standard ease-in-out per plans/knowledge/MOTION.md). Endpoints/timing/values
  unchanged: [59.35, 1.0] -> [80.2, 1.0]; opacity constant 1.0 across the
  segment, so the picture is identical. Diff pristine vs root = exactly 1 line.
- Staging-check-first: staging rem blob 184268f1be2b (stage state.json, head
  1804e05f); pristine copy work/6078/pristine hash-equal to rem; segment was
  still linear in staging (not already-fixed), 1 linear segment 20.85 s >0.3 s.
- Queued once: `1797141500713-ATOM-B012-EASE-KIND` (stage_writer.py enqueue
  --root work/6078/root --base-from work/6078/pristine); spool sha
  e5d4e7b688a3 != base 184268f1be2b. 0 GitHub calls, live branch untouched.
- CHECK motion_census.py (patched copy work/6078/census.py pointed at the
  staging tree; before = 7182-pristine scenes, after = edited fragment;
  outputs work/6078/census-before.txt, census-after.txt): linear segments
  23021 -> 23020, standard 47 -> 48, LINEAR >0.3 s (non-baked) 149 -> 148;
  target track linear >0.3 s: 1 -> 0. ease_kind in band for B012/B013/B015.
  JSON parses.

## STATS
STATS new_items=0 sourced_items=2 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no

## CLAIMS
1. Target segment ease linear -> standard, endpoints unchanged, 1-line diff: src work/6078/pristine vs work/6078/root b011-015.json
2. Census linear>0.3 s 149 -> 148, target track 1 -> 0: src work/6078/census-before.txt, work/6078/census-after.txt
3. Enqueued spool e5d4e7b688a3 != base 184268f1be2b: src stage queue entry 1797141500713-ATOM-B012-EASE-KIND
