# ATOM-B032-CAPTION-TIME (row 6994) — 2026-12-14 12:36 EST
Already fixed, no JSON change: B032 renders as 5 sentence cues of 1.284–3.578 s, all inside the 0.83–7 s caption_time band; the 12.97 s single span from BREACHES 2026-12-12 no longer exists. 7027 minhold (enqueued, not landed) is a no-op on these cues. json_writes=0, no staging enqueue, live untouched, no GitHub calls.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B032 cues beat-local start/dur: 0.020/2.533 s (48 ch), 2.553/3.578 s (48 ch), 6.131/2.436 s (41 ch), 8.567/2.234 s (40 ch), 10.801/1.284 s (19 ch) — src: scene_include materialised spec from work/6822-root (b031-035.json blob 4d7f56c4 = staging rem), captions() word-length rule, spec.words has no B032.
2. consumer-check: SZ_TREE=work/6822-root python3 plans/knowledge/obs/legibility_census.py B032 -> dur 11.88, narr 200, cue_s 3.58, rcps 19.0 — src: census run 2026-12-14 12:36 EST.
3. 7027 minhold end=min(max(end,start+1,start+chars/17),next start) changes none of the 5 cue ends (cues 1–4 clamped by next start, cue 5 already >19/17 s); residual CPS 18.95/17.90 on cues 1/4 stays >17 after 7027 lands — src: same materialised spec, both rules computed.
4. validate_compartments 0 errors/15 warnings; validate_scene 24 errors all missing alt-u01-2/3 assets in sparse work tree, none B032 — src: work/6822-root/tools validators 2026-12-14 12:36 EST.
