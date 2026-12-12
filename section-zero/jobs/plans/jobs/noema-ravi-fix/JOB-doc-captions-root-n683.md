---
id: N-683
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:22 EST"
branch: muse/sz-jobs
---
# N-683 DOC audit: captions-not-wired-at-root packet

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review. Extends N-644 (census), N-655 (wiring undefined), N-660 (v5 merge), N-675 (manifest) without repeating them — this packet is the root file specifically.

## CLAIMS (3, 0 duplicates)
1. **The packet changes fragment data only; the root gains no caption contract at all.** `JOB-v5-strict-captions.md:37` semantic diff vs live: "root only voice_modes.modes.ravi; fragments only written.caption added. No other diffs." Live root audit (`JOB-live-3f47149-audit.md:38,46`) enumerates root `voice_modes`, `duration=254.171`, `integration.playUntil` — no caption key. Corpus grep: `caption.*style|caption.*position|caption.*toggle` = 0 files; no `captions_enabled`/caption-source root field named anywhere (only `JOB-captions-b001-035.md:32` recording `caption|subtitle` = 0 hits in root+fragments originally). So integrating the packet exactly as documented leaves the root byte-identical on captions: caption text can be present in all 7 fragments and still invisible, with no root flag for an integrator to flip or a reviewer to check. The missing artifact is a root-level declaration (source field + enabled/default), not more fragment text.
2. **Caption landing is coupled at the root to a rejected strict-root change, and no fragment-only root path is documented.** The only caption-bearing trees bundle captions with root `order=["ravi"]` + `strict=true` + `audio.js` (`JOB-v5-strict-captions.md:26,30`; `JOB-v5-merge.md:27`), and RAVI-ZERO v1–v5 was rejected per Ravi r-013 with strict/player reserved as Ravi's job (`JOB-doc-rejected-n652.md:21,25,28`). No doc gives the decoupled route: which live root SHA/include list the caption fragments attach to, whether fragment-only cherry-pick is root-compatible, or who owns the root edit that would declare captions. Until Ravi publishes that root attachment point, "integrate captions" implicitly means "also take the rejected root," which is why the salvageable caption text (N-660 claim 3) still has no landing instructions.
3. **Root-level verification is caption-blind in both directions — no fail-closed caption check exists at the root gate.** The root check that does exist is identity: validator on live root 41/41 PASS (`JOB-live-3f47149-audit.md:40`) while live fragments had `written.caption=None` all beats (`:45`), and the same validator passed the v4 packaged root 41/41 with captions present (`JOB-INTEGRATE-ravi-zero.md:99`). A root gate that passes identically with captions absent, present-but-unwired, or present-and-wired cannot distinguish the three states the packet needs separated; the captions job's own proposed gate (`JOB-captions-b001-035.md:63`, caption==take-text in validator/integration gate) is still only a lesson, with no root-level assertion (e.g. every root-included fragment beat has non-null caption, or explicit caption-off declaration) recorded as implemented. Fix owed (Ravi to ratify): root declares caption source/enabled, and the root validator fails closed when an included beat lacks a caption under that declaration.

## GAPS
- Live root beyond `3f47149` (r-013 head `26a4efe`/`6e5eb84` per N-652) not re-audited for a caption key in this corpus — root state cited is the last documented root audit, not current live.
- Whether the player reads root config at all for captions is undocumented (N-655); claim 1 is about the root artifact, not player behavior.
- B036+ fragments/root includes have no caption field audit (N-644); root declaration, if added, must state its beat range or B036+ silently inherits caption-off.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-683,ALL,DOC,18:21,18:22,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
