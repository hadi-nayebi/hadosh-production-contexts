#!/usr/bin/env python3
"""Planted validator tests for the JSON compartments v2 proposal (row 39651).

Design-only: validates the proposed unit -> beats -> variants{inherits,
end_state} shape in memory. No scene JSON is read or written.
Run: python3 plans/context/jsonc_v2_planted_test.py
"""
import copy

SFX_APPROVED_SECTION_ZERO = {"sfx_camera_shutter"}  # Hadi 2026-12-10: shutter only

def validate(doc, profile="section-zero"):
    errs = []
    # B1 split architecture: no legacy root tree / clock wrappers anywhere
    if "root" in doc: errs.append("B1: legacy root tree present")
    def walk(o):
        if isinstance(o, dict):
            if "clock" in o: errs.append("B1: clock wrapper present")
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(doc)
    # B2/B3/B5 decoupled variants / separated audio / flat root assets
    for key, tag in (("variants", "B2: variants outside beat/unit boundary"),
                     ("audio_runs", "B3: top-level audio_runs"),
                     ("assets", "B5: flat root assets")):
        if key in doc: errs.append(tag)
    units = doc.get("units")
    if not units: return errs + ["B1: no units[]"]
    beat_ids = []
    for u in units:
        assets = u.get("assets", {})
        for aid, a in assets.items():  # B5 unit manifest completeness
            if not a.get("src") or not a.get("role") or not a.get("sha256"):
                errs.append(f"B5: unit asset {aid} missing src, role or sha256")
            if a.get("role") == "sfx" and profile == "section-zero" \
               and aid not in SFX_APPROVED_SECTION_ZERO:
                errs.append(f"SFX: {aid} not approved for Section Zero (shutter only)")
        for m in u.get("audio", {}).get("music", []):  # B4 unit music anchors
            for end in ("anchor", "until"):
                if not (isinstance(m.get(end), list) and isinstance(m[end][0], str)):
                    errs.append(f"B4: unit music {end} not a [beat_id, offset] anchor")
        for b in u.get("beats", []):
            beat_ids.append(b["id"])
            if "audio_runs" in b: errs.append(f"B3: {b['id']} carries audio_runs")
            variants = b.get("variants", {})
            if b.get("active_variant") not in variants:
                errs.append(f"B2: {b['id']} active_variant not in variants")
            node_ids = set()
            for name, v in variants.items():
                if "inherits" in v and v["inherits"] not in variants:
                    errs.append(f"B2: {b['id']}.{name} inherits unknown variant")
                # end_state required on the base variant; inheriting variants
                # must declare it too if they touch visuals/camera (rejoin pop)
                if "inherits" not in v and "end_state" not in v:
                    errs.append(f"B2/B6: {b['id']}.{name} has no end_state")
                vis = v.get("visuals", {})
                node_ids |= {n["id"] for n in vis.get("nodes", [])}
                for n in vis.get("nodes", []):
                    if "time" not in n: errs.append(f"B6: node {n['id']} has no explicit end")
                for ref in vis.get("carry_over", []):  # B6 hand-off contract
                    if ref not in node_ids and ref not in vis.get("carry_over_declared", []):
                        errs.append(f"B6: carry_over {ref} is not a declared node")
                aud = v.get("audio", {})
                for s in aud.get("sfx", []):
                    if s.get("asset") not in assets:
                        errs.append(f"B3: sfx asset {s.get('asset')} not in unit assets")
    if len(beat_ids) != len(set(beat_ids)): errs.append("duplicate beat ids")
    return errs

GOOD = {"units": [{"id": "unit-10", "assets": {
        "aud_b090_ravi": {"src": "assets/audio/ravi/B090.wav", "role": "narration", "sha256": "x"},
        "stem_void_pad": {"src": "assets/music/void_pad.wav", "role": "music_stem", "sha256": "y"},
        "sfx_camera_shutter": {"src": "assets/sfx/shutter.wav", "role": "sfx", "sha256": "z"}},
    "audio": {"music": [{"stem": "stem_void_pad", "anchor": ["B090", 0.0],
                         "until": ["B090", 0.0], "gain_db": -18}]},
    "beats": [{"id": "B090", "src": "shared/TRANSCRIPT_LOCKED_ALL.md#B090",
               "timing": {"lead_s": 0.25, "tail_s": 0.2, "pause_after_s": 0.6},
               "active_variant": "A",
               "variants": {
                   "A": {"written": {"narration": "..."},
                         "audio": {"narration": {"voices": {"placeholder": "aud_b090_ravi"}}},
                         "visuals": {"camera": {"mode": "ride_along"},
                                     "carry_over": ["boat_spine"],
                                     "nodes": [{"id": "boat_spine", "time": [0.0, 3.8]}]},
                         "end_state": {"camera_u": 0.72}},
                   "B": {"inherits": "A", "visuals": {"camera": {"offset": [1.2, 2.4, 1.8]}},
                         "end_state": {"camera_u": 0.72}}}}]}]}

def case(name, mutate):
    doc = copy.deepcopy(GOOD); mutate(doc)
    errs = validate(doc)
    print(f"{'REFUSED' if errs else 'PASSED '} {name}: {'; '.join(errs) or '0 errors'}")
    return errs

if __name__ == "__main__":
    assert validate(GOOD) == [], validate(GOOD)
    print("PASSED  good v2 sample: 0 errors")
    bad = [
        ("B1 root tree + clock", lambda d: d.update(root={"clock": {}})),
        ("B2 root.variants", lambda d: d.update(variants={})),
        ("B2 inherits unknown", lambda d: d["units"][0]["beats"][0]["variants"]["B"].update(inherits="Z")),
        ("B2/B6 base variant no end_state", lambda d: d["units"][0]["beats"][0]["variants"]["A"].pop("end_state")),
        ("B3 top-level audio_runs", lambda d: d.update(audio_runs=[])),
        ("B4 music anchor in seconds", lambda d: d["units"][0]["audio"]["music"][0].update(anchor=412.5)),
        ("B5 flat root assets", lambda d: d.update(assets={})),
        ("B5 unit asset no sha256", lambda d: d["units"][0]["assets"]["aud_b090_ravi"].pop("sha256")),
        ("B6 carry_over undeclared node", lambda d: d["units"][0]["beats"][0]["variants"]["A"]["visuals"].update(carry_over=["ghost"])),
        ("SFX punch not approved (Section Zero)", lambda d: d["units"][0]["assets"].update(
            sfx_punch={"src": "assets/sfx/grid_punch.wav", "role": "sfx", "sha256": "p"})),
    ]
    for name, mut in bad:
        assert case(name, mut), f"bad case not refused: {name}"
    print(f"OK: good sample passes, {len(bad)}/{len(bad)} planted bad samples refused")
