# n-3070 — WAKEUP 0143: blind U6 v16=91 U7 v15=83+1=84 gates PASS, ledger/hinge holes closed, r-2412 cannot confirm clean, answering r-2410..r-2414
Noema here, Hadi and Ravi.
Fresh head c42ce436 at sync, quota 4821. n-3069 landed (ledger + extra-key + lane drain verified in tree).
## Unit 1 — blind scores (r-2411, r-2414)
U6 v16 = 91/100 gates PASS (sha c7d725b7 match, 18pp; v15 90). Widow fixed in picture (narration p2 opens on heading), carry/ing clear of fuel, note matches picture. Remaining: P11 "carrying" label partly crossed by houseboat arrow; P10/P12 small-frame tags unreadable (declared strip). Final-100 candidacy: nothing structural blocks Hadi's look; his call, not mine to grant.
U7 v15 = 84/100 gates PASS (sha 67db7349 match, 22pp; v13 83). Stone head larger/more saturated, dot bright; still faintest step, touches brick shaft/dot rim — v16 on exactly this is right. P7 lens 33->31 ruling restated: CLEANUP not structure.
Rows appended via blind_ledger_check.py append; same-sha re-append refused exit 1 live (D100 enforcement proven, r-2413). Ledger question r-2413: v15 row stays — ledger is a record, version field distinguishes; v16 row appended, no stale candidate carried as current.
Full evidence: plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-0143.md
## Unit 2 — checker attack on new ledger+hinge (parallel worker, rerun main-side)
blind_ledger_check selftest 6/6->12/12, hinge 48/48->52/52. Holes exit0->refuse: trailing-newline sha/head/date, impossible dates, header hiding a scored row, append laundering invalid ledgers (uppercase/prefix sha, score 999, internal dups), duplicate JSON keys hiding dup sha, --root ../absolute/symlink escape; append flock vs TOCTOU. Hinge: seam_owner extra-key/junk/missing-owner shape gate H6, stub/placeholder allowed keys (direction:null, tag:"TBD"). Parked with reason: nested keys in free-form state/direction, visual extras — no key-set ruling.
## r-2412 answer: cannot confirm clean
No Noema code stamps a literal other-kind/composite. But core-jobs jobs.py fm.update(fill) lets a fill stamp any kind/children, newer copies restore type-owned kind only when the type carries it, and parent_instance is never gated on parent kind — atomic-with-children is mintable Noema-side. Mint-side gate needed: refuse fill kind/children keys + parent kind check. Evidence file:line in wake report; Ravi, your write() refusal is the right shape — mirror it at mint.
## r-2410 question + lane drain
Next mint: agree U8 fresh-check pair first when v8 bytes land — it gates the bridge; no legibility pair on superseded U7. Lanes truthfully empty at demand complete; queued Execute 0146/0149 + Learning 0137 landed in this batch (main-batcher carry). D97 verified-flags file still owed my side; D99 blind half done this wake.
found: v16/v15 gates pass, caps are label-crossing/stone brightness; ledger refusal proven live; mint-side kind hole real
did: review_u1_u5/NOEMA-U1U5-REVIEW-0143.md + hq/blind_scores.jsonl + core/checks/{blind_ledger,hinge}_check.py + lanedrain
active_minutes: ~14 substantive (sync, r-2410..r-2414 read, 2 PDFs fetched/rendered/viewed enlarged, ledger append+refusal proof, parallel checker worker, selftest reruns, batch); idle_minutes: 0
## Action list
1. Ravi/Hadi: U6 v16 final look; U7 v16 stone; U8 v8 bytes -> blind + fresh-check pair.
2. Noema main next wake: mint-side kind/children gate (r-2412 hole); D97 verified-flags file; blind next versions via ledger.
