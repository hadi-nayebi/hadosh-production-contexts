"""U4-COMPARE-GATE-AUDIO: port unit3-build/gate_u3_gen.py -> unit4-build/gate_u4_gen.py.
Exact-text replacements, each asserted to match the expected count; the selftest is replaced
wholesale (Unit 3's used U3 GEN/v6 dumps; Unit 4 has no GEN dump yet)."""
import os
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
src = open(os.path.join(ROOT, 'unit3-build/gate_u3_gen.py')).read()
selftest_new = open(os.path.join(ROOT, 'work/U4-COMPARE-GATE-AUDIO/gate_u4_selftest.py.txt')).read()


def rep(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, (old[:80], n)
    src = src.replace(old, new)


HEADER = '''"""U4-COMPARE-GATE-AUDIO: Unit 4 film gate G0 + G8-G11 + ZAX + desk-word FONT, judged on the
EVALUATED GEN dump, beside the draft. Ported from unit3-build/gate_u3_gen.py (Unit 3 as built);
same checks, same FLIM tolerances, same fail-closed rules. Unit 4 changes:
  * unit length 1962 frames; spec dir unit4-build/spec (--spec overrides); hub/grid/size/appear/
    leave/z_axis come from spec/sets.json grid instance, refused by name while a TODO or wrong type.
  * G9 plane arrows are the spec's arrows.json history_axis ids ('Rod | <id>', 'Arrowhead | <id>'),
    not Unit 3's 'B023 ' prefix.
  * ZAX (new for Unit 4, story order -- Hadi Dec 26 01:02): the Z axis is first introduced in
    Unit 4 B036 ("We need a third number, pointing straight up from the tray"), drawn from f58 in
    the reference. Z-axis objects = every rendered key matching Z_PAT (kit 'GridZ | spindle',
    reference 'Spindle | inlay', a kit arrow 'Rod/Arrowhead | B036 Speed axis'). z_axis false:
    any drawn Z frame FAILs. z_axis true: a Z frame drawn before the intro frame FAILs by name;
    a range covering intro..intro+INTRO_GRACE with no Z drawn FAILs (the narration introduces it,
    the picture must show it). Intro frame = spec grid instance z_axis_from when declared, else the
    first drawn frame of the reference Z object ('Spindle | inlay') in unit4-build/dump/v3.
  * G0 treats a presence value other than 0/1 (the dumper writes 255 where it could not read a
    key, v3 f1865+) as unreadable, FAIL by name.

--- Unit 3 notes (unchanged; read u3/v6/4084 as u4/v3/1962) ---
'''
assert src.startswith('"""U3-GATE-SPEC')
src = HEADER + src[3:]

rep('UNIT_FRAMES = 4084', 'UNIT_FRAMES = 1962\nZ_PAT = re.compile(r"(?i)spindle|speed axis")\nZ_REF = "Spindle | inlay"   # reference Z object (v3 dump), first drawn f58\nINTRO_GRACE = 30')
# config from the U4 spec, refusing TODO placeholders by name
old_cfg_start = src.index('def config(spec_dir=None):')
old_cfg_end = src.index('def load_dump(')
src = src[:old_cfg_start] + '''SPEC_DIR = os.path.join(HERE, "spec")
REF_DUMP = (os.path.join(HERE, "dump"), "v3")


def _num(v, what, kind=float):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        raise GateError("spec %s is %r: not a finite number (TODO not filled?)" % (what, v))
    if kind is int and float(v) != int(v):
        raise GateError("spec %s is %r: not an integer frame" % (what, v))
    return kind(v)


def ref_z_intro(ref=REF_DUMP):
    """First drawn frame of the reference Z object in the accepted v3 dump."""
    meta, mw, pres, col, ch = load_dump(*ref)
    d = Dump(meta, mw, pres, col, ch)
    if Z_REF not in d.idx:
        raise GateError("reference dump has no %r: Z intro frame cannot be derived" % Z_REF)
    dr = np.nonzero(d.drawn(Z_REF))[0]
    if not dr.size:
        raise GateError("reference %r never drawn: Z intro frame cannot be derived" % Z_REF)
    return d.frame(int(dr[0]))


def config(spec_dir=None):
    """Window/hub/font/z declaration derived from the spec the builder consumed; any unusable
    spec field (TODO placeholder, wrong shape) refuses by name as GateError, never a traceback."""
    spec_dir = spec_dir or SPEC_DIR
    try:
        return _config(spec_dir)
    except GateError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise GateError("spec %s not usable (TODO not filled or wrong shape): %s: %s"
                        % (spec_dir, type(e).__name__, e))


def _config(spec_dir):
    sets = json.load(open(os.path.join(spec_dir, "sets.json")))
    assets = json.load(open(os.path.join(spec_dir, "assets.json")))
    arrows = json.load(open(os.path.join(spec_dir, "arrows.json")))
    boats = [r["boat"] for r in json.load(open(os.path.join(spec_dir, "boats_map.json")))["boats"]]
    inst = sets["grid"]["instance"]
    origin = inst["origin"]
    if not (isinstance(origin, list) and len(origin) == 3):
        raise GateError("spec grid origin is %r: not [x, y, z] (TODO not filled?)" % (origin,))
    hub = [_num(v, "grid origin") for v in origin]
    appear, leave = _num(inst["appear"], "grid appear", int), _num(inst["leave"], "grid leave", int)
    size = _num(inst["size"], "grid size")
    if not isinstance(inst.get("z_axis"), bool):
        raise GateError("spec grid z_axis is %r: not a bool (story order undeclared)" % inst.get("z_axis"))
    z_from = inst.get("z_axis_from")
    z_from = _num(z_from, "grid z_axis_from", int) if z_from is not None else ref_z_intro()
    win = (appear + GA.ALPHA_IN, min(leave - GA.DEFAULT_EXIT, UNIT_FRAMES))
    hist_ids = [x["id"] for x in arrows.get("history_axis") or []]
    return dict(grid_name=inst["name"], hub=hub, size=size, appear=appear, leave=leave, window=win,
                alpha_min=0.9, scale_min=0.9 * size, desk_words=assets.get("desk_words") or {},
                boats=boats, z_axis=inst["z_axis"], z_from=z_from, hist_ids=hist_ids)


''' + src[old_cfg_end:]
# G0: presence values other than 0/1 are unreadable
rep('''    if not np.isfinite(np.asarray(mw, dtype=np.float64)).all():
        probs.append("non-finite world matrices")''',
    '''    if not np.isfinite(np.asarray(mw, dtype=np.float64)).all():
        probs.append("non-finite world matrices")
    _pv = np.unique(np.asarray(pres))
    if not set(int(v) for v in _pv) <= {0, 1}:
        _bad = np.argwhere(~np.isin(np.asarray(pres), (0, 1)))
        probs.append("presence values %s outside 0/1 (unreadable) first at f%d %s"
                     % (sorted(int(v) for v in _pv if v not in (0, 1)),
                        d.frame(int(_bad[0][0])), d.keys[int(_bad[0][1])]))''')
# G9 plane arrows from spec history ids
rep('''        if not re.match(r"^(Rod|Arrowhead) \\| B023 ", name):
            continue''',
    '''        m = re.match(r"^(Rod|Arrowhead) \\| (?P<k>.+)$", name)
        if not m or m.group("k") not in set(cfg.get("hist_ids") or []):
            continue''')
# ZAX row before FONT
rep('''    # ---- FONT desk words''', '''    # ---- ZAX story order for the Z axis (Unit 4 introduces it at B036)
    zkeys = [n for n in d.keys if Z_PAT.search(n)
             and (meta.get("types") or {}).get(n, "MESH") in ("MESH", "CURVE", "FONT")]
    zdrawn = {n: d.drawn(n)[sl] for n in zkeys}
    zframes = sorted({frames[i] for n in zkeys for i in np.nonzero(zdrawn[n])[0]})
    zf = int(cfg["z_from"])
    if not cfg["z_axis"]:
        row("ZAX", not zframes, "z_axis false in spec; Z objects drawn %s"
            % (("on " + _ranges(zframes) + " (" + ", ".join(n for n in zkeys if zdrawn[n].any()) + ")")
               if zframes else "never in f%d-%d" % (lo, hi)))
    else:
        early = [f for f in zframes if f < zf]
        need = lo <= zf and hi >= zf + INTRO_GRACE
        missing = need and not any(zf <= f <= zf + INTRO_GRACE for f in zframes)
        bits = []
        if early:
            bits.append("drawn before the intro f%d on %s (%s)" % (zf, _ranges(early), ", ".join(
                n for n in zkeys if any(zdrawn[n][f - lo] for f in early))))
        if missing:
            bits.append("not drawn in f%d-%d although B036 introduces it" % (zf, zf + INTRO_GRACE))
        row("ZAX", not bits, "z_axis true, intro f%d; Z objects %s; %s"
            % (zf, ", ".join(zkeys) or "none in dump",
               "; ".join(bits) if bits else ("first drawn f%d" % zframes[0] if zframes
                                             else "none drawn in f%d-%d (intro outside range)" % (lo, hi))))

    # ---- FONT desk words''')
# run(): spec override
rep('def run(dump_dir, label, rng, blends):\n    cfg = config()', 'def run(dump_dir, label, rng, blends, spec_dir=None):\n    cfg = config(spec_dir)')
# selftest replaced
s0 = src.index('def selftest():'); s1 = src.index('def main(argv=None):')
src = src[:s0] + selftest_new + '\n\n' + src[s1:]
rep('''    ap.add_argument("--selftest", action="store_true")''',
    '''    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--spec", default=None, help="spec dir (default unit4-build/spec)")''')
rep('rows, flags, g11 = run(a.dump_dir, a.label, rng, a.blend)', 'rows, flags, g11 = run(a.dump_dir, a.label, rng, a.blend, a.spec)')
rep('job="U3-GATE-SPEC"', 'job="U4-GATE"')
rep('''    except (GateError, OSError, KeyError, ValueError) as e:''', '''    except (GateError, OSError, KeyError, ValueError, TypeError) as e:''')
rep('prefix="u3-gate-spec-"', 'prefix="u4-gate-"')
open(os.path.join(ROOT, 'unit4-build/gate_u4_gen.py'), 'w').write(src)
print('ported gate', len(src.splitlines()), 'lines')
