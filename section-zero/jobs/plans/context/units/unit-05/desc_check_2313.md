# Unit 5 desc check — UPDFCTX-2313 (CTXREV-2313, 2026-12-12 23:17 EST)

## Measured (this run, exit codes unmasked)
- `python3 plans/context/transcript_check.py plans/context/units/unit-05` → exit 1:
  `transcript_check unit-05: 33 sentences, 27 panels, 8 defects (TRANSCRIPT_LOCKED.md vs desc_v1.json)`
  - B052a: 'look closer' · 'keep the tips where they are and follow the arrows back' ·
    "they don't start here" · 'their origin is much much farther away'
  - B053a: 'there are two ways to draw these arrows' · 'as straight lines from the distant origin' ·
    'or curving in toward a local origin the one every three dimensional view needs where they differ only at their tips' ·
    "we'll stay with the straight lines and bring the local view back when we need it"
- `python3 plans/context/consolidation_check.py plans/context/units/unit-05` → exit 1:
  `STALE: transcript: desc does not cover locked transcript (8 defect(s)) … consolidation_check: 1 defect(s), version v1`
- Context: unit-02 transcript 28/26, 0 defects, exit 0; consolidation v3, 0, exit 0.
  unit-03: 44/33, 2 defects, exit 1 (see units/unit-03/desc_check_2313.md).
  unit-04 transcript 22/18, 0, exit 0; consolidation v1, 1 stale (fresh_check_v1 cited, fresh_check_v2 newest), exit 1.

## Verdict: FALSE POSITIVES — all 8 sentences already have panels, under point-number ids
desc_v1.json did NOT drop the inserted beats. It carries them as B052.1 / B053.1 (Hadi 23:08 point-number
rule, plans/context/BEAT_IDS.md:13-14 `| B052a | B052.1 |`, `| B053a | B053.1 |`), while the locked
transcript still keys them B052a / B053a (alias note plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:2).
transcript_check.py matches coverage by exact beat string, so `B052a`/`B053a` find no panels. Proof:
the reverse orphan pass reports 0 — every panel's balloon text is in the locked transcript.

Panels already in place, in order (desc_v1.json):
- panel 11 (before): B052, ["In the workshop there was no room for it.", "In here, there is."]
- **panel 12: B052.1, ["Look closer."]** — moves: recede continues, glow smaller/further up-left, shafts lean toward it
- **panel 13: B052.1, ["Keep the tips where they are, and follow the arrows back."]**
- **panel 14: B052.1, ["They don't start here.", "Their origin is much, much farther away."]**
- panel 15: B053, ["From the side, most of each arrow runs together."]
- **panel 16: B053.1, ["There are two ways to draw these arrows.", "As straight lines from the distant origin."]**
  (status: borrowed B054 side view)
- **panel 17: B053.1, ["Or curving in toward a local origin, the one every three-dimensional view needs, where they differ only at their tips."]**
  (status: not built — curves into a local origin exist nowhere on staging; borrowed frame shown)
- **panel 18: B053.1, ["We'll stay with the straight lines, and bring the local view back when we need it."]**
  (status: borrowed B054)
- panel 19 (after): B054, ["On the tray, those tips looked far apart, as if each boat pointed its own way."]

Locked lines verbatim:
- plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:53 —
  `| B052a NEW REVEAL | Look closer. (hold ~3 s: slow reveal begins, camera pulls back along the arrows) Keep the tips where they are, and follow the arrows back. They don't start here. Their origin is much, much farther away. |`
- plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:55 —
  `| B053a NEW | There are two ways to draw these arrows. As straight lines from the distant origin. Or curving in toward a local origin, the one every three-dimensional view needs, where they differ only at their tips. We'll stay with the straight lines, and bring the local view back when we need it. |`
Panel order 11 → 12-14 → 15 → 16-18 → 19 already matches locked order B052 → B052a → B053 → B053a → B054.

Credit: Noema's desc_noema_v1.json (11 panels, one per beat B049-B056 incl. B052a panel 6 and B053a panel 8)
was exact against the locked transcript (row 10045); desc_v1.json's own `credit` field records that her 11
picture keep-out rules are carried into every beat. The inserted beats were never lost — only renamed.

Real gaps the panels themselves name (not transcript defects): B052.1/B053.1 have no take and no staging
slot (audio_owed, t0/t1 null); panel 17's curved-into-local-origin picture is not built. Those stay builder
work; they do not block transcript exactness.

## Merge spec (builder, mechanical — do NOT add panels; that would duplicate panels 12-14 and 16-18)
1. Fix the checker, not the desc: in plans/context/transcript_check.py, normalise beat ids through the
   BEAT_IDS alias table (B035a→B035.1, B049a→B049.1, B052a→B052.1, B053a→B053.1; read plans/context/BEAT_IDS.md
   or embed the map with a cite) on BOTH sides (transcript keys and panel beats), and widen the transcript
   regex to accept point ids (`B\d{3}(?:\.\d+|[a-z])?`).
2. Planted bad-case test: a scratch unit whose desc truly lacks panels 12-14 must still exit 1 naming the
   4 B052a sentences; the real unit-05 must exit 0 (33 sentences, 27 panels, 0 defects).
3. Re-run consolidation_check unit-05: the 1 STALE transcript defect must clear with no desc/consolidation
   edit. If it does not, the remaining defect is real and named by the checker — do not hand-edit scores.
4. Balloon/motion: no change. Panels 12-14 / 16-18 balloons already equal the locked lines
   sentence-for-sentence (max 2 balloons/panel); motion as written in each panel's `moves`
   (B052.1: ~3 s hold + recede, tips fixed — plans/context/B052.1.md:27; B053.1: straight-from-distant vs
   steep curves into local origin, tips only differ — plans/context/B053.1.md:27; ARC-6 fan/4th dimension,
   plans/context/HADI_ARC_20261211-1635.md ARC table row 6).
