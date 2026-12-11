#!/usr/bin/env python3
"""Event-density census for the Section Zero learning loop (topic 2).

Counts, per beat, the attention-demanding visual events the JSON introduces:
  entrances = beat layers with "entrance": true (a new element moving in)
  pulses    = type "pulse" signals whose `at` falls inside the beat window
              (numeric film time, or a cue name resolved via the live root cues)
  new_text  = on-screen text items listed for the beat
  layers    = total layers listed for the beat (scene complexity proxy)
  new_layers= layers whose id was not in the previous beat (first appearance)

Reads the live working tree pipeline/wt only; writes nothing.
Usage: python3 events_census.py
"""
import json, glob, os, sys

BASE = os.path.expanduser("~/workspace/section-zero/polish")
WT = os.path.join(BASE, "pipeline/wt/system/scenes")

root = json.load(open(os.path.join(WT, "section-zero-b001-035.final.json")))
cues = root.get("cues", {})

def resolve_at(at):
    """Return a list of film times for a pulse `at` (number, list, or cue name)."""
    if isinstance(at, (int, float)):
        return [float(at)]
    if isinstance(at, list):
        return [float(x) for x in at if isinstance(x, (int, float))]
    if isinstance(at, str):
        v = cues.get(at)
        return [float(v)] if v is not None else []
    return []

# collect beats from fragments (disjoint stretches), dedupe by id
beats = {}
PULSES = []
for f in sorted(glob.glob(os.path.join(WT, "section-zero", "b*.json"))):
    d = json.load(open(f))
    for b in d.get("beats", []):
        beats.setdefault(b["id"], b)
    # signals per fragment (walk the whole doc: pulses also live inside nodes).
    # A pulse counts as a FILM time only if it falls inside the window of one
    # of the beats named in its `mention`. Later fragments (b082a+) store `at`
    # on a LOCAL clock (e.g. B087 "boat" at 0.235 s) — those are excluded from
    # the timing analysis and counted per-beat from the mention instead.
    import re
    def walk(o):
        if isinstance(o, dict):
            if o.get("type") == "pulse":
                m = re.findall(r"B\d+[a-z]?", o.get("mention", "") or "")
                for t in resolve_at(o.get("at")):
                    PULSES.append((t, m, o.get("mention", "?")[:40]))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
PULSES.sort()

blist = sorted(beats.values(), key=lambda b: b["start"])
# Split resolved pulses into film-clock and local-clock. A time is a FILM
# time only if it falls inside the window of the beat named first in the
# pulse's mention; small local-clock times (b082a+ fragments, e.g. B087
# "boat" at 0.235 s) would otherwise be misread as film times inside B001.
beat_by_id = {b["id"]: b for b in blist}
film_pulses = []   # (time, mention)
local_pulses = []  # (mention beat id, mention)
for t, bids, m in PULSES:
    hit = any(bid in beat_by_id and beat_by_id[bid]["start"] <= t < beat_by_id[bid]["end"]
              for bid in bids)
    if hit:
        film_pulses.append((t, m))
    elif bids and bids[0] in beat_by_id:
        local_pulses.append((bids[0], m))
print(f"beats: {len(blist)}  pulses resolved: {len(PULSES)} "
      f"(film-clock {len(film_pulses)}, local-clock {len(local_pulses)})")

prev_layers = set()
prev_text = set()
rows = []
for b in blist:
    start, end = b["start"], b["end"]
    dur = end - start
    layers = b.get("visual", {}).get("layers", [])
    entr = sum(1 for l in layers if l.get("entrance"))
    ids = {l.get("layer") for l in layers}
    new_layers = len(ids - prev_layers)
    prev_layers |= ids
    text = set(b.get("written", {}).get("on_screen_text", []))
    # "(word map as in B031)"-style placeholders are not new labels
    text = {t for t in text if not t.startswith("(")}
    ntext = len(text - prev_text)
    prev_text = text
    # pulses: film-clock times inside this beat's window, plus local-clock
    # pulses whose mention names this beat.
    npulse = sum(1 for t, _m in film_pulses if start <= t < end)
    npulse += sum(1 for bid, _m in local_pulses if bid == b["id"])
    total = entr + npulse + ntext
    rows.append((b["id"], round(dur, 2), len(layers), new_layers, entr, npulse, ntext, total,
                 round(total / dur, 2) if dur else 0))
    print(f"{b['id']:8s} dur={dur:6.2f} layers={len(layers):3d} newL={new_layers:2d} "
          f"entr={entr} pulse={npulse} text={ntext} events={total:2d} ev/s={total/dur:.2f}")

tot = sum(r[7] for r in rows)
print(f"\nTOTAL events {tot} over {len(rows)} beats")
import statistics
# Measured range: B001-B045 carry beat-level layers/text; B046+ beats are
# node-driven (visual.layers empty), so their events are NOT counted here.
measured = [r for r in rows if r[0] <= "B045"]
evs = [r[7] for r in measured]
eps = [r[8] for r in measured]
print(f"MEASURED RANGE B001-B045: {len(measured)} beats, {sum(evs)} events")
print(f"events/beat: median {statistics.median(evs)} mean {statistics.mean(evs):.2f} max {max(evs)}")
print(f"events/sec:  median {statistics.median(eps):.2f} mean {statistics.mean(eps):.2f} max {max(eps):.2f}")
print("beats with >=5 events:", [r[0] for r in measured if r[7] >= 5])
print("beats with >=6 events:", [r[0] for r in measured if r[7] >= 6])
print("beats with >=1.0 ev/s:", [r[0] for r in measured if r[8] >= 1.0])
print("beats with 0 events:", [r[0] for r in measured if r[7] == 0])

# pulse spacing: attentional-blink test (<0.5 s between consecutive pulses).
# Only film-clock pulses have comparable times; the 55.338 triple is three
# separate signals sharing one onset (see OBS doc).
ft = sorted(film_pulses)
gaps = [(round(ft[i+1][0]-ft[i][0], 3), ft[i][1][:30], ft[i+1][1][:30])
        for i in range(len(ft)-1)] if len(ft) > 1 else []
close = [g for g in gaps if 0 < g[0] < 0.5]
print(f"\npulse gaps (film-clock only): n={len(gaps)} "
      f"median={statistics.median([g[0] for g in gaps]):.3f}s "
      f"min={min(g[0] for g in gaps):.3f}s")
print(f"pulse pairs <0.5 s apart (blink window, excl. exact 0.0): {len(close)}")
for g in close:
    print(f"  {g[0]}s  {g[1]} -> {g[2]}")
print(f"exact-0.0s pairs (shared onset): "
      f"{sum(1 for g in gaps if g[0] == 0)}")
print(f"local-clock pulses (no film time, mention-assigned): {len(local_pulses)}")
for bid, m in local_pulses:
    print(f"  {bid}: {m}")
