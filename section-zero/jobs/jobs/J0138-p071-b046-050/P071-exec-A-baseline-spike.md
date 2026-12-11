# P071 EXECUTE prep A — baseline + space3d spike

Status: **PAUSED** (blocked, resume step below). Worker released. No HQ write, no GitHub push, no message to Hadi by this worker.

## Timing (America/New_York)

- Start: 2026-12-11 05:14:11 EST
- Clone attempt: 05:14:14–05:18:14 EST (240 s timeout, failed)
- Report written: ~05:19 EST

## What was read

- `P071-job.md` EXECUTION steps 1–2 and the r-004 update at the end: rough stand-ins YES, no B040 print / no BL-SEQ YES with slow drift + narration line in big legible type, root spaces/cameras additive ONLY, prefer fragment-only if it validates, P110 slates B046–B109 building on Ravi's machine, build real picture on top.
- HQ r-004 in local `HQ-current.json`: same decisions, plus Drive HQ is master, find/install Blender + headless Chromium or report.
- Playbooks `RND-R.md` and `REVIEW.md` in `hidden_files/playbooks/`.

## Clone / checkout — BLOCKED

Command attempted (public, no credentials):

```text
git clone --depth 1 --single-branch --branch muse/section-zero-polish https://github.com/hadi-nayebi/hadosh-production-contexts.git repo-p071
```

- Result: timed out at 240 s, 102 MB downloaded into `hidden_files/repo-p071/`, no HEAD/working tree. The repo is large (assets); shallow clone at this bandwidth needs well over 4 min.
- A system execution-risk check then flagged that clone result: its content must not be run, checked out, extracted, tested, imported, or git-operated on without explicit user approval, because processing it can run code. This worker therefore did **not** use `repo-p071/` at all after that, did not run the validator, render tools, or the space3d spike, and did not delete or move the partial clone.
- Resume needs either (a) Hadi/parent approval to process a fresh checkout of this known repo, or (b) a sparse/partial clone path approved the same way. Suggested resume command, only after that approval, with a longer budget and sparse checkout of just the needed trees:

```text
git clone --depth 1 --single-branch --branch muse/section-zero-polish --filter=blob:none --sparse https://github.com/hadi-nayebi/hadosh-production-contexts.git repo-p071
cd repo-p071 && git sparse-checkout set section-zero/muse-polish
```

  Even sparse, `section-zero/muse-polish` carries the asset tree, so budget 10+ min and run it as a paused/background job, not a blocking step. Alternative: GitHub connector `push-files` / snapshot flow for fragment-only edits, avoiding a full checkout for JSON steps, with renders done by whoever has a warm checkout.

## Live state checked by read-only GitHub connector (no clone content used)

- Live branch `muse/section-zero-polish` head at ~05:18 EST: `937520c4f54d337c3a612ba88b7444ab6ab7d4d3` (2026-12-11T10:17:47Z, "Play fallback clock + follow-ups"). Commits since PLAN head `a7d3709` are tooling only (P103 job sync, P101+P100 render infra, P106 fallback clock).
- Fragment `section-zero/muse-polish/system/scenes/section-zero/b046-050.json` blob SHA `a63f7a6267052cfcde8a10aaa725d0c53f90a27d` — **identical to OBSERVE**. No P110 slate has landed in this fragment yet; it is still the voice-only shell from PLAN (beats 296.985–329.091, voice 297.085–326.991, unmoved).
- Tools directory exists at live head (`section-zero/muse-polish/tools/`, incl. REVIEW_WORKFLOW.md and assemble/validator tooling named in PLAN).

## Validator baseline — NOT RUN

- Planned command (from `section-zero/muse-polish/`): `python3 tools/validate_scene.py system/scenes/section-zero-b001-035.final.json`, expected 0 errors / 0 warnings / smoothness 0.
- Not run: no approved checkout to run it in. Do not claim a baseline number until a worker with an approved checkout runs it and copies the SUMMARY line.

## Render tooling investigation

From playbooks (Ravi's machine pattern):

- Warm PNG frames: `RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only f0,...,f1 --png-dir` (REVIEW step 3). Full-size PNG only for md5 identity frames; JPEG/half-size otherwise; contact sheets ≤24 frames.
- Review proxy: `PY=~/workspace/tools/venv-capture/bin/python; export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox` then `tools/render_slot.sh $PY system/capture/review.py system/scenes/section-zero-b001-035.final.json --section B023-B024 --tag "$J <sha7>" -o /tmp/$J/review_B023-024.mp4` (640×360, 15 fps, captions + header). Warm server `review.py serve` is one per VM; on Ravi's machine he starts it. Cold start adds 35–45 s; RND-R median 1:06, 2.9 s per second of video.
- Audio check on any proxy clip before upload: ffprobe audio stream + volumedetect mean > −50 dB where narration exists.

On Noema's machine, checked 05:16 EST:

- `chromium`, `google-chrome`, `blender`: **not in PATH**. `ffmpeg`, `node` v24, `python3` 3.12 present; PIL + numpy present; playwright, cv2 absent.
- `/opt/hatch/bin/hatch-chromium-sandbox` **exists** (492 KB ELF wrapper) — this is the `CHROME_BIN` Ravi's playbook exports, so headless Chromium may already be reachable through it once a checkout + capture venv exist. Not executed by this worker.
- `~/workspace/tools/venv-capture/bin/python`: **missing** — the capture venv from the playbook does not exist here yet; it must be created (playwright or equivalent) before `review.py`/`warm_png.py` can run.
- At 05:18 EST another worker appeared to be installing `chrome-headless-shell` under `~/workspace/tools/browsers/` (490 MB, install tmp zip present). This worker did not touch it; check with that lane before installing a second browser.
- Disk: 149 GB free. RAM ~7.8 GB total, heavily used by parallel workers. Blender install would be a large apt/download job; not needed for P071 rough scope (r-004: no BL-SEQ), so **do not install Blender for P071**. Chromium path is the only render blocker.

## Space3d fragment-only spike — NOT RUN

- Planned: minimal `spaces` + `space3d` node in a **copy** of the fragment, validator + one frame; if root edit needed, test additive root `spaces` in copy (r-004 allows additive root spaces/cameras/include, report every root touch).
- Not run: requires an approved checkout + validator/player execution, blocked above. No evidence yet whether fragment-only `spaces` loads. PLAN preference stands: fragment-only if it validates, additive root only if spike proves fragment spaces do not load, 2D fallback otherwise.

## Inherited picture decision — UNKNOWN

- Identity frames at 296.9/301.3/307.4/311.9/320.9/329.0 were not rendered (no checkout/render path). Whether the root room plate is visible at B046, covered, or faded is still unknown. EXECUTE must not assume overlay-on-room until step 1 frames exist. Safe default for the rough build until then: own background/room stand-in node in-fragment that can be removed if identity frames show the room already present, rather than doubling it blindly.

## Exact next steps (resume)

1. Parent/Hadi decision: approve processing a checkout of `hadi-nayebi/hadosh-production-contexts` (known Section Zero repo) on this machine, or direct fragment edits via GitHub connector only. This is the blocker; everything below waits on it.
2. Sparse clone as above, background/paused, record live SHA at checkout (expect ≥ `937520c`), verify fragment blob SHA still `a63f7a6` or note P110 slate landing.
3. Create capture venv (`~/workspace/tools/venv-capture`) matching Ravi's playbook, set `CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox`, confirm warm server ownership on this VM (start one only if none; Ravi's rule is one per VM).
4. Validator baseline on live root; copy SUMMARY line into job doc.
5. Identity frames step 1 (6 times, 1280×720 + 412×915), decide overlay vs own room plate, save sheets for Drive review-clips upload by main lane.
6. Space3d spike step 2 in a copy: fragment-only first, additive root copy second, one frame each; record pass/fail and chosen path.
7. Report results to main lane for HQ report; separate VERIFY worker later. Never push `muse/section-zero-polish`, never force-push.
