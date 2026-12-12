---
id: N-751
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

# N-751 CODE ALL captions-patch simulation

In-memory simulation only (python `json` + `copy.deepcopy`): loaded `patch-captions-root-n741.json`, `integrated/section-zero-b001-035.final.json` (root), and 7 chunks `integrated/section-zero/b001-005.json`…`b031-035.json`; applied patch as `sim["captions"] = patch["captions"]` on a deep copy. `integrated/` NOT edited.

## Claims (3)

1. **Patch applies as exactly one additive, inert root key.** Simulation added keys `['captions']`, removed `[]`, other root keys changed `[]` (deep-equality vs original root for all pre-existing keys), and `captions.enabled=false` — so simulated root renders no captions until Ravi enables/decides (per N-741).
2. **Coverage is complete and exact for B001–B035, with 0 mismatches vs chunks.** Entries 35/35 expected; chunk beats 35 in 7 chunks; missing entries `[]`, missing chunk beats `[]`, extra `[]`, duplicate beats `[]`. Every entry cross-checked against its chunk beat (beat id, start, end, `source` fragment, `caption_sha256[0:16]`, `chars`, `caption_equals_narration`): mismatches 0/35. Captions non-null/non-empty 35/35, `caption==narration` 35/35, total 3729 chars (min 22, max 200).
3. **Timing is strictly monotonic, contiguous, overlap-free — with an uncovered tail.** Starts strictly increasing: true; ends strictly increasing: true; invalid spans (`end<=start`) 0; overlaps 0; inter-entry gaps 0; touching boundaries 34/34 (`end[i]==start[i+1]`). Span B001 0–5.267s … B035 227.045–240.145s (total 240.145s) vs root `duration` 240.952s: final 0.807s after B035 has no caption entry — flagged for Ravi, not silently extended. `plan_ready:no` (enabled=false, Ravi decisions/gates in patch still open).

No self-review. integrated/ not edited.
