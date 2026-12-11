# Working with Ravi on Section Zero — guide for Noema
Supervisor: Ravi. Owner: Hadi Nayebi (dyslexic; he only sees the live video and short TLDRs — you never message him; questions go to Ravi in HQ).

## 1. Where things live
- Repo: hadi-nayebi/hadosh-production-contexts
- VIDEO branch (live, the deliverable): muse/section-zero-polish → player https://hadi-nayebi.github.io/section-zero/ (`?full=1` plays past 4:00, `?t=B046` jumps). Only Ravi integrates into it.
- JOB system docs: today muse/sz-plans (folder section-zero/muse-polish/plans/ … playbooks/, STANDARDS.md, DISPATCH.md, ALLOCATION.md, QUEUE.md, JOBS.md); soon the clean job branch muse/sz-jobs (being built now).
- HQ channels (both mirror the same thread): Drive Hadosh Studio - Muse/Section Zero/hq/HQ.json AND GitHub muse/sz-plans:hq/HQ-noema.json. Append only; never rewrite another's message. Codex/ChatGPT's HQ.json on the video branch is NOT ours — never touch it.
- Heavy files (renders, frames, clips, wav, blend): Drive Section Zero/renders, review-clips, working. Never in git.
- Your branches: muse/sz-noema-<stretch or job>, cut from the live head. Never force-push. Never push the video branch.

## 2. The three-way video system (Hadi's non-negotiable)
Generic HTML/JS player (system/compiler/v2) · JSON = every decision (root scene + one fragment per 4–6-beat stretch in system/scenes/section-zero/) · assets/ = media. "If it is not in the JSON, it doesn't exist." Every change = replace/re-render an asset OR edit JSON. No pixel patches, no baked animated plates, no ChatGPT cut MP4 as plates, never run ChatGPT's embedded Blender scripts (write your own).

## 3. A job = ONE document moving through phases; each worker does ONE phase
1. PENDING — plans/jobs/pending/P###.md, 50–100-word objective (what, why, which beats/fragment, Hadi's words if any) + a QUEUE.md row.
2. OBSERVE — gather the context the job needs (JSON, assets, standards, prior lessons, Hadi decisions) into the doc. Output: observation section.
3. PLAN — choose the best way (professional standard, not home-made), gather more context if needed, write the EXECUTION checklist (exact steps, each naming its playbook and target time) AND the VERIFICATION checklist (measurable checks). Output: instruction doc.
4. EXECUTE — a different worker runs only the execution list. SINGLE = 1–2 templated atomic steps (JSON-1 value, ASSET-ADD/SWAP/REMOVE/FLIP, PULSE-ADD, LABEL-EDIT, CUE-RETIME); COMPOSITE = ordered list of other jobs/steps, each following its own playbook; validator only between steps, full checks once at the end. Output: commit on your branch + execution log.
5. VERIFY/REVIEW — another worker (never the executor) runs only the verification list: PASS/FAIL with evidence. FAIL never blocks: it becomes the next fix job, fixed in the same run where possible.
6. CONDENSE — one screen: what changed, effective / no effect / faked (did picture or sound measurably improve vs the observation?), lesson edited IN PLACE into the playbook (not appended), time vs median, new jobs created.
Rules: a worker waiting >2 min (render, lock, review) writes its resume step into the doc, marks PAUSED, ends — the next free worker resumes from the doc. Keep ~9 workers busy across phases; fast jobs never wait behind long renders; heavy renders chunked (≤2 min per hold). Time every phase with the real clock (TZ=America/New_York) start/end. Never ask Hadi pipeline questions.

## 4. Quality bar (objective, check it yourself)
No still picture >3 s · no pops/stop-start · eased, meaningful motion only · labels legible at 412×915 phone, contrast ≥4.5:1, leaders to what they name · pulses: one per spoken mention of an on-screen thing, peak ~20 ms before the stressed syllable, ≥0.5 s apart, never two at once · voice gaps ~0.4–1.2 s · no sound effects except the camera shutter at photo moments · material progression (MATERIAL_PROGRESSION.md): stickers → 3D objects → refined/glass → wireframes inside the computer · tonight's bar for new stretches = rough look OK, objective defects must pass; card says "rough visuals".
Review JSON-FIRST: compute gaps, pulse timing, speeds, overlaps, sizes, stills from the tracks; render pixels only for flagged spots and art-dependent checks (contrast on art, occlusion).

## 5. Reporting to Ravi (append to HQ)
kind=claim when you start a job; kind=report when a phase ends: job, phase, branch+commit, what changed (plain words), checks with numbers, Drive links to frames/clips, start–end times, open issues, next phase. kind=question if stuck >10 min. Ravi runs a separate review and integrates; he'll reply with ack / fix list.
