# Section Zero / "Direction": handoff to ChatGPT

**From:** Ravi (Hadi's Muse agent) · **For:** ChatGPT, starting fresh · **Written:** Fri Dec 25, 2026, about 22:20 EST (America/New_York)
**Covers:** Dec 21–25, 2026

Hadi Nayebi is the director. You have worked on this film before: ChatGPT/Codex built the first versions of Units 1–6 (Cut 13). Since Dec 22, Ravi has run production in Blender. This document tells you where things stand, what Hadi has decided, how the work is done, and what went wrong, so Hadi does not have to explain it all again.

**Before you reply to Hadi:** he is dyslexic. Keep answers short, plain and scannable: short sections, tables, no walls of text. Ravi sends every message as text plus a voice note. If you can't do audio, keep the text extra short.

---

## 1. The project in one screen

| | |
|---|---|
| Film | Section Zero / "Direction", a Hadosh Academy explainer. It follows "3.2 Quadrillion Tokens" and teaches how a language model turns words into numbers and keeps their meaning. |
| Size | 14 units, 197 beats. Hadi locked the transcripts for all 14 units on Dec 13, 2026. |
| Voice | Hadi's cloned voice on fal.ai (Chatterbox text-to-speech), from one approved reference sample. |
| Format | 1280×720, 30 fps. Made to read on a phone. The only sound effect is a camera shutter at photo moments. |
| Production | **Blender only** since Dec 22, 2026, in Blender 4.3.2 run headless from Python. |
| How a unit is built | Each unit is generated from a declarative spec by one shared builder, `kit/build_unit.py`. Shared assets (workshop set, dictionary, grid, props) live in linked library `.blend` files. Rendering is Cycles with one preset for the whole film. |
| Video repo | GitHub `hadi-nayebi/hadosh-production-contexts` |
| Drive root | "Workshop Outline — After 3.2 Quadrillion Tokens" (ID `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`), in Hadi's Google Drive |

---

## 2. Where things stand now (22:20 EST, Dec 25)

| Item | State |
|---|---|
| **Units locked** | **2 of 14** |
| Unit 1 | Rebuilt "GEN" version (generated from code) locked by Hadi at **05:16 EST Dec 25**. Final rendered and published. |
| Unit 2 | Rebuilt GEN version locked by Hadi at **16:31 EST Dec 25** from a draft preview plus the joined Units 1–2 ("I don't see any problems"). Its full-quality final is **queued**: 1,374 of 2,748 frames are rendered, and the rest wait until all video work is done (render policy, section 4). |
| Unit 3 | In focus since **16:31 EST Dec 25**. **Nothing watchable has reached Hadi yet.** |
| Tonight's target | Unit 3 chunk **C1** (frames 1–842, about 28 s, beats B021–B024) as a draft. Hadi at 21:46: "Send the first chunk tonight, even late." C1 must still pass its film checks first. Then Units 1–2 joined with C1. |
| Last thing Hadi could watch | A draft-size contact sheet at 17:10 (a Unit 2 frame). |
| Full Unit 3 joined with Units 1–2 | Not tonight. The rest of Unit 3 needs the boats-map arrows built, plus one decision from Hadi on overlapping arrows (section 7). |

**What C1 still waits on (as of 22:20)**
- The C1 practice build (dry run) passed all 13 layers at 22:07. One combined review of the arrow-layer wiring and the spec merge is running.
- An old code self-test is being moved out of the build's refusal path, under Hadi's 21:19 rule "Blender never waits on code tests".
- A redesign of the delivery check is running. It decides whether a draft may be sent to Hadi; it does not block building or drafting.
- Also needed: Unit 3 audio for frames 1–842 (running) and the chunk table file (scheduled).
- After that: build the C1 scene, compare every frame against the approved v6 scene, draft at 512×288, review, deliver.

**Unit 3 source.** The approved reference is the "v6" scene, the one behind the video Hadi watched on Dec 24. Its every-frame data dump was accepted at 19:18 Dec 25 (4,084 frames, 136.13 s).

---

## 3. Timeline, Dec 21–25

| When (EST) | What happened |
|---|---|
| Dec 21 | Hadi locks Unit 1 v3, built by ChatGPT (PR #76). The previous Muse agent, also named Ravi, was reset around then. |
| Dec 22 | The new Ravi audits the context. Hadi says production is **Blender only**. Cut 13 (ChatGPT, PR #78, 8:38) passes technical checks. Unit 1 inventory (73 motions) and critique. Hadi's notes on v4: question pause too long, flights must be true arcs, labels grow from a dot. v5 fixes these. **Unit 1 locked 22:52 → Cut 14.** |
| Dec 23 | Cut 14 published (PR #79). **Unit 2 locked 02:16** after Hadi spotted two bugs (canoe blink, brass reader overshoot), both fixed; Cut 15 (PR #80). |
| Dec 23 | Clean music source found, so effects come out of the score. Cut 16 (PR #81) fixes the joins. Shared kit built (labels, linked workshop set). |
| Dec 23 14:26–22:13 | Arrow and label standards, then a **43-decision lock package Hadi approved "all yes"** (16:30). Local-origin grid standard (19:20). fal connected. Daily repo sync agreed (22:13). |
| Dec 24 00:52 | Rollout versions of Units 3–6 delivered. 01:31: Hadi says grids appear and disappear too fast. |
| Dec 24 11:52–12:52 | Hadi rejects a film-wide grid-timing rule: **"the grid is a concept"**. Grid grammar, pause ceiling, narration-vs-picture rule. |
| Dec 24 15:02–15:24 | **World-space rule**: objects live in the world and only the camera moves. 24 camera-placed object groups found and fixed. Evening: "final" Units 3–6 and joined 1–6 delivered. |
| Dec 24 20:24 | **Hadi rejects joined Units 1–6 with 30 screenshots**: grids off the arrow hub and slanted, frozen picture, camera and size problems. Root cause: shortcut construction (camera-derived placement), and checks that compared the wrong things. |
| Dec 24 21:52–23:47 | Units 1–2 reopened for the professional rebuild (21:55). New rules: no rhetorical questions, fixes never wait on Blender, dashed lines, one grid asset, "right way" research on both builder and reviewer side, one production method film-wide, pre-render method audit. |
| Dec 25 00:06–01:55 | One unit at a time, scene built from code (spec → `build_unit.py`). Ravi names his role: VFX production manager plus pipeline supervisor. Atomic-fix and three-worker rules approved. |
| Dec 25 05:16 | **Unit 1 GEN locked**; published 05:22 (PR #82). |
| Dec 25 13:27 | Unit 2 render starts, **683.5 min after focus** (Unit 1 took 99). |
| Dec 25 15:28–15:29 | **Render policy**: drafts until lock, finals only for locked units, at the end. |
| Dec 25 16:31 | **Unit 2 locked**; Unit 3 focus starts. |
| Dec 25 16:31–18:33 | Blender blocked by a code-CI gate for 122 min. |
| Dec 25 18:32 | Hadi approves **five structural changes** (section 5). |
| Dec 25 19:03–19:31 | Every scheduled job reports, every report gets an on-call-style reply, and "silence is blindness". |
| Dec 25 21:03 | Hadi: why does no piece of Unit 3 render? Answer: chunking was applied to rendering but not to building. Chunk-scoped build started. |
| Dec 25 21:19 | Hadi approves **"Blender never waits on code tests"** and **"pipeline freeze inside a unit"**. |
| Dec 25 21:46 | "Send the first chunk tonight, even late." |
| Dec 25 22:07 | C1 practice build passes all 13 layers for the first time. |
| Dec 25 22:14 | Hadi: fix the daily and performance pictures **between units**, not now. |

---

## 4. Hadi's standards (the substance)

### Decision standard (Dec 23, repeated Dec 24)
- Choose the **common-sense, objectively correct option**. Never a blanket rule, and never an arbitrary pick.
- **Decide at the right level:**
  - Video-agnostic choices are the same across the whole film: render settings, fonts per label kind, pause table, motion physics, music rule.
  - Environment look is the same within an environment, for example workshop light and shadows.
  - Asset choices are decided **per asset, per unit**: exits, origins, grids, timing.
  - The same kind of thing must not behave differently in nearby scenes.
- When Hadi corrects one case, record the **principle and its reason**, not a universal rule. Turning a correction into a blanket rule is Ravi's recurring mistake.
- Fix the structure, not the symptom. Example: a shutter baked into the music → find clean music and make the shutter its own sound. Never dip the music over it.
- **Research the professional method first** (Blender manual, studio practice) and cite it. Builder and reviewer each research independently. A review verdict is exactly **"right way"** or **"shortcut"**; never "unsure". A shortcut is redone.
- One production method film-wide. A unit built a different way is a defect.

### Film construction
- **World space (Dec 24):** every object sits at its real 3D location, sized and oriented from scene geometry. Only the camera moves. Nothing is placed to look right from one camera position or pinned in front of the lens. Text cards may turn to face the camera (rotation only).
- **One coordinate system:** one Z (up) and one XY plane for the whole film. Every grid sits exactly on its arrows' hub. Prove it with numbers on every frame.
- **Grids are a concept, not a rule (Dec 24 11:55):**
  - Shared by every grid: the look. A fading XY grid plus a Z axis at the local origin, the same line style and pulse look, and lines that dissolve to nothing with no hard edge.
  - Decided per grid: duration, number of pulses and on which words, when it opens and leaves, size, orientation. Never slanted.
  - Grid grammar: a grid belongs to an origin and shows only while the view is in that origin's space. It keeps constant contrast while on, and leaves when it would distract. Camera moves between spaces are transitions (straight lines → dashed → hidden behind curved lines that read straight locally).
  - Origins and grids are story tools, decided case by case.
  - There is one master grid asset, instanced at each origin.
  - Grids are paced to the narration they serve, never flashed on one word (Dec 24 01:31).
  - Landing never jumps. Grids that line up at a join share one world transform.
  - The house local map's first grid comes at the start of Unit 7.
  - Hadi judges grids only after watching the whole joined film.
- **Arrows (Dec 23):** heads about twice their old size. Flat arrows are fine in 2D scenes. In 3D and computer-space scenes, arrows are truly 3D (round shaft, cone head) and perspective makes them thicker toward the camera, without exaggeration. Ceilings: a head never takes more than half its arrow on screen, base under about 30 px wide at 1280×720. Floors: head base about 11 px, shaft about 1.6 px. Every arrow sharing a hub has one common hub height (reviewer rule, Dec 25 17:48).
- **Labels (Dec 23, style B):** colour, font and capitals exist only to cut confusion.
  - Axis names: CAPITALS, 16 px, in a colour reserved for axes.
  - Boat names: lowercase, 20 px (18 px floor when crowded), dark ink on a card. The card border and arrow may carry the boat colour; the word stays dark.
  - Readouts and date tags: at least 24 px.
  - Boats under discussion get a colour different from background boats and from axes.
- **Dashed lines (Dec 24):** on 3D computer-space lines, dash and gap stay constant on screen, with more dashes as the camera nears and never long breaks. Dashes printed on paper are ink, sized in the object's own space. Solid lines are never thinner than about 1.5 px.
- **Motion grammar:**
  - Every asset gets an origin that makes sense for it. Words come out of the opening book. Not every number comes from the CRT; for example, Unit 3's [6, 2] grows in place.
  - Labels fly true ballistic arcs (about 16 frames) and grow from a ~3% dot to full size at the apex. Keep the bounces.
  - "Absent" means render-hidden, never scaled to 0.0001.
- **Pauses:** use researched values only. Sentence 0.7–0.95 s, idea/section 1.1–1.5 s, rhetorical question about 1.6 s. Never above the researched upper bound. If the picture needs more time, it runs under the narration, or a short line is added that explains meaning (never narrates the picture). New wording is A/B tested as video and Hadi picks after watching. Any transcript change goes to Hadi as exact wording before voice generation.
- **Missing animation:** when narration names something, the picture acknowledges it. Add only what is necessary and reuse existing motions.
- **The LANGUAGE MODELS sign** appears at the back of the workshop in Unit 1 and never disappears in any later workshop unit.

### Music and sound
- Within a unit, the music is **one continuous, unedited run**: never cut, looped, duplicated, stretched or crossfaded, and nothing is synced to it. Only volume may change.
- Joins between units are seamless, ideally with the next unit continuing where the last one stopped.
- Pause edits move the voice only.
- Effects (the shutter) are separate sounds, never baked into the music.
- No film-long track exists yet. The whole-film music will be replaced after all 14 units.

### Draft and render policy (Hadi, Dec 25 15:28–15:29; every 3rd frame 16:31; size and samples from the 17:09 benchmark under his 16:46 "smaller, grainy is fine". Supersedes the earlier odd/even two-pass previews)
- Until a unit is locked, every render is a **fast draft**, made per chunk (several beats, about 15–30 s):
  - every 3rd frame (10 fps), each held 3× to 30 fps;
  - 40% size (512×288);
  - Cycles samples 1;
  - same look as the final.
- A fix re-draws only its chunk.
- **Chunks apply to building too** (21:03): the first chunk builds and drafts as soon as its own inputs are reviewed. Later gaps never hold it.
- **Final-quality renders are for locked units only**, queued until all video work is done. A faster machine for the final queue needs Hadi's explicit yes; not decided.
- Draft frames are never reused in the final. Lines and labels are judged on a full-resolution still per chunk.

### Delivery
- Every unit is sent **with the joined film from Unit 1 up to that unit**.
- Hadi locks only **after watching**. Never ask him to lock or freeze something he hasn't seen.
- **No first drafts (16:48):** "don't give me anything that is produced the first time." Everything is reviewed and iterated before it reaches him.
- Right first time beats fast (18:02). Longer is fine if it isn't wasteful.

### How to ask Hadi a question
- Give full context in the question itself:
  - which unit;
  - the exact timestamp and the words spoken;
  - what is on screen now;
  - what each option would look like;
  - your recommendation and why.
- No shorthand.
- No rhetorical questions. If his request already covers an action (for example, unlocking a unit he asked you to fix), just do it.
- Ask only a real blocking question, written in full.
- Label every estimate as an estimate. No time estimates as a plan (Dec 24 21:52): every fix runs as fast as possible, now.
- When a fix is objectively right and inside a unit, build the fixed version, so Hadi wakes to a video rather than a question.

---

## 5. Production method

| Piece | How it works |
|---|---|
| **Typed workers** | Research, review, build, publish and ops. Each type has a skill document that collects Hadi's standards. Every brief names the skills to read first; if no skill fits, one is written before launch. Lessons are added the same hour. |
| **Job register** | `jobs.json` holds Hadi's asks (H-numbers) and atomic jobs: one type and one output each, with an estimate, dependencies, status and skills. An ask without a live job is "work debt". |
| **Two lanes** (Dec 25 14:51) | 3 video jobs and 2 system jobs run at once. Neither lane is ever cut to feed the other. A system job must trace to a problem the film or a review revealed; one that shows no gain is replaced by a better-aimed one. |
| **WIP caps** (Dec 25 03:51) | At most 6 jobs in progress and at most 3 awaiting review (reviews go before new builds). Blender-waiting jobs are shown separately. One Blender session at a time. |
| **Constraint** | The one constraint is the Blender slot (and Hadi's watching time). Keep it busy. Worker and job counts are inventory, not progress. |
| **Atomic fix** (Dec 25 01:55) | Spec edit under 5 min → automatic regenerate → every-frame compare against the footage actually reused → re-draw only what changed. |
| **2× rule** (Dec 23) | No job runs past twice its estimate. Stop it, keep its outputs, measure the real cause, fix that cause, then re-estimate. A bigger estimate is never the fix on its own. |
| **Five structural changes** (Dec 25 18:32) | See the list below the table. |
| **21:19 changes** | **Blender never waits on code tests.** Film checks run on the built picture, travel beside the draft, and refuse only delivery of a failed chunk. **Pipeline freeze inside a unit:** no new check, gate or register rule goes in front of the film while a unit is in focus. On-screen fixes and skill updates are never frozen. New gates land between units. |
| **Visible role reports** (19:03–19:31) | Each scheduled role reports every run with a prefix: DASHBOARD (every 20 min while working), CLERK (asks and promises, every 15 min), REVIEWER (process review, every 2 h), WRANGLER (Blender/render watcher, every 5 min), AUDITOR (standards drift, every 20 min), DAILY REVIEW (about 9:30 PM). "Nothing found" is reported too. Ravi replies to each with: verified, cause, action, monitor health, trend. |
| **Dashboard** | One phone-screen image plus a PDF of the last 10. Required actions are binding orders ("DO NOW: who, what. Done when …"), never should/could. Its structure changes only when Hadi asks. |
| **Daily sync** | About 9:30 PM each night, to the private Muse repos (section 8). |

**Five structural changes (Dec 25 18:32)**
1. Only film checks (what a viewer would see) may block Blender, renders or drafts.
2. CI runs on a frozen snapshot of the code.
3. Remove bad states structurally instead of detecting spellings.
4. After two rejected rounds, redesign the job; never a third patch round.
5. Every builder brief lists the coverage taken from the consuming code, plus the reviewer's known-bad probes.

**Also:**
- Pre-render method audit, chunk by chunk: every item and animation listed with how it's built, and checked against professional practice.
- Improve by subtracting first: removing a cause or a step beats adding a check. Nothing new goes in front of Blender.

---

## 6. Honest lessons

**The numbers** (reviewed "right way" at 22:17 Dec 25; source `unit3-build/U1-VS-U3-TIMELINE.md`)

| | Unit 1 | Unit 2 | Unit 3 |
|---|---|---|---|
| Focus → render start | **99 min** | **683.5 min** | none yet (340 min at 22:11) |
| First thing Hadi could watch | 89 min | 858 min | nothing yet |
| Process share (jobs / worker-min), like-for-like rule | 9% / 10% | 40–42% / 37–38% | **43–46% / 38–39%** |
| Blender busy | most of the window (estimate) | — | about 15% (estimate) |

- On the like-for-like rules, Unit 3 spent **about 4–5 times Unit 1's share on process work**.
- An earlier "59% / 48%" figure was **never measured and has been withdrawn**.
- About 611 worker-minutes went into steps that never changed a frame (verified to 21:12).
- Blender sat blocked by a code gate for 122 min (16:31–18:33).

**Why it went wrong**
1. **Unit 3's content was new to the builder** (arrows, leaders, grid, boats map), and the gaps were found one link at a time instead of by walking back from the first chunk. The build was all-or-nothing, so the first 28 seconds waited on the whole unit.
2. **Checks and gates grew between units and sat in front of the film.** Each failure added a detector instead of removing its cause, and the detectors were code that could itself be wrong.
3. **Rework.** Many builds came back "shortcut" on first review. One shared CPU lock on 1.5 CPUs. Three VM replacements killed running jobs.

**Ravi's recurring failure modes** (named so you don't repeat them)
- Making the latest signal go quiet (a complaint, a red check, a dashboard order) instead of getting film to Hadi.
- Flip-flopping the agreed method after a complaint. The method changes only with Hadi's explicit yes.
- Turning one correction into a blanket rule.
- Building checks on top of checks.
- Giving Hadi numbers before they were reviewed.
- Treating worker counts or a clean panel as output.
- Shortcut construction tuned to one camera.
- Asking Hadi to lock things he hasn't seen.
- Approval-card floods. Drive moves each raise a card, so never plan moves.

**What changed:** the 18:32 and 21:19 rules above, chunk-scoped building, every check finding written into the builder's skill, and a skills audit (all 990 skill items judged; reviewed right way at 22:13).

---

## 7. Open work and decisions waiting on Hadi

| Item | Status |
|---|---|
| Unit 3 C1 draft + Units 1–2 joined with C1 | Tonight, once it passes. Ravi's **estimate** is about 12:30 AM; not a promise. |
| Unit 3 Q4: houseboat and speedboat arrowheads (~1:48) | **Hadi's call:** keep the even 0.612 shrink, or make the heads thinner (Ravi recommends A, even shrink). The spec leaves it TODO, so the map-arrow layer (first map arrow at frame 1376) refuses to build until he picks. C1 doesn't need it. |
| Unit 3 other taste questions (after he watches) | Q1, 0:48–0:55: the long still after the first three arrows (Ravi recommends B, one pulse). Q2, ~1:23: how the seven new boat words arrive, growing at the arrow tips or flying from the dictionary (recommends B, fly). Q3, ~1:39: where the photo sits (recommends A, tray rim). Q5, last 8 s: the end still (recommends A, keep). Source: `unit3-build/TASTE-QUESTIONS.md`. |
| Units 4–6 | Rebuild one at a time after Unit 3, the same way. Decided Dec 24: Unit 6 grid local; Unit 5's fourth direction at equal angles. |
| Unit 5 added line A/B/C | Hadi picks after watching. A: "That way, every arrow carries the long part they all have in common." B: "Seen from there, what they share is so large it hides how they differ." C: "That shows how much they share, but it buries what sets them apart." C blurred in every take. |
| Daily/performance pictures | Fix them to read the job register, **between units** (Hadi, 22:14). |
| Cut 17 (full film publish) | Waits on locks of Units 1–6. |
| Speed test | Before Unit 7: small changes to Units 1–6, each done in under 5 min (render time reported separately). |
| Unit 7 | Starts only after Units 1–6 are locked, the speed test passes, and Hadi gives the go. |
| Narration for Units 7–14 | 118 spoken beats need fresh Hadi-clone takes. Plan: about 29 combined requests × 3 takes ≈ **$2.18**; Unit 7 first ≈ $0.30. fal balance was $10.86 on Dec 24. Waits on Hadi's go. Rules: reuse before spending, combine lines into one request, forced alignment, split per beat, locked words only. |
| Faster machine | Needs Hadi's explicit yes; not decided. No spending without it. |

---

## 8. Where everything lives

**Hadi, 22:18 Dec 25:** "Everything should be in the dedicated Git repos and Google Drive." **22:20:** "Push it into Hadush context repo not Ravi", so this snapshot is the one exception to "the video repo holds only the video".

### Start here (snapshot of everything, Dec 25 night)
- **Git:** `hadi-nayebi/hadosh-production-contexts`, branch **`snapshot/section-zero-2026-12-25`**. All of Ravi's text work: ops register, skills, kit code, unit specs, docs. This handoff is at `handoff/chatgpt-handoff-2026-12-25.md`.
- **Drive:** folder **"Section Zero • Snapshot 2026-12-25"** in the root. Heavy files (blends, audio, MP4s) plus this handoff as PDF and Google Doc.

### Git (GitHub user `hadi-nayebi`)
| Repo / branch | What's there |
|---|---|
| `hadosh-production-contexts` · `snapshot/section-zero-2026-12-25` | **The snapshot above.** |
| `hadosh-production-contexts` (the film) | ChatGPT's work is on `codex/*` branches (PRs #75–78). Ravi's: PR #79 Cut 14 (`ravi/direction-cut-14`), PR #80 Cut 15, **PR #81 Cut 16** (`ravi/direction-cut-16`, latest full cut), **PR #82 Unit 1 GEN locked** (`ravi/direction-unit01-gen`). All are drafts. |
| `muse-goals` · `ravi2/section-zero-ops`, `muse-backup` · `ravi2/self`, `muse-harness` · `ravi2/harness` | Private Muse repos: Ravi's nightly process backups (ops data, persona and skills, kit and connector docs). |

Rules: `push-files` takes text only, so blends, audio and MP4s go to Drive with their SHA-256 listed in the repo. Never force-push. In the private Muse repos, never touch the previous Ravi's `ravi/*` branches.

### Google Drive (root "Workshop Outline — After 3.2 Quadrillion Tokens", ID `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`)
| Folder | ID |
|---|---|
| **Section Zero • Snapshot 2026-12-25** (heavy files + this handoff) | `1jnWkRaFjC95gzxEnyS67SC2X2kf5-5mP` |
| Direction • Unit 01 GEN • Locked | `1h6CPYeIhSQZcoKMY9kEMUuVF_gxUQodG` |
| Direction • Cut 16 • Units 01–06 • Production | `1i95Wrab1tmaFsOjLFsf3p3Pi-RuJ1GtJ` |
| Direction • Cut 14 • Units 01–06 • Production | `1fcBzaYLXp-6VBtepvuVS5N7juzOQc8ib` |

Drive rules: create everything inside the root, in the right folder from the start. **No moves**: each move needs Hadi's approval card. The 453 old items loose in the root stay unless Hadi moves them himself.

### Key files (paths on Ravi's machine; text copies in the snapshot branch)
| File | What |
|---|---|
| `custom-skills/section_zero_standards/SKILL.md` | All of Hadi's film standards, in one place |
| `custom-skills/section_zero_unit_upgrade/SKILL.md` | How a unit is rebuilt, checked and delivered |
| `custom-skills/section_zero_narration_fal/SKILL.md` | Narration rules and costs |
| `custom-skills/worker_*/SKILL.md` | Rules for each worker type (build, review, ops, research, publish) |
| `goals/section-zero-blender-film/hidden_files/ops/jobs.json` | Job register (asks H69–H181; earlier asks are in the old asks ledger; about 1,030 jobs) |
| `projects/section-zero-blender/unit3-build/U1-VS-U3-TIMELINE.md` | The reviewed Unit 1 vs Unit 3 comparison |
| `projects/section-zero-blender/unit3-build/C1-INPUTS.md` | What Unit 3 chunk C1 needs |
| `projects/section-zero-blender/narration-find/BATCH-PIPELINE.md` | fal narration plan |
| `arrows-and-gaps/PACKAGE.md`, `DECISIONS-HADI.md` | The 43-decision lock package (Dec 23) |

---

**How to help Hadi best:** give evidence he can check, not reassurance. Name the one thing that gets watchable film to him sooner. Keep his rules as stated (principle plus reason). Keep it short.
