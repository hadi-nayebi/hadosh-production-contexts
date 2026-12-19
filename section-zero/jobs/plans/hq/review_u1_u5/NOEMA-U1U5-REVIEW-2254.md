# Noema U1–U5 review — independent cross-check supplement (2026-12-18 22:54 EST)

RECONCILIATION (read first): parallel wakes already landed review units 1-7
(n-3040..n-3046, latest NOEMA-U1U5-REVIEW-2253.md): verified 9 (7 viewer +
2 gate), rejected 35, open O1/O-AC1/O-AC2. This supplement is an independent
three-slice cross-check (compartments/transcript, staging/live film, approved
PDFs) run without those results. It does NOT replace their counts. Overlap
confirmed independently: B046 pulse early, B032 missing lead, unit-04
compartment absent (sz-jobs copy; staging compartments unit-01..05 all
present per unit-5 file — the absence is branch/copy-specific). Demoted by
their consumer trace: F01/F07 below (no consumer reads video.json/
compartments-3; player loads muse-scene/2) — kept as records candidates,
not viewer flags. Remaining F02/F04/F05/F06/F08/F09/F10/F11/F12 are new
candidates for the main review stream to 5-pass against consumer traces
before promotion; counts stay verified 9 / rejected 35 until then.

Assignment: Hadi 2026-12-18 21:37 EST via Ravi r-2351/r-2352. No fixes applied.
Candidates examined: 33 (JSON compartments 13, staging/live film 7, approved PDFs 13).
Verified flags: **12**. Rejected/pending: 21 (listed at end). Never padded:
every flag below survived the five passes (reproduce / source / intent /
hostile fake-check / impact+atomic fix), logged per flag.

## Sources and playability limit (read first)

- Approved PDFs: public editions `plans/shared/approved_units/unit-01..05.pdf`
  re-verified fresh on `muse/sz-jobs` (oids 6a4d0e6c / acb52bb8 / 60212239 /
  d48f5def / 312ff402; local SHA-256 match MANIFEST; 7/10/11/16/35 pp).
  Hash-matching originals exist at `plans/context/units/unit-01/unit-01-APPROVED-v9.pdf`
  and `plans/context/units/unit-0N-APPROVED-v*.pdf` (U2–U5). Public editions are
  image-only (no text layer) and stripped of beat ids/timings (U4/U5), so
  panel evidence below is page-cited from renders/OCR, cross-checked visually.
- Locked transcript: `plans/shared/TRANSCRIPT_LOCKED_ALL.md` oid 638014bb.
- JSON compartments/visual: `plans/context/compartments/unit-0N.json`,
  `plans/context/visual/unit-0N.visual.json` at sz-jobs head 19375a30.
- Staging `muse/sz-next` a4cdc6bc (2026-12-18T05:42Z); live
  `muse/section-zero-polish` cac05d6c (2026-12-14). Labelled per flag.
- **Playability gap, named honestly:** this VM has no polish/staging/render
  trees locally, so nothing was played or rendered here. Static checks prove
  file/include/asset existence and JSON-vs-source consistency only; runtime
  include/variant resolution, audio fit, and rendered frames are NOT proven.
  Flags that need playback to confirm say so.

## Verified flags

### F01 — Obvious entry point plays an old, short, pre-lock film [staging+live, major]
Evidence: `section-zero/video.json` units = only `direction.json`;
`section-zero/index.html` fetches exactly that. `direction.json` duration
127.567 s, 38 cues, covers U1 + U2-through-B020, ends "What would be the next
natural step?" — no B021–B056. Narration pre-lock: cue0 "How can a computer
turn words into numbers…" vs locked B001 "Have you ever wondered how a
language model turns words into numbers without losing their meaning?";
B007 "the Transformer that researchers at Google built" vs locked "the
language model…"; extra un-locked lines (16.536–19.394 etc.). Identical
oids on live.
5-pass: (1) reproduced from fetched files, values above; (2) source = locked
transcript B001/B007 + approved U1; (3) not 20% freedom — wording is locked,
and a second divergent film is not a declared A/B; (4) hostile: maybe
direction.json is a deliberate opening-only cut — but it is the only unit the
entry manifest names, with no label saying so; (5) visible to any viewer who
opens it. Fix: point `section-zero/video.json` at the current scene/player
(or label direction.json legacy in the manifest), verify entry plays B001
locked line.

### F02 — U5 is a playable skeleton, not finished picture; B035.1/B036–B038 declare no visual layers [staging, major]
Evidence: stretch scene files B049–B053 `maturity:"skeleton"` with
`skel-cap-b0xx` "skeleton caption card on black (placeholder)" layers;
B052.1/B053.1/B054/B055/B056 layers exist but no `built` record; B056 still
carries a skel-cap. B035.1 `visual.layers:[]` ("picture = hold"), B036/B037/
B038 `visual.layers:[]`. Contrast B040–B045 `built`, 2–12 layers.
5-pass: (1) maturity/layer fields read directly; (2) source = approved U5
53 panels + choreography pp1–2 (12 camera moves, lit-tube arrows, tags);
(3) skeleton is declared, so this is not a hidden defect — flag is that
"B001–B056 implemented" overstates U5 finish vs U1–U3; (4) hostile: picture
may come from spaces/nodes not per-beat layers (true for B036) — B049–B053
placeholder cards are explicit regardless; (5) blocks U5 approval parity.
Fix: none applied; smallest step is a maturity table in the scene readme so
no report claims U5 built, then build B049–B056 to U5 target panels.

### F03 — `compartments/unit-04.json` does not exist; U4 anchors unresolved [sz-jobs JSON, major]
Evidence: GraphQL object null at head 19375a30 (verified, not a fetch error);
`visual/unit-04.visual.json` exists (B037–B048). No U4 audio takes/words/
transcript fields anywhere in compartments. All 7 vis4 pulse anchors
unresolved in any compartment: B038.w01, B040.w03, B042.w03, B043.w07,
B045.w13, B046.w11, B048.w01.
5-pass: (1) null re-checked in the same batched call that returned U1/U2/U3/U5;
(2) source = transcript U4 B036s2+B037–B048, approved U4 16 pp; (3) not
placeholder-marked anywhere; (4) hostile: U4 data may live only in scene
stretch files — true for film, but the compartment layer is then incomplete
for exactly one unit and its own visual file points into the void;
(5) blocks any compartment-driven U4 render/check. Fix: mint unit-04.json
from the same producer as U3/U5, verify 7 anchors resolve.

### F04 — U4 pulse anchors sit on function words, off their stated cue [sz-jobs visual, visible]
Evidence: B040 snapshot-flash word B040.w03="a", why "flash on picture"
(picture=w04); B042 tip-rings w03="the", why "as name spoken" (houseboat=w04);
B043 w07="our", why "tips glow on close" (close=w11); B045 lift-speed
w13="history.", why "on Lift" (Lift=w14); B046 w11="a", why "on fourth
number" (fourth=w12). Off-by-one pattern; U3 anchors sit on content words.
5-pass: (1) word indices counted from locked lines; (2) source = each layer's
own `why` + locked transcript; (3) `kind:"TARGET"` may mean approximate —
but four of five are exactly one word early, which is a systematic shift,
not approximation; (4) hostile: w-indexing may be 0-based in vis4 only —
then every anchor is still inconsistent with U3 convention; (5) visible:
flash/ring/lift fire on the wrong spoken word. Fix: shift the five anchors
to the cue word, verify against B040–B046 word lists once F03 lands.

### F05 — Pulse timing conflicts between compartment and visual copies, B032/B033 [sz-jobs JSON, visible]
Evidence: B032 canoe-hovercraft-bar pulse comp {at:1.353, word:B032.w05} vs
vis {at:6.54, same word}; B033 spot-pair-hold comp {at:1.132} vs vis {at:5.22}.
B032 comp pulses also ignore lead_s:0.57 (at 0.15/1.353 vs word t0+lead
0.703/1.903; every other U3 pulse ≈ t0+lead ±0.15). B032/B033 are the concat
takes, no words.fit.
5-pass: (1) values recomputed from both files; (2) source = beat word timings
in the same files; (3) no declared variant; (4) hostile: one copy may use a
different time origin — then the schema must say so, and B032 lead arithmetic
fails in its own file either way; (5) visible: bar/pair pulse ~5 s apart
depending which copy renders. Fix: pick the word-anchored value, regenerate
the other copy from it, add a comp==vis pulse check.

### F06 — Compartment and visual files are duplicated truths, already diverged; U5 carry chain broken in visual copy [sz-jobs JSON, visible]
Evidence: comp beat.visual has no per-beat background (vis does); layer ids
`@B0xx`-suffixed in comp vs bare in vis; 202 layers vis `time:[x,"carry"]`
vs comp `{voice_end,off}`; U5 carry_in comp [retro-computer-screen visible,
keepsake-card-13ray hidden] vs vis [kept-photos visible] — comp matches vis4
carry_out exactly, vis5 breaks the chain; U5 comp has 10 ravi-b0xx audio
assets vis5 lacks; U1 palette key word-objects vs words.
5-pass: (1) field-level diff computed; (2) source = carry chain U1→U2→U3→vis4
exact in both copies until U5; (3) no declared divergence; (4) hostile: vis
may be the newer truth — then comp U5 opening state (screen + hidden card)
is wrong instead; either way one copy misstates the U4→U5 handover frame;
(5) visible at the hinge. Fix: declare one file source of truth, generate
the other, gate carry_out==next carry_in.

### F07 — Asset registry empty; layers carry no asset src; legacy assets are PDFs with placeholder sha [sz-jobs JSON, blocks render]
Evidence: `context/assets/registry.json` = `{"entries": []}` (16 B) while
units reference workshop-opening-set, workshop-table, twice-token,
b036-world, computer-void, 10 ravi-b0xx. All 250 comp layers: id/role/time/
entry/exit/why/src only, no asset path; only background.asset resolves.
U1–U3 assets sha256:"unmeasured-legacy-picture", path = approved PDF.
5-pass: (1) registry content + layer key census; (2) source = deliverable
contract (JSON points at assets/, if not in JSON it does not exist);
(3) legacy_picture:true marks U1–U4 known-legacy — flag stands for the
registry being empty even for U5's real assets; (4) hostile: scene stretch
files carry real assets (true, 1883 srcs resolve) — so film renders from
scene layer, compartment layer cannot; (5) blocks compartment-driven build.
Fix: register referenced assets or delete the registry file so no checker
trusts it; add asset src per layer when compartments become render source.

### F08 — Caption source words[] punctuation/case ≠ locked text on 22/47 voiced beats [sz-jobs JSON, visible]
Evidence: lexical tokens identical everywhere; punctuation/case differ on
22 beats. B024 words "What about a yacht, picture one…" vs locked "What
about a yacht? Picture one…"; B036 "you guessed it again, we need…" vs
"You guessed it again. We need…"; B053.1 "three -dimensional"; dropped
quotes around "twice" B015. audio.transcript is byte-exact on all 47.
5-pass: (1) token diff computed per beat; (2) source = locked transcript +
captions word-for-word rule; (3) ASR punctuation is a known artefact, not a
declared variant; (4) hostile: captions may be built from audio.transcript,
not words[] — then no viewer impact, but nothing in the schema says which;
(5) visible if words[] feeds captions. Fix: state caption source in schema;
if words[], overwrite punctuation from locked text keeping timings.

### F09 — Whole-film scene carries stale title and stale unit map [staging, minor→visible in tooling]
Evidence: `section-zero-b001-035.final.json` duration 1202.639 s, includes
stretches to b102-109, title/_readme still "Beats 001-035", "Only B001-B020
have layers". units[] only 8, pre-lock boundaries U04 B034–B048, U05
B049–B072 vs locked U4 B036–B048, U5 B049–B056; beat.unit repeats it
(B034/B035/B035.1="U04", B057–B060="U05").
5-pass: (1) fields read directly; (2) source = locked transcript unit
boundaries + approved README beat ranges; (3) not freedom — unit attribution
is accounting truth; (4) hostile: units[] may be display-only — any tool
grouping by it still mis-attributes U3/U4 and U5/U6 boundaries;
(5) minor for viewers, visible in reports/approvals. Fix: regenerate
units[]/beat.unit from locked boundaries, retitle file/readme.

### F10 — No thinking holds after viewer questions in cues/motion; scene pauses implicit only [staging+live, visible]
Evidence: all 38 cues end−speechEnd ≤0.309 s; B004-equivalent hold 0.303 s,
B020-equivalent 0.270 s; B022/B024 absent (film ended, F01). Scene JSON
timing.pause_after_s exists only B001/B002/B010/B032 — B004/B020/B022/B024
holds implicit in timing.src spans, not named/checkable. FEEL_AND_PACING
floor ~1.5–3 s; TIMING_REFERENCE already notes B035.1 ~0 s too short.
5-pass: (1) holds recomputed from cue fields; (2) source = FEEL_AND_PACING +
approved U2/U3 held frames for questions; (3) pacing is partly 20% freedom,
but a named floor exists and cues are 5x under it; (4) hostile: src span may
include hold in scene version — unverifiable without playback, which is
exactly why the pause must be a named field; (5) visible: answer starts
before viewer can think. Fix: add explicit pause_after_s on question beats,
verify by playing B004/B020/B022/B024/B035.1.

### F11 — U5 camera anchoring templated; "hold" moves change pose, "push" doesn't [sz-jobs JSON, visible]
Evidence: every voiced U5 beat's second camera key anchored {word:B0xx.w03,
off:-0.02} regardless of word (photograph?/gave/boat/share/Keep/side,/two/
tray/arrow/back). B050/B054 move:"hold" with changing poses; B049.1
move:"push" identical poses. Also U3 B036 move:"tilt" single pose, vis4
B048 move:"push" single pose.
5-pass: (1) key census computed; (2) source = approved U5 choreography 12
numbered camera moves tied to specific lines; (3) rhythm anchoring could be
intentional — pose/move contradictions cannot; (4) hostile: poses are labels,
real camera may differ in scene files (B052/54/55 lookat+orbit there) — then
compartment camera is decorative, still a false record; (5) visible if
compartments drive camera. Fix: anchor keys to choreography cue words;
make move match pose delta or drop the field.

### F12 — Audio provenance fields disagree with each other [sz-jobs JSON, minor]
Evidence: B025 audio.take = assets/audio/voice/placeholder-ravi/
B025_runabout_trim_ravi.wav but audio.src cites …/assets/voice/lines/
placeholder-ravi/B025_where-would-you-put-a-runabout.wav (different file).
Take roots mix assets/audio/voice/ vs assets/voice/lines/ within U2/U3.
B032/B033 audio.src is a staging concat note, no take path (see F05).
5-pass: (1) fields compared per beat; (2) source = take_sha256 consistency
(clean elsewhere, so fields are meant to agree); (3) placeholder takes are
intentional, mismatched citation is not; (4) hostile: src may be provenance
history — then it must not look like a path to a different take;
(5) minor: wrong file fetched by any src-driven tool. Fix: make src == take
path or rename field to provenance_note.

## Rejected / pending candidates (21) — filtering shown

1. No scenes[]/scene_id in compartments — schema-design question, intent
   unproven; pending Ravi/Hadi schema ruling, not counted.
2. Split beats B009/B021/B036 wholly in earlier unit, s2 picture = hinge only
   — choreography calls it hand-off; intent plausible, pending confirmation.
3. B049.1 written.narration = stage direction — correct behaviour, wrong
   field; consumer risk only, no consumer shown. Minor, not counted.
4. Schema drift U5-only fields, pause_after_s 12/16 U3, no sfx/music fields
   — drift real, viewer impact unproven. Not counted.
5. Live far behind staging in muse-polish (554 staging-only blobs, live lacks
   b051-055) — live≠staging alone is not a flag per r-2352. Not counted.
6. Manifest pins 1296 of 1883 assets, B036+ unpinned — real, minor, overlaps
   F07/F09 stale-record class; held for unit 2 rather than padding count.
7. V1 compiler cannot play muse-scene/2, README lists both — documentation
   trap, overlaps F01 entry confusion; held.
8. Image-only approved PDFs, no text layer — approved artifact property;
   fix would change the PDF. Not counted.
9. U2 P14 frame 82.60 s precedes its line 83.02–86.90 — panel-moment
   convention inconsistent, PDF-internal. Not counted.
10. U2 NEW VISUAL P8–P14 + placeholder voice B015/B019 + AUDIO≠LOCKED notes
    — documented inside approved PDF. Known, not counted.
11. U3 ending P31 is staging frame, live differs; frozen slide P29/P30 —
    documented in PDF; overlaps F02 finish class. Not counted separately.
12. Duplicate/held panels U2 P6–P7, U3 P23/P28 merged — explained in-PDF.
13. U4 "every vessel" panel shows 12 of 13, cutter arrives next panel —
    sequencing choice, line still answered. Not counted.
14. U5 film panels carry explicit Flags vs P100-series targets (P4–P25) —
    documented defects with targets; F02 is the implementation flag.
15. Cutter anachronism in U5 first photograph (12 tags + unlabelled dot,
    cutter introduced U4) — story inconsistency inside approved PDF;
    video conforms to PDF, so not an implementation flag. For Hadi/Ravi.
16. U5 P141 tags clipped at frame edge, duplicated words p1 — PDF legibility
    slips; handover frame, note for U6, not counted.
17. Hinge lines double-owned at every unit boundary — by design (repeat
    frame), accounting risk only. Not counted.
18. U1 sync slips admitted in PDF text (Google wipe +0.76 s, push past unit
    end) — documented. Not counted.
19. Collage reading order vs panel order — layout choice. Not counted.
20. Galleon [8,-5] sign convention unstated — checked consistent in JSON
    data direction; no error proven. Not counted.
21. Repo-root video.json is the Quadrillion film, units 02–04 planned —
    different film, rejected as Section Zero coverage flag.

## Coverage (unit × layer)

| Unit | PDF | Transcript | Compartments | Visual JSON | Scene/staging | Audio fields | Camera | Assets | Played |
|---|---|---|---|---|---|---|---|---|---|
| U1 | yes | yes | yes | yes | yes | yes | yes | static | no* |
| U2 | yes | yes | yes | yes | yes | yes | yes | static | no* |
| U3 | yes | yes | yes | yes | yes | yes | yes | static | no* |
| U4 | yes | yes | **missing F03** | yes | yes | scene only | yes | static | no* |
| U5 | yes | yes | yes | yes | skeleton F02 | yes | yes F11 | static | no* |

*Not played: no render tree on this VM (see playability limit). Next unit:
play/render B001–B056 frames via capture/player where provisioned, verify
F01/F02/F10 on screen, then manifest/compiler-entry candidates (rejected
6–7) and split-beat intent (rejected 2).

## Checked clean (so the dozen is not padded)

Narration byte-exact vs locked: compartments audio.transcript 47/47 voiced
beats; scene written.narration B001–B056 exact. Beat ordering, no duplicates,
all 47 compartment word anchors resolve same-beat, word timings monotonic
within take duration, take shas consistent, carry chain exact U1→U2→U3→vis4→
U5-comp, scene timing.src contiguous 0→431.749 s at B056 with no gaps,
cues≡motion-plan internally, direction assets 37/37 exact, merged scene asset
srcs 1883/1883 present, 213/213 $include targets exist, every B001–B056
spoken beat has a voice clip, U5 choreography list complete 1–12, readout
progression consistent across hinges.
