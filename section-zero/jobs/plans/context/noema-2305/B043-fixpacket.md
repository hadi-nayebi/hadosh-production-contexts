---
beat: B043
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B043-FIXPACKET
updated: "2026-12-11 23:05 EST"
---

# B043 fix packet (ZERO GitHub/Drive calls; no self-review; Ravi reviewer)

Sources: stage-2300/B043-gapclosure.md; stage-2250/B043-planready.md +
B043-audio-ravi.md; stage-2255/B043-assets-handoff.md (all resting on stale
local context `updated: "2026-12-11 15:39"` + 21:27 review). Local = NOT DONE
until applied in shared `muse/sz-jobs` `plans/context/B043.md` and reviewed.
This packet closes nothing by itself.

## Load-bearing claims (3)
1. All 11 gap rows from stage-2300 get exactly one apply-ready edit,
   measurement step, or ruling question below; none is silently resolved.
2. Audio/timing cannot be pinned from sources: only Hadi-clone
   `workshop/voice/cutter.wav` is named, and EVENTS strip rows contradict
   the W frames/recipe — so rows 3/4/11 are measurement/generation steps,
   not invented values.
3. Rows 6/8/9/10 are decisions no source settles; each is posed to Ravi
   (10 via Ravi to Hadi) with options + recommendation, not decided here.

## Fix per gap row
1. **film_range unmeasured — MEASURE.** After Ravi integrates the built beat,
   record first/last film timestamps of B043 in shared context as
   `film_range: [<t_start>, <t_end>] (measured in player, <date>)`,
   replacing the unmeasured entry. No value is supplied here: beat is
   live-unbuilt, so any number now would be invented. Owner: Ravi
   integrator; Noema records.
2. **clock.film_t0 unmeasured — MEASURE.** Same session as row 1: set
   `clock.film_t0: <t_start from row 1>` from the same player measurement;
   do not derive it from cut/spec clocks. Owner: Ravi integrator.
3. **cut_t0 not measured from cut event — MEASURE (B043-C-STRIP).** In cut
   frames 274.0–280.5 at 0.5 s steps, find first frame where `size` in the
   `[ size, history, speed ]` strip is highlighted (rust) vs neutral;
   record that frame time as measured `'size' highlight onset`, then set
   `clock.cut_t0` from that onset per the C-pass definition in context,
   replacing `from final_clock, not measured from a cut event`. Cite the
   two bracketing frame times (last neutral, first highlighted).
4. **0.5 s C frame confirmation owed — EDIT now + MEASURE.** Apply-ready
   quarantine edit in shared context:
   old: EVENTS strip fade-in `274.56–276.56`
   new: `QUARANTINED — EVENTS strip fade-in 274.56–276.56 contradicts
   visual[1]/visual[2] (strip absent 277.0, fade-in word(size)−0.46
   ≈277.87); do not plan from this row until C pass replaces it.`
   Then C pass: frames 274.0–280.5 every 0.5 s, record strip
   absent/fading/present + which word highlighted at each frame; replace
   the quarantined row with those observed times. Also reconcile
   cut_range end `280.9333 vs 280.26` (stage-2255) to one clock value
   from the same frames. Owner: Noema worker, Ravi reviews.
5. **Live beat unbuilt — EDIT (hand-off insert).** After rows 3/4/11 land,
   insert into shared context, verbatim structure with fields filled from
   those rows (no field invented):
   `HANDOFF B043: target collection b041-045; base selected=flower(1068),
   crossfade tail_still=flower(824); strip plate "[ size, history,
   speed ]" 49px, NotoSans 30px, cream (238,231,209,246), outline
   (154,145,118), x=132 y=562 on 1280×720, neutral (58,65,57), highlight
   rust (149,70,32); strip timings <from row 4>; Ravi clip <path +
   word timings from row 11>; seams B042→B043 <selected pair held> and
   B043→B044 <strip fade-out before 'home'>; acceptance: play in player,
   strip/highlight sync + Ravi-only voice checked by reviewer ≠ owner.`
   Integration itself: Ravi. Do not build before reviewer flips plan_ready.
6. **Green houseboat tag vs no-tag rule — RULING for Ravi/Hadi.**
   Q: keep the green highlighted houseboat tag the cut shows, or apply
   our 'no tag while image shows' rule and remove it?
   A) Keep tag (match cut; record a named exception to the no-tag rule).
   B) Remove tag (rule wins; picture differs from cut).
   Recommendation: A — the cut is the reference the C pass measures
   against (rows 3/4), and B would need its own justification against
   the cut; but rule ownership is Ravi/Hadi's, not Noema's.
7. **Strip highlight phone visibility — MEASURE.** Using the row-4
   full-res frames at each word highlight (size/history/speed), render
   each at phone width and record per word: `highlight legible at phone
   width: yes/no (frame <t>)`. If any `no`, stop and pose plate-size/
   contrast change to Ravi with the frame cited — do not resize the
   49 px/30 px plate spec unilaterally.
8. **age vs history OPEN conflict — RULING for Ravi/Hadi (before row 11
   generation).** Q: narration/strip word is `history` (narration:
   "in size, history, and speed"; strip `[ size, history, speed ]`) or
   `age` (`computer/Direction-section-transcript.txt L19`: "came close
   on size, age, and speed")?
   A) `history` everywhere. B) `age` everywhere (narration + strip plate
   + highlight timings all change).
   Recommendation: A — two of three artefacts (narration, strip) already
   agree on `history`; B is a bigger change needing explicit direction.
   Row 11 must not generate until this is ruled or Ravi confirms A.
9. **Duplicate beat41.py authority — RULING for Ravi.**
   Q: `workshop/beat41.py` and `pair/beat41.py` are byte-identical;
   `ending.py` imports `from beat41 import tabletop` (workshop copy)
   while SOURCE_MAP names `pair/beat41.py`. Which is authoritative if
   they drift? A) workshop copy (what actually imports/runs).
   B) pair copy (what SOURCE_MAP names; import path must change).
   Recommendation: A, and edit SOURCE_MAP to name the workshop copy as
   authoritative with pair/ as mirror — authority should follow the
   code path that executes. Ravi rules; edit follows ruling.
10. **Hadi 2026-12-07 recall question — RULING for Hadi via Ravi.**
    Q (Hadi, on "With size, history, and speed, we can see how one boat
    differs from another. But what makes these all boats?"): "This is a
    recall for a question we asked before, isn't it? Does not feel like
    a recall, or is it okay? Do we need a recall?"
    A) Leave line as-is (no recall added). B) Add/reword a recall.
    Recommendation: A until Hadi says otherwise — no source supports a
    reword, and inventing one would change narration + row 11 audio.
    Carry as named blocker, not silently dropped.
11. **Audio: only Hadi clone named — EDIT + generation step.**
    Apply-ready edit in shared context:
    old: `- **assets_available[0]**: path: workshop/voice/cutter.wav;
    kind: voice (Hadi clone)`
    new: `- **assets_available[0]**: path: workshop/voice/cutter.wav;
    kind: voice (Hadi clone) — SUPERSEDED for Ravi-only, do not build
    with this take` plus new row `- **assets_available[1]**: Ravi-voice
    clip: <path TBD by B043-AUDIO-RAVI>; line: "This cutter patrols the
    coast. On our map, it comes close to the houseboat in size, history,
    and speed."; duration: <measured>; word timings cutter/coast/
    houseboat/size/history/speed: <measured on Ravi clip, not copied
    from clone timings cutter 0.31, coast 1.27, houseboat 3.67, size
    4.27, history 4.85, speed 5.95>`.
    Step: search shared space for existing Ravi take of the exact line
    first; if none, generate Ravi voice only (after row 8 ruling).
    PASS only per stage-2250 criteria (shared, audibly Ravi, zero
    non-Ravi, verbatim line, timings measured on the Ravi clip);
    Ravi voice-audits. Any clone use = hard FAIL.

## Objectively incorrect thing found + corrected (1)
Context frontmatter `gaps_open: 13` contradicts its own recount
`gaps_open (10):` (stage-2300 row 1). Corrected by exact edit for shared
context: old `gaps_open: 13` -> new `gaps_open: 10` (audio row 11 counted
separately as plan-ready gap). Correction is specified here, not yet
applied/shared/reviewed, so gaps_closed stays 0.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0. Reviewer: Ravi (not owner).
