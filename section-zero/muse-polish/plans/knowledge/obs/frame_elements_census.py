#!/usr/bin/env python3
"""Elements-per-frame census for the Section Zero learning loop (topic 3).

Counts, per beat, the visual elements the JSON puts in one frame:
  layers   = visual.layers listed for the beat (all visible during the beat;
             the frame's element inventory, incl. persistent set pieces)
  text     = on_screen_text items listed for the beat (labels/chips/plaques)
  elements = layers + text  (a layer carrying text is counted once as a layer
             and once as text, because the label is a separately readable item)
  new      = layers/text first appearing in this beat (from events_census logic)
  distinct = running total of distinct layer ids seen so far (scene inventory)

Reads the live working tree pipeline/wt only; writes nothing.
Usage: python3 frame_elements_census.py
"""
import json, glob, os, statistics

BASE = os.path.expanduser("~/workspace/section-zero/polish")
WT = os.path.join(BASE, "pipeline/wt/system/scenes")

beats = {}
for f in sorted(glob.glob(os.path.join(WT, "section-zero", "b*.json"))):
    d = json.load(open(f))
    for b in d.get("beats", []):
        beats.setdefault(b["id"], b)

blist = sorted(beats.values(), key=lambda b: b["start"])
prev_layers, prev_text = set(), set()
rows = []
for b in blist:
    layers = b.get("visual", {}).get("layers", [])
    ids = {l.get("layer") for l in layers}
    new_layers = len(ids - prev_layers)
    prev_layers |= ids
    text = {t for t in b.get("written", {}).get("on_screen_text", [])
            if not t.startswith("(")}
    ntext = len(text - prev_text)
    prev_text = text
    rows.append((b["id"], round(b["end"] - b["start"], 2), len(layers),
                 len(text), len(layers) + len(text), new_layers, ntext,
                 len(prev_layers)))
    print(f"{b['id']:8s} dur={b['end']-b['start']:6.2f} layers={len(layers):3d} "
          f"text={len(text):2d} elements={len(layers)+len(text):3d} "
          f"newL={new_layers:2d} newT={ntext:2d} distinctLayers={len(prev_layers):3d}")

measured = [r for r in rows if r[0] <= "B045"]
els = [r[4] for r in measured]
lys = [r[2] for r in measured]
txs = [r[3] for r in measured]
print(f"\nMEASURED RANGE {measured[0][0]}-{measured[-1][0]}: {len(measured)} beats")
print(f"elements/frame (layers+text): median {statistics.median(els)} "
      f"mean {statistics.mean(els):.1f} max {max(els)}")
print(f"layers/frame: median {statistics.median(lys)} mean {statistics.mean(lys):.1f} max {max(lys)}")
print(f"text items/frame: median {statistics.median(txs)} mean {statistics.mean(txs):.1f} max {max(txs)}")
print("beats with >=9 elements (over the 4-at-a-glance + 4-in-memory band):",
      [(r[0], r[4]) for r in measured if r[4] >= 9])
print("beats with >=5 text items:",
      [(r[0], r[3]) for r in measured if r[3] >= 5])
print("beats with >=10 layers:",
      [(r[0], r[2]) for r in measured if r[2] >= 10])
print(f"distinct layer ids by {measured[-1][0]}:", measured[-1][7] if measured else None)
print("\nB046+ beats (node-driven, no beat-level layers/text in metadata):")
for r in rows:
    if r[0] > "B045":
        print(f"  {r[0]:8s} layers={r[2]} text={r[3]}")
