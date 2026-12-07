"""Render the five approved Direction fixes over the released computer cut.

Use the existing Direction Continuity source directory on PYTHONPATH. Run:
    PYTHONPATH=source python render_approved.py baseline.mp4 review.mp4

Baseline is Five Direction Revisions (Drive 1L3GV76O_VNaxpEMQ1nAPazjkUN1zBP-6).
Review only: full-film source interval 05:04.567–07:36.267. The output is
151.300 s, including the 12-frame pause cut between the spoken lines.
Drive review: https://drive.google.com/file/d/1SjPMT9kMg4ttM1K3McWGJ8LSQUWl0CD3/view
"""
import argparse
from functools import lru_cache
from pathlib import Path
import subprocess as sp
import tempfile

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

from home_space import local_geometry
from render import C, D, W, H, circle, color, ease, line, local_offsets, names, pt
from shot_clock import pose_time
from workshop_geometry import origin_world, project, state

FPS = 30
END = 4551                         # full-film end reference 00:07:36.267
REMOVE = (2492, 2504)               # 12 frames of the room-tone hold after Beat 059
AXES = np.array([(270, 28), (-217, 42), (0, -194)])
RAIL = np.array([116, 139, 131])
LABEL = (213, 222, 212)
PAIR = ('houseboat', 'cutter')
TIPS = {name: C + local_offsets(1)[names.index(name)] for name in PAIR}
WORLD = np.array([state['points'][name] for name in names])
WORLD[:, 2] += origin_world[2]
MEAN = WORLD.mean(axis=0)
UNITS = np.array([np.linalg.norm(project(MEAN + u / 2) - project(MEAN - u / 2)) * .64
                  for u in np.eye(3)])
FONT = '/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'
# Give the question a stable plane. Catch up as the narrator proposes material,
# before the original wooden-home lift. Both ends join the released camera.
HOUSE_CLOCK = PchipInterpolator([134.4, 135.1, 137.0, 140.2, 141.3, 142.3],
                               [134.4, 135.0, 135.55, 136.05, 139.25, 142.3])


@lru_cache(maxsize=24)
def glyph(word, size, ink):
    font = ImageFont.truetype(FONT, size)
    left, top, right, bottom = font.getbbox(word)
    image = Image.new('RGBA', (right - left + 4, bottom - top + 4))
    ImageDraw.Draw(image).text((2-left, 2-top), word, font=font, fill=(*ink, 255))
    return np.array(image)


def composite(image, sprite, center, opacity):
    h, w = sprite.shape[:2]
    x, y = np.rint(np.array(center)-[w/2, h/2]).astype(int)
    region = image[y:y+h, x:x+w]
    alpha = sprite[:, :, 3:4].astype(np.float32) * (opacity/255)
    region[:] = region*(1-alpha) + sprite[:, :, :3]*alpha


def caption(image, word, center, size, opacity, ink=LABEL):
    composite(image, glyph(word, size, tuple(ink)), center, opacity)


def window(t, start, end, fade_in=.22, fade_out=.28):
    return ease(t, start, start+fade_in)*(1-ease(t, end-fade_out, end))


def overlay(image, draw, alpha):
    if alpha > .005:
        layer = image.copy()
        draw(layer)
        cv.addWeighted(layer, alpha, image, 1-alpha, 0, dst=image)


def axes_recall(image, t):
    for word, onset, rail in zip(('size', 'history', 'speed'),
                                  (17.36, 17.82, 18.45), AXES):
        def draw(layer):
            end = C + rail
            line(layer, C, C + rail*ease(t, onset-.1, onset+.23), RAIL, 1)
            caption(layer, word, end + [0, -18], 22, ease(t,onset,onset+.24))
        overlay(image, draw, window(t, onset-.10, 21.47, .26, .58))


def pair_guides(image, t):
    for index, (start, end) in enumerate(((66.69,67.27), (67.27,67.78), (67.78,69.23))):
        def draw(layer):
            ray = AXES[index] / np.linalg.norm(AXES[index])
            normal = np.array([-ray[1], ray[0]])
            line(layer, C-ray*145, C+AXES[index]*.88, RAIL, 1)
            # Compare the actual registered coordinate; the two parallel tracks
            # provide legibility while keeping their along-axis distances intact.
            for name, side in zip(PAIR, (-1, 1)):
                value = (WORLD[names.index(name)]-MEAN)[index]
                foot = C + ray * value*UNITS[index] + normal*5*side
                tip = TIPS[name]
                line(layer, tip, foot, np.asarray(color[name])*.64, 1)
                circle(layer, foot, 3.8, color[name])
                cv.circle(layer, pt(tip), 7*16, color[name], 1, cv.LINE_AA, 4)
        overlay(image, draw, window(t, start, end, .10, .12))


@lru_cache(maxsize=4)
def fleet(name):
    raw = cv.imread(str(D/'fleet'/f'{name}.png'), cv.IMREAD_UNCHANGED)
    x, y, w, h = cv.boundingRect(raw[:,:,3])
    return cv.resize(raw[y:y+h, x:x+w], (150, round(h*150/w)), interpolation=cv.INTER_CUBIC)


def purpose(image, t):
    for name, word, start, end, center in (
        ('houseboat','home',70.38,71.46,(374,491)),
        ('cutter','patrol',72.08,73.28,(905,489)),
    ):
        def draw(layer):
            tint = np.array(color[name])
            tag_edge = np.array([501,519] if name=='houseboat' else [710,519])
            edge = np.array([center[0]+(74 if name=='houseboat' else -74), center[1]+14])
            line(layer, tag_edge, edge, tint*.57, 1)
            composite(layer, fleet(name), center, .93)
            if name == 'houseboat':
                # Modest pool of warm light stays within the fleet cabin.
                x,y = center[0]+3,center[1]-15
                gl = layer[y-13:y+14,x-16:x+17]
                yy,xx=np.mgrid[-13:14,-16:17]
                beam=np.exp(-(xx**2/72+yy**2/55))[:,:,None] * .48 * ease(t,70.48,70.85)
                gl[:] = gl*(1-beam)+np.array([102,192,253])*beam
            caption(layer, word, (center[0],center[1]+58), 22, 1, tuple(tint))
        overlay(image, draw, window(t, start, end, .28, .22))


def question(image, t, picture_time):
    alpha = window(t, 133.94, 140.8, .32, .45)
    q = pose_time(picture_time)-121.4
    proj, _, _ = local_geometry(q, ease)
    def draw(layer):
        for word, delta, label, elbow in (
            ('floor area (sq m)', [240, 0], (1010,400), (926,399)),
            ('age (years)', [0,-155], (525,125), (592,139)),
        ):
            endpoint = C + proj(delta, 0)
            line(layer, C, endpoint, RAIL, 1)
            line(layer, endpoint, np.array(elbow), RAIL*.71, 1)
            caption(layer, word, label, 22, 1)
    overlay(image, draw, alpha)


def edit(image, t, picture_time):
    if 17.2 < t < 21.5:
        axes_recall(image, t)
    elif 66.6 < t < 69.24:
        pair_guides(image, t)
    elif 70.38 < t < 73.28:
        purpose(image, t)
    elif 133.94 < t < 140.8:
        question(image, t, picture_time)


def audio(source, target):
    cutin, cutout = (f/FPS for f in REMOVE)
    crossfade = .032
    filters = (f'[0:a]atrim=end={cutin+crossfade/2},asetpts=PTS-STARTPTS[a];'
               f'[0:a]atrim=start={cutout-crossfade/2}:end={END/FPS},asetpts=PTS-STARTPTS[b];'
               f'[a][b]acrossfade=d={crossfade}:c1=tri:c2=tri[out]')
    sp.run(['ffmpeg','-v','error','-y','-i',str(source),'-filter_complex',filters,
            '-map','[out]','-c:a','aac','-b:a','256k',str(target)],check=True)


def render(source, target):
    cv.setNumThreads(1)
    with tempfile.TemporaryDirectory() as tmp:
        sound = Path(tmp)/'audio.m4a'
        audio(source, sound)
        cap = cv.VideoCapture(str(source))
        if not cap.isOpened():
            raise RuntimeError(f'Could not open {source}')
        encoder = sp.Popen(['ffmpeg','-v','error','-y','-threads','4','-f','rawvideo',
            '-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0',
            '-i',str(sound),'-map','0:v','-map','1:a','-c:v','libx264','-threads:v','6',
            '-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709',
            '-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',
            str(target)], stdin=sp.PIPE)
        last = -1
        try:
            for frame in range(END):
                if REMOVE[0] <= frame < REMOVE[1]:
                    continue
                t = frame/FPS
                clock = float(HOUSE_CLOCK(t)) if 134.4 < t < 142.3 else t
                picture = round(clock*FPS)
                while last < picture:
                    ok, original = cap.read()
                    if not ok:
                        raise RuntimeError(f'Source ended at picture {last}')
                    last += 1
                image = original.copy()
                edit(image, t, picture/FPS)
                encoder.stdin.write(image.tobytes())
        finally:
            cap.release()
            encoder.stdin.close()
            status = encoder.wait()
        if status:
            raise RuntimeError(f'Encoder returned {status}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    render(args.baseline, args.output)
