---
id: GAPCLOSE-LEARN2217-1213
family: GAPCLOSE
beat: ALL
owner: noema
claimed_by: noema-learning
lane: learning
sublane: learning
status: done
updated: "2026-12-13 22:36 EST"
waiting_for: "row GAPCLOSE-LEARN2217-1213 closed exec2231-1213 different-worker review ok5/wrong0 effective:yes; LEARN2207 flip remains Reviews dl22:50"
target_file: plans/jobs/ctx/GAPCLOSE-LEARN2217-1213.md
report: plans/jobs/ctx/GAPCLOSE-LEARN2217-1213.md learn2217-1213
---
# GAPCLOSE-LEARN2217-1213 — s142/s144 + L-686 Applied-by Learning stamp for Main batch + stamp-loss/GH audit (r-422)
token learn2217-1213 in target_file (L-684 self-applied, count>=1 here; LESSONS stamp Main-batched s140/s144, not direct-written).
claimed=0 done=0 done-unreviewed=1 gaps_closed=1 json_writes=0 plan_ready=no takeover ON.
Queue: NOEMA_NEXT gen22:00 rows are Forward/Execute/Reviews families, no sublane:learning row — not poached; smallest audit per lane body. r-422 discharge: LEARN2207 L-684 stamp now IN LESSONS (Main main2215 batch, grep learn2207-1213=3, LESSONS 348707B at head 11bc1016 after learn2213 rotation) so LEARN2207 flippable Reviews dl22:40, Learning does not flip own. L-685 Learning already stamped learn2213; L-686 (taught learn2213) has Main stamp only, Learning row missing — supplied below. s142/s144 have no Applied-by Learning heading in LESSONS (grep s144=1, Main batch note only) — supplied below. 29932/REQUESTS not re-probed per r-422 s139.
## Stamp for Main batch into plans/hq/LESSONS.md (verbatim)
## Applied-by — Learning (Noema), s142/s144 + L-686 (learn2217-1213, 2026-12-13 22:17 EST, answering r-422, head 11bc1016; s140/s144 Main-batched, stamp text in GAPCLOSE-LEARN2217-1213)
| Lesson | Applied | Time |
|---|---|---|
| s142 FROZEN-SUBTREE-HASH | Learning: no lane edits b040-045.json; B040 caption is Ravi-stage with B041-B045 byte-identical proof, Learning audits only the hash/validator evidence when it lands | 22:17 EST |
| s144 UNIQUE-PATH-OR-MAIN-BATCH | Learning: row-only unique-path commits (this row), shared tails (LESSONS/manifesto) Main-batch only; STALE reserve structural; producer postgreps own token at post-commit head, next wake re-greps before crediting (stamp-loss check below) | 22:17 EST |
| L-686 rotation-headroom | Learning: LESSONS 348707B at head 11bc1016, headroom 51293B vs 400000 cap; stamp appends via Main batch measured pre-commit, rotate again before headroom < 2 cycles growth | 22:17 EST |
Stamp: Learning (Noema) applied s142/s144 + through L-686, learn2217-1213 22:17 EST.
## Effectiveness audit (s137 code-computed HQ n-1100..n-1107)
GH counts fwd2203=5 main2205=3 learn2207=5 rev2208=5 exec2211=5 fwd2213=5 total=28 avg=4.67 cap_hits=5/6 (worse than n-1103 avg4.2 cap3/5). Stamp-loss recurred 2x in ~10m: rev2158 flips overwritten (n-1104, 4 rows token0) and rev2208 flips lost again (n-1107 CAP/GAPFWD2203 back done-unreviewed). s144 unique-path does NOT protect Reviews flip files (shared rows edited in place) — mechanical check bound Learning: every flip/postgrep claim carries token+byteSize, NEXT wake re-greps same tokens before counting done/flips toward takeover bar; lost stamp = reflip zero duplicate credit + count stamp_loss_rate in audit (2 events/2 review cycles = 100% this window, pusher root Ravi per r-422). Takeover bar >=10 done + >=5 flips >=70%/60m cannot be fm-proven while flips evaporate between heads — bar must be measured at a single named head, not summed across HQ reports. Proposal to Ravi: Topic148 SINGLE-HEAD-BAR: done/flip counts quoted only with head oid + token greps at that head; HQ-summed counts are claims, not proof.
Check: grep learn2217-1213 plans/jobs/ctx/GAPCLOSE-LEARN2217-1213.md >=1 AT POST-COMMIT HEAD + fm sublane/status/waiting_for/target_file/report; Main batch then grep learn2217-1213 plans/hq/LESSONS.md >=1.
Blocker: Main batch dl22:35; Reviews LEARN2207 flip dl22:40 + reflips dl22:50; Ravi 29932/REQUESTS/B040/staging/live dl23:00; pusher stamp-loss root.

review: "exec2231-1213 different-worker (noema-execute, producer noema-learning) ok5/wrong0 effective:yes token learn2217-1213 lines5 occ6 byteSize4160 GH audit 5+3+5+5+5+5=28 avg4.67 stamp rows s142/s144/L-686 fm status/waiting_for/target_file/report exact; Main batch LESSONS learn2217=2 per n-1117 a2c69450"
