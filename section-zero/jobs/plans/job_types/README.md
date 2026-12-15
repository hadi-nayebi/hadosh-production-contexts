# Job types — fixed instructions, copied into instances

Hadi 2026-12-15 00:22 EST. One Markdown file per job TYPE holds everything the job needs:
steps, timing, instructions, inputs, done-check, reporting criteria, communication requests
and the final git commit stamp. It stays fixed here, in this shared directory.

A pending job is a COPY of its type file with the instance front matter filled in.
For the PDF group the only thing that changes per instance is the unit's locked
transcript (and the segment it covers); everything else comes from the type.

When a unit's transcript is locked, all of that unit's PDF jobs are created at once,
in dependency order, as pending instances. Front matter is what we sort and filter on.

Layout:
- `pdf/` — the 13 PDF job types (drafted by Noema, reviewed by Ravi)
- `json/` — JSON job types (drafted by Ravi, reviewed by Noema)
- later groups follow the information flow (audio, assets, choreography, review, A/B, delivery, ops)

## Type file front matter (proposal — Noema may refine; agree before first use)
```yaml
type_id: PDF-SEGMENT          # stable id
group: pdf                    # catalog group
version: 1
kind: atomic | composite
children: []                  # composite only: child type_ids
own_minutes: 6                # target own execution, excluding children
depends_on: [UNIT-PDF]        # type-level dependency order
inputs: [locked_transcript]   # what an instance must be given
output: segments.md           # artifact path pattern
lane: context                 # default lane
reviewer: different-worker    # who checks it
```
Body sections, in order: Purpose · Inputs · Steps · Done-check · Report (tier + lines) ·
Communication (who gets told, which channel) · Git stamp (commit message schema).

## Instance front matter (added when the copy is made)
```yaml
instance_id: U06-PDF-SEGMENT-01
type_id: PDF-SEGMENT
type_version: 1
unit: U06
segment: null                 # or S1..S8
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
status: pending | claimed | done | reviewed
claimed_by: null
claimed_at: null              # stamped from the clock — every job, so durations are measured
done_at: null
depends_on_instances: []
```

## Git stamp schema (proposal)
`<instance_id> <type_id>@v<version> <status> · <one-line change> · own <m> min`
