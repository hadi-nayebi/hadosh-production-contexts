#!/usr/bin/env python3
"""ASM-U2-PREVIEW (H136/H137): Unit 2 GEN preview (Pass A odd frames, 15 images/s held twice -> 30 fps)
plus joined Units 1-2 preview. Proven by U2-PREVIEW-DRYRUN on partial Pass A frames.

  real (after Pass A):  python3 unit2-build/preview/assemble_u2_preview.py --out ~/workspace/your_files/unit2-gen
  dry run (partial):    python3 unit2-build/preview/assemble_u2_preview.py --partial 800 --out <scratch>

Inputs (nothing hand-rolled):
  frames  unit2-build/render-gen/f_%04d.png -> preview.preview_args/run_preview (png_check every odd frame,
          refuses any missing/damaged one; ffmpeg at -v error, frame count must equal N).
  audio   Unit 2 shipped mix unit2-ravi-v1/work/audio/u2-v1.wav (U2-AUDIO kit-proven sample-identical; GEN keeps
          the shipped 2,748-frame timing, so the mix is unchanged).
  joined  Unit 1 GEN video (locked, published) + this preview's video via kit/encode.join (BT.709, stream params
          asserted identical or re-encoded once); joined audio = the audio track of the published
          Units-01-02-GEN.mp4 (Cut 16 continuous music join + music-stem tail fade, 4,104 frames), copied, never
          re-mixed. Partial mode trims that audio to the joined length.
Writes only --out and --out/work. Never touches render-gen, never runs Blender.
"""
import argparse, json, os, subprocess, sys, time

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit2-build/preview')
import encode as E
import preview as PV

N2, N1, FPS = 2748, 1356, 30
FRAMES = P + 'unit2-build/render-gen'
U2_WAV = P + 'unit2-ravi-v1/work/audio/u2-v1.wav'
U1_MP4 = os.path.expanduser('~/workspace/your_files/unit1-gen/Unit-01-GEN.mp4')
J12_MP4 = os.path.expanduser('~/workspace/your_files/unit1-gen/Units-01-02-GEN.mp4')


def frames(mp4):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
               '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', mp4]).strip())


def dur(mp4, sel):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', sel, '-show_entries',
                 'stream=duration', '-of', 'csv=p=0', mp4]).strip())


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    if r.returncode or lines:
        raise RuntimeError('ffmpeg rc=%d: %s' % (r.returncode, ' | '.join(lines[:5])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--partial', type=int, help='dry run: first N frames only (N even), via a symlink folder')
    a = ap.parse_args()
    out = os.path.abspath(os.path.expanduser(a.out)); work = os.path.join(out, 'work'); os.makedirs(work, exist_ok=True)
    t0 = time.time(); rep = {'t': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'partial': a.partial}
    n, folder = N2, FRAMES
    if a.partial:
        n = a.partial; assert n % 2 == 0 and 2 <= n <= N2
        folder = os.path.join(work, 'frames'); os.makedirs(folder, exist_ok=True)
        for f in PV.pass_frames(n, 'A'):
            dst = os.path.join(folder, PV.PATTERN % f)
            if not os.path.lexists(dst):
                os.symlink(os.path.join(FRAMES, PV.PATTERN % f), dst)
    ok, missing = PV.preview_ready(folder, n)
    if not ok:
        raise SystemExit('REFUSED: %d odd frames missing/damaged, e.g. %s' % (len(missing), missing[:10]))
    tag = '' if not a.partial else '-partial%d' % n
    u2 = os.path.join(out, 'Unit-02-GEN-preview%s.mp4' % tag)
    argv = PV.preview_args(folder, n, U2_WAV, u2, os.path.join(work, 'seq'))
    rep['u2_frames'] = PV.run_preview(argv, n)
    ok709, s = E.check(u2); assert ok709, s
    rep['u2_video_s'], rep['u2_audio_s'] = dur(u2, 'v:0'), dur(u2, 'a:0')
    assert abs(rep['u2_video_s'] - rep['u2_audio_s']) <= 1.0 / FPS + 0.03, rep
    # joined: video-only parts through kit join, then mux the published joined audio (copied)
    u2v = os.path.join(work, 'u2-video.mp4'); u1v = os.path.join(work, 'u1-video.mp4')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', u2, '-map', '0:v', '-c', 'copy', u2v])
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', U1_MP4, '-map', '0:v', '-c', 'copy', u1v])
    jv = os.path.join(work, 'joined-video.mp4')
    rep['join_parts'] = E.join([u1v, u2v], jv, os.path.join(work, 'join'))
    total = N1 + n
    j12 = os.path.join(out, 'Units-01-02-GEN-preview%s.mp4' % tag)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', jv, '-i', J12_MP4, '-map', '0:v', '-map', '1:a',
         '-c', 'copy', '-t', '%.6f' % (total / FPS), *E.MUX, j12])
    rep['joined_frames'] = frames(j12); assert rep['joined_frames'] == total, rep
    ok709, s = E.check(j12); assert ok709, s
    rep['joined_video_s'], rep['joined_audio_s'] = dur(j12, 'v:0'), dur(j12, 'a:0')
    assert abs(rep['joined_video_s'] - rep['joined_audio_s']) <= 0.05, rep
    rep['outputs'] = [u2, j12]; rep['seconds'] = round(time.time() - t0, 1)
    json.dump(rep, open(os.path.join(out, 'assemble-preview-report%s.json' % tag), 'w'), indent=1, default=str)
    print('PREVIEW OK', json.dumps(rep, default=str))


if __name__ == '__main__':
    main()
