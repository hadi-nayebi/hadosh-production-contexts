# CTX-CODE-B046-W — CODE-WRITE half for B046 (row 2087)

job: CTX-CODE-B046-W · row 2087 · start 14:40:26 EST · end 14:41:59 EST (~1.6 min, inside the 3-min cap)
Split attempt: READ half CTX-CODE-B046-R (row 2086) done 14:37 with 11 PICTURE claims; this WRITE half pasted them into plans/context/B046.md. No new claims added.

## What was pasted
- `## PICTURE (from code)` section added to B046.md (before `## CONCEPTS`), 11 bullets, each with `pass: CTX-CODE-B046` and `maturity: raw`. Verified by grep: 11 bullets carry `pass: CTX-CODE-B046`.
- PASSES line added for CTX-CODE-B046-W.

## Cite corrections (READ report errors found by line-content verification, fixed before pasting)
The READ report's claims were substantively right, but 4 cites were wrong per the playbook rule "verify the cited line's content, not just its range" (14:11) and "count a file's lines before citing ranges" (14:09):
1. Claim 1: `endframe()` is workshop/ending.py:115-136, not :117-138 (def at L115, `return im` at L136). Corrected.
2. Claim 2: strip is :34-47 and coords :48-49 (report said :34-47 and :48-49 — this one was actually right; kept as-is).
3. Claim 3: right pad is 12 px, not 24 px — code is `w=sum(dims)+7*(len(dims)-1)+24` with x starting at 12, i.e. 12 px left + 12 px right = 24 px total horizontal pad. Corrected to "12 px right pad (24 px total horizontal pad)".
4. Claim 10: HANDOFF row is workshop/HANDOFF.md:23, not :22 (4:48.26 row; :22 is 4:41.79). Corrected.
5. Claim 11: `enter()`/`corner()` calls are workshop/ending.py:134-135, not :136-138 (`im=corner(im,t)` L134, `if t>=entry_start:im=enter(...)` L135). Corrected.

Verified by direct `sed -n` reads: ending.py (145 lines), beat_notes.py:22 (id '42' verbatim), ending-cues.json fourth take (origin 27.27, "fourth" 2.48–2.91 → cut 294.15–294.58), HANDOFF.md:23 (4:48.26 verbatim). Claims 4–9 cites verified as written (ending.py:37-40 colours, :50 slot formula, :62-67 right-edge slide, :131-133 vis envelope).

## Rows flipped
- Row 2087 → done 14:41 CTX-CODE-B046-W.
- Parent row 2022 → done 14:41 CTX-CODE-B046 (split: READ row 2086 + WRITE row 2087).

## Files changed
- plans/context/B046.md (## PICTURE (from code) x11 + PASSES line) — ONLY beat-file change.
- plans/CTX_JOBLIST.md (rows 2087, 2022 → done).
- TIMINGS.md + tldr/AGENT_LOG.md (start/end).

STATS new_items=11 sourced_items=11 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. `## PICTURE (from code)` with 11 bullets now in B046.md, all `pass: CTX-CODE-B046` — src: B046.md ## PICTURE (from code)
2. Base picture is the settled 13-ray flower, static, `flower(1068)` — src: workshop/ending.py:115-136
3. Fourth slot opens on "fourth", slot reveal cut 294.00–294.47 — src: workshop/ending.py:50; workshop/ending-cues.json fourth words
4. Card labels `[ size, history, speed ]`, 7 px gaps, 12 px pads, fill (238,231,209,246) — src: workshop/ending.py:36-47
5. '?' is rust (147,67,30) BGR = (30,67,147) RGB, sits in fourth slot once slot=1 — src: workshop/ending.py:39-40

Playbook note: the READ half cited 4 line ranges ~2 lines off or with a wrong value (endframe 117-138 vs 115-136; HANDOFF :22 vs :23; right pad 24 vs 12). The WRITE half caught them by re-reading the cited lines — a WRITE half must always re-verify cites against file content, not trust the READ report's ranges.
