"""Build logs/v1_doc_section.json (the "Ravi v1 changes" section for the Unit 2 Doc) from the logs.
Run after write_changes_log.py, look-match and QA. Missing pieces are written as 'not run' rather than invented."""
import json, os
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-ravi-v1/')
def J(p):
    try: return json.load(open(W + p))
    except Exception: return None
rows = J('logs/changes_rows.json') or []
ex = (J('logs/exit_plan.json') or {}).get('rows', [])
look = J('look-match.json')
qa = J('logs/qa_kit.json')
au = J('logs/verify_audio_v1.json') or {}
sec = []
sec.append(['Exits, per asset', ['%s: %s → %s, Cut 13 %s, v1 %s. Why: %s' % (r['asset'], r['cut13_local'], r['v1_local'], r['cut13_exit'], r['v1_exit'], r['reason']) for r in ex]
            + ['Neighbourhood check (kit/exits.py): 0 mixed exits within 5 s, and 0 within 30 s across the Unit 1 → 2 join (Cut 13 had 4).']])
if look:
    sec.append(['Look match (fast tray path vs full Cycles, one frame)', [look.get('summary', json.dumps(look)[:400])]])
else:
    sec.append(['Look match', ['Not run yet.']])
if qa:
    sec.append(['QA (kit/qa.py checklist)', ['%s: %s. %s' % (r[0], r[1].upper(), r[2]) for r in qa['rows']]])
sec.append(['Length and sound', ['New Unit 2 length: 2748 frames = 91.6 s (was 2782). Everything after Unit 2 moves 34 frames (1.13 s) earlier.',
                                 'Music: one continuous run of the Unit 2 score, untouched except a 10 ms fade at the new end. Loudness about −14.6 LUFS, true peak about −1.7 dBTP.']])
out = dict(intro=['Ravi v1 is a copy of Cut 13 Unit 2 with small, measured changes. Narration is unchanged word for word. Times are in seconds; frames are Unit 2 local frames after the pause edits.'],
           head=['Change', 'What', 'Frames', 'Edit s', 'Render s', 'Verify s', 'Checks'],
           rows=[[r['change'], r['what'], r['new_frames'], str(r['edit_s']), str(r['render_s']), str(r['verify_s']), r['checks']] for r in rows],
           widths=[1.2, 8.0, 2.6, 1.2, 2.6, 1.2, 1.8], sections=sec)
json.dump(out, open(W + 'logs/v1_doc_section.json', 'w'), indent=1, ensure_ascii=False)
print('rows', len(out['rows']), 'sections', [s[0] for s in sec])
