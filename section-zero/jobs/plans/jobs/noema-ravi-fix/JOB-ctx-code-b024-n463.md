---
id: N-463
row: CTX-CODE-B024
beat: B024
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:44 EST"
attempts: 1
report: JOB-ctx-code-b024-n463.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:41"
end: "17:44"
branch: muse/sz-jobs
plan_ready: no
---

# N-463 CODE B024 observe (read-only text, json_writes=0)

ARC: ARC-3 2D (B021–B033/35, camera tilts, objects lift above table; size×history plane) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1 iterating, conflicts OPEN. B024 is the yacht test (C021-025-4): same-ish size, modern era, so it must land below the line at its own size coordinate — proving the second number is independent. 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B024.md` (plan_ready: no, passes_done: 2, gaps_open: 4, sources_read: 0), HADI_ARC file, prior W job JOB-ctx-w-b024-n240.md (for dedup), and beat B024 + cues/signals/audio_runs/assets in `hidden_files/ravi-fix/integrated/section-zero/b021-025.json` (local integrated copy 2026-12-11 15:07 UTC). Live polish fragment/root not on this host, so claims are true of the copy read; Ravi must confirm on live head. 0 duplicates vs N-240 (W covered narration/labels/continuity; below is CODE-only).

## Claims (max 3)

1. **The JSON teaches equal size, contradicting the established 1D values.** beats[B024] 146.745–152.645 visual notes: yacht "near galleon's horizontal size coordinate"; layers: "slides to the galleon's size and drops below the line" + prop `plane-marks/size-column-down`, "the column shows it shares the galleon's size". But B024.md RELIES ON C006-010-5: yacht = 4, galleon = 8 — "about as big" is loose talk (N-240 decision: yacht stays left of galleon on Size). As coded, the shared size column visually asserts yacht size = galleon size, undoing the 1D scale the ARC-3 plane is built on. Either the column/x must move to yacht's own size mark, or PLAN/Hadi must explicitly ratify "about as big" as a new size claim — currently neither is recorded; purpose is still "draft: needs Hadi". — src: integrated b021-025.json beats[B024].visual vs sz-jobs B024.md CONCEPTS; JOB-ctx-w-b024-n240.md claim 1
2. **Ravi-only is not strict for B024 in this JSON.** audio_runs voice-024: `asset: "line-b024"`, `voices: {hadi: "line-b024", ravi: "voice-b024-ravi", previous: null}`, time 146.83–152.44 inside beat 146.745–152.645; beats[B024].audio.voice points at `assets/voice/lines/B024_what-about-a-yacht.wav`. Any path using `asset`/fallback plays a non-Ravi clip = hard FAIL in Ravi-only mode, zero tolerance. The Ravi take itself is documented fit: `voice-b024-ravi` = placeholder-ravi/B024_ravi.wav, "5.182s in 5.61s placed slot", and pulse-galleon-b024 was re-measured on the NEW Ravi take (cue say-galleon-b024 150.305, peak 150.577, onset 150.475) — so only the default/fallback needs strict-ravi treatment or proof root forces ravi. — src: integrated b021-025.json audio_runs[voice-024], assets[voice-b024-ravi], cues/signals[pulse-galleon-b024]
3. **Beat carries no readable labels and fragment cannot verify its motion; B024.md clock disagrees with JSON.** beats[B024] motifs [], on_screen_text [] with note "draft: needs Hadi - read from the cut frames", purpose draft — no "yacht"/size/era label is asserted in the beat itself (axis labels live in B023's history-axis layers), and cues hold only say-galleon-b024 for this beat: no pulse on "yacht", "modern", or the test question "Where would it go?". Fragment `"tracks": {}` and paths relative to ROOT (_readme: joined by $include) mean yacht slide/drop timing is unverifiable from this file. B024.md compounds it: STABLE unsynced ("live fragment b021-025.json not opened"), CLOCK.md has no B024 row, final_script start 149.71 vs JSON beat start 146.745 (~3s, src est>cut) — do not claim sync, labels, or clock closure from these files; PLAN needs root + player check. — src: integrated b021-025.json _readme, cues/tracks, beats[B024].written; sz-jobs B024.md CLOCK/STABLE/GAPS

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (shared size column teaches yacht=galleon size vs 4 vs 8; non-strict Ravi-only default; unlabelled beat + fragment-unverifiable motion + stale B024.md clock/STABLE)
- plan_ready: no — live-head JSON/root not on host, B024.md plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-463,B024,CODE,17:41,17:44,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b021-025.json copy 2026-12-11 15:07 UTC (live polish fragment/root absent on host)`
