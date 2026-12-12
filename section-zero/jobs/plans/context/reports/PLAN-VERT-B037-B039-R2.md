# PLAN-VERT-B037-B039-R2 — report (row 2643, dispatcher C, ravi) — 19:19–19:41 EST
Plan: plans/plan/PLN-B037-039-r2.md (supersedes the B037–B039 rows of PLN-B036-039-v2; B036 stays with row 2440). Plan only: json_writes=0, no asset or branch writes.

## What changed vs v2
- **Two-clock bug traced and given a T-row (T0, runs first).** The root film group clock `[[33.466333,31.333]]` puts prims on film − 2.1333. `spaces.b036` has no clock, so points and the space camera run on film G (player.js:239, :389, :401, :430, :442). D0 = add `clock: [[33.466333, 31.333]]` to spaces.b036 (JSON only; the player already supports it). Side effect: the B036 camera shifts +2.1333 s to its STABLE film times (250.733→255.503), so T0 runs before row 2440 EXECUTE, and 2440 re-checks its camera settle.
- The cues are a separate data bug: cue values were written as node times, but signals run on film G. J6 re-keys every cue in film time (9 pulses).
- Every J-row gives film seconds plus the JSON value (node = film − 2.1333, cue = film). cut→film: B037 +14.13, B038 +13.72, B039 +13.60. Code t → cut +238.16.
- F4: two-stage moves. Houseboat: 38 % by 262.19, 62 % 263.93→265.83. Speedboat 259.04→262.19→264.43. Each is one 3-key spline track. Final tips = the B039 map points `tip-speedboat`/`tip-houseboat`, and the B039 `origin` = the lattice origin. So the B037/B038 arrows hand off to the B039 rays with the same geometry (fixes G17).
- F5: J2 split into J2a (lattice + wave) and J2b (SPEED restyle). J7 split into J7a (boats, tags, lattice exit) and J7b (ray carry, colour, weight). T1 = tools/validate_scene.py (exists): pop-guard + clock-skew rules.
- F6: census section with hand counts. B037 gets 4 new elements, ≥0.5 s apart, ≤4 at once. Clutter peak 8 chunks / 6 text. Attention is resolved by keeping the chip as one slot.
- F7: J1 waits for 2440. Tags are made by exactly one row (J3t here; 2440 I8 = none). I5 arrows persist and become the rays (J4a). The bracket reuses I6 (no A2 asset for it). G1/G3/G4 stay with 2440. No Reference-speed label (D9, cut frames).
- Dispatcher notes applied: G2 settled. The speedboat ray stays ≈(109,60,13) #6d3c0d into B040, so there is no orange→ink key, only darkening (D7). B039 BEFORE = 40/84 = 48 %. The chip stagger is not a defect (D8). The cut's orange ring is on from cut 250.18 (film 263.90); the foot line, dot and teal mark stay to cut 260.68 (film ≈274.2–274.7).

## Rows (17), order
T0 ‖ T1 ‖ A1 → [row 2440 EXECUTE] → J1 → J2a → J2b → J3 → J3t → J4a → J4b → J5a → J5b → J6 → J7a → J7b → R1 → VERIFY → Ravi live push.
Metric BEFORE → target: B037 24/72 = 33 %, B038 49/144 = 34 %, B039 40/84 = 48 % → ≥90 % each. Pulses 3/3 off by ≈−2.1 s → 9/9 within −40..0 ms. Point/prim clock skew 2.1333 s → 0.

## Decisions for Ravi (not Hadi)
- R-1: T0 changes B036 camera timing (+2.13 s). Either run T0 inside 2440 as its first step or run it alone before 2440. Then re-render B036 camera settle.
- R-2: J3t owns the boat tags across B036–B039. 2440 I8 should read "no tags made in 2440". The tags fade in at 2440's boat time.
- R-3: EXECUTE needs a parity branch (plans/AGENTS.md rule: the branch exists before EXECUTE claims). This worker can't create it (no GitHub). The pusher/Ravi creates muse/sz-beat-B037-039-parity, or chains it on 2440's branch.
- No Hadi question. Wording/pace (B038 4.37 syll/s, gaps 0.59/0.68) waits for the Ravi TTS re-take (P1).

## Open gaps
P1 pacing re-take + placement. P2 B039 duck 0.56 s early (wav lead silence). P3 B040 not live. P4 music seam at 261.23 on "points" (ear check). P5 CTX.md/WORKER_BRIEF clock rule is wrong for space3d. Fix in the context hourly review (not edited here).

STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=n/a
playbook_defect: PLAN.md step 1a "convert voice-time onsets into THAT clock" lists camera under node clock. In b036-040 the space camera/points run on film G until T0 lands, so step 1a must name space3d explicitly.
