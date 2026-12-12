---
id: N-418
row: DOC-PILOT-B052
beat: B052
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-pilot-b052-n418.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-418 DOC pilot B052 measurement prep — evidence tuples (read-only grep/read, no code run)

ARC: ARC-5→6, tips fixed / shared origin recedes = fan setup, before boatness
plant B055; 13 arrows in force (N-312). This prep measures/places/validates
nothing. Each item is one claim-to-be-measured, N-405 tuple pre-filled except
`observed`/`check`; empty `observed` = FAIL/BLOCKED, never pass. Max 3.

1. **Onsets/voice: final wording on ONE named clock, identity proven ravi.**
   Needed: clip-start, "tips", "Keep", "move", "STARTing point", "back",
   clip-end from placed take waveform (listen/parse), pulse deltas P1/P2.
   Why traps stack: final_script wording "Look at the tips. Keep them where
   they are, and move the shared starting point farther back" ≠ cut wording,
   computer beat '48' not '52', `voice52.wav` 5.40s is wrong take (N-195);
   plan scene 334.778–341.245, speech 335.03–339.43, P1 tips ≈335.38,
   P2 origin ≈338.04, recede 338.40–340.60 (brief-p072/B051-055.md §1,§4a.2);
   JSON `ravi-b052` run 347.178–352.137 gain 0.861, beat 347.078–352.934,
   yet visual note "about 5:35.35" (N-312) vs brief reading scene 337.5 —
   conversion must be named, applied once, residual shown. RAVI ONLY:
   identity unknown = hard FAIL. Tuple:
   `evidence:{claim_id:c1, kind:clock+voice, source:{path:<placed clip+root json>, base:<commit>, hash:<sha256-prefix>, at:voice-b052, beat_offset:52}, observed:{clip_start,tips_onset,keep_onset,move_onset,starting_onset,back_onset,clip_end,identity,method:listen,source_clock,target_clock,conversion,residual}, expect:{pulse_delta:0,recede_after_starting:true}, tolerance:<Ravi-set s>, check:{method:listen, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change,clock_ruling]}`.

2. **Geometry visible: 13 tips locked, origin recede actually seen, no wedge.**
   Needed per keyed frame: 13 tip coords/colours, tip displacement px,
   origin/halo centre+radius+opacity, fan width px, wedge absent, no
   boatness/average label, plaques already exited (no re-entry).
   Why: cut D4 recede invisible — origin ≈40px projection, fan bbox unchanged
   510–866px, mean diff 2.2 grey levels; D5 dark wedge artefact; D2 fan
   356px vs planned ≥540px through B052, halo to ≈25% size, dim 50%,
   shafts redrawn from moving origin (brief §2 D2/D4/D5, §4a.2-3,§4a.10).
   JSON cannot prove it: nodes/signals/cues/tracks `{}`, motifs/on_screen
   `[]`, motion prose only (N-312); primary recede is halo-shrink/dim only
   (N-195). Tuple:
   `evidence:{claim_id:c2, kind:visible, source:{path:<render+root json>, base:<commit>, hash:<prefix>, at:<node-ids+frames>, beat_offset:52}, observed:{tips:[{id,xy,colour,dx_px}],halo:{r_start,r_end,opacity},fan_px,wedge_present,absent:[boatness,average,plaque_reentry]}, expect:{tips:13,tip_dx_px:0,fan_px:>=540,halo_r_ratio:≈0.25,wedge_present:false}, tolerance:<Ravi-set px>, check:{method:render-frame, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change]}`.
   Mention/keyword counts inadmissible as observed (N-405 §2).

3. **Frames/continuity: B051→B052→B053 handoffs + recede-split conflict.**
   Needed F1 B052-start (=B051 end pose, 0px jump), F2 P1 tips, F3 P2/
   recede-start, F4 recede-end/settled, F5 B053-start/orbit-start; each
   frame ref + nodes present-not-cleared + fan/halo px + static duration.
   Why: D3 5.2s static 331.4–336.6 must be gone; plan lands recede 340.60,
   ≥1s settled before orbit 341.70 (brief §4a.2,§4a.4), but primary
   notes.py '48'→'49' retreat continues into B053, split unquantified
   (N-195) — F4/F5 decide with pixels, Ravi rules; B052 not live (ends
   B039, N-195/N-312), so unnamed base/commit proves nothing. Tuple:
   `evidence:{claim_id:c3, kind:visible+inherit, source:{path:<render+root json>, base:<commit>, hash:<prefix>, at:F1..F5, beat_offset:52}, observed:{frames:[{t_rel_onset,ref,nodes_present,fan_px,halo_r,jump_px}],static_s,recede_end_rel,settle_s}, expect:{jump_px:0,settle_s:>=1,static_s:<Ravi-set>}, tolerance:<Ravi-set px/s>, check:{method:render-frame, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change]}`.

Gaps: clock ruling, placed-take identity/onsets, tip/halo measurements,
keyed frames, recede-split ruling all OPEN — none closable by this prep.
plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed;
reviewer ravi pending-review.

STATS: `N-418,B052,DOC,17:33,17:36,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
