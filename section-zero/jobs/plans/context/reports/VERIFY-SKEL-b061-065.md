# VERIFY-SKEL-b061-065 — skeleton batch B061–B065 (row 5108)

Verdict: **PASS for skeleton scope** (beat unit + Ravi placeholder voice + caption card on black). Read-only check of the local staging copy (goal hidden_files/layered/skel-wt, the tree pushed as batch commit b3d00d26990d577456296ef6e6f07f94891050a3 under muse/sz-next head fa19b6f); no JSON, GitHub or live branch touched. Phone/ear listen and any fast-forward of live remain Ravi's step, in film order.

Checks (2026-12-11 21:38 EST):
- Beats contiguous: B061 400.598–408.789, B062 –415.319, B063 –422.199, B064 –428.289, B065 –434.309; B060 ends 400.598 and B066 starts 434.309, no gap/overlap either side. Root includes b061-065 beats/assets/audio_runs/nodes; film duration 802.859 s.
- Voice: all 5 Ravi placeholder wavs + 5 caption PNGs present, sha256 matches JSON for all 10 assets; wav durations 7.741/6.080/6.430/5.640/5.570 s exactly fill their audio_run windows (beat start +0.25 s, end −0.20 s), 0.45 s gaps between lines (incl. B060→B061 and B065→B066), gain 0.891, mean volume −20.5…−20.4 dB, max −2.1…−2.0 dB — no clipped window, consistent level. Words == narration/final_script per asset notes; clone swap still owed (placeholder by design).
- Captions: sheet stills/sheets/b061-065.png read visually — all 5 cards match narration word for word (B061 goods/sport/patrol/cruise/houseboat through B065 house-arrow cluster/average), large white text on black, readable at phone width; caption nodes contiguous on the root-group clock (film −2.133333), black node spans the batch.
- Music: score anchored at B049 (bar 9 section, edit at 317.7065) runs under this batch, next edit/anchor B078 at 501.2529, duck −6 dB from voice; no anchor/seam inside B061–B065.
- Coordinator pre-checks cited in the job (validator 0 errors, identity render 526 frames equal whole skeleton range, voice RMS −19.3…−16.6 dB in all 85 windows) are consistent with the above; push_log records this batch validator 0 errors / 29 warnings, film_end 435.309; not re-run here.

Open / not verified: actual listening on phone (natural pauses, no clipped words by ear) — Ravi/Hadi; picture layers are LAYER-B061..B065-1..5, plan_ready no. ARC: B061–B064 ARC-8, B065 ARC-9 (house tour begins).

STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Batch contiguous 400.598–434.309 between B060/B066 — src: skel-wt system/scenes/section-zero/b061-065.json beats + b056-060/b066-071.json
2. Voice windows/gaps/gain as above, 10/10 sha256 match — src: b061-065.json audio_runs/assets + ffprobe/ffmpeg volumedetect on placeholder-ravi/B061..B065_ravi.wav
3. Caption cards match narration, readable — src: layered/stills/sheets/b061-065.png (visual) + b061-065.json nodes/film
4. Music section from B049 anchor, duck −6 dB, no seam in batch — src: section-zero-b001-035.final.json music.plan.anchors/music.edits/music.duck
5. Batch sha b3d00d2, film_end 435.309, validator 0 err/29 warn — src: layered/push_log.json b061-065 entry; head fa19b6f per CONTEXT_HUB 21:36
