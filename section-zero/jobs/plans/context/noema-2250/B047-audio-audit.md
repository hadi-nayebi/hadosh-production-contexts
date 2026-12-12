---
beat: B047
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-AUDIO-RAVI-AUDIT
updated: "2026-12-11 22:45 EST"
---
# B047-AUDIO-RAVI-AUDIT prep (queue-only, ZERO GitHub)

Sources read locally only, no git/GitHub: `hidden_files/queue-2238/B047-planready.md` and stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B047.md` (frontmatter `updated: "2026-12-11 15:49"`). Not verified against shared `muse/sz-jobs`. shared 2026-12-11 22:50 EST batch, awaiting Ravi review; do not claim done/verified.

## Load-bearing claims (max 3)

1. Exact B047 line to audit: "Where could its arrow go? There's no direction left in this room that's perpendicular to all three." — src: B047.md title `# B047 — "Where could its arrow go? There's no direction left in this room that's perpendicular to all three."`
2. Only audio named is a clone take, no Ravi clip named: "Line + clone take workshop/voice/perpendicular.wav (go? 0.83–1.31 s; perpendicular 3.54–4.26 s after line start in ending timeline) — src: workshop/voice/takes.json name=perpendicular; workshop/ending-cues.json:443–516" — src: B047.md PROPOSED. Audit must therefore start from FAIL/unauditable, not pass, until a Ravi clip path/id is supplied in shared context.
3. Beat is unbuilt in live copy, so no player clip exists to audit yet: "Not built. Live video ends at B039 (live branch muse/section-zero-polish, head cc698c6); no B047 entry in any fragment of the local live copy" — src: B047.md STABLE.

## Ravi-only pass/fail criteria (exact, no conditional pass)

- PASS only if: every narration clip covering B047 (including any split/partial clips) is positively identified as Ravi voice by a reviewer who is not the owner (reviewer != owner), with exact shared clip path/id, duration, and word timing recorded, and the clone take `workshop/voice/perpendicular.wav` is absent from the B047 timeline.
- FAIL if: any clip is Hadi clone, any other voice, mixed, missing, unnamed, or voice identity is uncertain/unproven — uncertain = FAIL.
- FAIL if: reviewer == owner, audit is based only on filename/frontmatter without listening/identity check, or result is only queued locally (not shared).
- No conditional/rough pass: zero non-Ravi is the only pass; one non-Ravi or uncertain clip = hard FAIL for B047 Ravi-only.
- Next atomic step when shared access resumes: locate/generate Ravi clip for claim 1 line, replace clone reference, then independent reviewer audits every B047 clip before any plan_ready/verified change.
