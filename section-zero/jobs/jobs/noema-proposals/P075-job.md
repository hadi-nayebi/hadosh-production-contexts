# P075 — BUILD B066–B072 (house local map → shared origin) — PLAN PROPOSAL

**Status: PROPOSAL, pending Ravi allocation.** Ravi has not assigned P075 to
Noema in any source read for this plan. Do not claim, branch, or execute until
Ravi allocates it (ideally as PLN-P062 dispatch P075 = b066-072, then
P076 = b073-077). This document exists so allocation → EXECUTE has no PLAN lag.

Phase: PLAN only, different worker from B066–B075 OBSERVE, released after this
document. No build, no branch, no GitHub/HQ/Drive write, no message to Hadi
(Hadi sleeping). Sources: `B066-075-job.md` (OBSERVE), `brief-b066/`
B066-070_v2.1 + B071-075_v2.1 (§0 wins over older text in both), `P074-job.md`
PLAN (entry contract + rough stand-in precedent), PLN-P062/final_script rows
via OBSERVE. Placed fragment for B066+ was **not** read (GitHub 429 at
OBSERVE; this PLAN made no GitHub call) — every placed-clock number below is
labelled inferred/unknown and EXECUTE step 1 must verify it.

Plan timing: start 2026-12-11 05:17:30 EST (America/New_York), end at write.

## Objective

Build B066–B072 as rough visuals in one fragment: at the house tip a local
map compares 12 homes by floor area and history, a "?" third property is
asked for, wood/brick/stone recolour on their words and lift by price, then
the camera pulls back until the homes' shared direction, the house arrow, and
the common origin with the 14 boat rays and boatness return — JSON-plus-assets
only, placed voice unmoved, phone-legible labels, objective checks passing,
carded rough with stand-ins named.

## Decisions proposed (Ravi to confirm at allocation)

1. **Grouping/branch/fragment:** P075 = beats B066, B067, B068, B071, B072
   (B069/B070 zero-length archived ids kept stable), fragment proposed
   `b066-072.json`, branch `muse/sz-noema-b066-072` (Noema convention;
   beat plans' `muse/sz-b066-070` / `muse/sz-b071-075` and live
   b066-070/b071-075 fragment names superseded/deferred — regrouping is
   Ravi/P017 integrate-time work). If Ravi keeps live fragment names, rows
   below are per-beat and split unchanged at B068/B071 with the §0 handoff
   (no exits written by B066–B068; B071 job owns the one exit group).
   B073–B077 is P076, **not** in this job; B075a belongs to P076.
2. **Voice:** placed whole-beat Ravi clips (assumed placed by P068, verify
   step 1) stay unmoved, gain unchanged. Beat-plan audio jobs (split older
   takes, sentence-clip moves, B074 −0.40 s — B074 is P076 anyway) are
   **rejected for this build**, P071–P074 precedent: picture fits placed
   voice, entries/pulses re-anchored to measured onsets on placed clips.
   B066 "age" → "history" re-take is a separate REQ via Ravi/orchestrator
   (beat-plan job 3 draft text reused); until it lands, plaque says
   "History", voice says "age", mismatch listed open in VERIFY — never
   silently rename the plaque to "Age" (one axis name film-wide, §0.5).
3. **Rough self-contained, internal gates only** (P073/P074 precedent +
   Ravi r-004 "build rough NOW, never wait for neighbours"): own stand-ins
   in-fragment for anything predecessors haven't landed, named rough, with
   **removal condition** — EXECUTE step 1 re-audits; any stand-in duplicated
   by a landed neighbour/P110 slate is deleted in favour of inherited nodes,
   contract yields to landed neighbour, delta logged. Faithful build is
   impossible today (predecessors were shells at last check); gated-faithful
   = no morning footage. Stand-in set here is the largest yet, so the
   step-1 audit is a hard gate, not a formality (see Risks).
4. **Material:** wire cabin/manor by default (stage 4 inside computer,
   matches b051–B065 wire grammar); **no ceramic PNGs shown**. Bundled taste
   question (B061 cruise + B066 houses + B076 recall) goes via Ravi, never
   per-stretch to Hadi; build does not wait for the answer. Simplified JSON
   line-wire rough acceptable if BL-S wire set hasn't landed.
5. **Colours (BGR→RGB, data tuples not samples):** house token **#D8B986**
   (flag #D8C89C sample to b061-065 owner; reference by token name), wood
   #EDC588, brick #E392AA, stone #94C7CC, staying-aboard #EAC56F (houseboat
   ray only — never the house arrow/cluster; one meaning, one colour).
   Material colours revert to house colour inside M1 cross-fade (§0.3;
   B077 must discover them, so they must not persist).
6. **Camera:** easeInOutSine for every "standard ease" (coordinator
   override), peak ≤6 px/frame at 1280×720, settled ≥1 s around moves, one
   primary event at a time, no entries during camera moves. Root
   spaces/cameras additive only (r-004), every root touch reported.

## Clock (master = placed fragment clock; placed values mostly unknown)

| Beat | final_script est. | Beat-plan scene | Placed |
|---|---|---|---|
| B066 | 460.09–467.09 (7.00) | 436.612–443.612 (7.000) | start **439.761 inferred** (= P074 placed B065 end, contiguous precedent; verify) |
| B067 | 467.09–473.16 (6.07) | 443.612–449.678 (6.066) | unknown |
| B068 | 473.16–479.29 (6.13, speech 3.2) | 449.678–455.812 (6.134) | unknown; long tail assumed, verify |
| B069/B070 | — | 455.812 zero-length | zero-length, keep ids |
| B071 | 479.29–486.19 (6.90) | 455.812–462.212 (6.400) | unknown |
| B072 | 486.19–494.49 (8.30) | 462.212–470.345 (8.133) | unknown; exit = B073 start |

Scene span 436.612–470.345 = **33.733 s**; script span 34.4 s. No single
offset converts either clock (P071–P074 precedent: placed durations differ
per beat). **Method:** re-anchor every event to its beat/voice cue
(`say-<word>-b06N`/`b07N` cues in fragment, converted once to placed
seconds); beat-plan event at fraction *f* of its beat's speech window →
placed voice start + *f* × placed voice duration, then clamp to standards
(entry starts ≥0.20 s before naming word, ≥1 s settled after camera moves,
no still >3 s, pulse rest ≥0.83 s). Node-key convention (film-local =
scene − 2.133) **not assumed** — verify against landed fragment/player in
step 1 before writing keys. Pulse onsets re-measured on placed clips
(vosk/whisper + energy refine; estimated labelled if tooling absent);
never copy beat-plan pulse times.

Event skeleton (scene-clock shape, to be re-based; one primary event at a
time): B066 pulse HOUSE → `label-house` out → re-base (long shafts + house
arrow out, `house-local-b066` 12 local arrows in) → homes (cabin/manor +
labels) in → Floor area axis+plaque → History axis+plaque. B067 tilt T
(orbit about local origin, yaw 18°/pitch 61°) → "?" dashed slot + chip →
pulse HOMES. B068 wood → brick → stone recolour+labels on their words →
"?" out → Price axis draw + plaque → price lift (tips + COST_LEVEL, homes
and material labels ride tips) → landing hold, **no exits written**.
B071 one exit group (homes, axes, price axis/plaque, material labels+bars)
→ M1 pull-back (tilt reversal first ≈50%, dolly along house mean, reverse
re-base cross-fade local→cluster at lifted tips ≤2 px, colour revert) →
house arrow + `label-house` re-enter on "comes back into view" (no pulse —
entering). B072 pulse HOMES → M2 withdraw to common origin → one group
re-entry after landing (14 boat rays + `avg-b062` + `label-boatness-b062`,
same nodes, no second ray set) → pulses ORIGIN, BOATS.

Pulses (5): HOUSE (B066), HOMES (B067, cabin+manor), HOMES (B072, cluster
arrowheads), ORIGIN (B072 halo), BOATS (B072, 14 arrowheads). `at` =
stressed onset − 0.17, attack 0.15 / release 0.20 / amount 0.10, scale
only, peak −40..0 ms, ≥0.5 s apart, target at rest ≥0.83 s, none during
camera moves or on entering/moving objects (so none on floor/history/
wood/brick/stone/price). ORIGIN→BOATS spacing is the tight pair (0.71 s
scene) — re-check on placed onsets; if <0.5 s, drop BOATS, log it, do not
move voice.

## Dependencies

| Prerequisite | State at last check | Plan |
|---|---|---|
| P074 b061-065: `house-cluster-b065`, `label-house`, `copy-b063`, halo, end pose, `avg-b062`+label | PLAN done, rough stand-ins, exit contract at placed 439.761 | Entry contract below = P074 exit verbatim; own stand-ins if not landed, removal condition applies |
| P071 b046-050: void camera, origin halo, 13 boat rays | EXECUTE in progress (rough) | Own camera/rays stand-ins to contract; adopt landed pose/nodes at step 1; root additive only |
| P073 b056-060: purpose labels, regrouped ray colours | PLAN done, rough | Consume label assets if landed, else IMG-T own; group colours per §0 |
| b036-040 job 7: History plaque, "?" chip, plaque spec | Missing at P071 check | IMG-T stand-ins in exact spec; sha-match check only if real asset lands |
| TOOL-3DLINE space3d R1/R3/R5/R6/R9/R21/R26/R27/R28/R29/R30, X3/X4 | Player v1.3 landed, fragment-only `spaces` unproven at P071 | Step-2 spike (colour track R21 + derived tips X4 + orbit R1); fail → 2D fallback (precomputed JSON projection keys, still JSON-only), deviation logged, HQ question via orchestrator |
| Data: 12 HOMES (area/age/material), COST=[24,36,50,67,32,47,58,72,46,55,68,82], cluster/local geometry | In ChatGPT data files, text only | Data-prep D1: read as text, never run scripts; unsourceable → provisional coordinates labelled in `_readme`+card, relations exact by construction (mean, lift ∝ COST_LEVEL, 4/4/4 materials, cabin HOMES[0]/manor HOMES[10]) |
| Assets: Floor area/Price plaques; timber cabin/stone manor/wood/brick/stone labels (+plates); wire cabin/manor | Missing; P097 scope ends B060 | IMG-T/line-wire own assets under `assets/opening/muse/b066-072/`; shared-asset flag: B076–B077 recall + B081 reuse same label assets |
| MUSIC-EXT score this range | Not landed (root score ended 240.145 at P071) | Known-blocked, reported in VERIFY, never faked; no root audio edit |
| P110 slates B046–B109 (Ravi) | Building on Ravi machine | Step 1 checks slate state/locks in most-recent HQ; build real picture on top, replace slate nodes, keep slate timing if it matches placed voice, report replaced ids |

## Entry / exit contracts

**Entry (placed 439.761 inferred, = P074 exit):** house cluster ≥640 px
centred (640,360), 12 tips inside x 64–1216 / y 64–656, average stub
visible (≈8° offset), `label-house` visible with leader to mean tip,
local-origin halo at house tip, camera settled (≥1 s before first event),
boat rays/avg/boatness/houseboat/step **off**, void background, no plaques/
material labels/homes yet. First frame 0 px jump target vs landed
P074/P110 pose; contract yields to landed neighbour, delta logged.

**Exit (B072 end = B073 start, placed time TBD step 1):** origin, house
tip + `label-house`, boatness tip + `label-boatness-b062` all inside 90%
title-safe; fan ≥540 px; 14 boat rays in group colours + `avg-b062` +
house cluster (12 shafts, house colour, lifted tips) + house arrow all
visible and settled ≥1 s; homes/axes/plaques/material labels/price axis
**off** (exited B071); no cutter/patrol/sport/transport anything (P076
introduces them); camera at M2 end pose = P076 hand-off, documented with
exact key values. Any change is a contract change reported to Ravi.

## Rough scope (what EXECUTE builds, what it does not)

Builds: entry stand-ins as needed; re-base to 12 local arrows; wire
cabin/manor + labels at their own tips; Floor area + History axes/plaques;
tilt + "?" slot; material recolour on words + labels on objects (no legend
box); Price axis + lift by COST; exit group; M1 pull-back + reverse
re-base + colour revert; house arrow/label re-entry; M2 withdraw; boat
rays + boatness re-entry as one chunk; 5 pulses; tail drift, no still >3 s.
Does **not** build: B073–B077 purpose steps; ceramics; legend; "age"/
"material cost" text; second ray/cluster set; music; voice edits/re-take
(REQ only); collapse-to-means morph (P076/B076 opening); root edits beyond
additive spaces/cameras; neighbour-fragment edits (locks honoured by
stand-ins or Ravi-approved lock windows only).

## Execution checklist (different worker, only after Ravi allocation)

Prep (parallel-safe, no fragment lock):
- [ ] D1 Data port as text: 12 HOMES, COST, local/cluster geometry, axis
  vectors; sourced-or-provisional table in job doc. (30m)
- [ ] D2 IMG-T: Floor area + Price plaques, History plaque + "?" chip
  stand-ins, timber cabin/stone manor/wood/brick/stone labels + plate
  variants (cap ≥34 px, ≥7:1 plaques, real alpha, 2×). (30m)
- [ ] D3 Wire cabin/manor line sets + window fills, house colour family,
  ≈170 px at tips. (30m)
- [ ] D4 Pulse/entry onset measurement on placed clips B066–B072: house,
  homes ×2, floor, history/age, third, wood, brick, stone, price, arrows,
  direction, origin, boats. (20m)

Execute (serial in fragment; pause in doc if waiting >2 min, resume later):
1. [ ] CHK baseline/lock (15m): allocation + grouping + branch confirmed,
   live head SHA (batched reads, respect 429), placed beats/voice read,
   P110 slate state, P071/P073/P074 landed state, node-key clock
   convention, identity frames at entry/exit. **Gate:** placed clock or
   lock contradicts this plan → pause, report via orchestrator, do not
   improvise a new scope.
2. [ ] JSON-M spike (10m): space3d orbit + R21 colour track + X4 derived
   tips in fragment/root-additive; pass → space3d, fail → 2D fallback.
3. [ ] JSON-M entry stand-ins (25m): cluster, house arrow/label, halo,
   camera pose per entry contract; delete any duplicated by landed
   neighbours.
4. [ ] JSON-M B066 (30m): label-house continuity + exit, re-base to
   `house-local-b066`, homes in at own tips, Floor area then History
   axes/plaques, entries ≥0.20 s before words.
5. [ ] JSON-M B067 (25m): tilt T easeInOutSine peak ≤6 px/frame (fallback
   longer tilt + shift B067/B068 keys, beat-plan job 9 rule re-based),
   "?" slot after ≥1 s settle.
6. [ ] JSON-M B068 (30m): recolour+label per material on its word, "?"
   out, Price axis draw + plaque, lift 0.8 s no stagger, homes/labels
   ride tips 0 px drift, landing hold, no exits.
7. [ ] JSON-M B071 (30m): one exit group 195 ms, M1 pull-back + reverse
   re-base cross-fade ≤2 px + colour revert, house arrow/label re-entry
   ≥1 s after landing.
8. [ ] JSON-M B072 (25m): M2 withdraw, rays+boatness one-group re-entry
   after landing, exit pose per contract, tail drift.
9. [ ] JSON-P pulses (20m): 5 signals per clock section; entry-vs-onset
   table re-checked, entries shifted never voice.
10. [ ] RND-R self-check + fix loop (30m): validator, assetcheck, contact
    sheets 1280×720 + 412×915 to Drive review-clips, JSON-first
    still/pop/label/pulse/camera/luma checks; fix objective FAILs same
    run; push branch (queue if 429); HQ report via orchestrator with
    stand-ins, root touches, P110 handling. **No integrate** — Ravi
    verifies/integrates; never push `muse/section-zero-polish`.

Estimate: prep ≈1:50 parallelisable, execute ≈3:30 incl. renders/waits
(beat-plan measured medians ≈24:13 + B071–B072 share of ≈27:57 assume
prerequisites landed; rough stand-ins cost more — say so in report, do not
promise the median).

## Verification checklist (separate worker, never executor)

- V-A validator 0/0/0 incl. speed-zero mid-key; B069/B070 zero-length, no
  nodes; identity renders pixel-equal 2/2.
- V-B assetcheck: every referenced asset exists on branch, incl. reused
  label/plaque srcs; shared-asset list for B076/B081 recorded.
- V-C contact sheets 1280×720 @5 fps full span + 412×915 stack at every
  label's first legible frame and each camera landing; reviewer looks at
  every frame.
- V-D JSON-first + frame-diff: no still >3.0 s, no opacity step >0.32/
  frame, no jump >12 px/frame, camera peak ≤6 px/frame (tilt/M1/M2
  reported, target ≤4), one primary event at a time, ≥1 s settled,
  0 entries during camera moves, re-base/reverse-re-base tip mismatch
  ≤2 px, lift offsets ∝ COST_LEVEL, homes/labels 0 px drift vs tips,
  void-luma range ≤0.5 grey, outside named events mean-luma Δ ≤1.0/frame
  and ≤1.0 per 0.2 s window, 0 dips, 0 doubled labels.
- V-E labels cap ≥34 px (FAIL <27), contrast ≥4.5:1 floor / ≥7:1 target,
  keep-out or plate rule, leaders touch (gap ≤2 px), ≤24 px frame margin
  incl. during tilt/lift, exactly one style per role, no legend, no
  units/parentheses, `label-house` full opacity when named and from
  re-entry to exit, 0 partial-opacity frames outside 195–290 ms windows.
- V-F voice byte-identical times/gain to placed fragment; gaps measured
  and reported (not fixed by moving voice); "age" vs "History" mismatch
  listed open until re-take lands; music known-blocked reported, no SFX.
- V-G 5 pulses peak −40..0 ms vs measured onsets (ms per cue reported),
  ≥0.5 s apart, rest ≥0.83 s, none overlapping camera moves.
- V-H diff confined to fragment + own assets (+ reported additive root
  only); entry/exit poses match contracts; exactly 12 local arrows →
  12 cluster shafts (same homes), exactly 14 boat rays after re-entry,
  `avg-b062` not `avg-b055`, colours ΔE<5 vs tokens, material assignment
  4/4/4, cabin HOMES[0]/manor HOMES[10], zero ceramic images, no "age"/
  "material cost" text anywhere.
- V-I card/report says "rough visuals", lists stand-ins (own cluster/
  rays/camera/labels, provisional data if any, 2D fallback if spike
  failed, simplified wires, no music, voice mismatch open). Beat-plan
  defects B066 D1–D15 / B071 D1–D8 (B071–B072 rows) each explicitly
  checked not-copied.

Effectiveness: before = voice over inherited/slate picture, 0 pulses,
16–17 px labels, 5.7 s static B067, splices/luma steps in cut; after =
validator 0/0/0, labels ≥34 px, 5 pulses, camera ≤6 px/frame, map
≥540 px, shared origin + boatness restored in one settled frame.

## Risks / questions for Ravi (at allocation, via orchestrator)

1. Allocation/grouping/fragment names (decision 1) and P110 lock state —
   largest double-work risk; step-1 gate covers it only if HQ is current.
2. Stand-in duplication is largest yet (12-home map + cluster + 14 rays +
   avg + labels). If P071–P074 land before EXECUTE, most stand-ins delete;
   if they land *during*, one re-key pass, logged — budget it, don't hide it.
3. Placed clock unverified: B068 tail, B071/B072 durations, and
   ORIGIN→BOATS pulse spacing could force event compression; squeeze rule
   is shorten holds/drifts first, never overlap primary events, never move
   voice; if a beat cannot fit, pause and report with numbers.
4. space3d R21/X4 unproven in-fragment; 2D fallback doubles key count for
   recolour/lift/reverse-re-base — spike first, decide once, log.
5. Wire vs ceramic bundled taste call outstanding; wire default may be
   reworked later (asset swap only, keys unchanged — keep it that way).
6. House colour token #D8B986 vs #D8C89C unresolved with b061-065 owner;
   token-name reference keeps this job neutral, VERIFY ΔE against whichever
   Ravi rules.
7. Label budget at exit: house + boatness only — safe; any added label in
   EXECUTE breaks P076's Cowan budget, so none may be added without Ravi.

## Release

PLAN proposal complete. Job stays **pending Ravi allocation**. Next phase
is EXECUTE by a different worker, only on Ravi's allocation and this scope
(or Ravi-amended scope). This worker releases now.
