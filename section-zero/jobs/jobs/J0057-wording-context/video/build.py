#!/usr/bin/env python3
# J0057 build: one block per run (python3 build.py <block_index>|all|prep)
import os, sys, json, subprocess, hashlib, textwrap, wave, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import *
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1280, 720, 30, 48000
SPF = SR // FPS
OUT = os.path.dirname(os.path.abspath(__file__))
MASTER = SZ + '/assets-intake/master/master.mp4'
for d in ('tts', 'aud', 'png', 'seg', 'blk'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
FB = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
FS = '/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf'
font = lambda p, s: ImageFont.truetype(p, s)
TARGET = -16.0
NICE = ['nice', '-n', '19']

def run(cmd, **k):
    r = subprocess.run(NICE + cmd, capture_output=True, text=True, **k)
    if r.returncode:
        sys.exit('FAIL ' + ' '.join(cmd) + '\n' + r.stderr[-2000:])
    return r

def h(*a): return hashlib.md5(repr(a).encode()).hexdigest()[:10]

def loud_i(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    j = r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1]
    return float(json.loads(j)['input_i'])

def tts(text):
    f = f'{OUT}/tts/{h(text)}.mp3'
    if not os.path.exists(f):
        subprocess.run(['/opt/hatch/bin/tts', 'speak', '--output', f, '--text', text], check=True,
                       capture_output=True)
    return f

def norm_voice(src, trim=None):
    """-> 48k stereo float wav at TARGET LUFS, leading/trailing silence trimmed."""
    f = f'{OUT}/aud/{h(src, trim)}.wav'
    if os.path.exists(f): return f
    tmp = f + '.raw.wav'
    af = 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse'
    cmd = ['ffmpeg', '-y', '-v', 'error']
    if trim:
        cmd += ['-ss', str(trim[0]), '-t', str(trim[1] - trim[0]), '-i', src]
        af = f'afade=t=out:st={trim[1]-trim[0]-0.25}:d=0.25'
    else:
        cmd += ['-i', src]
    run(cmd + ['-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_f32le', tmp])
    g = TARGET - loud_i(tmp)
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=false',
         '-ar', str(SR), '-c:a', 'pcm_f32le', f])
    os.remove(tmp)
    return f

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)

# ---------- drawing ----------
def wrap_px(text, fnt, maxw, maxc=45):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) <= maxc and fnt.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

LAB = {'CTX': ('CONTEXT \u2014 from the cut', (60, 60, 60)),
       'SAME': ('CONTEXT \u2014 from the cut, same words', (60, 60, 60)),
       'BEFORE': ('BEFORE (the cut now)', (176, 96, 0)),
       'REMOVED': ('REMOVED', (178, 34, 34))}

def header(d, txt):
    d.rectangle([0, 0, W, 28], fill=(25, 25, 28, 235))
    d.text((12, 3), txt, font=font(FS, 18), fill=(255, 255, 255))

def caption(d, txt):
    f = font(FR, 21)
    lines = wrap_px(txt, f, W - 60, 140)
    lh = 27; top = H - 10 - lh * len(lines) - 8
    d.rectangle([0, top, W, H], fill=(0, 0, 0, 175))
    for i, l in enumerate(lines):
        d.text((30, top + 6 + i * lh), l, font=f, fill=(255, 255, 255))

def overlay_png(hdr, label, cap):
    f = f'{OUT}/png/ov_{h(hdr, label, cap)}.png'
    if os.path.exists(f): return f
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    header(d, hdr)
    t, col = LAB[label]; fl = font(FB, 30)
    tw = fl.getlength(t)
    d.rounded_rectangle([16, 40, 16 + tw + 28, 88], 8, fill=col + (230,))
    d.text((30, 44), t, font=fl, fill=(255, 255, 255))
    caption(d, cap)
    im.save(f); return f

STY = {'intro': ((226, 233, 240), (31, 41, 55)), 'new': ((244, 237, 220), (31, 27, 22)),
       'nothing': ((244, 237, 220), (31, 27, 22)), 'reason': ((246, 226, 224), (60, 20, 20)),
       'cue': ((226, 233, 240), (31, 41, 55))}

def card_png(kind, hdr, tag, tagcol, body, cap, pre=None, size=50):
    f = f'{OUT}/png/card_{h(kind, hdr, tag, body, cap, pre, size)}.png'
    if os.path.exists(f): return f
    bg, fg = STY[kind]
    im = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(im)
    header(d, hdr)
    y = 52
    if tag:
        ft = font(FB, 30); tw = ft.getlength(tag)
        d.rounded_rectangle([70, y, 70 + tw + 28, y + 46], 8, fill=tagcol)
        d.text((84, y + 3), tag, font=ft, fill=(255, 255, 255)); y += 70
    if pre:
        fp = font(FR, 26)
        for l in wrap_px(pre, fp, W - 160, 80):
            d.text((80, y), l, font=fp, fill=(120, 112, 100)); y += 34
        y += 14
    fb = font(FB if kind != 'new' else FS, size)
    lines = wrap_px(body, fb, W - 160)
    lh = int(size * 1.28)
    avail = H - 110 - y
    while lh * len(lines) > avail and size > 44:
        size -= 2; fb = font(FS, size); lines = wrap_px(body, fb, W - 160); lh = int(size * 1.25)
    for l in lines:
        d.text((80, y), l, font=fb, fill=fg); y += lh
    caption(d, cap)
    im.save(f); return f

# ---------- segments ----------
def frames(sec): return int(math.ceil(sec * FPS - 1e-6))

def enc_card(png, audio_parts, name, gap=0.3, lead=0.25, tail=0.3):
    """audio_parts: list of wav paths; plays with gaps; video = still png."""
    total = lead + sum(dur(a) for a in audio_parts) + gap * (len(audio_parts) - 1) + tail
    N = frames(total)
    wav = f'{OUT}/seg/{name}.wav'
    ins, flt, k = [], [], 0
    for i, a in enumerate(audio_parts):
        ins += ['-i', a]
        flt.append(f'[{i}:a]adelay=0|0[a{i}]' if False else f'[{i}:a]anull[a{i}]')
    parts = []
    sil = lambda s: f'aevalsrc=0|0:s={SR}:d={s}'
    fc = f'{sil(lead)}[l];'
    chain = '[l]'
    for i in range(len(audio_parts)):
        if i: fc += f'{sil(gap)}[g{i}];'; chain += f'[g{i}]'
        chain += f'[{i}:a]'
    n = len(audio_parts) * 2
    fc += f'{chain}concat=n={len(audio_parts) * 2}:v=0:a=1,apad=whole_len={N * SPF},atrim=end_sample={N * SPF}[o]'
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[o]', '-ar', str(SR), '-ac', '2',
         '-c:a', 'pcm_s16le', wav])
    mp4 = f'{OUT}/seg/{name}.mp4'
    run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(N)] + VENC + [mp4])
    return N

VENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS),
        '-video_track_timescale', '15360', '-threads', '2', '-an']
MASTER_GAIN = None

def enc_master(seg, hdr_base, name):
    ids = [b for b in sorted(BEATS) if seg['a'] <= b <= seg['z'] and BEATS[b]['s'] is not None
           and not b.endswith(('a','b','c','d','e'))]
    f0 = round(BEATS[seg['a']]['s'] * FPS); f1 = round(BEATS[seg['z']]['e'] * FPS)
    N = f1 - f0
    ins, fc, last = ['-ss', f'{f0 / FPS:.4f}', '-i', MASTER], '', '[0:v]'
    for i, b in enumerate(ids):
        lab = seg['labels'].get(b, 'CTX')
        word = {'CTX': 'CONTEXT', 'SAME': 'CONTEXT', 'BEFORE': 'BEFORE', 'REMOVED': 'REMOVED'}[lab]
        png = overlay_png(f"{hdr_base} \u00b7 {b} \u00b7 cut {tc(BEATS[b]['s'])} \u00b7 {word}", lab, BEATS[b]['narr'])
        ins += ['-i', png]
        a = round(BEATS[b]['s'] * FPS) - f0; z = round(BEATS[b]['e'] * FPS) - f0
        fc += f"{last}[{i + 1}:v]overlay=0:0:enable='between(n,{a},{z - 1})'[v{i}];"; last = f'[v{i}]'
    mp4 = f'{OUT}/seg/{name}.mp4'
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fc.rstrip(';'), '-map', last,
         '-frames:v', str(N)] + VENC + [mp4])
    wav = f'{OUT}/seg/{name}.wav'
    d = N / FPS
    run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', MASTER, '-vn', '-af',
         f'volume={MASTER_GAIN:.2f}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.3,afade=t=out:st={d - 0.3:.3f}:d=0.3,'
         f'apad=whole_len={N * SPF},atrim=end_sample={N * SPF}', '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', wav])
    return N

def now(): return subprocess.run(['date','+%m-%d %H:%M:%S'],env={'TZ':'America/New_York'},capture_output=True,text=True).stdout.strip()

ORD = [r['id'] for r in json.load(open(J + '/order.json'))]
def beat_tc(beat):
    if BEATS.get(beat) and BEATS[beat]['s'] is not None: return tc(BEATS[beat]['s'])
    i = ORD.index(beat)
    while i > 0:
        i -= 1
        p = BEATS.get(ORD[i])
        if p and p['s'] is not None and ORD[i] < beat: return tc(p['e'])
    return ''

def build_block(bi):
    global MASTER_GAIN
    t0 = now()
    MASTER_GAIN = json.load(open(f'{OUT}/master_gain.json'))['gain']
    B = BLOCKS[bi]
    hb = f"Block {bi}/{len(BLOCKS) - 1} \u00b7 {B['name']}" if bi else 'Wording review in context'
    lst, total = [], 0
    for si, s in enumerate(B['segs']):
        name = f'b{bi:02d}_s{si:02d}'
        t = s['t']
        if t == 'master':
            if os.environ.get('SKIPM') and os.path.exists(f'{OUT}/seg/{name}.mp4') and os.path.exists(f'{OUT}/seg/{name}.wav'):
                n = round(os.path.getsize(f'{OUT}/seg/{name}.wav') - 44) // (SPF * 4)
            else:
                n = enc_master(s, hb, name)
        elif t in ('intro', 'cue', 'nothing', 'reason'):
            word = {'intro': 'INTRO', 'cue': 'GUIDE', 'nothing': 'NEW', 'reason': 'REMOVED'}[t]
            hdr = hb + ((' \u00b7 ' + B['beats']) if B['beats'] else '') + ((' \u00b7 cut ' + B['cut']) if B['cut'] else '') + ' \u00b7 ' + word
            tag, col, body, size = None, None, s['text'], 46
            if t == 'nothing':
                nx = next(x for x in B['segs'][si:] if x['t'] == 'new')
                hdr = hb + ' \u00b7 ' + nx['beat'] + ' \u00b7 cut ' + beat_tc(nx['beat']) + ' \u00b7 NEW'
            if t == 'nothing': tag, col, body = 'NEW \u2014 nothing here before', (40, 110, 60), 'Nothing was said here before. A new line goes here.'
            if t == 'reason': tag, col = f"REMOVED \u2014 {s['beats']}", (178, 34, 34)
            if t == 'cue': size = 44
            png = card_png(t, hdr, tag, col, body, s['text'], size=size)
            n = enc_card(png, [norm_voice(tts(s['text']))], name)
        elif t == 'new':
            if s['src'] == 'clone': tag, col = 'NEW \u00b7 CLONE (your cloned voice)', (40, 110, 60)
            elif s['src'] == 'short': tag, col = 'NEW \u00b7 same recording, shortened', (40, 110, 60)
            else: tag, col = "NEW \u00b7 PLACEHOLDER \u2014 Ravi's voice, wording check only", (90, 70, 140)
            hdr = f"{hb} \u00b7 {s['beat']} \u00b7 cut {beat_tc(s['beat'])} \u00b7 NEW"
            png = card_png('new', hdr, tag, col, s['text'], s['text'], pre=s.get('pre'))
            if s['src'] == 'short':
                parts = [norm_voice(MASTER, trim=s['master'])]
            else:
                parts = [norm_voice(a) for a in s['audio']]
            n = enc_card(png, parts, name, gap=0.15)
        lst.append(name); total += n
    with open(f'{OUT}/blk/b{bi:02d}.txt', 'w') as f:
        for nme in lst: f.write(nme + '\n')
    print(f'block {bi} {B["name"]}: {len(lst)} segs, {total / FPS:.2f}s  {t0}–{now()}', flush=True)

if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'prep':
        i = loud_i(MASTER)
        json.dump({'master_i': i, 'gain': TARGET - i}, open(f'{OUT}/master_gain.json', 'w'))
        print('master I', i)
    elif a == 'all':
        for bi in range(len(BLOCKS)): build_block(bi)
    else:
        build_block(int(a))
