---
id: N-711
beat: B036-B045
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-711 DOC B036-B045 empty-shell / Hadi-clone fix sequence

Read-only grep of JOB*.md in this directory; no project code run. Never self-reviewed; reviewer: ravi.

## Claims (max 3)

1. **Both stretches are empty shells declaring Hadi-clone voice — hard FAIL as written.**
   `b036-040.json` and `b041-045.json` (J0118 copies, the only host copies) have
   `nodes/signals/cues/tracks/assets: {}`; every beat B036–B045 is metadata-only
   with `audio.voice: "Hadi cloned-voice take as recorded in the cut"`, timing
   self-labelled estimate / "P068 replaces with measured Ravi take", and no
   voice clip, `voices`, or `voice_mode`. Integrating either ships voice over
   nothing and breaks Ravi-only zero (one non-Ravi clip = hard FAIL, never
   conditional). Sources: JOB-ctx-code-b036-n475.md, JOB-ctx-code-b037-n476.md,
   JOB-ctx-code-b038-n477.md, JOB-ctx-code-b039-n478.md,
   JOB-ctx-code-b040-n479.md, JOB-ctx-code-b041-n480.md,
   JOB-ctx-code-b042-n481.md, JOB-ctx-code-b043-n482.md,
   JOB-ctx-code-b044-n483.md, JOB-ctx-code-b045-n484.md.

2. **Lock/owner status: Noema proposes only; Ravi integrates.**
   B036: lock `locks/b036-040/owner` = J0223; "Fragment is lock-held (J0223);
   Noema proposes only, Ravi integrates" (JOB-ctx-code-b036-n475.md).
   B041–B045: live fragment absent / live unbuilt on this host, Ravi to confirm
   against live head (JOB-ctx-code-b041-n480.md, JOB-ctx-code-b043-n482.md,
   JOB-ctx-code-b044-n483.md, JOB-ctx-code-b045-n484.md). No lock owner for
   b041-045 is evidenced in the grepped JOB docs — do not assume J0223 covers it;
   Ravi to state it. Fragment clocks are estimates offset from cut/film clocks
   (e.g. B037 +0.800s end overrun, B042 ~12.3–14.5s late, B044/B045 ~15–16s
   late), so no cue may be placed on fragment times (sources in claim 1).

3. **Ordered fix sequence (proposal for Ravi, in dependency order):**
   1. Ravi confirms live-head state for b036-040 + b041-045 and lock ownership
      (J0223 for b036-040; b041-045 unstated) — unlock/assign before any edit.
   2. Retime both fragments to the measured Ravi-take / cut clock; discard
      fragment estimate clocks (claim 2 offsets).
   3. Author the render subtree (nodes/signals/cues/tracks/assets) per beat
      visual notes — this is new authoring, not a tweak (JOB-ctx-code-b037-n476.md).
      Fix known wrong notes while authoring, e.g. B045 moves the arrow, not the
      hull (JOB-ctx-code-b045-n484.md); declare motifs/on_screen_text instead of
      `[]` / "draft: needs Hadi".
   4. P068: place measured Ravi takes for all 10 beats, remove Hadi-clone
      declaration, add `voices`/`voice_mode` with strict Ravi-only selector
      (pattern: root `order:["ravi"], strict:true` per JOB-VERIFY-ravi-zero.md /
      JOB-INTEGRATE-ravi-zero.md, which covered B001–B035 only).
   5. Clip-level player audit of every B036–B045 clip: 10/10 Ravi, 0 non-Ravi/
      unknown; any non-Ravi = hard FAIL. Reviewer ravi ≠ owner noema; only then
      can plan_ready move from no.

Gaps (open, not closed): live-head confirmation, b041-045 lock owner, render
authoring, clock retime, Ravi take placement + strict selector, player audit.
