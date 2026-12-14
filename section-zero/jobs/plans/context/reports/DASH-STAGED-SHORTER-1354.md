# DASH-STAGED-SHORTER-1354 (row 52433) — 2026-12-14 14:37 EST

## STATS
- Live root duration 1209.917045 s (20:09.9), head 1922d0a; resolver-derived total = cached, 195 beats (local curated copy work/49593-cue-live/live-curated).
- Staged root duration 1202.63869 s (20:02.6), dashboard film_cache re-read 14:28 at head 61ac99a still 1202.6; local tree work/7196-pristine root blob 73a4f39f == stage state.json rem blob; resolver-derived total = cached, 195 beats.
- Delta staged-live = -7.278355 s. Same 195 beat ids/order, narration identical on differing beats; 34 beats differ, deltas sum exactly to -7.278355; 161 beats identical.
- Groups: live lead/tail compartments vs staged src windows 23 beats -9.171355; staged-only pause_after_s 7 beats +3.028 (B001 +1.000, B002 +0.250, B010 +0.080, B032 +0.648, B079/B079.1/B082.1 +0.350 each); src-window boundaries 4 beats -1.135 (B020 -0.465, B030 +0.080, B031 -0.080, B039 -0.670).
- Biggest single beats: B103.5 -1.550 (live lead 0.25+tail 1.75 deliberate hold vs staged 1.3458), B043 -1.291, B099 -0.700, B039 -0.670, B040 -0.572 (live tail 1.222083), B047 -0.858; B106-B107.3 nine beats -0.250 each (staged window = take+0.20, live adds lead 0.25).

## CLAIMS
- The -7.278 s is structural timing-model divergence, not live dead seconds: live B040+ are unit compartments (lead+longest take+tail, unit-04..14 fragments); staged root points at skeleton src-window fragments (b040-045..b102-109, no audio_layer, 8 units vs live 15). Full per-beat table in row 52433.
- Staged is objectively wrong on B043/B046/B047: staged window shorter than the narration take itself (B043 5.4764 vs take 6.3992; B046 -0.3281; B047 -0.4846) — wholesale promotion would truncate speech, and B103.5 staged 1.3458 breaks the unit-13 beat floor 2.0 s deliberate hold.
- No JSON pad and no stage_writer enqueue: padding invents dead seconds (timing adjusted at the end, Hadi 2026-12-13 15:18), promotion stays curated only (row 37717 precedent, never wholesale sz-next), and current staging fragment blobs are not held locally (14/24 differ from the 13:10 tree) so a --base-from pristine enqueue would be refused; workers never call GitHub, live untouched.
- Structural fix already rowed: compartments/3 migration C3-MIGRATE-U01..U14 (52647..53249) + C3-ROOT 53289 rebuild staging as one-file-per-unit compartments where lead/tail/pause values land at source.
- Caveat: fragment timing changes after 13:10 that kept the same root cache cannot be ruled out without a GitHub read (forbidden here); dashboard staged read at 61ac99a confirms the same 1202.6 total. Different-worker review owes verdict.
