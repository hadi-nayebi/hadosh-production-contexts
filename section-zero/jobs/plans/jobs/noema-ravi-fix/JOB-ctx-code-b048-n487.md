---
id: N-487
beat: B048
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc: ARC-4->5 transition (src: hadi-chat 2026-12-11 16:35 ARC-4, via N-235)
gaps_closed: 0
duplicates: 0
---
# N-487 CODE B048 observe (read-only text/grep, no code run)

Preflight PARTIAL PASS: `sz-jobs/.../plans/context/B048.md` (sources_read 6, gaps_open 9, plan_ready no) + J0118 `b046-050.json` B048 block (317.869–322.365) read as text. Live fragment absent: B048.md STABLE "not built — live film ends at B039"; `workshop/` primary absent on host (assets-intake = computer/glaze/oned only).

3 claims, 0 duplicates, gaps_closed=0, plan_ready=no, reviewer ravi pending-review, never self-reviewed:

1. **Picture-empty fragment + unlocated primary.** J0118 `b046-050.json` L150–153 `nodes/signals/cues/tracks: {}`; B048 is metadata only — pan-right/CRT/through-glass/void-dot exist only in `visual.notes` prose. Integrating ships voice over nothing. The implementing primary (`workshop/entry.py`, `void_scene.py`, CRT mesh, `room-extension.jpg`) is not on this host, so the entry cannot be rebuilt or verified here.
2. **Slot too short for the move / clock conflict.** Fragment slot 317.869–322.365 = 4.496s ("line 3.60s + 0.90s gap") vs B048.md cut picture: 6.0s continuous camera move + 0.90s hold, narration ends cut 303.98 while dolly/void run to ~306.9 (final_clock B048 300.9–307.933). A 4.5s slot truncates the 6.9s entry or desyncs voice from glass-crossing; ~17s fragment-vs-cut offset has no CLOCK reconciliation. Retime decision needed before cue placement — do not resolve here.
3. **Ravi-only prose, not a lock.** `voice-b048` asset `ravi-b048` ending 321.569, `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"` — free-text, placeholder take, named Hadi take `assets-intake/workshop/voice/entry.wav` absent on host. No structured strict selector; once P063 adds the Hadi variant, fallback = hard FAIL in Ravi-only mode. Needs clip-level player audit, no conditional pass. Purpose/on_screen_text also "draft: needs Hadi".

STATS: `N-487,B048,CODE,17:45,17:47,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 b046-050.json copy (live fragment + workshop primary absent on host)`
