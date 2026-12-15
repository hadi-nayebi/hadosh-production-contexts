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


def _aliases():
    # CTXREV-2313: Hadi 23:08 point-number rename (BEAT_IDS.md) — locked
    # transcripts key inserted beats B035a/B052a/B053a, desc jsons key them
    # B035.1/B052.1/B053.1; exact-string matching read 10 false defects on
    # exact descs (orphan pass 0). Every tool resolves old->new (BEAT_IDS.md:8).
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "BEAT_IDS.md")
    m = {}
    if os.path.exists(path):
        for old, new in re.findall(r"^\|\s*(B\d{3}[a-z])\s*\|\s*(B\d{3}\.\d+)\s*\|",
                                   open(path).read(), re.M):
            m[old] = new
    return m


ALIASES = _aliases()


def canon(beat):
    return ALIASES.get(beat, beat)


def sentences(text):
    text = re.sub(r"\[[^\]]*\]", " ", text)
    # UPDF-CTX-U05-DESC-2243: parentheticals in transcript/desc lines are
    # stage directions, never speech (B049a "(no narration: ...)", B052a
    # mid-line "(hold ~3 s: slow reveal ...)", B055 "(picture, proposed:
    # ...)"). Trailing-only stripping parsed the B052a hold as a sentence
    # no panel could cover. Strip anywhere, both sides, iteratively.
    while True:
        stripped = re.sub(r"\([^()]*\)", " ", text)
        if stripped == text:
            break
        text = stripped
    parts = re.split(r"(?<=[.?!])\s+", text.strip())
    return [p for p in (norm(x) for x in parts) if len(p.split()) >= 2]


def load_transcript(unit):
    locked = os.path.join(unit, "TRANSCRIPT_LOCKED.md")
    files = [locked] if os.path.exists(locked) else sorted(glob.glob(os.path.join(unit, "TRANSCRIPT_v*.md")))
    if not files:
        return None, {}
    per_beat = {}
    for line in open(files[-1]):
        # CTXREV-2143: unit-05 TRANSCRIPT_v3 is a markdown table
        # "| B049a NEW | line |" — plain-format regex parsed 0 sentences and
        # the gate exited 0 clean on an unchecked unit. Parse table rows too.
        # CTXREV-0013: unit-06 LOCKED table has a 3rd "change vs script"
        # column; greedy (.+)\|$ swallowed it as speech ("kept verbatim"
        # x8) and B059.1 point id never parsed (panel orphan). Narration =
        # first cell after beat; beat ids may be point numbers.
        m = re.match(r"^(B\d{3}(?:\.\d+[a-z]?|[a-z])?)(?:\s*s\d)?\s{2,}(.+)$", line.strip()) or \
            re.match(r"^\|\s*(B\d{3}(?:\.\d+[a-z]?|[a-z])?)(?:\s+[^|]*)?\|\s*([^|]+?)\s*\|", line.strip())
        if m:
            # CTXREV-2213: trailing EDIT (...)/hinge parentheticals are meta,
            # not speech (unit-04 LOCKED: 5/5 defects were annotations, and
            # "B036 s2" with a space never parsed). Strip them before split.
            text = re.sub(r"\s+EDIT\s*\(.*$", "", m.group(2))
            text = re.sub(r"(\s*\([^()]*\))+$", "", text)
            per_beat.setdefault(canon(m.group(1)), []).extend(sentences(text))
    return files[-1], per_beat


def _panels_of(path):
    data = json.load(open(path))
    # TLDR-0038: unit-06 desc_noema_v1 carries beats[].narration (10 beats,
    # exact locked lines) — panels-only read 0 panels / 22 false defects.
    panels = data if isinstance(data, list) else (data.get("panels") or data.get("beats") or [])
    for pn in panels:  # panels_v*.json carries balloons, desc_noema_v*
        # carries "transcript", canonical desc_v* carries "text" — read all
        # three (UPDF-CTX-U05-DESC-2243: transcript-only desc read as 11
        # empty panels, so all 33 locked sentences reported uncovered).
        if not pn.get("text"):
            pn["text"] = pn.get("transcript") or pn.get("narration") or " ".join(
                pn.get("balloons") or pn.get("balloon_text") or [])
    return panels


def load_descs(unit):
    # CTXREV-2143: unit-04/05 have only desc_noema_v1.json (+ panels_v1.json);
    # globbing desc_v* alone made the gate check NOTHING there. CTXREV-0043:
    # unit-06 has BOTH desc_v1 (canonical) and desc_noema_v1 — canonical-wins
    # made Noema's desc invisible again (L-418 class). Check canonical newest
    # AND newest desc_noema_v* when it is NEWER than canonical (not yet
    # merged); an older desc_noema is superseded input (unit-04 v1 balloons
    # vs desc_v3) and checking it forever invents defects (CTXREV-2143).
    canon_files = sorted(glob.glob(os.path.join(unit, "desc_v*.json")))
    noema_files = sorted(glob.glob(os.path.join(unit, "desc_noema_v*.json")))
    files = [canon_files[-1]] if canon_files else []
    if noema_files and (not canon_files or
                        os.path.getmtime(noema_files[-1]) > os.path.getmtime(canon_files[-1])):
        files.append(noema_files[-1])
    if not files:
        alt = sorted(glob.glob(os.path.join(unit, "panels_v*.json")), key=os.path.getmtime)
        files = alt[-1:] if alt else []
    return [(f, _panels_of(f)) for f in files]


def check(unit):
    tfile, transcript = load_transcript(unit)
    descs = load_descs(unit)
    if not tfile or not descs:
        print(f"transcript_check: missing {'TRANSCRIPT' if not tfile else 'desc'} in {unit}")
        return 1
    defects = []
    if sum(len(v) for v in transcript.values()) == 0:
        defects.append("transcript parsed 0 sentences (format not recognised) — gate checked nothing")
    all_sents = " || ".join(s for v in transcript.values() for s in v)
    for dfile, panels in descs:
        tag = os.path.basename(dfile)
        if panels and not any(norm(p.get("text", "")) for p in panels):
            defects.append(f"{tag}: panels carry no text/transcript/balloons — gate checked nothing")
        panel_text = {}
        for p in panels:
            # CTXREV-1913: merged panel beat "B034/B035" (unit-03 P27) covers
            # sentences of BOTH beats; registering it under the raw string
            # invented 3 dropped-sentence defects on an exact desc.
            for _b in str(p.get("beat", "?")).split("/"):
                panel_text.setdefault(canon(_b.strip()), []).append(p)
        for beat, sents in sorted(transcript.items()):
            covered = " || ".join(norm(p.get("text", "")) for p in panel_text.get(beat, []))
            for s in sents:
                if s not in covered:
                    defects.append(f"{tag} {beat}: transcript sentence has no panel: {s!r}")
        for p in panels:
            if "hinge" in (p.get("note") or ""):
                continue
            for s in sentences(p.get("text", "")):
                if s not in all_sents:
                    defects.append(f"{tag} {p.get('beat')} panel {p.get('panel')}: text not in transcript: {s!r}")
    for d in defects:
        print("DEFECT", d)
    print(f"transcript_check {os.path.basename(unit)}: "
          f"{sum(len(v) for v in transcript.values())} sentences, "
          + ", ".join(f"{len(p)} panels {os.path.basename(f)}" for f, p in descs)
          + f", {len(defects)} defects ({os.path.basename(tfile)})")
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "."))
