# SKILLS-RIGHT-WAY-AUDIT-2 — per-item judging brief (judge workers)

Context: Hadi Nayebi is making "Section Zero", a 14-unit Blender explainer film. Ravi (the agent) runs typed workers whose
instructions live in 9 skill files under `~/workspace/custom-skills/*/SKILL.md`. Hadi asked (Dec 25, 2026 21:31 EST)
whether every skill teaches the right way or holds shortcuts. Round 1 of this audit classified only the items it changed and
stamped every untouched item "right way" with a keyword default reason. A reviewer called that a shortcut (vacuous pass).
This round records an EXPLICIT judgment for every untouched item, with a reason specific to that item.

## Your input
`round2/items/<skill>.json` — a list of items. Each item: `set` ("pre" = item from the pre-audit backup that round 1 did not
classify; "live-new" = item added since by round 1 or other jobs), `idx`, `line`, `sec`, `sha`, `text`.
Judge ONLY the items in your assigned range. Read the whole live skill file once for context first
(`~/workspace/custom-skills/<skill>/SKILL.md`), and read `~/workspace/custom-skills/section_zero_standards/SKILL.md`
sections "Right way method" and "RENDER POLICY" (the film-wide homes).

## Classes (exactly one, never "unsure")
- `right way` — matches professional practice and Hadi's CURRENT decisions; still true for the current kit/process.
- `shortcut` — wording that permits or teaches a shortcut (assume instead of measure, skip a proof, deliver unreviewed,
  pass on empty evidence, placement from camera, patch a symptom, etc.).
- `outdated` — true once, but contradicted or overtaken by a newer Hadi decision or the current kit (see list below), or
  a one-time order / current-state fact that has gone stale, or a line that marks ITSELF superseded but still stands as an
  instruction.
- `duplicate` — the same rule held verbatim or near-verbatim elsewhere (name the other home); only when it adds nothing.

## Hadi's current decisions that most often make an older line outdated (check every item against these)
1. Dec 25 15:29 / 16:31 RENDER POLICY: until a unit is locked, every render is a fast DRAFT per chunk (~15–30 s of beats),
   every 3rd frame (10 fps) on a global grid, 40% (512×288), Cycles samples 1; final-quality renders only for LOCKED units,
   queued until all video work is done. So "re-render only the changed frames and splice into the unit/full film",
   "render only when code proves no flaws", "gate then render", "one render session per unit" are outdated for unlocked
   units: before lock a fix re-draws only its changed chunk; after lock the final queue renders.
   Hadi's atomic-fix MEANING stays right: one aspect, spec edit under 5 minutes, regenerate, every-frame compare against
   footage actually reused, touch only what changed.
2. Dec 25 21:03: chunks apply to BUILDING too — the earliest chunk builds and drafts as soon as its own inputs are reviewed;
   later-chunk gaps never hold it.
3. Dec 25 21:19 (Hadi's yes): Blender never waits on code tests — build/draft never refuse because CI is stale/red; film
   checks run on the built picture and travel with the draft; Hadi never receives a draft whose film checks failed.
   Pipeline freeze inside a unit — no new check/gate/register rule goes in front of the film mid-unit; on-screen fixes and
   skill updates are never frozen.
4. Dec 25 18:32 five structural changes: only film checks (what a viewer sees) may block Blender/renders/drafts; CI on a frozen
   snapshot; remove bad states structurally instead of listing spellings; after two rejected rounds redesign (never a third
   patch round); builder briefs carry consumer-derived coverage + reviewer known-bads.
5. Dec 25 16:48: no first drafts — nothing reaches Hadi that was produced once and not reviewed/iterated. So "label the
   delivery provisional" / "send it and review after" are shortcuts.
6. Delivery to Hadi only via `draft/film_gate.py deliver` (refuses on failed/missing film checks).
7. Dec 25 00:11: no "unsure" verdict; verdicts are right way or shortcut.
8. Dec 25 18:02: right first time over fast, but not wastefully long.
9. cpu.lock: heavy steps run under `render-slot/cpulock [--critical|--job ID] -- nice -n 15 <cmd>`; Blender sessions take
   `blender.lock` only; never wrap kit/ci.py.
10. Dec 24 15:18 world-space rule; Dec 23 decision standard (objectively correct choice at the right level, never blanket);
    music never cut/looped within a unit; voice notes etc. are still current.
A dated Dec 22–24 lesson is NOT outdated just because it is old: judge whether its instruction is still true today.
A specific measured lesson ("X failed because Y; do Z") is right way if Z is still how the current kit works.

## Output
Write JSON Lines to `round2/judgments/<skill>.<part>.jsonl` (part given in your task), one line per item, in item order:
`{"sha": "<item sha>", "set": "pre|live-new", "line": <line>, "class": "...", "reason": "...", "fix": "..."}`
- `reason`: ONE line, specific to THIS item: name the rule/decision it matches or breaks, or the measured fact that keeps it
  true (e.g. "matches 21:19 Blender-never-waits: CI result recorded, build proceeds"; "kit/encode.py still classifies
  untagged as BT.601, lesson true"). Never a generic phrase reusable for many items (a reason string repeated on more than 2
  items fails the table). 12–40 words.
- `fix`: "" for right way. For shortcut/outdated: the exact replacement sentence(s) you propose (keep Hadi's meaning, keep
  dates/job names). For duplicate: the other home ("skill: phrase") and "remove" or "keep pointer".
Do NOT edit any SKILL.md. Do not edit other workers' files. Check that your file has exactly one line per assigned item
(count it) and valid JSON before you finish. Report: counts per class and the list of shortcut/outdated/duplicate items
(line + one-line summary).
