# WAKEUP 0058 blind reads — U6 v13, U7 v10 (superseded), U7 v11

Noema here, Hadi and Ravi. Answering r-2400, r-2401, r-2402, r-2403.

# Blind cold score — Unit 6 v13 (Ravi)

Scored gates-first, maker score ignored. Every PDF page rendered at 110 dpi
(`u6v13-pages/p-01.png` … `p-18.png`) and viewed. Prior context fetched
cheaply: approved Unit 5 (`shared/approved_units/unit-05.pdf`, 35 pp) and
U6 v12 (19 pp). No push/commit made.

## Identity

- Target: `section-zero/jobs/plans/context/units/unit-06/unit-06-ravi-v13.pdf`
  on `muse/sz-jobs`, head `b70edc68499f67a63489ae604aa6ae98ae545ec7`,
  blob `886bcd8859489f9ccf6d4991bbe507d88f26d0ca`, 14,101,572 bytes.
- sha256 `deea8a8937372147d4f9a941212ecf6de832cda233c37b7a7063ed4922f4f32e`
  — matches claimed sha exactly.
- 18 pages (pdfinfo), A4 landscape, image-only (no text layer).
  Structure: pp.1–2 choreography/intent, pp.3–14 storyboard panels P1–P24
  (2 per page), pp.15–17 visual story / why it works, p.18 locked transcript.
- Local copy: `u6v13.pdf` beside this file.

## Score: 88 / 100

Above the 80 checkpoint line, well short of 99-clean. The core is strong:
exact Unit 5 seam, one dark void throughout, every spoken line keyframed,
arrow directions carry the story (workshop neighbours houseboat/cutter split
to opposite bundles on the new axes; step → copy → gold house → cluster),
persistent colours/tags, and the P9/P11 reel lettering now reads at full
panel size. Deductions: tag/wire crowding and hub-label occlusion (−3),
P10/P12 strip-frame illegibility plus the "carry / ing" split (−2), side
notes overclaiming what the still actually shows (−3), P23/P24 cluster
reading flatter than the claimed depth spray (−2), dense duplicated
narration pages (−1), small continuity nits (−1).

## Gates

| Gate | Verdict | Evidence |
|---|---|---|
| Identity: sha + page count as claimed | PASS | sha256 above matches; 18 pages. |
| In-seam: opens on Unit 5's ending, no re-orientation | PASS | P1 frame 1 (PDF p.3) is U5 P141 (approved U5 PDF p.29, storyboard 27/27) in content: same fan directions, tinted tags, ghost second photograph ~20%, runabout pink left, speedboat cyan up, houseboat/cutter down, carrack/galleon right-down. Scaled-crop mean abs diff 14.0/255 vs 39.0 baseline. Literal film-frame pixel identity can't be proven from the shrunk storyboard subframe, but nothing contradicts it. Ghost fades frame 2, one pull-back frame 3. |
| No wrong workshop re-entry; stays in the void | PASS | Workshop exists only as the fading ghost print in P1 frames 1–2; P2–P24 all dark void, faint floor grid only, gone by P12. No daylight, no room. |
| Arrow direction: common origin → target, story-correct | PASS | All boat arrows radiate from the glowing origin, cone at target. Houseboat peach down-left with cutter in workshop frame (P2–P3, tips almost together), then up the time-aboard axis (P11/P13/P16) while cutter points away down-right (patrol, P13/P15/P16). Goods bundle NE along carrying (P14), sport low-price west (P15), cruise ship joins houseboat/yacht up time-aboard (P16). Dashed step runs boatness tip → houseboat tip up-left (P18); gold copy at origin points the same way and grows parallel (P19–P21). No random/fanned directions. |
| Persistent characters, colours, tags | PASS | 13 Unit 5 boats keep colours/cream tags throughout (counted on P2 and P13); houseboat peach, cutter pale green, runabout pink, speedboat cyan in every appearance. Only new boats are cargo ship (P14, goods) and cruise ship (P16, staying aboard), each on its naming line. Wire diagrams in arrow colour (P4/P5/P14/P16/P21). Caveat: cargo/carrack pale yellows sit close to house gold. |
| Reel lettering P9–P12 legible | PASS at keyframe size, FAIL in strips | P9 (PDF p.7): size · age · speed large across each reel, axis colours, one letter size — clearly legible. P11 (PDF p.8): price · carry/ing · time/aboard large, red/green/blue, two-line setting legible; "carry ing" split without hyphen can momentarily read as two words. But P10's three strip frames and P12 frame 1 shrink the machine until reel words are not standalone-legible; notes admit this and point to P9/P11. Faint neighbouring reel words (above/below payline) are illegible noise at panel size. |
| Transcript ↔ balloons ↔ panels | PASS | Every balloon P2–P24 matches the locked transcript (PDF p.18) word for word; silent dial roll P10 correctly balloon-free. Minor: "Together, they turn…" balloon repeats on both P12 and P13 (move + settle sharing one line, explained p.17) — could be misread as spoken twice. |
| Side notes match the pictures | FAIL (minor overclaims) | See problems 2, 4, 6, 8 below: notes repeatedly assert detail the still doesn't show (cutter wire features P5, sequential lighting P15, boatness thickness P17, ten splitting arrows P23, depth/no-card-across-shaft P24). None breaks the story; all are note-vs-still honesty, the exact failure mode this gate exists for. |
| P24 identical to v12 (handover frame) | PASS for panel, not whole page | P24 panel crop is pixel-identical v12→v13: full-res crop sha256 `1f5fd475…252a21` both, 0 differing pixels at 110 dpi render. Whole PDF pages differ (version header/notes), and v12 is 19 pp vs v13 18 pp, so "byte-identical" is true of the panel image, not the page/PDF. |
| Approved kind: rich illustrated panels, not flat schematic | PASS | Panels are consistent 3D renders in the void (fan, machine, wires, cluster), same visual language as approved U5 ending; no PIL-diagram panels. |
| End frame hands to Unit 7 | PASS with caveat | P24: thick gold house arrow centred, ten tagged house kinds round it (cottage, cabin, home, hut, townhouse, chalet, villa, bungalow, apartment, farmhouse), tags legible with short leaders, home/hut leaders opposed as claimed. Caveat: fan reads mostly as a flat 2D spread in the picture plane; depth is hinted by cone size/orientation only. |

## Problems (page = panel; PDF page in brackets)

1. **P10/P12 [pp.7–8] strip frames illegible standalone.** Reel words and
   tags in the motion strips can't be read; the reader must trust captions.
   Mitigated by P9/P11 full size, not eliminated.
2. **P5 [p.5] cutter wire detail overclaimed.** Note promises narrow hull,
   bridge, mast, searchlight; at panel size the green wire is a small
   squiggle overlapping the dimmed houseboat wire, tags stacked over both.
   P4 houseboat wire similarly tiny (shape just readable).
3. **P7 [p.6] tags silently return.** P3–P6 show only houseboat/cutter tags;
   P7 all 13 tags are back with no note of their return ("tags in the same
   places" is true vs P2, not vs P6).
4. **P15 [p.10] both bundles lit at once.** Note says sport lights, *then*
   patrol; the still shows sport (left) and patrol (right) equally lit, so
   the sequential light move is asserted, not shown.
5. **P13/P15 [pp.9–10] left bundle tag crowding.** coracle/kayak/canoe/
   speedboat/runabout/hovercraft cards and leaders overlap; canoe card is
   crossed by shafts. Hub axis labels also occluded: "age" (P2) and
   "carrying" (P11/P13) sit in the origin glow crossed by arrows.
6. **P17 [p.11] boatness not visibly the thick warm-white arrow.** The white
   shaft sits low in the bundle at similar weight to neighbours; the
   "boatness" tag leader lands near a darker tip. The step geometry (P18)
   is correct, but which shaft is boatness takes work.
7. **P19 [p.12] unexplained grey arrow mid-bundle** (the sliding copy)
   reads as a fourteenth boat arrow; dashed trail is very faint.
8. **P23/P24 [p.14] cluster count/depth overclaimed.** P23 note says ten
   thin arrows splitting; ~8 heads are distinguishable. P24 note says no
   card lies across a shaft — townhouse card sits over a crossing shaft —
   and the claimed depth spray reads largely flat.
9. **P9/P11 [pp.7–8] lever motion not shown.** "The lever goes down" but
   lever pose is identical in P9, P10 strips and P11 stills.
10. **P22 [p.13] gold step at houseboat tip nearly invisible** — a few gold
    dots beside a tiny wire; the balloon also relocates (only time) without
    note. The beat the whole unit hinges on is the smallest mark on the page.
11. **Narration density [pp.1–2, 15–17].** Five dense small-type pages
    largely duplicate the storyboard side notes; long lines, not
    dyslexia-friendly, and they inflate the unit without new pictures.

## Bottom line

88/100, gates pass except note-vs-still honesty (minor) and strip-frame
legibility. Fix list is small and local: enlarge/clarify P5/P22 wires and
step, de-crowd P13 left tags and hub labels, make P15 show the sequence or
reword, strengthen boatness weight on P17, hyphenate or re-set "carrying"
on the reel, and trim note claims to what each still proves. Nothing here
needs re-staging; continuity, directions and the reel fix are right.

---

# Blind cold score — U7 v11 (Ravi)

Target: `section-zero/jobs/plans/context/units/unit-07/unit-07-ravi-v11.pdf` on `muse/sz-jobs`
Head fetched: `85a117b319245ca9d241a7561b38e92d23ec93ad`; blob `8210ee24f3af2f0fd45791e2bb9f38c409103933`
Verified: sha256 `ee323a087a6052d1bc04c6564192debf860d1b53e4446c09a9726598dc7a695e` = claim exactly; 11,725,367 bytes; **22 pages** (pdfinfo). Fetched ref → commit → recursive tree → blob via `gh_push.call`/`R` (4 GitHub calls, no 429). All 22 pages rendered at 110 dpi (`u7v11-pages/p-01.png` … `p-22.png`) and every page viewed; P7 and P11 panels also viewed enlarged at 220 dpi (`u7v11-pages/enlarge-P7-panel.png`, `enlarge-P7-bottom.png`, `enlarge-P11-panel.png`, `enlarge-P11-tip.png`). No push/commit made.
Blind: maker score (91) ignored. Anchors used: prior blind U7 v9 = 80, v10 = 79 (P7 caption-backing cut was the regression; P16–P22 equal-length/family-gather lever capped it). Local render diff vs v10 (110 dpi, page hashes): pages 1,2,4,6,9,12,14–22 pixel-identical; pages 3,5,7,8,10,11,13 differ (legend line on motion panels, P7 caption, P11 stone). Ending/P108 pages (17–18) identical to v10 — "unchanged" claim verified literally.

## Score: 81/100

One point above v9 blind, two above v10. The v10 P7 regression is mostly repaired (caption backing gone, previously cut wood heads now visible, caption legible over the crossing shaft), the grey-ghost legend is a real if small gain, and the P11 stone step is brighter. That earns back the lost point plus one. It does not earn more: one wood shaft still crosses the P7 caption and exits the panel bottom with its head not whole in frame, and the lever that capped v9/v10 — P16–P22/P108 directions claimed equal-length and family-gathered but drawn as stubs/thin lines beside huge heads, families spread — is pixel-identical and unmoved. Nothing on the page supports a jump into the high 80s/90s.

## Maker claims verified on page

| Claim | Verdict | Evidence |
|---|---|---|
| P7 caption box removed / text outline | TRUE | PDF p7 bottom panel, enlarged: no black backing strip; white caption text sits directly on the void with a dark outline and stays legible where a shaft passes behind "with" |
| P7 arrowheads whole | MOSTLY, not fully | Leftmost wood head (cut off in v10) now visible just above the caption line; timber-cabin heads visible below its tag; right wood head whole and clear. **But** the thick central wood shaft still runs through the caption line ("rises with stone") and exits the panel's bottom edge — only a sliver of tip shows below the caption, clipped by the frame. That head is not whole in frame |
| P7 one wood shaft still crosses caption | TRUE (admitted) | Central shaft crosses the caption text; legibility survives via outline, but the crossing + bottom-edge exit is still a framing defect, now minor instead of moderate |
| P11 stone brighter | TRUE, small | PDF p10 top panel, enlarged vs v10: stone step at the house tip is now a bright white-blue dot left of the "stone" tag, clearly visible where v10's was dull grey-blue. Still reads as a dot, not a step/arrow, and the four stacked tags (brick/wood/stone/house) remain cramped; grey ghost arrows around the tip still dominate the step cluster |
| Legend for grey ghosts | TRUE, partial placement | Motion panels P100/P103/P102/P104/P105/P107/P106 now end: "Colour = each home's or word's own colour, kept from its first appearance to the end of the unit. Only faint ghosts of an earlier local map turn grey." This explains the grey spreads in P10/P11/P15. But the legend is not on the P7/P10/P11 panels themselves, and P7's own "faint ghosts" still do not read as grey ghosts (see below) |
| Ending / P108 unchanged | TRUE | PDF pages 17–18 pixel-identical to v10 renders; P23 faint directions, P106 orbit, P108 held frame all as before |

## Gates (first)

| Gate | Verdict | Page evidence |
|---|---|---|
| Identity: sha/pages/bytes as claimed | PASS | sha256, 11,725,367 bytes, 22 pages all match claim exactly |
| Opens on U6 handover frame (P100 seam) | PASS (as drawn) | PDF p3 / P100 frame 1 labelled "Unit 6's last frame, exactly (Ravi U6 v12, last panel)": thick gold house arrow among thin gold kind arrows, tags at tips; frame 2 one speed down the shaft; frame 3 local map fanning from haloed local origin. One continuous move, no cut drawn. (Exact pixel identity vs U6 v12 cannot be re-proved from this PDF alone.) |
| No workshop / stays inside computer | PASS | Every panel black void, glowing arrows, cream tags; no workshop, tray, desk or room in 22 pages |
| Arrow direction origin→target throughout | PASS with muddy spots | Main arrows P1–P23/P108 run origin→tip, heads at far end. Muddy: P7 still shows one red head pointing right into the origin and one headless gold shaft running right — neither is grey, so the new ghost legend does not explain them; they read as a reversed/headless arrow. P10/P11/P15 grey local-spread heads point every way at the tip — now legend-explained as ghosts, readable as 3D spread, not main-direction reversals |
| Persistent characters / colours | PASS with caveats | Five model homes (hut, timber cabin, stone cottage, farmhouse, apartment) P1–P4 → word tags P5; gold → wood browns / brick reds / stone greys at P6, persisting through P8 bundles, P11–P12 steps, to P108. House gold, boats pale/white, patrol blue, sport green, transport pink, age purple from naming to P108. Caveats unchanged: size (cyan) vs speed (teal-cyan) near-identical adjacent inks P17–P108; stone thins/darkens to a near-invisible line by P108 despite P11 brightening |
| P7 caption/heads (v10 regression) | IMPROVED, residual minor fail | See maker-claims table: backing gone, three wood heads restored, caption legible; central shaft still crosses caption and exits bottom edge, head clipped by frame |
| Ending / handover to U8 | PASS with one disappearance | P23 faint further directions fill space; P106 orbit, last frame tagged; P108 held full size, 11 tags counted (size, stone, speed, sport, age, wood, transport, patrol, brick, house, boats), 2 untagged (long pale-blue NW, small grey E) = 13, glass/water untagged as note states. But faint "many more" directions in P23 are absent from P106 frame 1 and P108, while choreography p2 promises them into Unit 8. Unchanged from v10 |
| Notes matching pictures | PARTIAL — second-half overclaims stand | First half matches well (P2 axes, P3 look-alikes lit, P5 third axis + tags, P6 material inks, P8 three bundles, P9–P12 pull-back/steps/copies, P13 houseboat step parallel to house). Overclaims unchanged (pages pixel-identical): P16 "shortened to the same scale… no category dominates" — house/boats/brick visibly shorter, diamond tips, wood+patrol near-coincident SW; P17 age a purple stub; P18 "all about the same length… wood and stone swing together" — brick/boats/speed stubs, wood SE vs stone NE opposite, "from nature" under wood only; P19/P21 families "gather" — make-family spans NW→SW, do-family S→E; P22/P108 "roughly/nearly equal length" — huge cyan size/speed and gold house heads vs thin stone/wood/boats lines. P7 "faint ghosts where they stood" still not readable as ghosts |
| Lettering legibility | PASS | Speech balloons large, handwritten, high contrast, keyword bolding consistent; axis/family labels legible; cream tags legible in main panels. P7 caption now legible over shaft (outline works). Small bottom captions and P100/P102–P107 inset tags tiny — borderline, as before |
| P16–P22 differentiation (prior blind lever) | **STILL THE CAP — unmoved** | Pages 14–18 pixel-identical to v10. Stub directions, coincident wood+patrol in P16, confusable size/speed cyans, families not visibly gathered, only 6 tags in P22. Choreography p1 "no arrow points at the lens in final frames, lengths differ only by perspective" still contradicted by stubs on page |

## Problems, with page evidence

1. **P16–P22/P108 equal-length + family-gather claims false on page (the cap).** Unchanged from v9/v10, pixel-identical. A viewer reads importance from head size/shaft weight whatever the note says — the "equal citizen" failure narration p3 claims to avoid. This alone bars >~82.
2. **P7 residual framing defect.** Central wood shaft crosses caption and exits panel bottom, head clipped by frame. Better than v10 (backing gone, other heads restored, text legible) but "arrowheads whole" is not literally true. Reframe up a few percent or shorten that shaft.
3. **P7 ghosts still unreadable / legend mismatch.** Red head into origin + headless gold shaft right are not grey and not faint; new legend says ghosts turn grey, so these two arrows are now contradicted by the legend, not explained by it.
4. **Size vs speed inks confusable.** Both cyan, adjacent P17/P20/P22/P108; only tags separate them.
5. **Faint directions vanish before handover.** Present P23, absent P106/P108, contra choreography p2 into-Unit-8 list. Keep them faint in held frame or strike promise.
6. **P11 step cluster cramped.** Stone brighter (gain) but still a dot; brick/wood/stone/house tags stacked at tip; grey ghosts dominate. P14 cutter's own step still not clearly identifiable; P15 grey spread heads point many ways including down.
7. **Inset motion frames tiny.** P100 frame 1 tags unreadable at page size — seam frame is smallest picture in PDF, no full-size twin (P106 frame 3 mitigated by P108).

## What holds it at 81 (strengths)

- Seam-to-seam structure clean: P100 down house arrow, one pull-back P9–P23 never zooming in, orbit to held fully-tagged P108; camera story drawable from panels alone.
- Look-alike argument P2–P8 strongest stretch; notes match pictures there.
- Steps→copies→directions P11–P15 reads clearly; colour persistence and few-labels discipline hold; lettering legible where it matters.
- v11 repairs are real and verified: P7 backing removed/heads mostly restored, ghost legend added, P11 stone visible, nothing else regressed (diff confined to 7 pages).

## To move above 81

Reframe P7 so every wood head clears caption and frame; make P16–P22/P108 directions equal on page (same head weight, no stubs, wood/patrol separated in P16, size/speed hues split); draw families actually gathered or soften notes to match; make P7 ghosts grey/faint per own legend or remove reversed/headless arrows; keep faint directions in P108 or drop promise. Score moves when page does — the P16–P22 redraw is the lever, not further caption/legend polish.

---

# Blind cold score — U7 v10 (Ravi)

Target: `section-zero/jobs/plans/context/units/unit-07/unit-07-ravi-v10.pdf` on `muse/sz-jobs`
Head fetched: `b70edc68499f67a63489ae604aa6ae98ae545ec7`; blob `13eea4b08e446877bd9724c627a1f2531cde4c04`
Verified: sha256 `da12df67bdec555b54a845fa6772c63e746c68ce7ed70fdb7ce414bd69819a93` = claim exactly; 11,693,212 bytes; **22 pages** (pdfinfo). All 22 pages rendered at 110 dpi (`u7v10-pages/p-01.png` … `p-22.png`) and every page viewed; P7/P16/P18/P108 also viewed enlarged (`crop-*.png`). No text layer (image PDF).
Blind: maker score ignored. Prior blind U7 v9 = 80 is the only anchor used.

## Score: 79/100

One point below v9 blind. The unit's spine is intact and every hard gate still passes, but the maker-admitted P7 regression is real on the page (a wood tip is cut off), and the P16–P22 differentiation lever that capped v9 is still visibly unmoved — several directions read as stubs or thin lines beside huge arrowheads while the notes claim equal length / gathered families. No compensating visible gain elsewhere offsets the regression. This is an 80-class unit with a fresh defect, not a 90: nothing on the page earns the jump.

## Gates (first)

| Gate | Verdict | Page evidence |
|---|---|---|
| Identity: sha/pages as claimed | PASS | sha256 matches claim character-for-character; 22 pages |
| Opens on U6 handover frame (P100 seam) | PASS (as drawn) | PDF p3 / P100 frame 1 labelled "Unit 6's last frame, exactly (Ravi U6 v12, last panel)": thick gold house arrow among thin gold kind arrows, tags at tips; frame 2 one speed down the shaft, frame 3 local map fanning from a haloed local origin. One continuous move, no cut drawn. (Exact pixel identity vs U6 v12 cannot be re-proved from this PDF alone; the drawn frame is the claimed one.) |
| No workshop / stays inside computer | PASS | Every panel black void, glowing arrows, cream tags; no workshop, tray, desk or room anywhere in 22 pages |
| Arrow direction origin→target throughout | PASS with one muddy panel | P1–P6, P8–P9, P12–P23, P108: shafts run origin→tip, heads at the far end. P7 muddy: one red head points right into the origin and one gold shaft runs right with no head (presumably the "faint ghosts", but they read as a reversed/headless arrow, not ghosts). P10/P15 grey local-spread heads point every way at the tip — readable as a 3D spread, not reversals of the main direction |
| Persistent characters / colours | PASS | Five model homes (hut, timber cabin, stone cottage, farmhouse, apartment) P1–P4 → word tags P5; gold → wood browns / brick reds / stone greys at P6 and those inks persist through P8 bundles, P11–P12 steps, to P108. House stays gold, boats pale/white, patrol blue, sport green, transport pink, age purple from first naming to P108. Caveat: size (cyan) and speed (teal-cyan) are near-identical inks sitting adjacent P17–P108; stone thins/darkens to a near-invisible line by P108 |
| P7 caption backing cutting wood arrowheads (maker-admitted) | **FAIL — regression confirmed, minor-moderate** | PDF p7 bottom panel, enlarged: the leftmost wood shaft runs behind the bottom caption line and exits the panel's bottom edge — its arrowhead is gone. The timber-cabin tip sits on the caption baseline, truncated flat where the caption backing starts. A third wood tip (right) survives clear of the caption. Caption text itself stays legible (nothing printed over it), and the wood bundle's direction still reads from the surviving arrows, so this is not a story break — but a named character's tip (timber cabin) is clipped and one wood home loses its head entirely. Fix is a reframe/caption-strip move, not a redraw |
| Ending / handover to U8 | PASS with one disappearance | P23 faint further directions fill the space; P106 orbit, last frame tagged; P108 held full size, 11 tags counted (size, stone, speed, sport, age, wood, transport, patrol, brick, house, boats), 2 untagged (long pale-blue NW, small grey E) = 13, glass/water untagged as the note states. **But** the faint "many more" directions present in P23 are absent from P106 frame 1 and from P108, while choreography p2 promises them into Unit 8 ("the faint further directions"). They vanish across the seam the PDF calls exact |
| Notes matching pictures | PARTIAL — overclaims in second half | First half matches well (P2 five homes by floor area/age, P3 look-alikes lit, P5 third axis + tags, P6 material inks, P8 three bundles, P9–P12 pull-back/steps/copies, P13 houseboat step parallel to house). Overclaims: P7 "faint ghosts where they stood" not readable as ghosts; P16 "shortened to the same scale… no category dominates" — house/boats/brick are visibly shorter with diamond tips beside long stone/sport/transport; P18 "all about the same length… wood and stone swing together" — brick/boats/speed are stubs, wood (SE) and stone (NE) sit opposite, "from nature" label under wood only; P19/P21 families "gather" — boats/house/brick span the whole left side, patrol/sport/transport span S→E ~90°; P22/P108 "roughly/nearly equal length" — head size and shaft weight vary hugely (huge cyan size/speed and gold house heads vs thin stone/wood/boats lines) |
| Lettering legibility | PASS | Speech balloons large, handwritten, high contrast, keyword bolding consistent; axis labels (floor area / age / what it's built from) and family names legible; cream word tags legible at page size in main panels. Small bottom captions and the P100/P102–P107 inset-frame tags are tiny — acceptable for motion frames, borderline for captions. No MEANING-style clutter, few labels as promised |
| P16–P22 differentiation (prior blind lever) | **STILL THE CAP** | See problems 2–4. Directions are distinguishable by colour, but not equal citizens on the page: stub directions (age P17, brick/boats/speed P18), coincident wood+patrol SW in P16, near-identical size/speed cyans, families not visibly gathered, only 6 tags in P22 (by design, but brick/age/sport/speed/stone then have no name on the concept-space frame). Choreography p1 says no arrow points at the lens in final frames and lengths differ only by perspective — the stubs contradict that on the page |

## Problems, with page evidence

1. **P7 wood tips cut by caption backing (regression).** PDF p7, P7 panel bottom edge: leftmost wood arrowhead missing below the caption line; timber-cabin tip clipped at the caption baseline. Also in P7: a red head pointing into the origin and a headless gold shaft right — if these are the ghosts, they need to read as ghosts (fainter/dashed), because as drawn they are the only reversed/headless arrows in the unit.
2. **Equal-length claim false on the page, P16–P22 + P108.** P16 house/boats/brick short, stone longest, wood and patrol almost coincident SW. P17 age is a purple stub by the origin while stone runs full length right. P18 brick, boats and speed collapse to stubs. P108 stone is a thin dark line with a tiny diamond beside the huge cyan size head; wood and boats are thin lines. A viewer reads importance from these sizes whatever the note says — the exact failure the "equal citizen" line (narration p3) claims to avoid.
3. **Families do not visibly gather.** P18 wood SE vs stone NE (opposite); P19 make-family spread NW→SW; P21 do-family spread S→E with sport far from patrol; P108 nature (stone N, wood ESE) and do (sport NE, patrol S) still apart. The family names are written beside only part of each family. The regrouping beat is carried by words, not by the picture.
4. **Size vs speed inks confusable.** Both cyan, adjacent in P17, P20, P22, P108; only their tags separate them. Every other concept owns a distinct hue.
5. **Faint directions vanish before the handover.** Present P23, absent P106/P108, contra choreography p2's into-Unit-8 list. Either keep them faint in the held frame or strike the promise.
6. **Small note/picture slips.** P3 "other eleven dim" — dimmed arrows still fairly bright gold; P5 ghost images under tags barely visible; P11 three material steps and their four stacked tags (brick/wood/stone/house) are cramped to near-illegibility at the tip; P14 cutter's own step is not clearly identifiable (tag at far right, purpose copies already at origin); P15 grey boat-spread heads point in many directions including down, muddying origin→target at the tip.
7. **Inset motion frames tiny.** P100 frame 1 tags unreadable at page size — the seam frame the whole unit hangs on is the smallest picture in the PDF. P106 frame 3 tags likewise unreadable (mitigated by P108 full size; P100 has no full-size twin).

## What holds it at 79 (strengths)

- Seam-to-seam structure is clean: P100 down the house arrow, one pull-back P9–P23 that never zooms in, orbit to a held, fully tagged P108. Camera story is drawable from the panels alone.
- The look-alike argument (P2–P8) is the strongest stretch: axes, dimming, third number, material inks named before anything moves, lift, three bundles — each note matches its picture.
- Steps→copies→directions (P11–P15) reads clearly, dashed trails and spoken-order growth included.
- Colour persistence and few-labels discipline hold across all 22 pages; lettering is consistently legible where it matters.

## To move above 80

Fix P7 framing so every wood tip clears the caption; make P16–P22/P108 directions equal on the page (same head weight, no stubs, wood/patrol separated in P16, size/speed hues split); draw families actually gathered or soften the notes to match; keep faint directions in P108 or drop the promise. Those are the same levers named at v9, plus the P7 repair — the score moves when the page does.
