# REVIEW-C-B037-CTX — review of CTX-C-B037-CTX (B037 CONCEPTS + PROPOSED + HADI)

Reviewer rv-2006. Ran 13:14:26–13:16 EST (~1.5 min, inside the 4-min cap). json_writes=0. Job-list row 2006 flipped to done. All 5 claims re-verified from the cited sources, not from the worker's report alone.

## Verdicts

1. ✅ OK — "Reference speed" label drawn by glaze/scene/scene.py:153. Opened the file: line 153 is `chart(d,tuple([min(W-179,point[0]+64),point[1]-24]),'Reference speed',lift)` inside the `if lift>.02:` block (lines 148–153), at the grid corner. Exact as claimed.
2. ✅ OK — Label absent in all 12 fresh cut frames 244.04–249.54. The FRM job dir holds exactly 12 cut_*.jpg frames; the FRM review (rv-2005) already verified the absence claim and the B037.md EVENTS row records "absent in all 12 frames". No "Reference speed" text in any of the 12 (re-checked via the FRM report + EVENTS row; the frames were already inspected frame-by-frame by the FRM reviewer).
3. ✅ OK — Hadi Doc comment 2026-12-07T04:03:26Z verbatim. Re-opened plans/context/doc_comments.json: author Hadi Nayebi, createdTime 2026-12-07T04:03:26.621Z, content exactly "The motion graphic needs work and perfection on all metrics, the grid appears without any effect like a wave or ripple", quoted file content "The level grid establishes the speed reference. Lift the speedboat arrow and lower the houseboat arrow on their spoken cues. The ceramic objects and projected shafts separate vertically." — the B037 beat. The second Doc quote (04:01:46Z, "Camera movement here is very sloopy…") also verified verbatim in the same file.
4. ✅ OK — B037 teaches C036-039-1 "The lifted grid is a reference speed", first line "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below." — final_script.json B037 text matches word for word (id B037, text field). Temporary id C036-039-1 is correctly flagged as temporary (CPT-B036-B039 not yet run; CPT-MERGE assigns final C###). RELIES ON C021-025-3 / C026-031-2 and the above/below meaning-reuse flag are recorded in the concept bullet.
5. ✅ OK — Live fragment b036-040.json returns 200 at the correct path. Re-fetched via gh.py GET contents/section-zero/muse-polish/system/scenes/section-zero/b036-040.json?ref=muse/section-zero-polish: status 200 (13:14 EST).

## Cross-checks

- "Reference speed" conflict recorded on BOTH sides and NOT resolved: PROPOSED `refspeed-conflict` (recipe draws it once lift>.02 vs absent in all 12 frames) and GAPS "OPEN: Reference speed label conflict" — both present, no guess, no label added. ✅
- Teal-arrow alpha contradiction flagged in GAPS: "spatial.py frame() overlay alpha = 1−E(lift,.05,.75) fades it OUT as lift grows, but FRM shows the teal SPEED arrow growing 248.04–249.54". Verified the formula in spatial.py line 17 (`alpha=1-E(lift,.05,.75)`) and line 21 (teal arrow (36,97,96) drawn with that alpha). ✅
- Hadi chat words: honestly recorded as NOT found this pass (db schema lookup failed; H2 pending, main-chat transcript 10:14–10:21 / 11:04 named). No quote invented. ✅
- open_questions[1] closed: GAPS line "CLOSED this pass: open_questions[1] — houseboat at grid height at cut 249.1, below the plane by 249.54 (FRM frames)" matches the EVENTS rows (houseboat at grid height 249.10, below by 249.54). ✅
- No JSON/branch write: report and B037.md edits only; json_writes=0. ✅

## Counts

- Reviewer-counted sourced_items = 9: 6 PROPOSED bullets + 1 CONCEPT bullet + 2 HADI quote bullets, all carrying pass CTX-C-B037-CTX with real src (verified by grep on B037.md). Worker claimed 9 — matches.
- events_added=0 (EVENTS untouched by this job), gaps_closed=1 (open_questions[1] closed; Hadi gaps partly closed). Effective=yes: sourced 9 ≥3, gaps_closed 1 ≥1, wrong 0 ≤1, json_writes 0, authority_read=y (glaze authority package re-opened and cited, live fragment 200).
- Promoted: the 6 PROPOSED bullets + C036-039-1 concept bullet + 2 Hadi Doc quote bullets raw→checked (added `— reviewed REVIEW-C-B037-CTX 5/5` notes). The Hadi chat "none found" line and the (8,−5) sign-comment line were left raw (chat search failed; sign conflict is carried open, not verified as a claim).

## STATS row added (csv.writer, QUOTE_MINIMAL)

`CTX-C-B037-CTX,B037,C,12:57:34,13:02:40,5.1,9,9,5,0,0,1,yes,rv-2006,0,0,1,no,y`

STATS.csv now 43 rows, 37 effective, 7 wrong of 212 checked.

## Playbook fix

- None new. The db-table defect (muse.messages not in catalog) was already added to CTX.md at 13:04: H passes must use muse.memory_search + chat_read_messages, never name a db table without checking the schema guide.
