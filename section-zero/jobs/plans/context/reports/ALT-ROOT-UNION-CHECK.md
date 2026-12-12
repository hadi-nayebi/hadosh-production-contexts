# ALT-ROOT-UNION-CHECK (row 5542) — 2026-12-11 23:35–23:41 EST

Zero GitHub calls. Sources: plans/CONTEXT_HUB.md, plans/context/WORKER_BRIEF.md,
work/alt-landing-manifest.md, stage/{STAGE_QUEUE.jsonl,STAGE_CONFLICTS.jsonl,LOG.md,state.json},
plans/jobs/ledger/stage-*.json, local alt-land-*-mirror roots (blob sha checked vs state.json rem).

## Verdict: ALT pairs complete, music NOT intact → union redo enqueued

- B034 conflict confirmed: STAGE_CONFLICTS.jsonl ALT-ADD-B034 root
  system/scenes/section-zero-b001-035.final.json base 6d3e92f9 head_blob 306e920d,
  batch f5c7139 23:21. Its alt-b034.json + wav + 2 captions landed; only the root was skipped.
- Later roots in f5c7139 (B038/B022/B051/B052/B053/B055, latest-copy-wins = B055 root
  0767b66e) DID include the b034 pair. Head then moved: 70dc97e, 032d079 (no root),
  7bcd23f 23:38 ALT-ADD-B049 (root 576ee99b, 17 pairs). Current staging head at check:
  7bcd23f92fcea754502ccb68c34a724be6da1729, root blob 576ee99b9c739216d28187f4fb6c73140de9b686
  (= work/alt-land-b049-mirror root, sha-verified vs state.json rem).
- Head root is a superset of every alt-land-*/skelfix-music/alt-wt mirror root's
  variants.$include and assets.$include sets: no pair dropped by latest-copy-wins.
- MISSING (music): music.gainKeys [[313.7356,1.0],[314.618,0.7079],[321.6775,1.0]] +
  music.gainKeysWhy (SKEL-FIX-MUSIC-B048 row5307, landed d241705 root 6d3e92f9) are
  ABSENT from head root. Dropped in 5fd460d (ALT mirrors built pre-gainKeys, latest
  B036 root 306e920d won), briefly restored in B051's f5c7139 root, dropped again by
  B052/B053/B055 latest-copy-wins, still absent in B049 root. All other music keys
  (asset/gain/grid/plan/duck/why/edits[8, B049 anchor 314.1768]/generated) intact;
  top-level diff head vs music-b048/b051 roots = variants/assets/music only.
- Queued copies at enqueue: SKEL-FIX-B060 (no root file) only; spool otherwise empty.

## Evidence table (head 7bcd23f, root 576ee99b)

| bundle | variants $include | assets $include | alt json in rem | variant key | asset keys / files in rem | verdict |
|---|---|---|---|---|---|---|
| b040 | present | present | 249424b5 | alt-b040 | b-voice+b-cap, 2/2 | present |
| b016 | present | present | 01ebac66 | alt-b016 | b-voice, 1/1 | present |
| b018 | present | present | 1fd4d4f9 | alt-b018 | b-voice, 1/1 | present |
| b020 | present | present | a33d677c | alt-b020 | b-voice+b-cap, 2/2 | present |
| b024 | present | present | 6a08cc65 | alt-b024 | b-voice+b/a-cap, 3/3 | present |
| b026 | present | present | 3f130300 | alt-b026 | b-voice+b/a-cap, 3/3 | present |
| b028 | present | present | 6f692102 | alt-b028 | b-voice+b-cap, 2/2 | present |
| b032 | present | present | f6274088 | alt-b032 | b-voice, 1/1 | present |
| b034 | present | present | c38a7fce | alt-b034 | b-voice+b/a-cap, 3/3 | present (root conflict healed by later roots) |
| b036 | present | present | 25a68c19 | alt-b036 | b-voice, 1/1 | present |
| b038 | present | present | 9de468d2 | alt-b038 | b-voice+b-cap, 2/2 | present |
| b022 | present | present | dc2b46d9 | alt-b022 | b-voice+b-cap, 2/2 | present |
| b051 | present | present | 11519b33 | alt-b051 | b-voice+b-cap, 2/2 | present |
| b052 | present | present | d48fe1ef | alt-b052 | b-voice+b-cap, 2/2 | present |
| b053 | present | present | 1526aa9e | alt-b053 | b-voice+b-cap, 2/2 | present |
| b055 | present | present | c949a932 | alt-b055 | b-voice+b-cap, 2/2 | present |
| b049 | present | present | 79c2711e | alt-b049 | b-voice+b-cap, 2/2 | present (landed 7bcd23f during check) |
| music.gainKeys/gainKeysWhy | — | — | — | — | absent from head root | MISSING → redo |

Each alt json was read from a local copy whose git blob sha equals state.json rem,
so variants/assets keys above are the landed content, not a stale prep copy.

## Fix enqueued (stage_writer.py ONLY, never live, zero GitHub calls)

- Cumulative root built in work/alt-root-union-mirror/ from head root 576ee99b
  (17 ALT pairs) + text-insert of the exact gainKeys/gainKeysWhy block from
  work/skelfix-music-b048/mirror root 6d3e92f9 after music.gain. Diff = +15 lines only.
  New root blob 25dad20b5c669e771ee0f57ce2fb7a717fe34386.
- Checks in union mirror: tools/validate_scene.py ROOT --no-smooth = 0 errors
  (40 warnings, pre-existing); tools/music_fill.py ROOT --check = edits current.
- Enqueued: stage_writer.py enqueue ALT-ROOT-UNION-CHECK --root
  work/alt-root-union-mirror system/scenes/section-zero-b001-035.final.json
  → queued id 1797050457597-ALT-ROOT-UNION-CHECK (base 576ee99b). Lands in the
  staging writer's next batch on muse/sz-next; if another root lands first it will
  conflict-skip (base mismatch, first root writer) and needs re-enqueue on that head.
- PROPOSED (ARC-5, music): stage_writer plan() latest-copy-wins lets a stale-content
  root with a fresh base silently drop keys (gainKeys twice); a root-union guard
  (include-set + music keys superset check at enqueue) would catch this class.

STATS new_items=1 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no
CLAIMS:
1. B034 root conflict base 6d3e92f9 head_blob 306e920d batch f5c7139 — src: stage/STAGE_CONFLICTS.jsonl + LOG.md 23:21:26.
2. Head 7bcd23f root 576ee99b holds 17/17 ALT $include pairs incl b034+b049, superset of all mirror roots — src: state.json rem + alt-land-b049-mirror root sha match.
3. Every landed alt json + referenced wav/caption present in rem with variant+asset keys — src: state.json rem vs sha-matched local alt-b*.json (table above).
4. music.gainKeys/gainKeysWhy missing from head, present in 6d3e92f9 and B051 root only — src: root music key comparison across all mirror roots.
5. Union root 25dad20b = head +15 lines, validator 0 errors, music_fill current, enqueued 1797050457597-ALT-ROOT-UNION-CHECK — src: work/alt-root-union-mirror diff + stage_writer enqueue output.
