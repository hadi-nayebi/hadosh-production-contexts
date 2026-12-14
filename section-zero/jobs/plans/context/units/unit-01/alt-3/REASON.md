# ALT opening 3 — opening camera move (row 8454, UALT-U01-3)

Default: approved Unit 1 v9 (`../unit-01-APPROVED-v9.pdf`, sha256
3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98, Hadi
approved 100% 2026-12-12 18:26 EST) keeps playing. This is one reasoned
alternate for the A/B circles; it never blocks on Hadi's pick and never
silently replaces the default. Voice: Ravi TTS only (no clone voice
until Hadi calls the final run, 2026-12-13 17:32); the wording is the
approved wording, unchanged, so no new line is being tested — only the
camera.

## The one change

A slow push-in over B001–B002, everything else unchanged. The shot opens
wider than the approved framing and lands exactly on it, so the variant
rejoins the approved picture frame-for-frame at B003 and the total stays
40.09 s (0 s delta).

| Beat | Default (approved v9) | ALT-3 (opening camera move) |
|---|---|---|
| B001 | Wide, still workshop for the whole question (`../desc_v4.json` P01–P02) | Opens wider (camera scale 0.94, more workshop around the table); slow push-in eases in across the beat, scale 0.94 → 0.975, slight drift toward table centre. CRT flash, WORDS and NUMBERS still land on their spoken words |
| B002 | Same locked wide shot; pages turn, ENGLISH lands | Push-in eases out across the beat, scale 0.975 → 1.00, and settles exactly on the approved framing as "one thing" lands |
| B003–B008 | approved | unchanged, frame for frame |
| B009 | rejoin hinge, camera pushes down onto the tray | unchanged, outside the variant container — and now the film's second camera move, as ARC-1/ARC-2 describe |

The move is stored beat-local in the B001 and B002 compartments only
(`variants.proposed.json`: `visual.layers[0].move.anchor` = beat +
from_frac/to_frac, scale/pan values, ease smooth-in-out). No film
seconds are stored anywhere in the variant: option beats carry
`timing.lead_s` + `timing.hold_s` (pause after speech, derived from the
approved desc_v4 windows) and `src` on every beat and layer.

## Why — purpose and camera reasoning

ARC cite: ARC-1 Opening is "its own camera move", separate from ARC-2
1D's second camera move at the tray (`plans/context/HADI_ARC_20261211-1635.md`
ARC table rows 1–2, src: hadi-chat 2026-12-11 16:35 ARC-1). The approved
unit spends that move entirely at the end: `../STRENGTHS_WEAKNESSES.md`
weakness 1 measures no camera key for the first 38.7 s (P01–P13, desc_v4
P01 opens "Wide, still workshop"; first move is the tray push-down at
38.74 s). ALT-3 gives the opening its own move without touching a word:
the viewer is drawn from the room toward the table while the question is
asked, and the tray push-down at B009 becomes the second, distinct move
ARC-2 calls for.

Outside source: a push-in — the camera physically moving closer, as
opposed to a zoom — is the standard grammar for drawing attention to a
subject and building intimacy/tension, and slow push-ins are typically
barely noticeable while they work: "most are slow and hard to notice.
You feel drawn closer before you see the camera move"
(https://filmdaft.com/what-is-a-push-in-shot-in-film-definition/,
checked 2026-12-13). A slow push "covers roughly 1–3 feet over 6–10
seconds. Ease in and out; an abrupt start or stop looks like a mistake"
(https://flashboards.yaroflasher.com/learn/camera-movement/dolly-shot/,
checked 2026-12-13) — ALT-3's move spans the two opening beats
(~9.4 s of screen time in the approved clock), eased at both ends, which
is exactly that register. Because the camera travels rather than zooms,
foreground (table edge, book) slides against the background shelves —
parallax that makes the workshop read three-dimensional from the first
seconds, which a locked wide shot cannot do.

Strengths protected (`../STRENGTHS_WEAKNESSES.md` strengths 1–2, 6):
WORDS-from-book and NUMBERS-from-computer still land on their spoken
words (the move is slow enough not to fight the landings); the curl
arrow, sign reveal and empty-tray rejoin are untouched; B003 onward is
identical to the default, so the A/B difference is exactly one variable.

## Risks, named

1. Wider opening needs picture beyond the approved frame edge (more
   wall/shelving at scale 0.94). If the room asset does not extend that
   far, ALT-ADD-B001 either extends the room plate or starts at 0.97
   (a one-value change; the move gets subtler, the shape is unchanged).
   The PDF panels P01–P03 simulate the wider framing by insetting our
   own approved frames and are labelled NEW VISUAL (not yet in film).
2. A moving camera under the WORDS/NUMBERS landings could make the
   bounces read as sliding. Mitigation written into the values: total
   scale change is 6% over two beats, eased, and the move is settled
   (scale 1.00, pan 0) before B003; if the landings fight it, the
   B001 portion can flatten (scale_to 0.96) without changing B002.
3. Push-in as routine grammar: a slow push can read automatic if it
   means nothing. Here it is the ARC-1 move Hadi specified and it ends
   on the approved tableau, so the comparison is honest either way.

## How it would be judged

Not by opinion: the A/B circles (playbooks/ALT.md) put default and
push-in side by side in the player; the checkable claims are identity
from B003 onward (frames equal to default), landings still on their
spoken words under the move, and no stored film seconds in the variant
(validator). Until Hadi picks, `decided: null` and the default plays.

## Files

- `unit-01-storyboard-ALT-3.pdf` — alternate unit PDF in the approved
  Unit 1 format (PANEL_SPEC: A4 landscape, 2×2, ≤2 balloons/panel),
  6 pages, computed score 70% (consolidation_alt3.json; fresh check,
  comic restyle and cross-check owed, as in ALT-1). P01–P03 visuals are
  NEW VISUAL (not yet in film): proposed framing simulated from our own
  player frames p01–p03, labelled as such in the PDF; P04–P14 are the
  approved frames. `desc_alt3.json` + `build_alt3.py` rebuild it.
- `variants.proposed.json` — unit-scope variant group `alt-u01-3`,
  fork B001 / rejoin B009, compartment form: option beats B001–B008
  with `timing.lead_s`/`timing.hold_s`, camera move beat-local in the
  B001/B002 compartments, no stored fork/rejoin/length/start/end
  seconds, Ravi TTS only (`voices.hadi: null` on every beat), default
  `a` = approved v9 inline, `decided: null`. Proposed only: camera
  nodes and takes are owed by the ALT-ADD rows, and unit scope waits
  on row 8464 (UALT-ABUNIT). Structural check in build_alt3.py: OK
  (fork/rejoin beats, one inline option B001–B008, hold_s on every
  option beat, narration == approved, camera layer only in B001/B002,
  no forbidden seconds keys, ≤2 balloons / ≤30 words per panel).
- ALT-ADD rows: 25977 (ALT-ADD-U01-3-B001) and 26017
  (ALT-ADD-U01-3-B002), target
  `system/scenes/section-zero/alt-u01-3.json` on staging via
  stage_writer.py only.
