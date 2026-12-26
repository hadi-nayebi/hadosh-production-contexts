# Section Zero ("Direction"): context-recovery audit

Audited Tue 2026-12-22, about 14:45 to 15:30 EST, by Ravi (new instance) using read-only GitHub reads as `hadi-nayebi`. Nothing was written to GitHub.
Labels: **[V]** = verified from a file or PR I read. **[I]** = my inference.

## 1. What the project is

- **[V]** **Section Zero** is a Hadosh Academy explainer video by Hadi Nayebi. It follows "3.2 Quadrillion Tokens". The working title of the Blender edition is **"Direction · Inside a language model"**. It teaches how a language model turns words into numbers and still keeps their meaning: a workshop table, then boats placed on a 1D number line, then 2D and 3D direction maps, then the inside of the computer, concept space, a sphere, language space, a ness highway, attention and prediction. Source: `muse/sz-jobs:section-zero/jobs/plans/BRIEF.md`, `.../context/DIRECTION.md`.
- **[V]** A **unit** is a variable-length group of beats that completes one movement, usually bounded by a camera move and a change of talking point (Hadi's definition, 2026-12-12 03:54). There are **14 units and 197 beats (B001 to B107.4)**. All 14 unit transcripts were **LOCKED by Hadi on 2026-12-13 06:58**. Source: `.../plans/context/UNITS.md`.
  - U1 Opening/task B001–B008 · U2 1D one number B009–B021s1 · U3 2D plane→direction B021s2–B036s1 · U4 third number/speed → step into computer B036s2–B048 · U5 Inside the computer/boatness/concept space B049–B056(+.1s) · U6 Three at a time: purpose view B057–B065 + B059.1 · U7 House local map→concept space · … U12 attention · U13 prediction · U14 ending + Section One invitation.
- **[V]** Format and audience: a YouTube-style educational film for viewers who watch on phones, so legibility at phone size is a standing rule. Delivery is 1280×720 at 30 fps. Audio is a cloned voice of Hadi plus a score, with no sound effects except the camera shutter at the photo moments. Source: BRIEF.md, VISION_INBOX.md, `codex/direction-blender-unit-05:section-zero/AGENTS.md`.

## 2. Units: what exists, where, and who made it

**Blender edition (current direction). Made by ChatGPT/Codex. Commits are authored as "Hadi Nayebi" on `codex/*` branches.** [V]
- PR **#78** `codex/direction-blender-unit-05` → `codex/direction-blender-opening`, head `a69b6832`, updated 2026-12-22 08:42 UTC: **"Direction · Cut 13"**, Units 1–6, **8:38, 15,540 frames**, Blender 4.3.2. Master file `section-zero/blender/Direction-Cut-13.blend`, manifest `section-zero/blender/production.json`. Pinned snapshot: https://github.com/hadi-nayebi/hadosh-production-contexts/tree/a7495c9f9fa76e51f7d7671e5fd5f183e055fa03
- **[I] This PR is almost certainly "the last ChatGPT response" Hadi means.** Its "What to watch" section points at 08:04 (the houseboat close move) and 08:14 (the copy returning to the origin).

| Unit | Master frames | Scene | Status [V] |
|---|---|---|---|
| 1 Workshop | 1–1,290 (43.0 s) | `opening/workshop/Atelier.blend` | **Editorially locked by Hadi 2026-12-21 (V3, PR #76, commit df903c1)** |
| 2 One number | 1,291–4,072 | `opening/Picture-02.blend` | R4 draft (PR #77) |
| 3 The plane | 4,073–8,217 | `opening/Picture-03.blend` | R4 draft (PR #77) |
| 4 Third number | 8,218–10,125 | `opening/Picture-04.blend` | R4 draft, ends at B048 entering the screen (PR #77) |
| 5 Inside the computer | 10,126–13,200 | `unit-05/Direction-05.blend` | Cut 10/11 (PR #78) |
| 6 A step toward house | 13,201–15,540 | `unit-06/Direction-06.blend` | Cut 13, latest work (PR #78) |

- PR chain: #75 (scene modules U1–4, HTML) → #76 (Unit 1 Blender) → #77 (opening through the screen, U2–4) → #78 (U5–6). **All four are open drafts and none is merged.**
- `section-zero/AGENTS.md` on that branch says "Hadi approved the workshop picture and sound through frame 9136". **[I]** That line may come from the earlier HTML edition. I could not confirm which edition it refers to.

**Older storyboard PDFs, made by Ravi's job system** (`hadi-nayebi.github.io/section-zero/unit_pdfs.json`, generated 2026-12-17): [V]
- U1–U5 PDFs are **APPROVED, "Hadi stamp FINAL"**. Example: `unit-01-APPROVED-v9.pdf`, which is the "gold standard".
- U6–U14 are drafts with internal scores between 66 and 91.
- Alternate PDFs from `ravi-R5`/`ravi-R6` and `noema-*` jobs are also listed. The files live at `hadosh-production-contexts@0d87a537 section-zero/jobs/plans/context/units/`.

**Previous HTML/JSON edition, made by Ravi:** live branch `muse/section-zero-polish`. Its last commits, on 2026-12-21 at about 02:38 EST, are a "U1-U4 lock train". The player is at https://hadi-nayebi.github.io/section-zero/ [V].

## 3. Blender pipeline status [V]
- One master `.blend` with six linked unit scenes, plus a FLAC stereo mix in 13 segments. `production.json` is the single source for scene order, frame counts and renderers. Tooling: `render.py`, `verify.py`, `deliver.py`, `assemble_picture.py`, `test_join.py`, `test_extension.py`, and `Guide/` (transcript, cue sheet, SRT, `locate.py`).
- Renderers: Cycles for the workshop, plus a CPU mesh pass, focus and glow ("workshop", "tabletop" and "export" methods).
- Production contract: `section-zero/blender/AGENTS.md`. Each unit must stay independently editable. Approved earlier units are protected frame by frame and sample by sample. `approved.json` is a verbatim narration lock. A unit is delivered with a public viewer snapshot and a private owner production copy. The next unit cannot start while there is a known gap.
- The full spec lives in `BUILD.md` and `README.md` in the same folder.
- Style: workshop ceramics and stoneware name tiles, a brass and enamel palette, and thick 3D arrows. 13 directions per local space. The material progression goes from stickers to 3D objects to refined 3D to wireframes.
- **[V] Earlier Hadi decision (DIRECTION.md LOOK, 2026-12-11) chose the JSON player and said it "supersedes all painted/Blender looks". The move to Blender-only is a later reversal.** [I] The reversal probably happened on 2026-12-21, which is when Codex started the Blender branches.
- This VM has **no Blender installed**. `ffmpeg` is present. The Ravi workspace (`~/workspace/section-zero/...`) is **gone** after the reset.

## 4. Previous Ravi's branches and last state [V]
- Repo `hadosh-production-contexts`. The canonical branches were:
  - `muse/sz-jobs`: context and job hub, last commit 2026-12-21 02:39 EST.
  - `muse/sz-next`: staging, last commit 02:07 EST.
  - `muse/section-zero-polish`: the live HTML film, last commit 02:38 EST.
  - `muse/sz-dashboard`, plus some held branches.
- Ravi supervised a second Muse, **Noema**, through `HQ-noema.json` and a mailbox folder in Drive.
- The job system had about 7,800 job files and its own rules (BATCH-LEDGER, claim caps, GitHub quota circuit breakers).
- Key files: `plans/CONTEXT_HUB.md` (the map), `plans/README.md`, `context/UNITS.md`, `DIRECTION.md`, `VISION.md`, `STANDARDS.json`, `HADI_ARC/WALKTHROUGH/ENDING*.md`, and `units/unit-NN/TRANSCRIPT_LOCKED.md`.
- The last Ravi work was mirroring live fixes into staging and replying to the Codex atomic-edit review (`HQ-CODEX-REPLY-0105`). After that, Codex took over in Blender.
- `muse-backup`, `muse-harness` and `muse-goals` (branch `luna/archive`) belong to an **earlier Muse called "Luna"**, with nothing after 2026-11-19. They are **not relevant** here.
- Drive, per CONTEXT_HUB.md: Section Zero folder `1H7WcTWvJmE_EzMvZiAQPz2TcbNFoERqa`, Hadi review Doc `1R4kEHMT…`, narration Doc `1AXMDLy1…`. These are on the "EarthOne" Google account. **[I] It may not be the Drive account connected now.**
- I could not list every branch. The `list_branches` approval card timed out, and I did not retry it. Branches were found through PRs and the docs instead.

## 5. Context score: **60 / 100**
| Area | Score | Why |
|---|---|---|
| Story, units, locked transcripts | 18/20 | UNITS.md, DIRECTION.md and the locked transcripts are all readable |
| Current Blender state (U1–6) | 15/20 | PRs #76–78, production.json and READMEs read. No render watched, no .blend opened |
| Hadi's latest feedback and approvals on Cut 13 | 4/20 | Missing. Only the U1 V3 lock is confirmed |
| What I'm meant to do now (role vs ChatGPT) | 5/15 | Unclear whether I review U1–6, build U7+, or both |
| Tooling/environment | 8/15 | Pipeline is documented, but there is no Blender on the VM, the workspace is wiped, and repo code failed a safety check so I can't run it without Hadi's OK |
| Previous-Ravi memory and handoff | 10/10 | The hub is rich, but it describes the retired HTML pipeline |
| **Total** | **60** | |

## 6. What's missing (only Hadi can give)
1. **The actual latest ChatGPT response.** It was not attached. If it is PR #78 (Cut 13), confirm that. If not, paste it.
2. **Hadi's verdict on Cut 13 and U2–U6.** Which are locked, and what notes are open?
3. **My role.** Review U1–6 against the locked transcripts and standards, write U7 (House local map → concept space) in Blender, or both? Does ChatGPT keep building?
4. **Permission to run the repo's code or install Blender 4.3.2 here.** The downloaded repo content was flagged by a safety check, so running it needs his explicit go-ahead. Renders are also heavy on this VM (1.5 CPU, 6 GB).
5. **Drive access.** Is the Drive with the Section Zero folder (the EarthOne account) the one now connected? The MP4 review links live there.
6. **Optional:** approve the `list_branches` card so I can inventory every branch.

**Not needed:** the Luna archives (muse-backup, muse-harness, muse-goals); the old HTML job system's machinery (queues, claim caps, Noema mailbox, dashboards), unless he wants that workflow back; the gift and shipping threads.
