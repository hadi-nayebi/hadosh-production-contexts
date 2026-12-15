# JOB CATALOG v2 — Section Zero job types (PROPOSAL, NOT APPROVED)

Status: proposal for the multi-day planning thread (Hadi email 2026-12-15 00:01 EST; rulings 2026-12-14 23:35 / 23:51 / 2026-12-15 00:08). Nothing here is implemented. Production lanes stay paused until Hadi approves the plan. Replaces the 49-type v1 strawman (JOB_CATALOG_v1_PROPOSAL.md, r-669) as discussion input. Exact names and minutes are to be settled with Noema and approved by Hadi.

## How to read this
- **75 job types** in 11 categories, ordered by how information flows: locked transcript → unit PDF → audio → assets (from 100% PDFs) → audio fills JSON → visual layer fills JSON → choreography layer, then reviews, A/B, delivery, and team operations.
- **Atomic** = one job does it. **Composite** = a parent that opens child jobs, waits for them, then does a short wrap-up. Its own minutes exclude the children's time and any wait for Hadi.
- **Own min** = the estimated working time of one instance. These are target-shape estimates, anchored on history where it exists. History does **not** record producer minutes: the only minute fields are `review.minutes` (median 3, p90 7, n=2,166 — reviewer elapsed, not maker time) and `expected_min` (median 4, n=683). Elapsed time was hours to days because of queues and rework, not the work itself. Every instance must stamp `claimed_at`/`done_at` going forward or own time stays unmeasurable (only 9 historical rows carry a claim stamp; `created` exists on 11).
- A planned job = **type + objective (unit / segment / beat / asset / scene) + lane**. The side chats pick it up.

## Duration shape (target: peak 5–10 min, long tail)
| Own minutes | Types | Which |
|---|---:|---|
| under 10 | 58 | everything not listed below |
| 10–20 | 11 | PDF-STAMP80, AUD-MUSIC-SFX, ASSET-VIDEO, JSON-UNIT-MIGRATE, JSON-ROOT-JOIN, CHOR-PASS, REV-PHONE-WATCH, LIVE-PROMOTE, RUNTIME-TRIM, OPS-PLAN-BLOCK, OPS-MANIFESTO |
| 20–30 | 5 | ASSET-BLENDER-ELEMENT, JSON-SCHEMA-LENS, PLAYER-CONTRACT, FINAL-CAPTURE, OPS-TLDR |
| 30–60 | 1 | OPS-PLAN-DAY |

Categories: 1 Transcript 1 · 2 Unit PDF 12 · 3 Audio 5 · 4 Assets 11 · 5 Audio→JSON (unit & beat production) 7 · 6 Visual layer→JSON 7 · 7 Choreography 5 · 8 Review 7 · 9 A/B 5 · 10 Delivery 4 · 11 Team operations 11 = **75**.

---

## 2. UNIT PDF (12 types) — first and most complete
**Why this category exists:** the unit PDF is the visual story. It is the anchor that every asset, JSON value and review for that unit must match. Hadi's target: one unit, from locked transcript to stamp-ready, in about 1 hour of wall time. Segments run in parallel, pictures are generated comic/collage images (no production assets), and RAISE10 passes raise quality.

**Flow (wall clock):** UNIT-PDF opens → PDF-SEGMENT (6) → for each segment in parallel: SEG-CONTEXT (7) → SEG-DRAFT (9) → PANEL-IMAGE ×n in parallel (4) → SEG-IMAGE wrap (6) → PDF-ASSEMBLE (8) → PDF-RAISE10 per segment in parallel, 1–2 rounds (9–18) → PDF-FRESH-CHECK (9). That is **≈60–70 min to stamp-ready** (Hadi 2026-12-15 00:15: 60–70 min accepted for the first units while every job stamps claimed_at/done_at; the 1-hour target is revisited from measured times). Then PDF-STAMP80 with Hadi → PDF-APPLY per feedback item in parallel → PDF-FINAL100.

| Type | What it does | Why it exists | Inputs → Output | Atomic / composite (children) | Own min |
|---|---|---|---|---|---:|
| UNIT-PDF | Owns one unit's PDF from start to Hadi's 100: opens child rows, tracks score and version, closes when approved | One parent row per deliverable, so the unit's state is visible in one place | locked transcript, previous unit's approved PDF → approved unit PDF + record | **Composite** (PDF-SEGMENT, SEG-CONTEXT, SEG-DRAFT, SEG-IMAGE, ASSEMBLE, RAISE10, FRESH-CHECK, STAMP80, APPLY, FINAL100) | 8 |
| PDF-SEGMENT | Splits the unit's locked transcript into 4–8 segments (a page or a scene each), with one objective per segment and the beat ↔ segment map | Lets segments be made in parallel by different jobs | locked transcript, arc step, beat map → segment list (beats, lines, objective) | Atomic | 6 |
| PDF-SEG-CONTEXT | Gathers everything one segment needs: its transcript lines, Hadi's dated words, arc and 13-arrow rules, carry-in from the previous segment or unit, standards | Hadi's split: the job that prepares the information is separate from drawing. Every later job reads one pack instead of re-searching | segment, sources → context pack file | Atomic | 7 |
| PDF-SEG-DRAFT | Writes one segment: panel layout, speech balloons (transcript words only, at most 2 per panel), the visual narration per beat (camera, assets, position, motion, time) and why it works | The written visual story is the PDF's content; the images illustrate it | context pack → segment draft (panels + narration) | Atomic | 9 |
| PDF-PANEL-IMAGE | Generates one comic/collage panel image from the one stable prompt (PDF_IMAGE_PROMPT.md) plus the panel description | Image generation is the slow part, so it is split per panel and run in parallel, keeping every job under 10 min | panel description, stable prompt → panel image | Atomic | 4 |
| PDF-SEG-IMAGE | Places the segment's panel images on pages, letters the balloons (handwritten, dyslexia-friendly style, never covering the picture), checks it reads at phone size | Wrap-up after the parallel images | panel images, draft → lettered segment pages | **Composite** (PDF-PANEL-IMAGE ×n) | 6 |
| PDF-ASSEMBLE | Joins the segments into one PDF and prints page 1: score, changes since last version, open gaps | One file Hadi can open | segment pages → unit PDF v_n + page 1 | **Composite** (waits on all SEG-IMAGE) | 8 |
| PDF-RAISE10 | Review-edit of one segment, aiming for +10 points: re-reads all context for that part, checks the pictures match the story and its neighbouring segments, and carry from the previous approved unit and into the next unit (objects, colours, camera, grammar; Hadi 2026-12-15 00:14: carry check folded into RAISE10), and edits | Hadi's improvement unit: quality rises in measured steps, not whole-PDF redos | segment, context pack, neighbours, previous unit's approved PDF + next unit's transcript → edited segment + score delta | Atomic | 9 |
| PDF-FRESH-CHECK | A worker who did not make the PDF checks the exact file (by SHA): every panel has a real picture, balloons are verbatim, carry into and out of the unit holds, score is honest | Stops self-graded scores. Score caps at 79 without a fresh pass | PDF SHA → verdict on that SHA (no rebuild afterwards under the same SHA) | Atomic | 9 |
| PDF-STAMP80 | Prepares Hadi's checkpoint: short voice note, the PDF, at most 1–2 questions; records his score and feedback (waiting time is not counted) | His perception gates the visual story. Asking him questions is part of this job, so there is no separate interview type | PDF at 80+ → stamp / feedback items recorded | Atomic | 12 |
| PDF-APPLY | Applies one item of Hadi's feedback | One item per job, run in parallel, keeps the 80 → 99 polish short | feedback item, PDF → edited segment | Atomic | 5 |
| PDF-FINAL100 | Final release after Hadi's 100: approved record, shared pack copy, and the trigger that opens ASSET-EXTRACT | Approval is what lets asset lines start | approved PDF → APPROVED.md, shared pack, asset trigger | Atomic | 8 |

History: the old process took 150–288 jobs (median 170) and ~27 h per PDF, mostly consolidation and waiting. Old "panel" rows were really composites (own median 206 min). This category replaces them with segment-sized jobs.

---

## 1. TRANSCRIPT (1 type) — locked for all 14 units
| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| TX-AMEND | Applies one approved wording change: either as an A/B alternate or into the locked file, plus the shared pack (verbatim) and changelog | Transcripts are locked, but a unit's visual pass may still adjust wording | Hadi-approved wording → TRANSCRIPT_LOCKED + pack + changelog | Atomic | 6 |

---

## 3. AUDIO FROM TRANSCRIPT (5 types)
**Why:** audio is the only stored time source. Every beat's timing derives from its take. Ravi's TTS voice is used until Hadi calls the final run, then clone takes are swapped in one for one.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| AUD-TAKE | Makes one beat's voice take | One take per beat keeps changes atomic | transcript line → audio file | Atomic | 4 |
| AUD-WORDS | Aligns word timings for one take and records its SHA | Pulses, captions and visuals anchor to words | take → word table | Atomic | 4 |
| AUD-MACHINE-CHECK | Loudness, peak and onset checks for one unit's takes | Machine defects get fixed by us, never sent to Hadi | unit takes → PASS/FAIL list | Atomic | 6 |
| AUD-MUSIC-SFX | Edits one music phrase by the bar (with auto-ducking under speech), or places the one allowed SFX type (photo shutter) | One continuous music track under the whole video | score, unit → edited phrase / SFX entry | Atomic | 12 |
| AUD-CLONE-SWAP | Final run only: swaps one Ravi take for Hadi's clone take and re-times | Wording may still change, so cloning happens last | clone take, beat → new take + word table | Atomic | 5 |

---

## 4. ASSETS (11 types) — opened only from 100%-approved PDFs
**Why:** assets are the real pictures, models and clips. Starting them before the PDF is approved wasted the most time (the slot machine: 5 whole-object passes stuck at 5–6/10). Each asset becomes its own line: describe it, choose how to make it, make it element by element, have someone else critique it, raise it.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| ASSET-EXTRACT | Lists every asset an approved PDF needs, with its beats and panels | Turns the visual story into a work list | approved PDF → asset list | Atomic | 8 |
| ASSET-LINE | Owns one asset from description to registered file | One parent per asset, so its state is visible | asset list entry → registered asset | **Composite** (DESCRIBE, METHOD, a make type, CRITIQUE, RAISE10, REGISTER) | 5 |
| ASSET-DESCRIBE | Describes one asset: look, parts, motion, end state, compared against its PDF panel | A testable target before anything is made | PDF panel, narration → description | Atomic | 6 |
| ASSET-METHOD | Chooses the method (image, audio, video, Blender, other), plus a fallback and cost | The cheapest method that reaches the look wins | description → method record | Atomic | 5 |
| ASSET-IMAGE | Generates or edits one image asset | Most 2D assets | description, prompt → image | Atomic | 8 |
| ASSET-VIDEO | Generates one video or transparent clip | Allowed as an asset; its timing lives in JSON | description → clip + alpha | Atomic | 15 |
| ASSET-BLENDER-ELEMENT | Builds or fixes ONE element of a 3D asset (e.g. reel window, lever, material). Never the whole object | Hadi: design is atomic, one element per job | element spec, .blend → updated element | Atomic | 22 |
| ASSET-RENDER | Renders one frame or clip. Fast draft first, full quality only at the end | Hadi: simple changes must be fast | .blend, params → render | Atomic | 9 |
| ASSET-CRITIQUE | Someone other than the maker writes a critique against references and gives a score out of 10 | We can't trust our first look (M-23) | render, references → critique + score | Atomic | 6 |
| ASSET-RAISE10 | Improves one element from the critique (~1 point out of 10), then a non-maker re-scores it | Same improvement unit as the PDF | critique, asset → improved asset | Atomic | 9 |
| ASSET-REGISTER | Puts the asset in assets/ with provenance and licence, so JSON can point to it | "If it is not in the JSON it doesn't exist." Assets need a stable pointer | asset file → registered pointer | Atomic | 4 |

---

## 5. AUDIO → JSON: unit and beat production (7 types)
**Why:** the live link always plays the whole film, at least as audio. Each unit is one compartment holding its beats. Beat holds take, words, pause and caption. Times are numbers inside their container or pointers within the unit.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| UNIT-BUILD | Owns one unit compartment from beats to validated root inclusion | One parent per unit in the JSON | transcript, takes → validated unit file | **Composite** (BEAT-BUILD ×n, UNIT-MIGRATE, ROOT-JOIN, REV-CHECK-ALL) | 8 |
| BEAT-BUILD | Owns one beat: shell + audio + caption | Hadi: beat jobs nest atomic and smaller jobs | transcript line, take → complete beat | **Composite** (BEAT-SHELL, BEAT-AUDIO, CAPTION) | 5 |
| JSON-BEAT-SHELL | Creates one beat compartment: lead, tail, pause value, source link | The closed container everything anchors to | transcript line → beat entry | Atomic | 5 |
| JSON-BEAT-AUDIO | Attaches the take, word table and SHA to a beat | Audio is the only stored time | take, word table → beat audio fields | Atomic | 4 |
| JSON-CAPTION | Caption text and timing for one beat | Captions were measured too fast in Unit 7 (10 of 13 beats) | words → caption entry | Atomic | 5 |
| JSON-UNIT-MIGRATE | Migrates one unit to the current compartment form, with an identity proof against the old one | Schema changes must not change the film; historically 64% of first passes failed | old unit → migrated unit + proof | Atomic | 15 |
| JSON-ROOT-JOIN | Joins the unit files at root (shared score, cameras, assets) and proves the root loads | The whole film loads from one root | unit files → root + load proof | Atomic | 12 |

---

## 6. VISUAL LAYER → JSON (7 types)
**Why:** pictures enter the film as JSON decisions that point to assets: backgrounds by scene, elements placed per beat, carry between units. The compiler stays generic.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| JSON-SCHEMA-LENS | Tests one schema lens (scene, camera, motif, continuity, variant) on a sample unit and measures it | Schema decisions shape every later job, so they are tested before adoption | proposal, sample unit → verdict + spec change | Atomic | 25 |
| JSON-SCENE-WRAP | Groups a unit's beats into scenes, each with its background and visual-grammar decision | Scene is the visual lens between unit and beat | unit, PDF → scene entries | Atomic | 9 |
| VIS-BACKGROUND | Sets one scene's background, or the void state (visible / invisible) | The most basic visual layer, built first | scene decision, asset → background entry | Atomic | 8 |
| VIS-ELEMENT-PLACE | Places one asset in a beat or scene: position, when it appears, when it leaves | Elements are added one per job | registered asset, beat → layer entry | Atomic | 8 |
| VIS-ASSET-INGEST | Adds an asset's pointer and metadata to JSON, and checks it resolves | No asset is used unregistered | registered asset → JSON pointer | Atomic | 4 |
| VIS-CARRY | Matches what one unit carries out with what the next carries in | Visuals carry from unit to unit; 23% of historical carry work needed redoing | neighbour units → matching carry entries | Atomic | 6 |
| PLAYER-CONTRACT | One generic compiler or player feature, with a test. No video-specific code | The HTML player must work for any video | spec → player change + test | Atomic | 22 |

---

## 7. VISUAL CHOREOGRAPHY LAYER (5 types)
**Why:** motion, emphasis and camera are the last layer, read from each PDF's visual narration. Each move is anchored to a word with a named timing offset.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| CHOR-PASS | Turns one scene's visual narration into choreography child rows, then checks the scene moves smoothly as a whole | One parent per scene keeps motion consistent | PDF narration, scene → child rows + smoothness check | **Composite** (CAMERA, ANIM, PULSE, TRANSITION) | 12 |
| CHOR-CAMERA | One camera move or framing, matched against or better than the original cut | Below-cut camera never goes live | beat, cut reference → camera entry | Atomic | 9 |
| CHOR-ANIM | One element animation (appear, move, transform), with its reason | Motion is set in JSON only | element, word anchor → animation entry | Atomic | 8 |
| CHOR-PULSE | Pulses on the stressed syllable: once per mention, at least 0.5 s apart, named on-screen objects only | Emphasis follows the narration | word table → pulse entries | Atomic | 5 |
| CHOR-TRANSITION | One transition between adjacent scenes, with offsets that fit both scenes | Scene changes must be smooth | two scenes → transition entry | Atomic | 8 |

---

## 8. REVIEW AND QUALITY (7 types)
**Why:** an independent verdict is the only thing that counts as done. At ~170 verdicts per day, reviews were the historical limit, so sampling follows each type's rework rate.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| REV-ROW | Independent effective yes/no on one done row, from fresh files, by a different worker | Done = verified | row, files → verdict | Atomic | 5 |
| REV-SAMPLE | Re-checks a sample of "yes" verdicts and measures how often they flip | Checks the checkers | verdicts → flip rate | Atomic | 6 |
| REV-CHECK-ALL | Runs validators over all units and mints rows for the findings | Keep deterministic checks at zero findings | all units → findings / rows | Atomic | 6 |
| REV-FRAME-PROOF | Compares a staging frame with its approved PDF panel | The PDF is the anchor | staging, panel → match verdict | Atomic | 7 |
| REV-CUT-CHECK | Side-by-side with the original cut at the same seconds | The cut is the floor | staging, cut → parity verdict | Atomic | 9 |
| REV-PHONE-WATCH | Watches and listens to one unit on a phone-size player and lists defects | Hadi watches on his phone | live/staging unit → defect list | Atomic | 12 |
| REV-GATE-BUILD | Turns a mistake seen twice into a code gate, with a planted test | A repeated mistake is a gate not yet built | mistake class → gate + test | Atomic | 9 |

---

## 9. A/B (5 types)
**Why:** the final experience: Hadi gives a prompt, we make variants, he plays them and picks. Variants exist at the level that varies and share the same end state.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| AB-SPEC | Turns Hadi's prompt into a variant spec: level, end state, default | A testable variant | prompt → spec | Atomic | 7 |
| AB-BUILD | Owns one variant until it is playable | Variants nest real work from other categories | spec → playable variant | **Composite** (children from PDF, audio, asset, JSON and choreography types, plus AB-FORK) | 8 |
| AB-FORK | Creates the variant fork in JSON, with both sides validated | Variants coexist; the default plays and never blocks | spec, unit → fork entry | Atomic | 8 |
| AB-PICK | Prepares the choice for Hadi and records his pick as the default (waiting not counted) | He decides by playing | variants → default set | Atomic | 6 |
| AB-RETIRE | Archives the losing variant and keeps the record | Keeps the JSON clean | pick → archived variant | Atomic | 4 |

---

## 10. DELIVERY (4 types)
| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| LIVE-PROMOTE | Promotes a reviewed staging package to live through the load-tree gate, with the remote head verified | Live is what Hadi watches | staging package → live + proof | Atomic | 15 |
| RUNTIME-TRIM | Final timing pass for one unit (pauses, holds) | Timing is adjusted at the end, not while layers are still being added | unit → timing changes | Atomic | 18 |
| FINAL-CAPTURE | Captures the MP4 from the HTML player | The MP4 is only the final capture | live player → MP4 | Atomic | 25 |
| PUBLISH-PACK | Publishes the shared pack, licence files and description links | The repository is linked in the video description | approved state → published pack | Atomic | 9 |

---

## 11. TEAM OPERATIONS (11 types)
**Why:** history shows operations ate the system. On 2026-12-14, main chat's active time was 35.6% reporting, 16.4% communication plumbing and 15.6% spiral, against 19.0% film. Reports ran at 144 in 4.5 h with zero marked minimal. These 11 types replace ~14 overlapping recurring jobs, each with one done-check.

| Type | What it does | Why | Inputs → Output | Kind | Own min |
|---|---|---|---|---|---:|
| OPS-PLAN-DAY | Drafts or revises the multi-day plan with Noema's input (a proposal until Hadi says yes) | Hadi: plan first | catalog, measurements → day blocks | Atomic | 45 |
| OPS-PLAN-BLOCK | Assigns types, objectives and lanes for the next 2-hour block | Turns the plan into claimable work | plan, queues → block table | **Composite** (OPS-ROW-MINT ×n) | 15 |
| OPS-ROW-MINT | Mints rows with lane, target file, done-check and deadline | A row nobody can claim or check is waste | block entry → rows | Atomic | 6 |
| OPS-DISPATCH | Dispatcher cycle: fills free slots and takes overflow or overdue rows | Keeps workers busy on the right rows | queues → claimed rows | Atomic | 8 |
| OPS-QUEUE-REPAIR | Re-queues stale claims (with the cause), releases frozen rows, turns each blocker into an owned row | Wait, not work, was the historical cost (Noema lane ~2 days per row) | queues → repaired rows | Atomic | 6 |
| OPS-TLDR | The 15-minute report: plan progress first, honest tier, chart, voice note, my response line | Hadi steers from it | numbers → report | Atomic | 22 |
| OPS-MANIFESTO | Hourly: time-of-day split, plan versus actual, one concrete change, report watch | Measures where time goes and acts on it | time ledger → split + change | Atomic | 12 |
| OPS-COMMS | One lead message to Noema, or one supervisor message to a side chat, with proof it arrived | One owner (Ravi-main), one message per decision | decision → delivered message | Atomic | 7 |
| OPS-LIAISON-SWEEP | Sweeps Noema's inbox and the team mailbox, and writes evidence briefs (never sends) | Prepares main's replies | inboxes → briefs | Atomic | 8 |
| OPS-SELF-MAINT | Records a Hadi ruling or lesson in every instruction layer and removes what it supersedes (proof: a grep for the old wording finds only dated history) | No stale instructions | ruling → updated layers | Atomic | 9 |
| OPS-INFRA-REPAIR | One fix to git pusher, quota, a cron, storage or the dashboard pipeline, read back | Infrastructure faults stalled whole lanes | fault → verified fix | Atomic | 9 |

---

## Evidence base (mined 2026-12-15, read-only)
- **Rows:** 7,693 parsed rows in plans/jobs/ctx (171 family labels; 65 further briefs in plans/jobs/pending have no frontmatter). Status: done 5,294 (69%), deferred 1,134 (15%), skipped 362, parked 305, duplicate 146, superseded 105, review-failed 94. Effective-no 13.0% of known verdicts (10.2% excluding review rows themselves); any redo indicator on 651 rows (8.5%) — redo is minted as a new row, so count it as its own instance.
- **Where rows actually went:** context/observe passes ~2,258 + GAPCLOSE 880 + standards/recipe ~340 + REF 62 ≈ 46% of all rows; review kinds 1,009 (13%); ops-ish 668 (9%); JSON layers 513 (7%); all PDF 409 (5%); audio/transcript 368 (5%); skeleton 213 (3%); fix/tooling/gates ~450. Observe is the biggest stage (2,700 rows). This catalog absorbs per-segment context into PDF-SEG-CONTEXT and standards into OPS-SELF-MAINT, but the historical observe/gapclose layer needs an explicit decision: retire it, or add types (see open question 6). ~970 context rows were deferred second passes that never ran — do not size for those.
- **PDF→film transfer is separate from PDF production:** UPDF-APPLY 89 + ANCHOR 71 + VERIFY 62 + CTX 37 + MATCH 23 = 282 rows vs UPDF core 102. In this catalog that work sits in REV-FRAME-PROOF, VIS-CARRY and PDF-FRESH-CHECK; if it stays that large it may need its own type.
- **Elapsed time per row** (PLAN_STATS.md, includes queue time): gapclose ~30 min, gate 33, fix 40, reference-agree 62, skeleton 86, PDF piece 94–103, asset 546, layer 1,235, audio 2,492, Noema lane 2,941. When actually run, Noema's execute rows took a median of 78 min.
- **Rework concentrates in:** compartment migration (64% first-pass ineffective), schema 48%, carry 23%, transcript 21%, audio 20%, layers 17%, assets 15%.
- **Operations:** 144 reports in 4.5 h (STANDARD 141, FULL 3, MINIMAL 0). Dashboard made 54 of them, including 32 snapshots with output 1. The team mailbox has 228 files, 195 of 225 marked as needing main. The lead channel has 124 files in ~8 h, mostly about stale, duplicate or unchanged items rather than film decisions.
- **Git/ledger:** sz-jobs 4,840 commits since 2026-12-10 (1,166 batch commits carrying 7,096 jobs; Dec 11 spike was pre-batching per-job commits), sz-next 471 (304 staging), live branch 156, dashboard 1,138. Ledger: 8,152 entries Dec 11–14; top prefixes SWEEP 988, SYNC 986, CTX 607, LAYER 556, REVIEW 416, UPDF 357, ESC 327 (307 of them on Dec 14 alone). Bookkeeping prefixes are ~47% of ledger entries; the most-churned files are coordination files (LESSONS.md 727 touches, HQ.json 463), not film files. Mistakes: 25 classes, dominated by M-04 unclaimed deadlines (80 recurrences), M-02 stale numbers (39), M-13 wrong-lane acks (39). Lessons: 185 current, only ~10% about film/PDF/visual/audio.

## Open questions for Noema and Hadi
1. Segment size: by page or by scene? How many RAISE10 rounds to reach 80?
2. Time split per block while PDFs run (strawman: 60% PDF, 25% JSON, 15% operations). Operations historically took ~68% of main's time, so which cadence cuts get it to 15%?
3. Review policy: review everything, or sample by each type's rework rate (ceiling ~170 verdicts per day)?
4. Which 10–20-minute types should split further? Is OPS-PLAN-DAY the only 30–60-minute type?
5. Noema's measured minutes and capacity per type, and any categories she sees that are still missing.
6. The historical context/observe layer (~46% of rows: observe passes, gapclose, standards, ref-agree): retired under the new flow, or kept as 2–4 types (which would push the catalog toward ~79)?
