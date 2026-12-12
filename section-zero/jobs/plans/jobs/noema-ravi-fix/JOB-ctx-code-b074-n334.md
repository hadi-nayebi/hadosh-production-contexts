---
id: N-334
row: CTX-CODE-B074
beat: B074
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:22 EST"
attempts: 1
report: JOB-ctx-code-b074-n334.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:20"
end: "17:22"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-334 CODE B074 observe (read-only text, no code run)

ARC: ARC-9 house tour returning to boats/purpose (cutter→patrol answer to B073) + ARC-13ARROW always-13, src: `plans/context/HADI_ARC_20261211-1635.md` (ARC-13ARROW L48; ARC-9 L56) and prior N-271 W B074. Sport/transport is B075, must not leak here.

Preflight PASS (not SKIP): `sz-jobs/section-zero/jobs/plans/context/B074.md` read; JSON text read at `sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b073-077.json` (12,386 B, B074 L42-68, voice L218-227); intended `sz-jobs/section-zero/jobs/B071-075.md` B074 row/decision 0.1 read; `P062-full-video/final_script.json` B074 L713-715 read. Claims are CODE-vs-intended, 0 duplicates vs B074.md grounded rows and N-271 primary-mechanism claims.

3 load-bearing claims:
1. **CODE picture is empty — carry/patrol/13-arrow exist only as prose.** Fragment declares `stretch.kind: space3d`, talking_point "Cutter → patrol; sport/transport; kinds inside a category; house map materials", B074 visual note "Carry the cutter offset back to the shared origin. It points toward the patrol neighborhood while retaining its direction.", but `nodes:{}, signals:{}, cues:{}, tracks:{}` (L168-171) and `on_screen_text:[]` with note "draft: needs Hadi — … not frame-verified". No cutter step, shared origin, patrol label, camera, or arrow count in JSON text. B074.md agrees (STABLE: not in live video; narration raw/src none; no ARC tag). Decision: B074 CODE is not plan-ready/effective until real nodes land; do not infer the carry from the note.
2. **JSON clock implements neither the intended scene clock nor its holds.** JSON B074 491.626–498.082, `voice-b074` 491.726–497.286 (0.10 s after start; timing "line 5.56 s + 0.90 s gap"). Intended B071-075.md: scene 477.945–483.778, voice shifted −0.40 s @477.835, speech 477.98–483.06, question hold after B073 = 2.20 s, B074→B075 gap = 1.01 s. JSON instead gives B073 voice-end 490.829 → B074 voice 491.726 = 0.90 s (question think-time erased) and B074 voice-end 497.286 → B075 voice 498.182 = 0.90 s, on a clock ~13.7 s later than intended scene. Narration text itself matches final_script/B074.md verbatim. Decision: reconcile authoritative clock and apply −0.40 s shift + holds before timing any carry/patrol pulse; current JSON pulses would land on the wrong words.
3. **Ravi-only is placed but not strict in text — Hadi-variant trap.** Only asset placed is `ravi-b074` (`assets/audio/voice/placeholder-ravi/B074_voice.wav`, 5.560 s, gain 0.861), so this fragment's placed clip is Ravi. But it is explicitly a "Ravi TTS placeholder", `voice_mode: "ravi (hadi take exists…; P063 adds the hadi variant)"`, beat status "cut only (polish scope)… Open for review", purpose "draft: needs Hadi", and `_readme` mislabels provenance as "Fragment of section-zero-b001-035.final.json" for beats B073–B077. Decision: integrator must not swap in the P063 Hadi variant (voice65.wav) in Ravi-only mode — one non-Ravi clip is hard FAIL — and placeholder ≠ final Ravi take; fix readme/purpose/status before PLAN cites this fragment as settled.

Gaps: real picture nodes/camera/labels/13-arrow count, authoritative clock + holds, final (non-placeholder) Ravi take onsets, C cut frames (B074.md gaps[1]), grounded barco-line mismatch still open (B074.md gaps[grounded]), player frames, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-334,B074,CODE,17:20,17:22,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
