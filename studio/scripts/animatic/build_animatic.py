"""Builds studio/03-animatic/animatic.blend (Video Sequencer) from the moving-board frames
and the v8 voice, and renders animatic.mp4.

Picture: one image strip per board, alternating channels 1 and 2; each film frame (30 fps)
shows the moving-board frame of its 10 fps grid (held 3 frames). At every board change a
0.4 s gamma cross (channel 4) dissolves the outgoing board, drawn on past its end, into the
incoming board, drawn from before its start; both carry the same camera, so only the drawing
changes. Fade to black 2:24.4-2:25.4 (channel 6). Voice (channel 8) at film 1.600 s = frame 48.
Channel 7 holds muted text strips (line number and time) for reviewers working in Blender;
they are not in the render, so the picture stays clean.

Run: python3.13 build_animatic.py [--render] [--step 3]
(Blender renders the edit to a near-lossless intermediate; ffmpeg only re-encodes it to the delivery spec.)
"""
import os
import sys
import glob
import argparse
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'boards')))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')

ROOT = '/home/claude/q4/wt/studio'
FR = os.path.join(ROOT, '03-animatic', 'frames')
OUTD = os.path.join(ROOT, '03-animatic')
VOICE = os.path.join(ROOT, '01-script', 'voice', 'Quadrillion-v8-take01.flac')
FILM = 4362
X = 6                      # dissolve half-length in frames (0.2 s)
VOICE_AT = 48


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--step', type=int, default=3)
    a = ap.parse_args()
    import bpy
    import moving_boards as M
    import v8_times
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = M.schedule()
    step = a.step

    def owner(g):
        t = g/30
        for i, (s, e, b) in enumerate(S):
            if s <= t < e:
                return i
        return len(S)-1

    grid = list(range(0, FILM, step))
    own = {g: owner(g) for g in grid}
    # first grid frame of each board
    first = {}
    for g in grid:
        first.setdefault(own[g], g)
    order = sorted(first, key=lambda i: first[i])

    def fpath(g, i, overlap):
        bid = S[i][2]['id']
        p = os.path.join(FR, f'x_{bid}_{g:05d}.jpg' if overlap else f'f_{g:05d}.jpg')
        if os.path.exists(p):
            return p
        # fallback: nearest existing frame of this board (a failed draw)
        cands = sorted(glob.glob(os.path.join(FR, f'f_*.jpg')), key=lambda q: abs(int(q[-9:-4])-g))
        for q in cands:
            if own.get(int(q[-9:-4])) == i:
                print('missing', os.path.basename(p), '-> using', os.path.basename(q))
                return q
        raise FileNotFoundError(p)

    sc = bpy.context.scene
    sc.name = 'animatic'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = 30, 1.0
    sc.frame_start, sc.frame_end = 0, FILM-1
    sc.view_settings.view_transform = 'Standard'
    se = sc.sequence_editor_create()
    strips = []
    for k, i in enumerate(order):
        G0 = first[i]
        G1 = first[order[k+1]] if k+1 < len(order) else FILM
        f0 = G0-X if k > 0 else 0
        f1 = G1+X if k+1 < len(order) else FILM
        files = []
        for f in range(f0, f1):
            g = (f//step)*step
            files.append(fpath(g, i, overlap=not (G0 <= f < G1)))
        bid = S[i][2]['id']
        st = se.strips.new_image(bid, files[0], 1+(k % 2), f0, fit_method='ORIGINAL')
        d0 = os.path.dirname(files[0])
        for p in files[1:]:
            if os.path.dirname(p) != d0:
                raise RuntimeError('frames must share one folder')
            st.elements.append(os.path.basename(p))
        assert st.frame_final_duration == f1-f0, (bid, st.frame_final_duration, f1-f0)
        strips.append((st, G0, G1))
    for k in range(1, len(strips)):
        G = strips[k][1]
        ef = se.strips.new_effect(f'x{k:02d}', 'GAMMA_CROSS', 4, G-X, length=2*X,
                                  input1=strips[k-1][0], input2=strips[k][0])
    # fade to black 2:24.4-2:25.4
    blk = se.strips.new_effect('black', 'COLOR', 6, 4332, length=FILM-4332)
    blk.color = (0, 0, 0)
    blk.blend_alpha = 0.0
    blk.keyframe_insert('blend_alpha', frame=4332)
    blk.blend_alpha = 1.0
    blk.keyframe_insert('blend_alpha', frame=4362)
    # voice
    snd = se.strips.new_sound('voice v8 take01', VOICE, 8, VOICE_AT)
    # reviewer labels (muted): line number and its time on the film clock
    for (n, s, e, txt) in v8_times.lines():
        f0, f1 = int(round(s*30)), int(round(e*30))+1
        tx = se.strips.new_effect(f'L{n:02d}', 'TEXT', 7, f0, length=max(f1-f0, 1))
        tx.text = f'line {n}  {v8_times.mmss2(s)}  {txt[:70]}'
        tx.font_size = 22
        tx.location = (0.02, 0.03)
        tx.anchor_x, tx.anchor_y = 'LEFT', 'BOTTOM'
        tx.use_box = True
        tx.mute = True
    # output
    ims = sc.render.image_settings
    try:
        ims.media_type = 'VIDEO'
    except Exception:
        pass
    ims.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format = 'MPEG4'
    ff.codec = 'H264'
    ff.gopsize = 30
    ff.use_max_b_frames = True
    ff.max_b_frames = 2
    ff.constant_rate_factor = 'PERC_LOSSLESS'     # intermediate; the delivery encode is below
    ff.ffmpeg_preset = 'GOOD'
    ff.audio_codec = 'AAC'
    ff.audio_bitrate = 192
    ff.audio_mixrate = 48000
    ff.audio_channels = 'MONO'
    raw = os.path.join(OUTD, 'animatic_raw.mp4')
    sc.render.filepath = raw
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTD, 'animatic.blend'), relative_remap=True)
    print('saved animatic.blend:', len(strips), 'board strips')
    if a.render:
        bpy.ops.render.render(animation=True, scene=sc.name)
        out = os.path.join(OUTD, 'animatic.mp4')
        # delivery encode: H.264 with a key frame exactly every second (GOP 30, no scene-cut keys),
        # the voice copied as Blender's AAC, moov atom first (fast start)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                        '-g', '30', '-keyint_min', '30', '-sc_threshold', '0', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
        os.remove(raw)
        print('wrote', out)


if __name__ == '__main__':
    main()
