# Unit 4 GEN build — common brief for every worker (Dec 26, 2026)

Hadi (13:47 Dec 26, furious): Unit 3 review does NOT block other units; build the rest of the film NOW.
Goal: first watchable Unit 4 draft chunk C1 (frames 1–680) as fast as right-way allows, built
exactly the way Unit 3 was built (it is the pattern; copy its tools to unit4-build/ and adapt, never
reinvent). Speed matters: do the real work, no extra audits, no new gates.

PROJ = ~/workspace/projects/section-zero-blender
OPS  = ~/workspace/goals/section-zero-blender-film/hidden_files/ops  (register jobs.json; write ONLY via OPS/jobsdb.py)

Read first: ~/workspace/custom-skills/worker_build/SKILL.md (skim Lessons), section_zero_unit_upgrade,
section_zero_standards; plan: PROJ/work/u4-assembly-dryrun-plan/README.md; Unit 3 chain:
PROJ/unit3-build/PATH-WALK.md, C1-INPUTS.md, FIX-PATTERNS.md, ASSEMBLY-DRYRUN.md; draft method PROJ/draft/DRAFT-METHOD.md.

Unit 4 facts: reference blend PROJ/unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend
(SHA-256 e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901, never modify). Accepted
evaluated dump PROJ/unit4-build/dump/ (dump-v3.json, v3.json + v3.mw/col/ch.f32 + v3.pres.u8, extras-v3,
geom-v3, sdna-v3, deps-v3; 1,962 frames, 1,376 objects; beats B036 f1 … B048 f1842). 10 unreadable
channels from f1865 (C3 only, never read). Chunks: C1 1–680 (B036–B039), C2 681–1298, C3 1299–1962.
Z axis is first introduced in Unit 4 B036 (drawn from f58) — allowed here (spec z_axis true + reason).
Retime map PROJ/work/u4-retime-frame-map/table.csv (old 1908 inventory -> 1962 basis; never copy a 1908 frame).
Decisions for every audit finding: PROJ/unit4-build/GEN-INPUTS-DECISIONS.md (written by U4-GEN-INPUTS; read it when it exists).

Rules: Blender only under `flock -n PROJ/render-slot/blender.lock` (one session at a time; if busy, wait
with a max wait). Heavy plain steps under `PROJ/render-slot/cpulock --job <JOB> -- nice -n 15 <cmd>`.
Never wrap kit/ci.py. /tmp is tiny: write scratch under PROJ/work/<job>/. Stamp register times from
`TZ=America/New_York date`. Story order: nothing appears before narration introduces it; leader lines
only when many word labels need them. World space: objects at real 3D location, only camera moves.
Known-bad first for any check you write. At code-done: register a fresh review REV-<JOB> (kind video,
unit U4, est 6, own claim_proof scope/boundary/reference/known_bad/live_shape, `reviews` list) in the
same jobsdb batch as your code_done; follow the code-done gates jobsdb enforces (prose_count_evidence,
census_evidence) — read jobsdb's refusal message and comply, never fake evidence. Do not mark done.
Report back: what exists, paths, numbers with their command, named limits.
