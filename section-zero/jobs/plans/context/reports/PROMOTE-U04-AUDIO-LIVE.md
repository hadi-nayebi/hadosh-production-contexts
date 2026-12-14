# PROMOTE-U04-AUDIO-LIVE (row 37717) — 2026-12-14

Promoted. Live muse/section-zero-polish 5c36e22d -> a56ea0884df3f5d17dca1bb9b5f6f03a72355450
(single curated commit, Git Data API, parent 5c36e22d, non-force PATCH 200; no staging merge).
Manifest work/37717-u04live/manifest.json, live_promote.py check PASS (6 files, base 5c36e22d).

Files: b036-040.json a8707bca -> 9f7c4a31; unit-04.json 9c3a2ecd -> 04f7383f;
root 8524d549 -> c386de23 (duration 1216.2649 -> 1211.314963, music edits re-anchored
with live tools/music_fill.py: 12 edits, cue anchors B078/B087.1/B095.1 err 0.0, min fill seam 0.35);
B036_ravi.wav -> e8204561, B038_ravi.wav -> 0e0a558b, B044_ravi.wav -> abc291e3
(staging locked-word takes, sha256 41f592ed/db8cebdd/fb93ed81).
Readback at a56ea088: b036-040 blob 9f7c4a31, root blob c386de23 — match.

Change: B036/B038 narration = locked lines, src window lengths mirror staging
(B036 7.487->5.737, B038 9.012->6.149, live in-points kept), clip at staging values
(0.098342/0.250175), asset meta from staging; pulse-axis/pulse-directions signals+node
tracks removed (words no longer spoken), say-speed cue retimed to ASR onset beat-local 3.49;
B044 asset swap only (lead/tail unchanged, take 4.646->4.309 s).

ASR: staging takes = live takes now (identical sha256); row 37677 both-model
(small.en+base.en) WER 0: B036 0/15, B038 0/18, B044 0/15 vs TRANSCRIPT_LOCKED.
Validators on full assembled live tree: validate_compartments 0 errors 0 warnings
(195 beats, duration 1211.314963); music_fill --check edits current.
Joins (speech-end to next onset): B036->B037 1.81 s, B038->B039 1.30 s,
B043->B044 0.38 s, B044->B045 0.65 s tail; no overlap possible.
Ear measured (ffmpeg silencedetect -35dB/volumedetect): B036 dur 4.23 mean -21.7 max -1.5 dB;
B038 5.70 mean -21.9 max -4.0; B044 4.31 mean -22.6 max -1.4. Human ear on live link still owed.
Deadline 06:00 EST missed by ~2 min (reader cap until 05:55 EST); named, not hidden.
token main0602-1214
