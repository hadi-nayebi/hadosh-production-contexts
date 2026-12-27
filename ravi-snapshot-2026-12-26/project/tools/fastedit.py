#!/usr/bin/env python3
"""Fast atomic change for a Direction unit: edit -> partial render -> splice -> verify.

Run from anywhere. Works on a WORKING COPY of the extracted Blender project
(never the only copy, never on GitHub). Stopwatch for each stage is printed and
saved as JSON next to the outputs.

  python3 fastedit.py --project WORK/cut13 --unit 6 --frames 1400 1460 \
      --edit my_edit.py --film film13.mp4 --unit-mp4 unit6-cut13.mp4 --out OUTDIR

--edit   : a bpy script run against the unit scene; it changes the scene. The
           wrapper saves the .blend afterwards (relative paths kept). Optional:
           omit it to re-render the window unchanged (identity test).
--frames : first and last LOCAL frame (1-based, inclusive) the change can affect.

What it does
 1. edit   : blender -b <unit scene> -P edit.py, then save.
 2. window : for each target MP4 (unit and/or full film) find the keyframes around
             the affected range: K1 = last keyframe <= first, K2 = first keyframe
             > last. Only frames K1..K2-1 get replaced, so every packet outside the
             window is stream-copied untouched.
 3. render : the project's own render.py renders the union window once (local frames).
 4. splice : ffmpeg segment muxer cuts the target at K1/K2 (stream copy), concat
             demuxer joins prefix + new window + suffix (stream copy, same method as
             render.py join()), original audio stream copied unchanged.
 5. verify : frame count, fps, size, audio packets identical, decoded frames outside
             the window byte-identical (framemd5), and which frames inside changed.
"""
import argparse, json, os, shutil, subprocess as sp, sys, tempfile, time
from pathlib import Path

BLENDER_DIR = Path.home() / 'workspace/tools/blender-4.3.2'
ENV = {**os.environ, 'PATH': f"{BLENDER_DIR}:{os.environ['PATH']}", 'PYTHONDONTWRITEBYTECODE': '1'}
FPS = 30


def run(cmd, **kw):
    return sp.run(cmd, check=True, env=ENV, **kw)


def out_of(cmd):
    return sp.check_output(cmd, env=ENV, text=True)


def keyframes(mp4):
    """1-based frame numbers of video keyframes (decode order == display order at keyframes)."""
    flags = out_of(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=flags',
                    '-of', 'csv=p=0', str(mp4)]).split()
    return [i for i, f in enumerate(flags, 1) if 'K' in f], len(flags)


def window(mp4, first, last):
    """Return (K1, K2) in the mp4's own 1-based frame numbering; frames K1..K2-1 are replaced."""
    kf, n = keyframes(mp4)
    k1 = max(k for k in kf if k <= first)
    later = [k for k in kf if k > last]
    k2 = later[0] if later else n + 1
    return k1, k2, n


def framemd5(mp4):
    lines = out_of(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(mp4), '-map', '0:v', '-f', 'framemd5', '-'])
    return [l.split(',')[-1].strip() for l in lines.splitlines() if l and not l.startswith('#')]


def audio_md5(mp4):
    lines = out_of(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(mp4), '-map', '0:a', '-c', 'copy', '-f', 'framemd5', '-'])
    return [l.split(',')[-1].strip() for l in lines.splitlines() if l and not l.startswith('#')]


def nframes(mp4):
    return int(out_of(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames',
                       '-of', 'csv=p=0', str(mp4)]).strip())


def splice(orig, clip, k1, k2, n, dest, tmp):
    """Replace frames k1..k2-1 of orig (1-based) with clip (exactly k2-k1 frames)."""
    tmp = Path(tmp)
    cuts = [c for c in (k1 - 1, k2 - 1) if 0 < c < n]
    pieces = []
    if cuts:
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(orig), '-map', '0:v', '-c', 'copy',
             '-f', 'segment', '-segment_frames', ','.join(map(str, cuts)), '-reset_timestamps', '1',
             str(tmp / 'seg%d.mp4')])
    segs = sorted(tmp.glob('seg*.mp4'), key=lambda p: int(p.stem[3:]))
    if k1 > 1:
        pieces.append((segs[0], k1 - 1))
    pieces.append((Path(clip), k2 - k1))
    if k2 <= n:
        pieces.append((segs[-1], n - k2 + 1))
    listing = tmp / 'parts.txt'
    listing.write_text('ffconcat version 1.0\n' + ''.join(
        f"file '{p.resolve()}'\nduration {c / FPS:.10f}\n" for p, c in pieces))
    joined = tmp / 'joined.mp4'
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(listing),
         '-c:v', 'copy', '-an', '-video_track_timescale', '15360', str(joined)])
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(joined), '-i', str(orig), '-map', '0:v', '-map', '1:a?',
         '-c', 'copy', '-movflags', '+faststart', str(dest)])
    return [str(p) for p, _ in pieces]


def packet_md5(mp4):
    """Hash of every compressed video packet (no decoding, fast)."""
    lines = out_of(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(mp4), '-map', '0:v', '-c', 'copy', '-f', 'framemd5', '-'])
    return [l.split(',')[-1].strip() for l in lines.splitlines() if l and not l.startswith('#')]


def decoded_md5(mp4, first, count):
    """Decoded-frame hashes for frames first..first+count-1 (first must be a keyframe)."""
    lines = out_of(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{(first - 1) / FPS:.6f}', '-i', str(mp4),
                    '-map', '0:v', '-frames:v', str(count), '-f', 'framemd5', '-'])
    return [l.split(',')[-1].strip() for l in lines.splitlines() if l and not l.startswith('#')]


def verify(orig, new, k1, k2, full=False):
    """Fast: packets outside the window must be byte-identical (stream copy, closed GOPs), and
    decoded frames are compared from one GOP before the window to one GOP after it, which
    proves both joins decode correctly. --full-verify decodes every frame instead."""
    report = {}
    if full:
        a, b = framemd5(orig), framemd5(new)
        report.update(frames_orig=len(a), frames_new=len(b), count_ok=len(a) == len(b))
        outside = [i + 1 for i in range(min(len(a), len(b))) if not (k1 <= i + 1 < k2) and a[i] != b[i]]
        report.update(method='full decode', outside_changed=len(outside), outside_first_bad=outside[:5])
    else:
        pa, pb = packet_md5(orig), packet_md5(new)
        report.update(frames_orig=len(pa), frames_new=len(pb), count_ok=len(pa) == len(pb))
        outside = [i + 1 for i in range(min(len(pa), len(pb))) if not (k1 <= i + 1 < k2) and pa[i] != pb[i]]
        kf, n = keyframes(new)
        lo = max([k for k in kf if k < k1] or [k1])
        hi = min([k for k in kf if k > k2] or [n + 1])
        a, b = decoded_md5(orig, lo, hi - lo), decoded_md5(new, lo, hi - lo)
        bad = [lo + i for i in range(len(a)) if not (k1 <= lo + i < k2) and (i >= len(b) or a[i] != b[i])]
        report.update(method='packets + decoded joins', outside_packets_changed=len(outside),
                      join_region=[lo, hi - 1], join_region_decoded_changed_outside_window=len(bad),
                      outside_changed=len(outside) + len(bad), outside_first_bad=(outside + bad)[:5])
        inside = [lo + i for i in range(len(a)) if k1 <= lo + i < k2 and i < len(b) and a[i] != b[i]]
        report.update(inside_changed=len(inside), inside_range=[inside[0], inside[-1]] if inside else None)
    report['audio_identical'] = audio_md5(orig) == audio_md5(new)
    report['ok'] = bool(report['count_ok'] and report['outside_changed'] == 0 and report['audio_identical'])
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--unit', type=int, required=True)
    p.add_argument('--frames', type=int, nargs=2, required=True, metavar=('FIRST', 'LAST'))
    p.add_argument('--edit', type=Path)
    p.add_argument('--film', type=Path)
    p.add_argument('--unit-mp4', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--full-window', action='store_true', help='re-render the whole keyframe window in Blender instead of only the affected frames')
    p.add_argument('--full-verify', action='store_true', help='decode every frame (slow, ~2-3 min for the film)')
    a = p.parse_args()
    proj = a.project.resolve(); a.out = a.out.resolve(); a.out.mkdir(parents=True, exist_ok=True)
    a.film = a.film.resolve() if a.film else None
    a.unit_mp4 = a.unit_mp4.resolve() if a.unit_mp4 else None
    spec = json.loads((proj / 'production.json').read_text())
    units = spec['units']; u = units[a.unit - 1]
    offset = sum(x['frames'] for x in units[:a.unit - 1])
    scene = proj / u['scene']
    t = {}; t0 = time.monotonic()

    # 1. edit
    s = time.monotonic()
    if a.edit:
        wrapper = a.out / '_apply_edit.py'
        wrapper.write_text(
            'import bpy, runpy\n'
            f'runpy.run_path({str(a.edit.resolve())!r}, run_name="__main__")\n'
            'bpy.ops.wm.save_mainfile(relative_remap=True)\n'
            'print("EDIT SAVED", bpy.data.filepath)\n')
        run(['blender', '--factory-startup', '-b', '-Y', str(scene), '--python-exit-code', '1', '-P', str(wrapper)],
            stdout=open(a.out / 'edit.log', 'w'), stderr=sp.STDOUT)
    t['edit_s'] = round(time.monotonic() - s, 2)

    # 2. windows (local frame numbers)
    first, last = a.frames
    targets = []
    if a.unit_mp4:
        k1, k2, n = window(a.unit_mp4, first, last)
        targets.append(('unit', a.unit_mp4, k1, k2, n, 0))
    if a.film:
        k1, k2, n = window(a.film, first + offset, last + offset)
        targets.append(('film', a.film, k1, k2, n, offset))
    if not targets:
        sys.exit('Give --unit-mp4 and/or --film')
    if a.full_window:
        lo = max(1, min(k1 - off for _, _, k1, _, _, off in targets))
        hi = min(u['frames'], max(k2 - 1 - off for _, _, _, k2, _, off in targets))
    else:   # render only the affected frames; window margins are re-encoded from the original
        lo, hi = first, last

    # 3. render union window once with the project's renderer
    s = time.monotonic()
    clip = a.out / f'render-u{a.unit}-{lo}-{hi}.mp4'
    if clip.exists(): clip.unlink()
    run(['python3', str(proj / 'render.py'), str(a.unit), str(clip), '--start', str(lo), '--end', str(hi),
         '--scene', str(scene)], cwd=proj, stdout=open(a.out / 'render.log', 'w'), stderr=sp.STDOUT)
    t['render_s'] = round(time.monotonic() - s, 2); t['render_frames'] = hi - lo + 1

    # 4 + 5. splice + verify each target
    s = time.monotonic(); results = {}
    for name, mp4, k1, k2, n, off in targets:
        with tempfile.TemporaryDirectory(dir=a.out) as tmp:
            piece = clip
            if (k1 - off, k2 - 1 - off) != (lo, hi):
                # Build this target's window: original frames K1..lo-1, new frames, original hi+1..K2-1.
                piece = Path(tmp) / 'window.mp4'
                ins, chain, n_in = [], '', 0
                pre, post = (lo + off) - k1, (k2 - 1) - (hi + off)
                if pre > 0:
                    ins += ['-ss', f'{(k1 - 1) / FPS:.6f}', '-i', str(mp4)]
                    chain += f'[{n_in}:v]trim=end_frame={pre},setpts=PTS-STARTPTS,setsar=1[p{n_in}];'; n_in += 1
                ins += ['-i', str(clip)]
                chain += f'[{n_in}:v]trim=start_frame={max(0, k1 - off - lo)}:end_frame={k2 - off - lo},setpts=PTS-STARTPTS,setsar=1[p{n_in}];'; n_in += 1
                if post > 0:
                    ins += ['-ss', f'{(hi + off) / FPS:.6f}', '-i', str(mp4)]
                    chain += f'[{n_in}:v]trim=end_frame={post},setpts=PTS-STARTPTS,setsar=1[p{n_in}];'; n_in += 1
                chain += ''.join(f'[p{i}]' for i in range(n_in)) + f'concat=n={n_in}:v=1:a=0,settb=1/{FPS},setpts=N[out]'
                run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', chain, '-map', '[out]',
                     '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                     '-video_track_timescale', '15360', str(piece)])
            assert nframes(piece) == k2 - k1, (nframes(piece), k2 - k1)
            dest = a.out / (Path(mp4).stem + '-edited.mp4')
            if dest.exists(): dest.unlink()
            splice(mp4, piece, k1, k2, n, dest, tmp)
        results[name] = {'output': str(dest), 'window_frames': [k1, k2 - 1]}
    t['splice_s'] = round(time.monotonic() - s, 2)
    s = time.monotonic()
    for name, mp4, k1, k2, n, off in targets:
        results[name]['verify'] = verify(mp4, results[name]['output'], k1, k2, a.full_verify)
    t['verify_s'] = round(time.monotonic() - s, 2)
    t['total_s'] = round(time.monotonic() - t0, 2)
    report = {'unit': a.unit, 'local_frames': [first, last], 'render_window_local': [lo, hi],
              'timings': t, 'targets': results}
    (a.out / 'fastedit-report.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    sys.exit(0 if all(r['verify']['ok'] for r in results.values()) else 1)


if __name__ == '__main__':
    main()
