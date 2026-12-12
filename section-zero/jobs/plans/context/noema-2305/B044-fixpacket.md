---
beat: B044
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B044-FIXPACKET
updated: "2026-12-11 23:05 EST"
---

# B044 fix packet (ZERO GitHub/Drive calls; no self-review; Ravi reviewer)

Sources: stage-2300/B044-gapclosure.md; stage-2250/B044-planready.md +
B044-audio-ravi-clip.md; stage-2255/B044-assets-handoff.md (all resting on
stale local context `updated: "2026-12-11 15:39"` + 21:27 review). Local =
NOT DONE until applied in shared `muse/sz-jobs` `plans/context/B044.md` and
reviewed. This packet closes nothing by itself. Only PLAN-usable clock in
sources: cut range [280.74, 284.02].

## Load-bearing claims (3)
1. All 12 gap rows from stage-2300 get exactly one apply-ready edit,
   measurement step, or ruling question below; none is silently resolved.
2. Rows 4/9/12 are pure text corrections fully supported by sources
   (reopen derived gap, quarantine spec-clock rows, reconcile counts);
   rows 1/2/3/7/11 need measurement or a clip that does not yet exist
   in sources, so no values are invented for them.
3. Audio blocker is exact: only clone `workshop/voice/home.wav` is named;
   Ravi-only use would hard-FAIL, so row 11 quarantines it and specifies
   the Ravi clip to locate/commission.

## Fix per gap row
1. **film_range unmeasured — MEASURE.** After Ravi integrates the built
   beat, record `film_range: [<t_start>, <t_end>] (measured in player,
   <date>)` in shared context, replacing `- **gaps[0]**: film_range:
   unmeasured — beat not built`. No value supplied: unbuilt, any number
   now would be invented. Owner: Ravi integrator; Noema records.
2. **clock.film_t0 unmeasured — MEASURE.** Same session as row 1:
   `clock.film_t0: <t_start from row 1>`, from the player measurement,
   not derived from cut range [280.74, 284.02]. Owner: Ravi integrator.
3. **C pass owed — MEASURE (B044-C-CUTFRAME-0.5S).** Cut frames every
   0.5 s across 280.74–284.02; at each frame record: houseboat image
   absent/fading/present, `[ size, history, speed ]` strip on/off,
   cabin light off/glowing/full, houseboat tag present/absent. Write
   the frame table into shared context and correct every EVENTS row to
   observed times, citing bracketing frames for each transition.
   Owner: Noema worker, Ravi reviews.
4. **Cabin-light onset derived, marked CLOSED — EDIT now + MEASURE.**
   Apply-ready edit in shared context:
   old: `- **gaps[4]**: exact cabin-light onset second in cut not
   measured — CLOSED (derived, C to verify): cabin glow
   smooth(t,2.37,2.82) in pair/beat41.py:79 anchored to measured cut
   start 280.74 → onset ~283.11, full ~283.56`
   new: `- **gaps[4]**: OPEN — cabin-light onset derived, not measured
   in cut (pair/beat41.py:79 smooth(t,2.37,2.82) anchored to 280.74 →
   predicted onset ~283.11, full ~283.56); close only on row-3 C-pass
   frame measurement.`
   Then row 3 measures actual onset/full; replace predicted values
   with observed frame times.
5. **OPEN-1 transcript vs cut wording — RULING for Ravi.**
   Q: Direction transcript 1:16 "One was designed to be a home. The
   other was built to patrol. Where could we put that difference on our
   three axes?" vs cut/narration[0] "But the houseboat was designed to
   be a home. Where does that show up?" — which is authoritative?
   A) Cut line (narration[0], final_script.json + spec.json beats.44).
   B) Transcript line (narration, audio row 11, and timings all change).
   Recommendation: A — two script sources already carry the cut line;
   confirm in shared context with edit: append to OPEN-1
   `RULED <date> by Ravi: cut wording authoritative` (or B's text if
   ruled B) so PLAN stops re-litigating it.
6. **OPEN-2 pair CRT dissolve — EDIT (must-not-import insert).**
   Insert into shared context PLAN section verbatim:
   `MUST NOT IMPORT: pair CRT dissolve at 4.72–5.44 s. Follow the cut
   (CRT entry only B048; computer step B046–B048). pair/ is asset/
   cabin-light recipe only for B044.`
   No ruling needed unless Ravi countermands; enforcement checked at
   PLAN/build review by reviewer ≠ owner.
7. **OPEN-3 home block on workshop clock — MEASURE + re-anchor edit.**
   Step: from row-3 frames + row-11 clip onset, measure the `home`
   word time on the cut clock [280.74, 284.02]; then edit shared
   context: old anchor `word('home','houseboat') on the WORKSHOP clock`
   -> new `home anchor: <measured cut-clock time> (frame/clip cited);
   workshop-clock value retained below as superseded, not PLAN-usable`.
   Do not convert by an assumed offset — no offset is in sources.
8. **Duplicate houseboat image+tag at 281.5 — RULING for Ravi/Hadi.**
   Q: cut shows houseboat image and 'houseboat' tag both visible at
   281.5, against our no-duplicate-name rule — keep both (match cut)
   or drop the tag while image shows (rule wins)?
   A) Keep both, record named exception. B) Drop tag during image.
   Recommendation: A, consistent with B043 row 6 (same tag question,
   same answer, one exception covering B042–B044) — but rule ownership
   is Ravi/Hadi's. Row 3 frames must confirm co-presence times either way.
9. **Wrong spec-clock rows PLAN-pickable — EDIT (quarantine).**
   Apply-ready edits in shared context, each row prefixed
   `QUARANTINED spec-clock, do not plan from this row: ` —
   `cut_range [277.58, 281.79]`, `clock.cut_t0 277.58`,
   visual[0] @277.6, visual[1] @278.5–280.5 — and insert directly above
   them: `PLAN clock for B044: cut range [280.74, 284.02] only
   (CLOCK.md + reports/CLK-R-B044.md). Rows below are spec-clock,
   3.16 s early at start / 2.23 s early at end.`
   Owner: Noema, Ravi reviews the shared edit.
10. **Live unbuilt, no hand-off — EDIT (hand-off insert).** After rows
    3/9/11 land, insert into shared context with fields filled only
    from those rows: `HANDOFF B044: target collection b041-045;
    assets pair/beat41-assets/houseboat18.png + anchors.json (confirm
    present in shared space, currently maturity: raw); houseboat fade
    vis=smooth(t,.30,1.12), 174px, centred (356,399) — re-anchor t to
    cut clock per row 3; cabin glow <measured onset/full, row 4>;
    Ravi clip <path/duration/onset, row 11>; clock [280.74, 284.02]
    only (row 9); seams B043→B044 and B044→B045; acceptance: play in
    player, cabin/strip sync + Ravi-only voice checked by reviewer
    ≠ owner.` Integration: Ravi; no build before plan_ready flip.
11. **Audio: only clone named — EDIT + locate/commission step.**
    Apply-ready edit in shared context:
    old: `- **assets_available[1]**: workshop/voice/home.wav clone take
    — src: INTAKE_MAP.md L16 — pass: CTX-W-B044 — maturity: raw`
    new: same row + ` — QUARANTINED for Ravi-only, do not build with
    this take` plus new row `- **assets_available[2]**: Ravi-voice
    clip: <path TBD by B044-AUDIO-RAVI-CLIP>; line: "But the houseboat
    was designed to be a home. Where does that show up?"; duration:
    <measured>; onset within [280.74, 284.02]: <measured>`.
    Step: search shared space for existing Ravi take of the exact line
    (after row 5 ruling); if none, commission Ravi voice only, or
    record `no Ravi clip exists` as explicit blocker — never substitute
    the clone. PASS only per stage-2250 criteria (shared, verbatim,
    voice-audited Ravi zero non-Ravi, duration/onset fit range without
    overlapping B043/B045); Ravi voice-audits.
12. **Counts inconsistent — EDIT.** Reconcile in shared context after
    rows 4/9 edits land: recount open gaps from the body (gaps[0–1]
    open, gaps[4] reopened row 4, OPEN-1/2/3, open_questions[1], plus
    audio row 11 as plan-ready gap) and set frontmatter `gaps_open` to
    that recount (replacing `gaps_open: 8`), and `passes_done` to the
    actual pass entries present (W/CLOSE-CODE/H/CODE/DOC = 5,
    replacing `passes_done: 3`) — verifying each entry exists in the
    shared file at edit time, since sources are stale local. Owner:
    Noema, Ravi reviews; do not copy these numbers blind if the shared
    body differs.

## Objectively incorrect thing found + corrected (1)
`gaps[4]` marked `CLOSED (derived, C to verify)` while the same file's
header says cabin-light onset is `derived from pair/beat41.py, not
measured in cut` — derived is not measured, so it cannot be closed.
Corrected by the exact reopening edit in row 4 above; correction is
specified here, not yet applied/shared/reviewed, so gaps_closed stays 0.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0. Reviewer: Ravi (not owner).
