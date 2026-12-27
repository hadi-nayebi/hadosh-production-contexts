"""Two-pass render order + 15 fps preview assembler (U-PREVIEW-MODE, Hadi H137, Dec 25 2026 05:16).

Hadi: "make intermediate renderings before the final rendering with less frames ... as long as it's a
continuous movie for a human perception. And not jaggedy."

Method (cited in PREVIEW-METHOD.md): animators block and judge "on twos" (12 new images/s at 24 fps) and
finish "on ones"; twos read smooth for most motion and strobe only where spacing is wide (fast action,
camera pans). Our film is 30 fps, so on-twos = 15 new images/s, above the 12/s classic floor.
  pass A = odd frames 1,3,5,...  -> preview: each odd frame held two frames, 30 fps output, full audio.
  pass B = even frames 2,4,6,... -> same folder; A+B = the final, no frame rendered twice.

API (plain Python, no Blender):
  order(n)                         -> [odd..., even...]   (the full two-pass order)
  remaining(n, done)               -> order(n) minus frames already done, order kept (resume)
  pass_frames(n, 'A'|'B')
  png_check(path, w=1280, h=720)   -> (ok, reason): finite rule list in png_check_bytes (signature, every CRC,
                                      whole IHDR == render preset RGBA8 1280x720, chunk order, no APNG, IDAT
                                      inflates to exactly h*(1+4w) with valid filter bytes; size >= 1 kB pre-filter)
  done_frames(folder, n)           -> set of frames whose f_####.png passes png_check
  damaged_frames(folder, n)        -> {frame: reason} files present but failing png_check (killed mid-write etc.)
  quarantine(folder, n)            -> moves damaged files to folder/_damaged/ (recoverable) so a no-overwrite
                                      render re-renders them; returns the list moved
  apply_reuse(folder, n, reuse)    -> copies src -> dst for every reuse pair whose src is done and dst is not
  remaining(n, done, reuse=None)   -> frames to render; reuse dsts never rendered; an even source of an odd dst
                                      is promoted into pass A so the preview can be complete
  after_pass(folder, n, reuse)     -> quarantine + apply_reuse; run after EVERY pass and at resume
                                      (CLI: after-pass / ready / remaining all call it first)
  preview_ready(folder, n)         -> (ok, missing_or_damaged_odd)   final_ready(folder, n) -> (ok, missing)
  run_preview(argv, n)             -> runs ffmpeg; FAILS on rc != 0, ANY stderr line (-v error), or output frame
                                      count != n (rc 0 alone is not proof: a truncated PNG gives rc 0 + one line)
  preview_args(folder, n, wav, out_mp4, workdir) -> ffmpeg argv (kit/encode VIDEO/AUDIO, BT.709); refuses on any
                                      missing odd frame.
The render command consumes the frame list (e.g. Blender -f per frame, or a frame list file); this module
never launches Blender.
"""
import os, shutil, struct, subprocess, sys, time, zlib

PATTERN = 'f_%04d.png'


def _check_n(n):
    if not isinstance(n, int) or n < 1:
        raise ValueError('n must be a positive int, got %r' % (n,))


def pass_frames(n, which):
    _check_n(n)
    if which == 'A':
        return list(range(1, n + 1, 2))
    if which == 'B':
        return list(range(2, n + 1, 2))
    raise ValueError("pass must be 'A' or 'B'")


def order(n):
    """Full order: all odd frames, then all even frames. Permutation of 1..n."""
    return pass_frames(n, 'A') + pass_frames(n, 'B')


def remaining(n, done, reuse=None):
    """Frames still to render, in order. done: frames already valid on disk. reuse: {dst: src} evaluated-identical
    copies -- dsts are never rendered (apply_reuse copies them); an even src feeding an odd dst moves into pass A
    so pass A (the preview) can be completed by copying."""
    done = set(done)
    bad = [f for f in done if not (1 <= f <= n)]
    if bad:
        raise ValueError('done frames outside 1..%d: %s' % (n, sorted(bad)[:5]))
    reuse = _check_reuse(n, reuse)
    promote = sorted({s for d, s in reuse.items() if d % 2 == 1 and s % 2 == 0})
    a = [f for f in pass_frames(n, 'A') if f not in reuse] + promote
    b = [f for f in pass_frames(n, 'B') if f not in reuse and f not in promote]
    return [f for f in a + b if f not in done]


def validate_order(seq, n):
    """Refuse an order that is not a permutation of 1..n with every odd frame before any even frame."""
    if sorted(seq) != list(range(1, n + 1)):
        missing = sorted(set(range(1, n + 1)) - set(seq)); dup = len(seq) - len(set(seq))
        raise ValueError('order is not a permutation of 1..%d (missing %s, duplicates %d)' % (n, missing[:5], dup))
    seen_even = False
    for f in seq:
        if f % 2 == 0:
            seen_even = True
        elif seen_even:
            raise ValueError('odd frame %d after an even frame: pass B started before pass A finished' % f)
    return True


PNG_SIG = b'\x89PNG\r\n\x1a\n'


# Expected render output (kit/render_preset.py: PNG RGBA 8-bit, 1280x720; Unit 1 GEN f_0001 IHDR =
# 00000500 000002d0 08 06 00 00 00). Every IHDR field is compared, not only the size.
EXPECT = dict(w=1280, h=720, bit_depth=8, color_type=6, compression=0, filter=0, interlace=0)
_BPP = {(6, 8): 4}          # bytes per pixel for the expected format(s); others never reach the inflate check
APNG = (b'acTL', b'fcTL', b'fdAT')


def png_check(path, w=1280, h=720, min_bytes=1024, expect=None):
    """Structural PNG check of a rendered frame against the expected output. Returns (ok, reason).
    See png_check_bytes for the complete, finite rule list."""
    try:
        b = open(path, 'rb').read()
    except OSError:
        return False, 'missing'
    return png_check_bytes(b, w, h, min_bytes, expect)


def png_check_bytes(b, w=1280, h=720, min_bytes=1024, expect=None):
    """A frame is DONE only if every rule below holds (W3C REC-PNG 3rd ed.: sec. 5.3 chunk layout + CRC-32 over
    type+data, sec. 5.6 chunk ordering, sec. 11.2.2 IHDR, sec. 11.2.4 IDAT, sec. 10 zlib; APNG chunks acTL/fcTL/fdAT).
    The list is finite so a review checks it item by item.

    File:   F1 size >= min_bytes (fast pre-filter only)   F2 8-byte PNG signature   F3 nothing after IEND.
    Chunks: C1 every chunk length|type|data|CRC complete (no truncation)   C2 every CRC-32 valid
            C3 every chunk type is 4 ASCII letters.
    IHDR (all 7 fields + framing, compared to EXPECT = the render preset):
            H0 first chunk is IHDR, length exactly 13, exactly one IHDR in the file
            H1 width   H2 height   H3 bit depth 8   H4 colour type 6 (RGBA)   H5 compression 0
            H6 filter method 0   H7 interlace 0.
    Order (critical chunks):
            O1 at least one IDAT   O2 IDATs consecutive (no other chunk between two IDATs)
            O3 IEND last, length 0   O4 PLTE (optional for RGBA) only once, after IHDR, before the first IDAT
            O5 any OTHER critical chunk (first letter upper-case) fails -- the spec says a decoder must stop on an
               unknown critical chunk; no APNG: acTL/fcTL/fdAT fail (animated PNG, not one rendered frame).
    Image data:
            D1 the concatenated IDAT zlib stream inflates to its end (eof, no bytes left over)
            D2 inflated size == height x (1 + width x 4) exactly   D3 every scanline filter byte in 0..4.
    Deliberately ignored (no effect on the 8-bit RGBA pixels ffmpeg reads, or Blender writes them by choice):
            ancillary chunks other than APNG (eXIf, oFFs, pHYs, tEXt, zTXt, iTXt, gAMA, cHRM, sRGB, iCCP, tIME,
            bKGD, sBIT, tRNS, ...) and their position rules; pixel VALUES (a valid frame with wrong content is the
            every-frame compare's job, not a done-check). Reconstructing filtered pixels (unfiltering) is not done;
            D1-D3 already prove the stream is complete and the right shape."""
    e = dict(EXPECT, w=w, h=h, **(expect or {}))
    if len(b) < min_bytes:
        return False, 'tiny %d B' % len(b)
    if b[:8] != PNG_SIG:
        return False, 'bad signature'
    i, n_chunk, last = 8, 0, None
    seen_idat = idat_closed = False
    plte = 0
    idat = []
    while i < len(b):
        if i + 12 > len(b):
            return False, 'truncated chunk header at %d' % i
        ln, = struct.unpack('>I', b[i:i + 4]); typ = b[i + 4:i + 8]
        if not all(65 <= c <= 90 or 97 <= c <= 122 for c in typ):
            return False, 'bad chunk type %r at %d' % (typ, i)
        if i + 12 + ln > len(b):
            return False, 'truncated %s chunk at %d' % (typ.decode('latin-1'), i)
        data = b[i + 8:i + 8 + ln]
        crc, = struct.unpack('>I', b[i + 8 + ln:i + 12 + ln])
        if zlib.crc32(typ + data) & 0xffffffff != crc:
            return False, 'bad CRC in %s at %d' % (typ.decode('latin-1'), i)
        t = typ.decode('latin-1')
        if n_chunk == 0 and typ == b'IHDR':
            if ln != 13:
                return False, 'first chunk not IHDR'
            pw, ph, bd, ct, cm, fm, im = struct.unpack('>IIBBBBB', data)
            if (pw, ph) != (e['w'], e['h']):
                return False, 'size %dx%d, expected %dx%d' % (pw, ph, e['w'], e['h'])
            got = dict(bit_depth=bd, color_type=ct, compression=cm, filter=fm, interlace=im)
            for k, v in got.items():
                if v != e[k]:
                    return False, 'IHDR %s %d, expected %d' % (k, v, e[k])
        elif typ == b'IHDR':
            return False, 'second IHDR at %d' % i
        elif typ in APNG:
            return False, 'APNG chunk %s (animated PNG, not a frame)' % t
        elif typ == b'IDAT':
            if idat_closed:
                return False, 'IDAT chunks not consecutive (at %d)' % i
            seen_idat = True; idat.append(data)
        elif typ == b'PLTE':
            plte += 1
            if plte > 1 or seen_idat:
                return False, 'PLTE repeated or after IDAT'
        elif typ == b'IEND':
            if ln != 0:
                return False, 'IEND with data'
        elif typ[0] < 97:   # upper-case first letter = critical chunk we do not know
            return False, 'unknown critical chunk %s' % t
        if seen_idat and typ != b'IDAT':
            idat_closed = True
        n_chunk += 1
        last = typ
        i += 12 + ln
        if typ == b'IEND':
            break
    if last != b'IEND':
        return False, 'no IEND'
    if i != len(b):
        return False, 'bytes after IEND'
    if not seen_idat:
        return False, 'no IDAT'
    bpp = _BPP.get((e['color_type'], e['bit_depth']))
    if bpp is None:
        raise ValueError('no scanline rule for expected format %r' % (e,))
    row = 1 + e['w'] * bpp; want = e['h'] * row
    z = zlib.decompressobj()
    try:
        raw = z.decompress(b''.join(idat), want + 1)
    except zlib.error as ex:
        return False, 'IDAT zlib error: %s' % ex
    if not z.eof or z.unconsumed_tail or z.unused_data:
        return False, 'IDAT zlib stream incomplete or has extra data'
    if len(raw) != want:
        return False, 'IDAT inflates to %d B, expected %d' % (len(raw), want)
    if any(raw[k] > 4 for k in range(0, want, row)):
        return False, 'bad scanline filter byte'
    return True, 'ok'


def _path(folder, f):
    return os.path.join(folder, PATTERN % f)


def done_frames(folder, n, w=1280, h=720):
    """Frames whose PNG passes png_check. 0-byte, tiny, truncated, bad-CRC, wrong-size files are NOT done."""
    return {f for f in range(1, n + 1) if png_check(_path(folder, f), w, h)[0]}


def damaged_frames(folder, n, w=1280, h=720):
    out = {}
    for f in range(1, n + 1):
        p = _path(folder, f)
        if os.path.lexists(p):
            ok, why = png_check(p, w, h)
            if not ok:
                out[f] = why
    return out


def quarantine(folder, n, w=1280, h=720):
    """Move damaged frames aside (recoverable, folder/_damaged/) so Blender's no-overwrite re-renders them."""
    bad = damaged_frames(folder, n, w, h)
    if bad:
        q = os.path.join(folder, '_damaged'); os.makedirs(q, exist_ok=True)
        stamp = time.strftime('%Y%m%d-%H%M%S')
        for f in sorted(bad):
            shutil.move(_path(folder, f), os.path.join(q, (PATTERN % f) + '.' + stamp))
    return sorted(bad)


def _check_reuse(n, reuse):
    reuse = {int(k): int(v) for k, v in (reuse or {}).items()}
    for d, s in reuse.items():
        if not (1 <= d <= n and 1 <= s <= n) or d == s:
            raise ValueError('reuse pair %d<-%d outside 1..%d or self' % (d, s, n))
        if s in reuse:
            raise ValueError('reuse source %d is itself a reuse destination (chain)' % s)
    return reuse


def apply_reuse(folder, n, reuse, w=1280, h=720):
    """Copy evaluated-identical frames (dst <- src) BEFORE remaining() is listed. Copies only from a done
    source onto a not-done destination; returns the destinations written."""
    reuse = _check_reuse(n, reuse); done = done_frames(folder, n, w, h); wrote = []
    for d, s in sorted(reuse.items()):
        if s in done and d not in done:
            tmp = _path(folder, d) + '.tmp'
            shutil.copyfile(_path(folder, s), tmp); os.replace(tmp, _path(folder, d)); wrote.append(d)
    return wrote


def after_pass(folder, n, reuse=None, w=1280, h=720):
    """Run after EVERY pass (and at resume, before listing): quarantine damaged frames, then copy every reuse
    destination whose source is now done -- including sources rendered in the pass that just finished (pass A
    renders an even source promoted for an odd destination; pass B renders sources of even destinations).
    Returns dict(quarantined, copied, preview_ready, preview_missing, final_ready, final_missing)."""
    moved = quarantine(folder, n, w, h)
    wrote = apply_reuse(folder, n, reuse, w, h) if reuse else []
    pr, pm = preview_ready(folder, n)
    fr, fm = final_ready(folder, n)
    return dict(quarantined=moved, copied=wrote, preview_ready=pr, preview_missing=pm,
                final_ready=fr, final_missing=fm)


def final_ready(folder, n):
    """Every frame 1..n must pass png_check."""
    d = done_frames(folder, n)
    missing = [f for f in range(1, n + 1) if f not in d]
    return (not missing), missing


def preview_ready(folder, n):
    """Every odd frame must pass png_check (missing OR damaged -> not ready)."""
    d = done_frames(folder, n)
    missing = [f for f in pass_frames(n, 'A') if f not in d]
    return (not missing), missing


def preview_args(folder, n, wav, out_mp4, workdir, threads=2):
    """ffmpeg argv: odd frames as a 15 fps sequence (symlinked 1..k in workdir), output 30 fps (each image
    shown twice), full audio, kit/encode colour (BT.709 tags) and audio settings."""
    ok, missing = preview_ready(folder, n)
    if not ok:
        raise ValueError('preview refused: %d odd frames missing, e.g. %s' % (len(missing), missing[:5]))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
    import encode
    os.makedirs(workdir, exist_ok=True)
    for name in os.listdir(workdir):
        if name.startswith('p_') and name.endswith('.png'):
            os.unlink(os.path.join(workdir, name))
    for k, f in enumerate(pass_frames(n, 'A'), 1):
        os.symlink(os.path.abspath(os.path.join(folder, PATTERN % f)), os.path.join(workdir, 'p_%05d.png' % k))
    # Input at 15 images/s; encode.VIDEO carries '-r 30' which repeats each image twice (no blending).
    return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', '15', '-i', os.path.join(workdir, 'p_%05d.png'),
            '-i', wav, '-map', '0:v', '-map', '1:a', *encode.VIDEO, '-threads', str(threads), *encode.AUDIO,
            '-shortest', *encode.MUX, out_mp4]


def run_preview(argv, n):
    """Run the preview ffmpeg argv. ffmpeg exits 0 on a truncated PNG and only prints one error line, then
    repeats the neighbour frame, so rc is not proof: any stderr line at -v error is a failure, and the output
    must hold exactly n frames (odd frames held twice; -shortest trims to the audio)."""
    if '-v' not in argv or argv[argv.index('-v') + 1] != 'error':
        raise ValueError('preview argv must run ffmpeg at -v error')
    r = subprocess.run(argv, capture_output=True, text=True)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    if r.returncode != 0 or lines:
        raise RuntimeError('preview ffmpeg failed rc=%d: %s' % (r.returncode, ' | '.join(lines[:5])))
    out = argv[-1]
    got = int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                                       '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out]).strip())
    if got != n:
        raise RuntimeError('preview has %d frames, expected %d' % (got, n))
    return got


if __name__ == '__main__':
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['order', 'remaining', 'after-pass', 'ready'])
    ap.add_argument('n', type=int); ap.add_argument('--folder'); ap.add_argument('--reuse', help='JSON {dst: src}')
    a = ap.parse_args()
    reuse = json.load(open(a.reuse)) if a.reuse else None
    if a.cmd == 'order':
        print(' '.join(map(str, order(a.n))))
    elif a.cmd == 'remaining':
        # resume (AGENTS.md Dec 25 03:08): quarantine damaged, copy reuse, THEN list what is left
        st = after_pass(a.folder, a.n, reuse)
        if st['quarantined'] or st['copied']:
            print('quarantined %s; reuse copied %d' % (st['quarantined'][:10], len(st['copied'])), file=sys.stderr)
        print(' '.join(map(str, remaining(a.n, done_frames(a.folder, a.n), reuse))))
    else:
        # 'after-pass' (the render command calls it after pass A and after pass B) and 'ready' both apply
        # quarantine + reuse first, so readiness counts copied frames with no manual rerun.
        st = after_pass(a.folder, a.n, reuse)
        print(json.dumps(dict(quarantined=st['quarantined'], copied=len(st['copied']),
                              ready=st['preview_ready'], missing_or_damaged_odd=len(st['preview_missing']),
                              first=st['preview_missing'][:5], final_ready=st['final_ready'],
                              final_missing=len(st['final_missing']), damaged=damaged_frames(a.folder, a.n))))
