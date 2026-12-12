---
beat: B043
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B043-AUDIO-RAVI
updated: "2026-12-11 22:41 EST"
---

# B043-AUDIO-RAVI prep (queue-only, ZERO GitHub until 2026-12-11 22:48 EST)

Sources read as plain text only: `hidden_files/queue-2238/B043-planready.md` and stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B043.md` (frontmatter `updated: "2026-12-11 15:39"`, plus 21:27 review). Local queue = shared 2026-12-11 22:50 EST batch, awaiting Ravi review to `muse/sz-jobs` in `plans/context/B043.md` + job frontmatter. No git/GitHub/script run. Not done, not verified, not plan_ready.

## Claims (max 3)

1. **Exact line and only named clip.** B043.md narration: `"text": "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed.", "take": "workshop/voice/cutter.wav", "take_words": "take-relative: cutter 0.31, coast 1.27, houseboat 3.67, size 4.27, history 4.85, speed 5.95 (seed 8651)", "take_src": "workshop/voice/takes.json name=cutter"` — src: `review/spec.json beats.43; workshop/HANDOFF.md L20 (4:30.71)`. Assets line: `**assets_available[0]**: path: workshop/voice/cutter.wav; kind: voice (Hadi clone)`. Queue audit restates: `only Hadi clone named` / `No Ravi voice clip named anywhere in file`.
2. **Ravi clip missing — evidence.** No Ravi-voice path, take name, seed, or word timings for this line appear in either source file; the sole voice asset is the Hadi-clone `workshop/voice/cutter.wav` above, and `chatgpt_sources[2]` likewise lists only `path: workshop/voice/cutter.wav; what: clone take`. In RAVI ONLY mode (zero Hadi clone, zero any other voice) building with `cutter.wav` is a hard FAIL, not a rough/conditional pass. Note the open wording conflict must not be silently resolved here: narration says `history`, while B043.md flags `computer/Direction-section-transcript.txt L19 says the pair "came close on size, age, and speed"` — generate for the exact `history` line above unless Ravi/Hadi rule otherwise in shared HQ.
3. **Generation/identification spec + pass/fail (execute only after 22:48 EST, within token limits).** First search shared `muse/sz-jobs` (one contents fetch per wave, reuse) for an existing Ravi-voice take of the exact line; if none, generate one Ravi-voice take of exactly: "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed." Record in shared `plans/context/B043.md`: clip path, voice identity = Ravi, generation/identification source, seed/settings if generated, duration, and take-relative word timings at minimum for cutter/coast/houseboat/size/history/speed (strip highlight timing keys off size/history/speed); mark `workshop/voice/cutter.wav` superseded for Ravi-only (do not delete it). PASS only if: (a) clip exists in shared space and is audibly Ravi voice with zero Hadi-clone/other voice, (b) spoken words match the exact line word-for-word including `history`, (c) word timings are recorded from the actual Ravi clip (not copied from the Hadi-clone timings above), (d) result is pushed in one batched ref update per r-040/r-043. FAIL if any of: clip local-only, voice identity unconfirmed or non-Ravi, wording differs, timings copied/unmeasured, or `cutter.wav` remains the named take for Ravi-only. Reviewer ≠ owner: Ravi (or a non-Noema reviewer) audits clip identity + timings before any verified/plan_ready flip; owner:noema cannot self-review.

plan_ready: no. verified: 0. gaps_closed: 0. duplicates: 0. Status remains queued-NOT-DONE-until-shared.
