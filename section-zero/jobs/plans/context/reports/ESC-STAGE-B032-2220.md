# ESC-STAGE-B032-2220 (row 30632) 2026-12-13 23:37 EST
B032 staging fix enqueued (stage_writer 1797223067933-30632, 2 files, spool!=base
b031-035 c8aca486->cdfc502a, root 54d24737->5c608226; worktree work/30632-root,
pristine work/30632-pristine). Energy check first (hash-verified wavs, 10ms RMS):
ravi B032-01 speech file 0.13-2.69, B032-02 0.12-2.51 (>-45dB); at staging onsets
0.57/3.06 ravi-01 real speech overlaps 02 onset by ~0.08 (exec2211 onset table is a
different timeline than staging compartments). Applied: B032 pause_after_s=0.648;
per-variant head sourceStart to speech-0.05 (02 0.50/0.07, 03 0.47/0.36, 04 0.46/0.48,
05 0.31) + tail lens to speech+0.05, ravi-01 capped len2.56+fadeOut0.08 (ends local
3.01). Onsets unchanged exactly. File overlaps <=0 both modes; B032-05 speech end
11.785/file 11.835 inside compartment end 11.881; B033-01 speech gap 1.298.
validate_compartments 0/0 beats195, audio_layout ok, music_fill --check pass,
duration 1200.134607->1200.782607. Live push + ear check stay main.
STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no
CLAIMS:
1. energy speech bounds ravi B032-01 0.13-2.69 / B032-02 0.12-2.51 — hash-verified wavs in work/30632-root/system/scenes/assets, 10ms RMS >-45dB
2. onsets unchanged 0.57/3.06/5.625/8.135/10.495, file overlaps <=0 both modes — recomputed from work/30632-root fragment vs pristine
3. B032 pause_after_s=0.648, B032-05 inside compartment, B033-01 gap 1.298 — work/30632-root/system/scenes/section-zero/b031-035.json
4. validator 0 errors/0 warnings, audio_layout ok, music_fill check pass — tools/validate_compartments.py + audio_layout.py + music_fill.py on work/30632-root
5. enqueue 1797223067933-30632 spool!=base both files — stage_writer.py enqueue output 2026-12-13 23:37 EST
