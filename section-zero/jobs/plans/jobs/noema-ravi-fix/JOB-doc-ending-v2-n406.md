---
id: N-406
row: DOC-ENDING-V2
beat: B108-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:34 EST"
attempts: 1
report: JOB-doc-ending-v2-n406.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:31"
end: "17:34"
branch: muse/sz-jobs
---

# N-406 DOC ending packet v2 — fixes N-397 (runtime/wording/finish criteria; decides nothing)

ARC: ending setup → prediction named → step back out. Supersedes N-388 as decision index only; sources N-368/N-369, `endings/{A-extended-default,B-attention-first,C-short,morning-decision-pack-v2}.md`. Read-only, no code/player. **No pick, no recommendation.** Inline caveat (N-397 claim 3): "zero picture" = placed fragment `nodes:{} signals:{} cues:{} tracks:{}` only; `muse/sz-b108-109` (J0226, paused) picture is unverified, verify range 806.6–829.7 stale vs placed clock 813.184–836.258.

## Comparable runtime vs 15:00 cap (900s; estimates, not measured — N-397 claim 2 fix)
From morning-decision-pack-v2 (slate baseline, two overlap readings; 3.1 w/s estimate): A extended 115.8s → 903.1s/910.2s ≈15:03/15:10, **over cap both readings**; A-TRIM (−17.3s est.) → 885.8s/892.9s ≈14:46/14:53, under both, stricter margin 7.1s. B 91.2s → 878.5s/889.9s ≈14:38/14:50 under. C 39.2s → 826.5s/849.7s ≈13:46/14:10 under. Placed default-proposal: B108 813.184–822.778 + B109 822.778–836.258 = ends 13:56.3 on J0118 clock, but three clocks disagree (J0125 −6.547s, J0107 −10.49s; N-369 claim 3), so no cap verdict until Ravi names authoritative clock and re-sums measured clips. Final cap check = placed measured re-sum for whichever option wins.

## Exact wording (quoted; placed = as quoted in N-368/N-369, ellipsis in source)
- **Placed:** B108 "So a word's direction is never quite pure… how much of every earlier word each new word should carry" (Ravi 813.284–822.278); B109 prediction-named + step-back-out, Ravi placeholder 822.878–833.358, no Hadi take. Full placed text lives in JSON/`B108.md`/`B109.md`, not reproduced verbatim in N-368/N-369 — read there before ratifying.
- **A:** B108a "How does the model know which neighbours matter? Each new word looks back at the words before it and asks, in effect: what do I need from you?" B108b "Every earlier word answers with a label of what it offers. Where the question and the label match well, the connection grows strong; where they match poorly, it stays faint." B108c "Those strengths are then shared out, so they add up to one whole. In this made-up example, the word meet might carry most of the weight, and the word at only a little." B108d "What actually travels along each thread is a contribution from that earlier word. Bank keeps its own starting direction, then mixes in those contributions, and lands somewhere new: bank, here, by the river." B108e "And the model does this many times over, with many different questions at once: who is acting, what is near what, what is likely to come next. That whole learned way of looking back is called attention." B109a "It learned those questions, labels, and contributions the same way it learned everything else: by getting a little better, again and again, at predicting the next word." B109b "Words became numbers. Numbers became directions. And now context can bend a direction toward the meaning it needs. To see how the prediction itself is learned, let's step back out of the computer." (A-TRIM rewords B109b and cuts elsewhere — see pack §2.)
- **B:** B108a "So each word is doing two jobs at once: it carries a meaning of its own, and it listens to the words that came before it." B108b "It listens unevenly. A word asks a learned question; earlier words offer learned labels; the best matches get the strongest connections, and the strengths are shared out to make one whole." B108c "Then a contribution travels down each connection, and the word's direction becomes a mixture: part itself, part everything it chose to listen to." B108d "Many such listenings run side by side, asking different questions, layer after layer. Together, they are attention: the model's learned way of deciding what context to carry." B109a "None of those questions was written by hand. They were learned, a little better each time, by predicting the next word and correcting the miss." B109b "That is how a direction can hold a word, a sentence, and soon a whole story. Now let's step back out of the computer, and watch the prediction being learned."
- **C:** B108 "The neighbours did that. Each word looks back, weighs which earlier words matter most, and mixes in a contribution from each. That learned looking-back is attention." B109 "It learned to do it by predicting the next word, a little better again and again. To see how, let's step back out of the computer."

## Finish criteria — explicit lines before PLAN (N-397 claim 3 fix; none decided here)
Hadi: (1) pick A/A-TRIM/B/C/placed + ratify/reword wording; (2) voice mode — Ravi-only vs Hadi take (B109 now Ravi placeholder, zero Hadi take; Ravi-only = zero non-Ravi clips, hard fail otherwise); (3) threads-only vs 13-arrow local-space staging + sentence order visible; (4) default-if-no-pick (placed-as-default? C? nothing ships?) — currently unstated. Hadi/Ravi: (5) exit shot source plate/move (B048 rhyme vs cut move, CUT-FLOOR), end pose acceptance (workshop plate, arrows-to-desk-map per A doc), music settle (A doc: 1.5–2s music-carried settle; C doc: music settle — neither placed), caption state (`on_screen_text:[]` placed; captions unwired). Ravi blockers: B108 ID collision with parked U09, authoritative clock + word cues, J0226 re-key/verify, P096 "no fragment exists" correction.

3 load-bearing claims, 0 duplicates:
1. Runtime is now comparable: A untrimmed breaches cap under both readings, A-TRIM/B/C/placed-clock-end are under on estimates — but every total is estimate/clock-dependent, so cap compliance is unproven until measured re-sum on one authoritative clock.
2. Wording is now judgeable by ear for A/B/C (full quotes above); placed wording is still only ellipsis-quoted in sources, so ratification must read JSON/context verbatim — packet alone insufficient for placed.
3. Finish is undefined until lines (1)–(5) are answered; the sharpest undefined item is default-if-no-pick plus voice mode, since placed Ravi placeholder silently becomes the ending if nobody rules.

Gaps: Hadi pick/voice/default rulings, authoritative clock, measured cues, branch picture verification, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-406,B108-B109,DOC,17:31,17:34,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
