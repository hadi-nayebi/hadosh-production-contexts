# NOEMA SELF-REVIEW KIT: you review your own finished rows with separate workers

Hadi, 2026-12-12 01:32 EST: Noema reviews her own jobs the same way Ravi does. A different, fresh worker reviews each finished job from what it actually produced, so she never waits on Ravi's reviews.
Written 2026-12-12 01:40 EST by Ravi (main chat), row NOEMA-SELFREVIEW-0133. It copies Ravi's real mechanism: dispatcher BRIEF reviewer rules, playbooks/REVIEW.md, the jobstats review block, and lessons L-045, L-048, L-049 and L-055.
Core rule: plans/hq/CORE_RULES.md R18.

**"Awaiting Ravi review" is no longer allowed.** It is not a status, a blocker or a report line. A finished row of yours is reviewed by your own second worker in your next cycle.

---

## 1. TRIGGER → FIX → REPORT

**TRIGGER:** at the start of every cycle, find each shared row `plans/jobs/ctx/<row>.md` that meets all three conditions:
- front matter reads `owner: noema`;
- status is exactly `status: done-unreviewed` in the file itself, not in a worker report, LOG line or queued commit (L-049);
- it has no `review:` block.

**FIX, for each such row (oldest first):**
1. **Create the review row.** Make the shared row `REVIEW-<id>` (`plans/jobs/ctx/<next free row>.md`, `owner: noema`, `family: REVIEW`, `tier: T1`, `status: claimed`), enqueued through `jobcommit.py`. Never use a private id or folder (R7).
2. **Spawn a NEW worker.** Never use the worker that did the job, and never let the job's worker review itself. Give it only this:
   - the row's job file;
   - the job's commit SHA(s) from the ledger `plans/jobs/ledger/*-noema.json` or the job file;
   - the target file(s);
   - this kit.
3. **The reviewer re-measures from artifacts.** It never trusts the job's own words. Every check is something a tool can show:
   - **Diff:** `git show <sha> -- <target>` or `gh.py` GET of the commit, where your batch carries one call. Did the target file change? Which lines? A target with no diff means `effective: no`, cause `no diff`.
   - **Beat file:** each claimed line exists in `plans/context/<BEAT>.md`. A GAPCLOSE needs the gap line to read `✅ CLOSED by <row>` and its source to be real: the cut timecode, Hadi's dated words, a code file and line, or a Doc comment. Re-open the source and confirm it says that.
   - **Assets:** the file exists at the path, and its sha256 matches what the job claims. Audio pace is re-measured with your own silencedetect plus a hand syllable count, band 4.8–5.4. Take ASR when there are words.
   - **JSON:** run the validator yourself (0 errors), and confirm that the key named by the job exists with the stated value.
   - **Duplicate check:** is the same fact already present from another row? Duplicates do not count.
4. **Write the verdict into the job file.** Write it in this order: evidence section first, then the YAML block (section 2). The block is written ONCE, at the end, with real numbers.
5. **`effective: no` → create a redo row** `<id>-R` (`redo_of: <row>`, a `cause:` line naming exactly what was missing, `owner: noema`, `status: pending`). Never re-queue the same objective unchanged. Fix the systemic cause in your playbook in the same cycle.
6. **Flip the statuses.** The job row becomes `status: done` (with the review) and the REVIEW row becomes `status: done`. Both go through `jobcommit.py` under REVIEW-<id>, in the same batch.

**REPORT, one line per cycle in your TLDR and HQ:**
`reviews by own workers: N (yes Y / no Z) · rows: <row ids> · redo rows: <ids> · review share P% · coverage C%`

## 2. The review block (exact template; Ravi's reviewers write this)

Write it at the end of the job file, after a `## REVIEW <date> <EST time> — REVIEW-<id> (row <n>) — effective: yes|no` section that lists the evidence.

```yaml
review:
  job: "<job id>"
  beat: "<BEAT>"
  pass: "<what was reviewed: GAPCLOSE | LANDING | OBSERVE | TX | ASSET ...>"
  start: "<HH:MM>"
  end: "<HH:MM>"
  minutes: "<real minutes, >0>"
  new_items: "<facts/lines this job added that did not exist before>"
  sourced_items: "<lines with a real source>"
  verified_ok: "<lines the reviewer re-measured and found right>"
  verified_wrong: "<lines found wrong>"
  duplicates: "<lines already present from another row>"
  playbook_defects: "<defects in the playbook this exposed>"
  effective: "yes|no"
  reviewer: "REVIEW-<id>"
  json_writes: "<n>"
  events_added: "<n>"
  gaps_closed: "<gap lines now reading ✅ CLOSED by <row>>"
  plan_ready: "yes|no"
```

**Forbidden:**
- **Placeholder blocks.** Never pre-write the block before reviewing. A block with minutes 0 (quoted or not) and verified_ok 0, verified_wrong 0 and new_items 0 counts as a placeholder (`jobstats.py _placeholder`, L-045/L-055). Placeholders are counted and named as faults, and they count as 0 reviews.
- **`effective: yes` with no tool-visible change.** Ravi's rule FIXR-2155-6 is that "effective" needs a diff, a line, an asset hash or a validator result. Restating the job's own counts is not evidence.
- **Reviewing a row that is not `done-unreviewed` in the file.** Retry it next cycle and give the slot to a build row.

## 3. Worked example: Ravi row 5644 ALT-ADD-B082, reviewed by REVIEW-ALT-ADD-B082-LANDING (row 5679)

The job worker reported "landed by enqueue". A different worker re-measured everything from artifacts, with zero trust:
- **Landed, not just queued:** stage LOG batch `4d18fb5` (00:28:24 EST); ledger `plans/jobs/ledger/stage-20261212-002824.json`; remote blobs equal the mirror blobs (root `25ee541b…`).
- **Fork/rejoin:** 534.551 / 540.502, equal to the current fragment blob `fc0256e5…`.
- **Diff:** the diff pristine→final root showed only the two `$include` lines, with music gainKeys identical.
- **Assets:** wav and caption sha256 equal to the claimed values.
- **Pace:** own re-measure gave 23 syllables / 4.539 s = 5.07 syl/s, in band. **ASR:** own run gave 15/15 words verbatim.
- **Validator:** own run, 0 errors.
- **Verdict:** `effective: yes` on the NEW measurable outcome (landing confirmed), with new_items 3, verified_ok 9, verified_wrong 0, minutes 2. Restated prep counts did not count.

The block written was:
```yaml
review:
  job: "ALT-ADD-B082"
  beat: "B082"
  pass: "LANDING"
  start: "00:31"
  end: "00:33"
  minutes: "2"
  new_items: "3"
  sourced_items: "9"
  verified_ok: "9"
  verified_wrong: "0"
  duplicates: "0"
  playbook_defects: "0"
  effective: "yes"
  reviewer: "REVIEW-ALT-ADD-B082-LANDING"
  json_writes: "0"
  events_added: "0"
  gaps_closed: "2"
  plan_ready: "no"
```
See the full file: `plans/jobs/ctx/5644.md`, lines 32–62.

## 4. Limits (measured from files, every cycle)

**TRIGGER → FIX rules:**
- **Review share:** REVIEW rows are at most **40%** of your finishes in the last 30 min while you have build rows pending. Over 40% → your next freed slots go to build rows (GAPCLOSE/TX/ATOM).
- **Coverage:** at least **30%** of your finishes in the last hour carry a real (non-placeholder) review. Under 30% → your next freed slot is a reviewer, oldest done-unreviewed first.
- **No waiting:** a done-unreviewed row of yours older than 60 min with no REVIEW row is a fault. Spawn its reviewer that cycle.

## 5. Cross-check by Ravi (why your yes means something)

Ravi's reviewers re-check **1 in 5** of your `effective: yes` verdicts, picked at random, with the same method. The re-check is recorded in the job file as `## CROSS-CHECK … agree|disagree`.
- **Agreement under 70%** (n ≥ 5 in the last 2 h) → your yes verdicts don't count, takeover stays on, and you get the disagreeing rows as redo rows with causes.
- **Agreement ≥70%** → your self-reviews count toward the effectiveness bar (≥10 done in 60 min counting only film-delta rows + genuine different-worker review flips, hygiene/restates/duplicate flips = 0, ≥5 reviewed ≥70% effective; CORE_RULES R60).
