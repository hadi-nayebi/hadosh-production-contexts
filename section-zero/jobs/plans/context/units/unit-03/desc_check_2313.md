# Unit 3 desc check — UPDFCTX-2313 (CTXREV-2313, 2026-12-12 23:17 EST)

## Measured (this run, exit codes unmasked)
- `python3 plans/context/transcript_check.py plans/context/units/unit-03` → exit 1:
  `transcript_check unit-03: 44 sentences, 33 panels, 2 defects (TRANSCRIPT_LOCKED.md vs desc_v2.json)`
  - `DEFECT B035a: transcript sentence has no panel: 'so speed needs its own direction perpendicular to both'`
  - `DEFECT B035a: transcript sentence has no panel: 'can you find it'`
- `python3 plans/context/consolidation_check.py plans/context/units/unit-03` → exit 1:
  `STALE: transcript: desc does not cover locked transcript (2 defect(s)) … consolidation_check: 1 defect(s), version v2`
- Context: unit-02 transcript 28/26, 0 defects, exit 0; consolidation v3, 0, exit 0.
  unit-04 transcript 22/18, 0, exit 0; consolidation v1, 1 stale (fresh_check_v1 cited, fresh_check_v2 newest), exit 1.
  unit-05: see units/unit-05/desc_check_2313.md (33/27, 8 defects, exit 1).

## Verdict: FALSE POSITIVE — the panel exists, under the new point-number id
The 2 sentences are NOT missing from the storyboard. desc_v2.json panel 30 already carries them verbatim:
- panel 29 (before): beat B035, balloons ["Slide the speedboat across the tray.", "Its size or history changes."]
- **panel 30: beat `B035.1`, text "So speed needs its own direction, perpendicular to both. Can you find it?",
  balloons ["So speed needs its own direction, perpendicular to both.", "Can you find it?"],
  moves: "Today: the B035 end frame simply holds (no motion, no audio). PROPOSED (not built): a faint warm
  shimmer lifts straight up off the speedboat tag on 'its own direction', axis labels glint on
  'perpendicular to both', then a ~1 s still hold on 'Can you find it?'."**
- panel 31 (after): beat B036, balloons ["You guessed it again."] (hinge-out)

Cause: Hadi's 23:08 beat-id rule renamed inserted beats to point numbers
(plans/context/BEAT_IDS.md:11 `| B035a | B035.1 |`). The locked transcript still keys the line `B035a`
(plans/context/units/unit-03/TRANSCRIPT_LOCKED.md:26, with the alias note at :2), desc_v2 keys it `B035.1`,
and transcript_check.py matches coverage by exact beat string (`panel_text.get(beat, [])`), with a transcript
regex `B\d{3}[a-z]?` that cannot even parse a point id. So coverage lookup for `B035a` finds no panels.
Proof it is alias-only: the checker's reverse orphan pass (panel text must appear in the transcript) reports
0 orphans — panel 30's text is in the locked transcript; only the beat-key lookup fails.

Locked line verbatim (plans/context/units/unit-03/TRANSCRIPT_LOCKED.md:26):
`B035a  So speed needs its own direction, perpendicular to both. Can you find it?`
Neighbours in locked order: :25 B035 "They're similar in size and history, but the speedboat is faster.
Where could that show on this map? Slide the speedboat across the tray. Its size or history changes.";
:27 B036s1 "You guessed it again." Panel order 29 → 30 → 31 already matches.

## Merge spec (builder, mechanical — do NOT add panels; that would duplicate panel 30)
1. Fix the checker, not the desc: in plans/context/transcript_check.py, normalise beat ids through the
   BEAT_IDS alias table (B035a→B035.1, B049a→B049.1, B052a→B052.1, B053a→B053.1; read plans/context/BEAT_IDS.md
   or embed the map with a cite) on BOTH sides (transcript keys and panel beats), and widen the transcript
   regex to accept point ids (`B\d{3}(?:\.\d+|[a-z])?`) so a future locked file keyed B035.1 parses.
2. Planted bad-case test before trusting it: a scratch unit whose desc truly lacks the B035.1 panel must
   still exit 1 with both sentences named; the real unit-03 must exit 0 (44 sentences, 33 panels, 0 defects).
3. Re-run consolidation_check unit-03: the 1 STALE transcript defect must clear with no desc/consolidation
   edit. If it does not, the remaining defect is real and named by the checker — do not hand-edit scores.
4. Balloon/motion: no change. Panel 30 balloons already equal the locked line sentence-for-sentence;
   motion stays as written in panel 30 `moves` (hold today; shimmer PROPOSED, audio owed row 9221).
   Beat-file anchor: plans/context/B035.1.md:18 (locked line, src TRANSCRIPT_LOCKED.md:26).
