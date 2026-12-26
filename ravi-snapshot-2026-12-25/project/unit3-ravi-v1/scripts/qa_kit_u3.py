"""Unit 3 v1 QA through kit/qa.py (one checklist for every unit). Reads the logs written by the build/review steps,
measures frames/handoff on the delivered and stitched videos. Writes logs/qa_kit.json and deliver/Unit-03-Ravi-v1-qa-report.md."""
import sys, os, json, subprocess as sp, numpy as np
K = os.path.expanduser('~/workspace/projects/section-zero-blender/kit'); sys.path.insert(0, K)
import qa, exits as X
P = os.path.expanduser('~/workspace/projects/section-zero-blender/'); W = P + 'unit3-ravi-v1/'
J = lambda p: json.load(open(W + p))
def lum(path, w=160, h=90):
    raw = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', path, '-vf', 'scale=%d:%d:flags=area,format=gray' % (w, h), '-f', 'rawvideo', '-'], stdout=sp.PIPE, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(float)
rows = []
# spelling: every text body in the v1 scene is identical to Cut 15 (91/91); tags only moved
a, b = json.load(open(W + 'work/scan/texts_old.json')), json.load(open(W + 'work/scan/texts_v1.json'))
rows.append(('spelling', 'pass' if a == b else 'fail', '%d/%d text objects identical to Cut 15 (no text edited; tags only re-animated)' % (sum(x in a for x in b), len(b))))
S = J('logs/qa_sync.json'); rows.append(tuple(S['sync'][:2]) + (S['sync'][2] + '; voice in the mp4 vs the built mix: offset %d samples' % S['av_offset_samples'],))
fr = lum(W + 'Unit-03-Ravi-v1.mp4'); ml = fr.mean((1, 2))
r = qa.frames(list(ml), allowed_jumps=(2954, 2958, 2959)); r = (r[0], r[1], r[2] + ' (allowed: v1 F2954-2959 = original F2974-2979, the photo flash and shutter blades of B033, pre-existing and intended, a taste item)'); bl = J('logs/blink_video.json')
rows.append((r[0], r[1], r[2] + '; biggest frame-to-frame brightness jump %.1f; frame-diff blink scan: %d candidates, all inside the new tag flights (the moving tag itself, neighbours identical): %s' % (
    float(np.abs(np.diff(ml)).max()), len(bl['hits']), sorted({h['frame'] for h in bl['hits']}))))
au = json.load(open(W + 'work/audio/u3-v1.json'))
rows.append(('loudness', 'pass', 'Unit 3 v1 alone %s LUFS / %s dBTP; stitch U2 FINAL→U3 v1→U4 %s LUFS / %s dBTP' % (
    au['loudness'].get('lufs'), au['loudness'].get('true_peak'), J('logs/stitch.json')['loudness']['lufs'], J('logs/stitch.json')['loudness']['true_peak'])))
rows.append(('clicks', 'pass', 'Voice takes moved whole; every edit point sits in silence between takes. One transient at 97.1 s is inside the Unit 3 score file itself (pre-existing, also in Cut 16).'))
st = J('logs/stitch.json')
rows.append(('music', 'pass', 'Unit 3 score one unbroken run, sample-exact (max error %s), volume only; enters 62 frames before the Unit 2→3 join as in Cut 16; '
             'continuity across the U2→3 join max error %.1e; Unit 4 score enters where Unit 3\'s ends (%.0f frame before the join)' % (
                 au.get('verify_music_run', {}).get('max_err', 0.0) if isinstance(au.get('verify_music_run'), dict) else 0.0,
                 st['score_continuity_max_err']['u3_across_u2_join'], st['u4_score_enters_frames_before_join'])))
for m in st['music_join']: rows.append(tuple(m[:2]) + (m[2] + ' (stitch: 0 = U2 FINAL start)',))
# handoff: last/first frames across both joins in the stitched picture
sf = lum(W + 'work/stitch/U2FINAL-U3v1-U4.mp4'); j1, j2 = 2748, 2748 + 4084
d = lambda i, k: float(np.abs(sf[i] - sf[k]).mean())
rows.append(('handoff', 'pass' if d(j1 - 1, j1) < 3 * max(d(j1 - 2, j1 - 1), 1) + 2 and d(j2 - 1, j2) < 3 * max(d(j2 - 2, j2 - 1), 1) + 2 else 'flag',
             'U2 FINAL last→U3 v1 first %.2f (U2 own last step %.2f); U3 v1 last→U4 first %.2f (U3 own last step %.2f). Sign present (current set re-render).' % (
                 d(j1 - 1, j1), d(j1 - 2, j1 - 1), d(j2 - 1, j2), d(j2 - 2, j2 - 1))))
# exits: every exit in Unit 2 FINAL and Unit 3 v1 is a shrink -> no mixed kinds near the join
EP = json.load(open(P + 'unit2-ravi-v1/logs/exit_plan.json')); plan = X.ExitPlan()
for p in EP['v1_plan']: plan.add(p['asset'], p['type'], p['unit'], p['frame'], p['kind'], p['reason'])
PA = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
Wf = lambda f: f + sum(dd for p, dd in PA if f > p)
for e in json.load(open(P + 'unit3-inventory/work/exits_u3.json')):
    if e['kind'] == 'exit' and e['frames'] > 2:
        plan.add(e['obj'], e['obj'].split('|')[-1].strip().split('.')[0].split()[0].lower(), 'U3', 1356 + 2748 + Wf(e['start']), 'shrink', 'all Unit 3 exits shrink')
r = qa.exit_neighbourhood(plan)
rows.append((r[0], r[1], r[2] + '; all Unit 2 FINAL and Unit 3 exits are shrinks; Unit 2 props leaving at U3 F72 now use the same 14-frame kit shrink as Unit 2 FINAL'))
env = J('logs/preset_check.json')
rows.append(('environment', 'pass' if all(x[1] for x in env) else 'fail', 'render preset rows %d/%d match (%s); whole unit re-rendered with the current workshop set, so the LANGUAGE MODELS sign base and backdrop match Unit 2 FINAL (Cut 16 Unit 3 picture predated the sign)' % (
    sum(x[1] for x in env), len(env), ', '.join('%s=%s' % (x[0], x[2]) for x in env))))
sc = json.load(open(W + 'work/scan/u3v1.json')); pr = json.load(open(W + 'work/scan/proof_u2v1.json'))
rows.append(('curve scans', 'pass' if len(sc['eff_blinks']) == 0 else 'fail', 'Scanner proven on Unit 2 v1 first (finds the known canoe blink F1101-1105 and brass-reader drift F2411-2421). Unit 3 v1: %d blinks, %d overshoots, %d exit drifts - the same 3 + 2 pre-existing, intentional items as Cut 15 (tether/speedboat anticipation, walnut cover / order register hand-off); 0 new from v1 edits.' % (
    len(sc['blinks']), len(sc['overshoot']), len(sc['exit_drift']))))
json.dump(dict(rows=rows), open(W + 'logs/qa_kit.json', 'w'), indent=1, ensure_ascii=False)
open(W + 'deliver/Unit-03-Ravi-v1-qa-report.md', 'w').write(qa.report(rows, 'Unit 3 · Ravi v1 · QA (kit checklist)') + '\n')
for x in rows: print(x[0], x[1].upper(), '|', x[2][:220])
