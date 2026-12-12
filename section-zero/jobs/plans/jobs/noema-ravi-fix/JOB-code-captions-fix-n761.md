---
id: N-761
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

# N-761 CODE ALL captions-patch corrected/verify

Verdict: N-751 simulation did NOT fail, so no corrected `patch-captions-root-n761.json` was written — inventing a "fix" (e.g. extending B035 over the tail) would fabricate timing. Instead independently re-verified `patch-captions-root-n741.json` in-memory (python `json`+`copy.deepcopy`) against `integrated/section-zero-b001-035.final.json` and 7 chunks `integrated/section-zero/b001-005.json`…`b031-035.json`. `integrated/` NOT edited.

## Claims (3)

1. **Patch still applies as exactly one additive, inert root key.** Re-simulation `sim["captions"]=patch["captions"]`: added `{'captions'}`, removed `set()`, pre-existing keys changed `[]`, `captions.enabled=false`; root today has 0 caption/subtitle keys. Applying verbatim renders nothing until Ravi enables.
2. **Coverage exact, 0 mismatches re-confirmed.** Entries 35 (B001–B035) vs 35 chunk beats (7×5); per-entry checks (beat id, start, end, `chars`, `caption_sha256[0:16]`, `caption_equals_narration`, non-empty caption) mismatches `[]`. Total 3729 chars, min 22, max 200 — identical to N-751.
3. **Timing contiguous; sole open item is the flagged 0.807s tail, not a patch defect.** All 34 boundaries touching (`end[i]==start[i+1]`), span 0–240.145s vs root `duration` 240.952s, tail 0.807s with no caption entry. Left unextended for Ravi's decision (extend B035 / leave blank / trim duration); plus N-741's decisions/gates (render source, per-clip split, player support, style) still open, so `enabled:false`, `plan_ready:no`.

No self-review. integrated/ not edited.
