# REV-U4-NE4-AXIS-PULSES — right way, no must-fix; SPEED remainder flagged

Independent route (own applier + own numpy Bezier eval, no builder code): from PROJ
`python3 work/rev-u4-ne4-axis-pulses/review_ne4.py` (log review.log, cpulock).

- Word frames from narration source (rows_a_lib: locked u4.json re-anchored to take WAV
  onsets, B043 residual [0,1]): size f1100, history f1114, speed f1139. Peaks word+4
  (kit/origin_grid DEFAULT_PEAK_AFTER_WORD=4): SIZE f1104, EARLIER/RECENT f1118.
  Shape 1->1.12->1 over 14+14 f, monotone, endpoints 1.0; Unit 3 Tag|SIZE precedent
  289/303/317 at 1.12 read directly. B038 NE-1 peaks f490/f503 = word+4 likewise.
- NE-1 order: spec-c2 tag channels equal live spec + NE-1 fill (own applier) for all
  9 channels; fill was_keys equal spec-c2 keys; NE-1 pulse + shrink keys carried.
- Per-frame f1-1962 on spec-c2 copy: census 19 files, 1067 channels+static; untargeted
  channels and all non-anim files identical; targeted outside-window max diff 5.6e-16;
  tags+inks drawn [[1,1312]] through both windows.
- Own known-bads caught 7/7: peak on word (no +4), peak 1.20, handle tamper outside
  window (caught only per-frame), unseen spelling 'Tag | SIZE ' trailing space refused
  by name, NaN peak, invented SPEED entry, duplicate/dropped entry.

## SPEED judgment: flag for coordinator/Hadi, not a builder redo

The no-pulse declaration is true for the tag: Tag|SPEED/Ink|SPEED/SPEED|enamel runs
[[84,514]], no anim channels, parent B036|Speed heading scale 1e-5 from f515 through
f1139-1143; nothing SPEED-named is drawn then except B036|Speed axis (runs [[58,1325]],
scale 0.33/0.33/1.0, still). But NE-4's decision (GEN-INPUTS-DECISIONS) says size,
history AND speed axes pulse on 'size, history, and speed' — the speed third is
unfulfilled: at f1139 'speed.' the viewer sees SIZE/EARLIER/RECENT have pulsed and the
drawn speed axis does nothing. The builder followed its brief's conditional (tag only,
else declare) and rightly did not invent scaling a data axis. Coordinator owns the
remainder: a small job to acknowledge speed at f1139-1143 (glow on the axis/grid lines
reads better than scaling a data axis; or declare stillness), or Hadi judges it in the
C2 chunk watch. Archive row + worker_build rule 10 lesson recorded.
