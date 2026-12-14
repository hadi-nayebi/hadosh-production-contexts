# UPDF-APPLY-U01-15-R — captions read beat.words (row 50995, 2026-12-14 13:25 EST)

Generic compiler/capture code only, no JSON change, no absolute spec.words added.
live.js captions() + review.py build_captions(): legacy spec.words / external words_file first,
else bt.words [{word,onset_s}] with film time = beat.start + onset_s, end = next onset, last word
end = min(voice clip end, beat end); partial word table (count != narration tokens) and beats
without words keep the word-length fallback (B009 unchanged).
Pristine base = staging head 1167662f blobs (live.js 59743904, review.py c1ed77c8,
work/50995-pristine); edited work/50995-root; stage_writer enqueue
1797272738087-UPDF-APPLY-U01-15-R --base-from pristine --author ravi, spool live.js 1b9958e7
!= base, review.py 58245e03 != base (STAGE_QUEUE hash-checked), muse/sz-next only, never live.
consumer-check: python3 work/50995-check.py — cues 0-60s py 20 js 20 identical; B001-B008 cue
starts == beat.words onsets; spoken word in cue at 2.3/7.0/26.2/36.3s; B009 fallback unchanged.
Residual vs groundtruth/captions.json ASR (per-beat shift removed): B001-B005/B008 +0.030..+0.040
(within +/-0.05); B006 +0.200, B007 -0.045..+0.445 = current takes moved since that ASR, word
tables not redone per row. validate_compartments 0 errors/15 warnings.

STATS new_items=0 sourced_items=0 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Caption overlay never read beat.words before this change — src: plans/jobs/ctx/7197.md (VERIFY FAIL)
2. beat.words B001-B008 = 120 words landed staging 1167662f — src: plans/jobs/ctx/7196.md
3. Word film time = beat.start + onset_s, cue starts match onsets exactly, JS/Python cues identical — src: work/50995-check.py output in plans/jobs/ctx/50995.md
4. B009 has no word table and keeps word-length fallback — src: plans/jobs/ctx/50995.md CHECK
