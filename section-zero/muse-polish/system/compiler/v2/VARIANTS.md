# Variants — A/B versions of a stretch (generic, `muse-scene/2`)

Hadi, 2026-12-11 21:29: a stretch (one beat or a run of beats) can hold several versions at once. The live player
offers them; versions coexist until a decision keeps one, drops one, or plays both in sequence. The player knows
only the word `variants` — nothing about any film.

## JSON

Top level `variants` (an object; fragments may supply it with `"$include"`):

```json
"variants": {
  "alt-b040": {
    "fork_beat": "B040", "rejoin_beat": "B041",   // beats name the fork/rejoin; seconds are DERIVED
    "default": "a", "decided": null,             // decided: set by ALT-SELECT (Hadi's pick)
    "options": [
      {"id": "a", "label": "A · now", "inline": true, "beats": ["B040"]},
      {"id": "b", "label": "B · take another picture", "picture": "own",
       "beats": [{"id": "B040", "timing": {"hold_s": 2.85}, "written": {"narration": "..."}, "src": "..."}],
       "nodes": [ ...scene nodes, times on the option clock (0 = fork)... ],
       "audio": [ {"id": "...", "beat": "B040", "at": 0.33, "asset": "...", "voices": {...}} ]}
    ]
  }
}
```

* **Exactly one option is `inline`**: the stretch as it already sits in the timeline (`beats` = ids from fork_beat
  up to, not including, rejoin_beat). A film with no choice made plays this — so identity renders and the final
  render never change by adding variants.
* **Every other option is a complete container** on its own clock (0 = fork): its own beats
  (narration = its transcript), its own nodes (its picture: caption card now, its own visual layer later), its own
  audio (a Ravi TTS draft or a Hadi clone take whose words match the narration exactly). Asset ids come from the
  top-level `assets`. Option beats are compartments exactly like film beats (`timing` is one of `src` range,
  `hold_s`, or `lead_s`+take+`tail_s`, plus `pause_after_s`); the option length is the sum of its beats and is
  never stored. A clip's `at` is beat-local speech onset (derived from `lead_s` in a lead/tail beat, never stored
  there) — in a one-beat option that is the option clock, as before. No fork/rejoin/length seconds are stored
  anywhere: beat compartments derive every film time (see the schema doc), and the validator ERRORs on stored
  seconds.
* **Runtime** (Hadi 2026-12-11 22:01, `plans/context/RUNTIME_BUDGET.md`): alternatives add NO runtime — only the
  inline/default content is the film. `"sequence": true` on a group marks it for ALT-SEQUENCE (both versions one
  after the other); the validator then counts every non-inline option's full length on top.
* `picture: "own"` — the film underneath holds at the fork frame and the option's nodes draw on top.
  `picture: "base"` — no own picture; the film underneath is retimed linearly across the option's length (for a
  wording/pace change over the same visuals).

## `scope: "unit"` — a whole unit as the stretch

`"scope": "unit"` (the only other scope; absent or `"beat"` is the stretch above) makes the group span one whole
unit, so a unit can hold several complete versions (e.g. alternate openings) behind the same circle UI:

```json
"alt-u01": {
  "scope": "unit", "unit": "U01",
  "fork_beat": "B001", "rejoin_beat": "B008",    // the unit's FIRST and LAST beats
  "default": "a", "decided": null,
  "options": [
    {"id": "a", "label": "A · now", "inline": true, "beats": ["B001", "...", "B008"]},
    {"id": "b", "label": "B · other opening", "picture": "own", "src": "...",
     "beats": [ ...a full unit container: beat compartments, each with written.narration,
                captions (beat-local at), visual.nodes (beat-local) and a src... ],
     "visual": {"nodes": [ ...unit-local layers; "@B003" anchors name this option's beats... ]},
     "nodes": [ ...option-local layers... ],
     "audio": [ {"id": "...", "beat": "B001", "asset": "...", "voices": {...}} ]}
  ]
}
```

* Fork = the unit's first beat start; **rejoin = the unit's last beat END** — the next unit's hinge — so
  `rejoin_beat` is the last beat *inside* the unit (unlike beat scope, where it is the first beat after the
  stretch). `fork_beat`/`rejoin_beat` may be omitted and are filled from the unit; if present they must match,
  and the player refuses a group whose fork/rejoin disagree with its unit. The validator ERRORs on a fork that
  is not the unit's first beat, a rejoin outside the unit, an inline option whose beats are not exactly the
  unit's beat range, or more/fewer than one inline option.
* Every non-inline option is a **full unit container**: its own beat compartments (own transcript, captions,
  audio takes, beat `visual.nodes`), its own unit-local `visual.nodes` and/or option-local `nodes`. Every beat
  and every layer carries a `src` (decision link) — the validator ERRORs without one. Audio clips name an
  option beat; `at` is beat-local or derived from `lead_s`. Nothing stores film seconds.
* Playback is the same machinery: default/inline plays the film untouched (identity renders unchanged); a chosen
  container plays on its own clock from the fork, everything after the rejoin shifts by the length difference,
  and with `picture: "own"` the inline unit's beat/unit layers are hidden under the container. The circle UI is
  unchanged (small A/B/C circles, 5→1 countdown on the default, rejoin circles jump back); `film.variants()`
  reports `scope` and `unit` beside fork/rejoin. Unit options come from JSON only — the player stays
  video-agnostic and knows no unit ids.

## Timing

The player builds a **viewer timeline**: before the fork, viewer = scene time. Inside a chosen container, the
container plays at `viewer - fork`. After it, scene time = viewer time − Σ(length − (rejoin − fork)) over the chosen
containers before. Beats, audio clips (incl. gain keys), music edits (later joins move with the film; the segment
that spans the change keeps playing into its next bars), `music.fadeOut` and `integration.playUntil` move with it.
Voice clips of the inline stretch are replaced by the option's clips; music plays through.

## Player (compiler/v2)

* `MuseScene.load(url, stage, {alt: {group: option}})`; `film.variants()`, `film.choices()`, `film.setChoices(c)`
  (returns the new viewer spec), `film.toBase(v)`, `film.toViewer(t)`; `film.spec` = viewer-time copy,
  `film.base` = the scene as written. `MuseScene.parseAlt('g:o,g2:o2')` / `formatAlt`.
* `MuseAudio.create(...).setSpec(spec, T)` swaps the timeline, loading only takes not decoded yet.
* Live page (`live.js`): URL `?alt=alt-b040:b` reproduces a choice (only non-default picks are written).
  UX (Hadi 2026-12-11 22:23: no pop-up cards, never cover the video): one small circle per version, labelled
  A, B, C… in option order (the option label is only the tooltip / screen-reader name).
  - Where: portrait = right end of the control row under the video (Play / skip / time); landscape = bottom-right
    corner, inside the letterbox margin when there is one, else 28 px circles at 80 % opacity in the bottom 10 %
    corner (the landscape control row keeps room for them). Visual circle 28–34 px, tap target 40×44 px.
  - Fork cue: 5 s before the fork beat the circles light up; the circle that plays if nobody taps (the default /
    current pick) is filled and carries a thin ring draining 5→1 with a small number. Tap a circle = that version
    from the fork. No tap = the default plays.
  - Rejoin cue: for 5 s after the chosen version ends, the circles light up again, watched ones carry a small tick,
    the ring drains on the current one. Tap another circle = jump to fork − 4 s on that version (no fork cue that
    pass). No tap = the film just continues.
  - Otherwise the nearest group's circles stay small and dim in the control row (hidden with the landscape controls);
    tap = switch version at the same moment.
  - Once every version was watched: press and hold a circle (0.6 s) = keep it → `?pick=group:option` in the URL
    (send the link to the editor; ALT-SELECT records it as `decided`); the kept circle gets a gold outline and a
    tiny "hold = keep" hint shows beside the circles.
  - `window.museLive.alt`: `groups()`, `choices()`, `set(g, id, at)`, `tap(id, long)`, `state()`, `show(t)`.
* Capture/final render (`player.html`, `capture2.py`) load without choices → inline content only, no overlay.
  A `decided` non-inline option must be spliced into the timeline (ALT-SELECT) before the final render; the
  validator warns until then.

## Validator (`tools/validate_scene.py`, compartments in `tools/validate_compartments.py`)

fork/rejoin beats exist; stored fork/rejoin/length seconds are ERRORs (derived, never stored); ids unique;
`default` (and `decided` if set) name an option; exactly one inline option whose beats equal the timeline span
(for `scope: "unit"`, exactly the unit's range, fork = first beat, rejoin = last beat); every other option
self-contained: beat compartments with one timing form, captions/audio beat-local, node times inside the derived
option length, assets exist. Planted cases: `tools/test_compartments.py` (valid unit variant accepted; rejoin
outside the unit, wrong fork, inline mismatch and a missing beat `src` refused).
Runtime printed two ways (`RUNTIME default-only … | with ALT-SEQUENCE groups in full …`): past 17:00 (reserve line)
WARN, past 20:00 (cap) ERROR.

## Jobs

`plans/playbooks/ALT.md` on `muse/sz-jobs`: ALT-ADD-<BEAT>, ALT-SELECT-<GROUP>, ALT-MERGE-<GROUP>,
ALT-SEQUENCE-<GROUP>, ALT-DROP-<GROUP>.
