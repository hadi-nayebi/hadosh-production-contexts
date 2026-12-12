---
id: N-752
beat: B015
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-752 CODE B015 twice-patch verify (simulate only)

Inputs: `JOB-code-b015-twice-n746.md`, `patch-B015-twice-n746.json`.
Target read-only: `integrated/section-zero/b011-015.json`; cue times from
`integrated/section-zero-b001-035.final.json`. `integrated/` not edited.
No self-review; Ravi reviews.

## Claims (3) — python-checked
1. PASS target exists: `beats[4]` is B015 (74.945–83.412s),
   `beats[4].written.on_screen_text=[galleon,yacht,anything,2,4,8]`,
   `nodes.in-teaching-surface-1` exists (list, 6 direct children).
   Caveat: `matching-brass-span-1/2` are nested descendants, not direct
   children, so "beside" them is not the stated parent as written.
2. PASS timing inside span, FAIL semantic anchor: simulated token
   `arithmetic-arithmetic`→`arithmetic-relation+0.47` resolves to
   75.813–76.843s (1.030s), inside B015. But that is the brass-span/first-
   mention window, not the patch's claimed spoken "That 'twice'…" sentence
   (after "over eight", pulse at 78.762s). Anchor/onset must be re-measured
   on ravi-b015 before applying; caption cue anchored the same way inherits
   the mismatch. Fragment `cues={}` — cues resolve only via final root.
3. PASS no duplicate in simulation: pre-patch zero node ids/assets contain
   'twice' and on_screen_text has no 'twice'; after in-memory simulation
   exactly 1× `twice-word-token` and 1× on_screen 'twice'.

## Verdict: FAIL as apply-ready patch (structural checks pass)
Blockers: proposed node has no `box`/`origin`/`tracks` (unplaceable);
asset `arithmetic-twice-word-glazed` does not exist (declared NEW, to
create); parent ambiguity vs nested brass spans; timing anchors first
mention while text/caption claim the second. Fix those, then Ravi
player-check legibility/collisions. gaps_closed 0, plan_ready no.
