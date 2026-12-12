---
id: N-345
row: CTX-CODE-B085
beat: B085
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:25 EST"
attempts: 1
report: JOB-ctx-code-b085-n345.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:22"
end: "17:25"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-345 CODE B085 observe (read-only text, no code run)

ARC intended: ARC-12 language space — recognizability verdict only: "The name changes. The idea of a vessel that travels on water is still recognizable in both languages." Boat→barco landing is B084, widen/translation step B086/B086a; neither leaks here. Src: `plans/context/B085.md` narration + hadi_direction LANG; N-282 ARC line. 13-arrow rule: JSON records no arrow count at all (see claim 1); N-282 records 12 language charts / 12 concept arrows, do not pad to 13 — count must be pinned in PLAN, not assumed.

Preflight: PASS for text — B085.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b083-086a.json` and second copy `J0125-p086v082/frag_new/b083-086a.json` read/diffed as text; `jobs/B081-086.md` B085 row read. No code/player run; picture claims text-only, not frame-verified. B085.md STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B085.md/N-282 (W: narration-one-beat-ahead, frozen camera/zoom travel, identical boatness vector — not repeated):
1. **The JSON has no picture at all for B085 — placeholder voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]` ("not frame-verified; other labels not inventoried") in both copies. The visual note's promise — "hold the close-up on the same two neighborhoods and the matching gold directions… highlight the boat and barco tips together, then brighten their matching vessel shapes" — has zero executable nodes/cues/labels; `motifs:[M13]` is a tag, not a render. So "the name changes" currently has no boat/barco words on screen to change between, and there are no arrows whose count (12-chart vs 13-arrow local rule) could even be audited. Decision: integrating as-is ships Ravi placeholder voice with no labels, no gold pair, no vessel cue; PLAN must author nodes+cues+labels (or explicitly inherit a named prior-stretch subtree — none recorded) and pin the arrow/chart count before build.
2. **Three clocks, two durations, no pulses.** `B081-086.md`: B085 552.712–560.045 (7.333s, review voice @553.127). J0118 JSON: 602.985–609.625 (6.64s = Ravi take 6.040 + 0.60 gap), voice 603.085–609.125. J0125 frag_new: 596.438–603.078, same 6.64s shifted −6.547s. N-282's final_script duration is 7.33s, matching B081-086, not either JSON copy — so the JSON beat is ~0.69s shorter than the script/cut beat. No cues in either copy, so "name changes" / "recognizable" onsets are unkeyable from JSON. Decision: name one authoritative copy/clock/duration before PLAN; add measured name/recognizable cues from the placed Ravi take; do not time pulses off B081-086's review-voice offsets.
3. **Ravi-only hazard advertised in JSON + stale context doc.** Beat `audio.voice`: "Hadi take of the same wording exists: assets-intake/review/voice/85.wav"; `audio_runs` voice-b085 `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"`. J0125 copy is safer (`voices:{hadi:null, ravi:"ravi-b085", previous:null}`) but no copy is named authoritative, so a builder on J0118 inherits the hadi-variant invitation. In RAVI ONLY mode that variant must be excluded by construction — one non-Ravi clip = hard FAIL. Compounding: B085.md frontmatter `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2] (W unread, C unkeyed, H memory-only), PASSES lists only H, narration maturity raw `src:none`, and W-primary N-282 is not merged. Decision: adopt the voices{}-null form in the authoritative copy, sync B085.md passes/gaps_open before PLAN reads it.

Gaps: authoritative copy/clock/duration, placed Ravi word onsets, arrow/chart count pin (12 vs 13), current-cut frames (C pass), B085.md sync, player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-345,B085,CODE,17:22,17:25,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
