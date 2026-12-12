---
id: N-472
beat: B033
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
branch: muse/sz-jobs
arc: unsourced-in-primary-read
---

# N-472 CODE observe B033 (read-only text, no code run)

Preflight PARTIAL PASS, not SKIP: read sz-jobs `plans/context/B033.md` (sources_read: 0, gaps_open: 3, plan_ready: no) and plan `jobs/B031-035.md` B033 rows as text. Fragment `b031-035.json` NOT present locally (find returned none) — live fragment/root unconfirmed; Ravi must confirm on live head. Dedup vs W job N-250 (photo.png correction, no glaze script, withhold answer pair) — claims below are distinct.

## 3 load-bearing claims (0 duplicates)
1. **Beat ships with a 2.7s hole.** Plan B031-035.md:15,42: B033 209.878–219.745, hole 212.20–214.91 where Doc line "Now, back to the tray." belongs; no clean take placed, and `B033b_back-to-the-tray.wav` is misnamed (Vosk: contains "Can you spot…"). Fix job 10 BLOCKED until take is local (HQ m-muse-005 / Drive working/ unverified). Integrating as-is = 2.7s dead air mid-beat, exceeding the 0.6–1.2s sentence-gap standard the same plan enforces.
2. **B033 timing is coupled to B032's pacing fix, not independent.** Plan fix 10 (:92): re-placing voice-b032-02..05 shifts flash, print shrink, snapshot group and voice-b033-01 by +1.02s ("Keep" 212.05, flash 211.79), shrinking the hole to 1.7s; "Can you…" 214.91 and B034/B035 fixed. Any B033 retime/voice placement done before fix 10 lands will be wrong by ~1s; order jobs 9 → 10 as plan states.
3. **Voice identity / wording unprovable for Ravi-only.** B033.md narration "Let's keep that picture…" vs plan "Keep that picture for later." — text mismatch unresolved; plan :98 Doc #19 "word" instead of "arrow" needs new cloned-voice takes; :170 B032/B033 ChatGPT takes await Hadi ear check; :173 shutter clip is root audio owned by another worker. No voice_mode in primary read — Ravi-only zero cannot pass from CODE text; clip-level player audit required. One non-Ravi clip = hard FAIL.

gaps_closed: 0. plan_ready: no. reviewer: ravi, pending-review, never self-reviewed.

STATS: `N-472,B033,CODE,17:44,17:46,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,plan B031-035.md + B033.md (fragment b031-035.json absent locally)`
