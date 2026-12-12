---
id: N-398
row: DOC-RULING-PACKET
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-ruling-packet-n398.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:29"
end: "17:33"
branch: muse/sz-jobs
plan_ready: no
---

# N-398 DOC Ravi ruling packet — single-page decision list from N-381..N-389

Read-only synthesis, no code run, decides nothing. Tick/sign/amend each line; unsigned = blocked as stated. Max 3 claims, 0 duplicates. Never self-review; reviewer ravi pending-review.

## 1. RAVI SIGN — authoritative copy/clock + Ravi-only lock (N-384, N-385, N-389#1)
- [ ] B083–B109: J0125 `frag_new/` = authoritative content (`voices:{hadi:null,ravi:…}`; J0118 hadi-variant = hard-FAIL risk); clock: (a) rebase +6.547s onto J0118 [recommended] OR (b) frag_new clock canonical + recheck B082→B083 splice and B109 end/runtime. Name file+clock origin per fragment.
- [ ] B059–B064+B109: J0118 clock authoritative; staged imports +10.490s, J0107 B109 rejected or +10.49s; pin conversion in each B0xx.md.
- [ ] Elsewhere: no global rebase; relative anchor to placed Ravi voice/cues per beat, conversion recorded; plan/final_script absolute times never imported. Ruling row per range: `range | authoritative file | clock origin | conversion | hadi:null? | splices checked`.
- [ ] Ravi-only lock: root `order=["ravi"]`, `strict=true`, fail-closed (silence+error, never fallback); per beat `voices:{ravi:"ravi-b0xx",hadi:null,previous:null}`, prose `voice_mode` banned as selection; gate = validator non-Ravi=0 AND unknown=0 AND strict root, then Hadi listen. One non-Ravi/unknown = hard FAIL, no conditional pass. Ravi posts live commit+root excerpt or exact blocker (player is Ravi's per r-013).

## 2. HADI PICK — ending B108/B109 (N-388; packet makes no recommendation)
- [ ] Ending: placed default-proposal (contiguous Ravi voice, zero picture nodes) vs A extended vs B attention-first vs C short (A/B/C plan/draft only, stale runtime math). Until picked, placed JSON labelled default-proposal only.
- [ ] Wording ratification (incl. B108 split) + picture language: threads-only vs 13-arrow local-space staging, sentence order visible.
- [ ] Exit shot: name source plate/move, end pose, music settle for CRT pull-back, or it ends on placeholder voice over nothing.
- Ravi-side regardless of pick: B108/U09 ID collision, three disagreeing clocks, picture unimplemented for every option — clear before PLAN/integrate.

## 3. RAVI ADOPT/REJECT — process gates so plan_ready can move (N-381, N-382, N-383, N-386, N-387, N-389)
- [ ] Gate split (N-387): `job_done` (worker) vs `beat_plan_ready` (reviewer-only, yes iff `blockers: []` + signed; `n/a` retired/cut excluded from denominator); mechanical backfill, legacy STATS column kept + trailing `job_done`. Or reject and state 0/276 is structural (237 pending-review) in TLDRs.
- [ ] Preflight frontmatter (N-383): `preflight: pass|skip|no-dispatch` + `checked/missing/partial_missing`; Gate 0 row validity (retired/new/locked = no-dispatch), Gate 1 exact primary paths, Gate 2 dispatch contract. No dispatch to rediscover a known SKIP.
- [ ] Hard checks (N-381/N-382): preflight-before-claims else SKIP/BLOCKED 0 claims; ≤3 claims, 0 duplicates, primary-cited, gaps_closed≥1 or decision-changed else effective=no; empty fragment (`nodes/signals/cues/tracks {}`) = FAIL unless picture authored / inherited subtree declared / beat cut declared; reviewer≠owner, plan_ready reviewer-set only.
- [ ] STATS (N-386): (a) approve append-only idempotent backfill of 137 missing ids from HQ+recursive frontmatter (163/163 once, verified stays 0, pending-review) or declare HQ/frontmatter source of truth and retire local csv; (b) assign new id to N-113 SYNC doc (B049 W keeps N-113) or composite-key fallback.

Gaps: all signatures/picks above OPEN; live-root clock, placed onsets, package sync unclosed. plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-398,ALL,DOC,17:29,17:33,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
