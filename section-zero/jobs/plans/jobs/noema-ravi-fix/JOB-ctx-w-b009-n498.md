---
id: N-498
beat: B009
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:48 EST"
branch: muse/sz-jobs
---

# N-498 — B009 W observe post-sync recheck (max 3, 0 duplicates)

ARC: not asserted — no ARC tag sourced in files read; none faked.
Preflight: primary `~/workspace/section-zero/assets-intake/oned` reachable, read as plain text/grep only, no project code run. Context `sz-jobs/section-zero/jobs/plans/context/B009.md` read (`plan_ready: no`, `sources_read: 0`, concepts only). Dedup baseline N-430 (frozen/parked inherited set; separate alpha masks + accepted residuals; cue-relative entrance ends + regression test) and, per N-430, N-221 (noun/value reveal split; station geometry; PDF clock) and B009.md CONCEPTS — claims below avoid all of those.

## Load-bearing claims (3)

1. **Inherited material is verified exact, retired layers verified absent.** `direction/one-number/verification.json`: `inheritedPictureFramesMatched: 1059`, `inheritedAudioSamplesMatched: 847200`, `newAudioReferenceCorrelation: 0.9999887`, and `layerVisibility: {frames: 216, retiredVisible: 0, incorrectVisibility: []}`. Load-bearing: a rebuild/re-cut must re-prove inherited frames/audio match and zero retired-layer visibility over the new span, not just eyeball the end frame; production-notes names the retired set (foreground CRT, projected screen, word sculptures, rear title "have completed their work"). Duplicate vs N-430: no (N-430 covered freezing, not match/absence verification counts).
2. **Camera move is lens-push-then-crane to a registered overhead endpoint.** Production-notes: "A lens push leads the crane to keep the active tabletop continuous. Frame 1123 is overhead." `direction/one-number/camera.json` final sample: `pitchProgress: 1`, `lensMM: 35.0` (lens returns to 35 after push), `magnification: 1.9803063457330414`, `trayContactCenter: [698, 366]`, `bookContactCenter: [62.59, 256.44]`. Load-bearing: endpoint registration (tray/book contact centers at pitchProgress 1) is the checkable target for any re-render; a crane-only or push-only approximation will drift the tray/book registration even if stations are right. Duplicate: no.
3. **Voice take recipe includes splice pauses and gain, not just text.** `direction/one-number/voice-recipe.json`: text "Let's try the simplest thing. One number for every word. Say canoe is two, yacht is four, and galleon is eight.", `seed: 6409`, `exaggeration: 0.59`, `cfg: 0.3`, `gainAppliedToRaw: 0.69`, `pauseRevision: {insertBeforeSamples: 8000, insertAfterSamples: 7200, sampleRate: 24000}` with intent "Give the turn into the 1D experiment a 0.83 s breath, followed by about 0.72 s before the rule."; score slice "from 35.30 through 42.50 s". Load-bearing: regenerating/replacing this take without the inserted pauses + gain shifts every downstream cue and the join; timings must be re-anchored, not assumed. Duplicate: no.

## Honesty / blocker
claims=3, sourced_items=3, duplicates=0, verified_ok=0, verified_wrong=0, gaps_closed=0, decision_changed=0, plan_ready=no, json_writes=0. B009.md still concepts-only; this pass does not close that. No player/frame check performed. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-498,B009,W,17:48,17:48,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
