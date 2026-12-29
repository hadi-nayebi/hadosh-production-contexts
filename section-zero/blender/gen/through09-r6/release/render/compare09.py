"""Compare two sets of PNG frames. Print RGB errors before video encoding."""
import argparse
import json

import numpy as np
from PIL import Image


def read(prefix, frame):
    with Image.open(f"{prefix}{frame}.png") as im:
        if im.size != (1280, 720):
            raise ValueError(f"Unexpected render dimensions {im.size}")
        return np.asarray(im.convert("RGB"), dtype=np.float64)


def compare(render, reference, frame):
    d = read(render, frame) - read(reference, frame)
    return {
        "frame": frame,
        "mean_abs": round(float(np.mean(np.abs(d))), 6),
        "signed_rgb": d.mean((0, 1)).round(6).tolist(),
        "fraction_abs_over_80": round(float((np.abs(d) > 80).mean()), 6),
        "rms": round(float(np.sqrt(np.mean(d * d))), 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("render_prefix")
    parser.add_argument("reference_prefix")
    parser.add_argument("frames", nargs="+", type=int)
    args = parser.parse_args()
    print(json.dumps([compare(args.render_prefix, args.reference_prefix, i)
                      for i in args.frames], indent=2))
