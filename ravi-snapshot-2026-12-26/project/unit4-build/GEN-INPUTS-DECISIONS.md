# Unit 4 GEN inputs: decisions for every audit finding

U4-GEN-INPUTS-2 (redo of U4-GEN-INPUTS after REV-U4-GEN-INPUTS), Dec 26 2026. Status: **C1, C2, C3 all decided (redo U4-GEN-INPUTS-2 self-checked; fresh review REV-U4-GEN-INPUTS-2 pending)**. Machine-readable twin: `gen-inputs-decisions.json` (same ids).
Frames are on the accepted dump basis (unit4-build/dump, 1962 frames, markers B036 f1 ... B048 f1842). Chunks: C1 1-680, C2 681-1298, C3 1299-1962 (build + compare basis). Retime after compare: GEN edit list [[119,-9],[1290,-3]] (PA-1, PA-3; new 1962-basis edits only, old 1908-basis edits are already baked in) applied by kit/retime_scene.py to chunk-blend copies -> unit 1950 frames, chunks C1 1-671, C2 672-1286, C3 1287-1950.
Criterion: the common-sense, objectively correct choice (section_zero_standards). Story order: nothing on screen before narration introduces it.
Taste items: the recommended option is APPLIED in the build; the full-context question for Hadi is under the item.
Pipeline freeze: where an audit asks for a new 'GEN check re-proves ...', no new gate goes in front of the film mid-unit; existing Unit 3 film checks run on the built picture; new checks are a between-units job (DB-* rows).

Round-one audits superseded by their redos (STORY-ORDER 1/2 by -3, PAUSE-RETIME by -2, NAMING-EMPHASIS by -2, EXIT by -2, ARROW-STANDARD by -2, VIEWLAYER/ARMATURE/WORKSPACE corrections by -2) are decided through the redo rows.

Counts: C1 84, C2 14, C3 18, taste 4, total 116


## C1

### SO-1
- Source: U4-STORY-ORDER-AUDIT-3 (1) (supersedes U4-STORY-ORDER-AUDIT and U4-STORY-ORDER-AUDIT-2)
- Finding: Speed-reference grid, 88 objects (Principal measure f76, Pivot f79, focus rings/pin f98, Drop warm x42 f128, grid lines f77-100) drawn before B037 f143 'Let this grid mark a reference speed'.
- **Decision:** Delay build: no speed-grid member is drawn before the words 'Let this grid' (B037 onset ~f143). The grid builds on those words, then rises to its reference height (z 0.120 -> 1.384) under 'mark a reference speed' as source does after f128. It is not part of the Z-axis introduction (B036 introduces only 'pointing straight up').
- Apply: Grid instance (sets.json grid instance for the speed grid, kit/assets/grid.blend master) appear = B037 word onset from Words alignment; every speed-grid member's entrance keys shifted by (143-first_drawn) in anim.json; Drop warm dashes rebuilt by kit/ink_dash.py (see DL-3) starting after the grid lands.
- Evidence: work/u4-story-order-audit/README.md + table.csv
### SO-5
- Source: U4-STORY-ORDER-AUDIT-3 (5)
- Finding: Leaders f17-46 drawn while only 2 word labels remain; fine leaders f574+ (13 word labels).
- **Decision:** Leader carried over from Unit 3 exits together with its tray name label (same shrink, same frames), finished by f16; no leader drawn after its label is gone. Fine leaders from f574 kept (13 word labels = Hadi's 'many labels' case).
- Apply: leaders.json items: early leaders exit.mode = shrink, exit window = their label's exit window (EX-3), last drawn <= f16; f574+ leaders kept via kit/leader_rig.py (STRETCH_TO, shadow False, no keys).
- Evidence: work/u4-story-order-audit/README.md
### SO-6
- Source: U4-STORY-ORDER-AUDIT-3 (6)
- Finding: 'Right angle' early marks, 5 objects f172-221, unplaced (no narration introduces a right angle there).
- **Decision:** Remove from GEN. Nothing in B037 names a right angle; the only 'perpendicular' line is B047 and no mark is added there (only necessary animation).
- Apply: Drop by family name in intended-differences.json (dropped: 'Right angle' x5, reason story order); not in anim/layout.
- Evidence: work/u4-story-order-audit/README.md
### Z-AXIS
- Source: BRIEF-COMMON + U4-STORY-ORDER-AUDIT-3 + U4-TRANSCRIPT-WORDING-AUDIT (2)
- Finding: Z axis (spindle + arrowhead) drawn from f58 inside B036 'pointing straight up from the tray'.
- **Decision:** Allowed (B036 introduces the third, upward direction). Coordinator decision (Ravi, Dec 26 14:05): the Z axis is the v3 story asset 'B036 | Speed axis' (spindle + arrowhead), the single Z axis, first drawn f58 at the hub; kit grid z_axis false (a kit grid Z spindle would duplicate it at the same hub). Drawn unlabelled; no on-screen word 'Z' or 'axis' anywhere in Unit 4 (axis not spoken until Unit 5). The SPEED label appears on the spoken word 'speed' in B037, not before. Grows along its length from the hub (MG-3).
- Apply: Spec: story asset 'B036 | Speed axis' carried as the one Z axis (entrance f58 at the hub, arrow per AR-4); kit grid instance z_axis false with reason 'Z axis is the B036 | Speed axis story asset'; Indicator SPEED / Tag SPEED entrance = B037 'speed' word frame from Words alignment.
- Evidence: work/u4-story-order-audit/README.md ; work/u4-transcript-wording-audit/README.md
### INPUTS-LAYERS
- Source: REV-U4-ASSEMBLY-DRYRUN-PLAN archive
- Finding: First-chunk reviewed inputs must name boats_map and dictionary_rig layers if the builder reads them.
- **Decision:** Both are named C1 inputs: boats_map (tray arrows/pins/cards for the 13 vessels, drawn in C1 from f1 and f518 B039) and dictionary_rig (dictionary leaves pressed together, static end state, SK-3).
- Apply: unit4 spec INDEX.json inputs lists boats_map.json and dictionary_rig.json; chunk scope 1-680 reads both.
- Evidence: unit3-build/spec/INDEX.json pattern; work/u4-shapekey-audit/README.md
### SIGN [unit-wide]
- Source: U4-SIGN-PRESENCE-AUDIT + U4-CONTINUITY-AUDIT (2)
- Finding: LANGUAGE MODELS sign ABSENT: all 10 members collapsed to parent origin 0/1962 frames.
- **Decision:** Restore: sign comes from the linked workshop set at the locked Unit 3 GEN place/scale, drawn every frame from f1 (no pop at the join), never hidden, never scale-zero.
- Apply: sets.json library = kit/workshop_set.blend linked (never_override includes the sign); no Unit 4 local sign rows carried; film check: sign drawn every frame of each chunk (members.csv ref_pos/ref_basis) on the built picture before draft.
- Evidence: work/u4-sign-presence-audit/README.md + members.csv
### WL-1 [unit-wide]
- Source: U4-WORKSHOP-LOOK-AUDIT (1) + RD-SET-U4
- Finding: Unit 4 carries a divergent local copy of the workshop (no library link).
- **Decision:** Link kit/workshop_set.blend; never carry the local copy. Sun/shadow/materials/preset already match (no decision needed).
- Apply: sets.json library path kit/workshop_set.blend, how link-no-override; all 637 common set members dropped from layout as local rows.
- Evidence: work/u4-workshop-look-audit/README.md
### WL-2 [unit-wide]
- Source: U4-WORKSHOP-LOOK-AUDIT (2)
- Finding: 27 extra objects inside set collections (lamp assembly, Amber spill, Google, B001 LLM, B006 pair, Echo fork, Glint, Ray family).
- **Decision:** Never-drawn ones (lamp assembly, Glint, Ray family, Echo, NONFINITE duplicates B001 | LLM#2 / B007 | Google#2) drop by name; drawn ones move to their beat layer collection. Nothing overrides the linked set.
- Apply: intended-differences.json dropped list by family; drawn extras placed in their beat collection in layout.json.
- Evidence: work/u4-workshop-look-audit/README.md + members.csv
### DL-1 [unit-wide]
- Source: U4-DASHED-LINE-AUDIT
- Finding: Source grid lines far under 1.5 px floor (62 of 67 FAIL-THIN, settled 0.10-3.25 px).
- **Decision:** GEN grid uses kit screen-constant width: 1.5 px lines, 2.6 px principal; source ribbon widths never carried; settled width proved on the built picture.
- Apply: Kit default (kit/grid_asset.py + kit/ink_dash.py widths); sets.json grid instance carries no width override.
- Evidence: work/u4-dashed-line-audit/README.md
### DL-2
- Source: U4-DASHED-LINE-AUDIT
- Finding: Filament trireme and Focus ring 0.98 px FAIL-THIN.
- **Decision:** Thicken to the 1.5 px solid-line floor (Hadi: solid lines never below ~1.5 px).
- Apply: Kit screen-constant width for these line objects (look.json / builder width param = kit floor).
- Evidence: work/u4-dashed-line-audit/README.md + lines.csv
### DL-3
- Source: U4-DASHED-LINE-AUDIT
- Finding: Drop-dash 62 baked segments (11 groups) pass now, but frames move (SO-1 delay, PA-1 retime).
- **Decision:** Rebuild as one screen-constant dashed object per drop via kit (constant dash/gap on screen, more dashes nearer), never baked segments.
- Apply: kit/ink_dash.py per drop group; source 'Drop warm' segment objects dropped by family.
- Evidence: work/u4-dashed-line-audit/README.md
### AR-STD [unit-wide]
- Source: U4-ARROW-STANDARD-AUDIT-2 + Hadi arrow standard Dec 23
- Finding: Boat arrows PASS (round shaft, cone head, ratio 8.56); some heads small (AR-1..4).
- **Decision:** Every arrow round shaft + cone head, heads ~2x old size per Hadi: head length 8.5x shaft diameter, base 0.80x length, computed by the kit, never literals; no flat arrow in computer space.
- Apply: arrows.json rules -> kit/arrows.head_dims via kit/arrow_seat.py; world sizing only.
- Evidence: work/u4-arrow-standard-audit-2/README.md
### AR-4
- Source: U4-ARROW-STANDARD-AUDIT-2 (4)
- Finding: Speed axis (Z) head ratio 12.00 oversize.
- **Decision:** Normalise to kit proportion (8.5x), same as the size/history axes it stands with.
- Apply: Z axis built by kit arrow layer with head_dims(shaft_d); source head scale not carried.
- Evidence: work/u4-arrow-standard-audit-2/README.md + pairs.csv
### AR-5 [unit-wide]
- Source: U4-ARROW-STANDARD-AUDIT-2 (5)
- Finding: 'Direction' flat head never drawn.
- **Decision:** Not carried.
- Apply: Dropped by name in intended-differences.json.
- Evidence: work/u4-arrow-standard-audit-2/README.md
### AR-3 [unit-wide]
- Source: U4-ARROW-STANDARD-AUDIT-2 (3)
- Finding: Focus emphasis thickens shaft but shrinks head (cutter med ratio 3.30, houseboat 3.91).
- **Decision:** Focus emphasis keeps head proportion in world: head recomputed from the thickened shaft (head grows with it).
- Apply: Kit focus emphasis drives shaft_d; head_dims follows (no separate head scale keys).
- Evidence: work/u4-arrow-standard-audit-2/README.md
### LB-1 [unit-wide]
- Source: U4-LABEL-STANDARD-AUDIT (1)
- Finding: Boat labels settled 19.0 px lowercase Lora dark ink.
- **Decision:** Keep; generated by kit label builder (style B, ~20 px).
- Apply: Kit kit/labels.py boat role; labels from kit boat list (TS-4).
- Evidence: work/u4-label-standard-audit/README.md
### LB-2 [unit-wide]
- Source: U4-LABEL-STANDARD-AUDIT (2)
- Finding: Early axis titles SIZE 15.49 / EARLIER 15.3 / RECENT 15.7 / SPEED 15.97 px, under 16 px floor.
- **Decision:** Kit axis titles land on 16 px capitals (style B).
- Apply: Kit labels.py axis role, label px proved in build (G7).
- Evidence: work/u4-label-standard-audit/README.md + labels.csv
### LB-3
- Source: U4-LABEL-STANDARD-AUDIT (3)
- Finding: SMALLER is axis teal #00595B not PAPER on reserved pill.
- **Decision:** Use kit axis_end_word treatment (same as every axis end word).
- Apply: Kit labels.py axis_end_word.
- Evidence: work/u4-label-standard-audit/README.md
### LB-5 [unit-wide]
- Source: U4-LABEL-STANDARD-AUDIT (5)
- Finding: Readout digits settled 19.7-23.3 px, under 24 px floor.
- **Decision:** Land readouts at >= 24 px (phone minimum).
- Apply: Kit labels.py readout role size; proved in build.
- Evidence: work/u4-label-standard-audit/README.md
### LB-6 [unit-wide]
- Source: U4-LABEL-STANDARD-AUDIT (6) + U4-CAMERA-FRAMING-AUDIT (5) + U4-OCCLUSION-AUDIT (3)
- Finding: Label extents, in-frame and occlusion not provable from dump (no text geometry).
- **Decision:** Judged on the built picture with the existing Unit 3 check (check_label_inframe / check_text_overlap) per chunk; it travels with the draft, never gates Blender.
- Apply: Copy unit3-build/check_label_inframe.py, check_text_overlap.py to unit4-build; run on each built chunk.
- Evidence: work/u4-label-standard-audit/README.md
### TC-2
- Source: U4-TEXT-CARD-ORIENTATION-AUDIT (2)
- Finding: Early tray axis labels SIZE/SMALLER/EARLIER sustained SKEW-25 (roll 35.4 vs reference 19.4).
- **Decision:** Re-aim to the reference facing (camera-facing rotation only, like Unit 3 axis cards); one treatment for neighbours.
- Apply: Kit labels.py facing mode for axis cards; world position/size fixed.
- Evidence: work/u4-text-card-orientation-audit/README.md
### TC-3 [unit-wide]
- Source: U4-TEXT-CARD-ORIENTATION-AUDIT (3)(4)(6)
- Finding: Card orientation modes vary (boat reaimed-while-absent 20, rotates-on-screen 4 houseboat/speedboat f10-89, readout rotates 14).
- **Decision:** Cards world-fixed position and size, facing by rotation only, set while hidden; no card visibly rotating on screen (f10-89 houseboat/speedboat re-aimed before they appear or held); prop lettering is physical print, never tracking.
- Apply: Kit labels.py facing; anim.json carries no on-screen rotation keys for cards.
- Evidence: work/u4-text-card-orientation-audit/README.md
### MG-1 [unit-wide]
- Source: U4-MOTION-GRAMMAR-AUDIT (1)
- Finding: Growth lags flight: apex-ratio median 0.224 (locked Unit 3 0.844).
- **Decision:** Label/word growth reaches full size at the arc apex (Hadi motion grammar: ~3% dot -> full at apex, ~16-frame ballistic arc), then bounces.
- Apply: Kit kit/motion.py arc-grow entrance for every GROW-ARC object (142); no source scale keys carried for them.
- Evidence: work/u4-motion-grammar-audit/README.md + entrances.csv
### MG-2
- Source: U4-MOTION-GRAMMAR-AUDIT (2)
- Finding: f9 coordinate ink (11, ratio 0.909) and f128 plumb/drop (43, 0.803) partial-grow assemblies.
- **Decision:** Grow from the ~3% dot (standard), not partial. Plumb/drop rebuilt after the grid lands (SO-1, DL-3).
- Apply: Kit motion.py grow-in-place from 0.03.
- Evidence: work/u4-motion-grammar-audit/README.md
### MG-3
- Source: U4-MOTION-GRAMMAR-AUDIT (3)
- Finding: f58 Z spindle/arrowhead travel full-size; f696 shutter blades full-size travel.
- **Decision:** Z axis draws itself up from the hub along its length (how axes draw in Units 1-3), head arriving with the tip. Shutter blades are a mechanical shutter motion: declared, unchanged.
- Apply: Kit arrow layer draw-on for Z; shutter declared in intended-differences.json 'mechanical motion'.
- Evidence: work/u4-motion-grammar-audit/README.md
### MG-4 [unit-wide]
- Source: U4-MOTION-GRAMMAR-AUDIT (4)
- Finding: 18 grows over 30 frames (focus rings 38-39).
- **Decision:** Retime to ~16 frames; none of these is a narrated slow build.
- Apply: Kit motion.py default duration.
- Evidence: work/u4-motion-grammar-audit/README.md
### MG-5 [unit-wide]
- Source: U4-MOTION-GRAMMAR-AUDIT (5)
- Finding: 161 of 344 grows bounce.
- **Decision:** Keep the bounce wherever source has it (Hadi likes it); no blanket no-bounce.
- Apply: Kit motion.py bounce on.
- Evidence: work/u4-motion-grammar-audit/README.md
### EX-1 [unit-wide]
- Source: U4-EXIT-AUDIT-2 (1) + U4-MATERIAL-LOOK-AUDIT (4)
- Finding: No fades anywhere; exits are shrink/pop/slide.
- **Decision:** Keep: no fade introduced; exits chosen per asset (shrink family for cards/shapes/leaders).
- Apply: fades.json groups empty; kit/exits.py per asset.
- Evidence: work/u4-exit-audit-2/README.md
### EX-3
- Source: U4-EXIT-AUDIT-2 (3)
- Finding: Tray labels f8-36 mixed: pop 10 vs shrink 28.
- **Decision:** Unify: every tray label shrinks (majority and card family), with its leader (SO-5).
- Apply: kit/exits.py shrink for the tray label family.
- Evidence: work/u4-exit-audit-2/README.md + exits.csv
### EX-6 [unit-wide]
- Source: U4-EXIT-AUDIT-2 (6)
- Finding: Card/boat-shape/leader exits all shrink family.
- **Decision:** Keep.
- Apply: kit/exits.py.
- Evidence: work/u4-exit-audit-2/README.md
### GA-1
- Source: U4-GRID-ARROW-WORLD-AUDIT (1)
- Finding: Old tray grid (z 0.086) and entering speed grid (z 0.12) co-drawn f77-93 on different planes.
- **Decision:** Resolved by SO-1: speed grid now enters at ~f143, after the tray divisions have left (f93), so the two never share frames.
- Apply: Follows from SO-1 timings; no extra step.
- Evidence: work/u4-grid-arrow-world-audit/README.md
### GA-2
- Source: U4-GRID-ARROW-WORLD-AUDIT (2) + U4-ORIGIN-GRID-PULSE-AUDIT (1)
- Finding: Size divisions snap to the hub in 5 frames (f89-93); tray grid leaves by anisotropic squash f53-93.
- **Decision:** Tray divisions leave by one uniform shrink toward the hub over ~16 frames ending f93 (inside the B036->B037 pause), no squash.
- Apply: sets.json tray grid instance leave window f77-93, uniform scale; kit grid exit.
- Evidence: work/u4-grid-arrow-world-audit/README.md
### NE-1
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (1)
- Finding: B038 f338-534 names size and history while both axes are absent (last drawn f93); speed axis still, Indicator SPEED absent.
- **Decision:** Size and history axes (arrows + SIZE/HISTORY titles) stay drawn after f93 (only the divisions leave, GA-2) and stay while narration is about them, through B043; they pulse once on the words 'size' and 'history' in B038; the speed axis pulses on 'Speed changes'.
- Apply: Axis objects' leave moved from f93 to their later exit (before the B045 register builds, ~f1300, shrink); kit pulse on the three word frames from Words alignment.
- Evidence: work/u4-naming-emphasis-audit/README.md + naming.csv
### NE-2
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (2)
- Finding: Map pin speedboat rises z 2.147->2.403 while words say 'Its mark on the tray stays put'.
- **Decision:** Pin stays on its tray mark (plan position only, z fixed); only the speedboat arrow tip/card rises.
- Apply: boats_map speedboat pin: no z keys; card lift as sparse eased keys (RD-J28).
- Evidence: work/u4-naming-emphasis-audit/README.md
### NE-7
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (7)
- Finding: B037 MOVES may be scene lift, not acknowledgement.
- **Decision:** Each named boat is acknowledged on its word: speedboat on 'The speedboat points above it', houseboat on 'The slower houseboat points below' (focus colour on the word, BC-1).
- Apply: boats_map focus keys at those word frames.
- Evidence: work/u4-naming-emphasis-audit/README.md
### OG-4
- Source: U4-ORIGIN-GRID-PULSE-AUDIT (4)
- Finding: Grid pulses f161 (B037) and f470 (B038), no word names either.
- **Decision:** Keep both as emphasis, peaks moved onto words: first on 'reference speed' (B037), second on 'Speed changes' (B038).
- Apply: sets.json speed grid instance pulses = those word frames.
- Evidence: work/u4-origin-grid-pulse-audit/README.md
### OG-5 [unit-wide]
- Source: U4-ORIGIN-GRID-PULSE-AUDIT (5)
- Finding: Grid glow drifts 104 frames f130-540 (max 0.29, settled 0.117).
- **Decision:** Hold settled contrast while on, pulses excepted (Hadi grid grammar: constant contrast).
- Apply: Kit grid asset glow constant; source glow keys dropped.
- Evidence: work/u4-origin-grid-pulse-audit/README.md
### OG-6 [unit-wide]
- Source: U4-ORIGIN-GRID-PULSE-AUDIT (6) + U4-CAMERA-FRAMING-AUDIT (1)(2) + U4-SCENE-SCALE-AUDIT (6)
- Finding: Speed grid lines cross frame edge (29 of 36 Parallel lines OUT, worst -344 px f190); Parallel to size.001 margin 3.5 px.
- **Decision:** Grid size declared per grid so its lines dissolve inside the frame (kit grid shader fade); visible-line margin proved on a full-res still per chunk.
- Apply: sets.json speed grid instance size/extent; kit grid_asset dissolve.
- Evidence: work/u4-camera-framing-audit/README.md
### OG-7
- Source: U4-ORIGIN-GRID-PULSE-AUDIT (7)
- Finding: Speed grid shrinks while on (principal 0.36, parallel 0.48 by f617).
- **Decision:** No shrink while on: the reference grid keeps one size (world-space rule, nothing resized to fit the camera); size set from the start to what it must cover.
- Apply: sets.json grid instance: constant size, no scale keys between appear and leave.
- Evidence: work/u4-origin-grid-pulse-audit/README.md
### GA-3 [unit-wide]
- Source: U4-GRID-ARROW-WORLD-AUDIT (3) + U4-G9-SUSP
- Finding: Hub/slant exact in source; grid line geometry inside mesh unseen.
- **Decision:** Grid parented to the same root as the shafts it serves (one transform source); hub and slant numbers judged on the built scene with the existing Unit 3 grid compare.
- Apply: Kit grid instance at hub point; existing compare_gen check.
- Evidence: work/u4-grid-arrow-world-audit/README.md
### CC-1
- Source: U4-CARD-CLEARANCE-AUDIT (1) + FA-J28 + U4-G11-CARD-EARLY
- Finding: Speedboat card covers yacht head (worst -12.2 px f136-216), yacht pin, hovercraft head, galleon pin; early flight f16-58 crosses yacht/hovercraft pins/heads (worst -33 px f37).
- **Decision:** Move, not declare: the speedboat card's landing spot and flight route are chosen by clearance search over all heads/pins (>= 8 px settled, no crossing in flight).
- Apply: boats_map speedboat card offset as Delta Transform from the search; route arc in kit motion.py.
- Evidence: work/u4-card-clearance-audit/README.md + pairs.csv
### CC-2
- Source: U4-CARD-CLEARANCE-AUDIT (2) + U4-G11-OWNCARD
- Finding: Own-head clearance under 8 px: longship 5.1 px f602-1858, houseboat 5.0 px f84-137.
- **Decision:** Nudge card offsets to >= 8 px (layout fix).
- Apply: boats_map card Delta Transform offsets.
- Evidence: work/u4-card-clearance-audit/README.md
### U4-G11-MODEL
- Source: U4-G11-MODEL (superseded)
- Finding: Speedboat model crosses carrack/galleon heads/pins while moving f216-221 (-21 px).
- **Decision:** Reroute: the model's arc height/route chosen by clearance search so it passes clear.
- Apply: kit motion.py route keys (sparse).
- Evidence: work/u4-card-clearance-audit/README.md
### RD-J28
- Source: RD-J28 (superseded)
- Finding: Speedboat card lift uses per-frame bump keys.
- **Decision:** 3-4 sparse eased delta_location keys; pin stays (NE-2).
- Apply: anim.json speedboat card: sparse keys.
- Evidence: ops jobs.json RD-J28
### CF-2
- Source: U4-CAMERA-FRAMING-AUDIT (2)
- Finding: Tight settled: Parallel to size.001 3.5 px; Photo rim 22.7 px f715-782.
- **Decision:** Grid line: covered by OG-6 dissolve. Photo rim 22.7 px: accept (photo is meant to fill the frame).
- Apply: Declared in intended-differences.json for the photo.
- Evidence: work/u4-camera-framing-audit/README.md
### CF-WS [unit-wide]
- Source: U4-CAMERA-FRAMING-AUDIT
- Finding: 580 objects OUT from f1 = workshop set beyond frame.
- **Decision:** By design; not chased.
- Apply: none.
- Evidence: work/u4-camera-framing-audit/README.md
### CM-1 [unit-wide]
- Source: U4-CAMERA-MOTION-AUDIT (1)(2)(4)
- Finding: Camera: opening swing f2-96 under B036, hold f96-1843, end rush; level, lens 35, no zoom.
- **Decision:** Keep: swing and rush are the only moves; hold pose kept exactly; roll level, lens 35, shift 0.
- Apply: camera.json rig from dump; data lens 35 sensor 36 clip 0.1/1000 shift 0.
- Evidence: work/u4-camera-motion-audit/README.md
### CO-1 [unit-wide]
- Source: U4-CONTINUITY-AUDIT (1)
- Finding: Join 3->4: camera/workshop/light deltas 0.
- **Decision:** GEN starts from Unit 3 end camera/workshop/light exactly.
- Apply: camera.json key 1 = Unit 3 GEN end pose; linked set.
- Evidence: work/u4-continuity-audit/README.md
### CO-3
- Source: U4-CONTINUITY-AUDIT (3)
- Finding: Arrows at f1: 51 common all jump, 18 vanish, 14 appear.
- **Decision:** Frame 1 arrow state equals Unit 3 end, then animates to the tray state (no jump inside one continuous shot).
- Apply: arrows/boats_map key 1 from Unit 3 GEN end; eased transition keys in the first beat.
- Evidence: work/u4-continuity-audit/README.md + join.csv
### CO-4
- Source: U4-CONTINUITY-AUDIT (4)
- Finding: 21 cards jump scale at join (ratio 0.82-0.95).
- **Decision:** Card scale at f1 equals Unit 3 end; card size from kit label builder matches it (SC-3), so no settle needed.
- Apply: Kit labels.py same px as Unit 3.
- Evidence: work/u4-continuity-audit/README.md
### CO-5
- Source: U4-CONTINUITY-AUDIT (5)
- Finding: Tray divisions at f1.
- **Decision:** Continue the Unit 3 tray grid at f1 (same instance transform), leave per GA-2; speed members wait for B037 (SO-1).
- Apply: sets.json tray grid instance = Unit 3 grid transform.
- Evidence: work/u4-continuity-audit/README.md
### CO-6 [unit-wide]
- Source: U4-CONTINUITY-AUDIT (6)(7)
- Finding: Pins jump alone; renamed arrowheads.
- **Decision:** Map/porcelain pins parented to move with their arrows; names stable across the join, arrowheads one family.
- Apply: layout.json parenting; kit naming.
- Evidence: work/u4-continuity-audit/README.md
### SC-1 [unit-wide]
- Source: U4-SCENE-SCALE-AUDIT (1)(4)(7)
- Finding: Workshop ratio 1.0000; arrow world proportion holds; unit scale settings absent.
- **Decision:** Linked set at locked scale; arrow thickness world-constant; unit system METRIC scale 1.0 set explicitly.
- Apply: render.json/scene fields unit_system METRIC scale_length 1.0.
- Evidence: work/u4-scene-scale-audit/README.md
### SC-2 [unit-wide]
- Source: U4-SCENE-SCALE-AUDIT (2)
- Finding: Fleet Speedboat 1.37x, Houseboat 1.34x the locked fleet scale; Cutter/Houseboat.001 new.
- **Decision:** Match the locked fleet scale (same asset, same size film-wide; focus is shown by colour, not size). Cutter built at the same fleet scale.
- Apply: assets fleet models scale = locked fleet scale.
- Evidence: work/u4-scene-scale-audit/README.md + scale.csv
### SC-3 [unit-wide]
- Source: U4-SCENE-SCALE-AUDIT (3)(5)(8)
- Finding: Card Rim/Glaze pairs 0.82-0.95 per-boat rig scale; focus ring/pin 1.53-1.69; readout/photo/ink diffs.
- **Decision:** Cards from kit label builder per boat, label px proved, no rig scale; focus ring/pin size = emphasis only while named, else matched; readout/ink sizes from label standard (LB-5).
- Apply: Kit labels.py; boats_map focus ring scale keys only at naming words.
- Evidence: work/u4-scene-scale-audit/README.md
### BC-1 [unit-wide]
- Source: U4-BOAT-COLOUR-AUDIT (1)
- Finding: Focus pair persists while one/no boat is discussed (B036 before named, B038 houseboat, B044-B047 cutter, B048, B042 from f938).
- **Decision:** Remap: a boat is focus colour only while narration discusses it; otherwise context colour.
- Apply: boats_map colour keys from Words alignment word frames per beat.
- Evidence: work/u4-boat-colour-audit/README.md + beats.csv
### BC-2 [unit-wide]
- Source: U4-BOAT-COLOUR-AUDIT (2)
- Finding: Tablet cream dimming does not follow focus.
- **Decision:** Sync: tablet full-cream exactly when its boat is focus.
- Apply: boats_map tablet keys follow focus keys.
- Evidence: work/u4-boat-colour-audit/README.md
### BC-3 [unit-wide]
- Source: U4-BOAT-COLOUR-AUDIT (3)
- Finding: Fleet hull paints near reserved axis colours (dE 6.6-14.9).
- **Decision:** Declare model paint exempt: the reserved axis colour governs marks (axes, labels, arrows, cards), all PASS; hull paint is model surface and the same fleet assets are used film-wide.
- Apply: intended-differences.json note; boat-map materials unchanged.
- Evidence: work/u4-boat-colour-audit/README.md
### BC-4
- Source: U4-BOAT-COLOUR-AUDIT (4)
- Finding: B039 'every vessel' and B041 question have no focus boat.
- **Decision:** Declare: no single boat is discussed there; no focus added.
- Apply: none.
- Evidence: work/u4-boat-colour-audit/README.md
### PA-1 [unit-wide]
- Source: U4-PAUSE-RETIME-AUDIT-2
- Finding: B036->B037 pause 1.81 s, over the idea bound 1.1-1.5 s.
- **Decision:** Trim to 1.50 s: -9 frames (14,400 samples) at cut point P=119 (drop frames 120-128, 1962 basis). Route: spec is built and compared on the 1962 basis (compare vs v3 dump unchanged, frame f vs f); then kit/retime_scene.py --pauses '[[119,-9],[1290,-3]]' (PA-3 included) runs on a COPY of each built chunk blend, and drafts/assembly use the copy. No render.json scene_props entry (build_unit only stores it, nothing retimes). Voice wav cut at the same frames (samples 190,400-204,800, measured digital silence -240 dBFS, 0.95 s after B036 offset / 0.56 s before B037 onset); sound.json pauses [[119,-9],[1290,-3]]. Why P=119: v3 has NO strictly still 10-frame span in f97-133 (camera constant from f98 and presence/colour unchanged, but objects move every frame); speed-grid members move there in v3 but SO-1 delays them to >= f143 in GEN; of the rest, P=119 gives the smallest jump between kept frames 119 and 129: 1.06 px origin (speedboat label ink) and 1.0% scale (Arrowhead.003); P 115-122 all <= 3.2 px, P >= 123 picks up B038 Plumb line and the rise. GEN dump re-proves strict stillness over 119..129 (no visible matrix/colour/presence change, camera constant) with work/u4-gen-inputs-2/movers.py + cut_jump.py on the GEN dump; if not still there, P is re-picked inside f97-133 (P+9 <= 142) from the GEN dump by the same script before the retime. Lengths after both trims: unit 1962 -> 1950 frames (65.0 s; 1953 if only PA-1); chunks after retime C1 1-671, C2 672-1286, C3 1287-1950 (C1 1-680 / C2 681-1298 / C3 1299-1962 on the build basis); every-3rd-frame draft grid on the retimed basis. Music per MU.
- Apply: kit/retime_scene.py --pauses '[[119,-9],[1290,-3]]' --expect 1950 on a copy of each built chunk blend (after the 1962-basis compare); audio.py voice cut at the same frames; sound.json pauses [[119,-9],[1290,-3]]; no render.json scene_props.
- Evidence: work/u4-pause-retime-audit-2/pauses.csv row 2; work/u4-gen-inputs-2/cut_jump.log (P 96-133), pa1-movers.log, pa1-measure.log, cut_jump-known-bad.log (planted 0.05 u move caught for P 115-124)
### PA-5 [unit-wide]
- Source: U4-PAUSE-RETIME-AUDIT-2
- Finding: Under-range inter-beat 0.84-1.03 s x5; intra-take sentence gaps 0.37-0.46 s x7.
- **Decision:** Keep (named not defects; inside one take or visual runs under narration). Unit 3 precedent is not cited for any over-bound pause.
- Apply: none.
- Evidence: work/u4-pause-retime-audit-2/README.md
### MU [unit-wide]
- Source: U4-MUSIC-AUDIT
- Finding: Clean bed clean-music/units/u4-clean-bed.wav, one continuous run from sample 8574735; shutter separate.
- **Decision:** Music = that bed only, one continuous run, volume only; join 3->4 seamless. Length changes (PA-1 -9 f, PA-3 -3 f): bed re-cut as one continuous run from in-point 8574735 to the new unit length 1950 frames (3,120,000 samples, 65.0 s; shorter end, never stretched); Unit 5 bed in-point moves 19,200 samples earlier so it continues where Unit 4 is cut, Unit 5 offsets in joined films -0.4 s (-12 frames); re-run work/u4-music-audit/audit.py. Never stretch/loop/splice; old beds never used.
- Apply: sound.json mix: bed path + in-point; effects track separate.
- Evidence: work/u4-music-audit/README.md + files.csv
### AU [unit-wide]
- Source: U4-VOICE-PLACEMENT-AUDIT (1)(4) + U4-AUDIO-LEVELS-AUDIT + U4-TRANSCRIPT-WORDING-AUDIT (1)(4)
- Finding: Voice 13/13 beats PASS; levels PASS (peak -1.67 dB); 13 beats word-for-word.
- **Decision:** GEN audio exactly u4-v2-voice.wav + u4-v2-effects.wav + u4-clean-bed.wav, summed gain 1.0, no limiter/normalise/duck, voice on retimed beat frames; narration = locked B036-B048 lines (Unit 3-end duplicate B036 'You guessed it again.' and B035.1 never carried); levels and onset offsets re-measured by the existing assembly checks after retime.
- Apply: sound.json strips/mix; audio.py.
- Evidence: work/u4-voice-placement-audit/README.md ; work/u4-audio-levels-audit/README.md
### VP-2
- Source: U4-VOICE-PLACEMENT-AUDIT (2)
- Finding: First-beat lead-in 11.4 frames.
- **Decision:** Declare as the unit-opening lead (camera swing starts under it); rest of bed does not move.
- Apply: intended-differences.json.
- Evidence: work/u4-voice-placement-audit/README.md
### RS-0 [unit-wide]
- Source: U4-RENDER-SETTINGS-AUDIT + RD-U4-NATIVE + U4-WORLD-AUDIT
- Finding: Source already matches kit render preset; dump-absent keys; world black nodeless.
- **Decision:** Native Cycles for all frames via kit/render_preset (built, not inherited), drafts every 3rd frame 40% samples 1; threads 2, Blackman-Harris, Rec709, Standard/None/0/1; world Atelier black, no nodes.
- Apply: render.json preset kit/render_preset.PRESET; render_preset.check at build.
- Evidence: work/u4-render-settings-audit/README.md
### RS-2 [unit-wide]
- Source: U4-RENDER-SETTINGS-AUDIT (2) + U4-COMPOSITOR-AUDIT + U4-VIEWLAYER-AUDIT(-2) + U4-COLLECTION-VISIBILITY-AUDIT (2)
- Finding: Second view layer 'Under the prints' mixed at Fac 0.0 (dead); Dissolve/Printed pair never reaches output.
- **Decision:** Drop the dead layer and the compositor (same picture): one view layer, compositor off, as locked Unit 3 GEN. Dissolve | linked surfaces (drawn 0 on the output layer) drop with it.
- Apply: render.json view_layers ['ViewLayer'], compositor False.
- Evidence: work/u4-compositor-audit/README.md
### RS-3 [unit-wide]
- Source: U4-RENDER-SETTINGS-AUDIT (3)
- Finding: light_tree False (preset silent; U1 GEN True, U2-U4 False).
- **Decision:** Unit 4 sets light_tree False explicitly (matches source and U2-U3; one sun, bounces 0). Film-wide preset key is a between-units job (pipeline freeze).
- Apply: render.json cycles light_tree False.
- Evidence: work/u4-render-settings-audit/README.md
### FO-1 [unit-wide]
- Source: U4-FONT-AUDIT (1)(5)(6)
- Finding: Label fonts pass; fonts packed local; bold/italic slots Bfont.
- **Decision:** Fonts load from kit/fonts (one home); all four slots set to the contract font.
- Apply: Kit labels.py font loading.
- Evidence: work/u4-font-audit/README.md
### ML [unit-wide]
- Source: U4-MATERIAL-LOOK-AUDIT + U4-LIGHTING-SHADOW-AUDIT
- Finding: Materials PASS; 224 local copies; 18 identical Grid copies; phosphor default grey; one sun PASS.
- **Decision:** Boat-map/grid materials generated by the kit (one shared grid material), phosphor emission explicit, set linked; only the linked set's one sun; emissive props look-only; leader threads shadow off; fleet boat shapes cast shadows like Unit 3.
- Apply: look.json from kit; leaders shadow False.
- Evidence: work/u4-material-look-audit/README.md ; work/u4-lighting-shadow-audit/README.md
### OC [unit-wide]
- Source: U4-OCCLUSION-AUDIT
- Finding: No boat occlusion episodes; 3 grid-line/card-edge touches (cover <= 0.019).
- **Decision:** No fix: objects keep real world positions (grid plane below cards).
- Apply: none.
- Evidence: work/u4-occlusion-audit/README.md
### INV [unit-wide]
- Source: U4-DRAWN-INVENTORY-AUDIT + U4-ANIMATION-CHANNEL-AUDIT + U4-PARENT-STRUCTURE-AUDIT + U4-CONSTRAINT-AUDIT + U4-DRIVER-AUDIT
- Finding: PASS-CARRY 1354; never-drawn 156; NONFINITE 6; constant-keyed 546; orphan 133; delta-loc 9/delta-scale 5; constraints 0; drivers 0.
- **Decision:** Carry PASS-CARRY only; never-drawn/NONFINITE/orphan families dropped by name; constant keys become static values; delta-loc/scale folded into loc/scale; placement parent-only (kit leaders STRETCH_TO only); no drivers/NLA.
- Apply: layout.json/anim.json from the dump through the Unit 3 extract tools; intended-differences.json dropped families.
- Evidence: work/u4-drawn-inventory-audit/README.md
### TS [unit-wide]
- Source: U4-TEXT-SPELLING-AUDIT
- Finding: 193 texts PASS; zero-padded pair 2; boat labels houseboat/speedboat 2 rows vs 3.
- **Decision:** Boat labels generated from the kit boat list; readouts single-digit like Unit 3 [6, 2] (zero-padded pair rebuilt); spaced cover print and solid title stay distinct.
- Apply: Kit labels.py lists.
- Evidence: work/u4-text-spelling-audit/README.md
### RS-1-DOF [unit-wide] (TASTE, recommended applied)
- Source: U4-RENDER-SETTINGS-AUDIT (1) + U4-CAMERA-DATA-AUDIT (3) + U4-01
- Finding: Camera depth of field on, aperture animated (5 keys f1-1893, f-stop 0.64-64), focus 4.0-6.1 m; locked Units 1-3 have it off.
- **Decision:** Recommended and applied: depth of field OFF, aperture/focus keys dropped (matches locked Units 1-3 and the render contract). Hadi may reverse after watching.
- Apply: camera.json data dof False; no dof.* channels in anim.json.
- Evidence: work/u4-render-settings-audit/README.md ; work/u4-camera-data-audit/README.md
- Question for Hadi: Unit 4, from the very start (0:00) to about 0:03, while I say "We need a third number, pointing straight up from the tray." On screen the camera swings down from the top view of the tray to a low view across it. In the old Unit 4 the focus also pulled during this swing, so the far workshop and some boats went soft and then sharpened, and the focus kept shifting a little through the unit. Option A: no focus blur at all, everything sharp the whole time, exactly like Units 1 to 3. Option B: keep the focus pull, a soft background that sharpens as the camera settles. I recommend A: Units 1 to 3 are all sharp, so the film looks the same throughout, and blur would hide the small labels on a phone. The draft is built with A.
### U4-02 [unit-wide] (TASTE, recommended applied)
- Source: U4-02 (old inventory) + U4-LABEL-STANDARD-AUDIT
- Finding: Old inventory asked label style (capital Oswald plaques vs lowercase Lora; 16 vs 24 px).
- **Decision:** Recommended and applied: the approved style B label standard (Hadi Dec 23, 16:30): axis names CAPITALS 16 px in the axis colour, boat names lowercase ~20 px dark ink, readouts >= 24 px. Already answered by Hadi; do not send unless he reopens it.
- Apply: Kit labels.py style B (LB-1..5).
- Evidence: work/u4-label-standard-audit/README.md
- Question for Hadi (already answered, do not send): Unit 4, whole unit. The boat name tags and axis names follow the label style you approved on December 23: axis names in capitals at 16 pixels in the axis colour, boat names in lowercase at about 20 pixels in dark ink, number readouts at 24 pixels or more. The old Unit 4 used capital Oswald plaques for boat names. Option A: the approved style, the same as Units 1 to 3. Option B: the old capital plaques for this unit only. I recommend A, one style for the whole film. The draft uses A.
### FO-4 [unit-wide]
- Source: U4-FONT-AUDIT (4)
- Finding: Prop lettering 76 rows builtin Bfont (keyboard, dictionary cover).
- **Decision:** Props from the linked set keep the set's lettering (shared, locked in Units 1-3); unit-local prop lettering rebuilt in kit fonts.
- Apply: Kit fonts for unit-local props.
- Evidence: work/u4-font-audit/README.md
### DB-COLL [unit-wide]
- Source: U4-COLLECTION-VISIBILITY-AUDIT
- Finding: 19 collections; empty 03.01/03.03; root_only 6; 06/07/08 low-drawn.
- **Decision:** Collections from the kit named list; empties dropped; photo rig, B046 | FOURTH underline, Indicator | FOURTH placed in named beat collections; members carried only if drawn. Dissolve/Printed split dropped with the dead layer (RS-2). No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: layout.json collections.
- Evidence: work/u4-collection-visibility-audit/README.md
### DB-MOD [unit-wide]
- Source: U4-MODIFIER-STACK-AUDIT
- Finding: Every stack BEVEL + WEIGHTED_NORMAL, all on; 21 never-drawn owners.
- **Decision:** Set members get theirs from the linked set; carried drawn objects keep BEVEL Roundover + WEIGHTED_NORMAL at measured widths; never-drawn 21/42 dropped. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: layout.json modifiers.
- Evidence: work/u4-modifier-stack-audit/README.md
### DB-DATA [unit-wide]
- Source: U4-DATABLOCK-AUDIT + U4-MESH-INTEGRITY-AUDIT + U4-CURVE-INTEGRITY-AUDIT + U4-SEQUENCER-AUDIT + U4-CUSTOM-PROPS-AUDIT + U4-SCENE-DATA-AUDIT
- Finding: All PASS; 34 shared meshes / 11 shared fonts with never-drawn clear-plate twins; packed photo/fonts; sequencer empty; 743 custom props; scene fields partly unrecorded.
- **Decision:** Datablocks created by the kit; clear-plate twins dropped, so no sharing; photo/fonts external (IMG, FO-1); sequencer strips 0, use_sequencer False, audio external mix; custom props dropped by name except those the builder reads (declared typed); scene fields declared: frames 1-1962 (retimed per PA), fps 30, METRIC 1.0, simplify off, preview off, one scene, markers regenerated from beats. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: render.json scene fields/markers; INDEX.json.
- Evidence: work/u4-datablock-audit/README.md
### DB-SK [unit-wide]
- Source: U4-SHAPEKEY-AUDIT (3)
- Finding: 7 owners with shape keys, none animated; dictionary leaves pressed, turning leaves drawn 0.
- **Decision:** Bake the end state (dictionary leaves pressed together), drop keys by name; turning leaves not carried. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: dictionary_rig.json static.
- Evidence: work/u4-shapekey-audit/README.md
### DB-CAM [unit-wide]
- Source: U4-CAMERA-DATA-AUDIT
- Finding: One camera identical to locked Unit 3 except DOF.
- **Decision:** One local camera at measured values (lens 35, sensor 36, PERSP, clip 0.1/1000, shift 0), dof per RS-1-DOF. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: camera.json data.
- Evidence: work/u4-camera-data-audit/README.md
### DB-ZERO [unit-wide]
- Source: U4-VERTEX-GROUP / UV (other meshes) / PARTICLE / COLOR-ATTRIBUTE / PHYSICS / GREASE-PENCIL / SPEAKER-SOUND / VOLUME / U4-ARMATURE-LATTICE-AUDIT + U4-ARMATURE-LATTICE-AUDIT-2 (metaball types BALL/CAPSULE/PLANE/ELLIPSOID/CUBE) / NODE-GROUP / PALETTE-BRUSH / MASK-TRACKING audits
- Finding: Source has none of these families (all PASS-NONE/UNRECORDED, zero recorded).
- **Decision:** Declared zero: the kit builds none (no vertex groups, no UV except Photo | Full frame, no particles, colour attributes, rigid bodies, grease pencil, speakers/sounds, volumes, armatures/lattices/metaballs, node groups, palettes/brushes, masks/clips); object colour white. Only library = kit/workshop_set.blend (+ kit grid asset). No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: INDEX.json declares these families zero.
- Evidence: work/u4-node-group-audit/README.md (and sibling audits)
### DB-TEXT [unit-wide]
- Source: U4-TEXT-SCRIPT-AUDIT + U4-WORKSPACE-SCREEN-AUDIT + U4-WORKSPACE-SCREEN-AUDIT-2 (4.3 field sets)
- Finding: 4 OFL licence texts, START HERE note, no scripts; workspaces/screens unrecorded.
- **Decision:** OFL licence texts travel with the kit fonts (declared); START HERE note dropped; use_module False, no handlers but the internal loader; factory-default workspaces/screens, use_pin_scene False. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: INDEX.json.
- Evidence: work/u4-text-script-audit/README.md
### DB-VL [unit-wide]
- Source: U4-VIEWLAYER-AUDIT + U4-VIEWLAYER-AUDIT-2 correction
- Finding: Two layers, second dead; pass flags unrecorded.
- **Decision:** One view layer 'ViewLayer' (RS-2), Combined pass only (use_pass_combined + z default), Window wash shadow catcher kept as in the linked set. No new gate in front of the film mid-unit (pipeline freeze, Hadi's yes Dec 25 21:19): the kit builds this family exactly as declared, the existing kit preflight/dry-run and Unit 3 film checks run; the audit's proposed 'GEN check re-proves' is archived to between-units job SYS-U4-DATA-FAMILY-CHECKS.
- Apply: render.json view_layers.
- Evidence: work/u4-viewlayer-audit-2/README.md
### SUPERSEDED-TRACE [unit-wide]
- Source: 14 superseded old-method U4 jobs
- Finding: Fix intents of FA-J28, RD-J16, RD-J28, RD-J30, RD-U4-NATIVE, RD-SET-U4, RD-C2C3, U4-G9-SUSP, U4-G10-DISS, U4-G11-PUSH, U4-G11-CARD-EARLY, U4-G11-PATROL, U4-G11-OWNCARD, U4-G11-MODEL must be carried.
- **Decision:** All 14 carried, none dropped: FA-J28 -> CC-1; RD-J16 -> RD-J16; RD-J28 -> RD-J28; RD-J30 -> PS-2; RD-U4-NATIVE -> RS-0; RD-SET-U4 -> WL-1 + SIGN; RD-C2C3 -> RD-C2C3; U4-G9-SUSP -> GA-3; U4-G10-DISS -> EX-2; U4-G11-PUSH -> CC-3-B; U4-G11-CARD-EARLY -> CC-1; U4-G11-PATROL -> U4-G11-PATROL; U4-G11-OWNCARD -> CC-2; U4-G11-MODEL -> U4-G11-MODEL.
- Apply: see the named rows.
- Evidence: ops jobs.json (status superseded)

## C2

### SO-2
- Source: U4-STORY-ORDER-AUDIT-3 (2)
- Finding: Photo viewfinder, 12 objects, drawn f682 before B040 'Let's keep a picture of this pattern, too' (f692).
- **Decision:** Delay: viewfinder enters on the B040 words (f692), not before.
- Apply: anim.json viewfinder family entrance shifted +10 f.
- Evidence: work/u4-story-order-audit/README.md
### CF-4
- Source: U4-CAMERA-FRAMING-AUDIT (4)
- Finding: Shutter blades OUT of frame f696-707.
- **Decision:** Declare: blades close in from the frame edges by design (shutter).
- Apply: intended-differences.json.
- Evidence: work/u4-camera-framing-audit/README.md
### VP-3
- Source: U4-VOICE-PLACEMENT-AUDIT (3)
- Finding: Shutter onset f698.03, +6.03 f after B040, same offset as locked Unit 3; old inventory suggested a +7 f photo snap shift.
- **Decision:** No photo shift; shutter stays locked to the flash (same as locked Unit 3). If the photo block ever moves, the shutter moves with it, never alone.
- Apply: sound.json effects track at source offset.
- Evidence: work/u4-voice-placement-audit/README.md
### BT-3
- Source: U4-BEAT-TIMING-AUDIT (3)
- Finding: Photo rim settles f718, word_end f717 (1 frame late).
- **Decision:** Settle by the word end: photo rim settle moved 1 frame earlier.
- Apply: anim.json photo rim last key -1 f.
- Evidence: work/u4-beat-timing-audit/README.md
### PS-2
- Source: U4-PARENT-STRUCTURE-AUDIT (2) + RD-J30
- Finding: Camera subtree 15 objects (B040, B040 | Photograph, Flash; viewfinder/photo/shutter children; Tag | 02, Ink | 02, 02 | enamel).
- **Decision:** Declared camera-relative photo apparatus, per locked Unit 3 B033/Flash precedent (a viewfinder belongs to the lens); no baked camera pose. Tag | 02 / Ink | 02 / 02 | enamel are the photo's print label and ride with the photograph.
- Apply: layout.json camera_parent list = these 15 by name; photo.json re-exposed from the GEN scene (IMG).
- Evidence: work/u4-parent-structure-audit/README.md
### IMG
- Source: U4-IMAGE-TEXTURE-AUDIT + U4-UV-AUDIT (2)
- Finding: One image: packed B040 photograph 1280x720, external file absent; Photo | Full frame UVMap.
- **Decision:** Re-expose the photograph from the GEN scene like locked Unit 3 (external file, existing path, draft and final exposures separate, sRGB/straight alpha declared); Photo | Full frame keeps its one UVMap, active_render, full-frame coordinates.
- Apply: photo.json (Unit 3 photo_apply.py pattern).
- Evidence: work/u4-image-texture-audit/README.md
### NE-3
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (3) + U4-BEAT-TIMING-AUDIT (5)
- Finding: B041 'Which two arrows still point almost the same way?' all still; B042 grows.
- **Decision:** Declare question stillness: the viewer is asked to look; no animation added. B042 grow-only is its motion.
- Apply: intended-differences.json.
- Evidence: work/u4-naming-emphasis-audit/README.md
### NE-4
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (4) + U4-TRANSCRIPT-WORDING-AUDIT (3)
- Finding: B043 cutter emphasised; houseboat still; size/history absent; speed still.
- **Decision:** Houseboat acknowledged on 'houseboat'; size, history and speed axes (kept on per NE-1) pulse once each on the words 'size, history, and speed'. Cutter emphasis starts at its spoken introduction (B042 'cutter'), not before.
- Apply: boats_map focus keys + kit pulse at word frames.
- Evidence: work/u4-naming-emphasis-audit/README.md
### NE-6 [unit-wide]
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (6)
- Finding: Colour emphasis not judgeable from dump.
- **Decision:** Judged on the built picture with the existing look census per chunk.
- Apply: kit/look_census.py on built chunk.
- Evidence: work/u4-naming-emphasis-audit/README.md
### RD-J16
- Source: RD-J16 (superseded)
- Finding: Cutter leader rod uses per-frame rod keys.
- **Decision:** Kit leader: STRETCH_TO to the model, no rod keys, model offset as Delta Transform; kept because 13 word labels are on screen (SO-5).
- Apply: leaders.json item via kit/leader_rig.py.
- Evidence: ops jobs.json RD-J16
### RD-C2C3
- Source: RD-C2C3 (superseded)
- Finding: Patrol glide and word lanes use per-frame keys.
- **Decision:** Sparse eased keys (3-4) for patrol glide to tip and word lanes; per-frame keys removed.
- Apply: anim.json sparse keys via kit/motion.py.
- Evidence: ops jobs.json RD-C2C3
### U4-G11-PATROL
- Source: U4-G11-PATROL (superseded)
- Finding: Cutter model settles over trireme pin/head f992-1021 (-26.8 px), touches houseboat pin and cutter head.
- **Decision:** Cutter model placement chosen by clearance search over all pins/heads (>= 8 px), as Delta Transform.
- Apply: boats_map cutter offset.
- Evidence: ops jobs.json U4-G11-PATROL; work/u4-card-clearance-audit/README.md
### NE-5
- Source: U4-NAMING-EMPHASIS-AUDIT-2 (5)
- Finding: B044 houseboat shape entrance (Fleet Houseboat.001 f1176).
- **Decision:** Confirmed intended: the shape is the acknowledgement of 'the houseboat was designed to be a home'.
- Apply: keep.
- Evidence: work/u4-naming-emphasis-audit/README.md
### PA-3
- Source: U4-PAUSE-RETIME-AUDIT-2
- Finding: B044->B045 1.71 s rhetorical (1.59 s with stricter onset).
- **Decision:** Measured now on the 1962 basis (u4-v2-voice.wav, 10 ms windows): speech offset 42.47 s, onset 44.17 s = 1.70 s (> 1.65 s). The audit's stricter 1.59 s ended the gap at an isolated 10 ms click at 42.57 s (-38.5 dBFS, ~20 dB under the B044 speech median -18.8 dBFS), not speech. Trim to 1.60 s: -3 frames (4,800 samples) at P=1290 (drop frames 1291-1293, 1962 basis), part of the one GEN edit list [[119,-9],[1290,-3]]. GEN edit list = NEW 1962-basis edits only (PA-1 and this); the old 1908-basis edits (1272-9, 1272-8, ...) are already baked into the 1962 basis and are never re-applied. Cut window strictly still in v3 (frames 1291-1294: 0 movers, 0 flips, camera constant); voice samples 2,064,000-2,068,800 digital silence. GEN dump re-proves stillness at 1290..1294 (NE-1 axis shrink ~f1300 must not fall inside it), else re-pick inside f1282-1300. B039->B040 1.65 s kept (within ~2 frames of the 1.6 s target).
- Apply: kit/retime_scene.py edit [1290,-3] in the same --pauses list as PA-1, on the chunk-blend copy (C2); audio.py voice cut at the same frames; music per MU.
- Evidence: work/u4-pause-retime-audit-2/pauses.csv rows 9, 15; work/u4-gen-inputs-2/pa3-measure.log, cut_jump-pa3.log, pa3-still.log

## C3

### U4-47 (TASTE, recommended applied)
- Source: U4-PAUSE-RETIME-AUDIT-2 (B047 intra-take) + U4-47
- Finding: Inside the B047 take, after the rhetorical question, silence is 1.62 s (the retime split the take in its own silence, +28 frames; original 0.66 s).
- **Decision:** Recommended and applied: keep about 1.6 s (researched pause after a rhetorical question).
- Apply: No edit: this ~1.6 s pause (the +28 f split, numbered f1685 on the old 1908 basis) already exists in the 1962 basis (u4-v2-voice.wav and the v3 dump; gap starts f1673 on the 1962 basis). It is NOT in the GEN edit list, which holds only new 1962-basis edits [[119,-9],[1290,-3]] (PA-1, PA-3); after those it sits at ~f1661.
- Evidence: work/u4-pause-retime-audit-2/README.md + pauses.csv row 21
- Question for Hadi: Unit 4, about 55 seconds in. I say "Where could its arrow go?", then silence, then "There's no direction left in this room that's perpendicular to all three." On screen the bracket SIZE, HISTORY, SPEED, question mark sits in the middle of the workshop. Both sentences come from one recorded take; originally the gap between them was two thirds of a second. Option A: a pause of about 1.6 seconds, the researched length after a rhetorical question, made by opening the gap in the take's own silence, no words cut. Option B: the original two-thirds of a second, one unbroken take. I recommend A: it gives the viewer a moment to try to answer, as the question asks. The draft uses A.
### CC-3-B (TASTE, recommended applied)
- Source: U4-CARD-CLEARANCE-AUDIT (3) + U4-CAMERA-FRAMING-AUDIT (3) + U4-EXIT-AUDIT-2 (5) + U4-TEXT-CARD-ORIENTATION-AUDIT (1) + U4-G11-PUSH
- Finding: End camera rush f1843-1962: 36 card fly-overs (34 in f1881-1919), boat labels turn edge-on f1894-1919 then pass behind the camera, readouts/indicators pop out.
- **Decision:** Recommended and applied: name cards, readouts and indicators shrink away (the same shrink as nearby cards) before the rush starts, finishing in the B047->B048 pause; boat shapes and the workshop stay and the camera flies past them (exit by camera, declared).
- Apply: kit/exits.py shrink for card/readout/indicator families ending before the rush start; intended-differences.json 'exit by camera' for boat shapes and set.
- Evidence: work/u4-card-clearance-audit/README.md + pairs.csv
- Question for Hadi: Unit 4, the last few seconds, about 1:01 to 1:05, while I say "Let's step inside the computer and look at our map another way." On screen the camera rushes forward across the tray toward the computer. In the old version the boat name cards stayed up, so for about one second the camera flew through them: cards slid over each other, turned edge-on and passed behind the lens. Option A: the name cards and number readouts shrink away just before the rush, the same way cards leave elsewhere, so the camera moves over clean boats and tray. Option B: keep the cards up and let the camera fly through them. I recommend A: nothing on screen is crossing or flipping, and the map is left behind as we go inside the computer. The draft uses A.
### SO-3
- Source: U4-STORY-ORDER-AUDIT-3 (3)
- Finding: Register 19 objects drawn f1305-1318 before B045 'Move it this way' (f1324).
- **Decision:** Delay: register builds on the B045 words (f1324).
- Apply: anim.json register family entrance shifted to 1324.
- Evidence: work/u4-story-order-audit/README.md
### SO-4
- Source: U4-STORY-ORDER-AUDIT-3 (4) + U4-BEAT-TIMING-AUDIT (2)
- Finding: Register highlights land before their words: size f1347-1356 vs 1363, history f1404-1413 vs 1415, speed f1453-1462 vs 1469.
- **Decision:** Land each highlight on its word: highlight entrance settles inside 'size' (1363), 'history' (1415), 'speed' (1469).
- Apply: anim.json highlight entrances shifted to the word frames.
- Evidence: work/u4-story-order-audit/README.md
### AR-1
- Source: U4-ARROW-STANDARD-AUDIT-2 (1)
- Finding: Register size/speed heads ratio 6.40 (history 8.27).
- **Decision:** Rebuild the trio at kit proportion (8.5x, base 0.80x), all three identical.
- Apply: arrows via kit head_dims.
- Evidence: work/u4-arrow-standard-audit-2/README.md
### AR-2
- Source: U4-ARROW-STANDARD-AUDIT-2 (2)
- Finding: B045 highlights: size/speed head ratio 7.25 vs highlight rod; history highlight has no head.
- **Decision:** Trio consistent: every highlight carries a head computed by the kit from the highlight rod (history gains one like its siblings).
- Apply: kit head_dims(highlight shaft_d) for B045 | Highlight family.
- Evidence: work/u4-arrow-standard-audit-2/README.md
### EX-4
- Source: U4-EXIT-AUDIT-2 (4)
- Finding: Speed axis pops while its indicators shrink (f1325-1387).
- **Decision:** Speed axis shrinks with its indicators.
- Apply: kit/exits.py.
- Evidence: work/u4-exit-audit-2/README.md
### OG-3
- Source: U4-ORIGIN-GRID-PULSE-AUDIT (3)
- Finding: Z spindle leaves at B045 (f1325) while the speed plane stays to f1801.
- **Decision:** Keep Z with its plane: the speed axis stays as long as the reference plane and both leave together.
- Apply: Z leave = plane leave.
- Evidence: work/u4-origin-grid-pulse-audit/README.md
### EX-2
- Source: U4-EXIT-AUDIT-2 (2) + U4-G10-DISS
- Finding: Grid exits mixed (f527-617 shrink 43 vs staggered pop 46; f1801 pop 36 vs shrink 2); old dissolve started inside the narration subject window.
- **Decision:** One exit for the whole grid, all members together (uniform shrink), once; the f527-617 partial shrink is removed (OG-7). Grid + Z leave in the B047->B048 pause, after B047's words end and before the rush.
- Apply: sets.json speed grid leave window = B047 speech end .. B048 onset.
- Evidence: work/u4-exit-audit-2/README.md
### EX-7
- Source: U4-EXIT-AUDIT-2 (7)
- Finding: Long exits: houseboat assembly shrink 523 f (f1293-1816), slot digit partial shrink 214 f (f20-234); 15 beat overruns are these.
- **Decision:** No slow creep: hold full size, then a ~16-frame shrink at the real exit; an intermediate size change is kept only where narration names it.
- Apply: kit/exits.py; anim.json scale keys replaced.
- Evidence: work/u4-exit-audit-2/README.md + exits.csv
### LB-4
- Source: U4-LABEL-STANDARD-AUDIT (4)
- Finding: Register axis labels settled 23.0 px.
- **Decision:** Normalise to the axis standard 16 px capitals (video-agnostic, same film-wide).
- Apply: Kit labels.py axis role.
- Evidence: work/u4-label-standard-audit/README.md
### BT-2 [unit-wide]
- Source: U4-BEAT-TIMING-AUDIT (2)
- Finding: Lands before word: grid -80, FOURTH underline -62, highlights -2 x3, trial -2, phosphor -12.
- **Decision:** Grid fixed by SO-1, highlights by SO-4; FOURTH underline lands on 'fourth' (B046) and phosphor on its word; trial -2 f kept (under 0.1 s, inside sync tolerance).
- Apply: anim.json entrance shifts.
- Evidence: work/u4-beat-timing-audit/README.md + named.csv
### TW-3
- Source: U4-TRANSCRIPT-WORDING-AUDIT (3)
- Finding: 'purpose' (B044) is a new spoken term.
- **Decision:** Purpose/FOURTH emphasis not before B044 'purpose'.
- Apply: anim timings.
- Evidence: work/u4-transcript-wording-audit/README.md
### FO-3
- Source: U4-FONT-AUDIT (3)
- Finding: 'Ink | ?' Oswald f1594-1902 vs DM Mono readout punctuation.
- **Decision:** Declare: the '?' is the fourth slot in the bracket SIZE, HISTORY, SPEED, ? and takes the axis-name font like its neighbours.
- Apply: intended-differences.json.
- Evidence: work/u4-font-audit/README.md
### CM-3
- Source: U4-CAMERA-MOTION-AUDIT (3)
- Finding: Rush starts 4 f before B048; still moving at unit end (end_vel 0.0565).
- **Decision:** Rush starts on the B048 speech onset and eases to rest at f1962 (continuity-safe join to Unit 5).
- Apply: camera.json rig keys.
- Evidence: work/u4-camera-motion-audit/README.md
### WL-3
- Source: U4-WORKSHOP-LOOK-AUDIT (3) + U4-EXIT-AUDIT-2 (5)
- Finding: CRT housing family drawn 1949 of 1962.
- **Decision:** Exit by camera: the camera enters the computer; the housing stays drawn until the camera is past its screen plane, then leaves. Builder confirms on a full-res still that it is behind the lens when it leaves; if not, it stays drawn to the end.
- Apply: intended-differences.json 'exit by camera'.
- Evidence: work/u4-workshop-look-audit/README.md
### FO-2
- Source: U4-FONT-AUDIT (2)
- Finding: ENGLISH title Lora Bold CAPITALS, a third title treatment beside Fraunces WORDS / Oswald NUMBERS.
- **Decision:** Rebuild in Fraunces CAPITALS (it is a words title, same family as WORDS).
- Apply: Kit fonts.
- Evidence: work/u4-font-audit/README.md
### TC-5 [unit-wide]
- Source: U4-TEXT-CARD-ORIENTATION-AUDIT (5)
- Finding: NONFINITE duplicates B001 | LLM#2, B007 | Google#2.
- **Decision:** Never carried.
- Apply: dropped by name.
- Evidence: work/u4-text-card-orientation-audit/README.md

## Addendum — U4-REF-V5-DIFF (Dec 26, 2026): requirements from the watched v5 picture
The picture Hadi watched (Dec 24 20:24) was Unit-04-Ravi-v5.mp4 from Picture-04-Ravi-v5-C5.blend, not v3. Every-frame diff v3 vs v5: REF-V5-DIFF.md / ref-v5-diff.json. Three MUST-CARRY rows for U4-SPEC-MERGE (full rows: ref-v5-requirements.json):
- REFV5-1 (C1, unit-wide): cutter boats_map row = true map XY, angle_deg -60.5202, length 0.709 (v3 row -62.51283/0.80095 is radial()-compensated).
- REFV5-2 (C1): Word | speedboat f1-60 uses the CC-1 kit route; the v3 f14-17 snap (0.0609 u/frame x4) is not carried.
  - Proof rule (U4-REF-V5-DIFF-2, replaces the withdrawn "2x both neighbours" rule, which passed v3): Word | speedboat (+ Rim/Glaze) world translation f13-60, max |p[f+1]-2p[f]+p[f-1]| <= 0.02 u/frame^2 (also bounds |step[f]-step[f-1]|). Run on the GEN dump, from PROJ: `python3 work/u4-ref-v5-diff-2/refv5_2_check.py --dump <GEN dump dir> --label <label> --json <out.json>` (exit 0 PASS / 1 FAIL / 2 input error). v3 FAILS 0.0631 @f17 (step change 0.0609 @f14); v5 PASSES 0.0075 @f48 (0.0054 @f50); a CC-1 eased launch of 1.1 u over 20 frames gives 0.0149 (selftest).
- REFV5-3 (C2): B040 | Photograph + Photo children are world objects per print-world; removed from the PS-2 camera_parent list.
