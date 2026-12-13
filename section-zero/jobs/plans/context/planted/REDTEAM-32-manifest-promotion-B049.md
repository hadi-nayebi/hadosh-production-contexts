# REDTEAM-32 — staging/live manifest promotion — B049 (rev1708-1213)

Source class: `JSON_COMPARTMENTS_REDTEAM.md` class 32 (Noema n-904, replaces class 18 discipline), line 45 at head 9a3981f7. Ravi r-346(3c) dl17:20: class-32 fixture claimed sublane:reviews.

Rule under test: live is generated from a manifest hashing unit compartments + root (order, pauses, variant defaults, music anchors); promotion is a pointer swap to a manifest hash; direct live edits have no route. Manifest hash recomputed != promoted hash = ERROR; a root-only change (pause/default) changes the manifest hash.

Beat: B049 (point id only, root pause before B049). No stored duration anywhere in this fixture: no `duration_s`, `length_s`, or `take_s`; pauses are root values in the manifest, never derived seconds copied into a unit.

## Promoted manifest (baseline)

```json
{
  "manifest": {
    "units": [
      { "unit": "unit-05", "sha256": "aaaa1111" },
      { "unit": "unit-06", "sha256": "bbbb2222" }
    ],
    "root": {
      "order": ["unit-05", "unit-06"],
      "pauses": { "before:B049": 0.8 },
      "variant_defaults": { "variant-b049": "A" },
      "music_anchors": [{ "beat": "B049", "bar": 1 }]
    },
    "manifest_sha256": "promoted-hash-0001"
  },
  "live_pointer": "promoted-hash-0001"
}
```

## BAD — root-only pause change, same promoted hash claimed

Unit hashes are identical; only the root pause before B049 changed 0.8 -> 1.4, with a CHANGELOG reason. It is a different film and cannot pass as the same promotion.

```json
{
  "manifest": {
    "units": [
      { "unit": "unit-05", "sha256": "aaaa1111" },
      { "unit": "unit-06", "sha256": "bbbb2222" }
    ],
    "root": {
      "order": ["unit-05", "unit-06"],
      "pauses": { "before:B049": 1.4 },
      "variant_defaults": { "variant-b049": "A" },
      "music_anchors": [{ "beat": "B049", "bar": 1 }]
    },
    "manifest_sha256": "promoted-hash-0001",
    "changelog": "pause before B049 lengthened for pacing"
  },
  "live_pointer": "promoted-hash-0001"
}
```

Expected validator result:

```text
ERROR E32_MANIFEST_HASH_MISMATCH promoted-hash-0001:
  recomputed manifest hash != promoted hash
  root.pauses.before:B049 1.4 != promoted 0.8 (units unchanged)
  a CHANGELOG reason explains the change; it does not make it the same film
```

## BAD2 — direct live edit, manifest untouched

```json
{
  "live_edit": { "beat": "B049", "variant_default": "B" },
  "live_pointer": "promoted-hash-0001"
}
```

Expected validator result:

```text
ERROR E32_DIRECT_LIVE_EDIT B049:
  live state differs from manifest promoted-hash-0001
  (variant-b049 default B != manifest A); direct live edits have no route —
  change root.variant_defaults, recompute manifest, promote by pointer swap
```

## BAD3 — variant default flipped in root, hash not recomputed

```json
{
  "manifest": {
    "units": [
      { "unit": "unit-05", "sha256": "aaaa1111" },
      { "unit": "unit-06", "sha256": "bbbb2222" }
    ],
    "root": {
      "order": ["unit-05", "unit-06"],
      "pauses": { "before:B049": 0.8 },
      "variant_defaults": { "variant-b049": "B" },
      "music_anchors": [{ "beat": "B049", "bar": 1 }]
    },
    "manifest_sha256": "promoted-hash-0001"
  },
  "live_pointer": "promoted-hash-0001"
}
```

Expected validator result:

```text
ERROR E32_MANIFEST_HASH_MISMATCH promoted-hash-0001:
  root.variant_defaults.variant-b049 B != promoted A (units unchanged)
```

## GOOD — root change recomputed and promoted by pointer swap

```json
{
  "manifest": {
    "units": [
      { "unit": "unit-05", "sha256": "aaaa1111" },
      { "unit": "unit-06", "sha256": "bbbb2222" }
    ],
    "root": {
      "order": ["unit-05", "unit-06"],
      "pauses": { "before:B049": 1.4 },
      "variant_defaults": { "variant-b049": "A" },
      "music_anchors": [{ "beat": "B049", "bar": 1 }]
    },
    "manifest_sha256": "promoted-hash-0002",
    "changelog": "pause before B049 lengthened for pacing"
  },
  "live_pointer": "promoted-hash-0002"
}
```

Expected validator result:

```text
PASS manifest promoted-hash-0002: recomputed hash == promoted hash;
live_pointer swapped 0001 -> 0002; root-only pause change produced a
new manifest, not a silent same-film edit; no stored duration.
```

## Acceptance

- BAD fails with `E32_MANIFEST_HASH_MISMATCH` although every unit hash is unchanged and a CHANGELOG reason exists.
- BAD2 fails with `E32_DIRECT_LIVE_EDIT` even though the manifest itself is untouched.
- BAD3 fails with `E32_MANIFEST_HASH_MISMATCH` on variant default alone.
- GOOD passes only after recompute + pointer swap to the new hash.
- No `duration_s`, `length_s`, or `take_s` key appears in any plant; lengths are derived, never stored.
