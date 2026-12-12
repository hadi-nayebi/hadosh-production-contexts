---
id: N-462
row: CTX-CODE-B023
beat: B023
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:45 EST"
attempts: 1
report: JOB-ctx-code-b023-n462.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:41"
end: "17:45"
branch: muse/sz-jobs
plan_ready: no
---

# N-462 CODE B023 observe (read-only text, no code run, json_writes=0)

ARC: ARC-3 2D (B021–B033/35, camera tilts, objects lift above table) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md:26` v1.1 iterating, conflicts OPEN. B023 serves ARC-3 by giving the plane's vertical direction its meaning (above = longer history, below = recent), the second independent number B020 asked for. 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B023.md` (plan_ready: no, passes_done: 2, gaps_open: 4, sources_read: 0), HADI_ARC file, prior W job N-239 (to avoid duplicates), and beat B023 + tint/axis/label/tag nodes + audio_runs in `hidden_files/ravi-fix/integrated/section-zero/b021-025.json` (local integrated copy 2026-12-11 15:07). Live polish fragment/root not on this host, so claims are true of the copy read; Ravi must confirm on live head. Duplicates vs N-239/B023.md: 0 (N-239 covered primary-picture sign, plaque style, continuity; below is code encoding/timing/voice only).

## Claims (max 3)

1. **The sign conflict is encoded in the code, not just second-hand in the Doc: the galleon rises into the longer-history half while its tag inks a negative second number.** beats[B023] 139.245–146.745, unit U03, on_screen_text [Longer history, More recent designs, "[8, −5]"], visual "the galleon rises along its size column into the longer-history half" + "its tag rides up with it"; tag-galleon-risen-suffix why: `the new second number ", -5" inks in`. So screen-up/old = −5 in the implemented coordinate, opposite the up-is-positive reading the axis drawing invites, and B023.md still lists "(8, −5) sign conflict vs above = old: unresolved, must be settled before PLAN assigns era signs" while purpose/on_screen_text_note both say "draft: needs Hadi" and the beat carries no ARC tag. PLAN/Ravi must rule the convention explicitly (y-down declared on screen, or flip to +5) before B024/B025 placements inherit it. — src: integrated b021-025.json beats[B023], tag-galleon-risen-suffix; sz-jobs B023.md CONCEPTS/GAPS
2. **The above half is named, shaded and axed ~1s before the narration names it, breaking the beat's own "as it is named" rule for the first clause.** Voice-023 runs 139.18–146.475 inside beat 139.245–146.745, but label-longer-history fades 138.2–138.8, tint-history keys start 138.267, and history-axis-up draws 138.567–138.967 — all in B022's tail, before "above the line" is spoken — whereas the below half is clause-synced (tint-recent 142.267, history-axis-down 142.467–142.833, label-more-recent 142.5–143.0) against visual layer why "each half is shaded as it is named" and label whys "fades in as it is named (unchanged timing)". Either the pre-emption is a deliberate B022-tail lead-in (then the whys/beat boundary are wrong) or the first-clause cues are ~1s early; player check on live head decides. — src: integrated b021-025.json audio_runs[audio-5][voice-023], tint-history/tint-recent, history-axis-up/down, label-longer-history/label-more-recent, beats[B023].visual
3. **Ravi-only is not strict for B023 in this JSON, and the Ravi take's fit is unverifiable from its asset note.** audio_runs voice-023: `asset: "line-b023"`, `voices: {hadi: "line-b023", ravi: "voice-b023-ravi"}`; beats[B023].audio.voice points at `assets/voice/lines/B023_above-and-below-the-line.wav`. Any path using `asset`/fallback plays a non-Ravi clip = hard FAIL in Ravi-only mode. Unlike neighbours voice-b021/b022/b024-ravi (notes give take duration, placed slot, LUFS), voice-b023-ravi's note is only "Ravi TTS, not Hadi" with sha256 and no duration, so whether the take fills/overflows the 139.18–146.475 (7.295s) window cannot be checked here. Fix direction for PLAN/Ravi (not done here): strict ravi default or prove root forces ravi with no fallback, plus record take duration/LUFS like B021/B022/B024. — src: integrated b021-025.json audio_runs[audio-5][voice-023], assets[voice-b023-ravi] vs voice-b021/b022/b024-ravi notes, beats[B023].audio

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (encoded −5-vs-rise sign conflict + draft/no ARC tag; above-half cues ~1s pre-empt narration; non-strict Ravi-only default + unverifiable take fit)
- plan_ready: no — live-head JSON/root not on host, B023.md plan_ready: no (no CLOCK row, STABLE unsynced, Hadi check pending). Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-462,B023,CODE,17:41,17:45,4,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b021-025.json copy 2026-12-11 15:07 (live polish fragment/root absent on host)`
