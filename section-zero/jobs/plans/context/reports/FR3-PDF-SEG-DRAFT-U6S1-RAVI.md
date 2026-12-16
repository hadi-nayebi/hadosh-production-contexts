# FR3-PDF-SEG-DRAFT-U6S1-RAVI — first-run job 3, Ravi side

## STATS
- type PDF-SEG-DRAFT v5; instance PDF-SEG-DRAFT-U6S1-ravi, SUBMITTED, own_minutes 0.8 (claimed 20:55:41 -> sealed 20:56:31 EST)
- wall clock: handoff read 20:54:49 -> sealed 20:56:31 = 1.7 min
- draft: 2 panels (P1 B057+B058, P2 B059, from job-1 segments), 2 balloons/panel verbatim, effect + panel_brief + brief_file per panel
- checks: all 5 deliverable checks exit 0 (panel_beat_map, balloons_effects_briefs, balloons_verbatim, brief_files, hq_note), run verbatim from instance front matter

## CLAIMS (findings)
1. ENGINE: mint placeholder regex <([^<>]+)> ate the jq check's "(<=$maxp ... >$max" as one placeholder -> mint refused "unresolved placeholders". Any type check using <= or >= in jq breaks mint. Fixed TOKEN_RE to identifier tokens starting with a letter (selftest 48/48; first fix broke the <video config> space-token selftest case, caught by selftest).
2. Mint needs may_create_paths for the JSON draft_file, but instance_fill lists target_paths only; the fill contract should name may_create_paths (job 1 type had it).
3. max_balloons has no machine-readable standard: V5 says "at most two balloons" in prose, no key/value. Fill was read from prose; a balloons_max key would make it derived, not interpreted.
4. beat_ids/max_panels "derived at mint, never free" is prose only: mint accepts any resolve values; derivation happened in the worker's mint command. A mint hook or a check comparing fill to segments_file would enforce it (check 1 does compare draft beats to segments_file, so a wrong fill fails at seal, not mint).
