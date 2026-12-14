"""Asset tool: cut the placed round-3 narration into one clip per line, and add the six cloned-voice lines.
Writes assets/voice/<id>.wav (48 kHz mono, 10 ms fades) and prints each clip's words (clip-relative seconds)
for cues.json. Run once; cues.json (hand-edited from then on) holds every placement decision.
Sources: assets/audio/narration.wav as it stood at commit d5f15b4 (round 3: Hadi's master take placed per line, L01 and L13 re-takes in his
cloned voice), and ChatGPT (Codex) cloned-voice takes N02, N03, N10, N29, N30, N32 (Drive delivery Dec 7; sha256 in the
asset manifest) with their Whisper word timings."""
import json, os, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SR = 48000
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def save(p, x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s24le',p], input=x.astype(np.float32).tobytes(), check=True)
def fade(x, ms=10):
    n = int(SR*ms/1000); r = np.linspace(0,1,n); x[:n] *= r; x[-n:] *= r[::-1]; return x
old = json.load(open(sys.argv[1]))         # round-3 cues.json (absolute word times)
nw = json.load(open(sys.argv[2]))          # N-words.json from the delivery
ndir = sys.argv[3]
out = os.path.join(ROOT, 'assets', 'voice'); os.makedirs(out, exist_ok=True)
nar = load(os.path.join(ROOT, 'assets', 'audio', 'narration.wav'))
L = old['lines']; clips = {}
for i, l in enumerate(L):
    a = l['words'][0]['t']; b = l['words'][-1]['e']
    lo = a - 0.12; hi = b + 0.25
    if i > 0: lo = max(lo, (L[i-1]['words'][-1]['e'] + a)/2)
    if i+1 < len(L): hi = min(hi, (b + L[i+1]['words'][0]['t'])/2)
    x = fade(nar[int(lo*SR):int(hi*SR)].copy()); save(os.path.join(out, l['id']+'.wav'), x)
    clips[l['id']] = {'text': l['text'], 'dur': round(len(x)/SR, 3), 'words': [{'w': w['w'], 's': round(w['t']-lo, 3), 'e': round(w['e']-lo, 3)} for w in l['words']]}
for n in ['N02','N03','N10','N29','N30','N32']:
    x = load(os.path.join(ndir, n+'.wav')); f = nw['files'][n+'.wav']
    ws = [w for w in f['words']]
    # trim the long head/tail silence to the same margins as the master clips
    a = ws[0]['start']; b = ws[-1]['end']; lo = max(0, a-0.12); hi = min(len(x)/SR, b+0.3)
    y = fade(x[int(lo*SR):int(hi*SR)].copy()); save(os.path.join(out, n+'.wav'), y)
    clips[n] = {'text': ' '.join(w['word'] for w in ws), 'dur': round(len(y)/SR,3), 'words': [{'w': w['word'], 's': round(w['start']-lo,3), 'e': round(w['end']-lo,3)} for w in ws]}
json.dump(clips, open(os.path.join(ROOT, 'qa', 'voice-clips.json'), 'w'), indent=1)
print('clips', len(clips))
