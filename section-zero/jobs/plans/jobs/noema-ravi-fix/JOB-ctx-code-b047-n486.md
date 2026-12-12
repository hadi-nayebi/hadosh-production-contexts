---
id: N-486
beat: B047
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
branch: muse/sz-jobs
updated: "2026-12-11 17:47 EST"
---

# N-486 CODE B047 observe — done-unreviewed

ARC: ARC-4→6 setup, room limit / right-angle marks (src: hadi-chat 2026-12-11 16:35 ARC-4, via JOB-arc-tag-b036-048-n235 B047 row, as cited in N-264).

Preflight PASS (local text only, no code run): `sz-jobs/section-zero/jobs/plans/context/B047.md` (plan_ready:no, gaps_open:10, sources_read:6) + J0118 copy `jobs/J0118-values-merge/work128/sc/section-zero/b046-050.json` B047 block 311.771–317.869. Live head unconfirmed on this host; B047.md STABLE says not built, live ends at B039. Dedup vs W N-264 (workshop primary absent, final_script clock, ARC tag absent from B047.md) — claims below are CODE-fragment-specific.

3 load-bearing claims, 0 duplicates, gaps_closed=0, plan_ready=no:

1. **Picture-empty fragment.** `nodes/signals/cues/tracks` all `{}`; B047 is beat metadata + voice only, while visual note promises "Recall the three workshop axes at their common origin and emphasize their perpendicular geometry." No axis strokes, right-angle marks, bracket, or flower persistence is encoded here — integrating this copy ships Ravi voice over whatever a prior fragment happens to leave on screen (unproven), or nothing. Needs render subtree + player frames before any PASS.
2. **Ravi placeholder is the default asset, but lock is prose.** `voice-b047` asset=`ravi-b047` (placeholder-ravi/B047_voice.wav, sha256 recorded, 5.201s, 311.871–317.072, gain 0.861), `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"`. Beat `audio.voice` advertises Hadi take path `assets-intake/workshop/voice/perpendicular.wav`. No structured voices/selector in fragment — Ravi-only zero holds only if root never swaps in the Hadi variant; clip-level player audit required, one non-Ravi clip = hard FAIL. Placeholder status must stay explicit.
3. **Clock + screen under-declared.** Fragment 311.771–317.869 (6.098s = 5.20 line + 0.90 gap) vs B047.md cut clock 295.46–300.10 — ~+16.3s offset with no CLOCK mapping in fragment; `on_screen_text: []` despite bracket `[ size, history, speed, ? ]` required all beat, purpose/on-screen "draft: needs Hadi", status "cut only". Citing fragment times against cut frames lands ~16s late; beat record cannot gate PLAN.

Gaps: live fragment/root confirmation, render subtree for axes/marks/bracket, 13-arrow count, workshop primary sync (per N-264), C pass + CPT ids per B047.md. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-486,B047,CODE,17:45,17:47,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 b046-050.json copy (live head unconfirmed)`
