"""Render one moving copy of each vessel at 2D entry and clarify the speedboat's fixed mark."""
from pathlib import Path

import cv2 as cv
import numpy as np

import approved_direction as edit
import focused_review as film

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / 'Section-Zero-Direction-Workshop-Corrected.mp4'
PICTURE = ROOT / 'Section-Zero-Direction-Cue-Picture.mp4'
FIRST, LAST = 3776, 3793
SIZE = (1280, 720)

# Registration measured on the tray and fixed workshop props in the review cut.
# The transform carries the 1D tray pose into each original camera exposure.
POSES = (
    (1.,0.,0.),(1.0021,-1.,-1.),(1.0052,-3.,-1.),(1.0074,-4.3,-.6),
    (1.0132,-8.3,-1.6),(1.0184,-11.3,-1.6),(1.0244,-14.6,-3.),
    (1.0315,-19.4,-4.5),(1.0406,-25.2,-7.4),(1.052,-32.1,-10.4),
    (1.0628,-38.6,-13.2),(1.0697,-43.5,-13.4),(1.0761,-47.2,-14.1),
    (1.0839,-51.4,-15.1),(1.0894,-54.9,-15.1),(1.0967,-59.6,-16.4),
    (1.0977,-60.4,-14.9),(1.1041,-64.5,-18.1),
)
# Silhouettes exclude the plaques and the date tag. These are screen-space
# shapes in the same tray pose so each vessel can keep a single moving image.
ENTER = (
    [(376,313),(383,302),(433,303),(484,294),(482,311),(460,325),(413,335),(385,338),(377,332)],
    [(614,304),(623,291),(636,281),(651,267),(711,268),(724,274),(724,281),(734,284),
     (741,300),(772,309),(771,320),(713,331),(650,329),(616,321)],
    [(858,299),(867,279),(873,251),(889,226),(892,214),(887,210),(894,204),(907,193),
     (928,183),(933,154),(946,149),(952,165),(958,180),(973,184),(981,196),(976,211),
     (991,216),(996,190),(1010,190),(1024,198),(1025,211),(1032,226),(1048,257),
     (1042,272),(1035,299),(1023,324),(1006,332),(963,339),(906,336),(875,320)],
)
EXIT = (
    [(373,322),(379,315),(396,321),(431,319),(460,315),(486,309),(491,308),(490,319),
     (483,332),(469,343),(444,352),(410,355),(387,356),(377,351),(372,340)],
    [(624,335),(634,324),(640,314),(653,305),(677,305),(699,308),(710,310),
     (714,316),(714,320),(724,323),(729,329),(751,337),(750,341),
     (739,347),(718,352),(682,354),(650,352),(628,347)],
    [(880,316),(887,302),(890,286),(890,274),(898,263),(909,261),(910,254),(907,249),
     (914,249),(920,240),(938,239),(941,229),(944,218),(948,215),(953,224),
     (953,233),(963,240),(972,244),(973,252),(982,258),(988,252),(987,247),
     (994,247),(1002,251),(1011,252),(1012,257),(1006,261),(1008,269),(1020,286),
     (1018,293),(1011,296),(1006,321),(1000,335),(991,345),(972,352),(930,355),
     (905,351),(889,339)],
)

def matrix(pose):
    scale, x, y = pose
    return np.float32([[scale, 0, x], [0, scale, y]])

def matte(poly):
    m = np.zeros((720, 1280), np.uint8)
    cv.fillPoly(m, [np.asarray(poly, np.int32)], 255, cv.LINE_AA)
    return m

def rect(poly):
    a = np.asarray(poly)
    return a.min(axis=0), a.max(axis=0)

def entry_handler():
    first, last = film.frames(MASTER, FIRST, 1)[0], film.frames(MASTER, LAST, 1)[0]
    last = cv.warpAffine(last, cv.invertAffineTransform(matrix(POSES[-1])), SIZE, flags=cv.INTER_LINEAR)
    old_masks = [matte(p) for p in ENTER]
    new_masks = [matte(p) for p in EXIT]
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (13, 13))
    def clean_plate(im, masks):
        occupied = cv.dilate(np.maximum.reduce(masks), kernel)
        return cv.inpaint(im, occupied, 9, cv.INPAINT_TELEA)
    old_floor = clean_plate(first, old_masks)
    next_floor = clean_plate(last, new_masks)
    repair_area = cv.dilate(np.maximum.reduce(old_masks + new_masks), kernel)
    cv.fillConvexPoly(repair_area, np.int32([(375,291),(495,286),(498,352),(369,352)]),255)
    # The extra yacht exposure reaches below the final hull into the retiring nameplate.
    for a,b in (((619,342),(768,403)), ((355,343),(502,403)), ((873,344),(1041,405))):
        cv.rectangle(repair_area,a,b,255,-1)
    cv.fillConvexPoly(repair_area, np.int32([(615,325),(774,325),(773,376),(619,376)]),255)
    repair = cv.GaussianBlur(cv.dilate(repair_area, kernel), (0,0), 2.65).astype(np.float32)/255
    tiles = []
    for old, new, mask in zip(ENTER, EXIT, new_masks):
        a, b = rect(new)
        ax, ay = a - 2
        bx, by = b + 3
        alpha = cv.GaussianBlur(mask, (0,0), .72).astype(np.float32)/255
        crop = last[ay:by, ax:bx].astype(np.float32)
        opacity = alpha[ay:by, ax:bx]
        tiles.append((crop*opacity[...,None], opacity, np.array([ax, ay]), a,b, *rect(old)))

    def at(im, t):
        frame = round(t*30)
        if not FIRST < frame < LAST:
            return im
        pose = matrix(POSES[frame-FIRST])
        z = film.smooth(frame, FIRST, LAST-1)
        # Track the labels' retirement separately so a half-erased nameplate
        # cannot reappear underneath the moving vessel.
        retirement = film.smooth(frame, FIRST+2, FIRST+9)
        floor = cv.addWeighted(old_floor, 1-retirement, next_floor, retirement, 0)
        m = cv.warpAffine(repair, pose, SIZE)
        recovered = cv.warpAffine(floor, pose, SIZE)
        film.compose(im, (0,0,*SIZE), recovered, m[...,None])
        for ink, alpha, origin, p, q, initial_a, initial_b in tiles:
            extent = (initial_b-initial_a)*(1-z)+(q-p)*z
            relative = extent/(q-p)
            where = initial_a*(1-z)+p*z
            move = pose @ np.float32([[relative[0],0,where[0]+(origin[0]-p[0])*relative[0]],
                                     [0,relative[1],where[1]+(origin[1]-p[1])*relative[1]],
                                     [0,0,1]])
            color = cv.warpAffine(ink, move, SIZE)
            coverage = cv.warpAffine(alpha, move, SIZE)[...,None]
            im[:] = np.uint8(np.clip(np.rint(im*(1-coverage)+color),0,255))
        return im
    return at

def fixed_speedboat_mark():
    # The warm foot, at x=477/y=601, is already registered to the speedboat's
    # projection. Preserve the neighboring houseboat foot when the rim lights.
    box = (445, 480, 509, 624)
    x, y, X, Y = box
    silhouette = np.zeros((Y-y,X-x), np.uint8)
    cv.ellipse(silhouette,(477-x,601-y),(16,8),0,0,360,255,-1,cv.LINE_AA)
    protection = np.ones_like(silhouette, np.float32)
    cv.circle(protection,(487-x,604-y),4,0,-1,cv.LINE_AA)
    halo = cv.GaussianBlur(silhouette,(0,0),6).astype(np.float32)/255
    line_ink = np.zeros_like(silhouette)
    pale = np.zeros_like(silhouette)
    # The stamped warm guide terminates at the same registered footprint.
    for y0 in range(500,594,13):
        cv.line(pale,(477-x,y0-y),(477-x,y0+6-y),255,5,cv.LINE_AA)
        cv.line(line_ink,(477-x,y0-y),(477-x,y0+6-y),255,3,cv.LINE_AA)
    line_weight = line_ink.astype(np.float32)/255
    pale_weight = pale.astype(np.float32)/255
    def handler(im,time):
        lift=film.smooth(time,250.86,251.23)*(1-film.smooth(time,254.06,254.62))
        if not lift:return im
        cue=film.smooth(time,252.48,252.77)
        film.compose(im,box,np.array([217,235,249]),(pale_weight*lift*cue*.88)[...,None])
        film.compose(im,box,np.array([34,89,178]),(line_weight*lift*cue)[...,None])
        themed=im[y:Y,x:X].copy()
        cv.ellipse(themed,(477-x,601-y),(16,8),0,0,360,(224,244,254),-1,cv.LINE_AA)
        cv.ellipse(themed,(477-x,601-y),(13,6),0,0,360,(24,74,159),-1,cv.LINE_AA)
        cv.ellipse(themed,(477-x,601-y),(6,3),0,0,360,(129,208,253),-1,cv.LINE_AA)
        mask=(silhouette.astype(np.float32)/255)*protection
        film.compose(im,box,np.array([185,224,249]),(halo*protection*lift*cue*.72)[...,None])
        film.compose(im,box,themed,(mask*lift*(.66+.34*cue))[...,None])
        return im
    return handler

def main():
    edit.MASTER, edit.TARGET = MASTER, PICTURE
    edit.apply_patches([(FIRST/30,LAST/30,entry_handler), (250.86,254.62,fixed_speedboat_mark)], stem='cue-picture')

if __name__ == '__main__':
    main()
