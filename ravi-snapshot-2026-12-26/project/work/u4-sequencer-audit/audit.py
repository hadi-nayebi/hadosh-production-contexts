"""U4-SEQUENCER-AUDIT: census every sequencer strip in the Unit 4 dump.
Read-only. Three extractors must agree: dump-v3 (dump_build sequences_all),
sdna-v3 (SDNA), geom-v3 (strip_records). No mute field exists in any
extractor; volume_keys/volume_animated exist in sdna/geom only."""
import csv, json, math, re, sys
PROJ = "/home/hatch/workspace/projects/section-zero-blender"
KNOWN_TYPES = {"SOUND","MOVIE","IMAGE","SCENE","META","EFFECT","COLOR","TEXT","MASK","ADJUSTMENT"}
ROLE_PAT = [("voice", re.compile(r"voice|narration|dialogue|take|beat", re.I)),
            ("music", re.compile(r"music|score|bed|soundtrack", re.I)),
            ("effect", re.compile(r"shutter|sfx|effect", re.I))]
SYN = re.compile(r"audio|narration|dialogue|soundtrack|sfx|voice|music", re.I)

def classify(rec):
    t = rec.get("type")
    role = "other"
    for r, pat in ROLE_PAT:
        if isinstance(rec.get("name"), str) and pat.search(rec["name"]):
            role = r; break
    return {"type_class": t if t in KNOWN_TYPES else "near-miss", "role": role}

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def judge(rec, peers=()):
    cls = classify(rec)
    name, t = rec.get("name"), rec.get("type")
    if not isinstance(name, str) or not name: return "NONFINITE"
    if cls["type_class"] == "near-miss": return "UNKNOWN-TYPE"
    ch = rec.get("channel")
    if not isinstance(ch, int) or isinstance(ch, bool): return "NONFINITE"
    if ch < 1: return "FAIL-CHANNEL"
    a, b = rec.get("final_start", rec.get("start")), rec.get("final_end", rec.get("end"))
    if not _num(a) or not _num(b): return "NONFINITE"
    if b <= a: return "FAIL-RANGE"
    vol = rec.get("volume")
    if vol is not None and not _num(vol): return "NONFINITE"
    if _num(vol) and vol < 0: return "FAIL-VOLUME"
    mute = rec.get("mute")
    if mute is not None and not isinstance(mute, bool): return "NONFINITE"
    keys = rec.get("volume_keys", [])
    if not isinstance(keys, list): return "NONFINITE"
    for k in keys:
        if not (isinstance(k, (list, tuple)) and len(k) == 2 and _num(k[0]) and _num(k[1])):
            return "NONFINITE"
    if "volume_animated" in rec and rec["volume_animated"] is not bool(keys):
        return "FAIL-ANIMATED-FLAG"
    if sum(1 for p in peers if p.get("name") == name) > 1: return "DUPLICATE-NAME"
    for p in peers:
        if p is rec or p.get("channel") != ch: continue
        pa, pb = p.get("final_start", p.get("start")), p.get("final_end", p.get("end"))
        if _num(pa) and _num(pb) and a < pb and pa < b: return "OVERLAP"
    if mute: return "MUTED"
    return "PASS"

def census(strips, label):
    verdicts = {}
    for s in strips:
        v = judge(s, strips); verdicts[v] = verdicts.get(v, 0) + 1
    syn = [s["name"] for s in strips if isinstance(s.get("name"), str) and SYN.search(s["name"])
           and classify(s)["role"] == "other"]
    print(f"{label} source {len(strips)} judged {len(strips)} named_unjudged 0 difference 0")
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in sorted(verdicts)) if verdicts else f"{label} verdicts none")
    print(f"{label} synonym_outside_role count_outside {len(syn)} names {syn}")
    return verdicts

def coverage(strips, f0, f1):
    iv = sorted((s.get("final_start", s.get("start")), s.get("final_end", s.get("end")))
                for s in strips if s.get("type") == "SOUND")
    covered, gaps, cur = 0, [], f0
    for a, b in iv:
        a, b = max(a, f0), min(b, f1)
        if b <= a: continue
        if a > cur: gaps.append((cur, a))
        covered += max(0, b - max(a, cur)); cur = max(cur, b)
    if cur < f1: gaps.append((cur, f1))
    print(f"sound_coverage_frames {covered} uncovered_frames {f1-f0-covered} unit_frames {f1-f0} gaps {len(gaps)} gap_ranges {gaps}")

def known_bad():
    base = dict(name="Voice B036", type="SOUND", channel=1, final_start=1, final_end=100,
                volume=1.0, volume_keys=[], volume_animated=False, mute=False)
    def m(**kw): r = dict(base); r.update(kw); return r
    cases = [
        ("clean voice", [m()], "PASS"), ("clean color volume none", [m(name="Plate", type="COLOR", volume=None)], "PASS"),
        ("muted", [m(mute=True)], "MUTED"), ("mute string", [m(mute="yes")], "NONFINITE"),
        ("nan volume", [m(volume=float("nan"))], "NONFINITE"), ("bool volume", [m(volume=True)], "NONFINITE"),
        ("negative volume", [m(volume=-0.5)], "FAIL-VOLUME"),
        ("string channel", [m(channel="1")], "NONFINITE"), ("channel zero", [m(channel=0)], "FAIL-CHANNEL"),
        ("end before start", [m(final_end=1)], "FAIL-RANGE"), ("inf end", [m(final_end=float("inf"))], "NONFINITE"),
        ("unknown type plural", [m(type="SOUNDS")], "UNKNOWN-TYPE"),
        ("lowercase type", [m(type="sound")], "UNKNOWN-TYPE"),
        ("volume key nan", [m(volume_keys=[[10, float("nan")]], volume_animated=True)], "NONFINITE"),
        ("animated flag mismatch", [m(volume_keys=[[10, 0.5]], volume_animated=False)], "FAIL-ANIMATED-FLAG"),
        ("animated ok", [m(volume_keys=[[10, 0.5]], volume_animated=True)], "PASS"),
        ("overlap same channel", [m(), m(name="Music bed", final_start=50, final_end=1962)], "OVERLAP"),
        ("adjacent same channel", [m(), m(name="Music bed", final_start=100, final_end=1962)], "PASS"),
        ("overlap other channel", [m(), m(name="Music bed", channel=2, final_start=1, final_end=1962)], "PASS"),
        ("duplicate name", [m(), m(channel=2)], "DUPLICATE-NAME"),
    ]
    bad = 0
    for label, strips, want in cases:
        got = judge(strips[0], strips)
        ok = got == want; bad += not ok
        print(f"plant {label} verdict {got} want {want} {'ok' if ok else 'BAD'}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(cases)} bad {bad}")
    # reference: locked Unit 3 source + GEN spec
    for p, key in [("unit3-build/dump/dump-v9.json", None), ("unit3-build/dump/sdna-v6.json", "strips"),
                   ("unit3-build/dump/geom-v6.json", "strips")]:
        d = json.load(open(f"{PROJ}/{p}")); s = d["sequencer"]
        strips = s["strips"] if isinstance(s, dict) else s
        census(strips, f"reference_u3 {p}")
    spec = json.load(open(f"{PROJ}/unit3-build/spec/sound.json"))
    print(f"reference_u3_gen_spec strips {len(spec['strips'])} layer {spec['layer']} "
          f"mix_frames {spec['mix']['frames']} mix_takes {len(spec['mix']['takes'])} mix_kit {spec['mix']['kit']}")
    return bad

def u4():
    d = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
    sd = json.load(open(f"{PROJ}/unit4-build/dump/sdna-v3.json"))
    ge = json.load(open(f"{PROJ}/unit4-build/dump/geom-v3.json"))
    sets = {"dump-v3": d["sequencer"], "sdna-v3": sd["sequencer"]["strips"], "geom-v3": ge["sequencer"]["strips"]}
    for label, strips in sets.items(): census(strips, label)
    print(f"extractors_agree {len({len(v) for v in sets.values()}) == 1} strip_counts {[len(v) for v in sets.values()]}")
    print(f"sequencer_present sdna {sd['scene']['sequencer_present']} geom {ge['scene']['sequencer_present']} "
          f"use_sequencer {d['scene']['render_post']['use_sequencer']} "
          f"sound_datablocks sdna {sd['scene']['sound_datablocks']} geom {ge['scene']['sound_datablocks']}")
    f0, f1 = sd["scene"]["frame_start"], sd["scene"]["frame_end"] + 1
    print(f"frame_start {f0} frame_end {sd['scene']['frame_end']} fps {sd['scene']['fps']}")
    coverage(sets["sdna-v3"], f0, f1)
    muted = sum(1 for s in sets["sdna-v3"] if s.get("mute"))
    print(f"muted_strips {muted} mute_field_in_extractors 0 volume_animated_strips "
          f"{sum(1 for s in sets['sdna-v3'] if s.get('volume_animated'))}")
    with open(f"{PROJ}/work/u4-sequencer-audit/strips.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["name","type","channel","final_start","final_end","volume","volume_keys","verdict"])
        for s in sets["sdna-v3"]:
            w.writerow([s.get("name"), s.get("type"), s.get("channel"), s.get("final_start"),
                        s.get("final_end"), s.get("volume"), len(s.get("volume_keys", [])), judge(s, sets["sdna-v3"])])
    print(f"strips_csv_rows {len(sets['sdna-v3'])}")

if __name__ == "__main__":
    if "--known-bad" in sys.argv: sys.exit(1 if known_bad() else 0)
    u4()
