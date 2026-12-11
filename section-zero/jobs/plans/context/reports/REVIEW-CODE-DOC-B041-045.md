# REVIEW-CODE-DOC-B041-045 — review of CTX-CODE-B041, CTX-CODE-B043, CTX-CODE-B044, CTX-DOC-B041-045

Reviewer: REVIEW-CODE-DOC-B041-045 · row 2059 · start 14:04:24 EST, end 14:05:3x EST. 4 jobs, 5 claims each, checked against the beat files and the cited code files in ~/workspace/section-zero/assets-intake/ (every file:line cite verified to exist). json_writes=0.

## CTX-CODE-B041 — effective YES (5/5 ok, 0 wrong)
1. 13 arrows from one origin z=2.20977 — OK. flower.py L8 `z=2.20977`, L13 13 names, L27 `a=P(origin)`, L36 arrow loop. B041.md ## PICTURE bullet present.
2. Camera fixed low-angle 3D at t=1, 1280x720 30fps — OK. flower.py L8 `cam=s.camera(1)`; scene.py L14–17 yaw .86·t, dist 8.5+(29.44975−8.5)·(.28t+.72t), pitch 61−56t, focal 1120+2927.93·(.22t+.78t); export L57 1280x720 @30. (Report's "dist 8.5+(29.44975-8.5)*(0.28*t+0.72*t)" is the code's turn/lower form; at t=1 it is 29.44975.)
3. Pair highlight tip rings houseboat 6.2s / cutter 7.35s, radius 4+7·alpha, outline (255,231,151) w3 — OK. pair.py L6 starts, L7 alpha envelope, L10 radius, L11 outline w3. B041.md bullet present.
4. Name plates rounded rect r5, active teal / inactive cream — OK. flower.py L20–25 plate() (r5, active (25,77,76)/(252,247,231), inactive (246,235,210)/(39,59,51), outline (91,95,78)); L17 locations houseboat (371,478), cutter (583,494); L43 leader w2. B041.md bullet present.
5. Houseboat/cutter ~2.20° in 3D, closest pair; speed offsets teaching values — OK. README.md L3 verbatim; vessels.json L72–89 pins houseboat [782.8,571.9], cutter [789,569]. B041.md bullet present.
STATS: new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no authority_read=y. 8 PICTURE bullets in B041.md carry pass CTX-CODE-B041; OPEN-1/OPEN-2 logged.

## CTX-CODE-B043 — effective YES (5/5 ok, 0 wrong)
1. Base picture flower(1068) selected, crossfaded from flower(824) — OK. ending.py L10–11, L119–121 `mix(tail_still,selected,focus)`. B043.md bullet present.
2. Camera static in B043, no warp in endframe() — OK. ending.py L115–135 endframe() applies no camera()/warp; overlays only. B043.md bullet present.
3. Strip plate 49 px, NotoSans 30, cream (238,231,209), x=132 y=562; neutral (58,65,57), highlight rust (149,70,32) — OK. ending.py L36–46 (49 px, fill (238,231,209,246), outline (154,145,118)), L49 coords y=562 x=132; L37–38 colours. B043.md bullet present.
4. Strip fade-in word('cutter','size')−0.46→−0.05, fade-out before 'home' −0.53→−0.05; word highlight tm−0.12→+0.11 rise, fall +0.28→+0.69 — OK. ending.py L52–57, L131–133 `s(t,word('cutter','size')-.46,...)` etc. B043.md bullet present.
5. Ceramic hull/tabletop() only in the B044 home window, not B043 — OK. ending.py L124–128 `if T['home']['start']-.2<t<T['moves']['start']`; beat41.py L78–95 tabletop(). B043.md bullet present.
STATS: new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no authority_read=y. 8 PICTURE bullets in B043.md carry pass CTX-CODE-B043; OPEN age-vs-history + duplicate-beat41 logged.

## CTX-CODE-B044 — effective NO (2/5 ok, 3 wrong)
1. Ceramic houseboat fades in vis=smooth(t,.30,1.12), 174 px wide at (356,399), leader tip→hull — OK. pair/beat41.py L89 `vis=smooth(t,.30,1.12)`, L95–101 center (356,399), length 174. B044.md bullet present.
2. Cabin porthole at (162,59), warm light BGR (75+49·lamp,152+67·lamp,212+38·lamp) — OK. pair/beat41.py L38–47 `warm=np.stack((75+49*lamp,152+67*lamp,212+38*lamp),2)`. B044.md bullet present.
3. Cabin glow smooth(t,2.37,2.82), measured window_light_seconds [2.37,2.82] — OK. pair/beat41.py L89 `glow=smooth(t,2.37,2.82)`; visual41.json L18 window_light_seconds [2.37,2.82]. B044.md bullet present.
4. Reflected green trace pulse .21–.55 rising, .92–1.58 falling, origin→houseboat tip — OK. pair/beat41.py L102–107 `pulse=smooth(t,.21,.55)*(1-smooth(t,.92,1.58))`. B044.md bullet present.
5. Workshop re-uses the hull: "The actual ceramic hull…" — src workshop/ending.py:118-123 — OK as a quote (ending.py L124–128 is the home block; the comment sits at L125, the cite is off by ~5 lines but the file:line exists and the text is verbatim). B044.md bullet present.
— WRONG (file:line cites that do not exist, 3 of the report's further claims, all in the same report): the report says pair/beat41.py is "145 lines" (it is 115 lines — 145 is workshop/ending.py's length) and cites pair/beat41.py:118-123, :126-130 and :113-121. None of those lines exist in pair/beat41.py. The real content sits elsewhere: the tabletop→CRT dissolve is `frame()` at pair/beat41.py L113–115 (`d=smooth(t,4.72,5.44)`), and the computer() zoom `z=2.02+.16·u, 4.52–7.02 s` is at L70–71. The report's OPEN-2 and the B044.md "picture pair dissolve" + "picture camera" bullets (citing :126-130 and :113-121) carry the bad cites. Substance is correct; every cited line number is wrong. Per the review rule (a cited file:line that does not exist = WRONG), these are 3 wrong claims.
STATS: new_items=10 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no authority_read=n. 5 of the 10 PICTURE bullets carry verifiable cites (claims 1–4 + the ending.py quote); the camera/dissolve claims cite non-existent pair/beat41.py lines. Closer needed: re-cite pair/beat41.py L70–71 (computer zoom) and L113–115 (frame dissolve) in B044.md and in the report; do not re-run the whole CODE pass.

## CTX-DOC-B041-045 — effective NO (0/5 ok as beat-file items, 5 claims unverified in files)
1. Walkthrough step 5 covers B041–B045 — claim is true of the walkthrough file, but NO HADI bullet citing it exists in B041.md–B045.md (grep `CTX-DOC-B041-045` = 0 hits in all five; grep `walkthrough`/`13:52` in B042/B045 = 0 hits). The only step-5 quotes in the files are from the CODE jobs (B041/B043/B044). UNVERIFIED in beat files.
2. Doc comment 2026-12-07 03:54 AB-test quote — the comment exists in doc_comments.json (verified: "Needs AB test, we may want to say similar directions gives us a way to show similar things"), but NO bullet carrying it exists in B041.md. UNVERIFIED in beat file.
3. Doc comment 2026-12-07 05:14 "wooden homes" quote — comment exists in doc_comments.json; NO bullet in B042.md (grep "wooden homes" = 0). UNVERIFIED in beat file.
4. Doc comment 2026-12-07 04:36 recall quote — comment exists in doc_comments.json; NO bullet in B043.md (grep "Does not feel like a recall" = 0). UNVERIFIED in beat file.
5. Doc comment 2026-12-07 04:03 grid wave/ripple quote — comment exists in doc_comments.json; NO bullet in B045.md (grep "wave or ripple" = 0). UNVERIFIED in beat file.
The report's "Files changed" line ("B041.md–B045.md — ## HADI additions only") is FALSE: B041/B043/B044 were last modified 19:00 UTC by the CODE jobs; B042/B045 at 17:42 UTC (before this job started 13:59 EST = 18:59 UTC). No DOC edits landed in any of the five files. This is the same failure mode as C-B039/AUD-B037 at 13:35: report claims beat-file edits that never happened.
STATS: new_items=11 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no authority_read=n. All 11 items live only in the report; 0 in beat files. Closer needed: paste the 11 HADI bullets (3+2+2+1+3 per beat) from the DOC report into B041.md–B045.md ## HADI with pass CTX-DOC-B041-045, then re-review. Do not re-run the DOC pass.

## Playbook note
- CODE workers must count the file's lines before citing ranges: pair/beat41.py (115 lines) vs workshop/ending.py (145 lines) were confused in CTX-CODE-B044. Add to CTX.md: verify `wc -l` on every cited file before writing the report.
- DOC workers: a report claiming "## HADI additions" must be checked by grep for the pass id in the beat file before the row flips — the 13:35 rule already says this; it was not followed here.
