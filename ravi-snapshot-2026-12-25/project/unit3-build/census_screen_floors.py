"""U3-SCREEN-FLOORS census: build the screen-floor tables for approved Unit 2 GEN and
the accepted Unit 3 v6 dump from .blend geometry (screen_floors_geom), run the check,
and write JSON reports. Information for the GEN spec; no Blender.

Run: python3 census_screen_floors.py <out_dir> [labels] [--sample N] [--reuse]
Every frame by default. --sample N measures every Nth frame and its report is marked
SAMPLED: information only, never a verdict (a step-3 sample once reported "14 heads all
pass" while 3 heads failed on single frames). --reuse loads table-<label>.json.

Film check beside a draft (U3-SCREEN-FLOORS-2; never called before Blender):
  python3 unit3-build/census_screen_floors.py gate <out_dir> --dump <dump_dir> <prefix>
          --blend <blend> [--blend <blend> ...] [--range FIRST-LAST]
Every frame, exit 0 PASS / 1 FAIL / 2 cannot judge (inputs). Recorded with
  python3 draft/film_gate.py record <unit> <chunk> screen-floors -- python3 \
      unit3-build/census_screen_floors.py gate <out_dir> --dump ... --range ...
from the project root, on the GEN scene's own eval dump; --blend lists the GEN .blend
then the linked libraries holding the objects' geometry (first match wins).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_screen_floors as C  # noqa: E402
import screen_floors_geom as G   # noqa: E402

SOURCES = {
    # label: (dump dir, prefix, [blend files holding the object data, first match wins])
    "u2gen": (os.path.join(ROOT, "unit2-build/dump"), "gen",
              [os.path.join(ROOT, "unit2-build/assets/u2_props.blend"),
               os.path.join(ROOT, "unit2-build/Picture-02-GEN.blend")]),
    "u3v6": (os.path.join(HERE, "dump"), "v6",
             [os.path.join(ROOT, "unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend")]),
}


def geometry(meta, blends, scratch):
    rows, _ = C.scope(meta)
    need = sorted({C.base_name(k) for k, _ in rows})
    geom, missing, used = {}, list(need), []
    for b in blends:
        if not missing:
            break
        B = G.S.open_blend(b, scratch)
        objs = G.S.objects(G.S.Reader(B))
        here = [n for n in missing if n in objs and objs[n]["data_code"] in ("ME", "CU")]
        if here:
            geom.update(G.extract(b, scratch, here))
            used.append({"path": os.path.relpath(b, ROOT), "sha256": sha256(b)})
        missing = [n for n in missing if n not in geom]
    if missing:
        raise C.FloorError(f"no geometry found for {missing}")
    return geom, used


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def run(label, out_dir, frame_step=1, reuse=False, source=None, frame_range=None):
    dump_dir, prefix, blends = source or SOURCES[label]
    meta = json.load(open(os.path.join(dump_dir, prefix + ".json")))
    tpath = os.path.join(out_dir, f"table-{label}.json")
    if reuse and os.path.exists(tpath):
        table = json.load(open(tpath))
        _, excluded = C.scope(meta)
        print(f"{label}: reusing {tpath} ({table['element_count']} elements)", flush=True)
    else:
        geom, used = geometry(meta, blends, os.path.join(out_dir, "scratch"))
        table, excluded = C.table_from_geometry(meta, geom, used)
        json.dump(table, open(tpath, "w"))
    dump = C.load_dump(dump_dir, prefix, [r["object"] for r in table["elements"]])
    ok, problems, stats = C.check_screen_floors(table, dump, frame_step=frame_step,
                                                frame_range=frame_range)
    rep = {"label": label, "ok": ok, "problems": problems, "excluded": excluded,
           "frame_step": frame_step, "sampled": frame_step > 1,
           "frame_range": list(frame_range) if frame_range else None,
           "dump": {"dir": os.path.relpath(dump_dir, ROOT), "prefix": prefix},
           "stats": stats}
    json.dump(rep, open(os.path.join(out_dir, f"report-{label}.json"), "w"), indent=1)
    return rep


def gate(argv):
    """gate <out_dir> --dump DIR PREFIX --blend B [--blend B ...] [--range A-B]"""
    try:
        out = argv[0]
        rest = argv[1:]
        i = rest.index("--dump")
        dump_dir, prefix = rest[i + 1], rest[i + 2]
        blends = [rest[k + 1] for k, a in enumerate(rest) if a == "--blend"]
        rng = None
        if "--range" in rest:
            a, b = rest[rest.index("--range") + 1].split("-")
            rng = (int(a), int(b))
        if "--sample" in rest:
            raise ValueError("gate judges every frame; --sample is information-only census")
        if not blends:
            raise ValueError("no --blend given")
        for x in [dump_dir] + blends:
            if not os.path.exists(x):
                raise ValueError(f"{x} does not exist")
    except (IndexError, ValueError) as exc:
        print(f"screen-floors gate: cannot judge: {exc}", file=sys.stderr)
        return 2
    os.makedirs(out, exist_ok=True)
    label = "gate-" + prefix + (f"-{rng[0]:04d}-{rng[1]:04d}" if rng else "")
    try:
        rep = run(label, out, source=(os.path.abspath(dump_dir), prefix,
                                      [os.path.abspath(b) for b in blends]), frame_range=rng)
    except (C.FloorError, OSError, KeyError, ValueError) as exc:
        print(f"screen-floors gate: cannot judge: {exc}", file=sys.stderr)
        return 2
    if not rep["ok"] and rep["problems"] and rep["problems"][0].startswith("frame_range"):
        print(f"screen-floors gate: cannot judge: {rep['problems'][0]}", file=sys.stderr)
        return 2
    judged = sum(1 for st in rep["stats"].values() if st["frames_judged"])
    print(f"== screen-floors {label}: {'PASS' if rep['ok'] else 'FAIL'} every frame "
          f"({len(rep['stats'])} heads/lines in table, {judged} judged on at least one frame, "
          f"{len(rep['excluded'])} candidates excluded with reason)")
    for p in rep["problems"]:
        print("  FAIL:", p)
    return 0 if rep["ok"] else 1


def main(argv):
    if len(argv) > 1 and argv[1] == "gate":
        return gate(argv[2:])
    out = argv[1] if len(argv) > 1 else os.path.join(ROOT, "work/screen-floors")
    os.makedirs(out, exist_ok=True)
    args = argv[2:]
    frame_step = 1
    if "--sample" in args:
        i = args.index("--sample")
        frame_step = int(args[i + 1])
        del args[i:i + 2]
    reuse = "--reuse" in args
    args = [a for a in args if a != "--reuse"]
    for label in (args or SOURCES):
        rep = run(label, out, frame_step=frame_step, reuse=reuse)
        verdict = ("SAMPLED every %dth frame (information, not a verdict): %s" % (
            frame_step, "no failure seen" if rep["ok"] else "failures seen")
            if frame_step > 1 else ("PASS" if rep["ok"] else "FAIL"))
        print(f"== {label}: {verdict} "
              f"({len(rep['stats'])} elements, {len(rep['excluded'])} excluded)")
        for p in rep["problems"]:
            print("  FAIL:", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
