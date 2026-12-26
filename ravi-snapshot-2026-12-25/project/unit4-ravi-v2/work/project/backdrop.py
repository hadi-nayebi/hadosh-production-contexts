"""Blender worker. Render only the workshop views requested by a frame range."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "opening"))
import stage
import move
import portal

def main():
    folder = Path(os.environ["CACHE"])
    unit = int(os.environ["UNIT"])
    frames = [int(x) for x in os.environ["VIEWS"].split(",")]
    s = stage.workshop()
    if unit == 2:
        stage.push(s)
    elif unit == 3:
        move.plane(s)
    elif unit == 4:
        move.volume(s)
        if frames[0] >= 1788:
            portal.build(s, 1788, 1908)
    destination = folder / f"u{unit}"
    destination.mkdir(parents=True, exist_ok=True)
    for frame in frames:
        prefix = "full" if unit == 4 and frame >= 1788 else "cam"
        stage.render(s, frame, destination / f"{prefix}{frame:04d}.png")

main()
