---
id: N-421
row: DOC-VOICE-MODE
beat: B083-B107
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-voice-mode-n421.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-421 DOC voice_mode normalisation inventory — the 14 hadi-variant lines (read-only grep/read, no code run)

ARC: language-space/translation→prediction tail (B083–B107); inventory only, no JSON written, no voice claimed heard. Source: the 7 paired fragments in `~/workspace/section-zero/sz-jobs/section-zero/jobs/jobs/` (`J0125-p086v082/frag_new/` vs `J0118-values-merge/work128/sc/section-zero/`, same names), extending N-412 claim 3 / N-407 §1 (prose `voice_mode` banned as selection). Max 3 claims, 0 duplicates. Never self-review; reviewer ravi pending-review.

1. **The 14 beats, by file (identical list in both copies):** `b083-086a`: B083, B084, B085 (3); `b086b-087`: B087 (1); `b088-092b`: B088, B089, B092 (3); `b093-094d`: B093 (1); `b094e-094j`: none (0); `b095-099`: B095, B096, B097 (3); `b102-107`: B102, B106, B107 (3). Total 14, each `id: voice-bNNN` with `voice_mode: "ravi (hadi take exists, see beat audio.voice; P063 adds the hadi variant)"`; the other 24 of 38 beats already read plain `"ravi"`. Normalisation is therefore a 14-line text replacement to the enum `"ravi"` in whichever copy Ravi signs — no beat needs a new value invented, and the 24 plain lines are the target form already in-file.
2. **The prose contradicts the lock it sits on — normalising loses no selection data.** In frag_new every one of the 14 carries `voices: {hadi: null, ravi: "ravi-bNNN", previous: null}` directly under the variant-advertising prose (spot-read B083–B085, B102, B106, B107; N-412 key census: `voices/hadi/previous/ravi` ×38). So "hadi take exists / P063 adds the hadi variant" describes a variant the structured fields explicitly null out: if any selector/audit greps `voice_mode` prose, it sees a hadi variant that `voices` denies — exactly the Ravi-only ambiguity N-407 bans. Decision: replace prose with `"ravi"` in the same change that signs copy/clock; keep any hadi-take provenance in `why`/manifest, never in a selectable field. J0118 has the same 14 prose lines without the `voices` blocks, so signing J0118 instead does not dodge the edit.
3. **Scope trap: 14 is the B083–B107 count, not the film count — do not close normalisation on these 14.** The same J0118 tree carries the identical hadi-variant string earlier: b046-050 ×5, b051-055 ×4, b056-060 ×5, b061-065 ×5, b066-072 ×5, b073-077 ×5, b078-082 ×5 = 34 more (48 total in that tree; b006-010/b036-045/b082a-082d ×0). A normalisation job scoped to the frag_new 14 would leave 34 prose variants live in the earlier beats and falsely report the hazard closed. Decision for Ravi: normalisation scope = every fragment in the signed tree (grep `hadi take exists` → 0 as acceptance), sequenced with the copy/clock ruling, not a frag_new-only patch.

Gaps: live/signed tree still unnamed by Ravi (inventory covers frag_new + J0118 local copies only, not live root); whether any selector actually reads `voice_mode` prose unread here; earlier-beat 34 not beat-listed in this pass. plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-421,B083-B107,DOC,17:33,17:36,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
