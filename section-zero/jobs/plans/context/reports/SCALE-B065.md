---
job: B065
plan_ready: no
reviewer: noema-worker
date: 2026-12-11
---

# B065 — observe report

Sources read: `jobs/plans/context/B065.md`, `jobs/plans/context/HADI_ARC_20261211-1635.md` (ARC steps 8–9), `jobs/B061-065.md` (primary stretch plan/cut evidence). No push.

## 3 sourced claims

1. **Narration + timing (beat identity).** "As we draw closer, the house arrow resolves into a cluster. The direction we followed was its average." Scene 430.412–436.612, `computer/voice58.wav` @430.552; function: travel to house tip, one arrow → cluster whose average is the followed arrow, same average idea as boatness (B055), hands local map to B066.
   - src: `jobs/B061-065.md:77` — `| B065 | 430.412–436.612 | "As we draw closer, the house arrow resolves into a cluster. The direction we followed was its average." \`computer/voice58.wav\` @430.552; 430.70–431.65, 431.97–433.89, 434.21–435.88 | 165 | The travel to the house tip. One arrow becomes a cluster whose average is the arrow we followed. That is the same average idea as boatness (B055). Hands a local map to B066. |`
   - Note: in `jobs/plans/context/B065.md:11` this same narration is `src: none — maturity: raw`; the citation above is not yet carried into the context doc.

2. **ARC step: B065 is the ARC-8 → ARC-9 hinge (purpose delta → house, then house tour duplicating the boat sequence).**
   - src: `jobs/plans/context/HADI_ARC_20261211-1635.md:31` — `| 8 | Back to local space · purpose | … Reorder by PURPOSE → similar things in similar directions → a delta → the house. | local 3D | B056–B06x |`
   - src: `jobs/plans/context/HADI_ARC_20261211-1635.md:32` — `| 9 | House tour | Coming back, new concepts get added. A second tour on the house side, same way as the boat side, making other things like bricks/materials. The sequence duplicates itself once with the house. | | B06x–B077 |`
   - src: `jobs/plans/context/HADI_ARC_20261211-1635.md:44` — `- 2D → 3D local maps (adding one dimension) happen twice: once for boats, once for houses. Start with fewer arrows, introduce one or more, always end at 13.`

3. **Cut defect + required fix: the average is asserted, never drawn; plan must draw it.** In the cut the "house" label is gone while named and its leader points to one shaft, not the average. Fix: 12 house-example shafts (`home_space.py`) reading as one arrow, one fly-in, "house" label anchored to the mean tip, pulse on "its AVerage".
   - src: `jobs/B061-065.md:106` — `| D11 | 430.6–435.4 | "house" label is **gone while "the house arrow" is named** (432.05), and returns 435.05–435.44 with a ghost fade. Its final leader points to **one single shaft, not the average**, and the average ("the direction we followed was its average") is **never drawn**. The claim is only asserted. |`
   - src: `jobs/B061-065.md:200` — `8. **B065: one fly-in ≤6 px/frame, and draw the average (D9, D11, D13).**`
   - src: `jobs/B061-065.md:201` — `The **12 house-example shafts** (\`home_space.py\` points, from the common origin, house colour, 2 px) are drawn at their true 3D positions from 429.75 at full opacity. From the B062 pose they lie within ≈1–2 px of the house arrow, so they read as one arrow.`
   - src: `jobs/B061-065.md:207` — `"house" label stays on screen throughout. It is anchored to the house mean tip (= the average) … It is never anchored to a single shaft.`

## Gaps

- Context doc itself: not in live video (`B065.md:7`), no front matter, all maturity `raw`, narration `src: none` (`B065.md:11`); W pass ChatGPT intake unread, C pass cut frames not keyed, H pass memory-only (`B065.md:17-19`) — though `B061-065.md` already holds cut-frame evidence not linked from B065.md.
- **12 vs 13 conflict OPEN:** plan uses 12 house shafts (`B061-065.md:201`) vs ARC 13-arrow rule (`HADI_ARC_20261211-1635.md:44`, end at 13). Not resolved here; needs Ravi/Hadi ruling — do not worker-resolve.
- Unverified in this pass: `home_space.py` data/bundle ≤2px check, voice58 identity (Ravi-only audit), camera ≤6px/frame in player. No primary scene JSON read.

## Duplicates vs existing

- Diff-checked vs neighbors B064/B066: 7 of 8 claims in B065.md (ARC-LOCK, LOOK, CUT-FLOOR, LADDER + 3 gap lines) repeat verbatim; only narration is beat-specific. Same verdict already recorded in-file at `B065.md:24-28` (Noema review 2026-12-11 21:31 EST, plan_ready=no) — this report duplicates that verdict; its only new value is the primary citations above (`B061-065.md:77,106,200-207`; ARC:31-32,44) absent from B065.md.
- Global directions should be one canonical reference, not copied per beat.

## plan_ready: no

Context doc is raw/unsourced and mostly duplicate boilerplate; a stretch plan exists in `B061-065.md` but is not linked/cited in B065.md, and the 12-vs-13 conflict plus unverified bundle/voice/player checks block PLAN use. Next: cite claims 1–3 into B065.md, dedupe globals, Ravi ruling on 12 vs 13, re-review (reviewer ≠ owner).
