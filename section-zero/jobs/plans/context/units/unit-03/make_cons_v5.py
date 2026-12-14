#!/usr/bin/env python3
"""consolidation_v5.json + appendix_v5.json for Unit 3 v5, facts read from desc_v5.json (live v97 checks).
noema / fresh_check items are placeholders: build_pdf_u03_v5.py reads noema_status.json / fresh_status.json at build."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'desc_v5.json'))); P = D['panels']; B = D['beats']
diffs = {b: v['asr_vs_locked'] for b, v in B.items() if v['asr_vs_locked'] != ['exact']}
ov = D['overlaps']
ovs = '; '.join(f"{o['prev']}->{o['next']} files {o['file_overlap']:.2f} s, speech gap {o['speech_gap']:+.2f} s" for o in ov)
speech_ov = [o for o in ov if o['speech_gap'] is not None and o['speech_gap'] < 0]
b36 = B['B036']
U0, U1 = [p for p in P if p['panel'] == 2][0]['t0'], [p for p in P if p['panel'] == 31][0]['t1']
diff_txt = '; '.join(f"{b}: {', '.join(v)}" for b, v in diffs.items()) or 'none'
C = {
 "unit": "unit-03", "version": "v5",
 "eta_final_est": "now - only Hadi's 1% left",
 "cover_note": f"Visual STAMPED 00:10 · transcript LOCKED 20:28 · clock = live v97 (12f52f4b) mixed mode, Unit 3 {U0:.1f}-{U1:.1f} s · each image once",
 "items": [
  {"id": "frames", "label": "Frames from our own player", "weight": 15, "done": 1.0,
   "evidence": "30 panels = stamped panels_v2b frames (our player, staging; v3/v4 proofs); P30 = live v97 player frame 260.50 s (warm_png via render_slot, groundtruth/live_v97/07815.png); live frames 263.90 / 265.20 s checked for the P30 tail and P31."},
  {"id": "words", "label": "Balloon words exact (locked transcript)", "weight": 10, "done": 1.0,
   "evidence": "letters placed by code from TRANSCRIPT_LOCKED.md; transcript_check_v5.md: balloon text joined per beat == locked, 0 mismatches"},
  {"id": "fresh_check", "label": "Panels vs frames: 0 content, 0 look issues (fresh worker on v5)", "weight": 14, "done": 0.0, "evidence": "read from fresh_status.json at build"},
  {"id": "description", "label": "Every line: live spoken time + beat-local + what moves", "weight": 15, "done": 1.0,
   "evidence": f"desc_v5.json: 31 panels, every balloon word aligned to live ASR word times ({sum(int(p['matched'].split('/')[0]) for p in P)}/{sum(int(p['matched'].split('/')[1]) for p in P)} words), moves 31/31; P30 now = what live shows (frozen frame, then B035's slide returning the tag home), proposal only as a separate note (Noema P30 fix)."},
  {"id": "clock", "label": "One clock (live v97 mixed + beat-local)", "weight": 10, "done": 1.0,
   "evidence": "live v97 12f52f4b mixed mode = liveclock.json default voice per clip; beat starts from live fragments b021-025..b036-040; beat-local offsets per line so times survive the JSON re-compartment; no voices.ravi.time read."},
  {"id": "comic", "label": "Comic-style set (stamped)", "weight": 15, "done": 1.0,
   "evidence": "panels_v5 = stamped panels_v2b byte-for-byte for 30 panels (v4 storyboard emphasis on p23/p28 reverted = stamped visuals unchanged); P30 = live frame in the same frame-graded look (no proposal drawn on it)."},
  {"id": "collage", "label": "Final pages as a real comic collage, every image once", "weight": 10, "done": 1.0,
   "evidence": "6 collage pages, 31 panels, 31 distinct images (visual_gate pixel hash); P23 merged into P22, P28 into P27 (identical stamped held frames; 2 balloons each)."},
  {"id": "noema", "label": "Noema cross-check of merged PDF", "weight": 5, "done": 0.0, "evidence": "read from noema_status.json at build"},
  {"id": "transcript", "label": "Transcript independently checked", "weight": 5, "done": 1.0,
   "evidence": "desc_check_v1.md (row 9476) 44/44 sentences + transcript_check_v5.md (v5 balloons == locked) + Noema 33/33 balloons == locked"},
  {"id": "approval", "label": "Hadi's approval", "weight": 1, "done": 0.0, "evidence": "Hadi gives the last 1%"}
 ],
 "left": [
  "Hadi's last 1%: (a) B035.1 motion taste call (shimmer/glint/still PROPOSED, appendix 1; film today = frozen frame, then B035's slide returning the tag to its home spot); (b) P31 = stamped staging B036 frame; live's pre-lock B036 drop keeps the tag fan (frame 265.20 s) - keep stamped as the target (default) or swap",
  "FILM DEFECTS recorded for the main chat (not PDF items): " +
  (f"live audio != locked wording by ASR (two ASR runs agree: B025 Hadi clone drops 'And'; B026 clone says 'compare in both'; B032-05 heard 'Yeah' for 'Yet' - ear confirm; live B036 s1 exact). " if diffs else "live audio == locked wording by ASR in every Unit 3 beat. ") +
  (f"File overlaps (t0+dur > next t0): {len(ov)}, all in B032 (file tails {min(o['file_overlap'] for o in ov):.2f}-{max(o['file_overlap'] for o in ov):.2f} s)" + (f"; SPEECH overlaps: {len(speech_ov)}" if speech_ov else "; no speech overlap") + ". " if ov else "No clip overlaps. ") +
  "B032 speech gaps between its clips are only 0.03-0.26 s (B032-01->02 0.03 s); B032-05 'Yet both are boats' speech runs 0.33 s past B032's window end into B033 (228.98 vs 228.65 s). " +
  "B035 slide split by the B035.1 hold: the picture freezes 255.97-261.57 s mid-slide (speedboat tag right of home), then the rest of B035's move - the size slide returning - plays under 'perpendicular to both. Can you find it?': at 263.90 s the tag is back at its home spot left of the houseboat tag (frames 260.50/263.90 s; x 685 -> 636.8 px = P26/P27, fresh_check_v5). " +
  "Hadi clone takes owed for B035 and B035.1 (Ravi voice live)."
 ],
 "changes_title": "v4 → v5",
 "changes": [
  "Clock: every time is now live v97 (12f52f4b) mixed mode (was staging), each line also as a beat-local offset (BRIEF 16:12); ASR word times of the live clips.",
  "Show-once: P23 merged into P22 and P28 into P27 (identical stamped held frames; 2 balloons each, reading order) - Noema's NOEMA_XCHECK_U03.md flag; v4's p23/p28 emphasis (row 11956) reverted = stamped pictures unchanged.",
  "P30 (B035.1) = live held frame at 260.50 s; description says what live shows (frozen 255.97-261.57 s, then B035's size slide returning: tag back at its home spot by 263.90 s); the shimmer/glint proposal is a separate labelled note only (Noema P30 fix).",
  "P31 description = live (camera drop under way, tag fan kept, [6, 2]); stamped picture kept.",
  "Music: live join recorded = 208.2846 s (bar 59 -> 35, seam 0.60, 1-beat crossfade, under B030), replacing the old 225.93 s staging note.",
  "New page: live audio check per beat (clips, voice, speech span, beat-local onset, ASR vs locked, overlaps); B036 s1 hinge checked on the live take.",
  "Noema + fresh-check items read from noema_status.json / fresh_status.json (rebuild in one command)."
 ]
}
C['left_full'] = C['left']  # full film-defect text kept for the appendix / main chat
C['left'] = ["Hadi's last 1%: (a) B035.1 motion taste call (shimmer / glint / still, PROPOSED in appendix 1; film today = frozen frame, then the tag slides home); (b) P31 = stamped staging B036 frame as the target (default) or swap to live's pre-lock drop.",
             "FILM (not PDF items; detail in appendix): live clone words differ from the lock at B025 / B026 / B032-05 (ear check); B032 file tails overlap 0.17-0.64 s, no speech overlap; B035 slide split by the B035.1 hold; clone takes wait for FINAL-RUN (Ravi voice live)."]
json.dump(C, open(os.path.join(H, 'consolidation_v5.json'), 'w'), indent=1, ensure_ascii=False)
A = json.load(open(os.path.join(H, 'appendix_v4.json')))
A = [a for a in A if not a[0].startswith(('0.', '5.', '6.', '7.'))]
A[0] = ["1. B035.1 - LIVE now + PROPOSAL (separate)", "LIVE v97: B035.1 window 258.92-264.52 s, voice-035-1 (Ravi take, 5.167 s, pace 5.11 syl/s in band, LIVE-PROMO-PREP-V2 addendum) at 259.116 s. Picture: root film clock holds 255.97115-261.57115 s on film-local 245.556667 (walk-back so B036's camera keys are not frozen mid-move) - frame 260.50 s = P30. At 261.57 s the rest of B035's move plays - the size slide returning: at 263.90 s the speedboat tag is back at its home spot left of the houseboat tag (same x as P26/P27) - and B036's drop follows (265.20 s low angle). PROPOSAL (not built; Hadi taste call): speedboat pulse on 'So speed', faint shimmer lifting off the tray on 'its own direction', Size/History labels glint on 'perpendicular to both', ~1 s still on 'Can you find it?'; B036's drop answers. Everything would live in JSON keys on existing nodes, beat-local."]
A = [[h, t.replace('P30 = graded P28 + a code-drawn PROPOSED shimmer', '(v4, superseded) P30 = graded P28 + a code-drawn PROPOSED shimmer')] for h, t in A]
A.insert(0, ["0. Layout v5", "One set of comic images = 6 collage pages (31 panels, each image once) + timeline page + description + live audio check. panels_v5 = stamped panels_v2b (30 byte-identical) + p30 live frame; P23 -> P22 and P28 -> P27 merged (identical stamped held frames). Panel ids P23/P28 retired (not renumbered) so earlier citations stay valid."])
A.append(["5. One clock (v5)", f"live v97 (12f52f4b) mixed mode: line time = clip start (liveclock.json, default voice) + faster-whisper small.en word time on that clip (groundtruth/live_v97/words.json); beat-local = line onset - live beat start (groundtruth/live_v97/beats.json). Unit 3 speech {U0:.2f}-{U1:.2f} s. Stamped staging frames map to live by +2.7425 s over B021-B035 (constant clip offset staging->live). After the JSON re-compartment use the beat-local offsets."])
A.append(["6. Audio (live v97)", "Mixed mode: Hadi clone lines except B027 (ravi take v3), B030 (ravi take v3), B033-01 (ravi), B035 + B035.1 (ravi, locked wording), B036 (ravi, pre-lock audio-layer take). " + f"ASR vs locked: {diff_txt}. Overlaps: {ovs or 'none'}. Music: live score join at 208.2846 s (bar 59 -> 35, seam 0.60, 1-beat crossfade; music.plan.anchors in the live root, 'keep the live v95 join'), under B030 'in size and in history'; ear check of the seam still open on the film side. B036 s1 live: '{b36['asr'][:120]}'."])
A.append(["8. Credits", "Noema: NOEMA_XCHECK_U03.md (n-900 16:03 EST, answering r-331) - balloons 33/33 == locked, descriptions 32/33 (P30), P27/P28 same picture; both fixed in v5. Fresh check: fresh_status.json (Ravi-side fresh worker)."])
json.dump(A, open(os.path.join(H, 'appendix_v5.json'), 'w'), indent=1, ensure_ascii=False)
print('ok', len(A), diff_txt, ovs)
