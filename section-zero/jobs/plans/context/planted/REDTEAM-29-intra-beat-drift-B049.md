# REDTEAM-29 — intra-beat drift — B049 (planted fixture, rev1623-1213; PRIMARY rev1718-1213)

Primary fixture for class 29 (Ravi r-348(a) dl17:35, rev1718-1213): the
fixture existed since rev1623 but content grep `REDTEAM-29` was 0 (title
had a space), so primary lookup missed it, and camera/SFX were prose-only.
Both fixed below; core BAD/GOOD logic unchanged (W1 ok5/partial0/wrong0).
Source: `JSON_COMPARTMENTS_REDTEAM.md` class 29 — speech-coupled
camera/SFX/layer events anchor to `word_id` or `voice_end+offset`;
bare beat-local seconds only for declared beat-start events.
Fixture line/words are synthetic; beat id is the point id `B049`.
No duration stored anywhere below (class 25/30): take length is
derived from the asset + word table, never a source field.

## Setup: one beat, two takes, same derived duration

Take B inserts a +0.6 s internal pause before `turns`, then recovers
the 0.6 s in later word spacing/tail, so derived duration is
unchanged. Beat length, pauses, and every later beat are therefore
identical — only the inside of the beat moved. This is the case
classes 1–28 cannot see: no overlap, no duration change, no
absolute time.

Word-onset table (beat-local seconds, per take, from ASR on that
file; `word_id` is stable across takes — never a bare index, class 26):

| word_id    | word   | take_a onset | take_b onset | delta |
|------------|--------|-------------:|-------------:|------:|
| B049.w01   | watch  |         0.40 |         0.40 |  0.00 |
| B049.w02   | the    |         0.80 |         0.80 |  0.00 |
| B049.w03   | arrow  |         1.10 |         1.10 |  0.00 |
| —          | (internal pause, take_b +0.6 s) | | | |
| B049.w04   | turns  |         2.40 |         3.00 | +0.60 |
| B049.w05   | toward |         2.90 |         3.50 | +0.60 |
| B049.w06   | us     |         3.40 |         3.85 | +0.45 |
| voice_end  |        |         4.40 |         4.40 |  0.00 |

Intended event in both cases: reveal layer `arrow-highlight`
exactly on the word "turns" (speech-coupled layer event).

## BAD case — bare beat-local seconds (must ERROR)

```json
{
  "beat_id": "B049",
  "events": [
    {
      "id": "ev-arrow-highlight",
      "kind": "layer",
      "layer": "arrow-highlight",
      "coupling": "speech",
      "anchor": { "type": "beat_local_s", "at_s": 2.40 }
    }
  ]
}
```

Resolved: take_a 2.40 = on "turns" (coincidentally correct);
take_b 2.40 = 0.60 s BEFORE "turns" (3.00) — picture leads voice.
The validator must reject this structurally, on take_a too: a check
that only compares resolved times against one take would pass it
until the take swap, which is exactly the drift being planted.

## GOOD case — anchored to word_id (must PASS)

```json
{
  "beat_id": "B049",
  "events": [
    {
      "id": "ev-arrow-highlight",
      "kind": "layer",
      "layer": "arrow-highlight",
      "coupling": "speech",
      "anchor": { "type": "word", "word_id": "B049.w04", "offset_s": 0.0 }
    },
    {
      "id": "ev-bg-fade-in",
      "kind": "layer",
      "layer": "bg",
      "coupling": "beat_start",
      "anchor": { "type": "beat_start", "at_s": 0.0 }
    }
  ]
}
```

Resolved: take_a 2.40, take_b 3.00 — follows the voice in both.
`ev-bg-fade-in` is the control: bare seconds are legal only because
it is declared `coupling: "beat_start"` (not speech-coupled).
A `voice_end` anchor, e.g. `{"type":"voice_end","offset_s":-0.20}`,
is equally legal for speech-coupled events; it resolves to 4.20 in
both takes here.

## Expected validator verdicts

| Case | Take | Verdict | Reason |
|------|------|---------|--------|
| BAD  | a    | ERROR `E29_INTRA_BEAT_DRIFT` | speech-coupled + bare seconds, even though sync is coincidentally right |
| BAD  | b    | ERROR `E29_INTRA_BEAT_DRIFT` | same; resolved event also leads `B049.w04` by 0.60 s |
| GOOD | a    | PASS | resolves 2.40 = `B049.w04` onset |
| GOOD | b    | PASS | resolves 3.00 = `B049.w04` onset; beat_start control unaffected |
| GOOD with `word_id: "B049.w99"` | either | ERROR `E29_ANCHOR_WORD_MISSING` | word_id not in beat's word table |
| BAD2 camera `ev-cam-push` speech + `beat_local_s at_s:2.40` | a and b | ERROR `E29_INTRA_BEAT_DRIFT` | camera is speech-coupled; bare seconds unwritable |
| BAD3 sfx `ev-sfx-whoosh` speech + `beat_local_s at_s:2.40` | a and b | ERROR `E29_INTRA_BEAT_DRIFT` | SFX is speech-coupled; bare seconds unwritable |
| GOOD2 camera+sfx anchored `word_id:"B049.w04"` | a / b | PASS | resolve 2.40 / 3.00, follow the +0.6 s internal pause |

## How the validator implements the check

Rule: `anchor` is a discriminated union — exactly one of `word`
(+`word_id`, `offset_s`), `voice_end` (+`offset_s`), or `beat_start`
(+`at_s`). There is no bare-seconds anchor type for speech-coupled
events, so the wrong state is unwritable, not merely flagged after
the fact.

```python
for ev in beat.events:                      # kind in camera|sfx|layer|pulse|reveal
    a = ev.anchor
    if ev.coupling == "speech" and a.type not in ("word", "voice_end"):
        error("E29_INTRA_BEAT_DRIFT", beat.id, ev.id,
              "speech-coupled event anchored in bare beat-local seconds")
    if a.type == "beat_start" and ev.coupling != "beat_start":
        error("E29_INTRA_BEAT_DRIFT", beat.id, ev.id,
              "beat_start anchor on non-beat-start event")
    if a.type == "word" and a.word_id not in beat.word_table:
        error("E29_ANCHOR_WORD_MISSING", beat.id, ev.id, a.word_id)
    t = resolve(a, take)                    # per take, from its word table
    if not (0 <= t <= beat_length):         # class 26/7 bound, rechecked
        error("E29_ANCHOR_OUTSIDE_BEAT", beat.id, ev.id, t)
```

Notes: `coupling` is required on every camera/SFX/layer event
(absent = schema ERROR, so an author cannot dodge the rule by
omitting it); resolution is per take, so swapping take_a→take_b
needs no JSON edit in the GOOD case; the BAD case fails before any
timing comparison, on either take. Next fixtures per ALLOC-1611:
class 30 stored derived copies, then class 31 variant rejoin state.

## Camera/SFX plants (rev1718-1213, class 29 extends beyond layer/pulse)

BAD2/BAD3 (must ERROR both takes): speech-coupled camera push and SFX
whoosh on "turns", anchored bare beat-local seconds — same drift as the
layer BAD, different kinds; kind does not exempt an event from class 29.

```json
{ "beat_id": "B049", "events": [
  { "id": "ev-cam-push", "kind": "camera", "coupling": "speech",
    "anchor": { "type": "beat_local_s", "at_s": 2.40 } },
  { "id": "ev-sfx-whoosh", "kind": "sfx", "coupling": "speech",
    "anchor": { "type": "beat_local_s", "at_s": 2.40 } } ] }
```

GOOD2 (must PASS both takes): same camera/SFX events anchored to the word.

```json
{ "beat_id": "B049", "events": [
  { "id": "ev-cam-push", "kind": "camera", "coupling": "speech",
    "anchor": { "type": "word", "word_id": "B049.w04", "offset_s": 0.0 } },
  { "id": "ev-sfx-whoosh", "kind": "sfx", "coupling": "speech",
    "anchor": { "type": "word", "word_id": "B049.w04", "offset_s": 0.0 } } ] }
```

Resolved GOOD2: take_a 2.40, take_b 3.00 for both kinds. Acceptance:
grep `REDTEAM-29` in this file >=1; BAD/BAD2/BAD3 ERROR `E29_INTRA_BEAT_DRIFT`
on both takes; GOOD/GOOD2 PASS; missing word ERROR; no stored duration.
Check rev1718-1213.
