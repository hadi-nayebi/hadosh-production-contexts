"""U3-CARD-CLEARANCE census: drawn frames of Rim | <boat> cards per dump.

Drawn uses gate_u3_gen.Dump.drawn itself (pres>0, alpha>ALPHA_ON,
max column scale>DRAWN_SCALE_EPS) so the census cannot drift from the
G11 subject rule. Refuses by name on missing/malformed inputs.
"""
import os
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
import gate_u3_gen as gate  # noqa: E402


def census(dump_dir, label):
    dpath = os.path.join(PROJ, dump_dir)
    if not os.path.isfile(os.path.join(dpath, label + ".json")):
        raise SystemExit(f"refused: dump header missing: {dump_dir}/{label}.json")
    meta, mw, pres, col, ch = gate.load_dump(dpath, label)
    d = gate.Dump(meta, mw, pres, col, ch)
    frames = meta.get("frames")
    if not (isinstance(frames, list) and len(frames) == 2):
        raise SystemExit(f"refused: {dump_dir}/{label} frames malformed: {frames!r}")
    cards = [k for k in d.keys if isinstance(k, str) and k.startswith("Rim | ")]
    if not cards:
        raise SystemExit(f"refused: {dump_dir}/{label} carries no Rim | card keys")
    rows = {}
    for k in cards:
        drawn = d.drawn(k)
        rows[k] = [d.frame(i) for i, v in enumerate(drawn) if v]
    return frames, rows


if __name__ == "__main__":
    for dump_dir, label in (("unit3-build/dump-gen", "gen"),
                            ("unit3-build/dump-gen-c02", "gen"),
                            ("unit3-build/dump-gen-c03", "gen"),
                            ("unit3-build/dump-gen", "v6")):
        (f0, f1), rows = census(dump_dir, label)
        total = sum(len(v) for v in rows.values())
        print(f"{dump_dir} [{label}] frames {f0}-{f1}: Rim cards drawn "
              f"{total} card-frames across {sum(1 for v in rows.values() if v)} cards")
        for k in sorted(rows):
            print(f"  {k}: {len(rows[k])} f  {gate._ranges(rows[k]) or 'none'}")
