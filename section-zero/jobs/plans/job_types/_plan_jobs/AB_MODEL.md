# A/B model — where variants live and each job type's role

Ravi, 2026-12-15 21:10 EST. Asked by Hadi 21:07: "from now on all jobs must be considered in terms of their role toward A/B testing and how they impact it." Proposal for the leads; no type or checker is changed by this file. Owners apply their own rows (owner-first), then `ab_role` becomes a required field.

Sources: Hadi 2026-12-11 21:29 (a beat/unit holds coexisting versions, each with its own audio/transcript/caption/visual layer; the final decision keeps one, or both in sequence), 23:02 (A/B picks never block; the default plays until he answers), 22:23 (player fork circles A/B/C, default countdown, rejoin); standard T1 (locked words change only as A/B alternates); ~/AGENTS.md (one file per unit; audio is the only stored time; A/B starts only at AB-SPEC with a Hadi prompt ref); ab/*.md at head (AB-SPEC v3, AB-BUILD v10, AB-FORK v4, AB-PICK v10, AB-RETIRE v6).

## 1. Where a variant lives

**One place, named by an explicit pointer, never discovered.** A variant set lives inside the compartment it changes:

- unit-level: `/unit/variants[]` in that unit's own file (the lock-guard in UNIT-FINAL100 already allows writes there after the 100 stamp);
- video-level (e.g. the one music track): `/video/variants[]` in video.json.

**The scene is the A/B unit; the beat is where the variation is defined** (Hadi 2026-12-15 21:35, supersedes the beat-span draft). Every change (words, take, caption, visual) is made in a beat, because the beat is where everything is defined at the atomic scale. Any beat variation automatically makes its containing scene the A/B unit: the fork opens at the scene's start and rejoins at the next scene. A variant may also change the beat count inside that scene: duplicate a beat, split one beat into a list of beats, or add one. The player draws the fork circles per scene.

Shape of one set:

```
{ "set_id": "<AB-SPEC instance id>", "spec_ref": "<spec file>@<sha>", "hadi_ref": "<message id>",
  "scene_id": "<scene id>",          // the A/B unit; fork = scene start, rejoin = next scene
  "default": "base",
  "alts": [ { "id": "B", "label": "<short>",
              "beats": [ "B057",                                  // unchanged base beat, by id
                         {"id": "B058~B", "from": "B058", "overrides": {"audio/take": ...}},   // edited copy
                         {"id": "B058~B.2", "new": {...}} ] } ],  // split or added beat
  "outcome": "open" | "keep-base" | "keep:<alt id>" | "sequence:<order>" }
```

Each alternative is the scene's ordered beat list: a plain id reuses the base beat as is (base edits flow in), an object is an alternative beat that names its base (`from`) and stores only what differs, or a new beat. Alternative beat ids derive from the base id plus the alt id, so they never collide with base ids. Timing stays inside the scene: audio is the only stored time, the alternative's own takes set its length, and the next scene starts after whichever version played. Scenes and their ids never fork; beats inside a forked scene do.

Why this and not a second file:
- **One file per unit holds.** A whole-file fork copy (AB-FORK v4 today) is a second copy of the unit; it drifts the moment any base job edits outside the pointer. An override carries only what differs, so every base change flows into every alt automatically.
- **Names, not positions.** Overrides address beats/scenes by their `id` field, never by array index (`/unit/beats/3` silently retargets when a beat is inserted). Same rule Hadi set for unit names: identity comes from the JSON field.
- **Timing re-computes.** An alt that swaps the take swaps its words too; visuals anchored to words or beat ends inside the forked scene re-time by calculation, and everything after the rejoin is untouched because anchors are relative within the unit.
- **The player reads one place** to draw the circles; the default plays when Hadi doesn't tap, so nothing waits on a pick.

**Refusals (checker rules, JSON-CHECK + UNIT-CREATE):**
- two unit files with the same `unit.id`, or two video.json pointers to one unit id → refused, never read as A/B;
- a variant set without `spec_ref` to a DONE AB-SPEC with `hadi_ref` → refused;
- an alternative beat whose `from` is not a beat of the set's scene, or at an id that doesn't exist → refused;
- a file named like a version (`-v2`, `_alt`, `B.json`) is never read as a variant; only `/unit/variants` and `/video/variants` are.

Structure: unit and scene ids/containers are base only. Inside a forked scene an alternative may hold a different number of beats (Hadi 21:35); refused: an alternative beat list that reaches outside its scene, two open sets on one scene, or an alt beat id equal to a base id.

## 2. A job's A/B role

Every type declares two front-matter fields:

- `ab_role`:
  - **none** — never touches variant data. Runs on base.
  - **initiator** — opens a variant set. **AB-SPEC only**, Hadi prompt ref required. No other job may create a second version by itself.
  - **variant-scoped** — minted once per scope; when `scope.variant = <set_id>/<alt_id>` is set it reads base + that alt and writes only into that alt's overrides (or registers a new asset id tagged with set+alt); with no variant in scope it is an ordinary base job.
  - **resolver** — closes a set: AB-PICK (decides) and AB-RETIRE (applies).
- `ab_existing` — what happens when the job runs and its output already exists:
  - **refuse** — same source sha: refuse (do_not_pick). A new source sha replaces the output and OPS-INSTANCE-CREATE invalidates dependents in one fan-out.
  - **replace** — the job's purpose is to supersede (next version in a chain, re-sync, schema); the current pointer names the newest; dependents invalidated. Never a parallel copy.
  - **fork** — variant-scoped write into one alt entry; refuse if that alt already holds a value at the same `at`.
  - **record** — writes only its own verdict/record; never film data.
  - **refuse-if-open** — refuse while any variant set in its scope is `open` (delivery: the published film is decided).

## 3. Which layers fork, and how a fork travels

| Layer | Forks? | How |
|---|---|---|
| Transcript wording | yes | alt beat text inside the forked scene (T1); written by TX-AMEND alternate mode inside an AB-SPEC fork |
| Audio (take, words, pauses) | yes | follows the alt wording: new take file per alt, onsets, link, pauses as overrides |
| Assets (image, clip, model, SFX, music) | yes | a new asset id per alt, registry tags set+alt; base asset never overwritten |
| JSON values (visual layer, choreo, timing offsets, scene setting) | yes | overrides at id pointers |
| Structure (unit/scene/beat ids) | no | base only |
| Unit PDF | no | the PDF is the stamped story contract, one per unit; alternatives are tested in the player. A winning alt that changes the story re-enters through PDF-APPLY as the next version |
| Live / capture / publish | no | live carries open sets intact (fork circles); capture and publish refuse open sets |

**Propagation.** When a set opens upstream (e.g. alt wording for one beat), OPS-INSTANCE-CREATE mints the downstream variant-scoped chain per alt with `scope.variant`: AUD-VOICE-TAKE → AUD-WORD-ONSETS → BEAT-AUDIO-LINK → UNIT-AUDIO-FEEL, then JSON-CHECK on that alt (anchors in the forked scene resolve). Base jobs never wait on alts. A base change inside a forked scene invalidates the alt jobs that read it (same fan-out as any source sha change).

**Resolve.** AB-PICK records one of three outcomes (Hadi 12-11: keep one, or both in sequence): keep-base (AB-RETIRE archives the alts), keep-alt (AB-RETIRE writes the alt's overrides into base, then archives the set), sequence-both (a structure change to base: the scene is played twice in order, minted as a base edit with invalidation). Dependents built on losers are invalidated.

## 4. Test evidence is not a variant

The two leads' first-run outputs of the same job on the same input sit in their own instance folders (`job_instances/<TYPE>-<scope>-<lead>/`). They are evidence that the job's text is unambiguous. Nothing reads them as variants, nothing points to them from video.json or a unit file, and no AB-SPEC is ever minted from them. Where they differ, the difference is a type finding, fixed in the type; the canonical output for real production is the run after the fix, when both agree.

## 5. Flags: current text that could create or break a variant implicitly

| # | Type (owner, version) | Line | Problem | Proposed fix |
|---|---|---|---|---|
| F1 | TX-AMEND (Noema, v7) | output L19, body L60: "approved lines applied as A/B alternate (mode alternate…)" | Opens an alternate of locked words with only a hadi_ref, no AB-SPEC: an implicit initiator. | Alternate mode only with a DONE AB-SPEC naming the scene_id; writes the alt's text override. Unlock mode stays (replace base + invalidate). |
| F2 | AB-FORK (Noema, v4) | step 2 L63: "Fork = byte copy of <base_file> to <fork_file>" | A second whole copy of the unit; drifts from base. And no type writes the pointer that makes a fork reachable: `pointer_file` appears only in AB-RETIRE (which removes pointers). | Fork writes one alt entry in `/unit/variants` (overrides only). That entry is the pointer; AB-RETIRE removes it. |
| F3 | AB-SPEC (Noema, v3) L63 + AB-FORK L63 | pointer regex `/unit/beats or scenes/<digits>` | Array index, not id: inserting a beat retargets the variant silently. | Set keys on `scene_id` only (Hadi 21:35); alt beats address by beat id inside that scene, never a free beat span or array index; checker resolves by id. |
| F4 | UNIT-FINAL100 (Ravi, v6) | L104: lock-guard allows `/unit/variants` | Right location, but it disagrees with AB-FORK's fork files: two variant homes. | Adopt `/unit/variants` as the only home (this model). |
| F5 | AUD-VOICE-TAKE (Noema, v5) | instance_fill L27: `take_file=<assets>/audio/takes/<beat_id>.wav` | An alt take for the same beat writes the base take's path: overwrite, not variant. | Path `takes/<beat_id>.wav` for base, `takes/<set_id>/<alt_id>/<beat_id>.wav` when scope.variant is set. |
| F6 | PDF-RAISE10 (Ravi, v7) | step 3 L76: "Apply the changes in new version files" | Version chain is correct, but safe only if every reader takes the current sha from UNIT_PDF_STATUS, never by listing files. | Say so in the type; checker refuses a reader that globs PDF versions. Low risk. |
| F7 | AB-PICK (Ravi, v10) | output: `{winner, losers, …}` | No "sequence both" outcome, which Hadi named (12-11). | Add `outcome` = keep-base, keep:<alt> or sequence:<order>. |
| F8 | RUNTIME-TRIM, CAPTURE-UNIT, CAPTURE-JOIN, FINAL-CAPTURE, PUBLISH-PACK (Noema) | do_not_pick_when (none mention variants) | Would silently capture/trim/publish the default while a set is open. | `refuse-if-open`: do_not_pick while any set in scope has outcome open. |
| F9 | MG-EFFECT (Noema, v4) | output L19 / step L67: "variants are ASSET-PACK, not this type" | Points variants at ASSET-PACK, which is not an A/B type. | "Variants come only from AB-SPEC; this type is variant-scoped." |

Good examples already in the catalog: IMG-EDIT refuses device variants ("never mint variants"); ASSET-PLAN and ASSET-RELINK allow work on a locked unit only as "an A/B instance"; UNIT-CREATE and BEAT-CREATE refuse existing files (no second copy, no append).

## 6. Proposed gate (not applied)

check_types.py: `ab_role` ∈ {none, initiator, variant-scoped, resolver}; `ab_existing` ∈ {refuse, replace, fork, record, refuse-if-open}; initiator only AB-SPEC; resolver only AB-PICK/AB-RETIRE; AB-SPEC must be initiator; `fork` needs variant-scoped; ab_role without ab_existing refuses. Missing `ab_role` is a W-AB warning until the owners add it, then a required field. Diff and planted tests (11/11 pass; full selftest pass; on the current tree: 0 defects, W-AB on all 99 files) in Ravi's scratch `~/workspace/scratch/abmodel/check_types.ab_role.diff`, to be applied by Ravi as checker owner after Noema agrees.

## 7. Every type's role (98 + TLDR-NOEMA)

Totals over the 98: ab_role none 48 · variant-scoped 47 · resolver 2 · initiator 1. ab_existing refuse 38 · record 32 · fork 12 · replace 11 · refuse-if-open 5.

| Type | Group | Owner | ab_role | ab_existing | Why |
|---|---|---|---|---|---|
| AB-BUILD | ab | Ravi | variant-scoped | refuse | frame that mints one AB-FORK per variant and collects scores; one open build per spec |
| AB-FORK | ab | Noema | variant-scoped | fork | writes one alt entry for one variant; F2/F3 above |
| AB-PICK | ab | Ravi | resolver | record | applies the spec rule + Hadi verdict; outcomes keep-base / keep-alt / sequence-both (F7) |
| AB-RETIRE | ab | Noema | resolver | replace | archives losers, promotes a winning alt into base, invalidates dependents built on losers |
| AB-SPEC | ab | Noema | initiator | refuse | opens one variant set; Hadi prompt ref required; a second open spec on the same scene_id refuses |
| TX-AMEND | transcript | Noema | variant-scoped | fork | alternate mode must sit inside an AB-SPEC fork (F1); unlock mode replaces base and invalidates |
| PDF-APPLY | pdf | Noema | none | replace | applies Hadi's comments as the next version; a winning alt that changes the story re-enters here |
| PDF-ASSEMBLE | pdf | Noema | none | refuse | one assembled PDF per input set |
| PDF-FINAL100 | pdf | Ravi | none | refuse | packs the 100 PDF once |
| PDF-FRESH-CHECK | pdf | Ravi | none | record | blind verdict on one PDF sha |
| PDF-LEGIBILITY | pdf | Noema | none | replace | fixes lettering on the current version; supersedes, never a parallel copy |
| PDF-PANEL-IMAGE | pdf | Noema | none | refuse | one image per panel per draft sha; a better image is a new PDF version, not a variant |
| PDF-RAISE10 | pdf | Ravi | none | replace | writes the next version in a chain; status names the current sha (F6) |
| PDF-SEG-CONTEXT | pdf | Noema | none | refuse | one pack per segment per source sha |
| PDF-SEG-DRAFT | pdf | Noema | none | refuse | one draft per segment per context pack sha |
| PDF-SEG-IMAGE | pdf | Noema | none | refuse | one segment image set per draft sha |
| PDF-SEGMENT | pdf | Ravi | none | refuse | same transcript sha = refuse; new sha replaces segments.json and invalidates dependents |
| PDF-STAMP80 | pdf | Ravi | none | record | records Hadi's stamp on one sha |
| UNIT-PDF | pdf | Ravi | none | refuse | the PDF is the stamped story contract, one per unit; alternates are tested in the player, not the PDF |
| ASSET-RELINK | json | Ravi | variant-scoped | fork | already allows "an A/B instance" on a locked unit; relink inside the alt |
| BEAT-AUDIO-LINK | json | Ravi | variant-scoped | fork | links the alt take + words as an override; base links unchanged |
| BEAT-CHOREO-ADD | json | Ravi | variant-scoped | fork | choreography/timing can be an alt value |
| BEAT-CREATE | json | Ravi | none | refuse | beat ids are structure, base only; never append |
| BEAT-TEXT-FILL | json | Noema | variant-scoped | fork | alt wording lands as an override of beat text inside the forked scene |
| BEAT-VISUAL-ADD | json | Ravi | variant-scoped | fork | a visual layer choice can be an alt value |
| JSON-CHECK | json | Noema | variant-scoped | record | validates base and every open alt overlay (id pointers resolve, anchors in the forked scene exist) |
| JSON-REVIEW | json | Ravi | variant-scoped | record | reviews base or one alt |
| SCENE-CREATE | json | Noema | none | refuse | scene ids are structure, base only |
| SCENE-FILL | json | Ravi | variant-scoped | fork | scene setting/background can be an alt value |
| SCHEMA-CHANGE | json | Noema | none | replace | schema applies to base and every alt alike |
| SCHEMA-DIAGNOSE | json | Ravi | none | record | diagnosis only |
| SCHEMA-MIGRATE | json | Noema | none | replace | migrates base and every alt entry in the same commit, else alts drift |
| UNIT-APPLY | json | Noema | variant-scoped | fork | applies Hadi comments to base, or inside the alt he commented on |
| UNIT-AUDIO-FEEL | json | Ravi | variant-scoped | fork | pauses around an alt take are alt overrides |
| UNIT-AUDIO-PASS | json | Ravi | variant-scoped | refuse | one pass per unit, plus one per open alt that changes audio |
| UNIT-AUDIO-POLISH | json | Noema | variant-scoped | fork | audio polish of base or one alt |
| UNIT-CREATE | json | Ravi | none | refuse | unit file once; a second file with the same unit.id is refused, never read as A/B |
| UNIT-FILL-PDF | json | Noema | none | refuse | fills base from the stamped PDF; PDF does not fork |
| UNIT-FINAL100 | json | Ravi | none | record | locks base; after the lock, change enters only through /unit/variants (F4) |
| UNIT-JSON | json | Ravi | none | refuse | frame that builds base; alts are built by AB-BUILD, not here |
| UNIT-SCORE | json | Ravi | variant-scoped | record | scores base or one alt (AB-BUILD scoring) |
| UNIT-STAMP80 | json | Ravi | none | record | Hadi stamps base |
| UNIT-SYNC-PDF | json | Noema | none | replace | re-syncs base to the current PDF; alts follow base outside their forked scene |
| UNIT-TRANSITION | json | Noema | variant-scoped | fork | an alt that changes a forked scene's end may need its own carry-out |
| VIDEO-CREATE | json | Ravi | none | refuse | video root once; home of /video/variants |
| ASSET-PACK | asset | Ravi | variant-scoped | refuse | one open pack per unit, plus one per variant scope |
| ASSET-PACK-REVIEW | asset | Noema | variant-scoped | record | reviews one pack |
| ASSET-PLAN | asset | Ravi | variant-scoped | refuse | one plan per PDF sha; "A/B instance" already allowed on a locked unit |
| ASSET-REGISTER | asset | Noema | variant-scoped | refuse | registers a new asset id; registry records set+alt tag, never overwrites a base asset |
| AUD-EAR-VERDICT | asset | Ravi | variant-scoped | record | final-run ear verdict on one take |
| AUD-EDIT | asset | Noema | variant-scoped | replace | re-edit supersedes its own output; an alt edit is a new asset id |
| AUD-MUSIC-FIND | asset | Ravi | variant-scoped | refuse | music alt lives at /video/variants; new asset id |
| AUD-SFX-FIND | asset | Ravi | variant-scoped | refuse | new asset id per alt |
| AUD-VOICE-TAKE | asset | Noema | variant-scoped | refuse | take path is per beat only, so an alt take overwrites the base take (F5) |
| AUD-WORD-ONSETS | asset | Noema | variant-scoped | refuse | follows its take |
| BL-ANIMATE | asset | Noema | variant-scoped | refuse | new asset id per alt |
| BL-LIGHT-CAMERA | asset | Ravi | variant-scoped | refuse | new asset id per alt |
| BL-MATERIAL | asset | Noema | variant-scoped | refuse | new asset id per alt |
| BL-MODEL | asset | Noema | variant-scoped | refuse | new asset id per alt |
| BL-STILL | asset | Noema | variant-scoped | refuse | new asset id per alt |
| DATA-FIND | asset | Noema | variant-scoped | refuse | new asset id per alt |
| IMG-EDIT | asset | Noema | variant-scoped | replace | already refuses device variants (good model); an alt edit is a new asset id |
| IMG-FIND | asset | Ravi | variant-scoped | refuse | new asset id per alt; candidates file is search evidence, not variants |
| IMG-GENERATE | asset | Ravi | variant-scoped | refuse | new asset id per alt |
| MG-EFFECT | asset | Noema | variant-scoped | refuse | says "variants are ASSET-PACK" (F9); variants come only from AB-SPEC |
| MG-ELEMENT | asset | Noema | variant-scoped | refuse | new asset id per alt |
| MG-LABEL | asset | Noema | variant-scoped | refuse | new asset id per alt |
| MG-RIG | asset | Noema | variant-scoped | refuse | new asset id per alt |
| VID-BLENDER-RENDER | asset | Ravi | variant-scoped | refuse | new asset id per alt |
| VID-EDIT | asset | Ravi | variant-scoped | replace | re-edit supersedes; an alt edit is a new asset id |
| VID-FIND | asset | Noema | variant-scoped | refuse | new asset id per alt |
| CAPTURE-JOIN | delivery | Noema | none | refuse-if-open | same, whole video (F8) |
| CAPTURE-UNIT | delivery | Noema | none | refuse-if-open | the captured film is decided; refuse while the unit has an open set (F8) |
| FINAL-CAPTURE | delivery | Noema | none | refuse-if-open | same, frame (F8) |
| LIVE-PROMOTE | delivery | Noema | none | replace | carries variant sets to live intact; the player shows them as fork circles |
| PUBLISH-PACK | delivery | Noema | none | refuse-if-open | never publish an undecided set (F8) |
| RUNTIME-TRIM | delivery | Noema | none | refuse-if-open | runtime is settled after resolve; refuse while a set is open on a scene in scope (F8) |
| REV-CHECK-ALL | review | Noema | variant-scoped | record | checks base and each open alt |
| REV-CUT-CHECK | review | Ravi | variant-scoped | record | compares base or one alt with the cut |
| REV-FRAME-PROOF | review | Ravi | variant-scoped | record | frame proof of base or one alt |
| REV-GATE-BUILD | review | Ravi | none | record | builds checkers |
| REV-PHONE-WATCH | review | Noema | variant-scoped | record | watches base or one alt path |
| REV-ROW | review | Ravi | none | record | reviews one job run |
| REV-SAMPLE | review | Noema | none | record | samples verdicts |
| AD-HOC | system | Ravi | none | record | may never write film data at a forked pointer; promote to a type first |
| SYS-LENS | system | Ravi | none | record | system lens |
| OPS-COMMS | ops | Ravi | none | record | operations; never touches film data |
| OPS-CONDENSE | ops | Ravi | none | record | operations; never touches film data |
| OPS-DISPATCH | ops | Ravi | none | record | operations; never touches film data |
| OPS-INFRA-REPAIR | ops | Noema | none | record | operations; never touches film data |
| OPS-INSTANCE-CREATE | ops | Noema | none | record | enforcer: mint sets scope.variant, refuses two instances on one pointer+variant, fans out per alt |
| OPS-LIAISON-SWEEP | ops | Noema | none | record | operations; never touches film data |
| OPS-MANIFESTO | ops | Ravi | none | record | operations; never touches film data |
| OPS-PLAN-DAY | ops | Noema | none | record | operations; never touches film data |
| OPS-PLAN-HOUR | ops | Ravi | none | record | operations; never touches film data |
| OPS-QUEUE-REPAIR | ops | Ravi | none | record | operations; never touches film data |
| OPS-SELF-MAINT | ops | Noema | none | record | operations; never touches film data |
| OPS-TLDR | ops | Noema | none | record | operations; never touches film data |
| TLDR-NOEMA | tldr | Noema | none | record | Noema's own TLDR (99th file, outside the 98) |
