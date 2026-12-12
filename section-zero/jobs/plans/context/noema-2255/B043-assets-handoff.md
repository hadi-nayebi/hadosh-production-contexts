---
beat: B043
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B043-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---

# B043 assets / hand-off criteria (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read as plain text only: `hidden_files/queue-2238/B043-planready.md`,
`hidden_files/queue-2240/B043-audio-ravi.md`, and stale local
`~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B043.md`
(frontmatter `updated: "2026-12-11 15:39"`, plus 21:27 review). Status: shared 2026-12-11 22:55 batch, awaiting Ravi review (`plans/context/B043.md` + job frontmatter). No conditional pass.

## Claims (max 3, load-bearing)

1. **Base + strip assets are recipe-specified, not confirmed present/shared.**
   Exact quotes: `- **base**: 13-ray flower still \`selected=flower(1068)\`, crossfaded from \`tail_still=flower(824)\` at the pair start — src: workshop/ending.py L10-11, L119-121 — pass: CTX-CODE-B043 — maturity: raw`
   and `- **strip plate**: "[ size, history, speed ]", 49 px tall, NotoSans 30 px, cream fill (238,231,209,246), outline (154,145,118), at x=132, y=562 on 1280×720; neutral word (58,65,57), highlighted word rust (149,70,32) — src: workshop/ending.py L36-46, L49 — pass: CTX-CODE-B043 — maturity: raw`.
   The only `assets_available` entry is audio: `- **assets_available[0]**: path: workshop/voice/cutter.wav; kind: voice (Hadi clone) — src: workshop/voice/cutter.wav — pass: W — maturity: raw`.
   So no shared base still, strip plate/font, or Ravi clip is recorded as available; maturity is `raw` throughout.

2. **Timing that keys the strip to audio is unconfirmed and internally contradictory.**
   Exact quote: `plan_ready: no — missing: C pass 0.5 s cut-frame confirmation of EVENTS rows (strip appear/highlight timing by eye); live unbuilt`
   and `- **strip timing**: fades in at word('cutter','size')−0.46→−0.05, fades out before the B044 'home' line (T['home'].start−0.53→−0.05); each spoken word highlights tm−0.12→tm+0.11 rise, holds, falls tm+0.28→tm+0.69, for line_ids 'cutter' AND 'moves' — src: workshop/ending.py L52-57, L131-133 — pass: CTX-CODE-B043 — maturity: raw`.
   Those word times currently come from the Hadi-clone take (queue-2240/B043-audio-ravi.md: timings must be re-measured on the Ravi clip, not copied), so strip appear/highlight/fade-out cannot be pinned until B043-AUDIO-RAVI lands.

3. **No integrator hand-off exists; beat is live-unbuilt.**
   Exact quote: `- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.`
   Queue-2238 restates the required hand-off: build plan naming base still, strip plate/timing, Ravi clip, and B042→B043→B044 seams, with integration target/branch named for Ravi; do not build until a reviewer flips plan_ready. None of that is in the stale context file as a ready hand-off.

## Objectively incorrect thing (1)

EVENTS strip timing contradicts the file's own frames/recipe. Exact quote:
`wrong/inconsistent (4): (1) EVENTS strip fade-in placed 274.56–276.56, but visual[1]/visual[2] put strip absent at 277.0 and fade-in at word(size)−0.46 ≈277.87 — EVENTS rows contradict the file's own W frames/recipe.`
Fix required before PLAN: correct/quarantine the 274.56–276.56 EVENTS rows in
shared `plans/context/B043.md`; do not plan from EVENTS as written. (Identified here; fix required in shared context before PLAN, so gaps_closed stays 0. Shared 2026-12-11 22:55 batch, awaiting Ravi review.)

## Pass / fail criteria to close plan_ready (all PASS required; any FAIL = plan_ready stays no)

PASS only if, in shared `muse/sz-jobs` `plans/context/B043.md`:
(a) Assets named + present in shared space: base still `selected=flower(1068)`
    (and `tail_still=flower(824)` crossfade source), strip plate spec as quoted
    above (geometry/colours/font), and the Ravi-voice clip from B043-AUDIO-RAVI
    with measured word timings for size/history/speed; `workshop/voice/cutter.wav`
    marked superseded for Ravi-only, zero non-Ravi voice.
(b) C pass 0.5 s cut frames 274.0–280.5 confirm/correct every EVENTS row by eye:
    strip absent→appear, each word highlight, fade-out before B044 `home`;
    the 274.56–276.56 contradiction removed; cut_range end (280.9333 vs 280.26)
    reconciled to one clock.
(c) Hand-off written for Ravi: target collection `b041-045`, integration
    target/branch, B042→B043 seam (selected pair held, green tags/rays) and
    B043→B044 seam (strip fade-out), asset list from (a), timings from (b),
    player acceptance check; open tag-rule question
    (`Does our B042/B043 base keep the green highlighted houseboat tag the cut shows (vs our 'no tag while image shows' rule)?`)
    ruled or explicitly carried as a named blocker — not silently resolved.
(d) Reviewer ≠ owner (Ravi or non-Noema reviewer) verifies (a)–(c) and flips
    plan_ready; owner:noema does not self-review.
FAIL if any of: asset local-only/unnamed/`raw`-only, Hadi-clone or copied word
timings used, EVENTS contradiction retained, C pass missing, hand-off target
unnamed, or self-review. No conditional/rough pass.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0.
Status: shared 2026-12-11 22:55 batch, awaiting Ravi review.
