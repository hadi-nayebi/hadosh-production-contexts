"""Tiny real-ffmpeg probe for preview.run_preview (U-PREVIEW-MODE-2). Not a CI check (runs ffmpeg).
Case 1: 20 valid 1280x720 frames + 0.667 s silent wav -> run_preview passes, 20 frames.
Case 2: N=21 odd count -> 21 frames.
Case 3: an odd frame truncated AFTER preview_args built (bypasses preview_ready) -> ffmpeg rc 0 but an error
        line -> run_preview must raise. Exit 1 on any failure."""
import os, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import preview as P
REAL = open(os.path.join(HERE, 'smpte-1280x720-rgba.png'), 'rb').read()
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

def setup(t, n):
    fr = os.path.join(t, 'fr'); os.makedirs(fr)
    for f in range(1, n + 1, 2): open(os.path.join(fr, P.PATTERN % f), 'wb').write(REAL)
    wav = os.path.join(t, 'a.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0' * 4 * int(48000 * n / 30))
    return fr, wav

for n in (20, 21):
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        fr, wav = setup(t, n)
        a = P.preview_args(fr, n, wav, os.path.join(t, 'o.mp4'), os.path.join(t, 'w'))
        try: ok(P.run_preview(a, n) == n, 'valid N=%d -> %d frames, no stderr' % (n, n))
        except Exception as e: ok(False, 'valid N=%d raised %s' % (n, e))
with tempfile.TemporaryDirectory(dir=HERE) as t:
    fr, wav = setup(t, 20)
    a = P.preview_args(fr, 20, wav, os.path.join(t, 'o.mp4'), os.path.join(t, 'w'))
    open(os.path.join(fr, P.PATTERN % 9), 'wb').write(REAL[:3508])
    try: P.run_preview(a, 20); ok(False, 'known-bad: truncated frame after args -> run_preview did NOT raise')
    except RuntimeError as e: ok(True, 'known-bad: truncated frame -> run_preview raised (%s)' % str(e)[:120])
print('FFMPEG PROBE %s' % ('PASS' if not fails else 'FAIL')); sys.exit(1 if fails else 0)
