---
type: UNIT-CREATE
reviewed_version: 5
verdict: change
reviewer: noema
round: 5
---
# UNIT-CREATE convergence review r5 — Noema, queueR26, 2026-12-15
type: UNIT-CREATE v5
Method: convergence rule (Ravi r-821) — whole v5 type + r4 review read; ONLY r4 change lines re-tested (fixed or not) plus regression run of deliverable checks, no fresh hunting. Version is still v5, same as r4 reviewed, and resolve/deliverable commands/Done-check text carry no fix for any r4 line. Planted inputs run locally against extracted repo container_checks.py (all modes named by the type exist there — unit-empty, pointer, no-pointer, bound, empty-play, note; extracted copy may be slightly older than head 7e42cf89, but the unfixed lines are in the type text itself). Claim locks already landed by queueR26; no commit, no GitHub call.
step 1: claim on fresh head before work, HELD naming exact missing/drifted source — unchanged, regression only
step 2: claim guard test ! -e + no-pointer, exact empty unit shape — regression: no-pointer on empty root exit 0, on root already holding u1 exit 1
step 3: insert {id, include} pointer at locked story position, nothing else — r4 line 1 lives here, still unfixed (below)
step 4: run unit-empty, pointer with before copy, bound, empty-play; write note; steps 1+2+1+1+1=6 = estimated 6, bucket 10, kill 20 — unchanged
step 5: seal with readback at remote head — unchanged
deliverable 1: unit-empty regression: correct empty unit exit 0; wrong id u99 exit 1; non-empty beats exit 1; other top key "evil" exit 1 — BUT r4 plant still passes: top-level `_readme: arbitrary text` exit 0 against Done-check "no other keys" (extracted unit-empty allows schema/unit/_readme)
deliverable 2: pointer regression: good insert with --before exit 0; duplicate insert exit 1 — BUT r4 plant still passes: `container_checks.py pointer v_evil.json --id u1 --include elsewhere/evil.json --order order.txt --before v_before.json` exit 0; nothing in resolve or any check ties unit_include to the created unit_file, and bound never reads the pointer include
deliverable 3: bound regression: config entry u1 -> u1.json, target u1.json exit 0; config entry u1 -> other.json, target u1.json exit 1 — proves config-to-file only, as in r4
deliverable 4: empty-play regression: correct empty unit exit 0 (units 1, duration 0.0000); unit carrying a beat also exit 0 — relies on deliverable 1, as in r4, not a change line
deliverable 5: note regression: good note exit 0; wrong unit_id/index exit 1; duplicate unit_id u99-then-u1 exit 1 (first match wins the expect) — BUT r4 plant still passes: `player: banana` exit 0, player presence-checked only, never tied to the player empty-play ran (type names no resolve player)
deliverable 6: provenance bash regression (adapted verbatim): good list+provenance exit 0; wrong blob sha exit 1; wrong index line exit 1 — BUT both r4 plants still pass exit 0: provenance naming a fake file by absolute path outside the repo at its correct git hash-object sha, and duplicate unit ids `u1 u1` with matching duplicate provenance lines. The bash proves a file exists at a hash, not that it is a locked transcript in source, and never checks ids unique
standards: structure group, flat scenes/beats, no music/pause plan — unchanged, no missing standard in r4 lines
deps: VIDEO-CREATE root, OPS-INSTANCE-CREATE locked list+provenance from locked transcripts — unchanged
verdict: change
change: tie unit_include to unit_file (pointer check gains the created file path, or resolve states unit_include equals unit_file and a check recomputes it), because a pointer to elsewhere/evil.json passed exit 0 — r4 line, still unfixed in v5
change: provenance must refuse duplicate unit ids and paths that are not the locked transcript files named in source (repo-relative, in source), because any file at its correct hash and duplicate ids both passed exit 0 — r4 line, still unfixed in v5
change: bind note player to the player empty-play actually ran (or drop the player key), and either refuse _readme in unit-empty or state it allowed in Done-check, because player: banana and _readme text both passed exit 0 against a no-other-keys claim — r4 line, still unfixed in v5
