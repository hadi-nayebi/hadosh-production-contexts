#!/usr/bin/env python3
"""transcript_check.py <unit-dir> — transcript-first gate (Hadi 2026-12-12 18:52).

A unit consolidates transcript first, then the visual layer. This check refuses
a desc whose panels do not cover the consolidated transcript exactly:
  - every sentence in TRANSCRIPT_v*.md (lines "B0NN  <text>") appears in a
    panel text of the same beat in desc_v*.json;
  - every panel text appears in the transcript (hinge panels, note contains
    "hinge", are exempt: they carry the neighbouring unit's line).
Exit 1 listing each uncovered sentence / orphan panel; exit 0 when exact.
Newest TRANSCRIPT_v*/desc_v* in the unit dir win. CTXREV-1914.
"""
import glob
import json
import os
import re
import sys


def norm(s):
    s = re.sub(r"\[[^\]]*\]", " ", s)          # annotations
    s = s.replace("’", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[^a-z0-9' ]", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def sentences(text):
    text = re.sub(r"\[[^\]]*\]", " ", text)
    parts = re.split(r"(?<=[.?!])\s+", text.strip())
    return [p for p in (norm(x) for x in parts) if len(p.split()) >= 2]


def load_transcript(unit):
    locked = os.path.join(unit, "TRANSCRIPT_LOCKED.md")
    files = [locked] if os.path.exists(locked) else sorted(glob.glob(os.path.join(unit, "TRANSCRIPT_v*.md")))
    if not files:
        return None, {}
    per_beat = {}
    for line in open(files[-1]):
        m = re.match(r"^(B\d{3}[a-z]?)(?:s\d)?\s{2,}(.+)$", line.strip())
        if m:
            per_beat.setdefault(m.group(1), []).extend(sentences(m.group(2)))
    return files[-1], per_beat


def load_desc(unit):
    files = sorted(glob.glob(os.path.join(unit, "desc_v*.json")))
    if not files:
        return None, []
    return files[-1], json.load(open(files[-1])).get("panels", [])


def check(unit):
    tfile, transcript = load_transcript(unit)
    dfile, panels = load_desc(unit)
    if not tfile or not dfile:
        print(f"transcript_check: missing {'TRANSCRIPT' if not tfile else 'desc'} in {unit}")
        return 1
    defects = []
    panel_text = {}
    for p in panels:
        panel_text.setdefault(p.get("beat", "?"), []).append(p)
    for beat, sents in sorted(transcript.items()):
        covered = " || ".join(norm(p.get("text", "")) for p in panel_text.get(beat, []))
        for s in sents:
            if s not in covered:
                defects.append(f"{beat}: transcript sentence has no panel: {s!r}")
    all_sents = " || ".join(s for v in transcript.values() for s in v)
    for p in panels:
        if "hinge" in (p.get("note") or ""):
            continue
        for s in sentences(p.get("text", "")):
            if s not in all_sents:
                defects.append(f"{p.get('beat')} panel {p.get('panel')}: text not in transcript: {s!r}")
    for d in defects:
        print("DEFECT", d)
    print(f"transcript_check {os.path.basename(unit)}: "
          f"{sum(len(v) for v in transcript.values())} sentences, {len(panels)} panels, "
          f"{len(defects)} defects ({os.path.basename(tfile)} vs {os.path.basename(dfile)})")
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "."))
