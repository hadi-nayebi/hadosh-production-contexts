# ESC-B099-INTEGRATE-0200 (row 33985) — B099 pause fix curated live commit

STATS: live muse/section-zero-polish 7e15b25d -> 5c36e22d5f48b692a4c92b6c85fa5950c5b59209 (single curated commit, parent 7e15b25d); B099 lead_s 0.25->0.60 tail_s 0.20->0.55; joins 0.45/0.45 -> 0.80/0.80; duration 1215.5649 -> 1216.2649 (+0.70).

CLAIMS:
- live_promote.py check PASS re-run on manifest ESC-B099-VALIDATORS-0400 (2 files, base_live 7e15b25d, full_tree_validated true) before push.
- unit-12.json blob b09a55b8 -> d3ebbcd6; diff vs live@7e15b25d exactly 2 fields (B099 lead_s/tail_s). Root blob 62073a92 -> 8524d549; diff duration + music.edits[10]/[11] re-anchor only. Blob SHAs from GitHub match local git hash-object.
- Readback at commit 5c36e22d: unit-12 sha d3ebbcd6, B099 timing {lead_s 0.6, tail_s 0.55}; root sha 8524d549, duration 1216.2649, 12 music edits. REF PATCH non-force returned 200 with object 5c36e22d.
- Joins recomputed from live files: entry B098.3 tail 0.20 (unit-11 blob 77e1435a) + B099 lead 0.60 = 0.80; exit B099 tail 0.55 + B099.1 lead 0.25 = 0.80. No narration overlap.
- Ear/ASR measured (no live-browser ear available to this worker): B099 take sha256 7a3e9cca == asset sha256 in live JSON, dur 5.29825 s, speech 0.00-5.22 s at -35 dB silencedetect, mean -23.4 dB, max -3.8 dB; asset note records ASR word-for-word match to locked line. B099.1 take sha256 4fe30b62 == JSON.
- Validators from row 38077 (done, reviewed eff-yes): validate_compartments 0 errors, audio_layout ok (195 beats), music_fill check exit 0, min_fill_seam 0.264; downstream music anchors B103 err -1.155 s / B106 err -0.621 s named for ear.
- Fault caught: branch-name contents read served stale unit-12 blob 478f4e4e (old absolute start/end form); commit-SHA read gave true live blob b09a55b8. Verified before push; no wrong file promoted.
- Next: row 31642 (Noema Execute) verify joins>=0.6 on live + different-worker review, dl 2026-12-14 05:30 EST. gaps_closed stays 0 until that review.
