---
id: N-409
row: DOC-PILOT-B051
beat: B051
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:35 EST"
attempts: 1
report: JOB-doc-pilot-b051-n409.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:32"
end: "17:35"
branch: muse/sz-jobs
plan_ready: no
---

# N-409 DOC pilot B051 measurement prep — onsets/labels/frames needed (read-only grep/read, no code run)

ARC: ARC-5→6 transition (three properties tell boats apart → where is the common
part?), 13 arrows in force; average/boatness must not leak before B055 (N-311/N-194).
Pilot per N-404 §3, conditional on preflight PASS + clock ruling covering B051;
this prep measures nothing, places nothing, validates nothing. Each item below is
one load-bearing claim-to-be-measured with its N-405 evidence tuple pre-filled
except `observed`/`check` — empty `observed` = FAIL/BLOCKED, never pass. Max 3.

1. **Onsets: 4 word onsets on ONE named clock, conversion applied once.**
   Needed: clip-start, "three" (pulse anchor), sentence-2 "So", "common?", clip-end
   + intra-gap, all from the placed Ravi take waveform (listen/parse), not plan times.
   Why: three incompatible clocks already on paper — plan scene 327.045–334.778,
   voice 327.32–329.66 + 330.20–333.38, gap 0.54s, pulse ~327.49 (N-115);
   final_script start 347.29 dur 7.73 speech 5.9 (N-115); staged fragment
   `p072-exec/b051.json:151-187` Ravi TTS placeholder 6.601s at beat+0.10s,
   Hadi take `assets-intake/review/voice/51.wav` also exists (RAVI ONLY: identity
   must be proven ravi, unknown = hard FAIL). Tuple:
   `evidence:{claim_id:c1, kind:clock+voice, source:{path:<placed clip+root json>, base:<commit>, hash:<sha256-prefix>, at:voice-b051, beat_offset:51}, observed:{clip_start,three_onset,so_onset,common_onset,clip_end,gap,identity,method:listen}, expect:{gap:>=0.6s,pulse_delta:0}, tolerance:<Ravi-set s>, check:{method:listen, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change,clock_ruling]}`.
   Pass requires residual ≤ tolerance after exactly one conversion; importing
   327.x or 347.29 absolute times = fail (N-407 clock rule).

2. **Labels: inventory inherited vs B051-owned; on_screen_text is empty.**
   Needed: per-label rows {text, node-id, owner beat, opacity>0, in-frame, cap-px,
   contrast} for Size/History/Speed plaques (inherited from B049/B050, NO re-entry
   or labels double, cap ≥34px ≥7:1 — cut measured 17px, N-115), 13-arrow identity
   colours/tips, houseboat void label; plus negative rows: no boatness/average
   label in B051 (early-reveal risk, N-194), no duplicate plaque entry.
   Why: `b051.json:24-25` `on_screen_text: []`, note "draft: needs Hadi…not
   frame-verified; other labels not inventoried" — labels built from JSON/context
   alone would be invented (N-311). Tuple:
   `evidence:{claim_id:c2, kind:visible+inherit, source:{path:<live root json>, base:<commit>, hash:<prefix>, at:<node-ids>, beat_offset:51}, observed:{labels:[{text,node,owner,opacity,in_frame,cap_px,contrast}], absent:[boatness,average,plaque_reentry]}, expect:{cap_px:>=34,contrast:>=7:1,absent:true}, tolerance:exact, check:{method:render-frame, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change]}`.
   Mention/keyword counts inadmissible as observed (N-405 §2).

3. **Frames: 5 keyed frames at onset-relative times, incl. recede-conflict test.**
   Needed: F1 beat-start (= B050 end pose, 0px jump, fan ≥540px; cut 356px, N-115),
   F2 "three" pulse, F3 question mid ("directions/common" hold, fan still held),
   F4 group-exit (plan 333.70–333.90 axes+plaques+grid+void label), F5 beat-end/
   B052-start. Each: frame ref + node-ids present-and-not-cleared + fan width px.
   Why: recede timing OPEN — JSON visual says cues recede during B051 question,
   intended sequence holds fan through B051, origin recede is B052's spoken move
   (N-311 §3); F3/F4 decide it with pixels, Ravi rules. B051 not live (film ends
   B039, N-115/N-311), so frames must name base/commit or they prove nothing.
   Tuple:
   `evidence:{claim_id:c3, kind:visible, source:{path:<render+root json>, base:<commit>, hash:<prefix>, at:F1..F5, beat_offset:51}, observed:{frames:[{t_rel_onset,ref,nodes_present,fan_px,jump_px}]}, expect:{jump_px:0,fan_px:>=540,exit_after_question:true}, tolerance:<Ravi-set px/s>, check:{method:render-frame, by:ravi≠noema, result:skip}, expires_on:[base_change,source_hash_change]}`.

Gaps: clock ruling, placed-take identity, label inventory, keyed frames, recede
ruling all OPEN — none closable by this prep. plan_ready=no, gaps_closed=0,
json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-409,B051,DOC,17:32,17:35,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
