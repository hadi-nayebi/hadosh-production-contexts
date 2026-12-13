# REDTEAM 30 — Stored derived copies, unkeyed (planted fixture, rev1638-1213)

Source: `JSON_COMPARTMENTS_REDTEAM.md` class 30 — no `take_s`, beat
length, or root timeline cache in source JSON; duration / ASR word
table / captions / pulses are a generated cache keyed by asset
`sha256 + line_id`, regenerated on any sha change. Beat always grows
to the longest mode; shift is a warning, never a slack ERROR.
Fixture line/words synthetic; beat id is the point id `B049`.
Sublane row: GAPCLOSE-REV1638-1213 (`lane: noema`, `sublane: reviews`,
r-339(3) reviews claimable 0 so Reviews self-mints, dl16:52).

## Setup: same-length take replacement, stale derived data kept

Beat `B049`, locked line unchanged (`line_id: B049-L1`). The voice
asset is replaced: same derived duration (4.40 s, derived — never
stored in source), different internal timing (pause moved, as in
class 29) and therefore a different asset hash.

| | asset | sha256 (synthetic, truncated) | derived duration |
|---|---|---|---:|
| before | `B049_take_a.wav` | `a1a1…` | 4.40 s |
| after  | `B049_take_b.wav` | `b2b2…` | 4.40 s |

Everything a duration-only or length-only check can see is identical.
Only the hash changed — that is the whole plant: any derived copy
that survives the swap unkeyed is now silently describing take_a
while the film plays take_b (captions/pulses/word onsets off by the
moved pause, class 29 drift re-entering through the cache).

## BAD case 1 — stored derived keys in source (must ERROR)

```json
{
  "beat_id": "B049",
  "line_id": "B049-L1",
  "asset": "B049_take_b.wav",
  "take_s": 4.40,
  "beat_length_s": 5.20,
  "root_start_s": 183.75
}
```

`take_s` / `beat_length_s` / `root_start_s` are derived values
written into source. Even though each is numerically correct today,
the next take swap or pause edit makes them wrong with no structural
signal — the B016–B031 stored-duration bug one level up (class 25).
Validator must reject the keys themselves, not compare their values:
a value comparison passes until the edit that breaks it.

## BAD case 2 — unkeyed / stale cache kept after sha change (must ERROR)

```json
{
  "beat_id": "B049",
  "line_id": "B049-L1",
  "asset": "B049_take_b.wav",
  "asset_sha256": "b2b2…",
  "cache": {
    "word_table": "B049.words.json",
    "captions": "B049.captions.json",
    "pulses": "B049.pulses.json"
  }
}
```

with the cache files still generated from take_a (key `a1a1…+B049-L1`,
or no key recorded at all). Same length, same line, captions kept —
the exact plant in the class-30 row. Resolved caption/pulse times
describe take_a; nothing in source says so. Must ERROR on key
mismatch (`a1a1… != b2b2…`) and on a missing key alike: unkeyed is
not "assume current", it is unverifiable.

## GOOD case — source stores identity only, cache keyed + regenerated

```json
{
  "beat_id": "B049",
  "line_id": "B049-L1",
  "asset": "B049_take_b.wav",
  "asset_sha256": "b2b2…",
  "pause_after_s": 0.80
}
```

Generated cache (not source, never hand-edited), regenerated because
the sha changed, every entry carrying its key:

```json
{
  "key": { "asset_sha256": "b2b2…", "line_id": "B049-L1" },
  "word_table": [ { "word_id": "B049.w04", "onset_s": 3.00 } ],
  "captions": "…derived from word_table…",
  "pulses": "…derived from word_table…"
}
```

Beat length is derived at build: longest mode duration + declared
pause; if a mode swap shifts later beats, that shift is reported as
a warning for a human to accept, never a slack ERROR and never
absorbed by padding (class 30 resolution of classes 1/3/4).

## Expected validator verdicts

| Case | Verdict | Reason |
|---|---|---|
| BAD 1, values currently correct | ERROR `E30_STORED_DERIVED` | derived-time key in source, rejected structurally before any value comparison |
| BAD 1 after take swap, values now stale | ERROR `E30_STORED_DERIVED` | same; staleness is not what makes it wrong |
| BAD 2, cache key `a1a1…` vs asset `b2b2…` | ERROR `E30_CACHE_KEY_MISMATCH` | same-length replacement, old captions/word table kept |
| BAD 2, cache with no key recorded | ERROR `E30_CACHE_UNKEYED` | unkeyed derived copy is unverifiable, not current-by-default |
| GOOD, sha changed, cache regenerated keyed `b2b2…+B049-L1` | PASS | source holds identity + declared pause only; derived data regenerated |
| GOOD, mode swap grows beat, later beats shift | PASS + warning `W30_BEAT_SHIFT` | beat grows to longest mode; shift warned, never slack ERROR, never padded |

## How the validator implements the check

```python
DERIVED_KEYS = {"take_s", "duration_s", "length_s", "beat_length_s",
                "root_start_s", "word_table", "captions", "pulses"}
for beat in source.beats:
    bad = DERIVED_KEYS & beat.keys()
    if bad:
        error("E30_STORED_DERIVED", beat.id, sorted(bad))
    cache = generated_cache.get(beat.id)
    if cache is None or "key" not in cache:
        error("E30_CACHE_UNKEYED", beat.id)
    elif cache.key != {"asset_sha256": beat.asset_sha256,
                       "line_id": beat.line_id}:
        error("E30_CACHE_KEY_MISMATCH", beat.id, cache.key)
        # regenerate from current asset; never reuse, never patch times
    length = max(mode_duration(m) for m in beat.modes) + beat.pause_after_s
    if length != previous_build_length(beat):
        warn("W30_BEAT_SHIFT", beat.id, length)   # warning only
```

Notes: `asset_sha256` in source is identity, not a derived time, so
it is required, not banned — it is what makes the cache checkable.
Regeneration is whole-cache on any sha/line change; patching
individual caption/pulse times in a stale cache re-creates BAD 2
with a fresh-looking key. Next fixture per ALLOC-1611: class 31
variant rejoin state.
