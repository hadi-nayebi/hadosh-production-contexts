"""Finish the third-axis workshop orbit and differentiate the two adjacent vessels."""
from pathlib import Path
import sys

import cv2 as cv
import numpy as np
from scipy.interpolate import PchipInterpolator

import approved_direction as edit
import focused_review as film

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / 'Section-Zero-Direction-Visual-Review.mp4'
TARGET = ROOT / 'Section-Zero-Direction-Workshop-Corrected.mp4'
CAMERA_IN, CAMERA_OUT = 238.0, 243.43
PAIR_IN, PAIR_OUT = 264.63, 303.60
PUSH = 300.90

def registered_room():
    """Draw fixed walls and floor by intersecting rays with the existing world."""
    sys.path.insert(0, str(ROOT / 'scopes-1'))
    import spatial
    s = spatial.s
    v, u = np.mgrid[:720, :1280].astype(np.float32)
    table_corners = np.array([[-8, 2.35, 0], [8.5, 2.35, 0], [8.5, -7.5, 0], [-8, -7.5, 0]])
    left_matrix = cv.getPerspectiveTransform(np.float32([[p[1], p[2]] for p in s.left]), s.leftUV)
    back_matrix = cv.getPerspectiveTransform(np.float32([[p[0], p[2]] for p in s.back]), s.backUV)
    # A floor at the actual base of the walls supplies the area below the windows.
    floor_src = cv.resize(s.photo[573:695, 1148:1240], (300, 170))
    floor_src = cv.GaussianBlur(floor_src, (0, 0), 7)


    def plate(cam):
        eye, right, up, forward, focal = cam
        h = ((u - 640) / focal)[..., None]
        k = ((360 - 112.85395 * (focal - 1120) / 2927.93484 - v) / focal)[..., None]
        direction = forward + h * right + k * up
        def intersect(axis, plane):
            component = direction[..., axis]
            distance = (plane - eye[axis]) / np.where(abs(component) < 1e-7, 1e-7, component)
            return np.where(distance > 0, distance, np.inf)
        distances = np.stack([intersect(0, -7), intersect(1, 12), intersect(2, -2.4)], axis=-1)
        nearest = distances.argmin(axis=2)
        depth = distances.min(axis=2)
        points = eye + np.where(np.isfinite(depth), depth, 80)[..., None] * direction
        result = np.empty((720, 1280, 3), np.uint8)
        def sample(which, xy, matrix, source):
            yy, xx = np.where(nearest == which)
            if not len(yy):
                return
            coords = cv.perspectiveTransform(np.float32(xy[yy, xx]).reshape(-1, 1, 2), matrix).reshape(-1, 2)
            lookup = coords.reshape(-1, 1, 2)
            # Keep interpolation maps below OpenCV's 32767 row limit.
            for start in range(0, len(yy), 16000):
                sl = slice(start, start+16000)
                colors = cv.remap(source, lookup[sl], None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
                result[yy[sl], xx[sl]] = colors[:, 0]
        sample(0, points[..., [1, 2]], left_matrix, s.photo)
        sample(1, points[..., [0, 2]], back_matrix, s.photo)
        sample(2, points[..., :2], np.array([[10., 0., 145.], [0., 7., 65.], [0., 0., 1.]]), floor_src)
        return cv.GaussianBlur(result, (0, 0), 5.8)[:, :, ::-1]

    # Register the existing tray exposure to the spatial source. Subframe
    # interpolation prevents the room projection from stepping when the
    # previous export's timing falls between two source frames.
    clock = PchipInterpolator(
        np.arange(238., 243.41, .2),
        [7, 7, 7, 9, 12, 18, 25, 33, 41, 49, 56, 62, 68, 73,
         78, 83, 86, 91, 94, 99, 104, 110, 115, 121, 128, 135, 143, 143],
    )
    def at(im, time):
        if not CAMERA_IN <= time <= CAMERA_OUT:
            return im
        phase = float(s.ease(float(clock(min(time, 243.4))) / 143.1, 0., 1.))
        if time <= 238.40 or phase >= .997:
            return im
        cam = s.camera(phase)
        foreground = np.zeros(im.shape[:2], np.uint8)
        pts = s.project(cam, table_corners)
        cv.fillConvexPoly(foreground, np.int32(np.rint(16*pts)), 255, cv.LINE_AA, 4)
        margin = cv.dilate(foreground, np.ones((3, 3), np.uint8))
        background = 1 - cv.GaussianBlur(margin, (0, 0), 1.4).astype(np.float32)/255
        # The existing first and last room exposures are the entrance and exit.
        blend = film.smooth(time, 238.40, 238.74) * (1 - film.smooth(phase, .88, .997))
        film.compose(im, (0, 0, 1280, 720), plate(cam), (blend*background)[..., None])
        return im
    return at

def cutter_color():
    sys.path.insert(0, str(ROOT / 'scopes-0'))
    import workshop_geometry as geo

    origin = geo.origin3
    tips = {}
    for name in ('houseboat', 'cutter'):
        seat = np.asarray(geo.state['points'][name], float)
        tips[name] = geo.project(seat + [0, 0, geo.origin_world[2]])
    left, right = tips['houseboat'], tips['cutter']
    roi = (465, 232, 572, 488)
    x, y, X, Y = roi
    v, u = np.mgrid[y:Y, x:X].astype(np.float32)
    z = np.clip((v-origin[1])/(right[1]-origin[1]), 0, 1)
    cutter_x = origin[0]+(right[0]-origin[0])*z
    house_x = origin[0]+(left[0]-origin[0])*z
    split = (cutter_x+house_x)*.5
    cutter_side = np.clip((u-split+.65)/1.3, 0, 1)
    arrow_width = 5.5 + 6.5*np.clip((v-right[1]+27)/8, 0, 1)
    shaft_mask = cutter_side * np.clip(arrow_width-abs(u-cutter_x), 0, 1) * (v <= right[1]+2)
    shaft_mask *= np.clip((v-origin[1]-3)/10, 0, 1)
    # Color only the cutter's existing leader, from its tip to its plaque.
    leader_end = np.array([555., 478.])
    axis = leader_end-right
    parameter = ((u-right[0])*axis[0]+(v-right[1])*axis[1])/(axis@axis)
    distance = abs((u-right[0])*axis[1]-(v-right[1])*axis[0])/np.linalg.norm(axis)
    trace = np.clip((3.2-distance)/1.4, 0, 1)*(parameter >= .04)*(parameter <= .96)
    masks = np.stack([shaft_mask, trace], axis=-1).astype(np.float32)

    def tint(tile, active):
        b, g, r = cv.split(tile.astype(np.float32))
        # Saturation isolates the actual glaze from the wall, the muted grid and
        # warm reflected light. Preserve the modeled highlights and shadows.
        green = np.minimum(np.clip((g-r-9)/17, 0, 1), np.clip((b-r-4)/14, 0, 1))
        leader_green = np.clip((g-r-5)/12, 0, 1)*np.clip((g-b-11)/13, 0, 1)
        change = np.maximum(active[..., 0]*green, active[..., 1]*leader_green)
        tinted = np.stack([b*.50+1, g*1.10+8, np.minimum(255, g*1.36+43)], axis=-1)
        tile[...] = np.uint8(np.clip(np.rint(tile*(1-change[..., None])+tinted*change[..., None]),0,255))

    mask_full = np.zeros((720, 1280, 2), np.float32)
    mask_full[y:Y, x:X] = masks
    zoom = push_registration()
    photo = snapshot_registration()
    def apply_moved(im, moved):
        points = cv.findNonZero(np.uint8(np.max(moved, axis=2) > .01))
        if points is not None:
            a, b, width, height = cv.boundingRect(points)
            tint(im[b:b+height, a:a+width], moved[b:b+height, a:a+width])

    def at(im, time):
        if not PAIR_IN <= time < PAIR_OUT:
            return im
        frame = round(time*30)
        if 7957 <= frame < 8155:
            # The bordered photograph covers the live chart until it recedes.
            # Apply the color in each exposure's own coordinate system.
            scale_x, scale_y, left, top = photo(min(frame, 7995))
            move = np.array([[scale_x, 0, left], [0, scale_y, top]], dtype=np.float32)
            moved = cv.warpAffine(mask_full, move, (1280, 720))
            outside = masks.copy()
            px = np.clip(np.rint([left-2, left+1280*scale_x+2]).astype(int)-x, 0, X-x)
            py = np.clip(np.rint([top-2, top+720*scale_y+2]).astype(int)-y, 0, Y-y)
            outside[py[0]:py[1], px[0]:px[1]] = 0
            tint(im[y:Y, x:X], outside)
            apply_moved(im, moved)
        elif time <= PUSH:
            tint(im[y:Y, x:X], masks)
        else:
            index = frame-round(PUSH*30)
            if index < len(zoom):
                apply_moved(im, cv.warpAffine(mask_full, zoom[index], (1280, 720)))
        return im
    return at

def snapshot_registration():
    """Register the authored photograph using the fixed landmarks in its source."""
    samples = np.array([
        (7957, 1.009, 1.011, -6.11, -3.68),
        (7959, 1.005, 1.007, -5.0, -2.04),
        (7961, 0.989, 0.99, -1.06, 10.02),
        (7963, 0.96, 0.961, 6.99, 29.98),
        (7965, 0.92, 0.922, 16.88, 56.87),
        (7967, 0.872, 0.872, 28.96, 89.98),
        (7969, 0.816, 0.817, 42.92, 128.9),
        (7971, 0.754, 0.754, 58.98, 170.91),
        (7973, 0.688, 0.689, 74.93, 215.92),
        (7975, 0.619, 0.619, 92.92, 262.88),
        (7977, 0.55, 0.55, 109.92, 310.93),
        (7979, 0.481, 0.482, 127.9, 356.74),
        (7981, 0.416, 0.415, 143.9, 402.83),
        (7983, 0.353, 0.353, 159.8, 444.85),
        (7985, 0.297, 0.296, 173.71, 483.82),
        (7987, 0.248, 0.247, 186.79, 516.86),
        (7989, 0.208, 0.207, 196.75, 544.8),
        (7991, 0.178, 0.178, 204.9, 564.7),
        (7993, 0.16, 0.16, 208.91, 576.75),
        (7995, 0.156, 0.156, 209.75, 579.74),
    ])
    return PchipInterpolator(samples[:, 0], samples[:, 1:], axis=0)

def push_registration():
    """Track the established chart as the exit pan moves it out of frame."""
    start, stop = round(PUSH*30), round(PAIR_OUT*30)
    clip = film.frames(MASTER, start, stop-start)
    transform = np.eye(3)
    cumulative = [transform[:2].copy()]
    previous = cv.cvtColor(clip[0], cv.COLOR_BGR2GRAY)
    for frame in clip[1:]:
        current = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        roi = np.zeros(previous.shape, np.uint8)
        roi[38:675, 12:1150] = 255
        corners = cv.goodFeaturesToTrack(previous, 180, .014, 9, mask=roi)
        found, ok, _ = cv.calcOpticalFlowPyrLK(previous, current, corners, None, winSize=(23, 23), maxLevel=4)
        old = corners[ok[:, 0] == 1]
        new = found[ok[:, 0] == 1]
        step, _ = cv.estimateAffinePartial2D(old, new, method=cv.RANSAC, ransacReprojThreshold=1.2)
        if step is None:
            break
        transform = np.vstack([step, [0., 0., 1.]]) @ transform
        cumulative.append(transform[:2].copy())
        previous = current
    return cumulative

if __name__ == '__main__':
    edit.MASTER, edit.TARGET = MASTER, TARGET
    edit.apply_patches([(CAMERA_IN, CAMERA_OUT, registered_room), (PAIR_IN, PAIR_OUT, cutter_color)],
                       stem='workshop-review-picture')
