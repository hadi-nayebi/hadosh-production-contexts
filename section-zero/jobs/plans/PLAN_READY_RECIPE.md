# PLAN_READY_RECIPE — how a beat becomes plan-ready, then built

Source: the exact path B036–B040 took, 2026-12-11 (Hadi 20:00: copy this recipe to
every beat). A RECIPE-<row> job runs this checklist for ONE beat (or one
collection-range of beats — prefer 4–6 neighbours, one layer, per CTX.md
breadth-first). OBSERVE only until the PLAN stage: never write scene JSON,
fragments, assets or the live branch; one `jobcommit.py` enqueue at the END only.

## 0. The gate, in one paragraph

`plan_ready` is COMPUTED, never hand-written (`context/completeness.py`,
GATE-1854, `context/reports/GATE-1854.md`; `context/beat_fm.py` writes it into
the beat file). `plan_ready` = every NEEDED row met AND 0 needed gaps.

- **Built beats (B001–B040)** — the plan is a cut-parity fix of something
  live/built. NEEDED: clock, cut, frames, live, chatgpt, hadi, style, audio.
  CEREMONY (not blocking): concepts, assets, handoff.
- **Unbuilt beats (B041+)** — the plan builds the beat. EVERY applicable row
  is NEEDED (frames n/a — nothing of ours built to frame; live n/a after B039).
- A **needed gap** = an open `## GAPS` bullet saying it blocks the plan
  (`BLOCKS PLAN` / `before PLAN` / `needs Hadi decision`), UNLESS the beat's
  `## STATE` section has a `DECIDED` line — the condense pass is where such
  decisions are recorded. H2 re-reads and EVENTS ⚠ deltas are NOT blockers.

Row thresholds (`completeness.py` `detail()` — a heading alone never counts):

| row | met when |
|---|---|
| clock | `## CLOCK` row citing CLOCK.md AND a measured time (xxx.xx) |
| cut | `## EVENTS` has ≥5 table rows (cut every 0.5 s) |
| frames | ≥3 lines citing our player frames (`CTX-P-` / `P frame` / `ours@` / `jobs/CTX-P`); n/a after B040 |
| live | `## STABLE` ≥3 rows citing the live JSON (node id or time ddd.dd); n/a after B039 |
| chatgpt | ≥3 rows with an intake/code src (`assets-intake` names, `*.py[:line]`, INTAKE*); `src: none` never counts |
| hadi | `## HADI` dated row (2026-12-..) or explicit `none found` |
| style | `context/<collection>.style.md` exists AND the beat file cites it |
| concepts | `## CONCEPTS` holds a `C###` id (names only = not met) |
| audio | `## AUDIO` ≥3 rows |
| assets | `## ASSETS` ≥3 rows |
| handoff | `## HANDOFF` ≥2 rows |

Status when B036–B040 went plan-ready (`context/COMPLETENESS.json`,
2026-12-11 20:03 EST): **5 plan-ready (B036–B040)**, overall 23.2%.
Weakest rows across all 124 beats: assets 1.6%, handoff 1.6%, cut 11.3%,
clock 12.1%, style 12.1%, audio 16.9%. Next nearest unbuilt: B041–B045, B048
(audio + assets + handoff).

## 1. What each B036–B040 beat needed (the pattern to copy)

| beat | missing at condense (GAP-1848, 18:55) | how it closed |
|---|---|---|
| B036 | nothing — all 11 rows met | CONDENSE only; PLAN drafted same evening |
| B037 | P frames, AUD | P + AUD are verification inputs: PLAN drafted anyway, P/AUD ran as its first verify step |
| B038 | P frames, AUD, ASSET, HAND | ASSET/HAND are ceremony for a built beat; P/AUD closed the gate |
| B039 | P frames, AUD, ASSET, HAND | same as B038 |
| B040 | AUD only (at 18:56) | AUD landed 19:10–19:20; plan-ready by 20:03. Note: B040 has NO `## STATE` section — the gate still computes yes, because it had no blocking gap. STATE is where DECIDED lines live; a beat with no blocking gap does not need one, but a beat WITH one cannot clear the gate without it. |

Lesson: the last rows to land are almost always **P (our frames) and AUD
(audio)**. If only P/AUD are missing, draft the PLAN now — do not wait.

## 2. CONDENSE — write the `## STATE` section (GAP-1848 pattern)

One current picture at the top of `context/<BEAT>.md`; pass sections below are
history, untouched. Shape (copy B036.md / B037.md verbatim structure):

1. `verdict:` PLAN-READY / NEAR plan-ready (score %) / % (missing rows) — and
   whether a PLAN can be drafted now anyway.
2. `CLOCK:` cut voice range · live voice range (film) · film−cut offset on
   voice start. Clock only from `context/CLOCK.md`.
3. A table `| rel to voice / cut t | cut | live now (film) | change needed |`
   — one row per picture difference, with the exact file:line / node id / colour
   / time for each side. This table IS the plan's raw material.
4. `AUDIO:` pulses in cut/live, music joins — keep/drop.
5. `EDGE → <next beat>:` what belongs to the neighbour's plan, not this one.
6. `DECIDED (no longer open):` every settled question, one line each
   (e.g. plaques → P048 handwritten ink, no plaque; tags → none per Hadi 10:14;
   window blur → progressive). A DECIDED line zeroes blocking gaps for the gate.
7. `CEREMONY (not blocking):` H2 chat re-read, final C### ids, wording
   questions for later — named so the gate (and the next worker) knows they do
   not block.
8. `OPEN (needed):` only what genuinely blocks the plan; anything Hadi must
   decide goes here AND as a `BLOCKS PLAN` bullet under `## GAPS`.
9. `SOURCES:` every source actually read (cut frames job, live blob id,
   intake files, CLOCK.md, Hadi Doc date, walkthrough step).

Also read the previous + next beat files and ARC-step siblings first; one
`NEIGHBOURS` line per edge (amend in place, never duplicate); mismatch =
OPEN GAP in both files. Every PROPOSED row names its ARC step
(`context/HADI_ARC_20261211-1635.md`, v2 draft 22 steps; old ARC-16 = new
ARC-18 (B108), old ARC-17 = new ARC-20 (B109)); a beat serving no ARC step
= GAP. Local spaces always = 13 arrows (labels 13 early, 5–8 later).

## 3. Fill the missing rows — which family fills what

Run `python3 context/completeness.py --json` (or `score_beat('<BEAT>')`) and
take `needed_missing` as the work list. Do NOT fill ceremony rows first on a
built beat — they do not move the gate.

| missing row | family job to create/run | notes |
|---|---|---|
| clock | CLK | CLOCK.md clock; align cut/live on voice start |
| cut | C (FRM1/FRM2/CTX) | EVENTS every 0.5 s, cut t AND live t, delta; >0.25 s or missing = ⚠ |
| frames | P | our player frames every 0.5 s via warm review server, ≤40 frames, ours\|cut sheet under `plans/jobs/<JOB>/` |
| live | (STABLE, from any pass) | ≥3 rows citing live JSON + node id/time; live fragment on muse/section-zero-polish |
| chatgpt | CODE | `## PICTURE (from code)`: objects, camera, colours, scene t→cut t by the speech anchor; cut wins on conflict |
| hadi | DOC / H | dated quotes under `## HADI` from `doc_comments.py` + body; conflicts = OPEN gap, never resolved |
| style | STYLE | paste the collection style sheet (`context/<collection>.style.md`, R-122/R-123 pattern); beat file must cite it |
| concepts | CPT | C### ids + TEACHES/RELIES ON/SETS UP; temporary ids OK for the gate, final ids at CPT-MERGE |
| audio | AUD | `## AUDIO` heading exactly (the scorer counts only that); every voice start/end, pause and gap from a 10 ms level scan, FIXED −35 dB threshold (cross-check −40 dB), pause ≥0.2 s; syllables word by word; pace band 4.8–5.4 syll/s |
| assets | ASSET | asset inventory ≥3 rows (intake paths, not guesses) |
| handoff | HAND | hand-off A→B, needs C on both beats, ≥2 rows |

After the rows land: re-run `completeness.py` + `beat_fm.py` and confirm
`plan_ready: yes` in the beat file before writing the PLAN. If the gate still
says no, the `needed_missing` list — not a feeling — is the next work list.

## 4. PLAN — shape of `plan/PLN-<BEATS>-v<n>.md`

Models: `plan/PLN-B036-039-v2.md` (row 2425), `plan/PLN-B037-039-r2.md`
(row 2643, revises v2 with review fixes + new P/AUD rows). PLAN ONLY: no scene
JSON, fragment, asset or branch write. Sections, in order:

- **§0 Starting state (READ FIRST).** Live fragment blob id + branch head
  (e.g. `b036-040.json` blob d36ccde9 = muse/section-zero-polish @ cc698c6);
  S0 row: fetch the live head and diff it — rows already satisfied by a
  dangling/other-ref push do NOT re-run. One writer at a time per fragment;
  a vertical's rows sequence after (or merge into) an earlier vertical on the
  same fragment.
- **§1 BEFORE / target (effectiveness metric).** Parity score = share of
  0.5 s sample pairs where ours matches the cut on 6 checks (camera pose,
  grid state, speedboat height, houseboat height, arrows present, chip value;
  B039 uses its own 6). BEFORE measured on a render of the live blob;
  TARGET AFTER ≥90%. B036 ≈76%, B037 33%, B038 34%, B039 48% — that is the
  bar a plan must clear. Deliberate departures (decided in §3) count as pass.
- **§2 Census (stated, with numbers).** PACING (gaps 0.6–1.2 s, target
  0.8–1.0) · DENSITY (≤3–4 new/beat, ≥0.5 s apart) · CLUTTER (≤4 at a glance,
  ≤8 chunks, ≤6 labels) · ATTENTION (1 idea/beat) · MOTION (one spline move
  per gesture, no interior stop, peak ≤6 px/frame) · SYNC (pulse peak
  onset −20 ms, −40..0 ms band, ≥0.5 s apart) · LEGIBILITY (labels ≥27 px cap,
  34 px target at 720p) · TRANSITIONS (fades ≥0.5 s; chip crossfades 0.2 s by
  design, excluded) · MUSIC (no retime → no `music_fill.py` re-run; every
  score edit on a downbeat).
- **§3 Decisions (objective; cite the clause; auto-run).** Each decision
  names its source (cut frame, code file:line, Hadi date, knowledge doc).
  Taste questions that are genuinely open go to Hadi one at a time — never
  inside the plan as an unresolved fork. Clock rule, stated once per plan:
  **node = film − 2.1333, cue = film (no conversion); cut → film by voice
  start.** (PLN-B037-039-r2 §0: space3d points/camera run on film time while
  prims run on node time — the two-clock bug; fix it in JSON with a `clock`
  key, never by shifting every key, and never touch the generic player for a
  timing decision.)
- **§4 Execution rows (≤5 min each; one owner file each).** Types: T = tool
  (validator, census), A = asset, J = JSON fragment, R1 = proxy render.
  All J rows on one fragment run strictly sequentially; T/A rows run in
  parallel. Every J row gives film time AND the JSON value (node = film −
  2.1333, cue = film), its dependency, and its verify check. Order line at
  the end: `T0 ‖ T1 ‖ A1 → (earlier EXECUTE) → J1 → … → R1 → VERIFY → live push`.
- **§5 Verification list (separate VERIFY agent).** Same-second sheet,
  parity ≥90%, phone frames, motion/transitions/sync/legibility censuses,
  validator 0 errors, identity render match, ears check (voice + continuous
  music, no stray effects).
- **§6 Open gaps.** None blocks EXECUTE, or the plan is not ready.

## 5. EXECUTE — on a parity branch, then VERIFY 0.5 s vs the cut

- **The parity branch exists BEFORE EXECUTE claims.** The PLAN job's end
  commit creates it (or verifies it via the branch API). EXECUTE never claims
  a job whose branch 404s. Pattern: `muse/sz-beat-<BEAT>-parity`, base
  muse/section-zero-polish head. B036: `muse/sz-beat-B036-parity`, head
  20f0e19 after R2; B037 EXECUTE (row 2667, re-homed from 2660 after a row
  collision 19:44 — verify its branch state before claiming) runs on top of 20f0e19.
- EXECUTE applies the plan's rows to the fragment, in order, one writer.
  Model: `context/reports/EXEC-B036-PARITY.md` — root cause first (B036:
  camera keys authored node-local, ran 2.13 s early; fix +2.1333), then rows
  I1–I7 (fades, ink labels as assets with sha256, vectors, right-angle marks,
  blur track), generic player changes only if video-agnostic (blur track in
  player.js, no B036 code), `_why` on every touched node. R2 (19:37) fixed
  what R1 missed: speed axis from the origin, real boat geometry from
  scene.py, lift re-time — and proved the sheet, not the render, was at fault
  for blank cells (sheet must refuse missing frames).
- VERIFY (separate agent, 0.5 s side-by-side ours vs cut, voice-aligned):
  V1 sheets · V2 settle (grey mean-abs vs cut, lower = closer; B036 settle
  42.3→23.6 / 18.7→11.2 / 11.6→11.7) · V3 colours (scene.py values exactly;
  region means within band) · V4 earlier beats unchanged (max pixel diff 0
  on B035 frames) · V5 phone 390 px proxies, contrast ≥3:1 · V6 identity
  render (same frames twice, max diff 0) · validator 0 errors · ears (real
  beat from the player). Parity score ≥90% on the §1 six checks, or the
  vertical does not push live.
- Ravi checks by ear/phone, then pushes live per batch (see §6).

## 6. SKEL — the film expands now, in layers (Hadi 20:00)

While a beat's context matures toward plan-ready, its cheap early layer runs
for ALL beats at once — breadth first, never one beat deep.

- **SKEL-<BEAT> = the beat unit in the JSON + audio + caption on black.**
  That is the whole skeleton: the beat exists in the film with its voice and
  its caption, on a black frame. No assets, no camera move, no pulses, no
  picture — those are later LAYER jobs.
- **Batches are 4–6 beats, flexible — follow collection boundaries, NOT a
  fixed 5** (Hadi 20:04). A batch is a collection (or a natural piece of one);
  never split a collection to hit a number, never pad one to reach 5.
- **Branch model (Hadi 20:24): three long-lived branches only.** `muse/section-zero-polish` = LIVE (Ravi fast-forwards after his ear/phone check); `muse/sz-next` = the ONE staging branch for ALL video work (B037 parity, SKEL batches, ATOM/LAYER jobs, assets; created at 20f0e19); `muse/sz-jobs` = context/jobs. Every SKEL/ATOM/EXECUTE job commits onto `muse/sz-next`, serialized — one video writer at a time, rebased on the current head (non-force ref update; on a moved head, rebuild on the new head), fragment files touch only their own beats. No per-beat or per-lane branches (`muse/sz-skeleton` was deleted 20:24).
- **LAYER jobs (later, as context matures):** assets → camera → pulses, one
  layer across many beats before any beat gets a deeper pass; emptiest ARC
  steps first. A LAYER job replaces its skeleton piece only when its beat's
  context supports it (plan-ready, or the layer's own PLAN).
- A skeleton is never presented as finished work: it is a placeholder that
  makes the film longer and listenable now. The caption on black is the
  contract — the words Hadi approved, timed to the voice.

## 7. RECIPE-<row> job checklist (run this per beat)

```
[ ] 1. Read this recipe, playbooks/CTX.md, context/WORKER_BRIEF.md,
      context/<BEAT>.md, the beat's ARC step + neighbours.
[ ] 2. Run score_beat('<BEAT>'): note needed_missing + needed_gaps.
[ ] 3. CONDENSE: write/refresh ## STATE (§2) — verdict, clock, cut|live|
      change table, DECIDED, CEREMONY, OPEN, SOURCES.
[ ] 4. Create/run the family jobs for each needed_missing row (§3 table).
      Built beat: skip ceremony rows. Only P/AUD missing → draft the PLAN now.
[ ] 5. Re-run completeness.py + beat_fm.py; confirm plan_ready: yes.
      If no, the needed_missing list is the next work list — loop to [4].
[ ] 6. Write plan/PLN-<BEAT>-v1.md (§4 shape). PLAN only, no JSON writes.
[ ] 7. PLAN end commit creates/verifies the parity branch
      muse/sz-beat-<BEAT>-parity; EXECUTE claims only on a branch with a head.
[ ] 8. EXECUTE applies the rows (§5); VERIFY 0.5 s vs cut, parity ≥90%,
      V1–V6 + ears. Ravi phone/ear check, then live push per batch.
[ ] 9. Unbuilt beat (B041+): SKEL-<BEAT> first (§6) so the film grows now;
      LAYER jobs follow as context matures. Built beat: parity vertical only.
[ ] 10. Report: context/reports/RECIPE-<BEAT>.md — rows filled, gate result,
       plan file, branch, verify score. Status done-unreviewed. ONE jobcommit
       enqueue at the end.
```

## 8. What NOT to copy

- B036's first parity build was held from live: half its frames never
  rendered, vertical speed axis and boat name tags missing, speedboat slipped
  off frame. A build with unrendered frames is not a build — R2 re-rendered
  the full 0.5 s set and refused missing frames.
- Never build timing on cut onsets: live voice onsets only (Ravi placeholder
  voice while wording iterates; clone voice only for approved-final wording).
- Never copy a cut defect (clipped speedboat, splice brightness jumps,
  ghost audio). Deliberate departures are decided in the plan (§3) and count
  as pass — undocumented ones are failures.
- Never re-verify an already-verified job, never write a report whose rows
  are not pasted into the beat file (PASTE-ONLY resume), never flip a RUNNING
  row without confirming its worker is dead.

---
Written by PLAN-READY-RECIPE (row 2668), 2026-12-11 20:04 EST. Sources:
`context/B036.md`–`B040.md` `## STATE` (GAP-1848, 18:55) ·
`context/completeness.py` + `context/COMPLETENESS.json` (20:03) +
`context/reports/GATE-1854.md` · `plan/PLN-B036-039-v2.md` (row 2425) +
`plan/PLN-B037-039-r2.md` (row 2643) · `context/reports/EXEC-B036-PARITY.md`
(branch `muse/sz-beat-B036-parity` @ 20f0e19) · Hadi 20:00 layers direction +
20:04 skeleton batches 4–6, collection boundaries.
