#!/usr/bin/env python3
"""Unit 4 speaker and sound audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN speakers and sounds are declared by owner and name, or zero
by declaration, never carried silently; film audio stays the
external mix. Blender API (docs.blender.org Speaker and Sound
pages, fetched Dec 26 2026): a SPEAKER object carries a Speaker
datablock with sound (Sound or None), volume/volume_min/
volume_max/cone_volume_outer in [0, 1], pitch in [0.1, 10],
attenuation/distance_reference/distance_max in [0, inf],
cone_angle_inner/cone_angle_outer in [0, 360], muted bool.
A Sound datablock carries filepath (str, never None),
packed_file, samplerate (int Hz), channels enum INVALID/MONO/
STEREO/STEREO_LFE/CHANNELS_4/CHANNELS_5/SURROUND_51/
SURROUND_61/SURROUND_71, use_mono/use_memory_cache bool.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. No extractor records a speaker datablock or a sounds
  family (verified: no speaker/sound/audio key in dump/extras,
  no such top-level or counts key, dump_build.py never reads
  speaker or sounds), so every live row is speaker=None:
  UNRECORDED for every claimed Blender object type (all sixteen
  claimed, so no type reads clean by omission), UNKNOWN-OWNER
  otherwise. Named unjudged = 0: absence is a verdict by name.
- presence channels beside the rows: the object-type census
  records SPEAKER objects directly (a speaker object cannot
  hide), and geom/sdna scene.sound_datablocks counts Sound
  datablocks in the source blend.
- recorded-speaker verdicts (plants; GEN check shape):
  NONFINITE (blank, whitespace, padded or duplicate speaker
  name; sound name blank/padded/wrong type; volume, pitch,
  attenuation, cone or distance value wrong type, bool or
  non-finite; muted/use_mono/packed not bool; filepath not
  str; samplerate not int) / UNKNOWN-OWNER / UNKNOWN-CHANNELS
  (channels enum outside the claimed doc set) / FAIL-RANGE
  (volume family outside [0, 1], pitch outside [0.1, 10], cone
  angle outside [0, 360], negative attenuation/distance,
  volume_min above volume_max, cone inner above outer) / PASS.
- named limits: speaker names, sound names, filepaths, packed
  state and every speaker/sound value are absent from dump-v3
  and judged on plants only; whether a declared filepath exists
  on disk and animation of volume/pitch are unjudged here. The
  GEN check must read speakers and sounds from the built scene.
  Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "HAIR",
                "POINTCLOUD", "VOLUME", "GPENCIL", "ARMATURE",
                "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                "CAMERA", "SPEAKER"}
CHANNELS = {"INVALID", "MONO", "STEREO", "STEREO_LFE",
            "CHANNELS_4", "CHANNELS_5", "SURROUND_51",
            "SURROUND_61", "SURROUND_71"}
UNIT_FIELDS = ("volume", "volume_min", "volume_max",
               "cone_volume_outer")
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-CHANNELS",
        "FAIL-RANGE", "UNRECORDED", "PASS"]


def classify(rec):
    kind = rec.get("owner_kind")
    if not isinstance(kind, str) or kind not in OBJECT_KINDS:
        return "near-miss"
    return kind


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def _name(v):
    return isinstance(v, str) and bool(v.strip()) and v == v.strip()


def judge(rec, siblings=None):
    """rec: owner, owner_kind, speaker (datablock name, None =
    field absent), sound (name or None), volume, volume_min,
    volume_max, pitch, attenuation, cone_angle_inner,
    cone_angle_outer, cone_volume_outer, distance_reference,
    distance_max, muted, filepath, packed, channels, samplerate,
    use_mono."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("speaker") is None:
        return "UNRECORDED"
    name = rec["speaker"]
    if not _name(name):
        return "NONFINITE"
    if siblings is not None and siblings.count(name) > 1:
        return "NONFINITE"
    if rec.get("sound") is not None and not _name(rec["sound"]):
        return "NONFINITE"
    for k in UNIT_FIELDS + ("pitch", "attenuation",
                            "cone_angle_inner", "cone_angle_outer",
                            "distance_reference", "distance_max"):
        if not _num(rec.get(k)):
            return "NONFINITE"
    for k in ("muted", "packed", "use_mono"):
        if not isinstance(rec.get(k), bool):
            return "NONFINITE"
    if not isinstance(rec.get("filepath"), str):
        return "NONFINITE"
    if not isinstance(rec.get("samplerate"), int) \
            or isinstance(rec.get("samplerate"), bool):
        return "NONFINITE"
    if not isinstance(rec.get("channels"), str) \
            or rec["channels"] not in CHANNELS:
        return "UNKNOWN-CHANNELS"
    if any(not 0 <= rec[k] <= 1 for k in UNIT_FIELDS):
        return "FAIL-RANGE"
    if not 0.1 <= rec["pitch"] <= 10:
        return "FAIL-RANGE"
    if not (0 <= rec["cone_angle_inner"] <= 360
            and 0 <= rec["cone_angle_outer"] <= 360):
        return "FAIL-RANGE"
    if rec["attenuation"] < 0 or rec["distance_reference"] < 0 \
            or rec["distance_max"] < 0:
        return "FAIL-RANGE"
    if rec["volume_min"] > rec["volume_max"] \
            or rec["cone_angle_inner"] > rec["cone_angle_outer"]:
        return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    return [dict(owner=o["name"], owner_kind=o.get("type"),
                 speaker=o.get("speaker")) for o in dump["objects"]]


def field_census(*docs):
    """Synonym census: dict keys naming speakers or sounds."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"speaker|sound|audio", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "sound_datablocks"
                     else outside)[k] += 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for d in docs:
        walk(d)
    return claimed, outside


def run(label, dump, extra_docs=()):
    rows = load_rows(dump)
    for r in rows:
        r["verdict"] = judge(r)
    verdicts = Counter(r["verdict"] for r in rows)
    kinds = Counter(r["owner_kind"] for r in rows)
    claimed, outside = field_census(dump, *extra_docs)
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OBJECT_KINDS)}")
    print(f"{label} field_synonyms claimed_sound_datablocks "
          f"{claimed['sound_datablocks']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} top_level_keys {len(dump)} "
          + " ".join(sorted(dump)))
    print(f"{label} counts_keys {len(dump.get('counts') or {})} "
          + " ".join(sorted(dump.get("counts") or {})))
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} speakers_recorded "
          f"{sum(r['speaker'] is not None for r in rows)} "
          f"speaker_objects {kinds['SPEAKER']} "
          f"owners_unrecorded {verdicts['UNRECORDED']}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="SPEAKER",
                speaker="Plant speaker", sound="Plant sound",
                volume=1.0, volume_min=0.0, volume_max=1.0,
                pitch=1.0, attenuation=1.0, cone_angle_inner=360.0,
                cone_angle_outer=360.0, cone_volume_outer=1.0,
                distance_reference=1.0, distance_max=100.0,
                muted=False, filepath="//plant.wav", packed=False,
                channels="STEREO", samplerate=48000, use_mono=False)
    sib = ["Plant speaker"]
    plants = [
        ("clean speaker", {}, "PASS"),
        ("no sound", dict(sound=None), "PASS"),
        ("packed mono", dict(packed=True, channels="MONO",
                             use_mono=True), "PASS"),
        ("field absent mesh", dict(speaker=None,
                                   owner_kind="MESH"),
         "UNRECORDED"),
        ("field absent empty", dict(speaker=None,
                                    owner_kind="EMPTY"),
         "UNRECORDED"),
        ("field absent speaker kind", dict(speaker=None),
         "UNRECORDED"),
        ("duplicate speaker", dict(_sib=["Plant speaker",
                                         "Plant speaker"]),
         "NONFINITE"),
        ("blank speaker", dict(speaker=""), "NONFINITE"),
        ("whitespace speaker", dict(speaker="  "), "NONFINITE"),
        ("padded speaker", dict(speaker=" Plant speaker"),
         "NONFINITE"),
        ("blank sound", dict(sound=""), "NONFINITE"),
        ("list sound", dict(sound=["Plant sound"]), "NONFINITE"),
        ("nan volume", dict(volume=float("nan")), "NONFINITE"),
        ("inf pitch", dict(pitch=float("inf")), "NONFINITE"),
        ("bool volume", dict(volume=True), "NONFINITE"),
        ("string pitch", dict(pitch="1.0"), "NONFINITE"),
        ("nan attenuation", dict(attenuation=float("nan")),
         "NONFINITE"),
        ("none cone inner", dict(cone_angle_inner=None),
         "NONFINITE"),
        ("int muted", dict(muted=0), "NONFINITE"),
        ("int packed", dict(packed=1), "NONFINITE"),
        ("none filepath", dict(filepath=None), "NONFINITE"),
        ("bool samplerate", dict(samplerate=True), "NONFINITE"),
        ("float samplerate", dict(samplerate=48000.0),
         "NONFINITE"),
        ("lowercase channels", dict(channels="stereo"),
         "UNKNOWN-CHANNELS"),
        ("plural channels", dict(channels="STEREOS"),
         "UNKNOWN-CHANNELS"),
        ("joined channels", dict(channels="STEREO_MONO"),
         "UNKNOWN-CHANNELS"),
        ("list channels", dict(channels=["STEREO"]),
         "UNKNOWN-CHANNELS"),
        ("volume above one", dict(volume=1.5), "FAIL-RANGE"),
        ("negative volume_min", dict(volume_min=-0.1),
         "FAIL-RANGE"),
        ("pitch below floor", dict(pitch=0.05), "FAIL-RANGE"),
        ("pitch above ceiling", dict(pitch=11.0), "FAIL-RANGE"),
        ("cone above full", dict(cone_angle_outer=361.0),
         "FAIL-RANGE"),
        ("negative attenuation", dict(attenuation=-1.0),
         "FAIL-RANGE"),
        ("volume min above max", dict(volume_min=0.9,
                                      volume_max=0.1),
         "FAIL-RANGE"),
        ("cone inner above outer", dict(cone_angle_inner=200.0,
                                        cone_angle_outer=100.0),
         "FAIL-RANGE"),
        ("plural owner kind", dict(owner_kind="SPEAKERS"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="speaker"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="SPEAKER_OBJECT"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["SPEAKER"]),
         "UNKNOWN-OWNER"),
        ("absent on unknown kind", dict(speaker=None,
                                        owner_kind="WIDGET"),
         "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", sib))
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} "
              f"verdict {got} want {want} ok {int(ok)}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants)} bad {bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))
    sdna = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/sdna-v3.json")))
    extras = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/extras-v3.json")))
    rows = run("u4", dump, (geom, sdna, extras))
    print(f"u4 geom_sound_datablocks "
          f"{geom['scene']['sound_datablocks']} "
          f"sdna_sound_datablocks "
          f"{sdna['scene']['sound_datablocks']}")
    src = open(os.path.join(
        PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
    print(f"u4 extractor_speaker_reads {src.count('speaker')} "
          f"extractor_sounds_reads {src.count('sounds')}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "speakers.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"], r["verdict"]])
    print(f"speakers_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
