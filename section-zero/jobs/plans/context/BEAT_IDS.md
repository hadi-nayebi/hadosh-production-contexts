# BEAT IDS — numbering rule (Hadi 2026-12-12 23:08 EST)
- Original beat numbers (B001…B110) never change; they identify a beat, some are anchor/historical.
- A NEW beat inserted after an original gets a point number: B035.1, B035.2 … (numeric order, .10 after .9).
- A LETTER means a VERSION of the same beat: B019a / B019b = alternate versions (A/B). Default = the unlettered id or the one marked default in JSON `variants`.
- Sentence parts inside one beat stay s1/s2 (B009 s1) — parts, not beats or versions.
- Units are the anchor level; a unit lists its beats by these ids.
- Old letter ids for inserted beats are aliases only (below); every tool resolves old→new; new work never writes an old id.

| old (alias) | new id |
|---|---|
| B035a | B035.1 |
| B049a | B049.1 |
| B052a | B052.1 |
| B053a | B053.1 |
| B075a | B075.1 |
| B079a | B079.1 |
| B082a | B082.1 |
| B082b | B082.2 |
| B082c | B082.3 |
| B082d | B082.4 |
| B086a | B086.1 |
| B086b | B086.2 |
| B086c | B086.3 |
| B086d | B086.4 |
| B086e | B086.5 |
| B092a | B092.1 |
| B092b | B092.2 |
| B094a | B094.1 |
| B094b | B094.2 |
| B094c | B094.3 |
| B094d | B094.4 |
| B094e | B094.5 |
| B094f | B094.6 |
| B094g | B094.7 |
| B094h | B094.8 |
| B094i | B094.9 |
| B094j | B094.10 |
| B097a | B097.1 |
| B101.0a | B101.1 |
| B103.0a | B103.1 |
| B103.0b | B103.2 |

> Unit 13 lock (UNIT13-LOCK row 12550, 2026-12-13 06:33 EST): draft ids B103.1–B103.7 in units/unit-13/TRANSCRIPT_v2–v5.md were shifted +2 (B103.3–B103.9) when the letter ids above became point numbers; they are NOT aliases (they collide with the new ids). The locked map lives in units/unit-13/TRANSCRIPT_LOCKED.md and unit-13.json beat_id_map. Draft files are history only.

> Unit 12 lock (UNIT12-LOCK row 12800, 2026-12-13 07:04 EST): v6 draft B101.1 ("But how much should each word lend…") became B101.2 when B101.0a became B101.1; v6 B101.1 is NOT an alias (collides with the new id). Locked map: units/unit-12/TRANSCRIPT_LOCKED.md + unit-12.json beat_id_map. Unit 14 (UNIT14-LOCK row 12830) uses B106–B107.4; original B106/B107 ids reused as anchors (old bank lines superseded).

> UNIT12-14-LOCK (2026-12-13 07:47 EST): B099 and B102 are LOCKED Unit 12 beats (original ids reused as anchors). The UNIT11-LOCK 'retired / do not build' marks on B099.md/B102.md and units/unit-11/unit-11.json retired_beats were wrong and are superseded; Unit 11 = B095–B098.3 only. B097a stays a tombstone alias of B097.1. Draft point-letter ids B101.0a/B103.0a/B103.0b resolve through the alias table (beatids.canon; parser now accepts B###.N[a-z] aliases).
