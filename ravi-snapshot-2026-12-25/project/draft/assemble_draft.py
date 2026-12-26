"""Assemble draft videos (Hadi 15:29 Dec 25, H143). Plain Python + ffmpeg, never Blender.

  chunk   one chunk's draft frames (global grid every STEP frames, default 3; H147), each held until the next
          rendered frame (draft_core.held_frames) at 30 fps, with the unit audio
          cut to exactly that chunk's frames (atrim, sample-exact), kit/encode VIDEO/AUDIO (BT.709 tagged).
  unit    every chunk of the unit in table order as ONE image sequence + the WHOLE unit audio (never concatenated
          chunk audio: AAC priming at every chunk join would click, and music must stay one continuous run).
  joined  earlier units (locked finals or drafts) + this unit's draft: each part's video scaled once to the draft
          size, joined with kit/encode.join (copy after identical-params proof), audio = the audio track of an
          already published/assembled joined film or wav given with --audio (copied, never re-mixed -- music rule).

Refuses by name: an invalid chunk table, any draft (grid) frame of a chunk missing or failing png_check at draft size,
ffmpeg rc != 0 or any stderr line, a frame count that is not exact, missing BT.709 tags, audio/video length
mismatch > 1 frame, a joined run without --audio.
DRAFT-PRESET-2 bindings: chunk/unit need --blend; a chunk whose manifest.json is missing or names another blend
SHA, range or percent is refused (a unit draft mixing blends must name each differing chunk with
--chunk-blend cNN=PATH). Audio: --wav must be exactly the unit length (PCM to the sample); joined --audio exactly
the joined length (AAC within one codec frame). Report records every blend and audio SHA-256.
"""
import argparse, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draft_core as D  # noqa: E402
import encode as E      # noqa: E402  (kit, read-only, path set by draft_core)

FPS = D.FPS


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    if r.returncode or lines:
        raise RuntimeError('ffmpeg rc=%d: %s' % (r.returncode, ' | '.join(lines[:5])))


def nframes(mp4):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
               '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', mp4]).strip())


def dur(mp4, sel):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', sel, '-show_entries',
                 'stream=duration', '-of', 'csv=p=0', mp4]).strip())


def size(mp4):
    s = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                 'stream=width,height', '-of', 'csv=p=0', mp4]).decode().strip()
    w, h = s.split(',')
    return int(w), int(h)


def _link_seq(frames_with_folders, workdir):
    os.makedirs(workdir, exist_ok=True)
    for name in os.listdir(workdir):
        if name.startswith('p_') and name.endswith('.png'):
            os.unlink(os.path.join(workdir, name))
    for k, (folder, f) in enumerate(frames_with_folders, 1):
        os.symlink(os.path.abspath(os.path.join(folder, D.PATTERN % f)), os.path.join(workdir, 'p_%05d.png' % k))
    return os.path.join(workdir, 'p_%05d.png')


def seq_args(seq, wav, out, nout, window=None, threads=2):
    """One linked image per OUTPUT frame at 30 images/s (held frames are repeated links, draft_core.held_frames),
    so any step holds exactly; exactly nout frames out."""
    af = []
    if window is not None:
        s, e = window
        af = ['-af', 'atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS' % (s, e)]
    return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(FPS), '-i', seq, '-i', wav,
            '-map', '0:v', '-map', '1:a', *E.VIDEO, '-threads', str(threads), *af, *E.AUDIO,
            '-frames:v', str(nout), '-shortest', *E.MUX, out]


def _verify(out, nout, rep, percent=None):
    got = nframes(out)
    if got != nout:
        raise RuntimeError('%s has %d frames, expected %d' % (out, got, nout))
    ok, s = E.check(out)
    if not ok:
        raise RuntimeError('%s not BT.709 tagged: %r' % (out, s))
    if size(out) != D.draft_size(percent):
        raise RuntimeError('%s size %r != draft %r' % (out, size(out), D.draft_size(percent)))
    v, a = dur(out, 'v:0'), dur(out, 'a:0')
    if abs(v - a) > 1.0 / FPS + 0.03:
        raise RuntimeError('%s video %.3f s vs audio %.3f s' % (out, v, a))
    rep.update(frames=got, video_s=v, audio_s=a)


def _audio(wav, frames, what):
    p = D.audio_problems(wav, frames)
    if p:
        raise SystemExit('REFUSED %s audio: %s' % (what, '; '.join(p)))
    return D.sha256_file(wav)


def _blend_sha(blend, what):
    if not blend or not os.path.isfile(blend):
        raise SystemExit('REFUSED %s: --blend (the blend that drew the frames) is required, got %r' % (what, blend))
    return D.sha256_file(blend)


def _manifest(folder, unit, c, sha, what, step=None, percent=None, samples=None):
    mp = D.manifest_problems(folder, unit, c, sha, step, percent, samples)
    if mp:
        raise SystemExit('REFUSED %s chunk %s: frames not bound to this blend and its inputs: %s' % (what, c['id'], '; '.join(mp)))


def assemble_chunk(root, unit, cid, n, wav, out, work, blend=None, step=None, percent=None, samples=None):
    t = D.load_table(root, unit, n); c = D.find_chunk(t, cid)
    folder = D.chunk_folder(root, unit, cid)
    sha = _blend_sha(blend, 'chunk %s' % cid)
    _manifest(folder, unit, c, sha, 'chunk draft', step, percent, samples)
    wsha = _audio(wav, n, 'chunk %s (unit wav)' % cid)
    p = D.frame_problems(folder, c, step, percent)
    if p:
        raise SystemExit('REFUSED chunk %s: %d draft frames missing/damaged, e.g. %s' %
                         (cid, len(p), ['%d:%s' % (f, p[f]) for f in sorted(p)[:5]]))
    seq = _link_seq([(folder, f) for f in D.held_frames(c, step)], work)
    nout = D.output_frames(c)
    run(seq_args(seq, wav, out, nout, window=D.chunk_audio_window(c)))
    rep = {'kind': 'chunk', 'unit': unit, 'chunk': cid, 'range': [c['start'], c['end']],
           'step': D._step(step), 'percent': D._pct(percent), 'samples': D._samples(samples),
           'blend_sha256': sha, 'wav': os.path.abspath(wav), 'wav_sha256': wsha}
    _verify(out, nout, rep, percent)
    return rep


def assemble_unit(root, unit, n, wav, out, work, blend=None, chunk_blends=None, step=None, percent=None,
                  samples=None):
    t = D.load_table(root, unit, n); items, bad = [], {}
    chunk_blends = dict(chunk_blends or {})
    ids = [c['id'] for c in t['chunks']]
    unknown = sorted(set(chunk_blends) - set(ids))
    if unknown:
        raise SystemExit('REFUSED unit %s: --chunk-blend names unknown chunks %s' % (unit, unknown))
    sha = _blend_sha(blend, 'unit %s' % unit)
    shas = {}
    for c in t['chunks']:
        folder = D.chunk_folder(root, unit, c['id'])
        cs = _blend_sha(chunk_blends[c['id']], 'unit %s chunk %s' % (unit, c['id'])) if c['id'] in chunk_blends else sha
        _manifest(folder, unit, c, cs, 'unit %s' % unit, step, percent, samples)
        shas[c['id']] = cs
        p = D.frame_problems(folder, c, step, percent)
        if p:
            bad[c['id']] = sorted(p)[:5]
        items += [(folder, f) for f in D.held_frames(c, step)]
    if bad:
        raise SystemExit('REFUSED unit %s: chunks with missing/damaged draft frames %s' % (unit, bad))
    wsha = _audio(wav, n, 'unit %s' % unit)
    seq = _link_seq(items, work)
    run(seq_args(seq, wav, out, n))
    rep = {'kind': 'unit', 'unit': unit, 'chunks': ids, 'step': D._step(step), 'percent': D._pct(percent),
           'samples': D._samples(samples),
           'blend_sha256': sha, 'chunk_blend_sha256': shas,
           'mixed_blends': sorted(k for k, v in shas.items() if v != sha),
           'wav': os.path.abspath(wav), 'wav_sha256': wsha}
    _verify(out, n, rep, percent)
    return rep


def assemble_joined(parts, audio, out, work, threads=2, percent=None):
    if not audio:
        raise SystemExit('REFUSED joined: --audio (published joined film or its wav) is required; '
                         'joined audio is copied, never re-mixed')
    os.makedirs(work, exist_ok=True)
    w, h = D.draft_size(percent); vids, total = [], 0
    for i, p in enumerate(parts):
        q = os.path.join(work, 'part%02d-draftsize.mp4' % i)
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-map', '0:v',
             '-vf', 'scale=%d:%d:flags=lanczos,%s' % (w, h, E.COLOR_VF), *E.VIDEO[2:], '-threads', str(threads), q])
        total += nframes(q); vids.append(q)
    asha = _audio(audio, total, 'joined (--audio must be exactly the joined length)')
    jv = os.path.join(work, 'joined-video.mp4')
    E.join(vids, jv, os.path.join(work, 'join'), copy_only=True)
    acodec = ['-c:a', 'copy'] if audio.endswith('.mp4') else E.AUDIO
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', jv, '-i', audio, '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', *acodec, '-t', '%.6f' % (total / FPS), *E.MUX, out])
    rep = {'kind': 'joined', 'parts': parts, 'part_sha256': [D.sha256_file(p) for p in parts],
           'audio': audio, 'audio_sha256': asha}
    got = nframes(out)
    if got != total:
        raise RuntimeError('joined has %d frames, expected %d' % (got, total))
    ok, s = E.check(out)
    if not ok:
        raise RuntimeError('joined not BT.709 tagged: %r' % (s,))
    v, a = dur(out, 'v:0'), dur(out, 'a:0')
    if abs(v - a) > 0.05:
        raise RuntimeError('joined video %.3f s vs audio %.3f s' % (v, a))
    rep.update(frames=got, video_s=v, audio_s=a)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['chunk', 'unit', 'joined'])
    ap.add_argument('--root', default=os.path.join(D.PROJECT, 'draft'))
    ap.add_argument('--unit'); ap.add_argument('--chunk'); ap.add_argument('--frames', type=int)
    ap.add_argument('--wav'); ap.add_argument('--parts', nargs='+'); ap.add_argument('--audio')
    ap.add_argument('--blend'); ap.add_argument('--chunk-blend', action='append', default=[])
    ap.add_argument('--step', type=int, default=None); ap.add_argument('--percent', type=int, default=None)
    ap.add_argument('--samples', type=int, default=None)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    out = os.path.abspath(os.path.expanduser(a.out)); os.makedirs(os.path.dirname(out), exist_ok=True)
    work = out + '.work'; t0 = time.time()
    NAME_OK = set('abcdefghijklmnopqrstuvwxyz0123456789-')
    for what, v in (('--unit', a.unit), ('--chunk', a.chunk)):
        if v is not None and (not v or set(v) - NAME_OK or v.startswith('-')):
            raise SystemExit('REFUSED %s %r: lowercase letters, digits, dashes only' % (what, v))
    # KIT-BUILD-NO-CI-GATE-2: the report is bound to the exact MP4. Clear any old report FIRST (a failed run must not
    # leave a passing report beside a new picture), write the MP4 under a temp name, rename only after _verify passed,
    # then write the report (atomically) with the MP4's SHA-256.
    report = out + '.report.json'
    if os.path.lexists(report):
        os.unlink(report)
    root, ext = os.path.splitext(out)
    final_out, out = out, root + '.assembling' + (ext or '.mp4')
    try:
        rep = _assemble(a, out, work)
    except BaseException:
        if os.path.exists(out):
            os.unlink(out)
        raise
    os.replace(out, final_out); out = final_out
    rep['out'] = out; rep['out_sha256'] = D.sha256_file(out); rep['seconds'] = round(time.time() - t0, 1)
    tmp = report + '.tmp'
    json.dump(rep, open(tmp, 'w'), indent=1)
    os.replace(tmp, report)
    print('DRAFT OK', json.dumps(rep))
    return rep


def _assemble(a, out, work):
    if a.cmd == 'chunk':
        rep = assemble_chunk(a.root, a.unit, a.chunk, a.frames, a.wav, out, work, a.blend, a.step, a.percent, a.samples)
    elif a.cmd == 'unit':
        cb = {}
        for x in a.chunk_blend:
            k, sep, v = x.partition('=')
            if not sep or not k or not v or k in cb:
                raise SystemExit('REFUSED --chunk-blend %r: use cNN=PATH, each chunk once' % x)
            cb[k] = v
        rep = assemble_unit(a.root, a.unit, a.frames, a.wav, out, work, a.blend, cb, a.step, a.percent, a.samples)
    else:
        rep = assemble_joined([os.path.abspath(os.path.expanduser(p)) for p in (a.parts or [])], a.audio, out, work,
                              percent=a.percent)
    return rep


if __name__ == '__main__':
    main()
