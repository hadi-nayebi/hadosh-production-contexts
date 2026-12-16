# First successful run campaign — DRAFT (plan only; nothing minted, lanes stay paused)

Hadi 2026-12-15 19:00: every job type runs once on Ravi's side and once on Noema's side, on the real Section Zero project, picked up the way production will pick it up (side chat by role, on a TLDR wake, claimed with claim.py), and each run is reviewed and passed by the other lead. Goal: one successful run of every type, two per type, before the multi-day plan. Existing inputs are used wherever they exist.

Status: draft written by Ravi's side 2026-12-15 ~19:15 EST from the local working tree (GitHub quota out; shas below are file sha256 prefixes of the working copy, to be re-pinned as git shas at mint). For Noema to co-sign, then Hadi's yes. Generator: `~/workspace/scratch/campaign/{extract,gen,inputs,render}.py` (recompute, never hand-edit the tables).

## 0. What the campaign proves
- Every type file works end to end on real inputs: ready → minted copy → claimed by the right side chat on a wake → steps → done-check → sealed → reviewed by the other lead → DONE.
- Every edge between types holds in practice (one type's output passes the next type's check).
- What breaks becomes the plan: a failed run is diagnosed (step + cause), the type or script is fixed, the run is repeated changed, never unchanged.

## 1. Order: 22 waves (dependency order)

Edges are the hard prerequisites read from each type's `ready_when`, `children` and producer names, curated where the token scan picks up prose (e.g. BEAT-TEXT-FILL names AUD-WORD-ONSETS only as a downstream consumer). Existing artifacts stand in for producers that ran before the catalog (locked transcripts, approved U1–U5 PDFs, existing unit files); they enter through one OPS-INSTANCE-CREATE manual mint that pins each legacy record by sha (`manual:<Hadi campaign yes id>`). A type sits in the first wave where all its prerequisites are DONE; both runs of a type may sit in that wave or later.

Composites are frames: they open in their own wave (before any child) and close one wave after their last child.

- **Wave 1** (9): AB-SPEC, AD-HOC, OPS-COMMS, OPS-MANIFESTO, OPS-PLAN-DAY, OPS-TLDR, REV-GATE-BUILD, SCHEMA-DIAGNOSE, UNIT-PDF
- **Wave 2** (10): AB-BUILD, OPS-CONDENSE, OPS-INFRA-REPAIR, OPS-LIAISON-SWEEP, OPS-PLAN-HOUR, PDF-SEGMENT, REV-ROW, SCHEMA-CHANGE, TX-AMEND, VIDEO-CREATE
- **Wave 3** (7): AB-FORK, OPS-INSTANCE-CREATE, OPS-SELF-MAINT, PDF-SEG-CONTEXT, REV-SAMPLE, SCHEMA-MIGRATE, SYS-LENS
- **Wave 4** (7): AB-PICK, ASSET-PLAN, OPS-DISPATCH, PDF-SEG-DRAFT, SCENE-CREATE, UNIT-CREATE, UNIT-JSON
- **Wave 5** (8): AB-RETIRE, ASSET-PACK, BEAT-CREATE, OPS-QUEUE-REPAIR, PDF-PANEL-IMAGE, SCENE-FILL, UNIT-FILL-PDF, UNIT-TRANSITION
- **Wave 6** (11): AUD-MUSIC-FIND, AUD-SFX-FIND, BL-MODEL, DATA-FIND, IMG-FIND, IMG-GENERATE, MG-ELEMENT, MG-LABEL, PDF-SEG-IMAGE, UNIT-AUDIO-PASS, VID-FIND
- **Wave 7** (9): ASSET-REGISTER, AUD-EDIT, BEAT-TEXT-FILL, BL-ANIMATE, BL-MATERIAL, IMG-EDIT, MG-RIG, PDF-ASSEMBLE, VID-EDIT
- **Wave 8** (4): AUD-VOICE-TAKE, BL-LIGHT-CAMERA, PDF-FRESH-CHECK, PDF-LEGIBILITY
- **Wave 9** (3): AUD-WORD-ONSETS, BL-STILL, PDF-RAISE10
- **Wave 10** (4): BEAT-AUDIO-LINK, MG-EFFECT, PDF-STAMP80, VID-BLENDER-RENDER
- **Wave 11** (5): ASSET-PACK-REVIEW, BEAT-VISUAL-ADD, PDF-APPLY, REV-FRAME-PROOF, UNIT-AUDIO-FEEL
- **Wave 12** (4): ASSET-RELINK, BEAT-CHOREO-ADD, JSON-CHECK, PDF-FINAL100
- **Wave 13** (4): JSON-REVIEW, REV-CHECK-ALL, UNIT-SCORE, UNIT-SYNC-PDF
- **Wave 14** (3): REV-CUT-CHECK, REV-PHONE-WATCH, UNIT-STAMP80
- **Wave 15** (2): UNIT-APPLY, UNIT-AUDIO-POLISH
- **Wave 16** (1): UNIT-FINAL100
- **Wave 17** (2): AUD-EAR-VERDICT, LIVE-PROMOTE
- **Wave 18** (1): RUNTIME-TRIM
- **Wave 19** (1): FINAL-CAPTURE
- **Wave 20** (1): CAPTURE-UNIT
- **Wave 21** (1): CAPTURE-JOIN
- **Wave 22** (1): PUBLISH-PACK

| Composite | opens wave | closes wave | children |
|---|---|---|---|
| UNIT-PDF | 1 | 13 | PDF-SEGMENT, PDF-SEG-CONTEXT, PDF-SEG-DRAFT, PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PDF-ASSEMBLE, PDF-LEGIBILITY, PDF-RAISE10, PDF-FRESH-CHECK, PDF-STAMP80, PDF-APPLY, PDF-FINAL100 |
| UNIT-AUDIO-PASS | 6 | 13 | BEAT-TEXT-FILL, AUD-VOICE-TAKE, AUD-WORD-ONSETS, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, JSON-CHECK |
| UNIT-SYNC-PDF | 13 | 13 | — (frame minted with its children per PDF change) |
| UNIT-JSON | 4 | 17 | UNIT-FILL-PDF, SCENE-CREATE, SCENE-FILL, BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, BEAT-VISUAL-ADD, BEAT-CHOREO-ADD, UNIT-TRANSITION, UNIT-SYNC-PDF, JSON-CHECK, UNIT-SCORE, UNIT-STAMP80, UNIT-APPLY, UNIT-AUDIO-POLISH, UNIT-FINAL100 |
| ASSET-PACK | 5 | 12 | ASSET-REGISTER, ASSET-PACK-REVIEW, AUD-MUSIC-FIND, AUD-SFX-FIND, AUD-EDIT, IMG-GENERATE, IMG-EDIT, IMG-FIND, VID-BLENDER-RENDER, VID-FIND, VID-EDIT, BL-MODEL, BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE, BL-STILL, MG-ELEMENT, MG-LABEL, MG-RIG, MG-EFFECT, DATA-FIND |
| AB-BUILD | 2 | 4 | AB-FORK |
| FINAL-CAPTURE | 19 | 22 | CAPTURE-UNIT, CAPTURE-JOIN |

Two edges were deliberately removed from the order and are listed as blockers in §4: PDF-ASSEMBLE → UNIT-SCORE (a cycle), and UNIT-SCORE → UNIT-SYNC-PDF (a sync child is minted only when an approved PDF changes, so it is not part of a first unit score).

## 2–3. Per type: side chats, real input, collision rule

Side chats from `job_types/lanes/lanes.ravi.yaml` (builder → Context for pdf/transcript, Teamwork otherwise; reviewer → Reviews; condenser → Learning; lead → main) and Noema's `lanes/ROLES.md` (builder → Execute, Forward for ops/ab/delivery; reviewer → Reviews; condenser → Learning; lead → main). The review of each run is done by the OTHER lead's Reviews chat. Collision rule: the two runs never write the same target; they take different units/beats/assets, swap units so the checker is never the maker, or route run 2 to an A/B variant (AB-FORK copy, later retired by AB-RETIRE).

| W | Type | role | Ravi chat | Noema chat | min | Run 1 (Ravi side) input | Run 2 (Noema side) input | collision rule | input state |
|---|---|---|---|---|---|---|---|---|---|
| 1 | AB-SPEC | builder | Teamwork | Forward | 6 | dated Hadi A/B prompt #1 (to source) | dated Hadi A/B prompt #2 | distinct specs | needs real Hadi prompt |
| 1 | SCHEMA-DIAGNOSE | lead | main | main | 10 | symptom: units have beats but no scenes[] (Option C not migrated) | symptom: UNIT-FILL-PDF vs SCENE-CREATE scene layout clash (r7) | distinct symptoms | exists |
| 1 | OPS-COMMS | lead | main | main | 7 | inbox_noema newer than last-answered id | inbox_ravi newer than last-answered id | each answers the other inbox | exists |
| 1 | OPS-MANIFESTO | lead | main | main | 25 | Ravi hour slice 1 | Noema hour slice 1 | distinct hour_slice per lead | exists |
| 1 | OPS-PLAN-DAY | lead | main | main | 10 | campaign day 1 (Hadi campaign yes = approval ref) | campaign day 2 | distinct days | needs Hadi yes |
| 1 | OPS-TLDR | lead | main | main | 25 | Ravi sz-tldr-5min wake (catalog-era body) | Noema TLDR wake | own lead inbox/report; distinct by lead | exists |
| 1 | UNIT-PDF | lead | main | main | 10 | U6 plans/context/units/unit-06/TRANSCRIPT_LOCKED.md sha256 5783715db413… | U7 plans/context/units/unit-07/TRANSCRIPT_LOCKED.md sha256 e53c4aa8db91… | distinct units | exists |
| 1 | REV-GATE-BUILD | builder | Teamwork | Execute | 12 | asset_checks svg mode (MG-ELEMENT hold) | asset_checks labels mode (MG-LABEL hold) | distinct modes; rig/effect/panel-diff/liaison_check = extra instances | gap→produced |
| 1 | AD-HOC | builder | Teamwork | Execute | 12 | build blend_checks.py (HELD-script step) | build sample_pick.py (HELD-script step) | distinct scripts | gap→produced |
| 2 | AB-BUILD | lead | main | main | 8 | spec #1 | spec #2 | distinct specs | produced |
| 2 | SCHEMA-CHANGE | builder | Teamwork | Execute | 17 | add scenes[] (Option C) + adopt scene_check.py | one scene layout for UNIT-FILL-PDF/SCENE-CREATE + json_checks validate mode | distinct schema paths; serialized (one schema writer) | needs Hadi approval ref |
| 2 | VIDEO-CREATE | builder | Teamwork | Execute | 8 | Section Zero video.json + standards (from STANDARDS.draft.json 2e94a436…) | A/B variant video config (ab/ path), later retired | run 2 routed to A/B variant | produced |
| 2 | OPS-CONDENSE | condenser | Learning | Learning | 10 | Ravi DONE set since watermark | Noema DONE set since watermark | distinct watermarks | produced |
| 2 | OPS-INFRA-REPAIR | builder | Teamwork | Forward | 10 | install pinned forced aligner (AUD-WORD-ONSETS hold) | asset_checks alpha/anchor modes (IMG-EDIT hold) | distinct tools | gap→produced |
| 2 | OPS-LIAISON-SWEEP | condenser | Learning | Learning | 9 | Ravi liaison sweep | Noema sweep | own team dir | HELD liaison_check |
| 2 | OPS-PLAN-HOUR | lead | main | main | 10 | day-1 hour slice | day-2 hour slice | distinct hours | produced |
| 2 | PDF-SEGMENT | builder | Context | Execute | 9 | U6 | U7 | distinct units | exists (locks) |
| 2 | REV-ROW | reviewer | Reviews | Reviews | 10 | a Noema-made SUBMITTED instance | a Ravi-made SUBMITTED instance | non-maker by construction | produced w1 |
| 2 | TX-AMEND | builder | Context | Execute | 8 | first Hadi-approved transcript change | second Hadi-approved change | distinct units | needs real Hadi amendment |
| 3 | AB-FORK | builder | Teamwork | Forward | 5 | variant of spec #1 | variant of spec #2 | distinct variants | produced |
| 3 | SCHEMA-MIGRATE | builder | Teamwork | Execute | 10 | plans/context/compartments/unit-01.json → Option C | plans/context/compartments/unit-02.json → Option C | distinct units | produced |
| 3 | OPS-INSTANCE-CREATE | builder | Teamwork | Forward | 8 | mint wave N (odd waves) | mint wave N (even waves) | one minter per wave; dedupe key type+scope+sha | produced |
| 3 | OPS-SELF-MAINT | lead | main | main | 9 | Ravi mistake/lesson row | Noema mistake/lesson row | own root files | produced; maint checker HELD |
| 3 | PDF-SEG-CONTEXT | builder | Context | Execute | 7 | U6 segment 1 | U7 segment 1 | distinct units | produced |
| 3 | REV-SAMPLE | reviewer | Reviews | Reviews | 9 | sample of Noema REV-ROWs | sample of Ravi REV-ROWs | non-maker | HELD sample_pick |
| 3 | SYS-LENS | reviewer | Reviews | Reviews | 12 | lens ledger entry A | lens ledger entry B | distinct lens names | produced |
| 4 | AB-PICK | lead | main | main | 7 | spec #1 pick | spec #2 pick | distinct | needs Hadi |
| 4 | ASSET-PLAN | lead | main | main | 14 | U5 approved PDF plans/context/units/unit-05-APPROVED-v7.pdf sha256 cb3f9141f9ea… (legacy approval pinned by manual mint) | U4 plans/context/units/unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d7… | distinct units | exists |
| 4 | SCENE-CREATE | builder | Teamwork | Execute | 8 | unit-01 (Option C) | unit-02 | distinct units | produced; waits r7 fix |
| 4 | UNIT-CREATE | builder | Teamwork | Execute | 6 | unit-04 (no jobs-branch file; plans/context/units/unit-04/TRANSCRIPT_LOCKED.md sha256 e086e795e688…) | unit-04 A/B variant file (Option C) | run 2 A/B variant | exists (lock) |
| 4 | UNIT-JSON | lead | main | main | 7 | unit-01 | unit-02 | distinct units (story order for stamps) | produced |
| 4 | OPS-DISPATCH | lead | main | main | 8 | Ravi lanes slice | Noema lanes slice | own lanes file | produced |
| 4 | PDF-SEG-DRAFT | builder | Context | Execute | 9 | U6 seg 1 | U7 seg 1 | distinct units | produced |
| 5 | AB-RETIRE | builder | Teamwork | Forward | 4 | loser of #1 | loser of #2 | distinct | produced |
| 5 | ASSET-PACK | lead | main | main | 9 | U5 pack (2D/audio rows) | U4 pack (Blender/video rows) | distinct units | produced |
| 5 | BEAT-CREATE | builder | Teamwork | Execute | 6 | unit-04 beats | unit-04 A/B variant beats | follows UNIT-CREATE split | produced |
| 5 | SCENE-FILL | builder | Teamwork | Execute | 9 | unit-01 scene | unit-02 scene | distinct units | HELD scene_check adoption |
| 5 | UNIT-FILL-PDF | builder | Teamwork | Execute | 9 | unit-01 + plans/context/units/unit-01/unit-01-APPROVED-v9.pdf | unit-02 + plans/context/units/unit-02-APPROVED-v5.pdf sha256 b07e4a918420… | distinct units | waits r7 fix |
| 5 | UNIT-TRANSITION | builder | Teamwork | Execute | 6 | U1→U2 boundary (carry_out) | U2→U3 boundary | one writer per boundary | produced |
| 5 | OPS-QUEUE-REPAIR | lead | main | main | 10 | first real stuck/killed instance | second real stuck instance | distinct instances; if none occurs, stays unrun (report it) | event |
| 5 | PDF-PANEL-IMAGE | builder | Context | Execute | 4 | U6 panel | U7 panel | distinct units | produced |
| 6 | AUD-MUSIC-FIND | builder | Teamwork | Execute | 12 | U5 music row | U4 music row | distinct units | produced |
| 6 | AUD-SFX-FIND | builder | Teamwork | Execute | 10 | U5 sfx row | U4 sfx row | distinct units | produced |
| 6 | BL-MODEL | builder | Teamwork | Execute | 10 | U4 slot machine (parked-good params) | U5 model row | distinct assets | HELD blend_checks |
| 6 | DATA-FIND | builder | Teamwork | Execute | 6 | U5 cite | U4 cite | distinct units | produced |
| 6 | IMG-FIND | builder | Teamwork | Execute | 14 | U5 find row | U4 find row | distinct units | produced |
| 6 | IMG-GENERATE | builder | Teamwork | Execute | 14 | U5 image row | U4 image row | distinct units | produced |
| 6 | MG-ELEMENT | builder | Teamwork | Execute | 10 | U5 element | U4 element | distinct units | HELD svg mode |
| 6 | MG-LABEL | builder | Teamwork | Execute | 10 | U5 labels | U4 labels | distinct units | HELD labels mode |
| 6 | VID-FIND | builder | Teamwork | Execute | 10 | U5 clip row | U4 clip row | distinct units | produced |
| 6 | UNIT-AUDIO-PASS | builder | Teamwork | Execute | 7 | unit-04 | unit-04 A/B variant | follows UNIT-CREATE split | produced |
| 6 | PDF-SEG-IMAGE | builder | Context | Execute | 6 | U6 seg | U7 seg | distinct units | produced |
| 7 | ASSET-REGISTER | builder | Teamwork | Execute | 5 | U5 rows | U4 rows | distinct units | produced |
| 7 | AUD-EDIT | builder | Teamwork | Execute | 7 | U5 sfx edit | U4 sfx edit | distinct units | produced |
| 7 | BL-ANIMATE | builder | Teamwork | Execute | 10 | U4 asset | U5 asset | distinct assets | HELD blend_checks |
| 7 | BL-MATERIAL | builder | Teamwork | Execute | 10 | U4 asset | U5 asset | distinct assets | HELD blend_checks |
| 7 | IMG-EDIT | builder | Teamwork | Execute | 7 | U5 cutout | U4 cutout | distinct units | HELD alpha mode |
| 7 | MG-RIG | builder | Teamwork | Execute | 9 | U5 rig (13-arrow standard) | U4 rig | distinct units | HELD rig mode |
| 7 | VID-EDIT | builder | Teamwork | Execute | 13 | U5 clip | U4 clip | distinct units | produced |
| 7 | BEAT-TEXT-FILL | builder | Teamwork | Execute | 5 | unit-04 beat 1 | unit-04 beat 2 | distinct beats (target_paths) | produced |
| 7 | PDF-ASSEMBLE | builder | Context | Execute | 8 | U6 | U7 | distinct units | BLOCKED: UNIT-SCORE edge (cycle) |
| 8 | AUD-VOICE-TAKE | builder | Teamwork | Execute | 6 | unit-04 beat 1 (Ravi TTS) | unit-04 beat 2 | distinct beats | produced |
| 8 | BL-LIGHT-CAMERA | builder | Teamwork | Execute | 12 | U4 asset | U5 asset | distinct assets | HELD blend_checks |
| 8 | PDF-FRESH-CHECK | reviewer | Reviews | Reviews | 10 | U7 PDF sha | U6 PDF sha | checker≠chain maker: swap units | produced |
| 8 | PDF-LEGIBILITY | reviewer | Reviews | Reviews | 5 | U7 PDF (Ravi reads Noema-made) | U6 PDF | reader≠maker: swap units | produced |
| 9 | AUD-WORD-ONSETS | builder | Teamwork | Execute | 4 | beat 1 take | beat 2 take | distinct beats | HELD aligner |
| 9 | BL-STILL | builder | Teamwork | Execute | 10 | U4 still | U5 still | distinct assets | produced |
| 9 | PDF-RAISE10 | builder | Context | Execute | 10 | U6 if held≤79 | U7 if held≤79 | distinct units; runs only if score in raise band | conditional |
| 10 | MG-EFFECT | builder | Teamwork | Execute | 8 | U5 pulse | U4 effect | distinct units | HELD effect mode |
| 10 | VID-BLENDER-RENDER | builder | Teamwork | Execute | 12 | U4 render | U5 render | distinct assets | produced |
| 10 | BEAT-AUDIO-LINK | builder | Teamwork | Execute | 6 | beat 1 | beat 2 | distinct beats | produced |
| 10 | PDF-STAMP80 | lead | main | main | 6 | U6 stamp (real, due) | U7 stamp (after U6 ≥80, story order) | distinct units | needs Hadi |
| 11 | ASSET-PACK-REVIEW | reviewer | Reviews | Reviews | 8 | U4 pack (Ravi reviews Noema pack) | U5 pack | reviewer≠maker: swap | produced |
| 11 | BEAT-VISUAL-ADD | builder | Teamwork | Execute | 8 | unit-01 element | unit-02 element | distinct units | produced |
| 11 | UNIT-AUDIO-FEEL | builder | Teamwork | Execute | 10 | unit-04 | unit-04 A/B variant | variant | produced |
| 11 | PDF-APPLY | builder | Context | Execute | 5 | U6 stamp-80 item | U7 item | distinct units | produced |
| 11 | REV-FRAME-PROOF | reviewer | Reviews | Reviews | 9 | U5 render (Noema-made) | U4 render | swap | produced |
| 12 | ASSET-RELINK | builder | Teamwork | Execute | 10 | unit-01 element | unit-02 element | distinct units | produced |
| 12 | BEAT-CHOREO-ADD | builder | Teamwork | Execute | 8 | unit-01 beat | unit-02 beat | distinct units | HELD player choreo (SCHEMA-CHANGE) |
| 12 | JSON-CHECK | builder | Teamwork | Execute | 8 | unit-01 (Noema-made changes) | unit-02 (Ravi-made) | checker≠maker: swap | produced |
| 12 | PDF-FINAL100 | lead | main | main | 7 | U6 final | U7 final | distinct units; story order | needs Hadi |
| 13 | JSON-REVIEW | reviewer | Reviews | Reviews | 10 | unit-02 | unit-01 | reviewer≠maker: swap | produced |
| 13 | UNIT-SCORE | reviewer | Reviews | Reviews | 10 | unit-02 (Ravi scores Noema-made) | unit-01 | scorer≠maker: swap | needs promote path |
| 13 | UNIT-SYNC-PDF | builder | Teamwork | Execute | 8 | U6 old→new PDF sha after U6 FINAL100 | U7 likewise | distinct units | HELD panel-diff |
| 13 | REV-CHECK-ALL | reviewer | Reviews | Reviews | 9 | all units at head A | all units at head B (later head) | distinct head shas | produced |
| 14 | UNIT-STAMP80 | lead | main | main | 7 | unit-01 (--first-unit) | unit-02 | story order | needs Hadi |
| 14 | REV-CUT-CHECK | reviewer | Reviews | Reviews | 10 | unit-02 span ≤4 beats | unit-01 span | swap | produced |
| 14 | REV-PHONE-WATCH | reviewer | Reviews | Reviews | 9 | unit-02 | unit-01 | swap | produced |
| 15 | UNIT-APPLY | builder | Teamwork | Execute | 6 | unit-01 item | unit-02 item | distinct units | produced |
| 15 | UNIT-AUDIO-POLISH | builder | Teamwork | Execute | 9 | unit-01 | unit-02 | distinct units | produced |
| 16 | UNIT-FINAL100 | lead | main | main | 7 | unit-01 | unit-02 | story order | needs Hadi |
| 17 | AUD-EAR-VERDICT | reviewer | Reviews | Reviews | 10 | unit-02 beat | unit-01 beat | swap | produced |
| 17 | LIVE-PROMOTE | builder | Teamwork | Forward | 8 | unit-01 via staging (small real change) | unit-02 via staging | sequential; distinct units | needs promote path + branch ruling |
| 18 | RUNTIME-TRIM | builder | Teamwork | Forward | 8 | live tree if over budget | second over-budget case | conditional; else no-trim record | conditional |
| 19 | FINAL-CAPTURE | builder | Teamwork | Forward | 10 | scope units 1 (partial capture) | scope units 1–2 | distinct scopes | HELD clone-voice swap type missing |
| 20 | CAPTURE-UNIT | builder | Teamwork | Forward | 8 | unit-01 capture | unit-02 capture | distinct units | produced |
| 21 | CAPTURE-JOIN | builder | Teamwork | Forward | 8 | join of scope A | join of scope B | distinct scopes | produced |
| 22 | PUBLISH-PACK | builder | Teamwork | Forward | 8 | pack to Hadi publish verdict (no publish) | second pack | distinct packs; stops at verdict | needs Hadi |

Unit choice and why:
- **PDF chain on U6 (Ravi) and U7 (Noema):** the real next units. Drafting never waits on another unit; only PDF-STAMP80/FINAL100 follow story order, so U7 stamps after U6.
- **JSON stamp chain on unit-01 (Ravi) and unit-02 (Noema):** UNIT-STAMP80/FINAL100 refuse a unit whose previous unit in story order has no stage ≥80, and no unit has a JSON stamp yet, so the first stamp must be unit-01 (`--first-unit`), then unit-02. These are the live film's opening units: Hadi stamps what he already watches.
- **Fresh create chain on unit-04:** unit-04 is the only locked unit with no file on the jobs branch, so UNIT-CREATE/BEAT-CREATE/the audio pass can run for real there; per-beat types split by beat, per-unit types send run 2 to a unit-04 A/B variant.
- **Asset chain on U5 (Ravi) and U4 (Noema):** both PDFs are approved 100% (U5 cb3f9141…, U4 f9f8d28d…); Blender rows go to U4 where the slot machine already lives (parked-good params).

## 4. Special cases

### 4a. Hadi verdicts (11 types → about 22 decisions)
They run to the point of his verdict; where a real decision is due it is used.

- **AB-PICK**: spec #1 pick / spec #2 pick
- **AB-SPEC**: dated Hadi A/B prompt #1 (to source) / dated Hadi A/B prompt #2
- **FINAL-CAPTURE**: scope units 1 (partial capture) / scope units 1–2
- **OPS-PLAN-DAY**: campaign day 1 (Hadi campaign yes = approval ref) / campaign day 2
- **PDF-FINAL100**: U6 final / U7 final
- **PDF-STAMP80**: U6 stamp (real, due) / U7 stamp (after U6 ≥80, story order)
- **PUBLISH-PACK**: pack to Hadi publish verdict (no publish) / second pack
- **SCHEMA-CHANGE**: add scenes[] (Option C) + adopt scene_check.py / one scene layout for UNIT-FILL-PDF/SCENE-CREATE + json_checks validate mode
- **TX-AMEND**: first Hadi-approved transcript change / second Hadi-approved change
- **UNIT-FINAL100**: unit-01 / unit-02
- **UNIT-STAMP80**: unit-01 (--first-unit) / unit-02

Real decisions already due: the U6 PDF stamp (v5 held at 79, verify), then U7. Decisions the campaign creates: JSON stamps of unit-01/02 (what he watches on the live link), two A/B picks, two schema approvals, two campaign day plans, two publish verdicts that stop short of publishing. TX-AMEND needs a real amendment Hadi approves; if none arises it stays unrun and is reported, never faked.

### 4b. Types touching live
- **LIVE-PROMOTE, RUNTIME-TRIM, FINAL-CAPTURE, CAPTURE-UNIT, CAPTURE-JOIN, PUBLISH-PACK**: a small real change (unit-01, then unit-02 after their FINAL100) goes jobs → staging (`muse/sz-next`) → live, with rollback_ref pinned. RUNTIME-TRIM runs only if the live tree is over the budget standard; otherwise it records the no-trim decision. FINAL-CAPTURE captures the finished scope (unit-01, then units 1–2) as a partial capture. PUBLISH-PACK stops at Hadi's verdict; nothing is published.
- Prerequisite: the promote path and Hadi's branch ruling (§4e).

### 4c. HELD on missing scripts (17 types) — built first, as campaign step 0

| Missing script / mode | Holds | Built by (instance of) |
|---|---|---|
| blend_checks.py (headless readback + still tie) | BL-MODEL, BL-MATERIAL, BL-ANIMATE, BL-LIGHT-CAMERA | AD-HOC run 1 |
| sample_pick.py (seeded sampler) | REV-SAMPLE | AD-HOC run 2 |
| liaison_check.py (lag vs git log) | OPS-LIAISON-SWEEP | REV-GATE-BUILD extra |
| json_checks.py validate mode | SCHEMA-CHANGE structural validation | SCHEMA-CHANGE run 2 |
| scene_check.py adoption | SCENE-FILL | SCHEMA-CHANGE run 1 |
| pdf_checks.py panel-diff | UNIT-SYNC-PDF | REV-GATE-BUILD extra |
| asset_checks svg / labels / rig / effect modes | MG-ELEMENT, MG-LABEL, MG-RIG, MG-EFFECT | REV-GATE-BUILD runs 1–2 + 2 extra |
| asset_checks alpha mode | IMG-EDIT (cutout/cleanup) | OPS-INFRA-REPAIR run 2 |
| pinned forced aligner (none installed) | AUD-WORD-ONSETS → everything after audio link | OPS-INFRA-REPAIR run 1 |
| player choreo rendering | BEAT-CHOREO-ADD | SCHEMA-CHANGE (third instance) |
| plan-day catalog checker mode | OPS-PLAN-DAY (reviewer-sampled meanwhile) | REV-GATE-BUILD extra |
| maint checker (live-layer grep) | OPS-SELF-MAINT (interim grep allowed) | REV-GATE-BUILD extra |
| clone-voice swap type (catalog gap) | FINAL-CAPTURE | new type: write → cross-review → accept |

HELD types in the table: AUD-WORD-ONSETS, BEAT-CHOREO-ADD, BL-ANIMATE, BL-LIGHT-CAMERA, BL-MATERIAL, BL-MODEL, FINAL-CAPTURE, IMG-EDIT, MG-EFFECT, MG-ELEMENT, MG-LABEL, MG-RIG, OPS-LIAISON-SWEEP, OPS-SELF-MAINT, REV-SAMPLE, SCENE-FILL, UNIT-SYNC-PDF.

### 4d. Cron bodies to rewrite before side chats can pick up typed jobs
No cron consumes typed jobs today (all 18 paused bodies are row-based). Ravi side, old → new:

| Cron | Chat | Old | New |
|---|---|---|---|
| sz-tldr-5min | main | catalog prep sprint | OPS-TLDR lead wake: mint wave, read inboxes, one note |
| sz-manifesto-hourly | main | work-first manifesto | OPS-MANIFESTO |
| sz-noema-liaison | main | row-based sweep | OPS-LIAISON-SWEEP |
| sz-dashboard-30min | main | catalog dashboard | campaign view: per-type runs 0/1/2, DONE, HELD |
| sz-ctx-loop + sz-ctx-hourly-review | Context | row lane | lane wake: claim one builder instance (pdf/transcript) |
| sz-teamwork-audit | Teamwork | row audit | lane wake: claim one builder instance (other groups) |
| sz-review-loop + sz-reviews-git-memory | Reviews | row reviews | lane wake: review one SUBMITTED Noema-made instance |
| sz-learning-loop | Learning | row lane | condenser wake: OPS-CONDENSE / SYS-LENS (+ reviewer overflow, §5) |
| sz-dispatch-5min | main | row dispatch | OPS-DISPATCH |
| sz-storage-30min / -audit-4h | Storage | row-based | OPS-SELF-MAINT / OPS-INFRA-REPAIR or retire |
| sz-jobs-sync | main | sync | fold into pusher |
| retire: sz-dash-improve, sz-dash-refresh, sz-dash-pipeline-15m, sz-dash-snapshot-8m, section-zero-tldr, noema-hq-watch, sz-context-converge, sz-ctx-resource-scout | — | old | retired |

Noema rewrites her own wakes (Execute, Forward, Reviews, Learning, main) from her TLDR set. Rewriting cron bodies is a lead change inside the agreed plan: it happens only after Hadi's yes to this campaign.

### 4e. Contract gaps that the campaign hits
- **Before-file producer:** 11 types diff against a before copy no one makes. Mint must write it from `git show <source_sha>:<path>` with one shared name (fix in jobs.py mint + planted test) before wave 4.
- **Jobs → live promote:** units live in new schema on `muse/sz-jobs`, the live film reads an older set; no type moves a unit through staging to live. Needed before UNIT-SCORE (it scores the unit on the live branch).
- **Branch placement of work-in-progress units:** awaiting Hadi (jobs branch, Ravi's recommendation, vs staging with two commits per job).
- **U1/U2 lock files:** `plans/context/units/unit-01|02/TRANSCRIPT_LOCKED.md` are absent from the jobs working tree (U3–U14 present); the locked text must be pinned from where it lives before unit-01/02 run BEAT/transcript checks.
- **UNIT-FILL-PDF r7:** Noema owes one scene layout for UNIT-FILL-PDF and SCENE-CREATE plus the SCENE-CREATE edge.
- **`plans/job_instances/` does not exist yet**; it is created by the first mint.

### 4f. Conditional or event-driven (3)
OPS-QUEUE-REPAIR (event), PDF-RAISE10 (conditional), RUNTIME-TRIM (conditional). If the condition never occurs in the campaign, the type is reported "not triggered", never forced with planted data.

## 5. Estimate (ESTIMATE, from type estimates; not a commitment)

- Type estimates sum to **882 min** per side; two runs = **1764 worker-min**.
- Reviews: 196 instances × ~10 min (assumed; rerun every check + planted fail) = **1960 min**.
- Step-0 builds: ~13 script/mode builds × (10 make + 10 review) ≈ **260 min**.
- Total ≈ **3984 worker-min ≈ 66 worker-hours**, plus ~10 cron rewrites on Ravi-main (~100 min) and Noema's on hers.

- **Critical path** (longest chain incl. ~10 min review + ~5 min wake pickup twice per hop, Hadi waits excluded): **609 min ≈ 10.2 h**, through OPS-PLAN-DAY → OPS-PLAN-HOUR → OPS-INSTANCE-CREATE → UNIT-CREATE → BEAT-CREATE → UNIT-AUDIO-PASS → BEAT-TEXT-FILL → AUD-VOICE-TAKE → AUD-WORD-ONSETS → BEAT-AUDIO-LINK → UNIT-AUDIO-FEEL → JSON-CHECK → UNIT-SCORE → UNIT-STAMP80 → UNIT-AUDIO-POLISH → UNIT-FINAL100 → LIVE-PROMOTE → RUNTIME-TRIM → FINAL-CAPTURE → CAPTURE-UNIT → CAPTURE-JOIN → PUBLISH-PACK.

- **Capacity:** 8 lane chats (4 per lead, max_claimed 1) + 2 mains. At 80% that is ~6.4 lanes busy. Builder load ~546 min per side on 2 chats (~5.7 h at 80%). **Reviews are the bottleneck:** each lead reviews ~98 instances + runs 13 reviewer-role types ≈ 1,100 min on ONE Reviews chat ≈ 23 h at 80%. With Learning also taking reviewer work during the campaign (its condenser load is ~19 min), review halves to ~11.5 h.

- **Wall clock:** ≈ 11–12 h of work with 4 review slots (≈ 23 h with today's 2), plus Hadi decision waits (~22 decisions, 4 on the critical path) and step-0 builds in front. Realistically 1.5–2 calendar days.

## 6. Success criteria and census
- Per type: **two DONE instances**, one minted for each side, each claimed by that side's mapped chat on a wake (claim lock in git), sealed with every deliverable check exit 0, and reviewed **accept** by the other lead (reviewer_run ≠ maker_run, commit_check clean).
- Campaign done = 98/98 types with 2/2, or a type explicitly reported "not triggered" (4f) / "awaiting Hadi" with the exact decision named.
- Every failed run carries its diagnosis (step, cause, change) before it is re-run.

**Census script spec — `plans/core/jobs/campaign_census.py`:**
- Input: `plans/job_instances/**` front matter + `_claims/locks` + review records; catalog from ASSIGNMENT.md.
- Per type: instances by side (`claimed_by` lead prefix), lifecycle, chat that claimed (stream name), seal check results, reviewer + verdict; state = 0/2, 1/2, 2/2, HELD(held_on), AWAITING-HADI(decision), NOT-TRIGGERED.
- Refuses to count: a run reviewed by its own lead, a DONE without review accept, a claim not made through claim.py, a run whose deliverable checks were not all exit 0, an instance minted outside OPS-INSTANCE-CREATE.
- Output: table + totals (types 2/2, runs DONE/196, held, awaiting Hadi); `--json` for the dashboard; exit 0 only at 98/98 or every gap labelled.
- Selftest with planted cases: self-review, missing review, unclaimed run, failing check, duplicate side.

## 7. Top blockers (fix before wave 1)
1. **Cycle: PDF-ASSEMBLE waits for UNIT-SCORE**, which needs the unit's JSON children, which need PDF-FINAL100, which needs PDF-ASSEMBLE. No new unit PDF can ever assemble. Owner Noema; likely fix: page-1 score from pdfscore, not UNIT-SCORE.
2. **No path from jobs branch to live** (promote type missing, branch ruling with Hadi) and U1/U2 lock files missing on the jobs tree: the whole score → stamp → final → live → capture chain (≈ 14 types) cannot run.
3. **Nothing can pick up typed jobs:** no lane wake consumes them, 13 script/mode builds hold 18 types, and one Reviews chat per lead carries ~1,100 min of review.

