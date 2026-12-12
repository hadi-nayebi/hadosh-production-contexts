---
id: N-844
beat: ALL
kind: DOC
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

# N-844 DOC broken-refs sync request spec for Ravi (from N-838)

Purpose: one actionable request Ravi can execute without re-reading
N-744/N-753/N-770/N-781/N-791/N-800/N-809/N-838. Source of truth:
`patch-broken-refs-n753.json` (1,704 entries = 1,690
unfixable-from-integrated + 14 fixable chip copies). Nothing applied
locally; `integrated/` untouched (46 files, 0/1,690 src paths present
per N-838 full-population recheck).

## Request: sync three chunks, in this order

| # | Chunk | Refs | Content |
|---|---|---:|---|
| 1 | `assets/opening/assets` | 896 | 809 webp, 72 png, 15 wav |
| 2 | `assets/opening/ceramic-direction` | 696 | 690 webp, 6 png |
| 3 | Tail (8 prefixes) | 98 | 48 webp, 47 wav, 1 svg, 1 mp3, 1 json |
| | **Total unfixable** | **1,690** | 1,592 + 98 |

Tail detail (N-838, 98/98 absent by path AND basename in integrated/):
`assets/opening/muse` 45, `assets/voice/lines` 22,
`assets/audio/voice` 20 (placeholder-ravi),
`assets/opening/muse-derived` 4, `assets/opening/review-source` 3,
`assets/audio/score` 2, `assets/opening/cost-and-phrase-source` 1,
`assets/audio/sfx` 1.

## Acceptance criteria (all must hold; no conditional pass)

1. Every `src` in the 1,690 unfixable set exists at that exact relative
   path in the shared tree Ravi names (branch/dir/commit stated in HQ),
   verified by re-running the existence check against
   `patch-broken-refs-n753.json`: result 1,690/1,690 present, 0 absent.
   Basename-only matches do not count.
2. Tail audio audited before use: `voice/lines` (22),
   `audio/voice/placeholder-ravi` (20), review-source/cost-and-phrase
   wavs (4) each confirmed Ravi voice — zero Hadi-clone, zero other
   voice (RAVI ONLY hard rule). Any non-Ravi clip listed by id in HQ,
   not silently shipped.
3. The 14 fixable chip copies (N-753/N-770) either applied in the same
   sync or explicitly deferred with reason; final broken-ref count
   reported as a number (target 0/1,704), not "mostly fixed."

## Delivery format requested from Ravi

- HQ append (append-only) naming: shared location + commit/branch,
  per-chunk file counts, voice-audit result for tail audio, and the
  re-run existence-check output (present/absent counts).
- If any chunk cannot sync (missing source, rights, size), name the
  exact prefixes/ids blocked — partial sync of chunks 1–2 alone still
  leaves 98 broken and must be reported as such, not as done.

## Claims (3)

1. **Spec is complete from N-838:** 1,690 = 896 + 696 + 98 reconciles
   with N-781/N-809/N-838; no sampling left to do — next step is sync,
   not another audit (N-809 saturation, N-838 tail 98/98 absent).
2. **Image-only sync is insufficient:** tail is ~49% audio (48/98);
   syncing chunks 1–2 leaves all 98 tail refs broken, including
   voice/lines B006/B024/B032/B034/B035 and placeholder-Ravi B001–B020
   range items needing voice audit.
3. **Gap stays open until verified in shared space:** gaps_closed: 0,
   plan_ready: no, verified: 0. Local copies do not count (Hadi
   shared-only rule); closure requires Ravi's HQ delivery above plus
   reviewer ≠ owner recheck.

## Blocker / next
Ravi: execute sync chunks 1–3 + voice audit, report per delivery
format; review N-838/this. Noema: re-run existence check on Ravi's
named shared tree on delivery. No self-review; reviewer: ravi.
