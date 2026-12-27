# REV-U4-C1-G11-FIX-REDO — verdict: shortcut (2 must-fix)

Reviews U4-C1-G11-FIX-REDO (`work/u4-c1-g11-fix-redo/`,
`unit4-build/spec-g11-fill.json` 18 entries). Independent probes
`probe.py`/`probe.log`, `probe2.py`/`probe2.log` (heavy under cpulock
--job REV-U4-C1-G11-FIX-REDO); builder reruns `prove-rerun.log`,
`c2c3-rerun.log`.

## What holds (verified independently)

- One geometry, judged as declared: H(t) rebuilt from the FILL's head_z
  keys (linear, constant outside) + q from spec anim HeadLocX evaluated
  (LINEAR keys, constant outside f1-626) — q vs GEN radial q max diff
  1.8e-7; head_len from plan_arrows incl. overlap shrink (0.0959
  houseboat/speedboat/cutter, 0.1264 canoe/kayak, 0.1530 rest).
  gate_u4_gen.check: BASELINE FAIL 12 failing + 1 flagged; DESIGN PASS
  325 pairs, 0 failing, 0 flagged. Builder replica worst settled 10.0 /
  moving 8.9 px stands (prove.log).
- Known-bads FAIL by name on this geometry: rise-only 5, offset-only-tray
  8, half-offset 2, old-declared-tilt 5 (houseboat vs longship settled
  -17.5 f187 etc).
- head_z fit: fill fit_max_err_u exact for 13 boats vs v3 evaluated Head
  z f1-1962, max 0.009828 u; keys strictly increasing, integral frames.
- Census exact: spec-basis vs spec-copy 1255 changed paths, 0 outside the
  18 declared entries (13 head_z, Word channels 462/521/522 with exact
  offset deltas and was_sha256, 3 layout loc values, card z untouched).
  Live spec drift vs basis still [] at review; live head_z absent.
- Tilt infeasibility: constant houseboat offset scan (0.02 grid, ±1.2 u,
  settled>=8, moving>=8, margin>=4) smallest clearing |off| 0.82 u at
  (-0.82, 0), none below; without the in-frame margin the smallest is
  0.61 u but margin -13.7 px (card clipped) — claim stands.
- C2/C3 extrapolation (same geometry, q=1 within 4e-8 after f626,
  head_z linear, static moved cards, v3 camera): houseboat worst 28.4,
  speedboat worst 35.0 px, C2C3 OK (probe2.log; named limit stands).
- Rig simulation with _aim_quat roll + LINEAR quat/length adaptive
  subdivision: built Head origin within 5e-5 u of H(t) every frame
  f1-1962 all 13 boats (max err 4.18e-5 speedboat) — buildable.

## MUST-FIX 1 (a+c): rig definition not buildable uniquely

The H(t) formula is precise; the rig keying that must realise it is not:

- q contradiction: q(t) is defined from HeadLocX_anim, and the fill
  leaves all 13 Head location x + 13 Length scale x anim channels in the
  spec (census probe.log), yet kit_changes_needed says anim Length/Head x
  on a head_z arrow "is refused as double-keying". Implemented literally,
  the kit refuses the filled spec; deleting the channels destroys the q
  source. State one: builder reads q from those channels (evaluation,
  integer frames, constant outside) and does not key them
  (anim_problems exempts exactly them as q-source), or the q track moves
  into the fill and the channels are removed by entries.
- Roll unstated: "root quaternion +X->u" leaves roll free. Leader starts
  are Head-local offsets (e.g. [0.096, 0, 0.013]); a 90-degree roll moves
  them 0.018-0.020 u at f613 (probe.log) — viewer-visible. State the
  _aim_quat up convention, quaternion sign continuity, LINEAR component
  interpolation normalised, root rotation mode, and root rotation_euler
  anim handling.
- s_root/head_scale sources unstated: no Vector/Head scale channels exist
  in the live spec (census 0), but the formula divides by a scalar
  s_root. State absent = 1, source channels, non-uniform/zero refused —
  or drop them for this unit. Key span/extrapolation for builder keys
  (f1-1962? chunk scope?) also unstated.
- head_z schema unstated: fill values carry 6 subkeys (interpolation,
  keys, settled_head_z_f613, fit_tol_u, fit_max_err_u, source) and key
  frames are integral floats; kit_changes_needed declares only
  {interpolation, keys} + "refuse malformed". A strict kit (or reuse of
  _factor_keys, whose _frame refuses non-int frames) refuses the fill
  itself. State allowed subkeys and frame type exactly.

## MUST-FIX 2 (c): proof not re-runnable at code-done state

`python3 work/u4-c1-g11-fix-redo/prove_g11.py` and `check_c2c3.py` now
both fail (prove-rerun.log, c2c3-rerun.log): geometry.plan() reads
spec-copy arrows, which gained head_z when make_fill ran after the proof,
and the current kit refuses unknown key head_z. The code_done derived
commands do not reproduce. Plan/load from spec-basis (or strip head_z
before plan_arrows), rerun prove + check_c2c3 after make_fill in that
order, refresh logs.

Redo scope is exactly these two: definition text in geometry.py + fill
geometry/kit_changes_needed (regenerate fill via make_fill), proof
rerunnable. H(t), offsets, head_z keys and census numbers need not change.

## Archive

- make_fill census classifier still broader than the 18 entries (any anim
  channel key value / Word layout loc passes); exact census above shows
  only declared paths. Repeat of REV-U4-C1-G11-FIX archive item; lesson
  disposition stands.
- make_fill writes the fill file before its census asserts, and reads
  offsets.json written by prove_g11.py (order dependency). No wrong data
  passed; dropped with reason in archive.

## Downstream hazard (not this job's defect, parent action)

U4-KIT-TIPZ and U4-G11-APPLY still describe the first fill's tilt geometry
and old sha basis, depend only on REV-U4-C1-G11-FIX, and are scheduled.
Neither may run until repointed to head_z geometry + this sha basis and
gated on the redo review passing. Builder flagged this in the job note.
