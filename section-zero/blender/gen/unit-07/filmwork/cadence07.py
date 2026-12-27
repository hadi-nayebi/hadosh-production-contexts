"""Cycles pose numbers for the 30 fps R1 cut. Motion after the material reveal runs on ones."""


def frames():
    return [
        *range(1, 151, 4),       # fixed opening with a slow glint
        *range(151, 356),        # axis names and the pair
        *range(465, 605),        # question holds through frame 464
        *range(605, 707, 8),     # read the three material colors
        *range(707, 2621),       # lift, withdrawal, transfers and orbit
    ]


if __name__ == '__main__':
    import sys
    a, b = map(int, sys.argv[1:])
    print(' '.join(str(f) for f in frames() if a <= f <= b))
