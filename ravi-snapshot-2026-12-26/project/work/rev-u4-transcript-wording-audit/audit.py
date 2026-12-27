#!/usr/bin/env python3
"""U4-TRANSCRIPT-WORDING-AUDIT: read-only prep the first Unit 4 build consumes.

Every Unit 4 beat line checked three ways plus the spoken bed:
1. locked transcript text (Guide/Transcript.md section 4, locked Dec 13;
   byte-identical to the Cut 16 guide copy, md5 checked in run log),
2. the beat table the retime consumed (Guide/Cues.csv Words column +
   unit4-inventory.csv 'Words spoken' fragments, 53 rows),
3. the forced-alignment word list (Guide/Words.csv, grouped by cue),
4. words actually spoken: each aligned word, retime-mapped into the
   u4-v2 voice bed, must sit on speech energy, and no speech segment
   may sit outside every word window (added/dropped spoken word shape).
Word identity in the audio is NOT re-derived: no ASR package/model is
available on this machine (faster-whisper absent, cached model
incomplete); that limit is named in the README and carried as a GEN
decision. Numbers and names are judged across the three text sources
and for speech presence; vocabulary first-appearance is censused
against Units 1-3 transcript text.
Reference: locked Unit 3 beats through the same classify+judge.
Known-bad plants go through classify()+judge() together.
"""
import csv, hashlib, json, os, re, sys, wave
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
GUIDE = "unit4-ravi-v2/work/project/Guide"
EXPECTED = [f"B{36+i:03d}" for i in range(13)]  # B036..B048
NUMWORDS = {"one", "two", "three", "four", "third", "fourth", "first",
            "second", "single", "pair"}
TERMS = ["z axis", "axis", "galleon", "houseboat", "speedboat", "cutter",
         "vessel", "perpendicular", "purpose", "tray", "grid", "map",
         "direction", "number", "speed", "size", "history", "arrow",
         "computer", "room", "home", "coast", "patrols", "picture",
         "pattern", "photograph"]

def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("'", "")).split()

def classify(beat_id, unit):
    """Role of a beat row. Exact B### in the judged unit only; every
    other spelling/shape is named near-miss, never silently judged."""
    if not isinstance(beat_id, str) or not re.fullmatch(r"B\d{3}", beat_id):
        return "near-miss"
    if unit != 4:
        return "near-miss"  # e.g. the Unit 3-end duplicate B036
    return "beat"

def judge(beat, transcript, cues, words, energies):
    """beat: id; texts: word lists; energies: per-word max RMS or None.
    Returns verdict string. Nonfinite/missing shapes refuse by name."""
    if transcript is None or cues is None or words is None:
        return "MISSING-SOURCE"
    if any(not isinstance(w, str) or not w for w in transcript + cues + words):
        return "NONFINITE"
    if energies is not None and any(
            e is None or not np.isfinite(e) for e in energies):
        return "NONFINITE"
    if transcript != cues:
        return "TEXT-MISMATCH"
    if transcript != words:
        return "WORDS-MISMATCH"
    if energies is not None and any(e < 0.02 for e in energies):
        return "NO-SPEECH"
    return "PASS"

def judge_set(rows):
    """rows: list of dicts id/unit/transcript/cues/words/energies.
    Completeness: judged ids must be exactly EXPECTED, else the
    extra/missing member is named, never dropped."""
    out, judged = {}, []
    for r in rows:
        role = classify(r["id"], r["unit"])
        if role != "beat":
            out[f"{r['unit']}:{r['id']}"] = "NEAR-MISS-NAMED"
            continue
        judged.append(r["id"])
        out[r["id"]] = judge(r["id"], r["transcript"], r["cues"],
                             r["words"], r["energies"])
    extra = sorted(set(judged) - set(EXPECTED))
    missing = sorted(set(EXPECTED) - set(judged))
    dup = sorted(i for i, c in Counter(judged).items() if c > 1)
    return out, extra, missing, dup

def load_mono(path):
    w = wave.open(path)
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8)
             | (a[:, 2].astype(np.int32) << 16))
        v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / (1 << 23)
    elif sw == 2:
        v = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    else:
        raise ValueError(f"{path}: sampwidth {sw} not handled")
    if ch > 1:
        v = v.reshape(-1, ch).mean(axis=1)
    return sr, v

def parse_transcript(path):
    """Returns {(section, beat_id): text} and section order."""
    beats, section = {}, None
    lines = open(os.path.join(PROJ, path)).read().splitlines()
    for i, ln in enumerate(lines):
        m = re.match(r"## (\d+) ·", ln)
        if m:
            section = int(m.group(1)); continue
        m = re.match(r"\*\*[\d:.]+ · (B[\d.]+)\*\*", ln)
        if m and section is not None:
            text = lines[i + 1].strip() if i + 1 < len(lines) else ""
            beats[(section, m.group(1))] = text
    return beats

def rows_for(unit, transcript, cues, words_by_cue, energies_by_cue):
    rows = []
    for bid in sorted(cues):
        rows.append(dict(id=bid, unit=unit,
                         transcript=norm(transcript.get(bid, "")) or None,
                         cues=norm(cues[bid]),
                         words=norm(" ".join(words_by_cue.get(bid, []))) or None,
                         energies=energies_by_cue.get(bid) if energies_by_cue else None))
    return rows

def known_bad():
    base_text = "We need a third number, pointing straight up from the tray."
    def row(bid="B036", unit=4, t=base_text, c=base_text, w=base_text, e=None):
        return dict(id=bid, unit=unit, transcript=norm(t), cues=norm(c),
                    words=norm(w), energies=e if e is not None else [0.1] * len(norm(t)))
    full = [row(bid=b) for b in EXPECTED]
    plants = []
    def plant(name, rows, key, want):
        out, extra, missing, dup = judge_set(rows)
        got = out.get(key)
        ok = got == want
        plants.append(ok)
        print(f"plant {name}: {key}={got} want {want} {'OK' if ok else 'FAIL'}"
              f" extra={extra} missing={missing} dup={dup}")
    plant("control-pass", full, "B036", "PASS")
    r = [dict(x) for x in full]; r[0] = row(c="We need a third number, pointing straight up from tray.")
    plant("dropped-word-cues", r, "B036", "TEXT-MISMATCH")
    r = [dict(x) for x in full]; r[0] = row(w="We need a fourth number, pointing straight up from the tray.")
    plant("wrong-number-words", r, "B036", "WORDS-MISMATCH")
    r = [dict(x) for x in full]; r[0] = row(w=base_text + " now")
    plant("added-word-words", r, "B036", "WORDS-MISMATCH")
    r = [dict(x) for x in full]; e = [0.1] * 11; e[3] = 0.0; r[0] = row(e=e)
    plant("silent-number-word", r, "B036", "NO-SPEECH")
    r = [dict(x) for x in full]; e = [0.1] * 11; e[0] = float("nan"); r[0] = row(e=e)
    plant("nan-energy", r, "B036", "NONFINITE")
    r = [dict(x) for x in full]; r[0] = row(t="")
    r[0]["transcript"] = None
    plant("missing-transcript", r, "B036", "MISSING-SOURCE")
    plant("duplicate-b036-unit3", full + [row(unit=3, t="You guessed it again.",
          c="You guessed it again.", w="You guessed it again.")],
          "3:B036", "NEAR-MISS-NAMED")
    plant("fractional-beat", full + [row(bid="B035.1")], "4:B035.1", "NEAR-MISS-NAMED")
    plant("lowercase-beat", full + [row(bid="b036")], "4:b036", "NEAR-MISS-NAMED")
    plant("synonym-beat", full + [row(bid="Beat36")], "4:Beat36", "NEAR-MISS-NAMED")
    out, extra, missing, dup = judge_set(full + [row(bid="B049")])
    ok = extra == ["B049"]; plants.append(ok)
    print(f"plant extra-beat: extra={extra} want ['B049'] {'OK' if ok else 'FAIL'}")
    out, extra, missing, dup = judge_set(full[:-1])
    ok = missing == ["B048"]; plants.append(ok)
    print(f"plant missing-beat: missing={missing} want ['B048'] {'OK' if ok else 'FAIL'}")
    out, extra, missing, dup = judge_set(full + [row(bid="B036")])
    ok = dup == ["B036"]; plants.append(ok)
    print(f"plant duplicate-judged: dup={dup} want ['B036'] {'OK' if ok else 'FAIL'}")
    print("KNOWN-BAD", "PASS" if all(plants) else "FAIL", f"plants {len(plants)}")
    return all(plants)

def main():
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    # --- sources
    tpath = f"{GUIDE}/Transcript.md"
    md5 = hashlib.md5(open(os.path.join(PROJ, tpath), "rb").read()).hexdigest()
    md5_cut16 = hashlib.md5(open(os.path.join(PROJ, "work/cut16/Guide/Transcript.md"), "rb").read()).hexdigest()
    print(f"transcript md5 {md5} cut16-guide md5 {md5_cut16} identical {md5 == md5_cut16}")
    transcript = parse_transcript(tpath)
    print(f"transcript beats parsed {len(transcript)} sections "
          f"{sorted(set(s for s, _ in transcript))}")
    cues_rows = list(csv.DictReader(open(os.path.join(PROJ, GUIDE, "Cues.csv"), encoding="utf-8-sig")))
    words_rows = list(csv.DictReader(open(os.path.join(PROJ, GUIDE, "Words.csv"), encoding="utf-8-sig")))
    print(f"cues rows {len(cues_rows)} words rows {len(words_rows)}")
    cues = {u: {r["Cue"]: r["Words"] for r in cues_rows if int(r["Unit"]) == u}
            for u in (3, 4)}
    words_by = {u: defaultdict(list) for u in (3, 4)}
    word_frames = []
    for r in words_rows:
        u = int(r["Unit"])
        if u in words_by:
            words_by[u][r["Cue"]].append(r["Word"])
        if u == 4:
            word_frames.append((r["Cue"], r["Word"], int(r["Local frame"])))
    # --- spoken bed energy per aligned word, retime-mapped
    sr, a = load_mono(os.path.join(PROJ, "unit4-ravi-v2/work/audio/u4-v2-voice.wav"))
    edits = [tuple(x) for x in json.load(open(os.path.join(
        PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))["pauses_original_numbering"]]
    def newf(f):
        return f + sum(d for ef, d in edits if ef < f)
    hop = int(sr * 0.01); m = len(a) // hop
    rms = np.sqrt((a[:m * hop].reshape(m, hop) ** 2).mean(1))
    print(f"voice bed sr {sr} dur {len(a)/sr:.2f}s hops {m} speech hops "
          f"{int((rms > 0.02).sum())} threshold 0.02")
    energies = defaultdict(list); onsets = []
    for cue, word, lf in word_frames:
        t = newf(lf) / 30.0; onsets.append(t)
        i0, i1 = int(t * 100), int((t + 0.25) * 100)
        energies[cue].append(float(rms[i0:i1].max(initial=0.0)))
    cover = np.zeros(m, bool)
    for i, t in enumerate(sorted(onsets)):
        end = min(sorted(onsets)[i + 1] if i + 1 < len(onsets) else t + 1.0, t + 1.2)
        cover[int(max(0, t - 0.1) * 100):int(end * 100)] = True
    uncovered = (rms > 0.02) & ~cover
    # uncovered speech segments >= 0.20 s (added spoken word shape)
    segs, i = [], 0
    while i < m:
        if uncovered[i]:
            j = i
            while j < m and uncovered[j]:
                j += 1
            if j - i >= 20:
                segs.append((round(i / 100, 2), round(j / 100, 2)))
            i = j
        else:
            i += 1
    print(f"uncovered speech hops {int(uncovered.sum())} "
          f"uncovered segments>=0.20s {len(segs)} {segs}")
    # --- Unit 4 judged set (+ named near-misses from transcript/cues)
    t4 = {bid: txt for (s, bid), txt in transcript.items() if s == 4}
    rows = rows_for(4, t4, cues[4], words_by[4], energies)
    rows.append(dict(id="B036", unit=3, transcript=norm(transcript.get((3, "B036"), "")),
                     cues=norm(cues[3].get("B036", "")),
                     words=norm(" ".join(words_by[3].get("B036", []))), energies=None))
    rows.append(dict(id="B035.1", unit=3, transcript=norm(transcript.get((3, "B035.1"), "")),
                     cues=norm(cues[3].get("B035.1", "")),
                     words=norm(" ".join(words_by[3].get("B035.1", []))), energies=None))
    out, extra, missing, dup = judge_set(rows)
    verdicts = Counter(out.values())
    print(f"U4 census rows {len(rows)} judged {len(EXPECTED)} "
          f"near-miss named {len(rows) - len(EXPECTED)} extra {extra} "
          f"missing {missing} dup {dup}")
    print(f"U4 verdicts {dict(sorted(verdicts.items()))}")
    for bid in EXPECTED:
        print(f"  {bid} {out[bid]} words {len(norm(t4[bid]))} "
              f"min-energy {min(energies[bid]):.3f}")
    print(f"  near-miss 3:B036 {out['3:B036']} text {transcript.get((3,'B036'))!r}")
    print(f"  near-miss 3:B035.1 {out['3:B035.1']}")
    # --- inventory fragments (beat table the retime consumed)
    inv = list(csv.DictReader(open(os.path.join(PROJ, "unit4-inventory/unit4-inventory.csv"))))
    full_text = " " + " ".join(norm(" ".join(cues[4][b] for b in EXPECTED))) + " "
    frag = [r for r in inv if r["Words spoken"].strip()]
    bad_frag = [r["ID"] for r in frag
                if " " + " ".join(norm(r["Words spoken"])) + " " not in full_text]
    print(f"inventory rows {len(inv)} words-spoken fragments {len(frag)} "
          f"empty named {len(inv) - len(frag)} not-a-transcript-fragment {bad_frag}")
    # --- numbers and terms
    u4_words = norm(" ".join(t4[b] for b in EXPECTED))
    nums = Counter(w for w in u4_words if w in NUMWORDS)
    digits = [w for w in u4_words if any(c.isdigit() for c in w)]
    print(f"U4 number words {dict(sorted(nums.items()))} total {sum(nums.values())} "
          f"digit tokens {digits}")
    first_seen = {}
    for (s, bid), txt in sorted(transcript.items()):
        low = " " + " ".join(norm(txt)) + " "
        for term in TERMS:
            if term not in first_seen and f" {term} " in low:
                first_seen[term] = (s, bid)
    for term in TERMS:
        in_u4 = f" {term} " in (" " + " ".join(u4_words) + " ")
        print(f"  term {term!r} first section/beat {first_seen.get(term)} in-U4 {in_u4}")
    new_terms = [t for t in TERMS if first_seen.get(t, (0,))[0] == 4]
    print(f"terms first appearing in Unit 4: {new_terms}")
    # --- locked Unit 3 reference through same judge (text sources;
    #     energy not judged: u3-gen.wav is the joined mix, named limit)
    t3 = {bid: txt for (s, bid), txt in transcript.items() if s == 3}
    ref_ids = sorted(b for b in cues[3] if re.fullmatch(r"B\d{3}", b) and b != "B036")
    ref = []
    for bid in ref_ids:
        ref.append((bid, judge(bid, norm(t3.get(bid, "")) or None,
                                norm(cues[3][bid]),
                                norm(" ".join(words_by[3].get(bid, []))) or None,
                                None)))
    print(f"U3-REF beats {len(ref)} verdicts {dict(sorted(Counter(v for _, v in ref).items()))}")
    for bid, v in ref:
        if v != "PASS":
            print(f"  U3-REF {bid} {v}")
    # --- beats.csv
    with open(os.path.join(OUT, "beats.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["beat", "verdict", "words", "min_word_energy", "text"])
        for bid in EXPECTED:
            wr.writerow([bid, out[bid], len(norm(t4[bid])),
                         f"{min(energies[bid]):.4f}", t4[bid]])
    print(f"beats.csv rows {len(EXPECTED)}")

if __name__ == "__main__":
    main()
