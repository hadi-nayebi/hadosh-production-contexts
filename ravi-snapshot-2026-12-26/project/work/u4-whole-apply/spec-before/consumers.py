"""consumers.py -- U4 port (U4-SPEC-FILL, verbatim from unit3-build/spec; generic via HERE). Origin U3-SPEC-SKELETON-2: mechanical list of every spec field the builder consumes.

Method (REV-U2-SPEC-2 / REV-U2-BUILDER-VERIFY-GEN lesson: a spec check covers what the builder
CONSUMES, found from the consumer's code, never from memory): AST-scan the consumer modules and
follow every expression rooted at a spec layer --
  * kit/build_unit.py: `spec(d, '<layer>')` roots, names bound to them, subscripts, .get(),
    for-loops (.items()/.values()/plain), comprehensions, `+` of chains, and positional
    arguments passed into kit functions (spec_eval E., check_expect X., fades FD.,
    asset_place, rigs, sparse_keys S., local helpers) -- scanned inter-procedurally.
  * Unit 3 kit consumers (kit/arrow_seat.py, kit/leader_rig.py; merged KIT-MERGE-STAGING):
    arrow_seat.plan_arrow(spec) over arrows.history_axis[*] and arrows.map_arrows.items[*];
    leader_rig.validate_leader_spec(spec) over leaders.items[*] (leader records).
  * The arrow layer build_unit hands the spec DIR to (kit/arrow_layer.py, alias AL;
    KIT-CONSUMERS-ARROW-LAYER): plan_arrows(arrows, boats_map, scope), plan_grid(sets) and
    plan_leaders(leaders) read whole layers plan_layer loaded by name, so no spec-rooted
    expression in build_unit reaches them -- staged here with their layer roots, or
    boats_map / sets.grid / arrows defaults+placement+episodes / leaders.more_items reads
    are invisible to the skeleton pins.
  * The hide layer (kit/spec_eval.hide_plan): build_unit loads it by the unit's own
    *-hide-render name (spec_eval.hide_layer_name), a dynamic layer name no spec-rooted
    expression carries -- staged with the discovered layer name as root.
  * kit/audio.build_unit_audio parameters <- sound.json mix keys: dimension list from
    inspect.signature, each parameter given one disposition (key/empty/absent/output), set-equal both ways.
consumed() -> {(layer, path_tuple, optional_bool)} ; '*' = any key / list item.
Plain Python, no Blender, no bpy import (parses source only)."""
import ast, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
KIT = os.path.join(ROOT, "kit")

# build_unit.py import aliases -> kit module file (read from its import lines, asserted below)
ALIASES = {"E": "spec_eval", "X": "check_expect", "FD": "fades", "S": "sparse_keys",
           "rigs": "rigs", "asset_place": "asset_place", "render_preset": "render_preset",
           "AL": "arrow_layer"}


def hide_layer():
    """The unit's own *-hide-render layer name in this spec dir (spec_eval.hide_layer_name's
    rule, read from the dir itself): exactly one, or None; two or more refuses by name."""
    names = sorted(f[:-5] for f in os.listdir(HERE) if f.endswith("-hide-render.json"))
    assert len(names) <= 1, ("more than one hide-render layer in %s" % HERE, names)
    return names[0] if names else None


# Unit 3 kit consumers: (module file, function, {param: (layer, record path, optional root)})
# optional root = the layer file itself may be absent (chunk SCOPE.json; a unit with no
# hide layer stages nothing, below).
STAGED = [(os.path.join(KIT, "arrow_seat.py"), "plan_arrow",
           {"spec": ("arrows", ("history_axis", "*"), False)}),
          (os.path.join(KIT, "arrow_seat.py"), "plan_arrow",
           {"spec": ("arrows", ("map_arrows", "items", "*"), False)}),
          (os.path.join(KIT, "leader_rig.py"), "validate_leader_spec",
           {"spec": ("leaders", ("items", "*"), False)}),
          (os.path.join(KIT, "leader_rig.py"), "validate_leader_spec",
           {"spec": ("leaders", ("more_items", "*"), False)}),
          # arrow layer whole-layer reads (plan_layer loads by name from the spec dir).
          # boats_map.boats[*].length is read only under `if 'length' in b` (guarded
          # cross-check, plan_arrows): optional, or every boat without one reads missing.
          # material.shaft is str-or-list (plan_material branches on isinstance list):
          # its element read is union-optional, a single name is not a container.
          (os.path.join(KIT, "arrow_layer.py"), "plan_arrows",
           {"arrows": ("arrows", (), False), "boats_map": ("boats_map", (), False),
            "scope": ("SCOPE", (), True)},
           {("boats_map", ("boats", "*", "length")),
            ("arrows", ("map_arrows", "items", "*", "material", "shaft", "*")),
            ("arrows", ("history_axis", "*", "material", "shaft", "*"))}),
          (os.path.join(KIT, "arrow_layer.py"), "plan_grid",
           {"sets": ("sets", (), False)}),
          (os.path.join(KIT, "arrow_layer.py"), "plan_leaders",
           {"leaders": ("leaders", (), False)})]
_hide = hide_layer()
if _hide:
    # hide_plan(hide, assets, sets, dash, ...): dash is an external ink-dash spec file,
    # not a spec layer, so it gets no root and its reads are not pinned here.
    # objects[*].* is a two-schema union (visible-runs runs vs hidden-runs
    # hidden_runs/root/channels/members/instancer; hide_plan branches on the schema):
    # optional below objects[*], or every object reads missing the other schema's keys.
    STAGED.append((os.path.join(KIT, "spec_eval.py"), "hide_plan",
                   {"hide": (_hide, (), False), "assets": ("assets", (), False),
                    "sets": ("sets", (), False)},
                   {(_hide, ("objects", "*"))}))
# record whitelists the kit consumer refuses outside of (module-level frozenset name)
STAGED_KEYSETS = {("arrows", ("history_axis", "*")): (os.path.join(KIT, "arrow_seat.py"), "SPEC_KEYS"),
                  ("arrows", ("map_arrows", "items", "*")): (os.path.join(KIT, "arrow_seat.py"), "SPEC_KEYS")}
# kit/audio.build_unit_audio parameters -> disposition (U3-SPEC-SKELETON-4, REV-U3-SPEC-SKELETON-3 hole: the
# old hand-written AUDIO_MAP covered 7 of 11 parameters, so mix.pauses / mix.gain_env passed as "extra keys").
# The DIMENSION LIST is the function's own signature (inspect.signature, audio_signature()); this table only
# says what each parameter is, and audio_problems() fails by name when the two differ in either direction.
#   ("key", k)      sound.json mix.k feeds the parameter (consumed read, pinned or TODO_DUMP)
#   ("empty", why)  the builder passes the empty default; mix may carry it only as []
#   ("absent", why) the builder never passes it; mix must not carry it
#   ("output", why) produced by the call, never a spec input; mix must not carry it
AUDIO_DISPOSITION = {
    "score_wav": ("key", "score"), "takes": ("key", "takes"), "frames": ("key", "frames"),
    "score_offset": ("key", "score_offset"), "gain": ("key", "gain"), "end_fade": ("key", "end_fade"),
    "effects": ("key", "shutter"),
    "out_wav": ("output", "the mix file the Unit 3 audio build writes; produced, never read from the spec"),
    "pauses": ("empty", "takes come from the v6 dump, already retimed (v6 is the post-retime render, clean-music/logs/plan.json units.3 pauses applied); a pause map would retime them a second time and push the voice out of sync with the picture"),
    "gain_env": ("absent", "u4-clean-bed.wav already has its ducking curve built in (clean-music/PLAN.md, build_units.py 4); a second curve would duck the music again, to about -50 dB"),
    "env_unit": ("absent", "only read by envelope() together with gain_env, which is absent"),
}


def audio_signature():
    """Parameter names of kit/audio.build_unit_audio from inspect.signature (read-only import of kit/audio.py:
    module level is constants and defs only; numpy/soundfile are imported inside functions)."""
    import importlib.util, inspect
    sp = importlib.util.spec_from_file_location("_u3_kit_audio_sig", os.path.join(KIT, "audio.py"))
    mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    return list(inspect.signature(mod.build_unit_audio).parameters)


def audio_disposition_problems(params=None, disp=None):
    """[] when every signature parameter has exactly one disposition and vice versa."""
    params = audio_signature() if params is None else params
    disp = AUDIO_DISPOSITION if disp is None else disp
    bad = [f"kit/audio.build_unit_audio parameter {p!r} has no disposition in consumers.AUDIO_DISPOSITION (map it, or declare it empty/absent/output with a reason)" for p in params if p not in disp]
    bad += [f"consumers.AUDIO_DISPOSITION names {p!r}, which kit/audio.build_unit_audio no longer has" for p in disp if p not in params]
    for p, d in disp.items():
        if not (isinstance(d, tuple) and len(d) == 2 and d[0] in ("key", "empty", "absent", "output") and isinstance(d[1], str) and d[1]):
            bad.append(f"consumers.AUDIO_DISPOSITION[{p!r}] malformed: {d!r}")
    return bad


def audio_map(disp=None):
    """sound.json mix key -> parameter, derived from the disposition table (keys only)."""
    disp = AUDIO_DISPOSITION if disp is None else disp
    return {d[1]: p for p, d in disp.items() if isinstance(d, tuple) and len(d) == 2 and d[0] == "key"}


AUDIO_MAP = audio_map()
AUDIO_DOC_KEYS = {"kit": "names the consumer itself", "proof": "acceptance text for the reviewer, not an argument"}


def _parse(path):
    with open(path) as f:
        return ast.parse(f.read(), path)


def _funcs(tree):
    return {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}


class Scan:
    def __init__(self):
        self.reads = set()          # (layer, path, optional)
        self.mods = {}
        self.seen = set()
        self.consts = {}            # loop name -> constant keys it takes (for k in ('from', 'to'))

    def module(self, name):
        if name not in self.mods:
            p = os.path.join(KIT, name + ".py")
            self.mods[name] = _funcs(_parse(p)) if os.path.exists(p) else {}
        return self.mods[name]

    # -- chain of an expression: list of (layer, path, optional) or []
    def chain(self, node, env):
        if isinstance(node, ast.Name):
            return list(env.get(node.id, []))
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id == "spec" and len(node.args) == 2 \
                    and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                return [(node.args[1].value, (), False)]
            if isinstance(f, ast.Attribute) and f.attr == "get" and node.args:
                base = self.chain(f.value, env)
                return [(l, p + (str(k),), True) for l, p, _ in base for k in self._keys(node.args[0])]
            if isinstance(f, ast.Attribute) and f.attr in ("items", "values", "keys"):
                return [(l, p + ("<%s>" % f.attr,), o) for l, p, o in self.chain(f.value, env)]
            return []
        if isinstance(node, ast.Subscript):
            base = self.chain(node.value, env)
            return [(l, p + (k,), False) for l, p, _ in base for k in self._keys(node.slice)]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return self.chain(node.left, env) + self.chain(node.right, env)
        if isinstance(node, ast.BoolOp):
            # `x or {}` / `x or []`: the chain is x's (the empty literal carries no reads);
            # without this, (sets or {}).get('grid') and ma.get('defaults') or {} vanish.
            out = []
            for v in node.values:
                out += self.chain(v, env)
            return out
        if isinstance(node, (ast.IfExp,)):
            return self.chain(node.body, env) + self.chain(node.orelse, env)
        return []

    def _keys(self, s):
        if isinstance(s, ast.Constant) and isinstance(s.value, str):
            return [s.value]
        if isinstance(s, ast.Name) and s.id in self.consts:
            return list(self.consts[s.id])
        return ["*"]

    @staticmethod
    def _iter_elem(chains):
        out_v, out_el = [], []
        for l, p, o in chains:
            if p and p[-1] == "<items>":
                out_v.append((l, p[:-1] + ("*",), o))
            elif p and p[-1] in ("<values>",):
                out_v.append((l, p[:-1] + ("*",), o))
            elif p and p[-1] == "<keys>":
                pass
            else:
                out_el.append((l, p + ("*",), o))
        return out_v, out_el

    def bind_target(self, tgt, it_chains, env):
        vals, elems = self._iter_elem(it_chains)
        if isinstance(tgt, ast.Name):
            if elems: env.setdefault(tgt.id, []).extend(elems)
            if vals: env.setdefault(tgt.id, []).extend(vals)  # for v in d.values()
        elif isinstance(tgt, ast.Tuple) and tgt.elts:
            if vals and isinstance(tgt.elts[-1], ast.Name):           # for k, v in x.items()
                env.setdefault(tgt.elts[-1].id, []).extend(vals)
            for i, e in enumerate(tgt.elts):                           # for name, f in r['markers']
                if isinstance(e, ast.Name) and elems:
                    env.setdefault(e.id, []).extend((l, p + ("*",), o) for l, p, o in elems)

    def func(self, fn, env, modfuncs):
        key = (id(fn), tuple(sorted((k, tuple(v)) for k, v in env.items())))
        if key in self.seen:
            return
        self.seen.add(key)
        env = {k: list(v) for k, v in env.items()}
        saved = self.consts; self.consts = dict(saved)
        for n in ast.walk(fn):
            if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name) \
                    and isinstance(n.iter, ast.Name) and n.iter.id in self.consts:
                # for lst in LEADER_LISTS: the loop variable takes the module constant's keys
                self.consts[n.target.id] = list(self.consts[n.iter.id])
            if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name) \
                    and isinstance(n.iter, (ast.Tuple, ast.List)) and n.iter.elts \
                    and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in n.iter.elts):
                # union over every constant loop on this name (same name reused for two loops: reads of
                # both key sets are recorded; a wrong-pair read is optional .get, so it can only over-cover)
                cur = self.consts.setdefault(n.target.id, [])
                cur.extend(e.value for e in n.iter.elts if e.value not in cur)
        for _ in range(3):                                  # fixpoint for bindings
            for n in ast.walk(fn):
                if isinstance(n, ast.Assign):
                    c = self.chain(n.value, env)
                    if c:
                        for t in n.targets:
                            if isinstance(t, ast.Name):
                                cur = env.setdefault(t.id, [])
                                cur.extend(x for x in c if x not in cur)
                            elif isinstance(t, ast.Tuple):
                                for e in t.elts:
                                    if isinstance(e, ast.Name):
                                        env.setdefault(e.id, []).extend(x for x in c if x not in env.get(e.id, []))
                elif isinstance(n, (ast.For, ast.comprehension)):
                    if isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Name) \
                            and n.iter.func.id == "enumerate" and n.iter.args \
                            and isinstance(n.target, ast.Tuple) and len(n.target.elts) == 2 \
                            and isinstance(n.target.elts[1], ast.Name):
                        # for i, e in enumerate(items): e is the element, i is not a read
                        c = self.chain(n.iter.args[0], env)
                        if c:
                            vals, elems = self._iter_elem(c)
                            cur = env.setdefault(n.target.elts[1].id, [])
                            cur.extend(x for x in elems + vals if x not in cur)
                        continue
                    c = self.chain(n.iter, env)
                    if c: self.bind_target(n.target, c, env)
        for n in ast.walk(fn):
            if isinstance(n, (ast.Subscript, ast.Call, ast.Name)):
                for l, p, o in self.chain(n, env):
                    p2 = tuple(x for x in p if not x.startswith("<"))
                    self.reads.add((l, p2, o))
            if isinstance(n, ast.Call):
                self.call(n, env, modfuncs)
        self.consts = saved

    def call(self, n, env, modfuncs):
        f = n.func; target = None
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ALIASES:
            target = self.module(ALIASES[f.value.id]).get(f.attr)
        elif isinstance(f, ast.Name) and f.id in modfuncs:
            target = modfuncs[f.id]
        if target is None:
            return
        params = [a.arg for a in target.args.args]
        sub = {}
        for i, a in enumerate(n.args):
            c = self.chain(a, env)
            if c and i < len(params):
                sub[params[i]] = [(l, tuple(x for x in p if not x.startswith("<")), o) for l, p, o in c]
        if sub:
            self.func(target, sub, _funcs_of(target))


_FUNC_OWNER = {}


def _funcs_of(fn):
    return _FUNC_OWNER.get(id(fn), {})


def scan():
    s = Scan()
    bu_tree = _parse(os.path.join(KIT, "build_unit.py"))
    src = open(os.path.join(KIT, "build_unit.py")).read()
    for a, m in ALIASES.items():
        if a == m:
            assert ("import %s" % m) in src or (", %s" % m) in src, ("alias drift", a)
        else:
            assert ("%s as %s" % (m, a)) in src, ("alias drift: build_unit.py no longer imports %s as %s" % (m, a))
    bu = _funcs(bu_tree)
    for name in list(ALIASES.values()):
        for fn in s.module(name).values():
            _FUNC_OWNER[id(fn)] = s.module(name)
    for fn in bu.values():
        _FUNC_OWNER[id(fn)] = bu
    for fn in bu.values():
        s.func(fn, {}, bu)
    for entry in STAGED:
        path, fname, roots = entry[0], entry[1], entry[2]
        opt_prefixes = entry[3] if len(entry) > 3 else set()
        tree = _parse(path)
        fns = _funcs(tree)
        assert fname in fns, ("staged consumer missing", path, fname)
        # module-level string tuples are loop constants too (arrow_layer.LEADER_LISTS:
        # `for lst in LEADER_LISTS: leaders.get(lst)` must read items AND more_items)
        saved_consts = s.consts
        s.consts = dict(saved_consts)
        for n in tree.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Tuple, ast.List)) \
                    and n.value.elts and all(isinstance(e, ast.Constant)
                                             and isinstance(e.value, str) for e in n.value.elts):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        s.consts[t.id] = [e.value for e in n.value.elts]
        before = set(s.reads)
        s.func(fns[fname], {param: [(layer, rec, opt)]
                            for param, (layer, rec, opt) in roots.items()}, fns)
        s.consts = saved_consts
        if opt_prefixes:
            # guarded / schema-union reads (declared at the STAGED entry): the consumer
            # dereferences them only under a guard or one schema branch, so absence is
            # not a missing read site. Only reads this staged call added are re-marked;
            # a required read of the same path from elsewhere stays required.
            for l, p, o in list(s.reads - before):
                if not o and any(l == pl and p[:len(pp)] == pp
                                 for pl, pp in opt_prefixes):
                    s.reads.discard((l, p, o))
                    s.reads.add((l, p, True))
    return s.reads


def staged_keysets():
    out = {}
    for k, (path, var) in STAGED_KEYSETS.items():
        for n in ast.walk(_parse(path)):
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == var for t in n.targets):
                v = n.value
                if isinstance(v, ast.Call) and v.args:
                    out[k] = set(ast.literal_eval(v.args[0]))
        assert k in out, ("staged key whitelist not found", path, var)
    return out


def audio_params():
    return audio_signature()


def render_preset():
    for n in ast.walk(_parse(os.path.join(KIT, "render_preset.py"))):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PRESET" for t in n.targets):
            return {kw.arg: ast.literal_eval(kw.value) for kw in n.value.keywords}
    raise AssertionError("kit/render_preset.py PRESET not found")


def consumed():
    """All reads plus sound.mix keys mapped onto build_unit_audio's real parameters."""
    reads = set(scan())
    params = audio_params()
    bad = audio_disposition_problems(params)
    assert not bad, bad
    for k, p in audio_map().items():
        reads.add(("sound", ("mix", k), p not in ("score_wav", "takes", "frames")))
    return reads


if __name__ == "__main__":
    for l, p, o in sorted(consumed()):
        print(l, ".".join(p), "(optional)" if o else "")
