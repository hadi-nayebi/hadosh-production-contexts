"""The first return to English, on the existing language map."""

import cv2 as cv
import numpy as np

from language_space import label

WORDS = ("the", "concept", "of", "boatness")
WORD_CENTERS = (472, 581, 674, 795)
# Illustrative starting directions. Repeated words keep the same symbol.
DIRECTIONS = {
    "the": ((.61, -.72, .33), (182, 191, 123)),
    "concept": ((-.36, -.73, -.58), (221, 163, 219)),
    "of": ((-.72, .46, .52), (120, 194, 231)),
    "boatness": ((.83, -.46, -.31), (164, 218, 239)),
}


def sphere(im, center, word, progress, arrow):
    if progress <= 0:
        return
    direction, color = DIRECTIONS[word]
    color = np.array(color)
    center = np.array(center, dtype=float)
    radius = 26 * (.82 + .18 * progress)
    stroke = tuple(map(int, (color * .77 * progress)))
    position = tuple(np.rint(center).astype(int))
    for axes, angle in [((radius, radius), 0), ((radius, radius * .36), -13),
                        ((radius * .4, radius), 24)]:
        cv.ellipse(im, position, tuple(round(v) for v in axes),
                   angle, 0, 360, stroke, 1, cv.LINE_AA)
    x, y, z = direction
    endpoint = center + np.array([x + .2 * z, y - .16 * z]) * radius * .81
    arrow(im, center, endpoint, color * progress, 3.5)


def phrase(im, time, start, symbols, ease, arrow):
    for i, (word, center) in enumerate(zip(WORDS, WORD_CENTERS)):
        opacity = ease(time, start, start + .46)
        label(im, word, [center, 491], (224, 231, 224), opacity, 1.04)
        cue = symbols + .13 * i
        progress = ease(time, cue, cue + .40)
        sphere(im, (center, 537), word, progress, arrow)
