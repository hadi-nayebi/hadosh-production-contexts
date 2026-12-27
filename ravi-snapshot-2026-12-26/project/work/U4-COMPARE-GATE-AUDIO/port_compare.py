"""U4-COMPARE-GATE-AUDIO: port unit3-build/compare_gen_u3.py -> unit4-build/compare_gen_u4.py.
Every edit is an exact-text replacement that must match once (assert), so a drifted source refuses."""
import os
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
src = open(os.path.join(ROOT, 'unit3-build/compare_gen_u3.py')).read()

HEADER = '''"""U4-COMPARE-GATE-AUDIO: every-frame compare of the Unit 4 GEN scene against the Blender-produced v3 dump.

Ported from unit3-build/compare_gen_u3.py (Unit 3 as built, U3-COMPARE-HARDEN-2) -- same model,
same hardening; only the unit-specific inputs change:
  * reference = unit4-build/dump/v3 (Picture-04-Ravi-v3.blend, 1,962 frames), spec dir =
    unit4-build/spec (override with --spec DIR; the pin passes the same args as Unit 3's).
  * every spec file the compare reads (intended-differences, leaders, arrows, boats_map, sets,
    look) and the reference sdna-<ref>.json are loaded inside the input guard: a missing or
    malformed one refuses by name (input-malformed), never a traceback.
  * boat arrowhead names (v3 'Arrowhead.0NN' -> GEN 'Arrowhead | <boat>') are DERIVED from the
    reference dump's own parentage (sdna-<ref>.json: parent == 'Head | <boat>') for every boat in
    arrows.json map_arrows, instead of Unit 3's typed table (v3 adds the cutter, Arrowhead.015,
    and Arrowhead/.001/.014 are axis heads, not boat heads). Every map_arrows boat must get exactly
    one mapping (FAIL by name); a drawn v3 Arrowhead.NNN with no mapping FAILs by name.
  * the reference header's `unreadable` channels (10, all from f1865, C3 only) are NOT exempted:
    a GEN range touching them FAILs closed by name (non-finite / channel), so C3 needs an owner
    decision; C1/C2 never touch them.

Usage: python3 unit4-build/compare_gen_u4.py DUMPDIR --gen gen --ref unit4-build/dump/v3 --out PROOF.json
  * a presence value other than 0/1 (dumper's 255 = unreadable) FAILs by name (presence-unreadable).
Exit 0 = PASS, 1 = FAIL.

--- Unit 3 model notes (unchanged; read 'v6' as the reference dump, here v3) ---
'''
assert src.startswith('"""U3-GEN-BUILD')
src = HEADER + src[3:]

def rep(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, (old, n)
    src = src.replace(old, new)

rep("SPEC = os.path.join(ROOT, 'unit3-build', 'spec')",
    "SPEC = os.path.join(ROOT, 'unit4-build', 'spec')   # --spec overrides (main sets the global)")
rep("    ap.add_argument('--ref', required=True); ap.add_argument('--out', required=True)\n    a = ap.parse_args()\n",
    "    ap.add_argument('--ref', required=True); ap.add_argument('--out', required=True)\n"
    "    ap.add_argument('--spec', default=None, help='spec dir (default unit4-build/spec)')\n"
    "    a = ap.parse_args()\n"
    "    global SPEC\n"
    "    if a.spec:\n"
    "        SPEC = os.path.abspath(a.spec)\n")
rep("    _ls = json.load(open(os.path.join(SPEC, 'leaders.json')))\n", "")
rep("    arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))\n    hist = {x['id']: x for x in arrows['history_axis']}\n", "")
rep("    map_items = {x['id']: x for x in arrows['map_arrows']['items']}\n"
    "    boats_map = {b['boat']: b for b in json.load(open(os.path.join(SPEC, 'boats_map.json')))['boats']}\n"
    "    hub = json.load(open(os.path.join(SPEC, 'sets.json')))['grid']['instance']['origin']\n", "")
# all spec inputs + sdna inside the input guard
rep("        decl = json.load(open(os.path.join(SPEC, 'intended-differences.json')))\n    except Exception as exc:",
    "        decl = json.load(open(os.path.join(SPEC, 'intended-differences.json')))\n"
    "        _ls = json.load(open(os.path.join(SPEC, 'leaders.json')))\n"
    "        arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))\n"
    "        _bm = json.load(open(os.path.join(SPEC, 'boats_map.json')))['boats']\n"
    "        hub = json.load(open(os.path.join(SPEC, 'sets.json')))['grid']['instance']['origin']\n"
    "        _rd, _rb = os.path.split(ref_prefix)\n"
    "        ref_sdna = json.load(open(os.path.join(_rd, 'sdna-%s.json' % _rb)))['objects']\n"
    "        if not isinstance(ref_sdna, dict):\n"
    "            raise ValueError('sdna objects is not an object')\n"
    "        hist = {x['id']: x for x in arrows['history_axis']}\n"
    "        map_items = {x['id']: x for x in arrows['map_arrows']['items']}\n"
    "        boats_map = {b['boat']: b for b in _bm}\n"
    "    except Exception as exc:")
# derived boat mapping
start = src.index("    BOAT_BUILT_NAMES = {")
end = src.index("    }\n", start) + len("    }\n")
src = src[:start] + (
    "    # U4: derived from the reference dump's parentage, never typed (rule 1); only boats the\n"
    "    # spec builds as map arrows are mapped.\n"
    "    BOAT_BUILT_NAMES = {}\n"
    "    for _k, _o in sorted(ref_sdna.items()):\n"
    "        _par = _o.get('parent') if isinstance(_o, dict) else None\n"
    "        if (re.fullmatch(r'Arrowhead(\\.\\d+)?', _k) and isinstance(_par, str)\n"
    "                and _par.startswith('Head | ') and _par[len('Head | '):] in map_items):\n"
    "            BOAT_BUILT_NAMES[_k] = 'Arrowhead | ' + _par[len('Head | '):]\n"
) + src[end:]
# presence values other than 0/1 (the dumper writes 255 where it could not read a key: v3 f1865+)
rep("""    gdrawn, rdrawn = drawn_mask(gh, g), drawn_mask(rh, r)
""", """    gdrawn, rdrawn = drawn_mask(gh, g), drawn_mask(rh, r)
    # U4 port: a presence value other than 0/1 is UNREADABLE (gen_proof_dump writes 255 where it
    # could not read a key; v3 f1865+). drawn_mask reads it as hidden, so an unreadable key would
    # silently drop out of every judge: FAIL by name on each rendered key, either side, in range.
    judged['presence_readable'] = 0
    for side, h, d, f0, keys in (('gen', gh, g, gf0, gen_keys), ('ref', rh, r, rf0, ref_keys)):
        lo_, hi_ = gf0 - f0, gf1 - f0 + 1
        for name, i in keys.items():
            if h['types'][name] not in RENDERED:
                continue
            pv = d['pres'][lo_:hi_, i]
            judged['presence_readable'] += int(pv.size)
            badp = (pv != 0) & (pv != 1)
            if badp.any():
                fb = np.nonzero(badp)[0]
                fails.append((int(fb[0]) + gf0, name, 'presence-unreadable',
                              '%s presence value %d on %d frame(s): unreadable, never judged as hidden'
                              % (side, int(pv[fb[0]]), len(fb))))
""")
rep("'job': 'U3-COMPARE'", "'job': 'U4-COMPARE'", 2)
rep("print('U3-COMPARE", "print('U4-COMPARE", 2)
open(os.path.join(ROOT, 'unit4-build/compare_gen_u4.py'), 'w').write(src)
print('ported', len(src.splitlines()), 'lines')
