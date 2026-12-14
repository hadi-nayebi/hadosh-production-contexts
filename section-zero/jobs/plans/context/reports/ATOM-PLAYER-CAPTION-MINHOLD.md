# ATOM-PLAYER-CAPTION-MINHOLD (row 7027) — 2026-12-14 12:31–12:34 EST
Caption min-hold in both generic caption builders: end = min(max(end, start+1, start+chars/17), next cue start), chars = full cue text. Enqueued to staging (1797269642199-ATOM-PLAYER-CAPTION-MINHOLD, base-from pristine, spool≠base both files); census replication updated to the same rule + compartment materialisation. json_writes=0, live untouched, no GitHub calls.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. live.js captions() and review.py build_captions() carry the identical min-hold rule; JS vs Python on the full materialised film: 418 cues, max time diff 0.00e+0 s, lines identical — src: work/7027-verify.py + work/7027-verify.js output 2026-12-14 12:34 EST.
2. B040 cue 289.338–291.809, span 2.471 s, 42 chars = 17.00 CPS (was 2.469 s / 17.01 after the later voice retime), next cue 292.137 — src: scene_include materialised spec, work/6822-root.
3. consumer-check: SZ_TREE=work/6822-root legibility_census.py B040 → rcps 17.0, cue_s 2.47 — src: plans/knowledge/obs/legibility_census.py run 2026-12-14 12:34 EST.
4. 38 cue ends extended, none shortened, 0 overlaps; cues >17 CPS 161 → 133 (residual clamped by next cue) — src: work/7027-verify.py.
5. Enqueue bases are exact staging blobs (live.js 8ad0ea51, review.py d8b356e7) and spool shas differ (59743904, c1ed77c8); validate_compartments 0 errors — src: STAGE_QUEUE.jsonl entry 1797269642199-ATOM-PLAYER-CAPTION-MINHOLD.
