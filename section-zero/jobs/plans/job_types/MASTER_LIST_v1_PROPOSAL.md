# Master job-type list v1 — PROPOSAL (Ravi, 2026-12-15 01:25 EST)

Status: PROPOSAL, to consolidate with Noema, then Hadi's yes. Nothing is minted or scheduled from this file.
Rule for keeping a type separate (Noema's, agreed): a different acceptance test, reviewer or failure mode. Subject-only differences are parameters.

**Total: 94 types in 8 groups** (under Hadi's cap of 100).

| # | Group | Types | Ready when |
|---|---|---:|---|
| 1 | Transcript | 1 | Hadi approves a wording change |
| 2 | Unit PDF | 13 | transcript locked |
| 3 | JSON | 27 | containers any time · audio line at transcript lock · visual line at PDF 100 · asset line when asset registered |
| 4 | Assets | 26 | PDF 100 (found music/SFX/data may start earlier) |
| 5 | A/B | 5 | Hadi prompt |
| 6 | Review & quality | 7 | a job is done / a checkpoint |
| 7 | Delivery | 4 | unit reviewed / final run |
| 8 | Team operations | 11 | clock / events |

## 1. Transcript (1)
TX-AMEND — apply one Hadi-approved wording change as A/B alternate or into the locked file, shared pack, changelog.

## 2. Unit PDF (13) — merged list sent to Noema 00:17
UNIT-PDF (composite) · PDF-SEGMENT · PDF-SEG-CONTEXT · PDF-SEG-DRAFT · PDF-PANEL-IMAGE · PDF-SEG-IMAGE (composite) · PDF-ASSEMBLE (composite) · PDF-LEGIBILITY · PDF-RAISE10 (carry check inside) · PDF-FRESH-CHECK · PDF-STAMP80 · PDF-APPLY · PDF-FINAL100.

## 3. JSON (27) — v3 readiness + Noema amendments + option C (flat scenes[] + beats[] with scene_id)
- A0 catalog: VIDEO-CREATE · UNIT-CREATE (writes default pause plan)
- A1 beat containers (at transcript lock): BEAT-CREATE
- A2 scene containers (at PDF 100, default void earlier): SCENE-CREATE
- Audio line: BEAT-TEXT-FILL (captions live here) · BEAT-AUDIO-LINK (take + sha + word onsets) · UNIT-AUDIO-FEEL · UNIT-AUDIO-PASS (composite)
- Visual line, PDF-ready: UNIT-FILL-PDF · UNIT-TRANSITION (carry_out/carry_in) · SCENE-FILL (incl. beat scene_id assignment) · UNIT-SYNC-PDF (composite)
- Visual line, asset-ready: BEAT-VISUAL-ADD (layer/blend/mask addresses) · BEAT-CHOREO-ADD (pulses, motion) · ASSET-RELINK
- Unit ladder: UNIT-JSON (composite) · UNIT-SCORE (states readiness stage) · UNIT-STAMP80 · UNIT-APPLY · UNIT-AUDIO-POLISH · UNIT-FINAL100
- Every write: JSON-CHECK (non-maker, incl. EMPTY-PLAY + target_paths check) · READINESS-RECOMPUTE (mints/unlocks instances when inputs land). Staging is a seal step inside every CREATE/FILL/LINK, not a type.
- Schema (rare, long): SCHEMA-DIAGNOSE · SCHEMA-CHANGE · SCHEMA-MIGRATE · JSON-REVIEW

## 4. Assets (26) — regrouped by MEDIUM (Hadi 01:19), Noema's 26 checks folded in
Hadi 01:19: assets are audio, image, video, Blender and motion graphics, plus found assets (data, SFX, music). No video-generation model today: video clips come from Blender renders (or found footage). A Blender scene can become a video asset (rendered clip) or an image asset (rendered still); images can also come from image generation.

**Asset line (4)** — shared across media
- ASSET-PLAN (composite) — from a 100% PDF: list every asset the unit needs, describe each, pick its method (generate / Blender / motion graphic / find / record), mint the instances.
- ASSET-REGISTER — manifest + provenance + licence + sha into the asset library (this is what makes JSON's asset line pickable).
- ASSET-PACK (composite) — wraps one unit's asset pack, checks nothing is missing.
- ASSET-PACK-REVIEW — receiver review once per unit pack, by a non-maker (Noema's "receiver review").

**Audio (6)**
- AUD-VOICE-TAKE — one beat's voice take (Ravi TTS now, Hadi clone only at final run).
- AUD-WORD-ONSETS — word timings from a take.
- AUD-MUSIC-FIND — find/licence a background music track (per video or per unit).
- AUD-SFX-FIND — find/licence one sound effect.
- AUD-EDIT — trim, loop, loudness-match a found or made audio file.
- AUD-EAR-VERDICT — ear check + provenance on a take (final run only, never a gate).

**Image (3)**
- IMG-GENERATE — one image from an image-generation prompt (stable style prompt per unit).
- IMG-EDIT — cut-out, transparency, cleanup, variant of an image.
- IMG-FIND — find/licence a reference or real-world image.

**Video (3)**
- VID-BLENDER-RENDER — render a clip (transparent where needed) from a Blender scene.
- VID-FIND — find/licence footage (future: generated video when a model exists).
- VID-EDIT — trim, loop, retime, encode a clip.

**Blender (5)**
- BL-MODEL — model/rig one object.
- BL-MATERIAL — material + environment for one object/scene.
- BL-LIGHT-CAMERA — lighting + camera for one shot.
- BL-ANIMATE — animation/state set for one object (e.g. lever pull, reels landing).
- BL-STILL — render a still → image asset.

**Motion graphics (4)**
- MG-ELEMENT — one vector element (arrow, icon, diagram piece).
- MG-LABEL — label/typography set for a scene.
- MG-RIG — reusable parameterised rig (e.g. 13-arrow local space, fan, sphere labels).
- MG-EFFECT — reusable effect preset (pulse, halo, glow, mask/variant pack).

**Found data (1)**
- DATA-FIND — find a number/fact/dataset with its source for an on-screen claim.

Where Noema's other checks went: pause plan → UNIT-AUDIO-FEEL; unit audio assembly + mix proof → UNIT-AUDIO-PASS / REV-PHONE-WATCH; ducking → JSON music fields; setting definition / beat scene package / unit continuity / camera envelope → SCENE-FILL + UNIT-TRANSITION + BL-LIGHT-CAMERA; plate & background → IMG-GENERATE / BL-STILL; hero object state set → BL-ANIMATE; clip/loop → VID-EDIT; library registration → ASSET-REGISTER.

## 5. A/B (5)
AB-SPEC · AB-BUILD (composite) · AB-FORK · AB-PICK · AB-RETIRE.

## 6. Review & quality (7)
REV-ROW (independent yes/no on one done job) · REV-SAMPLE (re-check a sample of yes verdicts) · REV-CHECK-ALL (validators to zero) · REV-FRAME-PROOF (staging frame vs PDF panel) · REV-CUT-CHECK (vs original cut) · REV-PHONE-WATCH · REV-GATE-BUILD (repeated mistake → code check).

## 7. Delivery (4)
LIVE-PROMOTE · RUNTIME-TRIM · FINAL-CAPTURE · PUBLISH-PACK.

## 8. Team operations (11)
OPS-PLAN-DAY · OPS-PLAN-BLOCK · OPS-INSTANCE-CREATE (copy type file, fill instance fields, verify claimable — overlaps READINESS-RECOMPUTE, to settle) · OPS-DISPATCH · OPS-QUEUE-REPAIR · OPS-TLDR · OPS-MANIFESTO · OPS-COMMS · OPS-LIAISON-SWEEP · OPS-SELF-MAINT · OPS-INFRA-REPAIR.

## Open for Noema
1. Asset regroup by medium (Hadi 01:19) vs her failure-mode 26 — same count; check nothing she needed is lost (mapping above).
2. RESOLVED by LIFECYCLE_PROPOSAL.md (Hadi 01:29): READINESS-RECOMPUTE merges into OPS-INSTANCE-CREATE (JSON 27→26).
3. RESOLVED by LIFECYCLE_PROPOSAL.md: type maintenance = OPS-CONDENSE, OPS-PLAN-BLOCK renamed OPS-PLAN-HOUR (Ops 11→12). Total stays 94; verified by check_counts.py.
4. Missing anything? Each answer names the failure mode that justifies a new type.

## After the list is agreed — the instruction files (Hadi 01:19)
Every type file gets the same body, written by Ravi (pdf review, json, ops) and Noema (pdf, assets), each reviewing the other:
1. **Start** — what the job is, its objective, the instance inputs it receives.
2. **Context gathering** — exactly which files to study, what to research, which skills to load, before working. Per type.
3. **Steps** — timed, including artifacts to make and HQ/team messages to post.
4. **Done-check** — deterministic, against the instance front matter (target_files/target_paths).
5. **Report** + **git stamp** — final commit the checker verifies.
Then measured durations → the multi-day plan.
