"""G6 check (U3-TEXT-OVERLAP-CHECK-2): text waits for its card, drawn
texts don't collide.

Screenshot 11 (Dec 24): Unit 4 underline/bracket slides into SPEED before
the card widens -- a content element enters its slot before its container
opens (SCREENSHOT-TRACE G6). Unit 3 has the same shape: bracket pair cards
[6, 2] and [8, -5] plus caption pills. No check judged text against text
or brackets (G11 covers against tips/pins only).

Visibility is DRAWN, not merely present: an element is drawn on a
frame iff pres=1 (hide_render off) AND its open fraction exceeds the
declared drawn_epsilon (default 0.05). Open fraction is the shared
kit/drawn_opacity.py model (KIT-DRAWN-OPACITY, redesign after
REV-U3-TEXT-OVERLAP-CHECK-2): presence x both-axes scale fraction
against the SETTLED (modal, never pulse-peak) full scale x
(1 - clamp(sz_fade)) resolved member -> control -> dump channel
look|obj-prop|<control>|["sz_fade"]|0 from the kit/fades spec. The
round-2 model read object-colour alpha, which the GEN renderer does
not fade through (constant 1.0 on all live data): a text dissolving
via sz_fade read fully drawn and a card dissolved out under a visible
text read open. A fade-group element whose control channel is absent
from the dump, and an element carrying an sz_fade channel declared in
no fade group, refuse by name in the builder.

Rules, per frame, on a per-frame table derived from the evaluated dump
(gen_proof_dump format: header keys/types/camera_key_exact/res/frames/
shapes; arrays pres.u8, mw.f32, col.f32, ch.f32):
  1. Ordering (tracking): a drawn text/bracket with a declared card
     never runs materially ahead of its container: its card is present
     and text_open <= card_open + track_tol (declared, default 0.02).
     Measured on approved Unit 2, max(text_open - card_open) over all
     present text frames is 4.5e-8 (child inherits the card's grow);
     0.02 absorbs declared-full_scale rounding and one-frame easing
     mismatch while closing the round-1 hole (text drawn 0.89 with its
     card 0.0 open passed the old 0.9 threshold; it fails here).
     Content entering a slot whose card has not opened -- screenshot
     11 -- fails at any materially drawn size.
  2. Overlap: two DRAWN text/bracket elements never have screen boxes
     overlapping by more than overlap_tol_px in both axes, on any
     frame, however briefly (brief fly-in crossings fail by design:
     approved Unit 2 has zero text-text overlaps, closest co-present
     gap 1.4 px; text over text destroys both labels' legibility).
     Boxes are the projected local XY rectangle (+-half_extents through
     mw, camera projection as kit/spec_eval.project: lens/sensor from
     the dump channels camera|lens, camera|sensor_width).
  Crossfade-same-slot policy: NO exemption. Two different texts
  crossfading in one slot are both materially drawn mid-fade and their
  boxes overlap, so rule 2 fails them -- superimposed half-opacity
  words are illegible (labels standard: cut confusion). Sequence the
  fades (out, then in), shrink, or move the slot; a deliberate
  same-slot crossfade is a spec decision that must change this check
  explicitly, never a silent pass.

Table (JSON):
  {"res": [1280, 720], "frame_start": 1, "frame_end": 2748,
   "drawn_epsilon": 0.05, "track_tol": 0.02, "overlap_tol_px": 1.0,
   "element_count": 3,
   "elements": [{"name": str, "kind": "text"|"bracket"|"card",
                 "card": str|null,
                 "pres": [0|1, ...],            # one per frame
                 "box":  [[x0,y0,x1,y1]|null],  # px; required iff drawn
                 "full_scale": [fx, fy],        # settled, both axes
                 "open": [float]}]}             # drawn opacity
frame_start/frame_end are the dump's frames[0]/frames[1]; every per-frame
list has exactly frame_end-frame_start+1 entries. drawn_epsilon and
track_tol are capped at 0.25 and overlap_tol_px at 4.0 (20% of the
20 px boat-name cap height): declaring a larger value would declare
away the check itself, so it fails by name.

Fail-closed: unknown/misspelled keys, missing fields, bool/NaN/inf,
duplicate names, a card reference that is missing/not a card/self, a
drawn element with no box, a hidden element carrying a stale box, wrong
list lengths and an element_count mismatch all fail by name. A table with
fewer than two text/bracket elements or no text-with-card pair checks
nothing and fails. Declared half_extents are inputs (the eval
dump records no bound_box); gate wiring supplies them from the asset
census and the unit fades spec, and a wrong declaration is a wiring
defect this check cannot see -- stated, not hidden. full_scale is
derived settled from the dump unless declared settled.

CLI: python3 check_text_overlap.py <table.json>   (exit 1 on any problem)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'kit'))
import drawn_opacity as DO  # noqa: E402

MAX_OVERLAP_TOL_PX = 4.0

TOP_KEYS = {"res", "frame_start", "frame_end", "drawn_epsilon",
            "track_tol", "overlap_tol_px", "element_count", "elements"}
ROW_KEYS = {"name", "kind", "card", "pres", "box", "open",
            "full_scale"}
KINDS = {"text", "bracket", "card"}


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_num(v):
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(v))


def _valid_box(b):
    return (isinstance(b, list) and len(b) == 4 and all(_is_num(x) for x in b)
            and b[0] <= b[2] and b[1] <= b[3])


def check_text_overlap(table):
    """Return (ok, problems). Pure; never raises on malformed input."""
    problems = []
    if not isinstance(table, dict):
        return False, [f"table is {type(table).__name__}, not an object"]
    for k in sorted(set(table) - TOP_KEYS):
        problems.append(f"unknown top-level key {k!r} (misspelling?)")
    for k in sorted(TOP_KEYS - set(table)):
        problems.append(f"missing top-level key {k!r}")
    res = table.get("res")
    if not (isinstance(res, list) and len(res) == 2
            and all(_is_int(x) and x > 0 for x in res)):
        problems.append(f"res {res!r} is not [width, height] positive integers")
    f0, f1 = table.get("frame_start"), table.get("frame_end")
    span_ok = _is_int(f0) and _is_int(f1) and 0 <= f0 <= f1
    if not span_ok:
        problems.append(f"frame_start/frame_end {f0!r}/{f1!r} are not a "
                        f"valid non-negative frame span")
    n_frames = f1 - f0 + 1 if span_ok else None
    eps = table.get("drawn_epsilon")
    if not (_is_num(eps) and 0 <= eps <= 0.25):
        problems.append(f"drawn_epsilon {eps!r} is not a number in "
                        f"[0, 0.25] (a larger value declares away the check)")
    track = table.get("track_tol")
    if not (_is_num(track) and 0 <= track <= 0.25):
        problems.append(f"track_tol {track!r} is not a number in "
                        f"[0, 0.25] (a larger value declares away the check)")
    tol = table.get("overlap_tol_px")
    if not (_is_num(tol) and 0 <= tol <= MAX_OVERLAP_TOL_PX):
        problems.append(f"overlap_tol_px {tol!r} is not a number in "
                        f"[0, {MAX_OVERLAP_TOL_PX}] (a larger value "
                        f"declares away the check)")
    count = table.get("element_count")
    if not _is_int(count) or count <= 0:
        problems.append(f"element_count {count!r} is not a positive integer "
                        f"(declared census; a dropped row must fail)")
    elements = table.get("elements")
    if not isinstance(elements, list) or not elements:
        problems.append("elements is missing or empty: nothing was checked")
        return False, problems
    if _is_int(count) and len(elements) != count:
        problems.append(f"elements has {len(elements)} rows, element_count "
                        f"declares {count}: a row was dropped or invented")

    by_name = {}
    for i, row in enumerate(elements):
        where = f"elements[{i}]"
        if not isinstance(row, dict):
            problems.append(f"{where} is {type(row).__name__}, not an object")
            continue
        name = row.get("name")
        if isinstance(name, str) and name.strip():
            where = f"elements[{i}] {name!r}"
            if name in by_name:
                problems.append(f"{where}: duplicate element name {name!r}")
            by_name[name] = row
        else:
            problems.append(f"{where}: name {name!r} is not a non-empty string")
        for k in sorted(set(row) - ROW_KEYS):
            problems.append(f"{where}: unknown key {k!r} (misspelling?)")
        for k in sorted(ROW_KEYS - set(row)):
            problems.append(f"{where}: missing {k!r} -- element not checked")
        kind = row.get("kind")
        if not isinstance(kind, str) or kind not in KINDS:
            problems.append(f"{where}: kind {kind!r} is not one of "
                            f"{sorted(KINDS)} (exact spelling)")
        card = row.get("card")
        if card is not None and not (isinstance(card, str) and card.strip()):
            problems.append(f"{where}: card {card!r} is not null or a "
                            f"non-empty string")
        if kind == "card" and card is not None:
            problems.append(f"{where}: a card cannot declare its own card "
                            f"{card!r}")
        for field in ("pres", "box", "open"):
            v = row.get(field)
            if not isinstance(v, list):
                problems.append(f"{where}: {field} is not a per-frame list")
            elif n_frames is not None and len(v) != n_frames:
                problems.append(f"{where}: {field} has {len(v)} entries, "
                                f"frame span declares {n_frames}")
        fs = row.get("full_scale")
        if not (isinstance(fs, list) and len(fs) == 2
                and all(_is_num(v) and v >= 0 for v in fs)):
            problems.append(f"{where}: full_scale {fs!r} is not "
                            f"[full_x, full_y] settled scales (both axes)")
        pres, box, opn = row.get("pres"), row.get("box"), row.get("open")
        if not (isinstance(pres, list) and isinstance(box, list)
                and isinstance(opn, list)):
            continue
        for j in range(min(len(pres), len(box), len(opn))):
            f = (f0 + j) if span_ok else j
            p, b, o = pres[j], box[j], opn[j]
            if not (_is_int(p) and p in (0, 1)):
                problems.append(f"{where}: pres f{f} is {p!r}, not 0 or 1 "
                                f"(255/absent in the dump is not presence)")
                break
            if p == 1 and _is_num(o) and _is_num(eps) and o > eps \
                    and not _valid_box(b):
                problems.append(f"{where}: drawn f{f} (open {o}) but box "
                                f"{b!r} is not [x0,y0,x1,y1] finite with "
                                f"x0<=x1, y0<=y1")
                break
            if p == 1 and b is not None and not _valid_box(b):
                problems.append(f"{where}: present f{f} but box {b!r} is not "
                                f"[x0,y0,x1,y1] finite with x0<=x1, y0<=y1")
                break
            if p == 0 and b is not None:
                problems.append(f"{where}: hidden f{f} but carries a stale "
                                f"box {b!r}")
                break
            if p == 0 and _is_num(o) and _is_num(eps) and o > eps:
                problems.append(f"{where}: hidden f{f} but open {o} "
                                f"(drawn opacity includes presence; a "
                                f"hidden element cannot be open)")
                break
            if not (_is_num(o) and 0 <= o <= 2):
                problems.append(f"{where}: open (drawn fraction) f{f} is "
                                f"{o!r}, not a finite fraction in [0, 2]")
                break

    texts = [r for r in elements if isinstance(r, dict)
             and r.get("kind") in ("text", "bracket")
             and isinstance(r.get("name"), str)]
    paired = [r for r in texts if isinstance(r.get("card"), str)]
    if len(texts) < 2:
        problems.append(f"only {len(texts)} text/bracket element(s): "
                        f"overlap rule checks nothing")
    if not paired:
        problems.append("no text/bracket element declares a card: "
                        "ordering rule checks nothing")
    for row in paired:
        card = by_name.get(row["card"])
        if card is None:
            problems.append(f"{row['name']!r}: declared card "
                            f"{row['card']!r} is not in elements")
        elif card.get("kind") != "card":
            problems.append(f"{row['name']!r}: declared card "
                            f"{row['card']!r} has kind "
                            f"{card.get('kind')!r}, not 'card'")
        elif row["card"] == row["name"]:
            problems.append(f"{row['name']!r}: declares itself as its card")

    if problems or not span_ok or not _is_num(eps) or not _is_num(track) \
            or not _is_num(tol):
        return False, problems

    def drawn(row, j):
        return row["pres"][j] == 1 and row["open"][j] > eps

    # Rule 1: ordering -- a drawn text tracks its card, never ahead.
    for row in paired:
        card = by_name[row["card"]]
        bad = [f0 + j for j in range(n_frames)
               if drawn(row, j)
               and not (card["pres"][j] == 1
                        and row["open"][j] <= card["open"][j] + track)]
        if bad:
            j = bad[0] - f0
            problems.append(
                f"{row['name']!r} drawn {row['open'][j]:.3f} f{bad[0]} "
                f"ahead of its card "
                f"{row['card']!r} "
                + ("which is absent" if card["pres"][j] != 1
                   else f"only {card['open'][j]:.3f} open "
                        f"(track_tol {track})")
                + f" ({len(bad)} frame(s), first f{bad[0]}, last f{bad[-1]})")

    # Rule 2: overlap -- drawn text/bracket boxes never collide.
    for a in range(len(texts)):
        for b in range(a + 1, len(texts)):
            ra, rb = texts[a], texts[b]
            worst, first, n_bad = 0.0, None, 0
            for j in range(n_frames):
                if not drawn(ra, j) or not drawn(rb, j):
                    continue
                ba, bb = ra["box"][j], rb["box"][j]
                w = min(ba[2], bb[2]) - max(ba[0], bb[0])
                h = min(ba[3], bb[3]) - max(ba[1], bb[1])
                if w > tol and h > tol:
                    n_bad += 1
                    if first is None:
                        first = f0 + j
                    worst = max(worst, w * h)
            if n_bad:
                problems.append(
                    f"{ra['name']!r} overlaps {rb['name']!r} on screen "
                    f"({n_bad} frame(s), first f{first}, worst "
                    f"{worst:.0f} px^2, tolerance {tol} px)")
    return not problems, problems


def _project(cam_inv, p, lens, sensor, width, height):
    """kit/spec_eval.project, same formula: px or None behind the camera.
    cam_inv is the inverse camera world matrix (dump mw rows 0-2)."""
    import numpy as np
    rel = cam_inv @ np.append(np.asarray(p, float), 1.0)
    if -rel[2] <= 0.1:
        return None
    fpx = lens / sensor * max(width, height)
    return [width / 2 + fpx * rel[0] / -rel[2],
            height / 2 - fpx * rel[1] / -rel[2]]


def table_from_eval_dump(header, arrays, declared, drawn_epsilon=0.05,
                         track_tol=0.02, overlap_tol_px=1.0,
                         fades_spec=None, parents=None):
    """Build a check table from an evaluated dump (gen_proof_dump format).

    header: parsed LABEL.json (keys, types, camera_key_exact, res, frames,
    shapes, channels, eval_mode). arrays: {'pres','mw','col','ch'} numpy
    arrays shaped as header['shapes'] declares. declared: [{name, kind,
    card, half_extents:[hx,hy], full_scale?}] -- half_extents in the
    element's local XY (the dump records no bound_box); full_scale, when
    declared, is the element's SETTLED world scale (scalar or [fx, fy]),
    otherwise the settled modal scale is derived from the dump per axis
    (kit/drawn_opacity.settled_scale, never the pulse peak).
    fades_spec: the unit's spec/fades.json dict; open fractions resolve
    sz_fade member -> control -> dump channel through
    kit/drawn_opacity.DumpOpacity. parents: {name: parent} expands
    children_recursive fade groups.
    Raises ValueError by name on any declared element/channel the dump
    does not carry, a fade-group element whose control channel is
    absent, or an element with an sz_fade channel declared in no fade
    group; never silently drops one.
    """
    import numpy as np
    if header.get("eval_mode") != "depsgraph":
        raise ValueError(f"eval_mode {header.get('eval_mode')!r} is not "
                         f"'depsgraph': stored keys are not render state")
    keys = header["keys"]
    index = {}
    for i, k in enumerate(keys):
        if k in index:
            raise ValueError(f"dump keys contain duplicate {k!r}")
        index[k] = i
    f0, f1 = header["frames"]
    n_frames = f1 - f0 + 1
    width, height = (int(header["res"][0]), int(header["res"][1]))
    for field, shape in (("pres", (n_frames, len(keys))),
                         ("mw", (n_frames, len(keys), 12)),
                         ("col", (n_frames, len(keys), 4)),
                         ("ch", (n_frames, len(header["channels"])))):
        got = tuple(np.shape(arrays[field]))
        if got != shape:
            raise ValueError(f"arrays[{field!r}] shape {got} != header "
                             f"shapes {shape}")
    channels = {c: i for i, c in enumerate(header["channels"])}
    for c in ("camera|lens", "camera|sensor_width"):
        if c not in channels:
            raise ValueError(f"dump channels lack {c!r}: projection "
                             f"cannot be derived, refusing defaults")
    lens = np.asarray(arrays["ch"][:, channels["camera|lens"]], float)
    sensor = np.asarray(arrays["ch"][:, channels["camera|sensor_width"]],
                        float)
    if not (np.all(np.isfinite(lens)) and np.all(lens > 0)
            and np.all(np.isfinite(sensor)) and np.all(sensor > 0)):
        raise ValueError("camera|lens / camera|sensor_width channels are "
                         "not finite and positive on every frame")
    cam_key = header.get("camera_key_exact") or header.get("camera_key")
    if cam_key not in index:
        raise ValueError(f"camera key {cam_key!r} not in dump keys")
    for decl in declared:
        if decl["name"] not in index:
            raise ValueError(f"declared element {decl['name']!r} not in "
                             f"dump keys")
    # Extract only the declared + camera columns, in sequential frame
    # chunks: column-slicing a frame-major memmap thrashes (measured
    # 117 s on the Unit 2 dump), loading all of mw is 173-313 MB.
    want = sorted({index[cam_key]} | {index[d["name"]] for d in declared})
    mw_cols = {i: np.empty((n_frames, 12)) for i in want}
    pres_cols = {i: np.empty(n_frames, np.uint8) for i in want}
    for s in range(0, n_frames, 256):
        e = min(n_frames, s + 256)
        mw_cols_block = np.asarray(arrays["mw"][s:e], float)
        pres_block = np.asarray(arrays["pres"][s:e])
        for i in want:
            mw_cols[i][s:e] = mw_cols_block[:, i]
            pres_cols[i][s:e] = pres_block[:, i]
    # Drawn opacity from the one shared model; col alpha is not read.
    opacity = DO.DumpOpacity(header, arrays, fades_spec=fades_spec,
                             parents=parents)
    cam = mw_cols[index[cam_key]]
    cam_inv = []
    for j in range(n_frames):
        m = np.eye(4)
        m[:3] = cam[j].reshape(3, 4)
        cam_inv.append(np.linalg.inv(m))

    elements = []
    for decl in declared:
        name = decl["name"]
        i = index[name]
        pres_raw = pres_cols[i]
        if np.any((pres_raw != 0) & (pres_raw != 1)):
            bad = int(np.argmax((pres_raw != 0) & (pres_raw != 1)))
            raise ValueError(f"{name!r} pres f{f0 + bad} is "
                             f"{int(pres_raw[bad])}, not 0/1 "
                             f"(255 = key absent that frame)")
        mw = mw_cols[i]
        hx, hy = decl["half_extents"]
        if not (_is_num(hx) and hx > 0 and _is_num(hy) and hy > 0):
            raise ValueError(f"{name!r} half_extents {decl['half_extents']!r}"
                             f" are not positive finite numbers")
        opn, settled, _pres = opacity.series(
            name, full_scale=decl.get("full_scale"))
        pres, box = [], []
        for j in range(n_frames):
            p = int(pres_raw[j])
            pres.append(p)
            if p == 1:
                m = mw[j].reshape(3, 4)
                pts = []
                for cx, cy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
                    world = m[:, :3] @ [cx, cy, 0.0] + m[:, 3]
                    px = _project(cam_inv[j], world, lens[j], sensor[j],
                                  width, height)
                    if px is None:
                        pts = None
                        break
                    pts.append(px)
                box.append(None if pts is None else
                           [min(q[0] for q in pts), min(q[1] for q in pts),
                            max(q[0] for q in pts), max(q[1] for q in pts)])
            else:
                box.append(None)
        elements.append({"name": name, "kind": decl["kind"],
                         "card": decl.get("card"), "pres": pres,
                         "box": box, "open": opn,
                         "full_scale": [float(settled[0]),
                                        float(settled[1])]})
    return {"res": [width, height], "frame_start": int(f0),
            "frame_end": int(f1), "drawn_epsilon": drawn_epsilon,
            "track_tol": track_tol,
            "overlap_tol_px": overlap_tol_px,
            "element_count": len(elements), "elements": elements}


def load_eval_dump(dirpath, label):
    """Read LABEL.json + pres/mw/col/ch arrays (chunked, sequential)."""
    import os
    import numpy as np
    with open(os.path.join(dirpath, label + ".json")) as fh:
        header = json.load(fh)
    shapes = header["shapes"]
    arrays = {}
    for field, suffix, dtype in (("pres", "pres.u8", np.uint8),
                                 ("mw", "mw.f32", np.float32),
                                 ("col", "col.f32", np.float32),
                                 ("ch", "ch.f32", np.float32)):
        path = os.path.join(dirpath, f"{label}.{suffix}")
        want = int(np.prod(shapes[suffix]))
        if os.path.getsize(path) != want * np.dtype(dtype).itemsize:
            raise ValueError(f"{path} size {os.path.getsize(path)} != "
                             f"header shapes {want} values")
        arrays[field] = np.memmap(path, dtype=dtype, mode="r",
                                  shape=tuple(shapes[suffix]))
    return header, arrays


def main(argv):
    if len(argv) != 2:
        print("usage: check_text_overlap.py <table.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1]) as fh:
            table = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read table {argv[1]!r}: {exc}")
        return 1
    ok, problems = check_text_overlap(table)
    for p in problems:
        print(f"FAIL: {p}")
    if ok:
        print(f"PASS: {table['element_count']} elements, text waits for "
              f"its card and no texts overlap "
              f"f{table['frame_start']}-{table['frame_end']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
