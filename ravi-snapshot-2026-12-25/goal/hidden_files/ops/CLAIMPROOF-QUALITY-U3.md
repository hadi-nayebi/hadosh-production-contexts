# Why first-round reviews keep finding holes — and one gate change that catches them

Job SYS-CLAIMPROOF-QUALITY-U3-3 (narrow redo of -U3-2 after REV-SYS-CLAIMPROOF-QUALITY-U3-2, shortcut), Dec 25, 2026.
Read-only research. Round 2 (45 reviews / 56 holes) and round 1 (2 builds / 4 holes) are kept below as history.

## What changed in round 3 (the reviewer's four points)

1. **Census now reads every live `finished_at` spelling.** Round 2's `in_window()` used `fromisoformat` only, so
   14 reviews whose `finished_at` is an epoch number were silently dropped (17 review entries in jobs.json store
   epoch floats). `cpq_enum.finished_ts()` now accepts tz-aware ISO text or a finite epoch int/float and **refuses
   by name** anything else: booleans, naive or garbage text, inf/nan, out-of-range or huge numbers, other types.
   An absent `finished_at` on a review that carries a verdict is allowed only when the jobs.json committed just
   before 12:00 (git `6bec2ec`, 11:59:53) already holds that verdict; otherwise it is refused by name. All 63 live
   absent-time verdict reviews pass that test, so none can hide inside the window.
   - Enumeration test `scratch/claimproof-quality-u3-2/test_cpq_window.py`: **45 PASS, 0 FAIL** — spelling
     {ISO, ISO-UTC, epoch int, epoch float} × {before, 12:00 edge, inside, 16:49 edge, after}, 0.25 s past the edge,
     14 garbage values each refused naming the job, three absent cases; live census = **59 reviews / 39 shortcut**
     (the reviewer's numbers); the 7 dropped reviews are now listed; known-bads fail as they must (the round-2 parser
     drops reviews on the same data; a hole list missing REV-GATE-U2-GEN fails set equality; a G1-only catch filed d
     fails the class/check rule).
2. **The 7 dropped shortcut reviews' holes are added** (18 holes, split on each reviewer's `;`-separated shortcut
   clauses, text from their `evidence` fields) and everything is recounted.
3. **REV-U3-KIT-STAGING-5 H1: G2 is amended** (G2b below) to force the cross-record case. Under round-2 G2 it is
   missed, as the reviewer said; both counts are given.
4. **The three flags are written into the gate spec** (G3b reference rule, G2 scope rule, class/check consistency).

## Results (round 3)

59 reviews gave a verdict 12:00–16:49 EST: **39 shortcut, 20 right way**. 39 shortcut reviews hold **74 holes**;
20 reviews are first-round, holding **45 holes**.

| class | holes | first-round | caught (amended gate) | first-round caught |
|---|---:|---:|---:|---:|
| a interface field unprobed | 24 | 14 | 17 | 9 |
| b outside boundary | 1 | 0 | 0 | 0 |
| c wrong reference/class | 11 | 7 | 1 | 0 |
| d relationship / lifecycle / provenance | 21 | 13 | 11 | 8 |
| e live / planned values | 8 | 7 | 7 | 6 |
| f cross-point consistency | 9 | 4 | 8 | 3 |
| **total** | **74** | **45** | **44 (59%)** | **26 (58%)** |

- First-round reviews with every hole caught: **7/20**.
- Under round-2 (unamended) G2: **42/74** (KIT-STAGING-5 H1 and WRANGLER-ESTIMATE-BIND H2 missed).
- Round-1 rule (consumer scan + survivor rule only, i.e. catches by G1/survivor alone): **16/74**.
- Correction to round 2's table: its first-round column read c 6 / f 3; the listed rows give c 7 / f 2
  (same total 33).
- The added reviews are mostly class a (malformed and huge values) and d (proof-to-content binding). Two of the
  new misses are the same shape: **huge integers** (10**400) crashing `float()` unnamed — G1 forces *a* malformed
  case, but builders already had 10**30 and still missed. Fixing that needs a fixed numeric malformed catalogue
  in G1 (bool, nan, ±inf, negative, 10**400, text); not proposed here (one change only), named as the next
  candidate.

## The gate change — amendments to round 2's G1–G5 (full spec in round-2 history below)

- **G2 amended (enforcement points).**
  - **Scope rule (flag 2):** a key counts as shared only when two points read it from the **same record source**:
    the AST traces the subscripted value back to the same loader (same file path literal, e.g. `jobs.json`,
    `promises.json`, a spec file) or the same producer function. Generic names (`start`, `end`, `status`) read from
    different sources never pair. Predicate names defined in two files and edited-line prefixes stay as in round 2.
  - **G2a partitions:** each joint case set runs every G1 partition of the shared key (valid, missing, malformed)
    through **every** point — not one arbitrary joint input. (Catches WRANGLER H2: `{}`/None silent in one point,
    named in the other.)
  - **G2b cross-record:** when the shared key is carried by **two records** (seat and world record, record and
    spec, two dumps), the manifest needs a case where each record is valid alone and they disagree on the key,
    run through the combined path. (Catches KIT-STAGING-5 H1; P1/P1b/P2 were exactly this.)
  - Still missed: WRANGLER H1, where one point caps a value and the other does not — the cap constant is not a G1
    partition. Boundary constants from AST comparisons would catch it; not added (one change).
- **G3b amended (flag 1):** a pinned value must cite `file:line`, the line must contain the value, **and the cited
  file must be named in `claim_proof.reference`** (or be a file the reference names). A stale file that merely
  contains the old value is refused unless the builder declares it as the reference — which the reviewer then
  judges (class c). SPEC-SKELETON-2's music pin stays caught: its claim reference named only `kit/build_unit.py`
  and Unit 2 spec values, so a pin citing anything else is refused until the music source is declared, and the
  clean-music plan does not contain the old baked score.
- **Class/check consistency (flag 3), now asserted by the script:** a catch by G1/survivor alone must be class a;
  by G2 alone class f; by G3 alone class e (G3b: c or e). REV-U2-COMPARE H4 (provenance fields not required
  valid) is therefore **a**, not d.

## Added holes (the 7 reviews round 2 dropped)

| review | hole | class | R1 | caught | check / why missed |
|---|---|---|---|---|---|
| REV-GATE-U2-GEN | compare proof not content-bound (colour cell / matrix shift at non-proof frame, truncated proof PASS) | d | ✓ | yes | G5 re-run after the dump changes, proof unchanged |
| REV-GATE-U2-GEN | missing not_evaluated/late_keys/unreadable/shapes PASS | a | ✓ | yes | G1 missing |
| REV-GATE-U2-GEN | shapes entry deleted, MESH→EMPTY retype PASS | d | ✓ | yes | G4 gen vs fix1 |
| REV-GATE-U2-GEN | presence 1217/1315 keys, 98 undeclared | d | ✓ | yes | G4 dump keys vs declarations |
| REV-GATE-U2-GEN | measured_alpha deleted/wrong frames skipped | a | ✓ | yes | G1 |
| REV-GATE-U2-GEN-2 | contract pins count not identity (42×row0, points_judged=True) | a | | yes | survivor duplicate shape + G1 bool-for-int |
| REV-GATE-U2-GEN-2 | FIX1 provenance unvalidated | d | | yes | G4 malformed in B |
| REV-GATE-U2-GEN-2 | malformed shapes (int) / type (list) crash unnamed | a | | yes | G1 malformed |
| REV-GATE-U2-GEN-3 | channels=5/True crash unnamed | a | | yes | G1 malformed |
| REV-GATE-U2-GEN-3 | malformed compare result crashes formatting | a | | yes | G1 malformed |
| REV-SYS-DAILIES-TRIGGER | parity count not frame identity | d | ✓ | no | G4 forces *a* disagree case, not equal count / different identity |
| REV-SYS-DAILIES-TRIGGER | render job None proves parity | a | ✓ | yes | G1 missing |
| REV-SYS-DAILIES-TRIGGER | inf odd_done met; inf/nan crash | a | ✓ | yes | G1 malformed |
| REV-SYS-DAILIES-TRIGGER | preview_job substring shadowed by held job | e | ✓ | yes | G3 live census (borderline c) |
| REV-SYS-DAILIES-TRIGGER-2 | 10**400 OverflowError unnamed | a | | no | huge value not forced by G1 |
| REV-SYS-ESTIMATE-DONE-PROMISE | told_finish 10**400 / negative OverflowError | a | ✓ | no | builder probed 10**30 |
| REV-SYS-WRANGLER-ESTIMATE-BIND | streak uncapped vs drift cap | f | ✓ | no | cap constant not a partition |
| REV-SYS-WRANGLER-ESTIMATE-BIND | promises {}/None silent vs drift named | f | ✓ | yes | G2a malformed through both points |

Changed rows from round 2: REV-U2-COMPARE H4 d→a (still caught, G1); REV-U3-KIT-STAGING-5 H1 now caught by G2b
(missed under round-2 G2). All other 54 rows unchanged (round-2 table below).

## Self-review against the claim (Hadi 16:48: no first drafts)

- Known-bad "epoch-finished review dropped": the round-2 parser on live data drops reviews; the new one sees 59
  (test). "Unparseable finished_at silently dropped": 14 garbage forms each refused naming the job (test).
- Known-bad "KIT-STAGING-5 counted caught by a same-input case": its catch now cites G2b only; the unamended
  count (42) is printed beside the amended one (44).
- My own slip found and fixed before reporting: first run gave 39/74 because I set the caught flag to 0 on five
  GATE-2/-3 rows (wrote the round flag into the caught column); re-checked each against its evidence text.
- Borderline calls for the reviewer: DAILIES-TRIGGER H4 e (caught) vs c; DAILIES-TRIGGER H1 marked missed
  conservatively; GATE-U2-GEN H3 filed d because of the retype half.
- Not done, by scope: implementing the gate (SYS-CLAIM-GATE-ENUM-SOURCE takes this spec), cron, kit.

## Appendix A — scripts

- `scratch/claimproof-quality-u3-2/cpq_enum.py` (round 3; round-2 copy `cpq_enum_r2.py`). Output:

```
reviews in window 59: shortcut 39, right way 20
holes 74; first-round holes 45
  a: 24 holes, caught 17
  b:  1 holes, caught 0
  c: 11 holes, caught 1
  d: 21 holes, caught 11
  e:  8 holes, caught 7
  f:  9 holes, caught 8
caught 44/74; first-round caught 26/45
first-round reviews whose every hole is caught: 7/20
round-1 rule (consumer scan + survivor only) catches 16/74
caught under round-2 (unamended) G2: 42/74
OK set-equality both ways; census equals reviewer 59/39; class/check consistent
```

- `scratch/claimproof-quality-u3-2/test_cpq_window.py`: 45 PASS, 0 FAIL.

---

# History — round 2 (SYS-CLAIMPROOF-QUALITY-U3-2, superseded: census dropped epoch-finished reviews)

## What was measured

Every review that **gave** a verdict and finished between 12:00 EST and this job's start (16:49 EST)
on Dec 25, 2026, read across all four verdict field spellings live in `jobs.json`
(`review_verdicts`, `method_verdict`, `verdict`, `method_verdict_given`).

- **45 reviews: 32 shortcut, 13 right way.** `AUDIT-U3-METHOD` is typed `review` but *received* its verdict.
  It has no `reviews` field, so it is excluded, and its holes are counted under `REV-AUDIT-U3-METHOD`.
- **56 holes** in the 32 shortcut reviews, counted as each reviewer numbered them.
  Where a review job only says "shortcut", the hole text comes from the reviewed job's `method_verdict`
  or `review_evidence`, or from the redo task the reviewer registered.
  Flags that reviewers marked "not the verdict" are not counted.
- **First-round reviews:** 16 reviews, 33 holes.
- Set equality was checked both ways by a script (appendix A). The listed review ids are exactly the in-window
  shortcut reviews. The list includes the 10 named by REV-SYS-CLAIMPROOF-QUALITY-U3, plus REV-AUDIT-U3-METHOD,
  REV-SYS-DRAFT-POLICY-3, REV-U3-KIT-STAGING-5 and REV-DRAFT-PRESET-3. No hole is listed twice, and each hole
  has exactly one class.
- **The script's own known-bads all fail as they should:** a dropped review, an extra right-way review,
  a duplicate hole, and a hole given two classes.

## Classes

The source for these classes is Ammann & Offutt, *Introduction to Software Testing*, ch. 4, Input Space Partitioning
([slides](http://cc.ee.ntu.edu.tw/~farn/courses/ST/slides/Ch4-ISP.pdf)).
- The **interface-based** input model "mechanically consider[s] each parameter in isolation". The book warns that it
  "could lead to an incomplete IDM" and "ignores relationships among parameters".
- The **functionality-based** model uses relationships among variables, pre- and postconditions, and domain knowledge.
- Step 2 of input-domain modelling ("find all the parameters") is called "often fairly straightforward, even
  mechanical". For a system, the parameters are all inputs, including files and databases.

| class | meaning | ISP mapping |
|---|---|---|
| a | a field the code reads, inside the claimed enumeration, never probed | interface-based, step 2 |
| b | outside the stated boundary | — |
| c | wrong reference or wrong class (wrong expected value, wrong model of the system) | not an input-model gap; judgement |
| d | relationship between inputs, lifecycle (re-run, state over time) or provenance | functionality-based characteristics |
| e | live or planned value vocabulary (statuses, id spellings, process shapes) | "special values" / normal use, taken from real data |
| f | consistency across enforcement points or consumers (two places must agree) | relationships among variables, held in different modules |

## Results

| class | holes | first-round | caught by proposed gate |
|---|---:|---:|---:|
| a interface field unprobed | 13 | 8 | 8 |
| b outside boundary | 1 | 0 | 0 |
| c wrong reference/class | 11 | 6 | 1 |
| d relationship / lifecycle / provenance | 17 | 10 | 8 |
| e live / planned values | 7 | 6 | 6 |
| f cross-point consistency | 7 | 3 | 7 |
| **total** | **56** | **33** | **30 (54%)** |

- **First-round holes caught: 17/33.** First-round reviews with *every* hole caught: 6/16.
- **For comparison, the round-1 rule** (consumer scan plus survivor rule only) catches **9/56**. Those are the a-class
  catches plus KIT-STAGING-5.
- The biggest classes are **d (17)** and **c (11)**, not a.
  - c cannot be gated mechanically. It stays the reviewer's job, and the skills carry the right references.
  - d, e and f are where a mechanical gate gains the most.

## The one gate change

**A class claim's `claim_proof.enumeration` must point to a dimensions manifest**: a JSON file
(`claim_proof.dimensions: <path>`). `focus.claim_proof_problems` derives its own list of required characteristics
from the code and the live data, then refuses the claim by name unless the manifest covers each one.
The builder no longer chooses the dimensions; the gate computes them.

Manifest shape: `characteristics: [{id, class, source, points?, cases:[test ids]}]`,
plus `survivors: [{label, consumer:"file:line"}]` and `not_applicable: [{id, reason}]`.

Each sub-check below is computed by the gate, never read from prose:

- **G1. Consumer reads (a).**
  - The gate parses the AST of every file in `claim_proof.files_under_test` (the same technique as
    `unit3-build/consumers.py`). It collects every string key subscripted or `.get()`-read from an input,
    plus the parameters of the kit functions those files call (`inspect.signature`).
  - Each key must be a characteristic, with cases for present-valid, missing and malformed.
  - Survivors: each `consumer` file:line must exist, and its line text must contain the mutated key.
- **G2. Enforcement points (f).** A shared identifier is any key that G1 finds read in two or more files,
  any predicate name defined in more than one file, or the prefix up to ':' of any line the job edits.
  - The gate greps the scope roots (`hidden_files/ops/`, `projects/section-zero-blender/kit/`,
    `custom-skills/`, and the job's staging folder) for each shared identifier.
  - The manifest's `points` must equal the set of files that hit.
  - Each point needs one joint case, where both points run on the same input.
- **G3. Live and pinned values (e).**
  - For each register field G1 finds read, the gate computes the distinct values in live `jobs.json`
    (status, kind, verdict words, id shapes reduced to a letter/digit pattern). Each value must appear
    as a literal in a case.
  - For process or footage inputs, the manifest must name a census command and its output file.
    The file must be newer than the job start, and each value in it must appear in a case.
  - G3b, pinned values: a pin must cite `file:line`, and that line must contain the pinned value.
- **G4. Source pairs (d, relationships).** For every pair of input sources that one function reads together
  (two dumps, two records, a record and the spec, a wav and a blend), the gate requires cases for agree,
  disagree, missing in A and missing in B.
- **G5. Lifecycle and provenance (d).** This applies when the code writes persistent output (frames, manifests,
  caches) or applies stored measured values.
  - The gate requires cases for a fresh run, a re-run with nothing changed, and a re-run after each input changes.
  - The input set must include every G1 source.
  - When a `.blend` or media file is an input, the input set must also include a dependency census:
    linked libraries, unpacked files and the scripts passed to Blender.

The manifest may leave a required item uncovered only through a `not_applicable` entry. Its id must match the
gate-derived item exactly; the reason is prose, and the reviewer judges it.

This matches mutation-testing practice for survivors: each survivor is either a test gap or an equivalent mutant
justified by name (DeMillo, Lipton & Sayward 1978; triage practice as in
[sudosecurity mutation testing](https://sudosecurity.org/learn/testing-engineering/mutation-testing)).
It also matches ISP practice: the input domain covers all inputs, including files and databases, and
relationships between them.

**What it cannot catch (26 holes):**
- class c (10 of 11);
- d holes that need a functional invariant the gate cannot derive: a time shift, a fade held over frames,
  transform inheritance, a temporal size rule inside a span;
- intra-source combinations (G4 pairs sources only);
- planned values that do not exist yet in live data (per-chunk render ids before any chunk job);
- internals of the mutation tool itself;
- research audits, which are outside the gate's domain of check code.

**Honest limit:** "caught" means the gate would have refused the claim until the hole's dimension had a case in the
builder's own enumeration. In every catch counted here, the reviewer's probe was that case, so a builder who wrote
it would have seen the failure. Whether the builder writes the correct expected outcome is still checked by review.

## All 56 holes

Columns: R1 = first-round review; caught = by the proposed gate; check = the sub-check that fires, or why it misses.

| review | hole | class | R1 | caught | check / why missed |
|---|---|---|---|---|---|
| REV-SYS-GEN-LAYER-PREFLIGHT-4 | spellings the live builder does not use | b | | no | outside; rescope 12:15 |
| REV-U2-COMPARE-SET-INSTANCE | anisotropic/reflected transform passes | a | ✓ | no | field read; sub-property partition is builder's |
| REV-U2-COMPARE-SET-INSTANCE | instance in one dump only | d | ✓ | yes | G4 missing-in-each |
| REV-U2-COMPARE-CAMERA-FILTER | GEN intrinsics unchecked, FIX1 fallback | d | ✓ | yes | G4 missing-in-GEN |
| REV-SYS-REDO-CHAIN-REVIEW-TYPE | reviews target malformed/nonexistent exempts | d | ✓ | yes | G4 record vs register |
| REV-SYS-REDO-CHAIN-REVIEW-TYPE | type read differently by predicate vs jobsdb copy | f | ✓ | yes | G2 |
| REV-U2-COMPARE-CAMERA-FILTER-2 | duplicate channel names | a | | yes | survivor rule |
| REV-U2-COMPARE-CAMERA-FILTER-2 | fractional res | a | | yes | survivor rule |
| REV-SYS-KNOWN-BAD-CATALOGUE | silent site cap | a | ✓ | no | tool internal |
| REV-SYS-KNOWN-BAD-CATALOGUE | crashed mutants ignored | a | ✓ | no | tool internal |
| REV-SYS-KNOWN-BAD-CATALOGUE | no equivalent-mutant triage | c | ✓ | no | method reference |
| REV-SYS-KNOWN-BAD-CATALOGUE | live verdict spellings | e | ✓ | yes | G3 |
| REV-SYS-KNOWN-BAD-CATALOGUE | _verdict_time garbage | a | ✓ | yes | G1 |
| REV-U2-COMPARE | pacing subtree span-exempt, not time-shifted | d | ✓ | no | functional invariant |
| REV-U2-COMPARE | fade members vs control | d | ✓ | no | intra-source |
| REV-U2-COMPARE | unknown one-sided channel / duplicate key | a | ✓ | yes | G4 + survivor |
| REV-U2-COMPARE | provenance fields not required valid | d | ✓ | yes | G1 provenance keys |
| REV-SYS-KNOWN-BAD-CATALOGUE-2 | mutant label collision | a | | no | tool internal |
| REV-SYS-KNOWN-BAD-CATALOGUE-2 | malformed allow containers | a | | yes | G1 |
| REV-SYS-KNOWN-BAD-CATALOGUE-2 | mutants alias base | d | | no | state aliasing, no persisted output |
| REV-U2-COMPARE-2 | control hold outside span | d | | no | functional invariant |
| REV-SYS-RENDER-ADMISSION-DEPS | live render id spellings | e | ✓ | yes | G3 |
| REV-SYS-RENDER-ADMISSION-DEPS | gate found by substring | c | ✓ | no | wrong class |
| REV-SYS-CONSTRAINT-STRIP-STR | watchable items are kind estimate | e | ✓ | yes | G3 |
| REV-SYS-PREVIEW-ESTIMATE-PASS | odd_last_t missing → last_frame_t | a | ✓ | yes | G1 |
| REV-U3-KIT-STAGING | kept overlap shrink refused | c | ✓ | no | wrong reference |
| REV-U3-KIT-STAGING | leader radius not world-space | d | ✓ | no | transform inheritance |
| REV-U3-SPEC-SKELETON | consumed literals unpinned; survivors mis-triaged | a | ✓ | yes | G1 + survivor file:line |
| REV-U3-SPEC-SKELETON | workshop path wrong (skill rule 5) | c | ✓ | no | cited source itself wrong |
| REV-U3-KIT-STAGING-3 | overlap span licenses any size | d | | no | temporal invariant |
| REV-U3-KIT-STAGING-2 | refuses kit draw_on entrance | c | | no | wrong reference |
| REV-U3-KIT-STAGING-2 | pin end never judged | d | | no | never read, so invisible |
| REV-SYS-CONTENTION-ATTRIB | heredoc / -c workers | e | ✓ | yes | G3 process census |
| REV-SYS-CONTENTION-ATTRIB | between-poll invisibility | d | ✓ | no | sampling lifecycle |
| REV-U3-SPEC-SKELETON-2 | old baked score pinned | c | | yes | G3b pin source line |
| REV-CHUNK-MAP | even starts vs validator | f | ✓ | yes | G2 |
| REV-SYS-CONTENTION-ATTRIB-2 | system identity by substring | e | | yes | G3 process census |
| REV-SYS-CONTENTION-ATTRIB-2 | mixed-material precedence | d | | no | intra-source |
| REV-DRAFT-PRESET | stale frames on re-draw | d | ✓ | yes | G5 |
| REV-DRAFT-PRESET | audio unbound | d | ✓ | yes | G4 |
| REV-U3-SPEC-SKELETON-3 | AUDIO_MAP misses 3 params | a | | yes | G1 signature |
| REV-U3-KIT-STAGING-4 | one factor, two meanings | f | | yes | G2 joint case |
| REV-SYS-DRAFT-POLICY | superseded status treated open | e | ✓ | yes | G3 |
| REV-SYS-DRAFT-POLICY | per-chunk ids invisible | e | ✓ | no | planned, not yet live |
| REV-DRAFT-PRESET-2 | libraries/scripts not bound | d | | yes | G5 blend census |
| REV-CHUNK-MAP-2 | overrides applied to any footage | d | | yes | G5 provenance |
| REV-CHUNK-MAP-2 | parity raise vs H147 | c | | no | reference changed |
| REV-AUDIT-U3-METHOD | judged pre-v3 source | c | ✓ | no | research audit |
| REV-AUDIT-U3-METHOD | keyword classifier | c | ✓ | no | research audit |
| REV-AUDIT-U3-METHOD | U3-57 objective; missing words | a | ✓ | no | research audit |
| REV-SYS-DRAFT-POLICY-2 | two identity predicates | f | | yes | G2 |
| REV-SYS-DRAFT-POLICY-2 | stale 15 fps text | f | | yes | G2 edited-line prefix |
| REV-SYS-DRAFT-POLICY-3 | 2 of 4 skill lines | f | | yes | G2 prefix grep finds 4 |
| REV-U3-KIT-STAGING-5 | shaft_d/length not bound across records | f | | yes | G1 → G2 |
| REV-SYS-CLAIMPROOF-QUALITY-U3 | 2-build sample, presence-only | c | ✓ | no | research |
| REV-DRAFT-PRESET-3 | indirect library resolution model wrong | c | | no | Blender semantics |

## Self-review against the claim (Hadi 16:48: no first drafts)

- **Known-bad "a review hole missing from the list":** the script refuses a dropped review and an extra review.
  The window and the selection rule are stated.
- **Known-bad "a hole in two classes":** refused, one class each.
  - Borderline calls, stated so the reviewer can check them:
    - U3-KIT-STAGING H2 is now d; round 1 classed it a. Its cause is parent-transform inheritance, a relationship.
    - SPEC-SKELETON-2 is c, caught by G3b.
    - DRAFT-POLICY r1 H1 could also be f, since it disagreed with drift; it is filed under e, its first cause.
- **Known-bad "a rule checkable only by prose presence":** G1–G5 each compute their required set from
  code, grep or live data. Only `not_applicable` reasons are prose, and their ids must match gate-derived items.
- **Known-bad "a catch claimed without the check that fires":** every caught row names G1–G5 or the survivor rule.
- **Two weak points, flagged:**
  - G2's "edited-line prefix" depends on the job's diff. The gate needs the before/after of edited files,
    which the build job would record.
  - G3's id-shape reduction (letters→A, digits→9) is one choice. A finer census might add cases without adding catches.
- **Not done here, by scope:** implementing the gate in `focus.py`/`jobsdb.py` (a later build job,
  SYS-CLAIM-GATE-ENUM-SOURCE should take this spec), cron bodies, `kit/`.

## Appendix A — enumeration script

Script: `hidden_files/ops/scratch/claimproof-quality-u3-2/cpq_enum.py` (rerun with python3). Its output:

```
reviews in window 45: shortcut 32, right way 13
holes 56; first-round holes 33
  a: 13 holes, caught 8
  b:  1 holes, caught 0
  c: 11 holes, caught 1
  d: 17 holes, caught 8
  e:  7 holes, caught 6
  f:  7 holes, caught 7
caught 30/56; first-round caught 17/33
first-round reviews whose every hole is caught: 6/16
OK set-equality both ways
```

Selection rule:
- a review is a job whose id starts with `REV-`, or whose type is `review` and which has a non-empty `reviews` field;
- `finished_at` must parse and lie in 12:00–16:49 EST;
- the verdict is the first non-empty field of `review_verdicts`/`method_verdict`/`verdict`/`method_verdict_given`;
- an unreadable verdict or an unknown verdict word fails the run by name.

---

# History — round 1 (SYS-CLAIMPROOF-QUALITY-U3, superseded)

# Why claim_proof presence did not prevent the U3 first-round shortcuts

Job SYS-CLAIMPROOF-QUALITY-U3, Dec 25, 2026. Read-only measure.
Ground truth: the two first-round review verdicts in jobs.json
(REV-U3-KIT-STAGING, REV-U3-SPEC-SKELETON). Later rounds read for
context only, not counted.

Classes: (a) inside the claimed enumeration but unprobed;
(b) outside the stated boundary; (c) boundary drawn around the wrong class.

## Holes (4 total: 2 + 2, as the reviews numbered them)

### U3-KIT-STAGING (claim: class; boundary P1–P5c staged modules;
reference "FIX-PATTERNS.md values"; enumeration "mechanical enumeration
table per pattern (every v6 known-bad shape x reference) plus known-bad
catalogue assert_all_fail on each check")

1. **(c) Boundary/reference drawn around the wrong class.**
   > "arrow_seat.check_arrow/plan_arrow encode head==standard ±2% with
   > no overlap-factor input, so the KEPT world-space overlap shrink
   > (INVENTORY-GEN keep list: canoe/kayak x0.904, houseboat/speedboat
   > x0.612) fails as 'head not built once' and plan_arrow silently
   > ignores an overlap_factor key"
   The claim's reference was FIX-PATTERNS values only — the fixes.
   The class that matters is head size = fix + kept standard; the kept
   overlap shrink lived in INVENTORY-GEN's keep list, outside the
   stated reference, so a correct kept value was refused and Hadi's
   open thinner-vs-shrink call was decided by blanket rule.

2. **(a) Inside the claimed enumeration, dimension unprobed.**
   > "leader rig radius is never judged in world space: line parented
   > to Tether.A under the boat inherits parent scale … and
   > check_leader_obj/check_leader_track have no world-radius
   > evidence, so a 0.0015 u or skewed line passes"
   P3 leader rig is inside the boundary and the enumeration table
   covered it, but no enumerated dimension varied parent scale /
   world radius. The table enumerated the shapes the builder thought
   of, not the dimensions the consumer (Blender parenting + Stretch To)
   actually applies.

### U3-SPEC-SKELETON (claim: class; boundary skeleton files +
intended-differences + check_skeleton; reference unit2-build/spec shapes
and FIX-PATTERNS ids; enumeration "every U2 layer file has a U3
counterpart, every TODO_DUMP marker enumerated with its fill source,
7 ids set-equal both ways, known-bad mutants each fail")

3. **(a) Inside the claimed enumeration, survivors unprobed.**
   > "check_skeleton pins only 20 rule literals; every other
   > builder-consumed literal is neither pinned nor a TODO, so mutating
   > it passes: probe … 0/16 caught (render frame_start/look/exposure/
   > gamma/view_transform/film_transparent/percent/motion_blur read by
   > kit/build_unit.py L0 lines 94-98; sets.library.path/collection
   > L1 line 110; assets.library L2 line 142; fades.property sz_fade
   > kit/fades.py; leaders items[1]/[2] enter.mode; arrows
   > history_axis head; sound.mix.score). The 347 survivors were
   > triaged as 'not consumed' without checking the consumer."
   The catalogue DID enumerate these mutants (4,500 run, 347 survivors
   in the builder's own evidence); the hole is that survivors were
   allowed by assertion ("not consumed as rules in a skeleton")
   instead of probed against the consumer, and assert_all_fail with
   per-label allows was explicitly not run. Enumeration existed;
   survivor triage was unprobed.

4. **(a) Inside the claimed enumeration, live value unprobed.**
   > "LIVE defect the check cannot see: sets.json library.path =
   > kit/assets/workshop_set.blend does not exist; the live set is
   > kit/workshop_set.blend (Unit 2 spec uses it); L1 would fail in
   > the Blender session."
   Library paths were among the catalogue survivors triaged as not
   consumed (builder evidence lists "library paths"), and no
   enumerated dimension checked a pinned literal against its reference
   (the Unit 2 spec value / file existence). Same mechanism as hole 3,
   counted separately because the review numbers it separately and it
   is a live defect, not only a mutant pass.

## Counts

| class | holes | share |
|---|---|---|
| (a) inside claimed enumeration but unprobed | 3 (kit-2, spec-3, spec-4) | 3/4 |
| (b) outside stated boundary | 0 | 0/4 |
| (c) boundary around wrong class | 1 (kit-1) | 1/4 |
| total | 4 | |

Both builds carried complete-looking claim_proof (scope, boundary,
reference, known_bad, live_shape, enumeration naming a mechanical
table/test) and both passed their own suites (233 checks; LIVE PASS
25/25). Presence failed because the gate checks that the fields exist
and that enumeration *names* a table/test — it never checks where the
table's dimensions came from, nor how catalogue survivors were allowed.
Every hole is a dimension the builder's hand-written table omitted
(world radius, builder-consumed literals, path existence) or a
reference that omitted the kept half of the class (overlap shrink).
None was outside the boundary: the work claimed the right territory
and enumerated it incompletely.

Context, not counted: later rounds repeat the shape — kit round 2
refused the kit's own draw_on entrance (kept grammar outside the
table), round 3 let any size through a declared overlap span
(exemption window unjudged), spec round 2 pinned the old baked-shutter
score as "clean" (pin proven by existence, not by its claimed source).
Same root: dimensions/references asserted by the builder, not derived
from the consumer or the source of truth.

## The one gate change that catches the largest class (a, 3/4)

In the claim gate (focus.claim_proof_problems / jobsdb validation),
for a class claim refuse `enumeration` unless it names BOTH:

1. the **derivation source** of its dimension list — a mechanical scan
   of the consumer (e.g. AST/read-path scan of kit/build_unit.py and
   the kit functions it feeds; parent-scale/world-space transforms for
   rigs) and/or the reference's keep list, not a hand-written table;
   and
2. the **survivor rule**: known-bad catalogue run as assert_all_fail
   with every survivor allowed by name, each allow citing consumer
   evidence (the code path that does/does not read it), never a
   blanket "not consumed / free text" triage.

A test file name alone ("test_staging.py: mechanical enumeration
table per pattern", "check_skeleton.py test: … known-bad mutants each
fail") no longer satisfies the field. Holes 2, 3 and 4 all fail this
gate at registration/code-done: no consumer-derived dimension list
(world radius; builder read paths; path existence vs reference) and
survivors allowed without consumer citation (347 in spec; equivalent-
survivor reasons in kit staging asserted, not consumer-checked).
Hole 1 (c) is caught by the same derivation requirement applied to
`reference`: the reference must name the keep list as well as the fix
list when the class includes kept standards.

Expected effect (aim): first-round right-way from 1/3 toward ≥0.5 by
moving the reviewer's first probe (mutate a consumed-but-unenumerated
dimension) into the builder's own gate, before code-done.
