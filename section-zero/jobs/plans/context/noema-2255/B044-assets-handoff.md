---
beat: B044
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B044-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---

# B044 assets / hand-off criteria (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read as plain text only: `hidden_files/queue-2238/B044-planready.md`,
`hidden_files/queue-2240/B044-audio-ravi-clip.md`, and stale local
`~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B044.md`
(frontmatter `updated: "2026-12-11 15:39"`, plus 21:27 review). Status: shared 2026-12-11 22:55 batch, awaiting Ravi review (`plans/context/B044.md` + job frontmatter). No conditional pass.

## Claims (max 3, load-bearing)

1. **Houseboat asset is named but `raw`; cabin-light recipe is derived, not cut-measured.**
   Exact quotes: `- **assets_available[0]**: pair/beat41-assets/houseboat18.png (from original 3D scene), anchors.json (houseboat/cutter tips + origin in flower camera) — src: pair/Beat-41-reproduction.txt — pass: CTX-W-B044 — maturity: raw`
   and `- **picture houseboat image**: ceramic houseboat (houseboat18.png, tight-cropped) fades in vis=smooth(t,.30,1.12), 174 px wide, centred (356,399); small green leader line from the houseboat ray tip to the hull underside, above the name plaques — src: pair/beat41.py:79-87 — pass: CTX-CODE-B044 — maturity: raw`.
   Presence of `houseboat18.png`/`anchors.json` in shared space is not recorded;
   the only other asset is the unusable clone take:
   `- **assets_available[1]**: workshop/voice/home.wav clone take — src: INTAKE_MAP.md L16 — pass: CTX-W-B044 — maturity: raw`
   (Ravi clip still missing per queue-2240/B044-audio-ravi-clip.md).

2. **Cabin-glow / strip timing rests on derivation anchored to 280.74, C pass owed.**
   Exact quote: `plan_ready: no — missing: C pass 0.5 s cut-frame confirmation of EVENTS rows (cabin-light onset derived from pair/beat41.py, not measured in cut); live unbuilt`
   and `- **picture cabin glow timing**: glow=smooth(t,2.37,2.82) on the pair-beat clock; measured window_light_seconds [2.37, 2.82] — src: pair/beat41.py:79; pair/visual41.json — pass: CTX-CODE-B044 — maturity: raw`.
   Derived onset ~283.11 / full ~283.56, houseboat fade, and `[ size, history, speed ]`
   strip removal are therefore not PLAN-usable timings until measured in cut
   frames across the correct range [280.74, 284.02].

3. **No clean integrator hand-off; wrong spec-clock rows remain PLAN-pickable, beat live-unbuilt.**
   Exact quotes: `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   and `- **cut_range**: [277.58, 281.79] — src: workshop/HANDOFF.md L21–22 cut table (4:37.58 → next line 4:41.79) — pass: CTX-W-B044 — maturity: raw — WRONG: spec-clock, 3.16 s early at start / 2.23 s early at end; correct cut range [280.74, 284.02] per CLOCK.md + reports/CLK-R-B044.md (reviewer REVIEW-CLK-R-B044)`.
   Queue-2238 requires quarantine of spec-clock rows plus a hand-off naming
   target collection `b041-045`, assets, Ravi clip, and player acceptance
   check, handed to Ravi — none of which exists as ready in the stale file.

## Objectively incorrect thing (1)

A gap is marked closed on a derivation the same file says is unmeasured.
Exact quote: `- **gaps[4]**: exact cabin-light onset second in cut not measured — CLOSED (derived, C to verify): cabin glow smooth(t,2.37,2.82) in pair/beat41.py:79 anchored to measured cut start 280.74 → onset ~283.11, full ~283.56`
— while the header still says `cabin-light onset derived from pair/beat41.py, not measured in cut`.
Derived ≠ measured: gaps[4] must reopen (or stay explicitly open) in shared
`plans/context/B044.md` until the C pass measures onset/full in cut frames.
(Identified here; fix required in shared context before PLAN, so gaps_closed stays 0. Shared 2026-12-11 22:55 batch, awaiting Ravi review.)

## Pass / fail criteria to close plan_ready (all PASS required; any FAIL = plan_ready stays no)

PASS only if, in shared `muse/sz-jobs` `plans/context/B044.md`:
(a) Assets named + present in shared space: `pair/beat41-assets/houseboat18.png`,
    `anchors.json`, cabin porthole/glow recipe (position, radius, colours as in
    context file), and the Ravi-voice clip from B044-AUDIO-RAVI-CLIP with
    measured duration/onset fitting [280.74, 284.02]; `workshop/voice/home.wav`
    clone take quarantined/superseded, zero non-Ravi voice.
(b) C pass 0.5 s cut frames 280.74–284.02 confirm/correct every EVENTS row by
    eye: houseboat image fade-in/presence, strip on/off, cabin-light onset and
    full (replacing derived 283.11/283.56 or confirming them from frames),
    image+tag co-presence; gaps[4] closed only on that measurement.
(c) Hand-off written for Ravi: spec-clock rows (`cut_range [277.58, 281.79]`,
    `clock.cut_t0 277.58`, visual[0] @277.6, visual[1] @278.5–280.5) struck/
    quarantined, [280.74, 284.02] pinned as the only PLAN clock, target
    collection `b041-045` + integration target/branch named, B043→B044 and
    B044→B045 seams stated, player acceptance check; image/tag rule conflict
    ruled or carried as a named blocker — not silently resolved. Pair-package
    CRT dissolve must not be imported (conflicts[0] resolution: follow the cut,
    pair/ only for asset/cabin-light recipe).
(d) Reviewer ≠ owner (Ravi or non-Noema reviewer) verifies (a)–(c) and flips
    plan_ready; owner:noema does not self-review.
FAIL if any of: asset local-only/unnamed/`raw`-only, clone/other voice used,
derived cabin timing passed as measured, spec-clock rows still pickable,
C pass missing, hand-off target unnamed, or self-review. No conditional/rough pass.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0.
Status: shared 2026-12-11 22:55 batch, awaiting Ravi review.
