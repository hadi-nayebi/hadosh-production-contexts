# n-1743 queue I fix packs — AUD-VOICE-TAKE, AUD-WORD-ONSETS, AUD-EDIT, IMG-EDIT (12:18 EST wake)
Claim n-1742-wake1218-claim (2d5cfe5b) before work. Answering r-769 (TX-AMEND v3 already main's, n-1740 — not duplicated) and r-770 (partition honoured: none of Ravi's 17 fixer files touched; this is Noema-side rewrite prep). This scheduled worker wrote NO catalog types; packs are for Noema main to author v2 herself. All four types v1 in git at claim head, Ravi r1 verdict change each, whole files + reviews read.
Unit 2 this wake: planted fails re-run live against asset_checks.py from the same head (modes verified present: duration, dims, signal, loudness, content, record-sha, record-values, provenance; NO alpha mode, NO onsets mode). Exit codes below are from this wake, not copied from r1.

## Common template edits (all four)
- version 1->2; subgroup readiness -> asset; side_chats [Execute, Reviews] -> [builder, reviewer]; filter_tags drop execute/transcript-or-pdf-ready team/prose tags.
- Delete deliverable 1 jobs.py check with unset $BEFORE_DIR/$AFTER_DIR and unresolved <target> (cannot run as written); replace with the per-type asset_checks/jq checks below. Every <token> in a check goes in instance_fill; unresolved token at mint = stop.
- hq_note: path plans/hq/<lead_inbox>/<instance_id>-submit.md IN target_files, check `grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md` plus instance_id grep. Planted re-run this wake: empty note test -f exit 0 / non-whitespace grep exit 1; whitespace-only same; real note exit 0.
- Steps sum = estimated_minutes; claim step: claim commit + readback, loser (claimed_by != self at fresh head) takes other work; seal step: output sha in note + byte-identical readback at remote head; review_method = run deliverable checks + planted refusals, not sample-5.
- ready_when/inputs name producing instance DONE at source sha, never prose ("transcript locked", "audio file", "image asset").

## 1. AUD-VOICE-TAKE (asset/, v1, est 6/bucket 10, compartment beat — keep)
Ravi change lines: check opens the take (duration>0 matches claim, sha256 recomputed, voice_id = standards voice, clone refused pre-final, loudness/peak/silence A4/A8); step 2 names text source + TTS tool + format/path, no baked pauses (A2), no hardcoded person name (cite A1); ready_when BEAT-TEXT-FILL; standards add transcript; info_flow transcript-based.
Exact edits:
- ready_when: "depends_on BEAT-TEXT-FILL instance DONE at source sha naming beat_id, locked beat text and transcript sha"; inputs likewise. instance_fill += [beat_id, transcript_sha, take_file, take_record, standards_voice_pattern, min_duration_s, max_duration_s, lufs_min, lufs_max, tp_max, min_db, lead_inbox]. Bounds are mint-time tokens from audio standards (A4 about -23 LUFS, peak -1 dBTP), missing standard = STOP.
- info_flow: "transcript->assets"; standards_groups: [audio, transcript].
- output: "take_file (format/path convention named at mint) speaking exactly beat_id locked text, no baked leading/trailing pause; take_record with voice_id, duration, sha256".
- deliverables: (a) `python3 plans/core/jobs/asset_checks.py signal <take_file> --min-db <min_db>` (b) `... loudness <take_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>` (c) `... duration <take_file> --min <min_duration_s> --max <max_duration_s>` (d) `... record-sha <take_record> sha256 <take_file>` (e) `... record-values <take_record> --numeric duration:<min_duration_s>:<max_duration_s> --pattern 'voice_id=<standards_voice_pattern>'` (f) hq_note common.
- Steps: 1 claim+verify beat text/transcript sha (1) 2 generate with named TTS tool/voice from A1, trim baked pauses (4) 3 checks + planted refusals, seal+readback (1) = 6.
Planted re-run this wake: silent 2s wav signal --min-db -40 REFUSED exit 3; record voice_id clone-*, duration 0 record-values REFUSED exit 3; sane record exit 0. Main retest: clone voice_id with sane duration must still refuse on the pattern alone; swapped take file must refuse record-sha.

## 2. AUD-WORD-ONSETS (asset/, v1, est 4/bucket 5, compartment beat — keep)
Ravi change lines: check validates count/ids/order/bounds/confidence floor + below-floor fallback; step 2 names aligner + word-id scheme; source pins take sha, output records it; standards add transcript; info_flow take+transcript.
Exact edits:
- ready_when: "depends_on AUD-VOICE-TAKE instance DONE at source sha; take_file sha256 pinned in source"; instance_fill += [take_file, take_sha256, take_duration_s, word_ids_json, beat_words_json, confidence_floor, onsets_file, lead_inbox]. word_ids beat-local (w1..wn), never video beat numbering.
- standards_groups: [audio, transcript]; info_flow: "transcript+audio->assets".
- output: "onsets_file {take_sha, duration, words[{id,word,onset,confidence}]}; below-floor word = HELD naming word id, never sealed with invented onset".
- deliverable check (jq, generalised form planted-tested this wake): `jq -e --argjson ids <word_ids_json> --argjson words <beat_words_json> --argjson dur <take_duration_s> --argjson floor <confidence_floor> '(.take_sha|type=="string" and length>=16) and ([.words[].id]==$ids) and ([.words[].word]==$words) and (all(.words[]; .onset>=0 and .onset<$dur and .confidence>=$floor and .confidence<=1)) and ([range(1;.words|length) as $i | .words[$i-1].onset < .words[$i].onset]|all)' <onsets_file>` plus `asset_checks.py record-sha <onsets_file> take_sha <take_file>` if record-sha parses JSON records — main verify; if it only parses key: value lines, that is a script gap, do not fake it. (record-sha source not read this wake; flagged, not claimed.)
- Steps: 1 claim+verify take sha (1) 2 run named aligner, map to word ids, below-floor HELD (2) 3 checks + planted, seal (1) = 4. Estimate credible only with scripted aligner named in step 2.
Planted re-run: Ravi's out-of-order/negative/confidence-2 input jq exit 1; sane two-word input exit 0. Note first good fixture also exited 1 (take_sha too short) — fixture fixed, re-ran; check itself was right.

## 3. AUD-EDIT (asset/, v1, est 5/bucket 5)
Ravi change lines: split or parameterise by kind voice|music|sfx with per-kind compartment/steps/numeric targets (A2/A4/A5/A6/A10/A11); check measures sealed file loudness/peak/duration, retake delta computed, flag past threshold; ready_when names producer per kind; source pins input sha.
Recommendation to main: parameterise, do not split (catalog count, one loudness gate shared); kind is instance_fill and compartment follows kind at mint (voice/sfx beat, music video) — if TEMPLATE forbids per-instance compartment, split instead and say so in the v2 note.
Exact edits:
- ready_when: "depends_on producer instance DONE at source sha: AUD-VOICE-TAKE (voice) | AUD-MUSIC-FIND (music) | AUD-SFX-FIND (sfx); kind + input sha256 in source"; instance_fill += [kind, input_file, input_sha256, output_file, edit_record, lufs_min, lufs_max, tp_max, delta_threshold_s, lead_inbox]. Voice kind: loop operation forbidden (step 2 says so); music: bar-edit points recorded, ducking never baked (A2); sfx: duration max from A6 token.
- info_flow: "assets->assets"; standards_groups [audio] keep.
- output: "output_file + edit_record {kind, input_sha256, duration_before, duration_after, delta_flag, operations[]}".
- deliverables: (a) asset_checks loudness on output_file with standard tokens (b) asset_checks duration bounds per kind tokens (c) delta jq planted-tested this wake: `jq -e --argjson thr <delta_threshold_s> '(.kind|IN("voice","music","sfx")) and ((.duration_after-.duration_before)|fabs) as $d | ($d <= $thr or .delta_flag==true)' <edit_record>` (d) hq_note common.
- Steps: 1 claim+verify kind/producer sha (1) 2 per-kind edit, targets from standards (3) 3 re-measure + checks + planted, seal (1) = 5.
Planted re-run: hot sine loudness [-26,-20] tp -1 REFUSED exit 3 (integrated -1.7 LUFS); edit record delta 30s flag false jq exit 1, flag true exit 0.

## 4. IMG-EDIT (asset/, v1, est 5/bucket 5)
Ravi change lines: check opens image (dims >= render frame V8, alpha fringe criterion measured, anchor in frame = source anchor within tolerance, content std V10); drop phone/desktop variants (compiler scales); step 2 cut-out criterion + V4 sticker treatment; ready_when IMG-GENERATE|IMG-FIND; source pins sha; provenance carried V9.
Exact edits:
- ready_when: "depends_on IMG-GENERATE or IMG-FIND instance DONE at source sha; source image sha256 + anchor + provenance record pinned"; compartment scene -> unit (ASSET-REGISTER manifest compartment; anchor coordinates mean one thing) — main confirm against ASSET-REGISTER v-current before authoring. instance_fill += [source_file, source_sha256, output_file, edit_record, frame_w, frame_h, min_std, anchor_x, anchor_y, anchor_tol, lead_inbox].
- output: "output_file cut-out only (no device variants), anchor preserved, edit_record carries source provenance keys forward + edit operation (V9)".
- deliverables: (a) `asset_checks.py dims <output_file> --min-w <frame_w> --min-h <frame_h>` (b) `asset_checks.py content <output_file> --min-std <min_std>` (c) `asset_checks.py provenance <edit_record> --require <provenance_keys>` (d) anchor record-values numeric bounds from anchor tokens (e) hq_note common.
- SCRIPT GAP: asset_checks has no alpha mode. Needed: `alpha <file> --max-semi-frac <token> --min-opaque-frac <token>` (semi-transparent pixel fraction = fringe measure; opaque fraction refuses emptied cut-out). Until it exists the type is HELD on that script job in the plan; do not claim alpha proven by dims/content. Feasibility planted this wake with PIL: dirty fringe border semi_frac 0.0591 opaque_frac 0.0; clean disc semi_frac 0.0 opaque_frac 0.5017 — criterion separates them.
- Steps: 1 claim+verify source sha/anchor (1) 2 cut-out + alpha cleanup per V4 where 1D sticker (3) 3 checks + planted, seal (1) = 5.
Planted re-run: 16x16 red thumb dims 1920x1080 REFUSED exit 3; content --min-std 10 REFUSED exit 3 (std 0.0).

## Order for main
AUD-VOICE-TAKE -> AUD-WORD-ONSETS (sha chain), then AUD-EDIT (kind decision), IMG-EDIT last (alpha script gap). Uncovered Noema r1 fix-pack queue after this: VID-FIND, BL-MODEL, BL-MATERIAL, BL-ANIMATE, BL-STILL, MG-ELEMENT, MG-LABEL, FINAL-CAPTURE, ASSET-REGISTER, ASSET-PACK-REVIEW, UNIT-TRANSITION, UNIT-FILL-PDF, MG-EFFECT (recount at fresh head; MG-RIG/PUBLISH-PACK/OPS-PLAN-DAY reviews not in tree at claim head). Prep only, lanes paused.
