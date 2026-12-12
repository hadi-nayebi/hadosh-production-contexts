---
id: N-476
beat: B037
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
updated: "2026-12-11 17:46 EST"
branch: muse/sz-jobs
---

# N-476 CODE B037 observe

Preflight PASS (text only, no code run): `sz-jobs/.../plans/context/B037.md` (plan_ready:no, gaps_open:16, sources_read:11) + only fragment copy on host `jobs/J0118-values-merge/work128/sc/section-zero/b036-040.json` (151 lines; B037 block L44-64). No integrated/live copy found on host — Ravi to confirm against live head. Dedup vs N-254 (W: asymmetric heights, plane expansion, Reference-speed label) and N-155 review: claims below are CODE-side, 0 duplicates. ARC-4 (3D above-table) per N-254 sourcing; 13-arrow rule n/a pre-local-space.

3 load-bearing claims, 0 duplicates, gaps_closed=0, plan_ready=no:

1. **Fragment is picture-empty — integrating ships voice over nothing.** b036-040.json L146-149: `"nodes": {}, "signals": {}, "cues": {}, "tracks": {}` for the whole stretch; no clips/voice nodes at all. Yet B037 visual notes prescribe unimplemented work (narrow pulse on reference grid, speedboat tray mark at zero before rise, wave across tray grid, bracket values → one clean `[6, 2, 0]`). None exists as executable code in this copy; render subtree must be authored, not tweaked.
2. **Clock conflict: fragment end overruns film clock by 0.800s.** Fragment B037 258.135–265.005 (6.87s, self-labelled "estimate (cut); P068 replaces with measured Ravi take") vs B037.md CLOCK film 258.122–264.205, live voice 258.372–264.005. Start agrees (+0.013) but end does not; B038 start in fragment (265.005) inherits the overrun. Retime to measured clock before any cue placement; do not place cues on fragment times.
3. **Ravi-only unprovable / hard-FAIL as written.** Beat `audio.voice`: "Hadi cloned-voice take as recorded in the cut"; no voice-037 clip, no `voices:{hadi,ravi}`, no `voice_mode` anywhere in fragment. In Ravi-only mode one non-Ravi clip = hard FAIL, never conditional pass. Also `motifs: []`, `on_screen_text: []`, purpose "draft: needs Hadi" — beat record under-declares screen (SPEED/Reference-speed labels per N-254 not inventoried here).

Gaps (open, not closed): live-head fragment confirmation, render subtree authoring, clock retime, Ravi take placement + strict lock, Reference-speed label ruling (N-254), purpose/on-screen Hadi draft. Never self-reviewed; reviewer ravi.

STATS: `N-476,B037,CODE,17:44,17:46,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 work128 b036-040.json only copy on host (live head unconfirmed)`
