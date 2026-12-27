"""Live census: voice-outages.json shapes vs claimed sets (audio ext, keys, disclosed)."""
import json, os, re, collections
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
raw = json.load(open(os.path.join(OPS, "voice-outages.json")))
items = raw["items"]
print("items:", len(items))
print("container keys:", sorted(raw))
print("item keys:", collections.Counter(tuple(sorted(i)) for i in items))
print("disclosed values:", collections.Counter(repr(i.get("disclosed")) for i in items))
print("time types:", collections.Counter(type(i.get(k)).__name__ for i in items for k in ("start", "end")))
exts = [os.path.splitext(i["catchup"]["path"])[1] for i in items if i.get("catchup")]
print("catchup path extensions:", exts)
claimed = {".mp3", ".m4a", ".wav", ".ogg"}
print("count_outside:", sum(1 for e in exts if e.lower() not in claimed))
print("catchup paths exist:", [os.path.isfile(os.path.expanduser(i["catchup"]["path"])) for i in items if i.get("catchup")])
print("ids:", [i["id"] for i in items])
