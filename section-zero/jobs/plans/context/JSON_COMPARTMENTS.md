# JSON COMPARTMENTS — spec (migration worker owns the schema body; do not edit it here)

## Findings (JSONC-STUDY-STRUCTURE)

Learning, 2026-12-13 16:50 EST, row 22129. Spec body absent at study time, so the
draft under test is the design stated in `JSON_COMPARTMENTS_REDTEAM.md`: no
absolute film time below root; beat = closed box in beat-local seconds; one
voice onset for all modes; cross-beat items at unit level anchored to beat IDs
+ local offsets; pauses as values; root times derived only. Verdict per class:
**prevents** = wrong state cannot be written in that structure; **allows** =
structure alone does not stop it, the validator ERROR in the red-team table is
load-bearing and must exist as a planted-case test (row 22169, held).

How timeline formats solve it (sources read this run):
- OTIO: clip position is not stored on the clip; track children lay end to
  end, gaps are explicit, `source_range` is in the clip's own frame and
  `range_in_parent()` is derived; parent duration sums children. This is the
  strongest external precedent for classes 2/9/10/25 — and its warning:
  `source_range.duration` IS a stored duration, so copying OTIO literally
  re-admits class 25. Our beat must derive duration from the asset file.
  https://opentimelineio.readthedocs.io/en/v0.18.0/tutorials/otio-timeline-structure.html#multiple-tracks
  https://opentimelineio.readthedocs.io/en/stable/_sources/tutorials/time-ranges.md.txt
- Remotion: `<Sequence from>` shifts the frame children see (beat-local time,
  cascading when nested) and `<Series>` positions children end to end from
  their durations — precedent for 2/7/20. Its warnings: `from` is an absolute
  parent offset (allows class 2 drift if hand-written per beat; we must use
  Series-style ordering, never per-beat `from`), `durationInFrames` defaults
  to Infinity (allows class 20 bleed; our schema must require an end), and
  `playbackRate` exists (allows class 22; our schema must not have the field).
  https://www.remotion.dev/docs/sequence
- SMIL/MLT nested time (general practice, no source fetched this run):
  nested containers (`<par>`/`<seq>`, MLT playlists/tractors) give children a
  local clock — same shape as ours; neither prevents stored absolute offsets
  inside a child, so classes 2/21 still need the schema ban, not the nesting.

| # | Verdict | Why / source |
|---|---|---|
| 1 overlap | prevents | Beat length derives from longest-mode take; next beat starts after by construction (OTIO end-to-end track). Tail<0 still writable → validator ERROR load-bearing. |
| 2 drift after insert | prevents | No stored film start; prefix-sum only (OTIO range_in_parent derived). Ban on stray time keys is validator work. |
| 3 per-mode copies | prevents | One onset field; modes = asset ids only. No format precedent needed; schema has no per-mode time slot. |
| 4 clone swap length | prevents | Asset-id swap + derived length; later beats move together. take_s must not be stored (class 30). |
| 5 music seams | allows | Beat-ID anchor prevents drift, but bar-grid/ducking correctness is not structural; validator + derived ducking required. |
| 6 captions | allows | Beat-local cues prevent film-time drift; CPS/wording/ASR match are validator checks. |
| 7 camera crossing | prevents | Unit-level from/to anchors only; beat-local keys bounded by derived length (Remotion Sequence window). |
| 8 A/B variants | allows | Fork/rejoin anchoring prevents downstream drift; per-option validity is validator work. |
| 9 insert/retire/rename | prevents | Ordered ID list, IDs not positions (OTIO children order); duplicate/retired anchors = validator. |
| 10 unit reorder | prevents | Ordered root list, no stored unit start. Order vs UNITS.md = validator. |
| 11 include duplication | allows | Nothing structural stops double-include; resolved-ID uniqueness check required. |
| 12 missing assets | allows | Registry + ids only; existence/sha on branch HEAD = validator. |
| 13 silent beats | prevents | hold_s XOR voice in schema; hold>0 = validator. |
| 14 SFX | allows | Beat-local list bounds placement; approved-id list = validator. |
| 15 pulses word_index | allows — superseded | Bare index shifts on variant insert; class 26 word_id replaces it. Do not implement 15 as written. |
| 16 deep links | prevents | ID→computed start, no lookup table to go stale. |
| 17 lazy loading | prevents | Load list derived from same timeline/registry; no second times list exists. |
| 18 staging/live | allows — superseded | Process discipline only; class 32 manifest replaces it. Do not implement 18 as written. |
| 19 stale push | allows | Not a JSON-structure property; pusher parent-sha check required. |
| 20 layer bleed | prevents | Layers inside beat or anchored span with explicit end (contra Remotion Infinity default — end must be required). |
| 21 wrapper offsets | prevents | No offset field in schema (contra Remotion `from` per child). |
| 22 pace/stretch | prevents | No rate field in schema (contra Remotion playbackRate); pace band = warning on asset. |
| 23 wording drift | allows | line_id indirection prevents text duplication; ASR-vs-locked = validator. |
| 24 runtime | prevents | Derived only, no stored field; over-budget = warning, never truncation (Hadi 15:18). |
| 25 stored duration | prevents | Duration derived from file (contra OTIO stored source_range.duration — do not copy that field). |
| 26 word_id anchoring | prevents | Stable word IDs; take swap re-derives onsets. Word-table vs locked line = validator. |
| 27 pause density | allows | Pauses-as-values prevents drift, not density; unit-level bounds = validator. |
| 28 music phase | allows | Anchor+bar/phase_continuity declaration is structural, seam-on-grid is validator. |
| 29 intra-beat drift | prevents | Speech-coupled events anchor to word_id/voice_end; bare seconds only beat-start-declared. |
| 30 stored derived copies | prevents | Generated cache keyed by asset sha256+line_id; source holds no derived times. Resolves 1/3/4 slack question: beat grows, shift warns. |
| 31 variant rejoin pop | allows | State contract declared per option; equality at rejoin = validator. |
| 32 manifest promotion | prevents | Live = pointer to manifest hash over units+root; direct live edit has no route. Root-only change changes hash. |

Bottom line for the migration worker: structure alone prevents 19/32; the
other 13 (5,6,8,11,12,14,19,23,27,28,31 + superseded 15/18) live or die by
the validator's planted cases. Two classes must be implemented in their
superseding form only (15→26, 18→32), and two external fields must NOT be
copied (OTIO stored duration → class 25; Remotion per-child `from`/
`playbackRate`/Infinity duration → classes 2/20/21/22).
