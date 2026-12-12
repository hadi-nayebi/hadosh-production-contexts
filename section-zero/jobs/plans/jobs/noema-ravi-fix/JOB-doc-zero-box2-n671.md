---
id: N-671
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# N-671 DOC audit: zero-box geometric check packet

Read-only grep of `JOB*.md` in ravi-fix/ only (573 files at snapshot); no project code run, no JSON writes. ARC-tag: cross-cutting legibility/overlap gate. Builds on N-666 census + N-657 row T7 without repeating them: this is the executable-check specification. Never self-review; reviewer ravi pending-review.

## CLAIMS / PACKET (3, 0 duplicates)
1. **Check geometry, not vocabulary, over every node type.** Corpus evidence: `zero-size` 9 files/13 lines, `w/h=0` 4/5, but `w==0`/`h==0`/`child union`/`visible children` 1 file each (N-666's own proposal) and `bbox` 1 — no implemented geometric check is on record, while `overlap` spans 64 files/77 lines. Spec: traverse all nodes (label, ray, tip, step, copy, origin, group) in the integrated fragment; a node is a defect candidate iff effective `w<=0 or h<=0` at any sampled time in its window AND it has ≥1 descendant that is visible then (opacity>0, scale>0, in-window). Resolve the descendant union box applying ancestor transforms/scale; report node id, beat, time window, parent box, child-union box. Lexical hits are seed examples only, never the pass criterion.
2. **Seeded test matrix must separate defect from legitimate point/invisible nodes (extends T7).** Required rows, each expect-labelled before any run: (a) visible zero-size label parent (B057 pattern) → hard FAIL; (b) zero-width-only / zero-height-only visible parent → hard FAIL (area-0 overlap is vacuous); (c) nested zero parent inside non-zero ancestor with visible children → hard FAIL, union still reported; (d) zero box with all descendants invisible/out-of-window → PASS-exempt, listed not silent; (e) declared point/origin marker with no visible area descendant (B063 origin[0,0] pattern) → WARN pending Ravi ruling, never auto-PASS; (f) sibling control with real box (label-houseboat 300x84, label-boatness 330x84/267x68) → PASS. A check passing (a)-(c) or failing (d)/(f) is itself defective; (e) unresolved keeps plan_ready=no.
3. **Acceptance: no vacuous overlap/legibility PASS.** Overlap and cap-height/legibility validators must consume the child-union box for any zero-parent node, or return `UNVERIFIABLE` — returning "0 overlaps" from an area-0 box is a hard FAIL of the validator. Acceptance run: seeded matrix (claim 2) all as labelled, then B057/B058/B063 re-checked on the integrated (not staged-only) fragment with per-node report, then B056-B063 overlap/legibility re-verified in player. Until that run exists and Ravi reviews it: gaps_closed=0, plan_ready=no, effective=pending-review.

STATS: `N-671,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
