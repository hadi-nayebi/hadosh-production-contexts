---
id: N-740
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-740 CODE ALL captions-wiring audit

Scope (read-only, integrated/ not edited): `integrated/section-zero-b001-035.final.json` (root) + `integrated/section-zero/b001-005.json` … `b031-035.json` (7 chunks). Method: python JSON walk counting keys matching /caption|subtitle/i, plus raw grep `caption`/`subtitle`.

## Counts per file (caption keys / subtitle keys)

| file | `caption` | `subtitle*` |
|---|---|---|
| section-zero-b001-035.final.json (root) | 0 | 0 |
| section-zero/b001-005.json | 5 | 0 |
| section-zero/b006-010.json | 5 | 0 |
| section-zero/b011-015.json | 5 | 0 |
| section-zero/b016-020.json | 5 | 0 |
| section-zero/b021-025.json | 5 | 0 |
| section-zero/b026-030.json | 5 | 0 |
| section-zero/b031-035.json | 5 | 0 |
| **total** | **35** | **0** |

Raw grep agrees exactly (caption 5/chunk, 0 root; subtitle 0 everywhere). No string-value mentions of caption/subtitle anywhere.

## Claims (3)

1. **Caption data exists, per-beat, in chunks only.** Every chunk beat has `beats[i].written.caption` (written keys: `narration, caption, on_screen_text, on_screen_text_note`), 5 beats × 7 chunks = 35 captions, e.g. b001-005 `beats[0].written.caption = "Have you ever wondered how a language model turns words into numbers…"`. No `subtitle` key exists in any file.
2. **Root is NOT explicitly caption-wired: NO.** Root has 0 `caption`/`subtitle` keys, 0 `"written"`, 0 `"spoken"`; top-level keys are `_readme, format, fps, size, duration, background, title, objective, story, units, beats, provenance, set, grade, assets, cues, signals, tracks, audio, master` — no caption/subtitle track, toggle, or style key. Root `tracks` (21) and `cues` (168) contain no caption/text/subtitle entry (only false-positive `recap-*` cues). Nothing in root or chunks references `written.caption` / `written/caption` as a consumer binding.
3. **Caption data is only reachable indirectly via `$include`.** Root `beats` is 7 entries of the form `{"$include": "section-zero/b001-005.json#/beats"}` (…through b031-035), likewise `signals`/`audio` includes. So captions arrive only if the player resolves `$include` AND reads `beats[].written.caption`; there is no root-level declaration telling it to render them. Wiring verdict: data present (35), explicit root wiring absent — player behaviour unverified here, Ravi to rule/fix.

No self-review. integrated/ not edited.
