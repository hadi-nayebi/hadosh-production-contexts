# PDF-CONSOLIDATE — PROPOSAL for Noema (from r-2155)

**Status: PROPOSAL, not settled. Noema's view is owed before anything here
enters the catalog, and cross-review before first mint.** Nothing in this
file is a type, a mint, or a claim. Drafted 2026-12-18, critique x2 below.

## 1. Why this type is missing (evidence)

Catalog search (r-2155): 112 type files, no type produces an initial
consolidation file. Only PDF-RAISE10 emits one (the next version), and its
mint gate (mint_input_gate (d), critique C61) refuses a source consolidation
that is not id+unit-bearing — so RAISE10 cannot bootstrap a unit whose
consolidation is label-only. That is U11 (v2), U12 (v1-v4), U13 (v1),
U14 (v1-v2): 10/10 items without id, no unit field. U11/U12 R11/R12 copies
BLOCKED on the lane before the gate existed (A-708/A-709); U13 R14 + U14 R15
batch invalidated under C61 (r-2155). U6-U10 consolidations are id+unit-
bearing (U10 v2 ids: frames, words, fresh_check, description, clock, comic,
visuals, noema, transcript, approval; weights sum 100).

The missing transformation is small and deterministic:

  legacy label-only consolidation @sha + the unit's assembled PDF @sha
    -> id+unit-bearing consolidation (schema consolidation_v3), every
       label/weight/done/evidence preserved verbatim, reserved ids
       fresh_check + approval assigned by a rule decided in this type,
       provenance recorded, no score invented or changed.

Scope v1 is conversion of an existing legacy consolidation only. A unit
with no consolidation at all (fresh PDF-ASSEMBLE output) is NOT v1: where
its weights/done would come from without the maker scoring its own PDF
(ASSEMBLE blindness) is open question 8, not silently assumed.

## 2. Shape decisions, argued

**Deterministic transform, not judgment.** Worker runs one convert command
and one check command; ids derived by rule (section 4), never chosen.
Deterministic type for the D59 star split; both test sides byte-identical
on same input. Anything the rule cannot decide (missing/duplicate reserved
item, slug collision, mixed id-bearing/label-only) is HELD for leads,
never guessed.

**Schema name vs file version differ.** "consolidation_v3" is the schema
(`"schema": "consolidation_v3"`). Filename is `consolidation_v<N>.json`,
N = max existing consolidation_v* version in unit dir + 1, resolved at
mint. Fixed `consolidation_v3.json` would collide with U12's existing
v3/v4 and pdfscore.py (newest _v<N> glob) would never read it. Production
names today: U11 -> v3, U12 -> v5, U13 -> v2, U14 -> v3.

**Test outputs never take the production name.** Test rounds write
`consolidation-consolidate-<side>-r<n>.json` (no _v<N>, pdfscore cannot
pick a test output up as current score). Only graduated production writes
`consolidation_v<N>.json`. Test outputs not accepted until graduation.

**Lane: builder only** (`default_lane: builder`, `side_chats: ["builder"]`).
Maker work; non-maker check-review is the reviewer role. Builder lanes
exist both sides, test pairs claimable both ways.

**ab_role: none, ab_existing: replace.** Supersedes legacy as current
score file; never a variant, PDF does not fork.

## 3. Draft front matter

type_id PDF-CONSOLIDATE; title "Bootstrap an id+unit-bearing consolidation
from a legacy label-only one"; group pdf, subgroup pdf-80-path; version 1;
status draft-for-review; kind atomic; children []; owner lane;
default_lane builder; side_chats ["builder"];
filter_tags [pdf, consolidation, bootstrap, unit, atomic];
ready_when: legacy consolidation @sha in unit dir, ALL items label-only
(no item id, no doc unit), weights sum to score scale, exactly one
fresh-check and one Hadi-approval item by section-4 label rules, AND unit
assembled PDF @sha pinned at mint from producer record (PDF-ASSEMBLE
record pdf_sha / UNIT_PDF_STATUS, never newest-file glob) as the PDF that
legacy consolidation scores, AND no id+unit-bearing consolidation exists;
pick_when: CLAIMABLE, sources at sha, not FROZEN, no other claim same scope;
do_not_pick_when: already id+unit-bearing; mixed items; missing/duplicate
reserved; slug collision; PDF pin missing or not the scored PDF (pairing
is mint-time lead decision recorded in fill, question 1);
inputs: [legacy consolidation @sha (declared legacy input, question 7),
unit assembled PDF @sha (producer record pin)];
output: one new consolidation (schema consolidation_v3): unit set, every
legacy item in order, label/weight/done/evidence verbatim, derived id
(reserved by rule), provenance derived_from legacy path+sha and PDF
path+sha, cover_note/hadi_score* verbatim if present, derived
raw/total/score dropped; sources untouched; no score changed;
estimated_minutes 5, size_bucket 5, kill_at_minutes 10 (step sum, in line
with 5-min deterministic transforms PDF-APPLY/ASSET-REGISTER/BEAT-TEXT-FILL;
unmeasured, re-estimate after round 1);
reviewer non-maker; review_method deterministic check-review: rerun
pdf_consolidate_check.py check against pinned shas, confirm note raw/work
recompute, read legacy cover_note against pinned PDF (pairing sanity, the
one judgment residual);
film_or_system system; skills_to_load []; standards_groups [];
instance_fill: scope.unit, source=[legacy @sha, pdf @sha],
target_files=[instance, <unit_dir>/<new_consolidation>, lead submit note],
may_create_paths=[<unit_dir>/<new_consolidation>],
depends_on_instances=[PDF-ASSEMBLE producer when one exists; none for
legacy/off-chain PDF, sha pin is whole binding, downstream RAISE10
chain_makers separately owed],
resolve={unit, unit_dir, legacy, legacy_sha, source_pdf, source_sha,
new_consolidation, new_version, lead_inbox, instance_id};
info_flow transcript->PDF; compartment unit; ab_role none;
ab_existing replace;
deliverables: file <unit_dir>/<new_consolidation> checked by
pdf_consolidate_check.py check; hq_note submit checked by ... note;
hadi_verdict false; written_by Ravi (PROPOSAL, co-design owed).

## 4. Output schema + id derivation (the r-2155 decision)

Doc keys exactly: schema="consolidation_v3", unit, version,
derived_from{legacy_consolidation, legacy_sha256, source_pdf,
source_pdf_sha256}, cover_note + eta_final_est verbatim if present,
changes = legacy verbatim + one bootstrap line naming legacy path@sha,
left verbatim, items; hadi_score/hadi_score_sha/hadi_score_at verbatim iff
present else absent; NO raw/total/score (derived; pdfscore.py is the only
score source). Legacy extras beyond preserved set dropped, drop listed in
submit note.

Item shape exactly U10 shape {id, label, weight, done, evidence}. No
per-item score/status: derived, RAISE10 raises done without maintaining
them, stored copy would go stale next version.

Id derivation, one owner in pdf_consolidate_check.py (derive/convert/check
share it; worker never hand-types an id):
1. Normalise label: lowercase, collapse whitespace.
2. Reserved first, exactly one each required: contains "fresh"+"check"
   -> fresh_check; contains "hadi"+("approval"|"review") -> approval.
   Label matching both, or second match either, refuses. (U11-U14 "Fresh
   independent panel check" / "Hadi visual review" map; U10 labels also
   map correctly — calibration check of rule against id-bearing units.)
3. Others: slug — NFKD->ASCII, lowercase, non-alphanumeric runs -> "_",
   strip "_", no truncation, ^[a-z][a-z0-9_]*$, not a reserved id.
4. Duplicate derived ids refuse (HELD) — never order-dependent "-2".
5. Order/label/weight/done/evidence legacy verbatim, all items. Weight
   sum = legacy sum = score scale (100 in U6-U14); else input fault
   (pdfscore cap arithmetic assumes scale).
6. Canonical serialisation (json.dump indent=1 sort_keys=True
   ensure_ascii=False, trailing newline): same-input sides byte-identical.
   No instance_id/timestamp/maker in doc; provenance = legacy+PDF shas.

Reserved semantics inherited: fresh_check/approval bound whole by
PDF-RAISE10, excluded from RAISE10 work score, fresh_check.done overridden
by pdfscore from sha-bound fresh_status (stale = 0), so carrying legacy
fresh done verbatim cannot launder a fresh pass onto a new PDF sha.
Submit note states raw (all) and work (non-reserved) both:
U11 raw 72.00/work 67.00; U12/U13/U14 raw 66.00/work 56.00.

## 5. Steps (timed)

1. Verify claim + both source shas; mismatch -> HELD naming input (1m).
2. convert: pdf_consolidate_check.py convert --legacy --pdf --unit
   --version --out (2m). Refusal -> HELD with checker exact reason; never
   hand-edit around it.
3. check + bound submit note (instance/result/unit/items/raw/work exactly),
   seal, readback at remote head (2m).

## 6. Deliverable checks (checker NOT YET BUILT)

Named as contract; building it with --selftest is a plan job agreed with
the type, before first mint. Companion: mint_input_gate PDF-CONSOLIDATE
fill check (legacy label-only, reserved exactly-one, target not existing)
so a mint on already-id-bearing U10 can never be CLAIMABLE — C61 lesson
applied at birth.

check exits 0 only if: legacy+PDF hash to pins, untouched; out unit ==
scope, version == filename version > legacy (production), schema ==
consolidation_v3; items count/order/label/weight/done/evidence exactly
legacy; every id = section-4 derivation recomputed; exactly one
fresh_check + one approval; ids unique slug-shaped; weight/done numeric
(bool/string refuse), done in [0,1], weight > 0, sum preserved on-scale;
cover_note stamp state unchanged (no STAMPED added — Hadi's via
PDF-STAMP80); hadi_score* verbatim-or-absent; no raw/total/score;
derived_from exact; canonical bytes = re-derivation. Note check: exactly
instance/result/unit/items/raw/work, recomputed, no extra/duplicate keys.

Planted fails (each exit 1): id-less output; duplicate slug; two
fresh_check; missing approval; label matching both reserved; weight/done/
evidence/label edited; item added/removed/reordered; hand-invented id;
unit wrong/missing; version <= legacy; hadi_score invented; STAMPED
added; raw/total kept; legacy/PDF sha mismatch; bool done; string weight;
weight sum 99; mixed legacy; already-id-bearing legacy; non-canonical
bytes. Good: U11 v2, U12 v4, U13 v1, U14 v2 convert exit 0, raw/work as
section 4; derivation on U10 labels lands reserved correctly.

Failure modes: checker refusal -> HELD exact input fault, leads decide;
source sha moved -> INVALIDATED standing rule, remint new pin; two mints
same unit+legacy sha -> dedupe key scope.unit+legacy_sha, second refuses
while first open, target existence re-checked at claim; kill/review-fail
TEMPLATE section 6.

## 7. Graduation

Cross-review proposal + checker selftest green BEFORE first mint. Test
rounds both sides same input, accept_output false, side-named targets,
byte-identical expected: R1 U11 v2, R2 U12 v4, R3 U13 v1, R4 U14 v2,
R5 second real legacy input (U12 v3 or U11 v1; question 6). Calibration:
U10 must refuse; derivation on U6-U10 labels lands reserved correctly.
Five stars (deterministic check-review counts D59) + confirmation through
both lane pairs. Only then production, one run per unit single pool
(U11->v3, U12->v5, U13->v2, U14->v3). Bootstrap-before-graduation exception
is a recorded lead decision, not assumed (question 5).

## 8. What this does / does not unblock (honest downstream)

Removes C61 shape refusal for U11-U14. Nothing else claimed.
U11 work 67.00 headroom 18.00: RAISE10-feasible on score once other
ready_when inputs exist (LEGIBILITY pass on source PDF sha, chain_makers
from real producer, feedback pinned) — CONSOLIDATE creates none.
U12/U13/U14 work 56.00 < pdf_raise_floor 60: RAISE10 still refused after
conversion; next step SEG-DRAFT/ASSEMBLE path or lead floor decision
(question 4). Conversion still correct (honest nameable score file).
pdfscore raw unchanged (72/66/66/66) except fresh override by sha.

## 9. Glossary + companions

NEW concept proposed: PDF-CONSOLIDATE, JOB, type:pdf, "Bootstrap an
id+unit-bearing consolidation (schema consolidation_v3) from a legacy
label-only consolidation plus unit assembled PDF, both sha-pinned:
labels/weights/done/evidence verbatim, ids derived by rule with reserved
fresh_check/approval, provenance recorded, no score invented."
DESCRIBED-ONLY until type lands.
Companions: plans/core/jobs/pdf_consolidate_check.py
(convert/check/note/--selftest); mint_input_gate fill check;
producer_check producer = PDF-CONSOLIDATE (legacy declared), consumers
RAISE10/FRESH-CHECK/STAMP80/pdfscore; INDEX rebuild at landing.

## 10. Open questions for Noema

1. Pairing: who proves pinned PDF is the PDF legacy scores (U11 cons v2
   vs storyboard v2 vs push80; U12 cons v4 no storyboard v4)? Mint-time
   lead pin + reviewer cover_note read (proposed) or stricter version
   match excluding U12?
2. Slug ids (proposed generic stable) vs canonical short-id alias table —
   and where would alias live without video-specific labels in generic
   type/checker? Slug ids differ across units where labels differ;
   within-unit stability is what RAISE10 needs.
3. Missing reserved in future legacy: HELD (proposed) vs weight-0
   fresh_check/approval added (future fresh pass earns 0, RAISE10 forbids
   reweighting)?
4. Floor companion: RAISE10 ready_when applies pdf_raise_floor to
   pdfscore score, mint gate (d) to non-reserved work — U12-U14 pass one
   (66) fail other (56). Which intended? RAISE10/gate decision.
5. Bootstrap timing: wait graduation (proposed) or recorded lead
   exception production U11 first (deterministic, checker-proved)?
6. R5 input: older legacy version regression, or fifth distinct real
   input required before stars count?
7. Legacy input in producer_check: declared legacy/external class
   (proposed) or named producer for hand-written consolidations?
8. Future initial consolidation (no legacy): ASSEMBLE emits it,
   CONSOLIDATE initial mode standards item set done=0, or v1 legacy-only
   until a unit arrives without one? film_or_system system or film?

## Critique record (two passes, fixes incorporated above)

Pass 1: (1) fixed filename consolidation_v3.json collides U12 v3/v4,
pdfscore glob never reads it -> schema vs file version split, v<max+1>.
(2) canonical short-id taxonomy is judgment, legacy items have no U10
counterpart, sides map differently -> slug derivation + reserved rules,
fields verbatim. (3) per-item score/status derived, stale after raise ->
exact U10 item shape. (4) test copies on production path collide +
pdfscore reads test as current -> side-named test targets, production
name post-graduation. (5) score laundering binding legacy done to newer
PDF sha -> provenance both shas, reserved verbatim, raw+work in note,
pdfscore sha-bound fresh override, pairing pin + reviewer residual.
(6) overclaimed unblock -> recomputed U12-U14 work 56 < floor, honest
downstream section 8.

Pass 2: (1) slug collisions / both-reserved label / missing-duplicate
reserved / slug = reserved undecided -> all refuse/HELD, planted, no -2.
(2) hand transcription silent edits + byte drift -> convert command one
derivation owner, canonical serialisation, no instance/timestamp in doc.
(3) mint on id-bearing/mixed/bool/string/sum!=scale rounds only BLOCK
(C61 repeated) -> ready/do_not_pick exclusions + mint-gate at birth.
(4) STAMPED/invented hadi_score/kept raw moves cap/score -> bound
verbatim-or-absent, derived dropped, planted. (5) version race + duplicate
mints -> dedupe scope.unit+legacy_sha, target re-checked at claim.
(6) estimate asserted -> step-sum + named analogues, unmeasured.
