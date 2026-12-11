# CTX-W-B107 — W pass (ChatGPT intake) for B107, ARC-16 (bank question)
start 18:32 end 18:37 EST. 8 PROPOSED rows (raw) pasted into context/B107.md; closes gaps[0] (W intake not read) and the narration row's "src: none".
Consistent with B106.md W rows (voice92 → voice93 chain, same ~8 s spec-vs-INTAKE clock offset kept OPEN, OPEN 4 mirrored). Added OPEN 9 link (ARC-17 B107a–b follow this beat).
NO GITHUB COMMITS: token rate limit exhausted (jobcommit 403 at start; parent ordered HARD STOP 18:33). All steps local only — need a jobcommit/sync after 18:47 reset.
STATS new_items=8 sourced_items=8 events_added=3 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. INTAKE puts B107 at 727.633 s, take grounded/takes/voice93.wav, onset 729.733, ncc 0.984 — src: assets-intake/INTAKE.md:293
2. final_script B107 text = ChatGPT grounded narration line word for word ("Meet me at the bank. If you heard that here by the river, where would you go?", dur 8.4, start 825.36) — src: assets-intake/grounded/Section-Zero-Computer-Grounded-Narration.txt:115 + .sz_jobs_base/jobs/P062-full-video/final_script.json:1215-1224
3. voice93 segment 8.4 s, offset 163.8, voice_start 0.98, source 0.0–4.5, identical in rel and five timelines — src: assets-intake/continuity/rel/timeline.json:2894-3007 + assets-intake/five/five/timeline.json:2786-2899
4. "bank." 1.72–1.96 s, "river," 4.16–4.34 s in the segment — src: assets-intake/continuity/rel/timeline.json:2927-2932 + :2975-2980
5. spec.json clock puts B107 at 12:15.600–12:24.000 (vs INTAKE 12:07.633, OPEN) and the recut render stops on the bank question at 12:24.400 — src: assets-intake/review/spec.json:533-537 + assets-intake/continuity/rel/README.md:19
