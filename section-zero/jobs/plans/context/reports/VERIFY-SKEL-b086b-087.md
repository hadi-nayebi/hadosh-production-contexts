# VERIFY-SKEL-b086b-087 — skeleton batch B086b–B087 (row 5114)

Verdict: **PASS for skeleton scope** (beat unit + Ravi placeholder voice + caption card on black). Read-only check of the local staging copy (goal hidden_files/layered/skel-wt, the tree pushed as batch commit 521fe128cbf5c495ba2ce8f3b2dcbe5d901f5cb5 on muse/sz-next); no JSON, GitHub or live branch touched. Phone/ear listen and any fast-forward of live remain Ravi's step, in film order.

Checks (2026-12-11 21:42 EST):
- Beats contiguous: B086b 594.009–599.193, B086c –604.876, B086d –610.244, B086e –616.176, B087 –620.866; B086a ends 594.009 and B088 starts 620.866, no gap/overlap either side. Root includes b086b-087 beats/assets/audio_runs/nodes; film duration 802.859 s.
- Voice: all 5 Ravi placeholder wavs present, sha256 matches JSON, durations 4.734/5.233/4.918/5.482/4.240 s exactly fill their audio_run windows (beat start +0.25 s, end −0.20 s), 0.45 s gaps between lines (incl. B086a→B086b and B087→B088), gain 0.891, mean volume −20.6…−20.1 dB, max −2.1…−2.0 dB — no clipped window, consistent level. Words == narration/final_script per asset notes; clone swap still owed (placeholder by design).
- Captions: sheet stills/sheets/b086b-087.png read visually — all 5 cards match narration word for word (incl. B086d "That's a text calculator, and translation is its first job." and B086e "let's call this token space"), large white text on black, readable at phone width; caption nodes contiguous on the root-group clock (film −2.133333), black node spans the batch.
- Music: bar-45 section anchored at B078 runs under B086b–B086e; intentional bar-9 section restart anchored at B087 (U07 text calculator, edit at 617.734, 2-beat xfade, seam 0.167) — the one seam in this batch, by design; duck −6 dB from voice.
- Coordinator pre-checks cited in the job (validator 0 errors / 35 warnings at this batch, identity render 526 frames equal, voice RMS in range) are consistent with the above; not re-run here.

Open / not verified: actual listening on phone (natural pauses, no clipped words by ear, B087 music restart by ear) — Ravi/Hadi; picture layers are LAYER-B086b..B087-1..5, plan_ready no. ARC: all five ARC-12 (language space; B087 opens U07).

STATS new_items=0 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Batch contiguous 594.009–620.866 between B086a/B088 — src: skel-wt system/scenes/section-zero/b086b-087.json beats + b083-086a/b088-092b.json
2. Voice windows/gaps/gain as above, sha256 match — src: b086b-087.json audio_runs/assets + ffprobe/ffmpeg volumedetect on placeholder-ravi/B086b..B087_ravi.wav
3. Caption cards match narration, readable — src: layered/stills/sheets/b086b-087.png (visual) + b086b-087.json nodes/film
4. Music bar-45 section under B086b–e, bar-9 restart at B087, duck −6 dB — src: section-zero-b001-035.final.json music.plan.anchors/music.edits/music.duck
5. Batch sha 521fe128, film_end 621.866, validator 0 err/35 warn — src: layered/push_log.json b086b-087 entry
