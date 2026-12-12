# REVIEW-SKEL-FIX-B094j-WORDS (row 5630) — 2026-12-12 00:22 EST
Target 5408 SKEL-FIX-B094j-WORDS: effective yes, verified_ok 5, verified_wrong 0.
- Landed: ledger stage-20261212-001322.json = landed-staging commit 4e32541 (b094e-094j.json + B094j_ravi.wav); stage state.json rem (head now a77163c) blobs faf9ea45 / 4238b388 = mirror files byte-identical; wav sha256 7ccc3e9b = JSON asset sha.
- ASR (faster-whisper small.en, ffmpeg-decoded, cpu_threads=1): old "Every nass arrow points one far away" -> new "Every Ness arrow points one far way" = script words, WER 0 (case only).
- Pace own silencedetect d=0.05: old 5.080 s speech @-35 = 5.91 syl/s (out of band); new 5.656 s @-35 = 5.30, 5.754 s @-40 = 5.21 (30 syl by hand, "every" = ev-ry; if 3 syl, 31 -> 5.48 @-35 / 5.39 @-40 — borderline, ear check at VERIFY decides).
- JSON diff pristine->mirror only: B094i end/B094j start 712.518->712.45, caption node 710.384667->710.316667, voice-b094j [712.768,719.316958]->[712.7,719.51275], asset sha+note. Clip end < beat end 719.517.
- Validator overlay (work/review-b094j-words/ov): 0 errors, 48 warnings, runtime 13:22.859.
- Gaps reproduce: B094i speech end 712.2506 -> B094j onset 712.7 = 0.449 s; B094j end 719.51275 -> B095 onset 719.767+0.272 = 0.526 s; both under 0.6 pacing target, not this job's named gap; PROPOSED retime stays open for a SKEL-FIX gap row.
- FIX-2155: named gap (misheard ness/way + pace 5.91 above band) measurably closed. Ear/phone check still owed at VERIFY.
