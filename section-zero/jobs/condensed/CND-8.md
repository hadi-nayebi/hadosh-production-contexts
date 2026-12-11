# CND-8: REVIEW (5 jobs) + COMPOSITE stretch builds (5 builds) condensed · 2026-12-11 05:31–07:26 EST · J0214 · live v76 [f7fa285](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/f7fa285)

## A. REVIEW (J0187, J0198, J0200, J0202 obs, J0208)
1. **SHOWN TO HADI (verified + merged):** B083–B086a two languages rough v74 (J0187) · B086b–B087 text calculator rough v75
   (J0198) · player Jump list + stuck sound loading v76 (J0208). B088–B092b PASS 2dbc1b5 (J0200), not integrated yet.
   Live player at 412×915: v73–v75 checked 07:17–07:29 (sound blocked in that browser); found 2 safe-area defects (→ P141)
   and could not see the B036–040 / B082a–d pulses in sampled stills (stills ~9 s apart; not proof either way).
2. **EFFECTIVENESS** (5): effective **5** — J0187 slates→real build, label-over-arrow 3.3 s→0 · J0198 slates→real build,
   tag jump at 613.0 225 px→0 · J0200 labels <27 px 2→0 (chips 25→28, panel 17→27), off-frame 1→0, never-checked params→21
   frames looked at · J0202 open defects found 0→7 (P135–P139 + P104/P105) · J0208 Jump arrows 0/0/0→20/10/0 s, stuck load
   never ready→ready 44.6 s. No effect 0 · faked 0. Rate **5/5 = 100%** (CND-7 100%).
   - **Miss:** J0181/J0204 (B078–082) and J0187 passed with B079 tags cut by the top edge and a B082b label under the
     caption box — no doc had a safe-area rule. Fixed below.
3. **LESSONS → INSTRUCTIONS, edited in place (read back):**
   - `STANDARDS.md` l.92: new **Safe area** rule — EBU R 95 v1.1 graphics-safe 5 % per edge (720p: x 64–1216, y 36–684) +
     labels above the caption band (y ≤ 634).
   - `REVIEW.md` Check D l.58–62: label-vs-shaft (`arrowchk.py`) and safe-area passes now mandatory. Check B l.43–44:
     per-leaf visibility timeline (`J0202 vis.py`) finds never-ending layers + slate blinks in one pass.
   - `REVIEW.md` lessons l.126–135: moved label carried into next stretch's fragment AND generator params; branch behind
     live → re-run generator on a fresh live branch first (J0200), `mergestretch.py`/`wtpull.py` as stopgaps until P134,
     root includes back in story order; slate beat paused at exact start = bare room by design (card fades in), check at
     +0.4 s; test late/background paths both before Play and mid-play (J0208). Expected duration l.6–10 updated.
   - Already in place from authors (kept): J0187 shaft pass + continued-label rule (merged into Check D, duplicate removed).
4. **NEXT-RUN CHECKS:** V082 (B093–094d) and V081 integrate attach safe-area + arrowchk output (TOOK EFFECT if 0 hits or
   fixed) · next phone check samples pulses with ≥2 stills per pulse or a screen recording · next review = one stretch per
   job (no bundled 2-stretch holds).
5. **MEASURED TIME:** REVIEW median **35:46** (9:34–62:36, n=4; CND-7 9:40) — **lagging** vs 8–15 min. Cause by row: J0187
   62:36 + J0198 40:56 = one agent, two stretches, hand merges, one root hold (rows overlap); J0200 30:36 = rendering a
   build's never-checked final frames + 3 fixes. OBSERVE J0202 16:54 (whole film).
6. **NEW JOBS:** none new — P141 (safe-area fix + audit B078–B087, running J0213), P134 (sync/resume tools, running J0212),
   P136 (slate blink) cover the causes.
7. **TASTE ITEMS FOR HADI:** none.

## B. COMPOSITE stretch builds (J0170 B078–082, J0171 B083–086a, J0177/J0185 B086b–087, J0189 B088–092b, J0192/J0205 B093–094d)
1. **SHOWN TO HADI:** B078–082 v72, B083–086a v74, B086b–087 v75 (all rough, replacing slates). B088–092b passed, B093–094d
   in verify (V082).
2. **EFFECTIVENESS** (5): effective **5** — J0170 B078–082 empty→6 beats, 28 labels, 0 audit issues · J0171 B083–086a
   slates→build, audit 433→0 flagged · J0185 label touch 1→0, ghost-letter tag removed · J0189 5 static slates→moving beats,
   audit 0/0 · J0205 overlaps 1→0 (+1 found/fixed), label cap 25–30→30–34 px. Rate **5/5**. Gap: J0189 shipped a final tune
   no one had seen (frame check timed out); VERIFY found 2 labels <27 px.
3. **LESSONS → INSTRUCTIONS, edited in place:** `COMPOSITE.md` new section "Stretch builds" l.51–68 (cue-relative keys +
   params.json, start state read live + fail loudly, carry moved labels, 34 px from first draft, chip after arrow stops,
   sync player files before frames, paused-for-verify only) · `JSON-M.md` step 5 l.37–40 safe-area + shaft pass in the
   audit; lessons l.65 frame = scene time × 30, sequential fades for tag swaps (J0185) · `OBSERVE.md` l.32–35 visibility
   timeline pass (J0202) · `CONDENSED.md` l.22–23 builds filed as JSON-M condense with COMPOSITE; check STANDARDS first.
   Already in place (kept): JSON-M 5b sync player files / chip after move (J0205), batched cold frames (J0189), params
   grid-search (J0171), continue-camera rule (J0177).
4. **NEXT-RUN CHECKS:** P083 (B094e–j, running J0206) reports cap heights ≥34 px and 0 safe-area hits in its audit;
   its EXE says whether the final params were frame-checked.
5. **MEASURED TIME:** build median **24:56** (22:58–46:41, n=5) + 11–12 min frame-check resumes (J0185, J0205) when the
   first render stalled (VM replacement left runner off; cold capture). Target 20–30 min: on target.
6. **NEW JOBS:** none — P121 (time_insert moves spaces keys) and P133 (runner self-start) already queued/running.
7. **TASTE ITEMS FOR HADI:** none.

Ledger: J0170/J0171 were filed as JSON-M; condensed here as builds.
CONDENSE GATE — PASS (STANDARDS l.92; REVIEW.md l.6–10, 43–44, 58–62, 126–135; COMPOSITE.md l.51–68; JSON-M l.37–40, 65; OBSERVE l.32–35)
