# Unit 5 desc vs locked transcript — gate diagnosis (UPDF-CTX-U05-DESC-2243, 2026-12-12 22:45 EST)

Verdict: GATE defect, not a desc defect. desc_noema_v1.json covers the locked
transcript exactly; no merge spec needed, desc untouched.

## Measured before
`python3 plans/context/transcript_check.py plans/context/units/unit-05`
→ exit 1, "33 sentences, 11 panels, 33 defects
(TRANSCRIPT_LOCKED.md vs desc_noema_v1.json)" — every sentence uncovered,
including B049's 3, verbatim in desc panel 1.

## Diagnosis (from files)
1. Which desc: no desc_v*.json in unit-05, so load_desc falls to newest
   desc_noema_v*/panels_v* by mtime → desc_noema_v1.json (mtime
   2026-12-13 03:43:45 UTC) over panels_v1.json (03:42:20 UTC). Correct pick.
2. Field name: desc_noema panels carry the line in `transcript`, but
   load_desc only read `text`, else `balloons`/`balloon_text`. All 11 panels
   read as empty text → 33/33 sentences "no panel", 0 orphan defects.
3. Stage directions parsed as speech: load_transcript stripped only
   TRAILING parentheticals. B052a's mid-line "(hold ~3 s: slow reveal
   begins, camera pulls back along the arrows)" (TRANSCRIPT_LOCKED.md:52)
   became a fake sentence and swallowed the real next sentence ("Keep the
   tips where they are…" never appeared as its own sentence). B049a
   "(no narration: …)" and B055 trailing "(picture, proposed: …)" were
   already handled by the trailing strip.

## Fix (plans/context/transcript_check.py only; citegate/baseline untouched)
- load_desc: text fallback chain `text` → `transcript` → balloons.
- sentences(): strip parenthetical stage directions anywhere, iteratively,
  both sides (convention in these files: parentheses = meta, never speech:
  EDIT…, (closing hinge), (hold…), (picture…), (no narration…)).
- Guard: panels present but all text empty → explicit "gate checked
  nothing" defect instead of N fake uncovered-sentence defects.

## Measured after
- unit-05: exit 0, "33 sentences, 11 panels, 0 defects". (33 both ways by
  coincidence: before = 32 real + 1 fake hold sentence with "Keep the tips…"
  swallowed; after = 33 real, hold stripped, "Keep the tips…" restored.)
- Regression: unit-02 exit 0 (28/26/0), unit-03 exit 0 (44/33/0),
  unit-04 exit 0 (22/18/0) — unchanged.
- Planted bad case (copy of unit-05 in /tmp, B049 middle sentence
  "We gave each boat word two numbers…" deleted from desc panel 1):
  exit 1, exactly 1 defect naming that sentence. Gate still refuses a
  desc that truly drops a sentence.
- Planted empty case (all panel transcripts blanked): exit 1, 34 defects
  incl. the new all-empty guard.

## Curiosity
1 PROPOSED row appended to plans/context/B053.md (B053a weakest landing,
ARC-6, src TRANSCRIPT_LOCKED.md:54 + desc panel 8).
