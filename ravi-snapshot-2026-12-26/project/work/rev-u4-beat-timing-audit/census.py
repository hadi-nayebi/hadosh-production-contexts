import csv, json, os, re, sys
sys.path.insert(0, "/tmp/rev-beat")
import importlib.util
spec = importlib.util.spec_from_file_location("audit", "/tmp/rev-beat/audit.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
B = f"{PROJ}/work/u4-beat-timing-audit"
beats = list(csv.DictReader(open(f"{B}/beats.csv")))
events = list(csv.DictReader(open(f"{B}/events.csv")))
named = list(csv.DictReader(open(f"{B}/named.csv")))
from collections import Counter
print("beats rows", len(beats), Counter(r["verdict"] for r in beats),
      "allotted sum", sum(int(r["allotted"]) for r in beats),
      "speech sum", round(sum(float(r["speech_f"]) for r in beats),2),
      "pause sum", round(sum(float(r["pause_f"]) for r in beats),2),
      "words sum", sum(int(r["words"]) for r in beats),
      "onset_off", min(float(r["onset_off"]) for r in beats), max(float(r["onset_off"]) for r in beats),
      "end_margin", min(float(r["end_margin"]) for r in beats), max(float(r["end_margin"]) for r in beats))
print("events rows", len(events), Counter(r["kind"] for r in events), Counter(r["when"] for r in events),
      "outside", sum(1 for r in events if r["beat"]=="outside"))
print("named rows", len(named), Counter(r["verdict"] for r in named))
for r in named: print(" named", r["object"], r["beat"], r["word"], "first", r["first"], "settle", r["settle"], "onset", r["word_onset"], "end", r["word_end"], r["verdict"])
# live spelling census: beat ids in takes/cues/words vs claimed set
meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
takes = [t["id"] for t in meta["takes"]]
print("takes ids", takes, "== EXPECTED", takes == A.EXPECTED)
cues = list(csv.DictReader(open(f"{PROJ}/unit4-ravi-v2/work/project/Guide/Cues.csv", encoding="utf-8-sig")))
words = list(csv.DictReader(open(f"{PROJ}/unit4-ravi-v2/work/project/Guide/Words.csv", encoding="utf-8-sig")))
u4cues = [r["Cue"] for r in cues if r["Unit"]=="4"]
u4words = [r["Cue"] for r in words if r["Unit"]=="4"]
outside = [c for c in set(u4cues+u4words+takes) if not A.BEAT_RE.match(c)]
print("u4 cue rows", len(u4cues), "u4 word cues distinct", len(set(u4words)), "beat ids outside claimed set count_outside", len(outside), outside)
print("dup rows", [(r["Unit"],r["Cue"]) for r in cues if r["Unit"]=="3" and r["Cue"] in ("B036","B035.1")])
# named word position: is next word same cue?
w4 = [r for r in words if r["Unit"]=="4"]
for obj, beat, word in A.NAMED:
    i = [k for k,r in enumerate(w4) if r["Cue"]==beat and r["Word"].lower().strip(".,?")==word][0]
    nxt = w4[i+1] if i+1 < len(w4) else None
    print("wordpos", beat, word, "next", (nxt["Cue"], nxt["Word"]) if nxt else None)
# drawn at first/last frame (no entrance/exit event by construction)
m, mw, basis, drawn = A.load_dump()
print("dump keys", len(m["keys"]), "drawn f1", int(drawn[0].sum()), "drawn last", int(drawn[-1].sum()),
      "entrances+drawn-f1 vs distinct drawn-ever", int(drawn.any(axis=0).sum()))
# reviewer plants builder did not contain
def plant(label, fn):
    try: print("plant", label, fn())
    except Exception as e: print("plant", label, "RAISES", type(e).__name__, e)
plant("judge_beat string onset", lambda: A.judge_beat(83, "2.3", 30.0, 8))
plant("judge_named string settle", lambda: A.judge_named(700, "712", 708, 717))
plant("judge_named settle==word_end", lambda: A.judge_named(700, 717, 708, 717))
plant("judge_named settle==word_onset", lambda: A.judge_named(700, 708, 708, 717))
plant("judge_beat onset 0 margin 0", lambda: A.judge_beat(83, 0.0, 0.0, 8))
plant("judge_beat words 0.5", lambda: A.judge_beat(83, 2.0, 30.0, 0.5))
plant("classify B36", lambda: A.classify("B36"))
plant("classify B049", lambda: A.classify("B049"))
plant("classify entrances", lambda: A.classify("entrances"))
plant("classify cut", lambda: A.classify("cut"))
plant("classify Entrance capital", lambda: A.classify("Entrance"))
plant("classify B040.1", lambda: A.classify("B040.1"))
