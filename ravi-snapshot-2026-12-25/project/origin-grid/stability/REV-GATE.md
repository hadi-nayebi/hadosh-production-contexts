# REV-GATE: independent review of the hardened render gate (Dec 24, 2026)

Reviewer job REV-GATE, read-only: nothing in any scene, film or gate code was
changed; the only files written are this report and the job record.
Method: read `worker_review` + `section_zero_standards` skills, `GATE.md`,
`REV-CHECKS.md`, `motion_audit.py` (1106 lines, version of Dec 25 03:20 UTC —
the u5 windows were being edited by another lane during this review; tests
were re-run on that version); re-ran `tests/test_motion_audit.py`; then ran
23 new synthetic probes against `frame_rules(gate=True)` and the CLI, beyond
the 40 tests, looking for bad scenes that still pass and good scenes that fail.

## Verdict

| Part | Verdict |
|---|---|
| 40 tests | **PASS** — exit 0, all 40 cases as expected (9 G1–G7/W, 31 G0/G8–G11/CLI), re-run twice |
| REV-CHECKS holes 1–9 | **PASS** — each synthetic bad scene now FAILs (tests R1–R9) |
| Gate as sole render guarantee | **FAIL** — new false negatives below (P2c, P3, P4, P6, P12, P17) |
| Gate on a correct multi-origin scene | **FAIL** — false positive P1; no grid→arrow assignment exists |

Do not render on this gate alone until fixes 1–4 below land. The detectors
themselves are right; the holes are in what the gate is fed and in two
aggregations (G9 all-tails, G10 max-over-grids).

## New probes (all proven; PASS = bad scene passes)

1. **P1 multi-origin false positive.** Two grids at O and FAR, arrows from
   each hub, both on: FAIL G9 both ways (worst 1.0000 u). G9 compares every
   grid against *every* tail (`motion_audit.py:708-726`); there is no
   grid→arrow-family assignment in the spec. Hadi's rule (Dec 24 21:54–56):
   origins/grids case by case, each grid on its own arrows' hub. A transition
   showing the distant grid + local grid together (his grid grammar) cannot
   pass. Fix: spec assigns each grid its arrow keys (or hub point); G9 checks
   only those.
2. **P2c G10 max-masking.** Window lists grids [A, B]; B gone inside the
   window, A bright: **PASS** (`al[f] = max(...)`, line 742). Live in the u4
   spec today (window lists both B037 and tray grid). If both must be on,
   this is a false negative; if either suffices, that semantics is
   undocumented. Fix: per-grid alpha in the window, or an explicit
   `any`/`all` in the spec. (P2b: B at alpha 0.21 beside A at 1.0 also PASS.)
3. **P3 dimming floor is absolute, not intended level.** Alpha 0.21 for the
   whole window PASSes; a ramp 1.0→0.51 PASSes (dimming only below 50% of
   the in-window peak, floor 0.2). A grid built at alpha 1.0 sitting at 0.21
   — Hadi's "grid dimming" screenshots — passes if it never peaks inside the
   window. u5 windows now carry alpha_min 0.25, still far below a bright
   grid. Fix: alpha_min per window near the event's intended level.
4. **P4 partial window.** Sampled f1–10, window f1–100, grid on f1–10:
   **PASS**. G0 checks only `frames_range` from the dump itself (line
   652-655); G10 checks only sampled frames in the window (line 732). A
   `--frames A-B` gate run (GATE.md documents the option) can PASS a unit
   whose window is mostly unsampled. Fix: FAIL if any window extends beyond
   the sampled range; print the sampled range in the PASS line.
5. **P17 mismatched G1–G7 dump.** `--from-frame-dump` (clean) +
   `--from-dump` from another scene with no grids/objects: CLI rc 0,
   `GATE RESULT PASS`. No source/frame-range cross-check between the two
   dumps (lines 1062-1082), and `analyse()` on an empty dump PASSes (no
   grids = no checks). Fix: require matching `source` + overlapping full
   frame range; empty analyse = FAIL.
6. **P6/P14 grid shrinks to a dot.** Scale 0.001 all window, or 1→0.01
   inside it, alpha 1: **PASS** (only u4 sets scale_min; FLIM default 0).
   Same shape as dimming. Fix: scale_min per window (u5/u6/u3).
7. **P12 G11 rects all None.** Covers/points resolve but every rect is None
   (off-screen, behind camera, or reader `on()` false): **PASS**, no flag.
   G11-empty only fires on empty dicts (line 789). Fix: a cover/point with
   no rect on any frame = FAIL/flag; likewise P19 partial (behind-camera,
   truncated rect) is FLAG-only and PASSes.
8. **P7 G11 scope.** Cards overlapping each other and heads overlapping each
   other: **PASS** — G11 is cover-vs-point only, by design. Card-over-card
   and head-over-head (Hadi #26 shape is cover-vs-ball; label collisions
   were in his 30) need their own check or a written scope note in GATE.md.
9. **P22 faint/hidden arrow exempt.** One arrow's rec None on every frame
   (reader: shaft alpha < 0.05 or hide_render, line 934), others at hub:
   **PASS**. A faint-but-visible arrow with its tail off hub is unchecked.
   Same reader threshold hides faint covers/points (P12 shape).
10. **P5 spec can redefine the world.** Yaw-30° grid + spec
    `x_dir`/`y_dir` set to the yawed axes: **PASS** (lines 673, 686). No
    current spec does this; the mechanism should require a written reason
    like a waiver, since Hadi's rule is one Z and one XY plane.
11. **P16 waiver stack.** Waivers for no_arrows + no_windows + g11_empty +
    never-grid + nohub: **PASS** with 5 WAIVED flags. By design, but a
    waiver has no expiry or approver; GATE.md should say who may add one.

Probes that correctly FAIL (good): P20 arrow recs all None (G9 nohub),
P21 alpha 0.2 with one bright frame (G10 dimming), P23 cover rect None after
overlapping frames (overlap still caught), P8b moving point at 4 px from a
settled cover (conservative FAIL — moving is judged on the cover only,
line 771-775; a point flying past a card at 4 px fails, which may false-
positive real card-entry motion; G11-FRAME-CHECK tagged those transient).

## Reader holes (code-read, not probe-proven; frame_dump lines 818-1010)

- **Alpha is object-colour alpha only** (line 927-934). Material/node alpha,
  compositor brightness and light are unseen: a grid rendered bright with
  object alpha 0 reads "gone" (G10 FAIL, safe) but a tilted grid with
  object alpha 0 outside a window is skipped by G8/G9 entirely; a cover
  rendered opaque with object alpha < 0.05 is dropped from G11.
- **Grid geometry is the parent's transform.** Origin/axes/scale come from
  the Px (or named) object only (lines 953-968); segment positions are never
  read, Py's origin/scale are ignored, scale is `abs(s.x)` only. Lines
  displaced from the parent origin, a Py family sitting elsewhere, or a
  Y-squashed grid pass G8/G9 while drawing off-hub.
- **Arrow families by name only.** Shafts must match `^Shaft \| k$`
  (line 846); mean/step/house arrows under other names are unchecked, and
  optional cover/point patterns that resolve nothing are silent
  (required=False, lines 498-500). Tail = vertex farthest from the head
  object's *translation* (lines 979-984): a bent shaft whose elbow is
  farther than its tail, or a head whose origin is not its tip, misplaces
  the tail.
- **Geometry is base mesh.** Vertices/bound_box are unevaluated
  (lines 980, 993-1000): modifiers, shape keys and geometry nodes that move
  geometry are invisible in both eval modes. `on()` checks hide_render only
  — collection/view-layer exclusion, holdout and shadow-catcher state are
  unseen, both ways.
- **Thin-part name filter** (line 874): any cover part whose name matches
  thread|tether|leader|line|shadow|stem is dropped from the rect — a large
  part named e.g. "…line…" vanishes from G11.

## What must happen before this gate guards a render

1. Grid→arrow assignment in the spec; G9 per assigned family (P1).
2. G10 per listed grid (or explicit any/all), alpha_min near intended level,
   scale_min on every window (P2c, P3, P6).
3. Window beyond sampled range = FAIL; PASS line states sampled range (P4).
4. Cross-check frame dump vs world dump source/range; empty analyse = FAIL (P17).
5. Cover/point with no rect ever, and partial rects, FAIL or written waiver (P12, P19).
6. Decide G11 scope (cover-cover, point-point) and waiver authority in GATE.md (P7, P16).

With 1–4 closed this is a sound gate: it catches every REV-CHECKS bad scene,
all four of Hadi's known cases by construction, and its remaining limits are
reader-scope items to close per unit as scenes use them.
