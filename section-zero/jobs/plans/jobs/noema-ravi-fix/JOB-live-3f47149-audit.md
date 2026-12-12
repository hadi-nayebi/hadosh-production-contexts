---
id: JOB-live-3f47149-audit
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:18"
end: "?"
branch: ?
---

# JOB-live-3f47149-audit — live Ravi-only audit

## Pending
Audit live `muse/section-zero-polish@3f47149` Ravi-only: root order/strict, every narration clip `voices.ravi` count, B011–B031 wording (B015/B027/B030), duration/playUntil, validator on live files. Exact PASS/FAIL. 5-min cap, started 2026-12-11 10:18 EST.

## Observe (context)
- Prior live v86 `3a2e836`: 21/41 non-Ravi B011–B031, root fallback `[ravi,hadi,previous]`. Noema v4 package (strict `["ravi"]`, slot-fit takes, pulses/chips/captions) sent HQ n-015…n-019, Ravi silent since r-011 09:16.
- Live head confirmed via list_commits: `3f47149ec0d66f0e0de66fd8f50cce21f7413851`, 2026-12-11T15:04:16Z, "P051: value vs direction lines B011–B031 (B027 arrows/direction, B030 alike in size+history), Ravi voice for iterated part, temporary fade at 4:14. Reviews R-V12a/b/c pass; R-V12d (B015 quoted 'twice' token missing) is a follow-up job. 32 paths from muse/sz-values-voice12@3193e3b; no compiler files."
- Fetched live root + 7 fragments via GitHub connector (b021-025 via its returned download URL at exact SHA, 1,154,514 B). Short SHA alone does not resolve as ref; branch ref used after head confirmation.

## Plan
Parse root voice_modes/duration/playUntil; enumerate every clip with `voices` in fragments; count proven Ravi vs non-Ravi; read `written.narration` B011–B031; run `validate_ravi_zero.py` on live root + each fragment.

## Execute / evidence
- Root `voice_modes.modes.ravi = {label:"Ravi only", order:["ravi","hadi","previous"], expect:"ravi"}` — **no `strict` field, order NOT `["ravi"]`**. Mixed order `["hadi","ravi","previous"]`.
- Clips: **41 narration clips, 41 with `voices.ravi` non-null, 0 non-Ravi/unknown.** B011–B014, B016–B026, B028–B029, B031: `voices:{hadi_held:<old>, ravi:{asset:ravi-b0xx,time,gain:0.871,fades}, previous:null}` (hadi_held does not match mixed `hadi`, so mixed also falls to Ravi there). B015/B027/B030: `voices:{hadi:null, ravi:ravi-b0xx, previous:null}`, asset=ravi. B001–B010, B032–B035 unchanged Ravi present.
- Validator on live files: root `RAVI-ZERO: 41/41 narration clips proven Ravi, 0 non-Ravi/unknown, 0 fail lines — PASS exit 0`. Fragments: 6/6, 4/4, 5/5, 5/5, 5/5, 6/6, 10/10 PASS.
- Wording B011–B031 `written.narration` read all 21 beats (see audit output): value-vs-direction iteration present throughout (e.g. B013 twice-yacht, B019 one aspect, B025 runabout, B026 size+history).
  - B015: `We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words.` Slot 75.037–80.986. (Commit flags R-V12d: quoted 'twice' picture token missing — narration has it, picture follow-up.)
  - B027 expanded IN film: `Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value.` Slot 168.246–178.456 (10.21s, was 3.265s sub-slot).
  - B030 expanded IN film: `With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history.` Slot 196.432–205.059 (8.63s).
  - No `written.caption` field in live fragments (caption=None all beats) — Noema v4 caption fix NOT integrated.
- Duration/playUntil: root `duration=254.171`, `integration.playUntil=254.171` (4:14.171; was 240.952 at cut). Temporary fade at 4:14 per commit.

## Verify — exact PASS/FAIL
- PASS identity-zero in practice: every clip has Ravi, Ravi-only order picks `ravi` first, validator 41/41 zero on live files.
- FAIL fail-closed strictness: root order still `[ravi,hadi,previous]`, no `strict:true`, no compiler files in commit — a future missing-Ravi clip would silently fall back to clone again. Noema v4 strict root/audio.js NOT integrated.
- PASS B027/B030 expanded wording now in film with lengthened slots; duration extended to 254.171.
- FAIL/open: B015 'twice' picture token (R-V12d, per commit); captions field absent; in-player listen by Hadi still final gate (not done in this audit); pulses/chips/labels from v4 not checked here and commit says no compiler files / 32 paths from sz-values-voice12, so v4 package as such was not integrated — Ravi built equivalent voice fix his way.

## Condense
Live Ravi-only is zero by data (41/41), not by strictness. Remaining exact ask to Ravi: set order `["ravi"]` + strict fail-closed so zero cannot regress; B015 token; caption wiring. Lesson: validator identity PASS ≠ fail-closed PASS — audit both.
