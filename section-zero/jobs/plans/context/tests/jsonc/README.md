# JSON compartments — red-team planted cases (row 22169, 2026-12-13 20:22 EST)

Source classes: `plans/context/JSON_COMPARTMENTS_REDTEAM.md` (32).
Planted suite: `tools/test_compartments.py <tree>` on the live/staging tree
(38 cases: 34 planted incl. 2 NS src + 2 extra, 4 positive; audited by parsing
case names 2026-12-13). One validator check on the migrated tree: ~8 s wall,
0 errors / 0 warnings, 195 beats, duration 1214.90588 s, manifest
4b434fb38eb84ded28efac5c299c4e64bfec217b0a4e4436a9a000f30ce77087.
Full suite copies the whole tree per case (hardlinks) and prints only at the
end: >110 s with no output this run — run it in background / per-case progress
is owed by the validator-gap row.

Coverage: 26/32 classes have a named planted/positive case; 15/23/24 have
none and the validator is silent on the probe plants below; 8/31 are partial;
17/18/19 are player/process properties with proxies, not JSON plants.
Probe: `plans/context/tests/jsonc/probe_missing_classes.py <tree>` — 0/5
probes error (15, 23, 24, 31-mismatch, 8-option-hold0), files restored
sha256-verified. Follow-up: row JSONC-VALIDATOR-GAPS (26497).

| class | fixture (test_compartments.py case / probe) | expected error | status |
|---|---|---|---|
| 1 | tail_s negative | tail_s negative | planted |
| 2 | stored beat start; root duration cache stale; POS +2.0 pause | stores "start" / duration cache; voice+picture +2.0 | planted+positive |
| 3 | voices.ravi.time | one onset | planted |
| 4 | dur_s wrong; POS longer take grows beat | dur_s; beat grows, no overlap | planted+positive |
| 5 | music at_s; anchor missing beat | at_s is film seconds / does not exist | planted |
| 6 | caption outside beat | caption | planted |
| 7 | layer key outside beat; anchor B999 | outside its compartment / does not exist | planted |
| 8 | variant no end_state, rejoin<fork | variant | PARTIAL: option-internal invalid compartment NOT caught (probe 2026-12-13) |
| 9 | duplicate beat id; anchor to retired B069 | defined 2 times / does not exist | planted |
| 10 | unit order swapped | do not tile | planted |
| 11 | fragment included twice | included 2 times | planted |
| 12 | asset ref missing; asset file deleted | missing / file missing | planted |
| 13 | hold_s zero | hold_s must be > 0 | planted |
| 14 | sfx not approved | not in sequence.sfx_approved | planted |
| 15 | probe: pulses[{word_index:40}] | (expected: word_index out of range) | GAP: validator silent 2026-12-13; superseded in design by 26 word_id, but pulses field itself unchecked |
| 16 | playUntil missing beat | playUntil | planted (deep-link proxy) |
| 17 | — | — | NOT PLANTABLE in JSON: load list is player-derived; proxy = class 12 asset-deleted |
| 18 | — (see 32) | — | PROCESS: replaced by 32 manifest; no direct plant |
| 19 | — | — | PROCESS: pusher parent-sha refusal, not validator; no plant here |
| 20 | layer no end | no end | planted |
| 21 | offset wrapper | wrapper offset | planted |
| 22 | rate stretch | rate != 1 | planted |
| 23 | probe: line_id=B999 | (expected: locked-line mismatch) | GAP: validator silent 2026-12-13 |
| 24 | probe: root runtime_s=999 | (expected: stored runtime ERROR) | GAP: validator silent 2026-12-13 (duration cache plant under 2 does error) |
| 25 | stored duration_s | stores "duration_s" | planted |
| 26 | word_id missing | word_id | planted |
| 27 | pause density breach | pause density | planted |
| 28 | music anchor no beat; POS anchor stays after pause | no beat/phase anchor; anchor on beat | planted+positive |
| 29 | speech-coupled bare seconds | bare local seconds | planted |
| 30 | stored take_s; asset sha mismatch | not in the schema / sha256 mismatch | planted |
| 31 | variant no end_state (with 8) | variant | PARTIAL: end_state != rejoin_state NOT caught (probe 2026-12-13) |
| 32 | manifest hash changes when a pause changes | hash differs | positive |
