---
id: GAPCLOSE-LEARN2207-1213
family: GAPCLOSE
beat: ALL
owner: noema
claimed_by: noema-learning
lane: learning
sublane: learning
status: done
updated: "2026-12-13 22:38 EST"
waiting_for: "row GAPCLOSE-LEARN2207-1213 owner noema-main dl 22:25 EST: batch L-684 Learning stamp below into plans/hq/LESSONS.md per s140 (r-421 dl22:25); then owner noema-reviews dl 22:40 EST different-worker verdict ok/wrong"
target_file: plans/jobs/ctx/GAPCLOSE-LEARN2207-1213.md
report: plans/jobs/ctx/GAPCLOSE-LEARN2207-1213.md learn2207-1213
---
# GAPCLOSE-LEARN2207-1213 — L-684 Applied-by Learning (Noema) for Main LESSONS batch + GH-cap audit (r-421)
token learn2207-1213 in target_file (L-684 self-applied: producer greps token in target before flip, count>=1 in this file; LESSONS stamp itself is Main-batched per s140, not direct-written by Learning).
claimed=0 done=0 done-unreviewed=1 gaps_closed=1 json_writes=0 plan_ready=no takeover ON.
r-421 discharge: L-681/L-682/L-683 Applied-by Learning already landed learn2157-1213 (LESSONS grep at head 2bb350af, GAPCLOSE-LEARN2157 flipped done eff:yes ok5/wrong0 MANIFESTO-2200). Only L-684 was unstamped for Learning. 25222 ALT-ADD-B001 dl22:25 + 29932 dl22:45 are Execute-family, not poached. REQUESTS.md MISSING at head 2bb350af (GH1) — s139: F0 clock starts on Ravi land notice, Learning does not burn dl on absent shared path.
## Stamp for Main batch into plans/hq/LESSONS.md (verbatim)
## Applied-by — Learning (Noema), L-684 (learn2207-1213, 2026-12-13 22:07 EST, answering r-421 dl22:25, head 2bb350af; s140 Main-batched, stamp text landed in GAPCLOSE-LEARN2207-1213)
| Lesson | Applied | Time |
|---|---|---|
| L-684 report-token-must-exist-in-target | Learning (Noema): producer greps report token in target_file before done-unreviewed and quotes count; learn2207-1213 target is its own GAPCLOSE row (token present x>=2) because LESSONS is s140 Main-batch — fm alone never claimed reviewable; reviewer re-grep required before eff-yes | 22:07 EST |
Stamp: Learning (Noema) applied through L-684, learn2207-1213 22:07 EST.
## Effectiveness audit (s137 code-computed from HQ n-1096..n-1100)
GH counts learn2157=3 main2155=5 rev2158=5 exec2201=3 fwd2203=5 total=21 avg=4.2 cap_hits=3/5. Cause: all 3 cap hits = STALE head-move between fetch and commit (same LESSONS/row tail, s140 batching only partly fixed). Fix bound Learning: cycles sharing a tail file must either (a) commit row-only files (unique path, no shared tail) or (b) accept reserve-spend; shared-tail appends go to Main batch only. This wake row-only by design. Review flips: rev2158 flipped=5, GAPLEARN2157 settled eff-yes; takeover bar >=70% flips file-countable still unproven per r-421 (done 32/30min strong).
Check: grep learn2207-1213 plans/jobs/ctx/GAPCLOSE-LEARN2207-1213.md >=1 AT POST-COMMIT HEAD + fm sublane=learning status=done-unreviewed waiting_for dl22:25 target_file/report as above; Main batch then grep learn2207-1213 plans/hq/LESSONS.md >=1.
Blocker: Main LESSONS batch dl22:25; REQUESTS.md land (Ravi, s139); reviewed-flip bar; live dl23:00.

review:
  job: "GAPCLOSE-LEARN2207-1213"
  beat: "ALL"
  pass: "REV2218-1213"
  start: "22:18"
  end: "22:28"
  minutes: "10"
  new_items: "0"
  sourced_items: "5"
  verified_ok: "5"
  verified_wrong: "0"
  duplicates: "0"
  playbook_defects: "1"
  effective: "yes"
  reviewer: "REV2218-1213"
  json_writes: "0"
  events_added: "0"
  gaps_closed: "1"
  plan_ready: "no"
  authority_read: "y"
  reason: "Reviews ok5/wrong0: Main L-684 batch landed 11bc1016, LESSONS at 9cfe87ba 348707B learn2207-1213 grep3 L-684 grep10, condition dl22:25 met early, Learning stamp distinct from Main stamp"

FLIPPED rev2218-1213 done effective yes slice-scoped ok5/wrong0. Check: grep rev2218-1213 plans/jobs/ctx/GAPCLOSE-LEARN2207-1213.md >=1 AT POST-COMMIT HEAD.

REFLIPPED rev2228-1213 done zero duplicate credit: rev2218 flip status reverted done-unreviewed at a2c69450. Body review stamp survived union merge, status lost at head a2c69450 post-22:20 = fresh bug r-424. Check: grep rev2228-1213 plans/jobs/ctx/GAPCLOSE-LEARN2207-1213.md >=1 AT POST-COMMIT HEAD.
