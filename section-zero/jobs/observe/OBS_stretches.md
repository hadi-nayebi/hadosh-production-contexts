# OBS_stretches — stretches of 4–6 beats grouped by talking point (P017)

- job: J0021 · family PLAN (RES→PLAN→TOOL) · agent e2338826 · scope: tools + split config (no beat content)
- upstream: Hadi voice 23:17 EST 2026-12-10 ("don't make it fixed five … four, five, six … around different talking points … if there is a good study, shift into that") · `plans/jobs/pending/P017.md`
- downstream: tool branch `muse/sz-tool-stretches` (split tool + config), DISPATCH §11, playbook wording; integration later (root lock)
- status: tool built and proven; **not integrated** (live branch untouched)

## 1. What the evidence says (and doesn't)

| Source | What it shows | Evidence type | Use here |
|---|---|---|---|
| Rey et al. 2019, *A meta-analysis of the segmenting effect*, Educ. Psych. Review 31:389–419, https://doi.org/10.1007/s10648-018-9456-4 (56 studies, 88 comparisons) | Learning improves when instruction is cut into **meaningful, coherent** segments (small–medium effects on retention and transfer, d ≈ 0.32/0.36), also when the system sets the pace; load goes down | Meta-analysis (strong) | Cut stretches at idea boundaries, never mid-idea. Says nothing about how many beats per segment. |
| Zacks, Tversky & Iyer 2001 (event segmentation; summary at https://conductcognition.com/event-segmentation-task) | People split continuous activity into nested units; in their films coarse units averaged **34.3 s**, fine units **12.8 s**, and coarse boundaries line up with fine ones | Lab studies, everyday-activity films (moderate; not lessons) | Our stretches are 17–44 s, median 32.5 s: the size of one coarse "event". A talking point ≈ one coarse event. |
| McKee, *Story* (1997), p. 38, quoted at https://litreactor.com/columns/what-works-what-doesnt-citizen-kane/ | "A sequence is a series of scenes — generally two to five — that culminates with greater impact than any previous scene" | Screenwriting craft (heuristic, not data) | A stretch should end on its strongest turn (the reveal or question). 2–5 sub-units per unit, close to Hadi's 4–6. |
| Cowan 2001 (already in STANDARDS.md) | Working memory holds about 4 ± 1 chunks | Review (strong) | Keep about 4 new elements per talking point. Supports 4–6 beats, since each beat adds roughly one element. |
| Guo, Kim & Rubin 2014, L@S, https://doi.org/10.1145/2556325.2566239 | Median watch time ≤ 6 min whatever a video's length | Log study (about whole videos) | **Not** evidence for stretch size. Listed only so nobody cites it for that. |

**Conclusion.** No study prescribes a beats-per-stretch number. What is supported:
- boundaries at turns in the idea;
- units of about 30–40 s (one coarse event);
- a few sub-units per unit.

Hadi's 4–6 fits all three, so 4–6 stays the starting distribution. One rule follows from the evidence: **choose the boundary by the talking point first, then check the size.** Refinement criterion: if a stretch keeps needing a `size_reason`, or runs over ~45 s, look at the talking point, not the number.

## 2. Proposed stretches B001–107 (23 stretches)

The stretches currently finished or in flight (b011-015 done, b016-020 verifying, b021-025 executing) and their neighbours b001-010 and b026-035 are already 5 beats, each one talking point. They are **kept as-is**, with byte-identical fragments. Only B041 onward is regrouped. b036-040 keeps its id and file.

| stretch | beats | n | seconds | unit(s) | talking point |
|---|---|---|---|---|---|
| b001-005 | B001–B005 | 5 | 20.3 | U01 | The opening question: how would you turn words into numbers? |
| b006-010 | B006–B010 | 5 | 30.5 | U01/U02 | The promise, then one number per word (canoe 2, yacht 4) |
| b011-015 | B011–B015 | 5 | 32.6 | U02 | A number is a name tag; its arithmetic belongs to the numbers, not the words |
| b016-020 | B016–B020 | 5 | 40.2 | U02 | Order by size: what one number can and cannot carry |
| b021-025 | B021–B025 | 5 | 36.5 | U03 | A second number: placing boats on a plane (size × history) |
| b026-030 | B026–B030 | 5 | 35.8 | U03 | Arrows from one center: direction shows likeness |
| b031-035 | B031–B035 | 5 | 44.3 | U03/U04 | More vessel words, then what the plane is missing (speed) |
| b036-040 | B036–B040 | 5 | 29.7 | U04 | A third direction: speed |
| b041-044 | B041–B044 | 4 | 17.5 | U04 | Houseboat and cutter: close on the map, different in purpose |
| b045-048 | B045–B048 | 4 | 22.8 | U04 | No direction left in the room: step inside the computer |
| b049-052 | B049–B052 | 4 | 31.2 | U05 | Recap in concept space: what makes them all boats? |
| b053-056 | B053–B056 | 4 | 31.8 | U05 | Boatness: the direction the arrows share |
| b057-061 | B057–B061 | 5 | 35.4 | U05 | Purpose: home versus patrol, regroup by purpose |
| b062-065 | B062–B065 | 4 | 28.1 | U05 | The houseboat's little step points toward house |
| b066-072 | B066–B072 | 7* | 33.7 | U05 | The house local map (area, age, materials), then pull back |
| b073-077 | B073–B077 | 5 | 32.5 | U05 | Other boats, other steps: patrol, sport, transport; cabin versus manor |
| b078-082 | B078–B082 | 5 | 36.2 | U06 | Concept space: directions learned from text, families of concepts |
| b083-086 | B083–B086 | 4 | 26.9 | U06 | Same idea, another language: boat to barco |
| b087-090 | B087–B090 | 4 | 31.2 | U07 | From a word to a phrase to tokens |
| b091-094 | B091–B094 | 4 | 32.8 | U07 | boat + ness; change the job: the text calculator |
| b095-099 | B095–B099 | 5 | 42.3 | U07 | Sentence, paragraph, chapter, book |
| b100-104 | B100–B104 | 5 | 42.6 | U08 | Back to the map: more directions than we can show (12,288) |
| b105-107 | B105–B107 | 3* | 23.3 | U08 | Context changes direction: the word bank |

**Distribution:** 4 beats × 8, 5 × 13, 3 × 1, 7 × 1. Seconds: median 32.5, min 17.5, max 44.3 (beat median 7.27 s). Only b031-035 and b026-030 cross a unit boundary, and those were inherited.

**Size reasons (\*):**
- **b066-072 (7 ids):** only 5 are timed beats. B069 and B070 are zero-length placeholders at 455.81 s. The talking point closes at B072; splitting it would leave a 2-beat stretch.
- **b105-107 (3):** the last talking point of the film, while the ending is being redesigned (ending options A/B/C, P016). Regroup when the ending is decided.

**Watch:**
- **b041-044 is short (17.5 s).** If the B041–B048 talking points get richer narration it is fine. Otherwise B041–B045 / B046–B048 is the alternative cut, with B045's "try the three moves" as the hinge.
- **P016 will reshape B078–B107** (sphere, language sheets, ness dive, dictionary). Those stretches will be regrouped by the new talking points when P016 is decided. The tool makes that a config edit plus an identity check.

**Existing plans written in 5s** (B041-045, B046-050, B051-055, B056-060): they stay valid, since they are written per beat. When a stretch is dispatched, its PLAN step re-cuts the execution rows to the new stretch id. No plan needs rewriting now.

## 3. Stable beat ids under insert/delete

- **Ids never change.** B001…B107 keep their numbers forever.
- **Inserted beat:** previous id + a letter: B027a, then B027b. A beat before B001 would be B000a.
- **Deleted beat:** its id is retired, never reused, and noted in the stretch fragment's `_readme`.
- **Display order** is the order of beats in the joined film. The beat number Hadi sees (the ordinal) is computed from that order and is never stored.
- **Stretch membership is positional:** a beat belongs to the stretch whose `from…to` range contains it in the order. B042a inserted after B042 joins b041-044 with no config change. Stretch ids and fragment file names are labels that never change once created; b041-044 stays "b041-044" even with 5 beats.
- **Already compatible:**
  - player, review overlay, `review.py --section` and the validator look beats up by id and order, never by number pattern;
  - `split_scene.py`'s signal and cue routing now reads an optional letter (`-b042a` → B042a);
  - the existing names `say-canoe-b032b`, `line-b033b` and `pulse-canoe-b032b` still fall back to B032/B033, as before.

## 4. Tool change (branch `muse/sz-tool-stretches`, not integrated)

**`tools/split_scene.py`:**
- reads `stretches: [{id, from, to, talking_point, size_reason?}]` from the config. The legacy `stretch_size` still works;
- refuses gaps, overlaps, unknown beats and sizes outside `size_range` [4, 6] without a `size_reason`;
- joins a split root first, so re-splitting the live film works;
- reads letter-suffixed beat ids in signal/cue names;
- avoids duplicating the root `_readme` SPLIT line.

**`tools/split_config.section-zero.json`:** the 23 stretches above with their talking points; `stretch_size` removed.

The generic include (player.js, scene_include.py) needed no change: any number of fragments of any size already works.

**Proof** (`pipeline/jobs/P017-stretches/proof/identity.txt`):
- Joined film, all keys except the root `_readme`: **byte-identical** to v19+HQ (base 2bd5997): sha256 d0a29db3…, 3,552,468 bytes. Key order equal.
- Same check through **player.js `resolveIncludes`** in node: identical.
- Fragments **b001-005 … b036-040 byte-unchanged**, so in-flight stretch branches don't clash.
- Root changes: only the fragment include lists and the SPLIT `_readme` line. The 14 old B041–B107 files are replaced by 15 new ones.
- Validator: **0 errors, 0 warnings, smoothness 0**, 107 beats.
- Insert test: B042a lands in b041-044, signal `-b042a` routes there, `-b031b` falls back to b031-035, and the rejoin equals the edited film. A gap config is refused with a clear message.
- **No frame render was needed:** the player renders the joined object, which is identical, and `_readme` is ignored.

**Integration** (later, by the integrator):
- **Lock:** `root` plus the new B041+ fragments. This needs a moment when no job edits the root, as P001 b021-025 may hold a root cross-lock.
- **Contents:** one squashed commit with the root, 15 new files, 14 deletes, the split tool and the config.
- **Check:** then live at 412×915. Since the joined film is identical, the picture must be unchanged.

## 5. Next jobs
1. **INTEGRATE stretches** (PUSH-INTEGRATE, lock root): when the root lock is free, before any B041+ execution starts. Then a phone check.
2. **Regroup B078–B107** after Hadi decides P016/ending: a config edit plus the identity proof.
3. **INDEX.md:** list plans under the new stretch ids, with old B041-045… plan files linked by beat (planning coordinator).

**Blind spots:**
- I did not re-read every beat's visual notes, only titles and narration, when choosing boundaries. The planning coordinator should flag any boundary that cuts a continuous camera move; none is known in B041+, which has no render nodes yet.
- The research covers lessons and stories in general, not beat counts specifically, because no such study exists.
