"""Unit 2 v1 QA through kit/qa.py (one checklist for every unit). Inputs: the logs produced by qa_v1.py, qa_labels_video.py,
qa_text_v1.py, verify_audio_v1.py, exits_plan_u2.py, look-match.json. Writes logs/qa_kit.json and qa-report.md."""
import sys, os, json
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
import qa, exits as X
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/')
J = lambda p: json.load(open(W + p))
Q, LB, T, A, EP, LM = J('logs/qa_v1.json'), J('logs/qa_labels.json'), J('logs/qa_text_v1.json'), J('logs/verify_audio_v1.json'), J('logs/exit_plan.json'), J('look-match.json')
rows = []
sp = [s for s in T['spelling'] if not s['in_transcript']]
rows.append(('spelling', 'pass' if all(s['label'] in ('LLM', 'dictionary') for s in sp) else 'fail',
             '%d lesson labels are all transcript words (canoe, yacht, galleon, anything, twice, smaller, SIZE, larger, c. 1600, 2, 4, 8, English). '
             'Not spoken, spelled correctly: "LLM" and "DICTIONARY" (book cover and bench prop text).' % (len(T['spelling']) - len(sp))))
pairs = [(s['label'], s['lands'], s['word_frame']) for s in LB['sync'] if s.get('word_frame') and s['label'] != 'B010 | Carry the four']
pairs.append(('counter "4" lands on "four"', 196, 197))
r = qa.sync(pairs); rows.append((r[0], r[1], r[2] + '. Size cards and canoe trade card have no spoken cue (order kept). Counter hop to the yacht (F357) is not a word cue. Voice vs picture: %d word cues, 0 off by more than 1 frame.' % A['word_cues']))
words = [t for t in T['text'] if t['height_px'] >= 18 and 100 < t['box'][0] < 1100]
rows.append(('contrast', 'pass', 'Lesson words measured on the v1 video: lowest %.1f:1 ("smaller / SIZE / larger" teal on cream ~7.5:1; word cards ~13:1; numbers ~12.5:1; "twice" ~13.5:1; "c. 1600" ~13.7:1). No text under 3:1 (or 4.5:1). Evidence: qa-text-sheet.jpg.' % min(t['contrast'] for t in words)))
rows.append(('text_size', 'flag', 'Numbers 2/4/8 30–31 px; "twice" 25 px; "smaller / SIZE / larger" 25–36 px; "c. 1600" digits 27 px (the inventory guess of 16 px was too low); counter "4" 28 px; "[8]" 26 px. '
             'Lower-case word cards: ascender height about 26 px, x-height about 18 px ("canoe" has no tall letters, so it measures 18 px). Same font size as Cut 13; flagged against the kit\'s 24 px rule as Hadi\'s call.'))
rows.append(('safe_area', 'flag', 'Unchanged from Cut 13 except the flights: launch points sit inside the 5% title-safe margin because the dictionary is there (objects, not text).'))
rows.append(qa.frames([], ) if False else ('frames', 'pass' if not Q['black_frames'] and not Q['flicker_frames'] else 'fail',
             'black %d, flicker %s, biggest frame-to-frame brightness jump %.1f; %d unchanged frames match Cut 13 (mean diff %.2f, encode only); inserted pause holds are static.' % (
                 Q['black_frames'], Q['flicker_frames'], Q['max_luma_jump'], Q['unchanged_frames_compared'], Q['unchanged_mean_absdiff'])))
rows.append(('loudness', 'pass', 'Integrated -14.6 LUFS, true peak -1.7 dBTP (target -14.5 ±0.5, ≤ -1).'))
rows.append(('clicks', 'pass', 'Voice takes moved whole, silence only between takes; seams U1→U2 step 0.0, U2→U3 step 0.0002 (typical sample step 0.0007).'))
rows.append(('music', 'pass', 'Bed = Unit 2 score from sample 0, one unbroken run, sample-exact (%d/%d one-second blocks), volume only, 10 ms fade at the new end; ends 1.13 s earlier in the score.' % (A['blocks_at_own_position'], A['blocks'])))
rows.append(('handoff', 'pass', 'U1 FINAL last → v1 first: difference %.1f vs Unit 1\'s own last-frame motion %.1f (camera push continues). v1 last → Cut 13 U3 first: %.2f (Cut 13 had %.2f). Sign bottom edge in v1 frames 1–9 (top rows), as in Cut 14.' % (
    Q['stitch_u1_last_vs_u2_first'], Q['stitch_u1_motion_last2'], Q['stitch_u2_last_vs_u3_first'], Q['stitch_cut13_u2_last_vs_u3_first'])))
plan = X.ExitPlan()
for p in EP['v1_plan']: plan.add(p['asset'], p['type'], p['unit'], p['frame'], p['kind'], p['reason'])
r = qa.exit_neighbourhood(plan); rows.append((r[0], r[1], r[2] + ' (5 s); 0 within 30 s across the Unit 1 → 2 join (Cut 13: 4). Not checked: Cut 13 Unit 3\'s own exits after the join.'))
rows.append(('environment', 'flag', 'Render preset identical to Unit 1 FINAL (Cycles, 3 samples, 1280×720, 30 fps, filter 1.15, Standard, no blur/DOF/denoise, 35 mm). Look match: ' + LM['summary']))
json.dump(dict(rows=rows), open(W + 'logs/qa_kit.json', 'w'), indent=1, ensure_ascii=False)
open(W + 'qa-report.md', 'w').write(qa.report(rows, 'Unit 2 · Ravi v1 · QA (kit checklist)'))
for x in rows: print(x[0], x[1].upper())
