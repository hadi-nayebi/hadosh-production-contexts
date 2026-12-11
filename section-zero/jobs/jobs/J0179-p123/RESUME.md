# J0179 (P123) RESUME
State: committed muse/sz-p123 @ b301920 (base live 526124d). Validator on wt: 0 errors, 2 pre-existing warnings (slates layer, mixed-voice fallbacks), smoothness 0. Pulse spacing ok (check.py).
Waiting: render request 20261211-061456-J0179-70831 (heavy lane) -> frames in plans/jobs/J0179-p123/frames (fast lane killed at 120 s, 4 kills in a row since 06:05).
Next: 1) look at the 11 frames (pre/peak pairs: 7512/7520 speedboat B037, 7570/7577 houseboat, 7652 speedboat B038, 7675/7687 mark ring, 7788/7798 Speed label; 7539 lift mid; 7635 ring absent clock check) at 412 px wide; chips readable, no clipping/overlap at peak.
2) sync on latest live (python3 pipeline/wt/tools/sz_job.py sync plans/jobs/J0179-p123/wt) - if B027/B030 +10.49 s insert landed, re-run apply.py-equivalent offsets (signals 'at' are absolute node times! shift +10.49 if time_insert didn't).
3) separate REVIEW agent (--of J0179), integrate with 🎬 card "Beats 36–40: things pulse when named", refresh pipeline/wt (refresh_wt.py), job end --effective --lesson.
Pulse table: pulse_rows.json. Edit script: apply.py.

## J0188 (06:23) resume
Frames (heavy lane, 06:15) showed NO pulse on houseboat/speedboat-B038/mark/Speed label: signal `at` was node time but player evaluates signals on the global film clock → fired 2.133 s early. Fixed: at = onset_film − 0.17 (peaks 250.66, 252.555, 255.065, 256.22, 259.93 film). Commit 23ddb85. Fast-lane frames3/ show all 5 pulses at peak. B027/B030 insert NOT landed at 06:25 (duration 829.711). Validator 0 errors; spacing ok. Separate REVIEW running → then integrate card "Beats 36–40: things pulse when named".
