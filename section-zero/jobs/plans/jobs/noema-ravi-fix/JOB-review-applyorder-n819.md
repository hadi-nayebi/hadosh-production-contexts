---
id: N-819
beat: ALL
kind: REVIEW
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

# N-819 REVIEW apply-ready patch set risk ranking

Sources: N-804 (combined gate), N-810 (manifest gate2). Review only;
no apply, no self-review. Ranking is for Ravi's integration/review
order in staging — NOT licence to live-apply piecemeal and claim PASS
(N-804: apply once, then audit; live strict voice is 3/41 = hard FAIL).

## Claim 1 — integrate first: n742, then n743+n762 as one atomic unit

| order | patch | risk | why / precondition |
|---|---|---|---|
| 0 | manifest regen (N-810) | gate | Precondition for everything: n778 in at rank 3, n759 superseded/do-not-apply, counts 21→22 / 11→12. Hashes already 6/6 + 21/21 match; membership is the only drift. |
| 1 | `patch-root-include-n742.json` | lowest | Apply-first noop (N-810); 1,245 B. Lands the include the rest assume, changes no voice/caption behaviour. Precondition: step 0 only. |
| 2 | `patch-B001-035-consolidated-n743.json` + `patch-consolidated-fix-n762.json` | medium-high, highest value | The only patches addressing the hard FAIL (38 non-strict of 41, N-804). Must merge/apply together — n762 alone yields only 5/41. Precondition: Ravi rules B007 previous-null (decides n762 op3; ops1–2 unconditional), then 41/41 player voice-identity audit — projection ≠ PASS, one non-Ravi clip = FAIL. |

## Claim 2 — then n778, then n765: small surface, human-gated

| order | patch | risk | why / precondition |
|---|---|---|---|
| 3 | `patch-B015-twice-n778.json` (NOT n759) | low-medium | 5 ops, supersedes n759; isolated B015 token/cue. Precondition: Ravi review/apply + post-apply player frames 78.912/79.5/80.9/81.1s (N-804). Applying stale n759 instead is the single easiest own-goal in the set. |
| 4 | `patch-voice-gaps-n765.json` | high | 5 trims alter timing; `apply:false`, unreviewed. Precondition: Ravi/player listen gates 23.2–23.9s and 198.6–210.8s before apply (N-804) — ears, not JSON, decide. Sequence after voice set so trims are judged on Ravi-only audio. |

## Claim 3 — last: n741 captions; verdict

`patch-captions-root-n741.json` is highest-risk/last: proposal-only,
`enabled:false`, 4 Ravi decisions + 4 fail-closed gates outstanding,
and its hashes/timings must be regenerated after all prior patches
land (N-810) — integrating it earlier guarantees rework or stale
timings. Land disabled; flip `enabled:true` only after 4+4 close.

Verdict: Ravi integrates 0→1→2 first (manifest, noop, atomic voice
set) because that is the sole path off hard FAIL; n778/n765 follow
behind their frame/listen gates; n741 last. gaps_closed 0,
plan_ready no until Ravi rules B007, ratifies manifest, and the
post-apply 41/41 player audit exists.
