---
id: N-415
row: DOC-ANCHORS
beat: B049-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:35 EST"
attempts: 1
report: JOB-doc-anchors-n415.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:32"
end: "17:35"
branch: muse/sz-jobs
---

# N-415 DOC placed-voice anchor inventory B049–B109 vs null-src shells

ARC: computer local space → purpose/delta → house → sphere/language → attention/prediction. Read-only grep/read of JOB-ctx-code-b049…b109 (N-309…N-369 + earlier CODE); no code run, no player, json_writes=0.

## Inventory (anchor = placed Ravi clip picture must key to; shell = no usable anchor)

| Stretch | Placed anchor (sz-jobs/J0118 text) | Null-src / unkeyable shell |
|---|---|---|
| B049–B065 | `ravi-bXXX`, voice = beat start +0.10s, gain 0.861 (e.g. B052 347.178–352.137, B056 366.544–372.689, B058 379.882–386.392, B059 397.778–404.158, B062 421.742–427.822, B063 428.719–435.149, B064 436.045–441.685); repo fragments often voice-only, nodes/signals/cues/tracks `{}` | Staged picture copies on older clock (−10.490s, e.g. B059 387.188, B062 411.152, B063 418.129): nodes keyed there are NOT anchored to placed voice until rebased |
| B066–B072 | Placed in sz-jobs JSON despite B066/B067/B068/B071/B072.md `src: none`: B066 450.351–456.631, B067 457.528–462.408, B068 463.304–468.385, B071 469.282–474.973, B072 475.869–483.269 (all ravi, +0.10, 0.861; B072 gap 2.20s anomaly) | Staged b066-072 fragment: `audio_runs voice-b066-072=[]`, beats `INFERRED_PROVISIONAL_do_not_key`, node keys film−2.1333 — empty voice shell. **B069/B070: no beat, no zero-length shell, no B069/B070.md at all** (archive indistinguishable from drop) |
| B073–B077 | B074/B077 placed `ravi-b074/b077` placeholder-ravi wav (5.560s/6.140s, 0.861); B076 sz-jobs placed 509.301–515.570, beat 509.201–516.367, nodes `{}` | Staged: B073/B075/B076 `audio.voice: UNKNOWN_PLACED_CLIP_unmoved_shell`, `INFERRED…do_not_key`; B076 asset `voice-shell-b076` **src null** `do_not_integrate_until_copied_verbatim`, staged clock ~10.8s off placed. Cues estimated char-proportional, not measured onsets |
| B078–B109 | Placed Ravi placeholder throughout J0118 (+0.10, 0.861), e.g. B079 531.523–538.403, B081 553.078–559.448, B086 609.725–613.615, B092 656.087–663.368, B105 797.843–802.004, B106 796.057–800.737 (`voices:{hadi:null,ravi:ravi-b106}`), B108 813.284–822.278, B109 to 836.258 | No null-src voice shell found in this stretch, but anchor is beat-level only: `cues:{}` in both copies (B084–B109 repeatedly), so word onsets unkeyable; J0125 copy −6.547s vs J0118, final_script/plan clocks +10–50s off — wrong copy = whole stretch misplaced. Hadi-variant prose (`P063 adds the hadi variant`) on many beats = Ravi-only swap trap, not a lock |

## 3 load-bearing claims, 0 duplicates
1. **The only trustworthy anchor pattern B049–B109 is placed `ravi-bXXX` at beat+0.10s/gain 0.861 in sz-jobs/J0118 text — and only after Ravi names that copy/clock authoritative**, because staged/plan/J0125/final_script copies of the same beats sit −10.490s, −6.547s, or +10–50s away; copying node/cue times across copies misplaces picture by that offset, not by a polish amount.
2. **True null-src shells are concentrated, not general: staged B066–B068/B071–B072 (empty `audio_runs`), B073/B075/B076 (`UNKNOWN_PLACED_CLIP_unmoved_shell`; B076 `voice-shell-b076` src null), and B069/B070 (absent entirely).** Those staged fragments must be re-keyed/spliced verbatim to the placed clips above or explicitly archived (B069/B070); nothing in them may be keyed as-is, and B066–B072.md `src: none` must be corrected to cite the placed JSON.
3. **Even where voice is placed (esp. B078–B109), anchoring stops at beat start: `cues:{}` means no measured word onsets**, so pulses/labels/entry-0.22s-before-word cannot be verified from JSON — PLAN must add measured say-* cues from the placed Ravi takes (placeholder ≠ final take; Hadi variant must stay unplaced, one non-Ravi clip = hard FAIL) before any timing PASS.

Gaps: authoritative copy/clock ruling, measured word cues, B069/B070 archive record, final (non-placeholder) Ravi takes, player verification, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-415,B049-B109,DOC,17:32,17:35,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
