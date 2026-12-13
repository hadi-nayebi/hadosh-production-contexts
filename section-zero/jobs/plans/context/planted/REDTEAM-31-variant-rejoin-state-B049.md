# REDTEAM-31 — variant rejoin state pop — B049 (rev1653-1213)

Source class: `JSON_COMPARTMENTS_REDTEAM.md` class 31 (Noema n-904), extending classes 8 (A/B fork/rejoin variants) and 20 (leftover visuals bleeding past their beat). Ravi r-342(b): class-31 fixture claimed sublane:reviews.

Rule under test: each A/B option declares a fork/rejoin state contract — camera, visible layers, opacity, music phase at rejoin. Visibility is interval-derived; no held keyframes past rejoin. An option whose end-state differs from the rejoin contract is an ERROR, checked per option, even when that option is internally valid.

Beat: B049 (point id only). No stored duration anywhere in this fixture: no `duration_s`, `length_s`, or `take_s`; option length is derived from its take file, and downstream beats anchor to the rejoin, never to stored seconds.

## Shared fork/rejoin contract

```json
{
  "variant": {
    "id": "variant-b049",
    "fork": "B049",
    "rejoin": "B049",
    "default": "A",
    "fork_state": {
      "camera": { "shot": "wide", "zoom": 1.0 },
      "visible_layers": ["local-space-13"],
      "opacity": { "local-space-13": 1.0, "map": 0.0 },
      "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
    },
    "rejoin_state": {
      "camera": { "shot": "wide", "zoom": 1.0 },
      "visible_layers": ["local-space-13"],
      "opacity": { "local-space-13": 1.0, "map": 0.0 },
      "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
    }
  }
}
```

## BAD — option B ends zoomed / map-visible

Option B is internally valid: its voice does not overlap, its layers end inside the option, its anchors resolve (classes 1–7, 8, and 20 pass inside the option). It fails only at the rejoin boundary.

```json
{
  "option": "B",
  "beats": ["B049"],
  "end_state": {
    "camera": { "shot": "zoomed", "zoom": 2.4 },
    "visible_layers": ["local-space-13", "map"],
    "opacity": { "local-space-13": 1.0, "map": 1.0 },
    "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
  }
}
```

Expected validator result:

```text
ERROR E31_REJOIN_STATE_MISMATCH variant-b049 option B:
  camera zoomed/2.4 != rejoin wide/1.0
  visible_layers [local-space-13, map] != rejoin [local-space-13]
  opacity.map 1.0 != rejoin 0.0
```

The pop is the defect: switching the default from A to B would snap camera and map visibility at rejoin, although nothing inside option B is malformed.

## BAD2 — held keyframe past rejoin, visibility not interval-derived

```json
{
  "option": "B",
  "layers": [
    {
      "id": "map",
      "visibility_keyframes": [
        { "at": "B049+0.0", "opacity": 1.0, "hold": "past-rejoin" }
      ]
    }
  ],
  "end_state": {
    "camera": { "shot": "wide", "zoom": 1.0 },
    "visible_layers": ["local-space-13"],
    "opacity": { "local-space-13": 1.0, "map": 0.0 },
    "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
  }
}
```

Expected validator result:

```text
ERROR E31_HELD_KEYFRAME_PAST_REJOIN variant-b049 option B layer map:
  visibility is held by keyframe past rejoin, not derived from a
  [from, to) interval ending at or before rejoin
```

Declaring a matching `end_state` does not rescue BAD2: a held keyframe can still bleed past rejoin (class 20), so the representation itself is rejected. Visibility must be interval-derived, e.g. `"interval": { "from": "B049+0.0", "to": "rejoin" }` with opacity resolved from that interval.

## BAD3 — music phase mismatch at rejoin

Camera and layers match the contract; only the music phase does not.

```json
{
  "option": "B",
  "end_state": {
    "camera": { "shot": "wide", "zoom": 1.0 },
    "visible_layers": ["local-space-13"],
    "opacity": { "local-space-13": 1.0, "map": 0.0 },
    "music_phase": { "anchor": "B049", "bar": 2, "phase": 0.5 }
  }
}
```

Expected validator result:

```text
ERROR E31_REJOIN_STATE_MISMATCH variant-b049 option B:
  music_phase bar 2 phase 0.5 != rejoin bar 1 phase 0.0
```

## GOOD — both options match the contract at rejoin

```json
{
  "options": [
    {
      "option": "A",
      "beats": ["B049"],
      "layers": [
        { "id": "map", "interval": { "from": "B049+0.0", "to": "rejoin" }, "opacity": 0.0 }
      ],
      "end_state": {
        "camera": { "shot": "wide", "zoom": 1.0 },
        "visible_layers": ["local-space-13"],
        "opacity": { "local-space-13": 1.0, "map": 0.0 },
        "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
      }
    },
    {
      "option": "B",
      "beats": ["B049"],
      "layers": [
        { "id": "map", "interval": { "from": "B049+0.0", "to": "rejoin" }, "opacity": 0.0 }
      ],
      "end_state": {
        "camera": { "shot": "wide", "zoom": 1.0 },
        "visible_layers": ["local-space-13"],
        "opacity": { "local-space-13": 1.0, "map": 0.0 },
        "music_phase": { "anchor": "B049", "bar": 1, "phase": 0.0 }
      }
    }
  ]
}
```

Expected validator result:

```text
PASS variant-b049: options A and B both declare fork/rejoin state
contracts; camera, visible layers, opacity, and music phase match
rejoin_state at rejoin; visibility interval-derived; no held
keyframes past rejoin; no stored duration.
```

## Acceptance

- BAD fails with `E31_REJOIN_STATE_MISMATCH` although option B is internally valid.
- BAD2 fails with `E31_HELD_KEYFRAME_PAST_REJOIN` even though its declared end-state matches.
- BAD3 fails with `E31_REJOIN_STATE_MISMATCH` on music phase alone.
- GOOD passes for both options, default and non-default alike.
- No `duration_s`, `length_s`, or `take_s` key appears in any plant; lengths are derived, never stored.
