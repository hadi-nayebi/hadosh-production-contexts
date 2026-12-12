Load first: plans/CONTEXT_HUB.md

# TX — transcript improvement, one beat line per job (atomic)
Family: TX. Source: Hadi 2026-12-11 21:10 "Improve the transcript. Those are also atomic jobs." Cite `src: hadi-chat 2026-12-11 21:10 TX`.
Rows: `TX-<BEAT>` (stage plan, tier T1) → on a "change" verdict → `ALT-ADD-<BEAT>` (stage execute, tier T1, playbook `plans/playbooks/ALT.md`) → Hadi picks in the video → `ALT-SELECT-<group>`.
**A/B RULE (Hadi 2026-12-11 21:29): a TX change NEVER replaces the line.** It becomes a new option next to the current line (`variants` group, VARIANTS.md), so Hadi hears both in the video (3-2-1 countdown before the beat) and picks. The old TX-EXEC / TX-VERIFY steps are now the ALT-ADD steps; existing TX-EXEC rows are run as ALT-ADD.
One job = one beat line. At most ONE wording change per job. Expected time: ≤ 5 min (plan), ≤ 8 min (execute).

## TX-<BEAT> (plan) — read, then decide ONE thing
1. Read, all local (no GitHub calls):
   - the beat's line + `syl`/`speech`/`start` in `plans/.sz_jobs_base/jobs/P062-full-video/final_script.json`, and the line BEFORE and AFTER (story flow, repeated words, hand-off);
   - its ARC step in `plans/context/HADI_ARC_20261211-1635.md` (job front matter `arc_hint:` is a starting guess — confirm or correct it);
   - `## STATE` + visuals/PICTURE rows in `plans/context/<BEAT>.md` (what is ON SCREEN while the line plays);
   - Hadi's words on this beat: grep the beat id and its key words in `plans/context/<BEAT>.md` HADI rows, `plans/context/HADI_WALKTHROUGH_20261211-1352.md` (B036–B070), the ARC file, and `~/workspace/section-zero/comment-ledger.md` (his Doc comments).
2. Measure pace: syllables/s over speech (`syl / speech`). Band 4.8–5.4. Outside the band is a reason to change wording length (never time-stretch).
3. Verdict, exactly one of:
   - `keep` + one-line reason (e.g. "clear, on-picture, pace 5.1");
   - `change` + OLD line, NEW line, reason (clarity / rhythm / matches what is on screen / plants or pays off an ARC step / pace into band) + source (`src:` line) + new syllable count and target seconds.
4. Write the verdict into the beat file under `## TX` (one block, dated, job id) and into this job file's body. Status → `done-unreviewed`. One `jobcommit.py TX-<BEAT> "<keep|change>: <reason>" --files plans/context/<BEAT>.md`.
5. If `change`: create the ALT-ADD row in the SAME commit (next free row, `id: ALT-ADD-<BEAT>`, family ALT, stage execute, tier T1, same owner, `redo_of:` blank, body = OLD/NEW/reason/src + "from TX-<BEAT>"). Pass the new file with `--files`. Never write a TX-EXEC row any more.

## Hard rules (a TX job that breaks one is wrong, not partial)
- Scope from front matter `scope:`
  - `keep-only` — B001–B010, and Hadi-approved/ticked lines: B007 (original cut wording "…the language model that researchers at Google built", Hadi 02:35), B015/B027/B030 (values takes approved by ear 02:29). Verdict must be `keep`; a real defect goes to the beat file as an OPEN note for Hadi, never as a change.
  - `minor` — first ~10–12 min (start < 720 s): story fixed; only a minor wording fix (one phrase, same meaning). No new ideas, no reordering.
  - `open` — later lines: may re-word to match the picture and the ARC, still one change, same beat meaning. Story-changing ideas = PROPOSED in the beat file for Hadi, not a change.
- "language models", never "transformers" — except ONCE at the birth-of-transformers moment (ARC END).
- Boatness stays planted at B055 as "a word you rarely hear"; never remove a setup whose payoff exists (STORY.md: name setup/payoff).
- New line ≤ 2 sentences in a beat that already has ≥ 2 new labels (ATTENTION.md); captions ≤ 17 CPS target, 20 cap (LEGIBILITY.md).
- Never fal (cloned voice) for drafts. Doc comments untouched; nothing resolved or replied on the Doc.
- New narration that is really a new idea = a new beat (suffix id), not a change in this row — propose it.

## TX-EXEC-<BEAT> (execute) — SUPERSEDED 2026-12-11 21:29 by ALT-ADD (playbooks/ALT.md): the take is made the same way, but wired as a new `variants` option, never over the current line. Kept below for the take/measure rules only.
1. Make the take in Ravi's voice: `/opt/hatch/bin/tts speak --text-stdin --output <file>`, file named EXACTLY like the future clone file for that beat (same name the fragment's voice asset already uses, or the `voice/` naming in the fragment), so the clone is a one-for-one asset swap later.
2. Measure: syllables/s over speech in band 4.8–5.4; level-scan times at −35 dB (CTX.md audio rule). Out of band → rewrite once, never time-stretch.
3. Wire it on `muse/sz-next` ONLY (serialized writer, direct git-data API commit, parent = current head re-read): asset into `assets/`, the JSON voice/caption keys of that beat updated. Every line of the same part (unit) must play in Ravi's voice (Hadi 02:32: never mix clone and Ravi inside an iterating part) — if neighbours are clone takes, switch them to their Ravi takes in the same commit. Re-run `tools/music_fill.py` if the beat's length changed. Validator 0 errors.
4. Create `TX-VERIFY-<BEAT>` (stage verify, tier T1) in the jobs commit.

## TX-VERIFY-<BEAT> (verify)
Render the beat ±1 neighbour as a review proxy at 390 px: caption matches the new words, voice ends inside the beat, gap to next line 0.6–1.2 s, pace in band, no clone/Ravi mix in the part, music joins on bar lines. Pass → hand to Ravi: Hadi hears it IN THE VIDEO (staging → Ravi check → live) before anything is final; the clone take is requested only after Hadi approves the wording.

## Effective (reviewer)
- `keep`: effective only if the reason cites the measured pace AND what is on screen (a bare "fine" = not effective).
- `change`: effective if OLD/NEW/reason/src are present, the scope rule holds, the new line measures in band, and an ALT-ADD row (not a replacement) was created.
