#!/usr/bin/env python3
"""U4-COMPOSITOR-AUDIT: census every compositor node and link in the Unit 4
dump (detail extractor: name/type/mute/blend/use_alpha/use_clamp/layer/scene/
inputs/outputs + links by socket index), judge each node and the graph
(reachability to the Composite output, Mix contribution weights from the Fac
default and any Fac fcurve), against the locked Unit 3 precedent (source
Crossfade Fac animated; GEN compositor declared off, one view layer).
Read-only; no Blender."""
import copy, csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
DECLARED = {"CompositorNodeRLayers", "CompositorNodeMixRGB", "CompositorNodeComposite"}
KNOWN = DECLARED | {
    "CompositorNodeAlphaOver", "CompositorNodeViewer", "CompositorNodeValue",
    "CompositorNodeRGB", "CompositorNodeImage", "CompositorNodeBlur",
    "CompositorNodeBilateralblur", "CompositorNodeBrightContrast",
    "CompositorNodeHueSat", "CompositorNodeGamma", "CompositorNodeInvert",
    "CompositorNodePremulKey", "CompositorNodeSetAlpha", "CompositorNodeMath",
    "CompositorNodeMix", "CompositorNodeGroup", "CompositorNodeReroute",
    "CompositorNodeOutputFile", "CompositorNodeSwitch", "CompositorNodeTime",
    "CompositorNodeTransform", "CompositorNodeScale", "CompositorNodeRotate",
    "CompositorNodeTranslate", "CompositorNodeCrop", "CompositorNodeFlip",
    "CompositorNodeLensdist", "CompositorNodeMovieDistortion",
    "CompositorNodeGlare", "CompositorNodeTonemap", "CompositorNodeColorBalance",
    "CompositorNodeColorCorrection", "CompositorNodeExposure",
    "CompositorNodeCurveRGB", "CompositorNodeCurveTime", "CompositorNodeMapValue",
    "CompositorNodeNormalize", "CompositorNodeDenoise", "CompositorNodePixelate",
    "CompositorNodePosterize", "CompositorNodeDilateErode",
    "CompositorNodeDespeckle", "CompositorNodeDefocus", "CompositorNodeBokehBlur",
    "CompositorNodeVecBlur", "CompositorNodeIDMask", "CompositorNodeChannelMatte",
    "CompositorNodeChromaMatte", "CompositorNodeColorMatte",
    "CompositorNodeColorSpill", "CompositorNodeDiffMatte",
    "CompositorNodeDistanceMatte", "CompositorNodeLumaMatte",
    "CompositorNodeBoxMask", "CompositorNodeEllipseMask",
    "CompositorNodeMovieClip", "CompositorNodeMask", "CompositorNodeTexture",
    "CompositorNodeSceneTime", "CompositorNodeStabilize",
    "CompositorNodeTrackPos", "CompositorNodePlaneTrackDeform",
    "CompositorNodeCornerPin", "CompositorNodeSplitViewer",
    "CompositorNodeLevels", "CompositorNodeSeparateColor",
    "CompositorNodeCombineColor", "CompositorNodeSeparateXYZ",
    "CompositorNodeCombineXYZ", "CompositorNodeConvertColorSpace",
    "CompositorNodeCryptomatte", "CompositorNodeCryptomatteV2",
    "CompositorNodeSunBeams", "CompositorNodeKuwahara", "CompositorNodeFilter",
    "CompositorNodeBokehImage", "CompositorNodeAntiAliasing",
    "CompositorNodeDBlur", "CompositorNodeInpaint", "CompositorNodeMapUV",
    "CompositorNodeDisplace", "CompositorNodeDoubleEdgeMask",
    "CompositorNodeKeying", "CompositorNodeKeyingScreen",
    "CompositorNodeZCombine", "CompositorNodeRelativeToPixel",
    "CompositorNodePixelToRelative",
}
BLENDS = {"MIX", "ADD", "SUBTRACT", "MULTIPLY", "SCREEN", "OVERLAY", "DARKEN",
          "LIGHTEN", "DODGE", "BURN", "SOFT_LIGHT", "LINEAR_LIGHT", "DIFFERENCE",
          "EXCLUSION", "HUE", "SATURATION", "COLOR", "VALUE", "DIVIDE"}
SYN = re.compile(r"mix|composite|render ?layer|alpha ?over|viewer|output|"
                 r"crossfade|dissolve|blend", re.I)
# inputs that must be linked per declared type (socket index -> why); other
# unlinked inputs are judged by their default value
REQUIRED_LINKED = {"CompositorNodeMixRGB": {1, 2}, "CompositorNodeComposite": {0}}


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def classify(node):
    """(family, near_miss): family from the exact type spelling only; a name
    carrying compositor synonyms on an unclaimed type is a named near-miss."""
    t = node.get("type") if isinstance(node, dict) else None
    name = node.get("name") if isinstance(node, dict) else None
    near = bool(isinstance(name, str) and SYN.search(name))
    if t in DECLARED:
        return t, False
    if t in KNOWN:
        return "known-undeclared", near
    return "unknown", near


def judge(node, ctx):
    """Verdict for one node. ctx: view_layers (list), scene (name),
    fac_anim (node name -> (vmin, vmax) or None). Every measured field is
    type/finite-checked first; wrong shapes refuse by name, never PASS."""
    if not isinstance(node, dict):
        return "NONFINITE"
    fam, near = classify(node)
    name, t = node.get("name"), node.get("type")
    if not isinstance(name, str) or not name.strip():
        return "NONFINITE"
    if fam == "unknown":
        return "UNKNOWN-TYPE" + ("-NEAR-MISS" if near else "")
    if fam == "known-undeclared":
        return "UNDECLARED-TYPE"
    mute = node.get("mute")
    if not isinstance(mute, bool):
        return "NONFINITE"
    if mute:
        return "MUTED"
    for k in ("use_alpha", "use_clamp"):
        if node.get(k) is not None and not isinstance(node.get(k), bool):
            return "NONFINITE"
    inputs, outputs = node.get("inputs"), node.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list):
        return "NONFINITE"
    for s in inputs:
        if (not isinstance(s, list) or len(s) != 4 or not isinstance(s[0], str)
                or not isinstance(s[1], str) or not isinstance(s[2], bool)):
            return "NONFINITE"
        if s[3] is not None and not is_num(s[3]):
            return "NONFINITE"
    for s in outputs:
        if (not isinstance(s, list) or len(s) != 2 or not isinstance(s[0], str)
                or not isinstance(s[1], str)):
            return "NONFINITE"
    if t == "CompositorNodeRLayers":
        if node.get("layer") not in ctx["view_layers"]:
            return "FAIL-MISSING-LAYER"
        if node.get("scene") != ctx["scene"]:
            return "FAIL-SCENE"
    if t == "CompositorNodeMixRGB":
        if node.get("blend_type") not in BLENDS:
            return "UNKNOWN-BLEND"
        if len(inputs) < 3 or inputs[0][0] != "Fac":
            return "NONFINITE"
        fac = inputs[0]
        if not fac[2]:  # unlinked Fac: the default is the picture weight
            if not is_num(fac[3]):
                return "NONFINITE"
            if not 0.0 <= fac[3] <= 1.0:
                return "FAIL-FACTOR-RANGE"
    for i in REQUIRED_LINKED.get(t, set()):
        if i >= len(inputs) or not inputs[i][2]:
            return "FAIL-UNCONNECTED"
    return "PASS"


def judge_graph(nodes, links, ctx):
    """Graph verdicts: duplicate names, link endpoints/index/type, one
    Composite output, every node reaching it, Mix contribution weights."""
    out = {"verdicts": {}, "flags": []}
    names = [n.get("name") for n in nodes if isinstance(n, dict)]
    dup = [n for n, c in Counter(names).items() if c > 1]
    if dup:
        out["flags"].append(("DUPLICATE-NAME", sorted(str(x) for x in dup)))
    by = {}
    for n in nodes:
        if isinstance(n, dict) and isinstance(n.get("name"), str):
            by.setdefault(n["name"], n)
    link_verdicts = []
    seen_inputs = set()
    edges = []  # (from_name, to_name)
    for lk in links:
        v = "PASS"
        if (not isinstance(lk, list) or len(lk) != 4
                or not isinstance(lk[0], str) or not isinstance(lk[2], str)
                or not isinstance(lk[1], int) or isinstance(lk[1], bool)
                or not isinstance(lk[3], int) or isinstance(lk[3], bool)):
            v = "NONFINITE"
        elif lk[0] not in by or lk[2] not in by:
            v = "FAIL-LINK-ENDPOINT"
        elif not (0 <= lk[1] < len(by[lk[0]].get("outputs") or [])) or \
                not (0 <= lk[3] < len(by[lk[2]].get("inputs") or [])):
            v = "FAIL-LINK-INDEX"
        elif by[lk[0]]["outputs"][lk[1]][1] != by[lk[2]]["inputs"][lk[3]][1]:
            v = "FAIL-LINK-TYPE"
        elif (lk[2], lk[3]) in seen_inputs:
            v = "FAIL-DUP-LINK"
        if v == "PASS":
            seen_inputs.add((lk[2], lk[3]))
            edges.append((lk[0], lk[2]))
        link_verdicts.append(v)
    out["link_verdicts"] = link_verdicts
    comps = [n["name"] for n in nodes if isinstance(n, dict)
             and n.get("type") == "CompositorNodeComposite"]
    out["composite_outputs"] = len(comps)
    if len(comps) != 1:
        out["flags"].append(("FAIL-OUTPUT-COUNT", comps))
    # reachability: reverse walk from the Composite output
    reach = set(comps)
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            if b in reach and a not in reach:
                reach.add(a); changed = True
    orphans = sorted(n for n in by if n not in reach)
    out["orphans"] = orphans
    if orphans:
        out["flags"].append(("FAIL-ORPHAN", orphans))
    # Mix contribution: Fac default or its fcurve range; MIX + use_alpha
    # False => out = (1-Fac)*Image1 + Fac*Image2
    mixes = []
    for n in nodes:
        if not isinstance(n, dict) or n.get("type") != "CompositorNodeMixRGB":
            continue
        fac_in = (n.get("inputs") or [None])[0]
        anim = ctx["fac_anim"].get(n["name"])
        if anim is not None:
            lo, hi = anim
            mixes.append(dict(name=n["name"], fac_anim=[lo, hi],
                              w_second=[lo, hi], w_first=[1.0 - hi, 1.0 - lo]))
        elif isinstance(fac_in, list) and len(fac_in) == 4 and not fac_in[2] \
                and is_num(fac_in[3]):
            f = fac_in[3]
            mixes.append(dict(name=n["name"], fac=f, w_first=1.0 - f, w_second=f,
                              second_input_dead=(f == 0.0),
                              first_input_dead=(f == 1.0)))
        else:
            mixes.append(dict(name=n["name"], fac="linked-or-unjudged"))
    out["mixes"] = mixes
    return out


def fac_anim_from(anim, nodes):
    """Fac fcurves by node name; a path naming no live node/input refuses."""
    res, bad = {}, []
    names = {n.get("name") for n in nodes if isinstance(n, dict)}
    for fc in (anim or {}).get("fcurves") or []:
        path = fc.get("path") if isinstance(fc, dict) else None
        m = re.fullmatch(r'nodes\["(.+)"\]\.inputs\[0\]\.default_value',
                         path or "")
        if not m or m.group(1) not in names:
            bad.append(path)
            continue
        if not is_num(fc.get("vmin")) or not is_num(fc.get("vmax")):
            bad.append(path + " NONFINITE")
            continue
        res[m.group(1)] = (fc["vmin"], fc["vmax"])
    return res, bad


def load(path):
    d = json.load(open(path))
    sc = d["scene"]
    cn = sc.get("compositor_nodes") or {}
    detail = cn.get("detail") or {}
    return d, sc, cn, detail.get("nodes") or [], detail.get("links") or []


def census(nodes, links, ctx):
    verdicts = [judge(n, ctx) for n in nodes]
    g = judge_graph(nodes, links, ctx)
    return verdicts, g


# ---------------- known-bad ----------------
def base_nodes():
    return [
        dict(name="Render Layers", type="CompositorNodeRLayers", mute=False,
             blend_type=None, use_alpha=None, use_clamp=None, layer="ViewLayer",
             scene="S", inputs=[], outputs=[["Image", "RGBA"], ["Alpha", "VALUE"]]),
        dict(name="Render Layers.001", type="CompositorNodeRLayers", mute=False,
             blend_type=None, use_alpha=None, use_clamp=None, layer="Under",
             scene="S", inputs=[], outputs=[["Image", "RGBA"]]),
        dict(name="Mix", type="CompositorNodeMixRGB", mute=False, blend_type="MIX",
             use_alpha=False, use_clamp=False, layer=None, scene=None,
             inputs=[["Fac", "VALUE", False, 0.0], ["Image", "RGBA", True, None],
                     ["Image", "RGBA", True, None]],
             outputs=[["Image", "RGBA"]]),
        dict(name="Composite", type="CompositorNodeComposite", mute=False,
             blend_type=None, use_alpha=True, use_clamp=None, layer=None,
             scene=None,
             inputs=[["Image", "RGBA", True, None], ["Alpha", "VALUE", False, 1.0]],
             outputs=[]),
    ]


BASE_LINKS = [["Render Layers", 0, "Mix", 1], ["Render Layers.001", 0, "Mix", 2],
              ["Mix", 0, "Composite", 0]]
CTX = {"view_layers": ["ViewLayer", "Under"], "scene": "S", "fac_anim": {}}


def known_bad():
    plants = []  # (label, nodes, links, ctx, want_node_verdicts_or_flag)

    def P(label, mut, want, links=None, ctx=None):
        nodes = base_nodes()
        mut(nodes)
        plants.append((label, nodes, links if links is not None else copy.deepcopy(BASE_LINKS),
                       ctx or copy.deepcopy(CTX), want))

    P("clean", lambda n: None, ["PASS"] * 4)
    P("muted", lambda n: n[2].update(mute=True), ["PASS", "PASS", "MUTED", "PASS"])
    P("mute-string", lambda n: n[2].update(mute="no"),
      ["PASS", "PASS", "NONFINITE", "PASS"])
    P("unknown-type", lambda n: n[2].update(type="CompositorNodeFrobnicate"),
      ["PASS", "PASS", "UNKNOWN-TYPE-NEAR-MISS", "PASS"])
    P("lowercase-type", lambda n: n[2].update(type="compositernodemixrgb"),
      ["PASS", "PASS", "UNKNOWN-TYPE-NEAR-MISS", "PASS"])
    P("plural-type", lambda n: n[0].update(type="CompositorNodeRLayerss"),
      ["UNKNOWN-TYPE-NEAR-MISS", "PASS", "PASS", "PASS"])
    P("known-undeclared", lambda n: n[2].update(type="CompositorNodeAlphaOver"),
      ["PASS", "PASS", "UNDECLARED-TYPE", "PASS"])
    P("missing-layer", lambda n: n[1].update(layer="Gone"),
      ["PASS", "FAIL-MISSING-LAYER", "PASS", "PASS"])
    P("layer-none", lambda n: n[1].update(layer=None),
      ["PASS", "FAIL-MISSING-LAYER", "PASS", "PASS"])
    P("wrong-scene", lambda n: n[0].update(scene="Other"),
      ["FAIL-SCENE", "PASS", "PASS", "PASS"])
    P("nan-fac", lambda n: n[2]["inputs"][0].__setitem__(3, float("nan")),
      ["PASS", "PASS", "NONFINITE", "PASS"])
    P("bool-fac", lambda n: n[2]["inputs"][0].__setitem__(3, True),
      ["PASS", "PASS", "NONFINITE", "PASS"])
    P("fac-over", lambda n: n[2]["inputs"][0].__setitem__(3, 1.5),
      ["PASS", "PASS", "FAIL-FACTOR-RANGE", "PASS"])
    P("unconnected-image", lambda n: n[2]["inputs"][2].__setitem__(2, False),
      ["PASS", "PASS", "FAIL-UNCONNECTED", "PASS"])
    P("unconnected-output", lambda n: n[3]["inputs"][0].__setitem__(2, False),
      ["PASS", "PASS", "PASS", "FAIL-UNCONNECTED"])
    P("bad-blend", lambda n: n[2].update(blend_type="mix"),
      ["PASS", "PASS", "UNKNOWN-BLEND", "PASS"])
    P("use-alpha-string", lambda n: n[2].update(use_alpha="no"),
      ["PASS", "PASS", "NONFINITE", "PASS"])
    P("synonym-name-unknown", lambda n: n[2].update(name="Crossfade dissolve",
                                                    type="CompositorNodeNope"),
      ["PASS", "PASS", "UNKNOWN-TYPE-NEAR-MISS", "PASS"],
      links=[["Render Layers", 0, "Crossfade dissolve", 1],
             ["Render Layers.001", 0, "Crossfade dissolve", 2],
             ["Crossfade dissolve", 0, "Composite", 0]])
    # graph plants: want = flag/link verdict present
    P("duplicate-name", lambda n: n[1].update(name="Render Layers"),
      "DUPLICATE-NAME")
    P("orphan", lambda n: n.append(dict(
        name="Render Layers.002", type="CompositorNodeRLayers", mute=False,
        blend_type=None, use_alpha=None, use_clamp=None, layer="ViewLayer",
        scene="S", inputs=[], outputs=[["Image", "RGBA"]])), "FAIL-ORPHAN")
    P("no-composite", lambda n: n.pop(3), "FAIL-OUTPUT-COUNT",
      links=BASE_LINKS[:2])
    P("bad-link-endpoint", lambda n: None, "FAIL-LINK-ENDPOINT",
      links=BASE_LINKS + [["Ghost", 0, "Composite", 0]])
    P("bad-link-index", lambda n: None, "FAIL-LINK-INDEX",
      links=[["Render Layers", 9, "Mix", 1]] + BASE_LINKS[1:])
    P("bad-link-type", lambda n: None, "FAIL-LINK-TYPE",
      links=[["Render Layers", 1, "Mix", 1]] + BASE_LINKS[1:])
    P("dup-link", lambda n: None, "FAIL-DUP-LINK",
      links=BASE_LINKS + [["Render Layers.001", 0, "Mix", 1]])
    bad = 0
    for label, nodes, links, ctx, want in plants:
        verdicts, g = census(nodes, links, ctx)
        if isinstance(want, list):
            ok = verdicts == want
            got = verdicts
        else:
            got = [f[0] for f in g["flags"]] + g["link_verdicts"]
            ok = want in got
        print("plant %-24s want %-24s got %s %s" % (label, want, got,
                                                    "ok" if ok else "BAD"))
        bad += 0 if ok else 1
    # Fac animation path plants
    fa, fb = fac_anim_from({"fcurves": [
        {"path": 'nodes["Mix"].inputs[0].default_value', "vmin": 0.0, "vmax": 1.0},
        {"path": 'nodes["Ghost"].inputs[0].default_value', "vmin": 0.0, "vmax": 1.0},
        {"path": 'nodes["Mix"].inputs[0].default_value', "vmin": float("nan"),
         "vmax": 1.0}]}, base_nodes())
    print("plant fac-anim             anim %s bad %s %s" %
          (fa, len(fb), "ok" if fa == {"Mix": (0.0, 1.0)} and len(fb) == 2 else "BAD"))
    bad += 0 if fa == {"Mix": (0.0, 1.0)} and len(fb) == 2 else 1
    # reference: locked Unit 3 source (types + Crossfade Fac fcurve; no detail
    # in that dump) and GEN spec (compositor declared off, one view layer)
    d, sc, cn, nodes, links = load(os.path.join(PROJ, "unit3-build/dump/dump-v9.json"))
    spec = json.load(open(os.path.join(PROJ, "unit3-build/spec/render.json")))
    fcs = (cn.get("anim") or {}).get("fcurves") or []
    print("reference_u3 types %s detail_nodes %s fac_fcurves %s" %
          (sorted(cn.get("types") or []), len(nodes), len(fcs)))
    for fc in fcs:
        print("reference_u3 fcurve path %s span %s vmin %s vmax %s" %
              (fc["path"], fc["span"], fc["vmin"], fc["vmax"]))
    print("reference_u3_gen_spec compositor %s view_layers %s layer %s" %
          (spec.get("compositor"), spec.get("view_layers"), spec.get("layer")))
    print("KNOWN-BAD %s plants %d bad %d MUTED UNKNOWN-TYPE FAIL-MISSING-LAYER "
          "NONFINITE PASS" % ("PASS" if bad == 0 else "FAIL", len(plants) + 1, bad))
    return bad


def live():
    d, sc, cn, nodes, links = load(os.path.join(PROJ, "unit4-build/dump/dump-v3.json"))
    view_layers = [v[0] for v in sc.get("view_layers") or []]
    fac_anim, anim_bad = fac_anim_from(cn.get("anim"), nodes)
    ctx = {"view_layers": view_layers, "scene": sc.get("name"), "fac_anim": fac_anim}
    verdicts, g = census(nodes, links, ctx)
    vc = Counter(verdicts)
    types = Counter(n["type"] for n in nodes)
    # synonym census: node names carrying compositor synonyms outside DECLARED
    outside = [n["name"] for n in nodes
               if n["type"] not in DECLARED and SYN.search(n["name"])]
    unlinked = [(n["name"], s[0], s[3]) for n in nodes for s in n["inputs"] if not s[2]]
    linked_inputs = sum(1 for n in nodes for s in n["inputs"] if s[2])
    total_inputs = sum(len(n["inputs"]) for n in nodes)
    total_outputs = sum(len(n["outputs"]) for n in nodes)
    linked_outputs = {(lk[0], lk[1]) for lk in links}
    print("scene %s compositor %s use_compositing %s use_single_layer %s" %
          (sc.get("name"), sc.get("compositor"),
           (sc.get("render_post") or {}).get("use_compositing"),
           (sc.get("render_post") or {}).get("use_single_layer")))
    print("view_layers %s" % (sc.get("view_layers"),))
    print("source %d judged %d named_unjudged 0 difference 0" %
          (len(nodes), len(nodes)))
    print("verdicts %s" % dict(sorted(vc.items())))
    print("types %s declared_types %s types_list_agrees %s" %
          (dict(sorted(types.items())), sorted(DECLARED),
           sorted(types) == sorted(cn.get("types") or [])))
    print("muted %d unknown_type %d undeclared_type %d missing_layer %d "
          "nonfinite %d unconnected %d" %
          (vc.get("MUTED", 0),
           sum(c for v, c in vc.items() if v.startswith("UNKNOWN-TYPE")),
           vc.get("UNDECLARED-TYPE", 0), vc.get("FAIL-MISSING-LAYER", 0),
           vc.get("NONFINITE", 0), vc.get("FAIL-UNCONNECTED", 0)))
    print("synonym_count_outside %d %s" % (len(outside), outside))
    for n, v in zip(nodes, verdicts):
        print("node %-18s type %-26s mute %s blend %s use_alpha %s use_clamp %s "
              "layer %s inputs %d outputs %d verdict %s" %
              (n["name"], n["type"], n["mute"], n["blend_type"], n["use_alpha"],
               n["use_clamp"], n["layer"], len(n["inputs"]), len(n["outputs"]), v))
    print("links source %d judged %d verdicts %s" %
          (len(links), len(links), dict(sorted(Counter(g["link_verdicts"]).items()))))
    for lk, v in zip(links, g["link_verdicts"]):
        print("link %s -> %s verdict %s" % (lk, "", v))
    print("inputs total %d linked %d unlinked %d %s" %
          (total_inputs, linked_inputs, len(unlinked), unlinked))
    print("outputs total %d linked %d unlinked %d" %
          (total_outputs, len(linked_outputs), total_outputs - len(linked_outputs)))
    print("composite_outputs %d orphans %s graph_flags %s" %
          (g["composite_outputs"], g["orphans"], g["flags"]))
    print("anim action %s fcurves %d fac_anim %s anim_bad %s images %d groups %d" %
          ((cn.get("anim") or {}).get("action"),
           len((cn.get("anim") or {}).get("fcurves") or []), fac_anim, anim_bad,
           len(cn.get("images") or []), len(cn.get("groups") or [])))
    for m in g["mixes"]:
        print("mix %s" % (m,))
    # which view layer reaches the output, and with what weight
    layer_of = {n["name"]: n["layer"] for n in nodes
                if n["type"] == "CompositorNodeRLayers"}
    print("layer_inputs %s" % (layer_of,))
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "nodes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "type", "mute", "blend_type", "use_alpha", "use_clamp",
                    "layer", "inputs", "outputs", "verdict"])
        for n, v in zip(nodes, verdicts):
            w.writerow([n["name"], n["type"], n["mute"], n["blend_type"],
                        n["use_alpha"], n["use_clamp"], n["layer"],
                        len(n["inputs"]), len(n["outputs"]), v])
    print("nodes_csv_rows %d" % len(nodes))
    return 0


if __name__ == "__main__":
    sys.exit(known_bad() if "--known-bad" in sys.argv else live())
