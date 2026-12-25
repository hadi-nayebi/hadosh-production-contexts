"""U1-SPLICE-709 selftest: untagged BT.601 segment detected + converted once to tagged
BT.709; tagged BT.709 passes through stream-copy unchanged; stream-copy of untagged
into a tagged join is refused; join() converts then copies. Synthetic frames only.
Run: python3 kit/selftest_encode_splice.py  (plain Python + ffmpeg, no Blender)"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encode

RGB = (0x2E, 0x7D, 0x32)  # saturated green: 601-vs-709 misread shifts it visibly
fails = []
def chk(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond: fails.append(name)

def run(*a): subprocess.run(a, check=True, capture_output=True)

def mean_rgb(mp4, vf=None):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', mp4, '-frames:v', '1'] +
                                  (['-vf', vf] if vf else []) +
                                  ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    n = len(raw) // 3
    return tuple(sum(raw[i::3]) / n for i in range(3))

def streamhash(mp4):
    out = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', mp4, '-map', '0:v',
                                   '-c', 'copy', '-f', 'streamhash', '-hash', 'md5', '-']).decode()
    return out.strip().split('=')[-1]

with tempfile.TemporaryDirectory() as d:
    src = 'color=c=0x%02X%02X%02X:s=1280x720:r=30:d=0.2' % RGB
    old, new = os.path.join(d, 'old.mp4'), os.path.join(d, 'new.mp4')
    # Old delivery: BT.601 matrix, limited range, no tags (swscale default era).
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src, '-vf',
        'scale=out_color_matrix=bt601:out_range=tv,format=yuv420p,'
        'setparams=color_primaries=unknown:color_trc=unknown:colorspace=unknown:range=unknown',
        '-c:v', 'libx264', '-crf', '10', old)
    # New render: kit preset.
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src, *encode.VIDEO, new)

    chk('untagged detected as bt601', encode.classify(old) == 'bt601', str(encode.probe(old)))
    chk('tagged detected as bt709', encode.classify(new) == 'bt709', str(encode.probe(new)))

    try:
        encode.assert_copy_safe([old, new]); chk('copy of untagged refused', False)
    except ValueError as e:
        chk('copy of untagged refused', 'refused' in str(e))
    try:
        encode.join([old, new], os.path.join(d, 'x.mp4'), d, copy_only=True)
        chk('copy_only join refused', False)
    except ValueError:
        chk('copy_only join refused', True)

    conv = os.path.join(d, 'old-709.mp4')
    kind = encode.normalize(old, conv)
    ok, s = encode.check(conv)
    chk('untagged converted + tagged', kind == 'bt601' and ok, str(s))
    got = mean_rgb(conv)
    misread = mean_rgb(old, 'scale=in_color_matrix=bt709:in_range=tv')  # player in a 709-tagged join
    err = max(abs(g - r) for g, r in zip(got, RGB))
    err_mis = max(abs(g - r) for g, r in zip(misread, RGB))
    chk('converted colour back to source', err <= 3, 'got %s err %.2f (misread err %.2f)' % (got, err, err_mis))
    chk('misread really shifts (test bites)', err_mis > err + 3, 'misread %s' % (misread,))

    passthru = os.path.join(d, 'new-copy.mp4')
    kind = encode.normalize(new, passthru)
    chk('tagged passes through unchanged (stream copy)',
        kind == 'bt709' and streamhash(new) == streamhash(passthru))

    joined = os.path.join(d, 'joined.mp4')
    parts = encode.join([old, new], joined, os.path.join(d, 'work'))
    ok, s = encode.check(joined)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'format=duration', '-of', 'csv=p=0', joined]))
    chk('join converts untagged, output tagged', ok and parts[0] != old and parts[1] == new, str(s))
    chk('join duration = both segments', abs(dur - 0.4) < 0.1, '%.3fs' % dur)

    # --- stream-parameter guard (U1-RENDER-PREP): same colour tags but different streams must not concat-copy
    new2 = os.path.join(d, 'new2.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src, *encode.VIDEO, new2)
    chk('known-good: identical kit-preset parts copy-safe', encode.params_mismatch([new, new2]) == [] and
        encode.assert_copy_safe([new, new2]) is True)
    bad = {}
    small = os.path.join(d, 'bad-size.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src.replace('1280x720', '640x360'), *encode.VIDEO, small); bad['size'] = small
    fps25 = os.path.join(d, 'bad-fps.mp4')
    v25 = list(encode.VIDEO); v25[v25.index('-r') + 1] = '25'
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src.replace('r=30', 'r=25'), *v25, fps25); bad['fps'] = fps25
    p444 = os.path.join(d, 'bad-pix.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src, '-vf', encode.COLOR_VF.replace('yuv420p', 'yuv444p'),
        '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv444p', '-r', '30', *encode.COLOR_TAGS, p444); bad['pix_fmt/profile'] = p444
    wa = os.path.join(d, 'bad-audio.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src, '-f', 'lavfi', '-i', 'sine=f=440:d=0.2:sample_rate=44100',
        *encode.VIDEO, '-c:a', 'aac', '-shortest', wa); bad['audio presence'] = wa
    for name, b in bad.items():
        try:
            encode.assert_copy_safe([new, b]); chk('known-bad %s refused for copy' % name, False)
        except ValueError as e:
            chk('known-bad %s refused for copy' % name, 'differ' in str(e), str(encode.params_mismatch([new, b]))[:120])
    jf = os.path.join(d, 'joined-fps.mp4')
    parts = encode.join([new, fps25], jf, os.path.join(d, 'work2'))
    vfr = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=r_frame_rate', '-of', 'csv=p=0', jf]).decode().strip()
    chk('join re-encodes mismatched part to preset, then copies', all('preset' in x for x in parts) and vfr == '30/1', vfr)
    # brightness: conversion must not shift the mean (Cut 15 Unit 2 darkened ~1.15 levels)
    acc = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bitexact'
    acc6 = acc.replace('bt709', 'bt601')
    grey_src = 'testsrc2=s=1280x720:r=30:d=0.2'  # varied pixels: a mean bias, not one flat value's rounding
    gold, gconv = os.path.join(d, 'grey-old.mp4'), os.path.join(d, 'grey-709.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', grey_src, '-vf',
        'scale=out_color_matrix=bt601:out_range=tv,format=yuv420p,'
        'setparams=color_primaries=unknown:color_trc=unknown:colorspace=unknown:range=unknown', '-c:v', 'libx264', '-crf', '10', gold)
    encode.normalize(gold, gconv)
    a0, a1 = mean_rgb(gold, acc6), mean_rgb(gconv, acc)
    bias = max(abs(x - y) for x, y in zip(a0, a1))
    chk('conversion keeps brightness (bias < 0.5 level)', bias < 0.5, 'old %s new %s bias %.2f' % (a0, a1, bias))
    fast = os.path.join(d, 'grey-fast.mp4')  # control: the old fast-rounding conversion must show the shift
    run('ffmpeg', '-v', 'error', '-y', '-i', gold, '-vf', encode.CONVERT_VF.replace(':flags=accurate_rnd+full_chroma_int+full_chroma_inp', ''),
        '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', *encode.COLOR_TAGS, fast)
    a2 = mean_rgb(fast, acc)
    bias_fast = max(abs(x - y) for x, y in zip(a0, a2))
    chk('brightness test bites (fast rounding shifts > 0.5)', bias_fast > 0.5, 'fast %s bias %.2f' % (a2, bias_fast))

print('RESULT', 'FAIL %s' % fails if fails else 'PASS')
sys.exit(1 if fails else 0)
