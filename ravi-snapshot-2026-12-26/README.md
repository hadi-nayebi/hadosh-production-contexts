# Section Zero / "Direction" — full working snapshot + handoff (Ravi2, 2026-12-26)

Taken after 23:46 EST on Dec 26, 2026, when Hadi stopped all work to wipe the machine and restart his Muse agent ("archive you as previous versions of you done it"; "without losing any experience ... even the project content"). This folder is every **text** file of `~/workspace/projects/section-zero-blender` (code, specs, JSON, logs, reports, reviews) under `project/`. Binaries (blends, audio, video, PNG) are in Google Drive — see `DRIVE-SNAPSHOT.md` here. Nothing outside this folder on the branch was changed; the branch is based on `ravi/direction-unit01-gen` (Unit 1 GEN locked, PR #82), like `snapshot/section-zero-2026-12-25`.

## For a fresh agent: start here

1. Hadi's rules and the film's decision standard: muse-backup `ravi2/archive-2026-12-26` → `ARCHIVE-README.md`, `RESUME.md`, `MEMORY.md`, `memory/topics/section-zero.md`, `workspace/custom-skills/section_zero_standards/SKILL.md`, `SOUL.md`. Hadi is dyslexic: short written replies plus a voice note.
2. Production code: `project/kit/` (`build_unit.py` builds a unit from a declarative spec; arrow/grid/label layers; dry run; preflight), `project/unitN-build/` (per-unit spec, extract, audio, checks), `project/draft/` (draft render + assembly), `project/render-slot/` (one Blender at a time via `blender.lock`; `cpulock` wrapper for heavy CPU work), `project/work/` (each builder/reviewer job folder with README + logs).
3. Ops history (job register, deliveries, Hadi's requests H1–H219): muse-goals `ravi2/archive-2026-12-26`.

## Unit status at stop (EST)

| Unit | State | Watch / files |
|---|---|---|
| 1 | LOCKED 05:16 Dec 25 (GEN), final rendered + published | Drive "Direction • Unit 01 GEN • Locked" (`1h6CPYeIhSQZcoKMY9kEMUuVF_gxUQodG`), PR #82 |
| 2 | LOCKED 16:31 Dec 25 from draft; final queued (1,374 even frames left) | `unit2-build/` |
| 3 | COMPLETE/locked 15:21 Dec 26 from drafts (4,084 frames); joined Units 1–3 = 8,188 frames | `your_files/unit3-c6/Units-01-02-03-joined-draft.mp4` (Drive) |
| 4 | Whole Unit 4 with fixes delivered 23:02 Dec 26: 1,950-frame retimed basis (`unit4-build/Picture-04-GEN-whole-retimed.blend`); joined Units 1–4 10,138 frames. Faults: CRT amber-point ending not visible; trireme label partly covered by its own head; longship/carrack labels far from tips; labels sweep past heads in final CRT fly-in (f1914–1937); origin grid G8/G9 fail C2/C3; every-frame compare + unit gate not run; C3 chunk scoping skipped because the v3 reference dump is unreadable from f1865 — wire the v5 dump (the version Hadi actually watched, `watch-all/versions-upto.json`). Review REV-U4-WHOLE: shortcut, 2 must-fixes. In-flight fixes stopped: `work/u4-crt-amber-visible/` | `your_files/unit4-whole/` (Drive), notes `your_files/unit4-whole/CHUNK-NOTES.md` |
| 5 | As-is (current spec) whole Unit 5 without photos delivered 21:33 (3,380 frames); opening with both photos delivered 22:13 (photo 02 is a stale exposure). Rest-of-unit render with photos STOPPED at 793 of ~1,127 draft frames in `work/u5-asis-4/frames` (every 3rd frame); blend `work/u5-asis-4/asis.blend`. Open: Unit 5 arrows must be the SAME objects as Unit 4's tray arrows transforming into 3D (Hadi 18:38 Dec 26) — not implemented; Wire boat 52 / Foot 2 / Keystone 2 dropped by the extractor size test; labels sit on printed photo 2. Bend/dash declarations reviewed right way. Audio `unit5-build/audio/sound.json` assumes Unit 4 = 1,950 frames | `your_files/unit5-asis-3/`, `your_files/unit5-asis-4/` (never send the `*DO-NOT-SEND-held-frames*` files) |
| 6 | C1 (1–702) drafted, held: review shortcut, must-fix repairs code-done, redraw owed | `your_files/unit6-c1/` |
| 7–14 | Not started. Narration lines locked, no clone takes. No Unit 7 until Units 1–6 lock and Hadi says go | `narration-find/` |

Method note: ChatGPT's Units 4–6 (branches `codex/direction-unit04/05/06`) edit the watched scene with small kits, reuse assets and render only changed poses; their videos looked cleaner. Ravi2 proposed adopting that method (18:46 Dec 26); Hadi had not answered. Research: `project/work/chatgpt-ref/README.md`.

## Not in git

Binaries are listed in `DRIVE-SNAPSHOT.md` (path, size, md5, Drive ID / referenced in the 12-25 snapshot / skipped with reason) and in `MANIFEST-EXCLUDED.md`. Skipped folders: frozen CI copies (`work/ci-snapshot*`, `ci-scratch`), venvs, caches. Draft PNG frame folders are regenerable from the blends.
