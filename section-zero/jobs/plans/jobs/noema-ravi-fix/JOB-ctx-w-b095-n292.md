---
id: N-292
row: CTX-W-B095
beat: B095
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:16 EST"
attempts: 1
report: JOB-ctx-w-b095-n292.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:14"
end: "17:16"
branch: muse/sz-jobs
---

# N-292 W B095 primary observe

ARC: ARC-15 directions keep producing (phrases → sentences → paragraphs → books; B095–B10x), src: hadi-chat 2026-12-11 16:35 ARC-15; 13-arrow rule src: hadi-chat 2026-12-11 16:47 ARC-13ARROW (local views only — see claim 3).

Preflight (text only, no code run): W primary per `plans/context/SOURCE_MAP.md:26` is `grounded/takes/voice80–93` + `continuity/rel/story.py` — **not on this machine** (`assets-intake/` holds only computer/, glaze/, oned/); grounded read NOT faked. Reachable primary text read: ChatGPT doc transcript `jobs/J0057-wording-context/doc_transcript.txt:677-681`, cut table/defects `jobs/B087-107.md:65,86,108-109,188`, `final_script.json` B095 (12:43.1, dur 7.8 est>cut), `plans/context/B095.md` (narration raw src:none, not in live video, gaps W/C/H). B095 not retired (retired: B090/B091/B098/B100/B101/B103/B104, `B087-107.md:53`).

3 load-bearing claims, 0 duplicates vs B095.md:
1. **Two phrase groups → one sentence ray; the crossing is the new information.** Doc transcript Beat 095 (10:27.833–10:35.567): reveal "The boat" and "crossed the lake" as separate phrase groups left, direction under each word then each phrase, both meet at a single sentence sphere + new plotted ray, plot kept right; scrutiny note: sphere count can lose the action — reader must still see "crossed the lake" as new. Decision: PLAN pulses "crossed/lake" and the meeting point, not every word equally; sentence ray must visibly differ from the boat-only ray (event carried, per narration "has to carry the crossing too").
2. **Cut picture is defective at exactly this beat — do not copy it.** `B087-107.md` D10: B095–B096 7–9 tiny direction spheres at once, arrows ≈1px, none linked to plot (>4 new elements, phone-unreadable); D11: full narrated sentences printed on cards (redundancy). Cap is ≤3 new elements at once (`:188`). Decision: word-level spheres from the doc recipe must be reduced/staged (phrase directions + sentence sphere), and the full sentence must not be printed as a card while narrated — phrase groups only. This overrides literal doc-transcript staging where they conflict; flag for Ravi, not silently resolved.
3. **Timing/registration: tighten, and the ray must persist into B096–B097.** Cut B095 = 7.73s (`B087-107.md:65`, target 7.0; doc span 7.734s agrees); final_script 7.8 est>cut — placed Ravi onsets still unmeasured, do not plan pulses off est. Checked grounded timings cited in `plans/context/B082.md` (grounded.timing.json:1125, primary unreachable here): voice_start 0.54, last word ends 6.74, boundary gaps lake.→Now 0.48s, something.→A 0.60s — natural pulse points for phrase-meet and sentence-ray land. Exit state: same crossing/ray registered so B096 can add "before dawn to bring the keeper home" onto it and B097 can fold three sentences into a paragraph direction (ARC-15); no re-layout. ARC-13ARROW does not force 13 spheres here — this is language/sentence space, not a 13-arrow local view; forcing it would worsen D10.

Gaps: grounded/ + continuity/rel primary unreachable on this machine (W intake partially unread, not faked), placed Ravi onsets unmeasured, C cut frames unkeyed (B095.md gaps[1]), live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-292,B095,W,17:14,17:16,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
