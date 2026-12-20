#!/usr/bin/env python3
"""Section Zero dashboard census (Hadi 2026-12-19 14:03: deliverables board + workers board).

Input : JSON list of running agents [{agent_id, parent_id, created, last_activity, status, prompt_head}]
        (from the db queries in README.md), via --agents FILE or stdin.
Reads : line STATUS files, unit PDF STATUS/score files, verdicts.jsonl, locked transcript,
        Noema notes from the freshest local sz-jobs ref (never fetches; a fetch is the run's job).
Writes: census/census-<YYYYMMDD-HHMM>.json and appends census/history.jsonl.
Never invents numbers: anything missing/stale is recorded as {"state": "unknown"|"stale", "age_min": ..}.
"""
import argparse, glob, json, os, re, subprocess, sys, time
from datetime import datetime, timezone, timedelta

HOME = os.path.expanduser("~")
GOAL = f"{HOME}/workspace/goals/section-zero-polish-through-language-space"
HF = f"{GOAL}/hidden_files"
D = f"{HF}/dashboard"
PDFS = f"{HOME}/workspace/your_files/section-zero-pdfs-ravi"
PLANS = f"{HOME}/workspace/section-zero/polish/plans"
REPO = f"{HOME}/workspace/section-zero/repo"
MAIN_AGENT = "8b453bfa-0d92-41e4-b99d-d16f7f710d59"
STALE_MIN = 60
STALL_MIN = 20
EST = timezone(timedelta(hours=-5))

TYPES = ["PDF builder", "PDF reviewer", "Asset builder", "Asset reviewer",
         "JSON beat builder", "Scene/unit builder", "Build reviewer", "Coordinator",
         "Live publisher", "A/B worker", "Unit fixer", "Machinery", "Other"]
# which line a type belongs to (for "type at zero while its line has work")
TYPE_LINE = {"PDF builder": "pdf", "PDF reviewer": "pdf", "Asset builder": "assets",
             "Asset reviewer": "assets", "JSON beat builder": "json", "Scene/unit builder": "json",
             "Build reviewer": "json", "Live publisher": "live", "A/B worker": "live"}
# default layer per type (TYPE:/DELIVERABLE: header + keyword fallbacks)
TYPE_LAYER = {"PDF builder": "pdf", "PDF reviewer": "pdf", "Asset builder": "assets",
              "Asset reviewer": "assets", "JSON beat builder": "json",
              "Scene/unit builder": "json", "Build reviewer": "review",
              "Coordinator": "json", "Live publisher": "live", "A/B worker": "live",
              "Unit fixer": "json", "Machinery": "other", "Other": "other"}


def now_ts():
    return int(time.time())


def age_min(path, now):
    try:
        return round((now - os.path.getmtime(path)) / 60, 1)
    except OSError:
        return None


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None


def units_from(text):
    """Unit numbers named in text: 'Unit 9', 'Units 1–4', 'U6', 'U9–U14', 'U9-U14'."""
    out = []
    for a, b in re.findall(r"\bUnits?\s+(\d{1,2})\s*(?:[–\-]|to)\s*(\d{1,2})\b", text):
        out += list(range(int(a), int(b) + 1))
    for a, b in re.findall(r"\bU(\d{1,2})\s*[–\-]\s*U?(\d{1,2})\b", text):
        out += list(range(int(a), int(b) + 1))
    out += [int(x) for x in re.findall(r"\bUnit\s+(\d{1,2})\b", text)]
    out += [int(x) for x in re.findall(r"\bU(\d{1,2})\b", text)]
    seen = []
    for u in out:
        if 1 <= u <= 14 and u not in seen:
            seen.append(u)
    return seen


# beat number -> unit (from BUILD_PLAN.md per-unit table; split beats belong to the earlier unit)
BEAT_UNIT = [(1, 9, 1), (10, 21, 2), (22, 36, 3), (37, 48, 4), (49, 56, 5), (57, 65, 6), (66, 82, 7)]


def unit_of_beat(n):
    for a, b, u in BEAT_UNIT:
        if a <= n <= b:
            return u
    return None


def units_from_beats(text):
    us = []
    for m in re.findall(r"\b[Bb]0?(\d{2,3})", text):
        u = unit_of_beat(int(m))
        if u and u not in us:
            us.append(u)
    for u in units_from(text):
        if u not in us:
            us.append(u)
    return us


_HEADER_TYPES = {
    "pdf builder": "PDF builder", "pdf reviewer": "PDF reviewer",
    "pdf scorer": "PDF reviewer", "asset builder": "Asset builder",
    "asset reviewer": "Asset reviewer", "json beat builder": "JSON beat builder",
    "beat builder": "JSON beat builder", "scene/unit builder": "Scene/unit builder",
    "scene builder": "Scene/unit builder", "unit builder": "Scene/unit builder",
    "build reviewer": "Build reviewer", "reviewer": "Build reviewer",
    "coordinator": "Coordinator", "live publisher": "Live publisher",
    "live publish": "Live publisher", "a/b worker": "A/B worker",
    "ab worker": "A/B worker", "machinery": "Machinery", "other": "Other",
    "unit fixer": "Unit fixer", "beat builder + auditor": "Unit fixer",
    "auditor (fix after)": "Unit fixer",
}


def header_parse(p):
    """TYPE: <type> · DELIVERABLE: U<n>/<layer> header (main's brief line) wins
    over every keyword guess. Returns (type|None, units, layer|None, label)."""
    head = (p or "")[:240]
    mt = re.search(r"(?i)\bTYPE:\s*([^·;\n]+)", head)
    md = re.search(r"(?i)\bDELIVERABLE:\s*([^·;\n]+)", head)
    if not mt and not md:
        return None, [], None, ""
    t = _HEADER_TYPES.get(re.sub(r"\s+", " ", mt.group(1).split(". ")[0].strip().rstrip(".").lower())) if mt else None
    units, layer, label = [], None, ""
    if md:
        seg = md.group(1).split(". ")[0].strip().rstrip(".")
        units = units_from(seg)
        low = seg.lower()
        for word, lay in (("pdf", "pdf"), ("asset", "assets"), ("json", "json"),
                          ("beat", "json"), ("review", "review"), ("live", "live"),
                          ("a/b", "live"), ("coordinator", "json"), ("machinery", "other")):
            if word in low:
                layer = lay
                break
        label = seg[:40]
    return t, units, layer, label


def classify(a, video_workers, review_roles):
    p = a.get("prompt_head", "")
    # follow-up prompts often open with the sender's address ("Coordinator: ...",
    # "Coordinator, B021 addition ..."): that names the sender, not this worker's role.
    q = re.sub(r"^\s*(?:Coordinator|Main|Ravi)\s*[:,]\s*", "", p)
    ht, hunits, hlayer, hlabel = header_parse(p)
    if re.search(r"(?i)\bLANE:\s*unit-fix\b", p[:240]):
        # U3/U4/U5 unit-fix workers (Hadi 04:10 over-animation): own category,
        # not Other and not plain JSON beats (audit + fix of a whole unit)
        units = sorted(set(hunits or units_from(q)))
        return {"type": "Unit fixer", "layer": hlayer or "json", "units": units,
                "unit": units[0] if len(units) == 1 else None,
                "label": hlabel or "unit fix"}
    if ht:
        units = sorted(set(hunits or units_from(q)))
        return {"type": ht, "layer": hlayer or TYPE_LAYER[ht], "units": units,
                "unit": units[0] if len(units) == 1 else None,
                "label": hlabel or ht.lower()}
    t, units, layer, label = "Other", [], "other", ""
    if re.search(r"COORDINATOR|Noema's review protocol", q) or \
            re.search(r"(?i)\byou are (?:the )?.{0,40}\bcoordinator\b|\bcoordinator worker\b", q):
        t = "Coordinator"
        if "STRUCTURE" in q or "PDF line" in q:
            layer, label = "pdf", "PDF structure line"
        elif "ASSET" in q:
            layer, label = "assets", "asset line"
        elif "REVIEW COORDINATOR" in q:
            layer, label = "review", "Ravi review line"
            units = list(range(1, 15))
        else:
            layer, label = "json", "video build line"
        units = units or units_from(q)
        if label == "video build line" and not units:
            units = list(range(1, 8))
    elif re.search(r"(?i)\bCP1 check\b|\basset (?:re-?review|review|audit|check)\b|"
                   r"\b(?:independent|non-maker)\b.{0,60}\b(?:re-?review|review|check|audit)\b"
                   r".{0,140}\b(?:assets?|film variants|review_queue|CP1)\b|"
                   r"\bre-?review\b[^.]{0,80}\b(?:film variants|review_queue)\b", q) and \
            not re.search(r"(?i)\basset builder\b", q):
        # 01:35 census: CP1 check + runabout re-review counted as asset BUILDERS
        # (ASSET_NEEDS path / review_queue path matched the builder branches)
        t, layer, label = "Asset reviewer", "assets", "asset review"
        units = units_from(q)
    elif re.search(r"(?i)\b(?:independent )?(?:non-maker )?reviewer\b[^.]{0,80}"
                   r"\b(?:merged (?:live )?player|live player|player\.js|in-film a/b|in-video a/b)\b|"
                   r"\breview\b[^.]{0,60}\bmerged (?:live )?player\b", q):
        # 01:35 census: merged-player + A/B reviewer fell to Other
        t, layer, label = "Build reviewer", "review", "live player/A/B review"
        units = units_from(q)
    elif re.search(r"(?i)\basset render\b|\bblender asset\b|\basset-kind pilot\b|"
                   r"\bregister\b[^.]{0,80}\bas (?:the )?asset\b|"
                   r"\brender\b[^.]{0,60}\b(?:asset|runabout|variants?)\b", q) and \
            not re.search(r"(?i)\b(?:reviewer|re-?review)\b", q):
        # 01:35 census: U3 runabout asset render + U7 asset-kind pilot fell to
        # Other / JSON beats ("camera path" later in the pilot brief)
        t, layer, label = "Asset builder", "assets", "asset render"
        units = units_from(q)
    elif re.search(r"(?i)\bness[- ](ride|arrow)\b", q) and \
            re.search(r"(?i)\bsketch|round \d|direction|depth|origin\b", q):
        # U9 ness-ride sketch follow-ups name no unit/sketch word in the head
        t, layer, label = "PDF builder", "pdf", "ness sketch"
        m = re.search(r"\bU(\d+)U(\d+)\b", q)
        units = [int(m.group(1)), int(m.group(2))] if m else (units_from(q) or [9])
    elif re.search(r"(?i)\ba/b\b[^.]{0,60}\b(?:worker|builder|region|circles|variant|packet)\b|"
                   r"\b(?:in-video|in-film) a/b\b|\bAB-U\d|"
                   r"\bsecond region ready for your player\b", q) and \
            not re.search(r"(?i)\breviewer\b", q):
        t, layer, label = "A/B worker", "live", "A/B"
        units = units_from(q) or units_from_beats(q)
    elif re.search(r"(?i)\bU(\d+) passed beats/scenes get published|publish(?:ed|ing)? (?:to )?(?:the )?live page|"
                   r"\blive publish\b|\bpublish U\d+\b|\bmerged (?:live )?player\b|"
                   r"\bplayer\.js merge\b|\bown the single player\b|"
                   r"\bpublishing Units? \d[^.]{0,40}\blive\b|\blive player (?:builder|build|merge)\b", q):
        # live-publish / merged-player work is its own type (01:35 census: the
        # player merge fell to machinery:spec-gap because the follow-up named it);
        # plain shape "New job: publish to live page" (2026-12-19 18:05 census)
        m = re.search(r"\bU(\d+)\b", q)
        t, layer, label = "Live publisher", "live", "live publish"
        units = [int(m.group(1))] if m else units_from(q)
    elif re.search(r"(?i)\bbeat re-review\b|\bbeat review\b|oldest unreviewed\b.{0,80}\bbeat\b|"
                   r"\bpass U\d+(?: and U\d+)? beats\b", q):
        # 18:37 census: five beat re-review batches + oldest-unreviewed + pass-beats
        # fell to Other ("non-maker" alone must not make them PDF reviewers)
        t, layer, label = "Build reviewer", "review", "beats"
        units = units_from(q) or units_from_beats(q)
    elif re.search(r"(?i)^HADI FEEDBACK\b.{0,40}\bfor the U(\d+) build\b", q):
        t, layer, label = "Coordinator", "json", "build line"
        units = [int(re.search(r"(?i)for the U(\d+) build", q).group(1))]
    elif re.search(r"(?i)^HADI FEEDBACK\b.{0,30}\(U(\d+)-specific\b", q):
        # follow-up to a U8 build sub-worker (panels/beats named, no role word)
        t, layer, label = "JSON beat builder", "json", "build feedback"
        units = [int(re.search(r"(?i)\(U(\d+)-specific", q).group(1))]
    elif re.search(r"(?i)^HADI FEEDBACK\b.{0,60}overrides anything in your brief", q):
        # follow-up to the unit PDF cleanup worker (last-five-panels fix, 18:37)
        t, layer, label = "PDF builder", "pdf", "Hadi feedback"
        units = units_from(q)[:1]
    elif re.search(r"(?i)STOP the trimmed-root build|publish-path correction", q):
        t, layer, label = "Live publisher", "live", "live publish"
        units = units_from(q)
    elif re.search(r"(?i)\bUnit (\d+) lock prep, asset landing\b", q):
        t, layer, label = "Asset builder", "assets", "asset landing"
        units = [int(re.search(r"(?i)Unit (\d+) lock prep", q).group(1))]
    elif re.search(r"(?i)root cause for .*Unit \d+ PDF rejection", q):
        t, layer, label = "PDF reviewer", "pdf", "description check"
        units = units_from(q)
    elif re.search(r"(?i)\bconcept sketches?\b|\bsketches?\b", q) and \
            not re.match(r"(?i)\s*(?:blind|score|scorer|review)\b", q):
        # concept sketches proving the journey before a PDF rebuild (19:04 census:
        # U9->U10 sketch worker fell to Other) = PDF-layer build work
        t, layer, label = "PDF builder", "pdf", "sketches"
        units = units_from(q)
    elif re.search(r"(?i)\b(?:small )?(?:final )?(?:cleanup|polish|rebuild)\b[^.]{0,50}"
                   r"\bUnit (\d+) v(\d+)\b", q) and \
            not re.match(r"(?i)\s*(?:blind|score|scorer|review)\b", q):
        # cleanup-first shape: "Small final cleanup Section Zero Unit 8 v35 from v34"
        # (19:04 census fell to Other; role word precedes the unit)
        m = re.search(r"(?i)\bUnit (\d+) v(\d+)\b", q)
        t, layer = "PDF builder", "pdf"
        units = [int(m.group(1))]
        label = f"U{m.group(1)} v{m.group(2)} cleanup"
    elif re.search(r"(?i)\bUnit (\d+)\b[^.]{0,50}\b(?:full PDF builder|PDF builder|v\d+ builder|"
                   r"v\d+ cleanup|builder|cleanup|polish|rebuild)\b|"
                   r"\bU(\d+) v\d+ (?:cleanup|polish|rebuild|builder|worker|fixes?)\b", q) and \
            not re.match(r"(?i)\s*(?:blind|score|scorer|review)\b", q):
        # explicit unit-PDF builder/cleanup role wins over score mentions later in the
        # brief ("Unit 9 v7 builder. v6 non-maker 91, blind 79" is a builder, and
        # "Unit 11 full PDF builder. U8 passed, U9 v6 running" is U11, not U9)
        m = re.search(r"(?i)\bUnit (\d+)\b[^.]{0,50}\b(?:builder|cleanup|polish|rebuild)\b", q) or \
            re.search(r"\bU(\d+) v\d+\b", q)
        t, layer = "PDF builder", "pdf"
        units = [int(m.group(1))] if m else units_from(q)[:1]
        mv = re.search(rf"(?i)\b(?:Unit {units[0]}|U{units[0]})\b[^.]*?\bv(\d+)\b", q) if units else None
        label = f"U{units[0]} v{mv.group(1)}" if units and mv else "pdf builder"
    elif re.search(r"(?i)\basset rule\b.{0,60}\b(?:library|manifest)\b|\bapply to the library\b", q):
        # asset-rule follow-up addressed to the asset-library worker
        t, layer, label = "Asset builder", "assets", "asset library"
        units = units_from(q)
    elif re.search(r"(?i)\basset rule\b", q):
        # asset-rule broadcast to a line owner (no library/manifest): the coordinator
        t, layer, label = "Coordinator", "assets", "asset rule"
        m = re.search(r"\(U(\d+):", q)
        units = [int(m.group(1))] if m else units_from(q)
    elif re.search(r"(?i)\basset builder\b", q):
        # plain shape "Section Zero asset builder for the U3/U4 review fails"
        t, layer, label = "Asset builder", "assets", "assets"
        m = re.search(r"\bU(\d+)\s*/\s*U(\d+)\b", q)
        units = [int(m.group(1)), int(m.group(2))] if m else units_from(q)
    elif re.search(r"(?i)\basset (?:reviewer|review|audit)\b", q):
        t, layer, label = "Asset reviewer", "assets", "asset review"
        m = re.search(r"\bU(\d+)\s*/\s*U(\d+)\b", q)
        units = [int(m.group(1)), int(m.group(2))] if m else units_from(q)
    elif re.search(r"\bYou are P(\d+) \(([^)]+)\), VIDEO BUILD line", q):
        # plain video-build sub-workers: "You are P5 (U3 FAIL fixes B031+B035), VIDEO BUILD line"
        m = re.search(r"\bYou are P(\d+) \(([^)]+)\), VIDEO BUILD line", q)
        desc = m.group(2)
        if re.search(r"(?i)\bscene\b", desc):
            t, layer = "Scene/unit builder", "json"
        else:
            t, layer = "JSON beat builder", "json"
        units = units_from_beats(desc)
        label = f"P{m.group(1)} {desc.lower()}"
    elif re.search(r"(?i)your merge must address|scene/unit (?:builder|merge)|scene containers?\b|"
                   r"merge scene_nodes|scene_nodes/\S+ merge|\bscene merge\b", q):
        # addressee of scene/unit review findings = the scene/unit builder merging them
        t, layer, label = "Scene/unit builder", "json", "scene/unit merge"
        units = units_from(q)
    elif re.search(r"(?i)\bR\d+\b.{0,60}\bREVIEWER\b|\b(?:beat|scene|unit) reviewer\b|"
                   r"INDEPENDENT NON-MAKER REVIEWER.{0,80}\bbeats?\b|"
                   r"\breview\b.{0,60}\bbeats?\s+B\d|RV-[BC]\d", q):
        # build review (beats/scenes vs PDF) before PDF review: R4/R5/R6 prompts
        # say "non-maker reviewer ... beats ... vs accepted PDF" and are NOT PDF scorers
        t, layer = "Build reviewer", "review"
        m = re.search(r"\b(R\d+|RV-[BC]\d+)\b", q)
        role = review_roles.get(m.group(1), "") if m else ""
        units = units_from(role) or units_from_beats(q)
        label = ((m.group(1) + " ") if m else "") + ("scene/unit" if re.search(r"(?i)scene/unit", q) else "beats")
    elif re.search(r"(?i)\b(?:build|building|fix|fixes|fixing)\b[^.]{0,40}\bbeats?\s+B\d|"
                   r"\bU\d+ FAIL fixes B\d|\bbeat-locally\b|\bkeyframe times?\b|"
                   r"\bbeat (?:builder|build)\b|\bbuild (?:the )?U\d+ beats?\b|"
                   r"\bscene/unit build\b|\bunit container builder\b", q):
        # plain beat/scene build shapes, incl. timing follow-ups to a beat builder
        # ("Express every keyframe time BEAT-LOCALLY", U8 build, 18:05 census)
        t, layer, label = "JSON beat builder", "json", "beats"
        units = units_from_beats(q)
    elif re.search(r"(?i)voids existing frames|existing frames there|G6 captures?\b", q):
        t, layer, label = "Build reviewer", "review", "frames/captures"
        m = re.search(r"(?i)\bdo (U\d+(?:\s*[-–]\s*U?\d+)?) first\b", q)
        units = units_from(m.group(1)) if m else units_from(q)
    elif re.search(r"STRUCTURE BUILDER", q) or re.search(r"\bU(\d+) v\d+ REBUILD", q) or re.search(r"PDF BUILDER", q):
        t, layer = "PDF builder", "pdf"
        units = units_from(q)[:1]
        label = "structure" if "STRUCTURE" in q else "rebuild"
    elif re.search(r"(?i)\bU(\d+) v(\d+)\b.{0,40}\b(?:worker|builder|polish|cleanup|rebuild|fixes?)\b|"
                   r"\bU(\d+)\b.{0,140}\bin v(\d+)\b.{0,30}\b(?:drop|fixes?|polish|cleanup)\b|"
                   r"\bv(\d+) (?:non-camera )?polish builder\b|"
                   r"\bunit-0?(\d+)/.{0,40}\b(?:builder|worker|polish)\b|"
                   r"\bPDF (?:builder|polish|cleanup)\b", q) and \
            not re.search(r"(?i)\b(?:score|scorer|blind|reviewer|review)\b.{0,30}\b(?:U\d+ v\d+|pdf)\b", q):
        # unit PDF version work: "U9 v6 worker", "U8 v32 non-camera polish builder",
        # follow-up "U8 passes at 80 ... in v32 DROP camera-only fixes"
        t, layer = "PDF builder", "pdf"
        mu = re.search(r"\bU(\d+) v\d+\b", q)  # the versioned unit, not a unit mentioned later
        units = [int(mu.group(1))] if mu else units_from(q)[:1]
        mv = re.search(r"\bv(\d+)\b", q)
        label = f"U{units[0]} v{mv.group(1)}" if units and mv else "pdf version"
    elif re.search(r"STRUCTURE REVIEWER|RV-P\d|scorer|critic|blind", q, re.I) and not re.search(r"ASSET", q) or \
            re.search(r"(?i)\b(?:blind|non-maker|independent)\b.{0,40}\b(?:score|scoring|review)\b.{0,40}"
                      r"\b(?:pdf|unit|U\d+ v\d+)\b|\bscore (?:the )?(?:U\d+|unit|pdf)\b|"
                      r"\bPDF (?:reviewer|review|scorer)\b|\bseam check\b", q):
        t, layer = "PDF reviewer", "pdf"
        m = re.search(r"RV-P\d", q)
        units = units_from(q)
        if m and m.group(0) in review_roles:
            units = units_from(review_roles[m.group(0)]) or units
        label = ((m.group(0) + " ") if m else "") + ("blind" if re.search(r"blind", q, re.I) else "structure check")
    elif re.search(r"ASSET FIXER", q):
        t, layer, units, label = "Asset builder", "assets", units_from(q), "asset fix"
    elif re.search(r"\bworker W(\d+) \(([^)]+)\) in the Section Zero VIDEO BUILD", q):
        m = re.search(r"\bworker W(\d+) \(([^)]+)\)", q)
        t, layer, units = "JSON beat builder", "json", list(range(1, 8))
        label = f"W{m.group(1)} {m.group(2).lower()}"
    elif re.search(r"(?i)\bBEATMAP\b|\bJSON-SCHEMA\b|\bbeat map\b|\bCAMPATH\b|\bcamera path\b", q):
        # U8 build sub-workers: beatmap/schema and camera-path are JSON-layer work,
        # even when the prompt also mentions consistent assets / Blender
        t, layer = "JSON beat builder", "json"
        units = units_from(q)
        label = "campath" if re.search(r"(?i)CAMPATH|camera path", q) else "beatmap/schema"
    elif re.search(r"ASSET BUILDER", q) or re.search(
            r"(?i)\bASSET-INV\b|\basset inventory\b|\basset library\b|\bCP1\b.{0,40}\basset\b|"
            r"\bbuild\b.{0,40}\basset (?:library|sheet)\b", q):
        t, layer, units = "Asset builder", "assets", units_from(q)
        label = "asset inventory" if re.search(r"(?i)ASSET-INV|asset inventory", q) else "assets"
    elif re.search(r"ASSET REVIEWER", q) or re.search(
            r"(?i)\basset (?:reviewer|review|audit)\b|\b(?:review|audit)\b.{0,40}\bassets\b", q):
        t, layer, units, label = "Asset reviewer", "assets", units_from(q), "asset review"
    elif re.search(r"build worker W(\d+)", q):
        w = "W" + re.search(r"build worker W(\d+)", q).group(1)
        desc = video_workers.get(w, "")
        if "SCENE CONTAINER" in q or "scene container" in desc:
            t, layer, label = "Scene/unit builder", "json", "scene containers"
            units = list(range(1, 8))
        else:
            t, layer, label = "JSON beat builder", "json", desc[:40] or w
            units = units_from_beats(desc)
            if not units and "legacy" in desc.lower():
                units = [1, 2, 3, 4]
        label = f"{w} {label}".strip()
    elif re.search(r"Review of your U\d+ structure|SEAM DECISION U\d+", q):
        t, layer, label = "PDF builder", "pdf", "structure v2"
        units = units_from(q)[:1]
    elif re.search(r"ASSET_NEEDS|REGISTRY\.json|out/unit-\d+", q):
        t, layer, label = "Asset builder", "assets", "assets"
        units = units_from(q)
    elif re.search(r"stage_writer|staging enqueue|vb_gate", q):
        t, layer, label = "JSON beat builder", "json", "beat fix"
        units = units_from_beats(q)
    elif re.search(r"(?i)\b(?:beat builder|build (?:the )?beats?\s+B\d|JSON beat)\b", q):
        t, layer, label = "JSON beat builder", "json", "beats"
        units = units_from_beats(q)
    elif re.search(r"(?i)\b(?:survey|census|classifier|dashboard|spec-gap|manifesto|sprint|"
                   r"star_ledger|picker|asks\.py|gate fix|mint(?:ing|-ahead)?|machinery|"
                   r"right-first-time gate|build_gate|live_verify|checkpoint gate|"
                   r"landing-queue|landing worker|land(?:ing)? .{0,30}in git|engine merge|star-ledger|ask-ledger|"
                   r"close (?:section zero )?gap|video\.json|compile path|ts_boards)\b", q):
        # machinery is its own type (01:35 census: spec-gap machinery counted in
        # Other, inflating the classifier-fault count); Other = truly unassigned.
        # Gate, landing
        # and census/dashboard briefs land here ("Close Section Zero gap C050",
        # "landing-queue drain", "right-first-time gate", 18:05 census shapes).
        m = re.search(r"(?i)\b(survey|census|classifier|dashboard|spec-gap|manifesto|sprint|"
                      r"star_ledger|picker|asks\.py|gate fix|mint(?:ing|-ahead)?|machinery|"
                      r"right-first-time gate|build_gate|live_verify|checkpoint gate|"
                      r"landing-queue|landing worker|engine merge|star-ledger|ask-ledger|close (?:section zero )?gap|"
                      r"video\.json|compile path|ts_boards)\b", q)
        kind = m.group(1).lower() if m else "landing"
        if "gate" in kind or kind in ("build_gate", "live_verify"):
            kind = "gate"
        elif kind.startswith("close") or kind in ("video.json", "compile path"):
            kind = "gap"
        elif "landing" in kind:
            kind = "landing"
        t, layer, label = "Machinery", "other", f"machinery: {kind}"
        units = units_from(q)
    elif re.search(r"(?i)\b(?:blender|render(?:ing)?)\b[^.]{0,80}\b(?:asset|unit \d|U\d+)\b|"
                   r"\basset\b[^.]{0,40}\b(?:blender|render)\b", q):
        t, layer, label = "Asset builder", "assets", "asset render"
        units = units_from(q)
    elif re.search(r"(?i)\bpdf\b[^.]{0,40}\b(?:builder|build|cleanup|polish|rebuild|version)\b|"
                   r"\b(?:builder|build|cleanup|polish|rebuild)\b[^.]{0,40}\bpdf\b", q):
        t, layer, label = "PDF builder", "pdf", "pdf builder"
        units = units_from(q)
    elif re.search(r"(?i)\b(?:player|live page)\b[^.]{0,60}\b(?:build|merge|publish|fix)\b|"
                   r"\b(?:build|merge|publish|fix)\b[^.]{0,60}\b(?:player|live page)\b", q):
        t, layer, label = "Live publisher", "live", "live publish"
        units = units_from(q)
    if not units and hunits:
        units = hunits
    if layer == "other" and hlayer:
        layer = hlayer
    units = sorted(set(units))
    return {"type": t, "layer": layer, "units": units,
            "unit": units[0] if len(units) == 1 else None,  # one unit -> counted on that row
            "label": label}

def explicit_assignment(prompt):
    """True when a prompt assigns a role (spawn brief / reassignment), as opposed to a
    follow-up report, rule broadcast or status check addressed to a known worker."""
    return bool(re.match(
        r"(?i)\s*(?:type:\s|you are\b|section zero\b[^.]{0,60}\b(?:builder|reviewer|scorer|worker|coordinator)\b|"
        r"blind\b|score\b|close\b|fix\b|build\b|publish\b|tighten\b|merge\b|render\b|review\b|"
        r"stop\b[^.]{0,80}\bnew job\b|new job\b)", prompt or ""))


def retain(prev, c, prompt):
    """Retention guard: a follow-up prompt must not shrink or replace a known worker's
    role (e.g. "U3/U4 asset review done" sent TO the video coordinator, or a seam-check
    follow-up re-deriving units for a structure reviewer). The previous classification
    stands unless the new prompt explicitly assigns a (different) role."""
    if not prev or prev.get("type") in (None, "Other"):
        return c
    if c["type"] in ("Other", prev["type"]) or not explicit_assignment(prompt):
        return {"type": prev["type"], "layer": prev["layer"], "units": prev.get("units", []),
                "unit": prev.get("unit"), "label": prev.get("label", "")}
    return c


class CensusRefused(ValueError):
    """Malformed agents input: refuse to write a census rather than record a
    false workers=0 (A-1622, 2026-12-20 04:07: a manual summary / parentless
    list produced ravi_total=0 while 15 workers ran, and eta scaled by it)."""


def validate_agents(agents):
    """Agents input must be the raw list [{agent_id, parent_id, prompt_head, ...}].
    A manual summary dict (agents-0401.json) or entries without parent_id
    (agents-0408.json) are refused here, before anything is written."""
    if isinstance(agents, dict):
        raise CensusRefused(
            f"agents input is a dict summary (keys {sorted(agents)[:6]}), not the raw "
            "agent list census.py expects; refusing to write a census")
    if not isinstance(agents, list) or not agents:
        raise CensusRefused(
            f"agents input is {type(agents).__name__} of length "
            f"{len(agents) if hasattr(agents, '__len__') else '?'}; expected a non-empty "
            "JSON list of running agents; refusing to write a census")
    for i, a in enumerate(agents):
        if not isinstance(a, dict) or not a.get("agent_id") or "parent_id" not in a \
                or not isinstance(a.get("prompt_head"), str):
            raise CensusRefused(
                f"agents[{i}] malformed (keys {sorted(a) if isinstance(a, dict) else type(a).__name__}); "
                "each entry needs agent_id, parent_id and prompt_head; "
                "refusing to write a census")
    return agents


def tree_filter(agents, self_id=None):
    """Keep agents descending from the main chat agent; drop scheduled-job trees and self."""
    by_id = {a["agent_id"]: a for a in agents}
    keep = []
    for a in agents:
        if self_id and a["agent_id"] == self_id:
            continue
        if re.search(r"DASHBOARD BUILDER|dashboard run", a.get("prompt_head", "")):
            continue
        cur, ok, hops = a, False, 0
        while cur and hops < 6:
            if cur.get("parent_id") == MAIN_AGENT:
                ok = True
                break
            cur = by_id.get(cur.get("parent_id"))
            hops += 1
        if ok:
            keep.append(a)
    return keep


def freshest_jobs_ref():
    try:
        out = subprocess.run(["git", "-C", REPO, "for-each-ref", "--sort=-committerdate",
                              "--format=%(refname) %(committerdate:unix)"], capture_output=True,
                             text=True, timeout=240).stdout.split("\n")
        for line in out:
            if line.strip() and re.search(r"/(muse/)?sz-jobs$", line.split()[0]):
                ref, ts = line.split()
                return ref, int(ts)
    except Exception:
        pass
    return None, None


def noema_side(now, max_notes=6):
    ref, ts = freshest_jobs_ref()
    res = {"ref": ref, "ref_age_min": round((now - ts) / 60, 1) if ts else None,
           "workers_reported": None, "reviewers_reported": None, "source_note": None, "latest_note": None,
           "state": "unknown"}
    if not ref:
        return res
    res["state"] = "stale" if res["ref_age_min"] > STALE_MIN else "fresh"
    try:
        names = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", ref,
                                "section-zero/jobs/plans/hq/inbox_noema/"], capture_output=True,
                               text=True, timeout=180).stdout.split()
    except Exception:
        return res
    def num(n):
        m = re.search(r"n-(\d+)", n)
        return int(m.group(1)) if m else -1
    names = sorted(names, key=num)[-max_notes:]
    if names:
        res["latest_note"] = os.path.basename(names[-1])
    # one git process for all notes (git show per note timed out under load)
    try:
        inp = "".join(f"{ref}:{n}\n" for n in reversed(names))
        raw = subprocess.run(["git", "-C", REPO, "cat-file", "--batch"], input=inp.encode(),
                             capture_output=True, timeout=240).stdout
    except Exception:
        raw = b""
    texts, i = [], 0
    while i < len(raw):
        nl = raw.find(b"\n", i)
        if nl < 0:
            break
        hdr = raw[i:nl].split()
        if len(hdr) == 3:
            size = int(hdr[2])
            texts.append(raw[nl + 1:nl + 1 + size].decode("utf-8", "replace"))
            i = nl + 1 + size + 1
        else:
            texts.append("")
            i = nl + 1
    if not any(texts):
        res["state"] = "unread"
        return res
    for n, txt in zip(reversed(names), texts):
        w = (re.search(r"(?i)\b(?:ran|runs|running|run)\s+(\d{1,3})\s+workers?\b", txt)
             or re.search(r"(?i)\b(\d{1,3})\s+(?:noema[- ]side\s+)?workers?\s+(?:running|active|in parallel)", txt))
        r = re.search(r"(?i)\b(\d{1,3})\s+(?:review(?:er)?s?|review workers?)\s+(?:running|active|in parallel)", txt)
        if w or r:
            res["workers_reported"] = int(w.group(1)) if w else None
            res["reviewers_reported"] = int(r.group(1)) if r else None
            res["source_note"] = os.path.basename(n)
            break
    return res


def transcript_beats():
    path = f"{PLANS}/shared/TRANSCRIPT_LOCKED_ALL.md"
    beats, u = {}, None
    try:
        for line in open(path):
            m = re.match(r"## Unit (\d+)", line)
            if m:
                u = int(m.group(1))
                beats[u] = 0
            elif u and re.match(r"\s*-\s*\*\*B\d", line):
                beats[u] += 1
    except OSError:
        pass
    return beats


def transcript_beat_units():
    """Beat id -> unit, from TRANSCRIPT_LOCKED_ALL.md unit headings (B079.3 is U8,
    though B079 is U7: beat number alone cannot attribute sub-beats)."""
    path = f"{PLANS}/shared/TRANSCRIPT_LOCKED_ALL.md"
    out, u = {}, None
    try:
        for line in open(path):
            m = re.match(r"## Unit (\d+)", line)
            if m:
                u = int(m.group(1))
            elif u:
                m = re.match(r"\s*-\s*\*\*(B\d+(?:\.\d+)?)", line)
                if m:
                    out[m.group(1)] = u
    except OSError:
        pass
    return out


def _parse_est_ts(s):
    try:
        return int(datetime.strptime(str(s)[:16], "%Y-%m-%d %H:%M")
                   .replace(tzinfo=EST).timestamp())
    except Exception:
        return None


def parse_verdict_md(text, ts):
    """(beat, verdict, ts) from a review_queue VERDICT file heading, e.g.
    '# BEAT-B079.3 — ROUND 2 VERDICT: PASS · 86/100', or None. A verdict file
    is a review result, never unreviewed work (A-1624). Last heading wins:
    appended rounds supersede earlier ones in the same file."""
    ms = list(re.finditer(r"^#\s*BEAT-(B\d+(?:\.\d+)?)\b[^\n]*\bVERDICT:\s*(PASS|FAIL)\b",
                          text or "", re.M))
    return (ms[-1].group(1), ms[-1].group(2), ts) if ms else None


# Verdict headings in plans verdict files. Append-only multi-round files
# (U8-B079.6/U8-B082.4, 2026-12-20) start '# Verdict U8-B079.6 — FAIL' and
# append '## Re-review round 4 after fix round 3 — PASS (2026-12-20 ~06:55
# EST)' + '### Verdict: PASS'; reading only the first heading (and stamping
# it with the file mtime, bumped by the append) made the round-1 FAIL look
# newest and sprints reported beats 35/whole 44.0 instead of 37/44.3.
PLANS_VERDICT_HEAD_RE = re.compile(
    r"^#{1,3}\s+(?:Verdict\b|Re-review\b)[^\n]*?\b(PASS|FAIL)\b[^\n]*$", re.M)


def parse_plans_verdict(text, mtime):
    """(beat, verdict, ts) from a plans verdict file, or None. Beat id from
    the title heading; verdict from the LAST verdict heading; ts from the
    last reviewed_at/reviewed_est line, else the date in that last heading,
    else the file mtime."""
    text = text or ""
    m0 = re.search(r"^# Verdict\s+\S*?(B\d+(?:\.\d+)?)\S*\s+[—-]+\s+(?:PASS|FAIL)",
                   text, re.M)
    heads = list(PLANS_VERDICT_HEAD_RE.finditer(text))
    if not m0 or not heads:
        return None
    last = heads[-1]
    stamps = re.findall(r"reviewed_(?:at|est):\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", text)
    ts = _parse_est_ts(stamps[-1]) if stamps else None
    for h in reversed(heads):  # newest dated verdict heading ('### Verdict: PASS' is undated);
        dm = re.search(r"(\d{4}-\d{2}-\d{2})\s+~?(\d{2}:\d{2})", h.group(0))
        if dm:  # an appended round may carry its date only in the heading
            ts = max(ts or 0, _parse_est_ts(f"{dm.group(1)} {dm.group(2)}") or 0) or None
            break
    return (m0.group(1), last.group(1), ts if ts is not None else int(mtime))


def latest_beat_verdicts():
    """Beat id -> latest verdict (PASS/FAIL) across every verdict store:
    review_line/verdicts/*.json, video_build/review_queue/*.VERDICT*.md and
    plans/context/video_build/verdicts/*.md. Latest by review time wins, so a
    round-2 PASS replaces a round-1 FAIL (B079.3: FAIL 64 -> PASS 86)."""
    ev = []
    for f in glob.glob(f"{HF}/review_line/verdicts/*.json"):
        v = load_json(f) or {}
        if v.get("level") != "beat" or v.get("verdict") not in ("PASS", "FAIL"):
            continue
        m = re.search(r"B\d+(?:\.\d+)?", v.get("job") or "")
        t = _parse_est_ts(v.get("reviewed_est")) or int(os.path.getmtime(f))
        if m:
            ev.append((t, m.group(0), v["verdict"]))
    for f in glob.glob(f"{HF}/video_build/review_queue/*.VERDICT*.md"):
        try:
            got = parse_verdict_md(open(f, errors="ignore").read(),
                                   int(os.path.getmtime(f)))
        except OSError:
            got = None
        if got:
            ev.append((got[2], got[0], got[1]))
    for f in glob.glob(f"{PLANS}/context/video_build/verdicts/*.md"):
        try:
            got = parse_plans_verdict(open(f, errors="ignore").read(),
                                      int(os.path.getmtime(f)))
        except OSError:
            got = None
        if got:
            ev.append((got[2], got[0], got[1]))
    out = {}
    for t, beat, verdict in sorted(ev):
        out[beat] = verdict
    return out


def line_status(path, now):
    d = load_json(path)
    a = age_min(path, now)
    if d is None:
        return {"state": "missing", "age_min": None, "data": None}
    return {"state": "stale" if a is not None and a > STALE_MIN else "fresh", "age_min": a, "data": d}


def assets_cell(a, state, age):
    """Assets layer cell from one unit's STATUS entry.

    A stale STATUS carries its last counted values, labelled stale with age —
    never 0% (2026-12-19 19:34: assets STATUS 74 min old zeroed every unit's
    assets layer and swung whole-video -13.5 with no work lost)."""
    if a is None:
        return {"state": "no status", "pct": 0, "built": None, "needed": None}
    need, ok = a.get("assets_needed"), a.get("reviewed_pass") or 0
    reuse_only = (need == 0 and a.get("assets_needed_partial") is False
                  and str(a.get("assets_needed_label")) == "0")
    reused = a.get("reused", a.get("reuse"))
    if reuse_only:
        # needs table complete with 0 new assets: every panel served by existing assets (Hadi 15:22 reuse rule)
        cell = {"state": "reuse", "needed": 0, "built": 0, "passed": 0, "pct": 100, "reused": reused}
    else:
        cell = {"state": "counted" if need else "needs not counted", "needed": need,
                "built": a.get("built", 0), "passed": ok,
                "pct": round(100 * ok / need) if need else 0, "reused": reused,
                "new": a.get("new_assets", a.get("new", a.get("new_built")))}
    if state != "fresh":
        cell["state"] = state
        cell["age_min"] = age
    return cell


def verdicts():
    out = {}
    try:
        for line in open(f"{HF}/competition/verdicts.jsonl"):
            try:
                v = json.loads(line)
            except Exception:
                continue
            out[v.get("unit")] = v  # last verdict per unit wins
    except OSError:
        pass
    return out


def is_blind_row(r):
    """blind_scores.json also holds capped non-maker description checks (U9 v8 56,
    by='...description-checked worker (NOT blind)'): those never count as blind.
    A genuine blind row for the same version (U9 v8 blind 66) counts, and
    'blind ... (non-maker)' (U8 v34) is blind: description/not-blind excludes,
    blind beats non-maker."""
    txt = f"{r.get('by','')} {r.get('kind','')} {r.get('score_kind','')}".lower()
    if "not blind" in txt or "description" in txt:
        return False
    if "blind" in txt:
        return True
    if "non-maker" in txt:
        return False
    return not txt.strip()  # legacy rows with no scorer kind


def blind_score(u, v):
    d = load_json(f"{D}/blind_scores.json") or {}
    for r in d.get("scores", []):
        if r.get("unit") == u and r.get("version") == v and is_blind_row(r):
            return r.get("score")
    return None


def description_checked(u):
    """Latest capped non-maker description-check row for a unit (labelled, never
    multiplied into PDF %): U9 v8 = 56 while its blind score stays v7 = 76."""
    d = load_json(f"{D}/blind_scores.json") or {}
    best = None
    for i, r in enumerate(d.get("scores", [])):
        if r.get("unit") != u or is_blind_row(r) or not isinstance(r.get("score"), (int, float)):
            continue
        if "description" not in f"{r.get('by','')} {r.get('source','')}".lower():
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})", str(r.get("scored") or ""))
        key = (m.group(1) + " " + m.group(2) if m else "", i)
        if best is None or key >= best[0]:
            best = (key, r)
    return best[1] if best else None


def _ver_num(v):
    if isinstance(v, int):
        return v
    m = re.search(r"v(\d+)", str(v or "")) or re.fullmatch(r"(\d+)", str(v or "").strip())
    return int(m.group(1)) if m else None


def hadi_reject(u):
    """Active Hadi REJECTED verdict from a unit STATUS.json (unit-10/full-v2 has one:
    18:27, under 10). Active until a newer full PDF version exists on disk."""
    nn = f"{u:02d}"
    def newest(full):
        out = None
        for f in glob.glob(f"{PDFS}/unit-{nn}/unit-{nn}-ravi-*.pdf"):
            b = os.path.basename(f)
            if "structure" in f or ("-full-v" in b) != full:
                continue
            n = _ver_num(b)
            if n is not None:
                out = n if out is None else max(out, n)
        return out
    for f in sorted(glob.glob(f"{PDFS}/unit-{nn}/STATUS.json") +
                    glob.glob(f"{PDFS}/unit-{nn}/*/STATUS.json")):
        d = load_json(f) or {}
        hv = d.get("hadi_verdict") or {}
        if "REJECT" not in str(hv.get("verdict", "")).upper():
            continue
        rv = _ver_num(d.get("version")) or _ver_num(os.path.basename(os.path.dirname(f)))
        nw = newest(str(d.get("version") or "").startswith("full"))
        if rv is not None and nw is not None and nw > rv:
            return None  # a newer version supersedes the rejection
        return {"version": d.get("version"), "score": hv.get("score"),
                "at": hv.get("at"), "note": hv.get("note"), "status": f}
    return None


def apply_hadi_reject(cell, rej):
    """Hadi-rejected full PDF counts at the structure floor (20 max), labelled."""
    if not rej:
        return cell
    cell = dict(cell)
    cell.update({"state": "hadi_rejected", "pct": min(cell.get("pct", 20), 20),
                 "hadi_verdict": rej,
                 "label": f"{rej.get('version') or cell.get('version') or ''} · Hadi rejected"
                          + (f" {rej['score']}" if rej.get("score") else "")})
    return cell


def latest_full_blind(u, structure_max_version=0):
    """Latest blind gates-first row for a unit's FULL PDF (U9 v6, U10 "full-v1", ...).
    A row counts as full when its version is named full-* or is a number beyond the
    structure versions; a blind row for a structure version never overrides structure.
    Latest = newest "scored" stamp, then file order (rows are appended as scored)."""
    d = load_json(f"{D}/blind_scores.json") or {}
    best = None
    for i, r in enumerate(d.get("scores", [])):
        if r.get("unit") != u or not isinstance(r.get("score"), (int, float)) or not is_blind_row(r):
            continue
        v = r.get("version")
        if isinstance(v, str) and v.startswith("full"):
            pass
        elif isinstance(v, int) and v > (structure_max_version or 0):
            pass
        else:
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})", str(r.get("scored") or r.get("source") or ""))
        key = (m.group(1) + " " + m.group(2) if m else "", _ver_num(r.get("version")) or 0, i)
        if best is None or key >= best[0]:
            best = (key, r)
    return best[1] if best else None


def score_from_md(path):
    try:
        t = open(path).read()
    except OSError:
        return None
    m = (re.search(r"(?i)overall\W{0,6}\**\s*(\d{2,3})\s*/\s*100", t)
         or re.search(r"(?i)(?:^|\n)#*\s*(?:\d\.\s*)?(?:score|total)\W{0,6}\**\s*(\d{2,3})\s*/\s*100", t)
         or re.search(r"(\d{2,3})\s*/\s*100", t))
    return int(m.group(1)) if m else None


def structure_scores(u):
    """Every structure review-v<N>.md for a unit: version, score, file time (time series source)."""
    out = []
    for f in glob.glob(f"{PDFS}/unit-{u:02d}/structure/review-v*.md"):
        m = re.search(r"review-v(\d+)\.md$", f)
        sc = score_from_md(f)
        if m and sc is not None:
            out.append({"version": int(m.group(1)), "score": sc, "ts": int(os.path.getmtime(f))})
    return sorted(out, key=lambda r: r["version"])


def u8_versions():
    """Every U8 score-v<N>.md: version, non-maker score, file time; plus blind and Hadi marks."""
    out = []
    for f in glob.glob(f"{PDFS}/unit-08/score-v*.md"):
        m = re.search(r"score-v(\d+)\.md$", f)
        if m:
            v = int(m.group(1))
            out.append({"version": v, "score": score_from_md(f), "ts": int(os.path.getmtime(f)),
                        "blind": blind_score(8, v)})
    return sorted(out, key=lambda r: r["version"])


def pdf_cell(u, ver, now):
    """PDF state per unit. U1–U5 approved; U6/U7 from verdicts; U8 latest; U9–U14 structure/ only
    (old unit-NN versions were rejected by Hadi 2026-12-18 21:32 and never count)."""
    key = f"U{u}"
    v = ver.get(key, {})
    if u <= 5:
        return {"state": "approved", "pct": 100, "label": "100"}
    if v.get("verdict") in ("accepted-final", "approved", "final-100"):
        return {"state": "approved", "pct": 100, "label": v.get("version", "100")}
    if v.get("verdict") == "stamp-80":
        return {"state": "stamped", "pct": 80, "label": f"{v.get('version','')} 80"}
    nn = f"{u:02d}"
    if u >= 9:
        st = load_json(f"{PDFS}/unit-{nn}/structure/STATUS.json")
        pdfs = sorted(glob.glob(f"{PDFS}/unit-{nn}/structure/*.pdf"), key=os.path.getmtime)
        ss = structure_scores(u)
        # a scored FULL PDF outranks structure-only: PDF % = blind x 0.8 (guard),
        # structure scores stay in the cell for the structure time series
        fb = latest_full_blind(u, max([s["version"] for s in ss], default=0))
        desc = description_checked(u)
        rej = hadi_reject(u)
        if fb:
            blind = fb["score"]
            label = f"{'v' + str(fb.get('version')) if isinstance(fb.get('version'), int) else fb.get('version')} blind {blind}"
            if desc and (_ver_num(desc.get("version")) or 0) > (_ver_num(fb.get("version")) or 0):
                label += f" · v{_ver_num(desc.get('version'))} desc {desc['score']}"
            return apply_hadi_reject({"state": "below80" if blind < 80 else "unstamped",
                    "pct": round(blind * 0.8), "blind": blind, "score_kind": "blind",
                    "label": label, "description_checked": desc,
                    "version": fb.get("version"),
                    "score": None, "scores": ss, "last_score": ss[-1] if ss else None,
                    "versions_built": len(pdfs),
                    "pdf": (st or {}).get("pdf") or (pdfs[-1] if pdfs else None),
                    "age_min": age_min(pdfs[-1], now) if pdfs else None}, rej)
        if st and st.get("pdf") or pdfs:
            sc = (st or {}).get("score")
            return apply_hadi_reject({"state": "structure", "pct": 20,
                    "label": ("structure " + (f"v{_ver_num((st or {}).get('version'))}"
                             if _ver_num((st or {}).get('version')) else str((st or {}).get('version') or ''))).strip()
                             + (f" · score {sc}" if sc is not None else ""),
                    "version": (st or {}).get("version"), "score": sc,
                    "scores": ss, "last_score": ss[-1] if ss else None,
                    "versions_built": len(pdfs),
                    "pdf": (st or {}).get("pdf") or (pdfs[-1] if pdfs else None),
                    "age_min": age_min(pdfs[-1], now) if pdfs else None}, rej)
        if os.path.isdir(f"{PDFS}/unit-{nn}/structure"):
            return {"state": "building", "pct": 0, "label": "building"}
        return {"state": "none", "pct": 0, "label": "none"}
    # U8 (and any unit with a below-80 verdict): latest finished version + its non-maker score
    st = load_json(f"{PDFS}/unit-{nn}/STATUS.json") or {}
    pdfs = [p for p in glob.glob(f"{PDFS}/unit-{nn}/unit-{nn}-ravi-v*.pdf")]
    def vn(p):
        m = re.search(r"-v(\d+)\.pdf$", p)
        return int(m.group(1)) if m else -1
    latest = max(pdfs, key=vn) if pdfs else None
    lv = vn(latest) if latest else None
    sv = st.get("version")
    sv = int(re.sub(r"\D", "", str(sv))) if sv is not None and re.sub(r"\D", "", str(sv)) else None
    score = st.get("score") if sv == lv else None
    if score is None and lv is not None:
        sf = f"{PDFS}/unit-{nn}/score-v{lv}.md"
        if os.path.exists(sf):
            m = re.search(r"(?i)(?:score|total)\D{0,20}(\d{2,3})\s*/\s*100", open(sf).read())
            score = int(m.group(1)) if m else None
    below = v.get("verdict") == "below-80" and v.get("version") == f"v{lv}"
    blind = blind_score(u, lv)
    # Noema n-3188 guard: x0.8 only from a blind gates-first score; a non-maker score is shown, not counted
    pct = round(blind * 0.8) if isinstance(blind, (int, float)) else 0
    return {"state": "below80" if below else "unstamped", "pct": pct, "blind": blind,
            "score_kind": "non-maker",
            "label": f"v{lv}" if lv else "none", "version": lv, "score": score,
            "hadi": "below 80" if below else None, "age_min": age_min(latest, now) if latest else None}


def parse_live(vdata):
    """Live units from video_build STATUS live_publish (A-1609: trend units_live).
    Units named in the state ("PUBLISHED U1+U2") win; else playUntil beat ->
    contiguous units from U1 when the beat's unit is known; else unknown (None),
    never invented."""
    lp = (vdata or {}).get("live_publish") or {}
    state, play_until = lp.get("state"), lp.get("playUntil")
    units = units_from(state or "")
    if not units and play_until:
        m = re.search(r"\bB0?(\d{2,3})", str(play_until))
        u = unit_of_beat(int(m.group(1))) if m else None
        units = list(range(1, u + 1)) if u else []
    return {"units": units, "units_live": len(units) if units else None,
            "play_until": play_until, "state": state}


def build(agents, now, self_id=None):
    validate_agents(agents)
    vs = line_status(f"{HF}/video_build/STATUS.json", now)
    as_ = line_status(f"{HF}/assets_line/STATUS.json", now)
    ps = line_status(f"{HF}/pdf_line/STATUS.json", now)
    rs = line_status(f"{HF}/review_line/STATUS.json", now)
    video_workers = ((vs["data"] or {}).get("workers") or {})
    review_roles = {r.get("id"): r.get("role", "") for r in ((rs["data"] or {}).get("reviewers_running") or [])}
    mine = tree_filter(agents, self_id)
    if not mine:
        running = sum(1 for a in agents if str(a.get("status", "running")).lower() == "running")
        raise CensusRefused(
            f"0 workers kept from {len(agents)} input agents ({running} marked running): "
            "no agent descends from the main agent, so parent linkage is missing/wrong; "
            "refusing to write a workers=0 census")
    parents = {a.get("parent_id") for a in mine}
    # previous classification per agent: latest census entry with a real type whose
    # prompt_head differs from the current one (an unchanged head is reclassified
    # with current patterns, so a classifier fix is never frozen by retention)
    prev_history = {}
    for pf in sorted(glob.glob(f"{D}/census/census-*.json")):
        d = load_json(pf)
        if d:
            for w in d.get("workers", []):
                if w.get("type") != "Other":
                    prev_history.setdefault(w["agent_id"], []).append(w)
    workers = []
    for a in mine:
        c = classify(a, video_workers, review_roles)
        head = (a.get("prompt_head") or "")[:300]
        prev = None
        for w in reversed(prev_history.get(a["agent_id"], [])):
            if (w.get("prompt_head") or "")[:300] != head:
                prev = w
                break
        c = retain(prev, c, a.get("prompt_head", ""))
        la = a.get("last_activity")
        idle = round((now - la) / 60, 1) if la else None
        has_kids = a["agent_id"] in parents
        workers.append({"agent_id": a["agent_id"], **c,
                        "prompt_head": (a.get("prompt_head") or "")[:300],
                        "age_min": round((now - a["created"]) / 60, 1) if a.get("created") else None,
                        "idle_min": idle,
                        "stalled": bool(idle is not None and idle > STALL_MIN and not has_kids),
                        "has_children": has_kids})
    tb = transcript_beats()
    beat_units = transcript_beat_units()
    beat_verdicts = latest_beat_verdicts()
    ver = verdicts()
    units = {}
    vdat = (vs["data"] or {}).get("units", {})
    adat = (as_["data"] or {}).get("units", {})
    for u in range(1, 15):
        k = f"U{u}"
        pdf = pdf_cell(u, ver, now)
        # assets
        a = adat.get(k)
        if a is None:
            assets = {"state": "not started" if u > 7 else "no status", "pct": 0, "built": None, "needed": None}
        else:
            assets = assets_cell(a, as_["state"], as_["age_min"])
        # json
        j = vdat.get(k)
        total = (j or {}).get("beats_total") or tb.get(u)
        if u > 7 or j is None:
            # U8+ beats are counted from review verdict files (A-1624: B079.3
            # PASS 86 landed cd6ef675194 but census showed U8 json 0/15);
            # a STATUS entry, when one appears, can only raise the count.
            passed = sum(1 for b, v in beat_verdicts.items()
                         if v == "PASS" and beat_units.get(b) == u)
            failed = sum(1 for b, v in beat_verdicts.items()
                         if v == "FAIL" and beat_units.get(b) == u)
            if j:
                passed = max(passed, j.get("beats_reviewed_pass", 0))
            js = {"state": "building" if passed or failed else ("not started" if u > 7 else "no status"),
                  "pct": round(90 * passed / total) if total and passed else 0,
                  "total": total, "passed": passed, "built": max(passed + failed, (j or {}).get("beats_built", 0)),
                  "failed": failed, "passed_source": "verdict files"}
        else:
            passed, built = j.get("beats_reviewed_pass", 0), j.get("beats_built", 0)
            # rule: beats = 90% of JSON; scenes refined = 5% (by fraction); unit refined = 5%
            st_tot = j.get("scenes_total") or 0
            sc = (j.get("scenes_refined", 0) / st_tot) if st_tot else 0
            pct = round(90 * passed / total + 5 * sc + (5 if j.get("unit_refined") else 0)) if total else 0
            js = {"state": vs["state"], "age_min": vs["age_min"], "total": total, "passed": passed, "built": built,
                  "failed": j.get("beats_failed", 0), "scenes_refined": j.get("scenes_refined", 0),
                  "scenes_total": j.get("scenes_total"), "unit_refined": j.get("unit_refined", False),
                  "gaps_fixed": j.get("gaps_fixed", []), "pct": pct}
        wk = {L: sum(1 for w in workers if w["unit"] == u and w["layer"] == L and w["type"] != "Coordinator")
              for L in ("pdf", "assets", "json", "review", "live")}
        unit_pct = round((pdf["pct"] + assets["pct"] + js["pct"]) / 3)
        units[k] = {"pdf": pdf, "assets": assets, "json": js, "workers_ravi": wk, "pct": unit_pct,
                    "beats": total, "done": unit_pct >= 100}
    wsum = sum(units[k]["beats"] or 0 for k in units)
    whole = round(sum(units[k]["pct"] * (units[k]["beats"] or 0) for k in units) / wsum, 1) if wsum else None
    across = {L: sum(1 for w in workers if w["unit"] is None and w["layer"] == L and w["type"] != "Coordinator")
              for L in ("pdf", "assets", "json", "review", "live")}
    by_type = {}
    for t in TYPES:
        ws = [w for w in workers if w["type"] == t]
        on = {}
        for w in ws:
            key = w["label"].split(" ")[0] if t in ("JSON beat builder",) else None
            us = w["units"]
            span = (f"U{us[0]}" if len(us) == 1 else f"U{us[0]}–U{us[-1]}") if us else "unassigned"
            on[span] = on.get(span, 0) + 1
        by_type[t] = {"n": len(ws), "on": on,
                      "oldest_min": max((w["age_min"] or 0) for w in ws) if ws else None,
                      "youngest_min": min((w["age_min"] or 0) for w in ws) if ws else None,
                      "stalled": sum(1 for w in ws if w["stalled"]),
                      "unassigned": sum(1 for w in ws if not w["units"])}
    # finished in last 30 min per type (from history: workers present 30 min ago but gone now)
    fin = finished_last30(workers, now)
    for t in TYPES:
        by_type[t]["finished_30"] = fin.get(t)
    # lines with work owed (a zero-type is RED only when its line still has work)
    line_work = {"pdf": any(units[f"U{u}"]["pdf"]["pct"] < 100 for u in range(8, 15)),
                 "assets": any(units[f"U{u}"]["assets"]["pct"] < 100 for u in range(1, 8)),
                 "json": any(units[f"U{u}"]["json"]["pct"] < 100 for u in range(1, 8))}
    red = [t for t, L in TYPE_LINE.items() if by_type[t]["n"] == 0 and line_work.get(L)]
    live = parse_live(vs["data"])
    noema = noema_side(now)
    rv = rs["data"] or {}
    c = {"ts": now, "time_est": datetime.fromtimestamp(now, EST).strftime("%Y-%m-%d %H:%M"),
         "workers": workers, "ravi_total": len(workers),
         "ravi_working": sum(1 for w in workers if w["type"] != "Coordinator"),
         "noema": noema, "by_type": by_type, "units": units, "whole_video_pct": whole,
         "units_done": sum(1 for k in units if units[k]["done"]), "across_units": across,
         "units_live": live["units_live"], "live": live,
         "red_types": red, "stalled": [w["label"] or w["type"] for w in workers if w["stalled"]],
         "lines": {"video": {k: vs[k] for k in ("state", "age_min")}, "assets": {k: as_[k] for k in ("state", "age_min")},
                   "pdf": {k: ps[k] for k in ("state", "age_min")}, "review": {k: rs[k] for k in ("state", "age_min")}},
         "stale_lines": [n for n, st in (("video", vs), ("assets", as_), ("pdf", ps), ("review", rs))
                         if st["state"] != "fresh"],
         "review": {"items_reviewed": rv.get("items_reviewed"), "pass": rv.get("pass"), "fail": rv.get("fail"),
                    "fallback": rv.get("fallback_count"), "oldest_unreviewed_min": rv.get("oldest_unreviewed_min"),
                    "noema_pending": ((vs["data"] or {}).get("noema_pending"))},
         "target": 36, "target80": 29, "seams": seams(units), "u8_versions": u8_versions()}
    return c


def seams(units):
    out = []
    for u in range(5, 14):
        a, b = units[f"U{u}"]["pdf"], units[f"U{u+1}"]["pdf"]
        ok = a["state"] == "approved" and b["state"] == "approved"
        out.append({"seam": f"U{u}→U{u+1}", "state": "OK" if ok else "owed"})
    return out


def finished_last30(workers, now):
    path = f"{D}/census/history.jsonl"
    prev = None
    try:
        for line in open(path):
            h = json.loads(line)
            if not h.get("ids") or h.get("bogus") or h.get("ravi_total") == 0:
                continue  # backfilled/bogus rows (A-1624: 04:07 workers=0) carry no agent ids
            if now - h.get("ts", 0) >= 25 * 60:
                prev = h
    except Exception:
        return {}
    if not prev or now - prev.get("ts", 0) > 40 * 60:
        return {}
    cur = {w["agent_id"] for w in workers}
    out = {}
    for aid, t in (prev.get("ids") or {}).items():
        if aid not in cur:
            out[t] = out.get(t, 0) + 1
    return out


def history_row(c):
    """One time-series row: every number the time-series boards plot (ts_boards.py)."""
    U = c["units"]
    def sm(layer, key):
        vals = [U[f"U{u}"][layer].get(key) for u in range(1, 15)]  # A-1624: U8 was excluded (1812/1812, beats /83)
        vals = [v for v in vals if isinstance(v, (int, float))]
        return sum(vals) if vals else None
    return {"ts": c["ts"], "kind": "census", "ravi_total": c["ravi_total"], "whole_video_pct": c["whole_video_pct"],
            "ids": {w["agent_id"]: w["type"] for w in c["workers"]},
            "by_type": {t: v["n"] for t, v in c["by_type"].items()},
            "finished_30": {t: v.get("finished_30") for t, v in c["by_type"].items()},
            "stalled_n": len(c.get("stalled") or []),
            "noema_workers": (c.get("noema") or {}).get("workers_reported"),
            "noema_source": (c.get("noema") or {}).get("source_note"),
            "units_done": c.get("units_done"),
            "units_live": c.get("units_live"),
            "live_units": (c.get("live") or {}).get("units"),
            "live_play_until": (c.get("live") or {}).get("play_until"),
            "units": {k: {"pct": v["pct"], "pdf": v["pdf"]["pct"], "assets": v["assets"]["pct"], "json": v["json"]["pct"],
                          "pdf_state": v["pdf"]["state"], "pdf_version": v["pdf"].get("version"),
                          "pdf_score": v["pdf"].get("score"), "pdf_blind": v["pdf"].get("blind"),
                          "struct_score": (v["pdf"].get("last_score") or {}).get("score"),
                          "struct_version": (v["pdf"].get("last_score") or {}).get("version"),
                          "assets_state": v["assets"]["state"]} for k, v in U.items()},
            "beats_built": sm("json", "built"), "beats_passed": sm("json", "passed"),
            "beats_total": sum((U[f"U{u}"]["json"].get("total") or 0) for u in range(1, 15)),
            "assets_built": sm("assets", "built"), "assets_passed": sm("assets", "passed"),
            "assets_needed": sm("assets", "needed"), "assets_reused": sm("assets", "reused"),
            "assets_new": sm("assets", "new"),
            "lines": c.get("lines"), "stale_lines": c.get("stale_lines"),
            "review": c.get("review")}


def write(c, outdir):
    if not c.get("workers") or not c.get("ravi_total"):
        raise CensusRefused("refusing to write a census with workers=0")
    os.makedirs(outdir, exist_ok=True)
    stamp = datetime.fromtimestamp(c["ts"], EST).strftime("%Y%m%d-%H%M")
    p = f"{outdir}/census-{stamp}.json"
    json.dump(c, open(p, "w"), indent=1)
    with open(f"{outdir}/history.jsonl", "a") as f:
        f.write(json.dumps(history_row(c)) + "\n")
    return p


def selftest():
    global HF, PLANS   # the B079.4-era planted verdict fixture swaps these temporarily
    now = now_ts()
    ags = [
        {"agent_id": "c1", "parent_id": MAIN_AGENT, "created": now - 600, "last_activity": now - 60,
         "prompt_head": "PDF STRUCTURE COORDINATOR, Units 9–14"},
        {"agent_id": "b9", "parent_id": "c1", "created": now - 500, "last_activity": now - 30,
         "prompt_head": "You are the STRUCTURE BUILDER for Section Zero Unit 9 (Language space)"},
        {"agent_id": "u8", "parent_id": MAIN_AGENT, "created": now - 3000, "last_activity": now - 1800,
         "prompt_head": "U8 v22 REBUILD — choreography"},
        {"agent_id": "ab6", "parent_id": MAIN_AGENT, "created": now - 100, "last_activity": now - 10,
         "prompt_head": "You are ASSET BUILDER AB6 (Units 1–4 gaps)"},
        {"agent_id": "x", "parent_id": MAIN_AGENT, "created": now - 100, "last_activity": now - 10,
         "prompt_head": "some unrelated helper"},
        {"agent_id": "sched", "parent_id": "cronroot", "created": now - 100, "last_activity": now - 10,
         "prompt_head": "Catalog/growth lens manifesto"},
        {"agent_id": "w1", "parent_id": "c1", "created": now - 100, "last_activity": now - 10,
         "prompt_head": "You are build worker W1 in the Section Zero VIDEO BUILD line."},
    ]
    keep = tree_filter(ags)
    assert {a["agent_id"] for a in keep} == {"c1", "b9", "u8", "ab6", "x", "w1"}, keep
    cl = {a["agent_id"]: classify(a, {"W1": "b046-050 V1+B046,B048,B047,U5 B049-B050"}, {}) for a in keep}
    assert cl["b9"]["type"] == "PDF builder" and cl["b9"]["unit"] == 9
    assert cl["u8"]["type"] == "PDF builder" and cl["u8"]["unit"] == 8
    assert cl["ab6"]["type"] == "Asset builder" and cl["ab6"]["units"] == [1, 2, 3, 4] and cl["ab6"]["unit"] is None
    assert cl["x"]["type"] == "Other" and cl["x"]["units"] == []          # unassigned, shown honestly
    assert cl["c1"]["type"] == "Coordinator"
    assert cl["w1"]["type"] == "JSON beat builder" and cl["w1"]["units"] == [4, 5]
    assert units_from("Units 9–14") == [9, 10, 11, 12, 13, 14]
    # stale/missing line status
    assert line_status("/nonexistent/STATUS.json", now)["state"] == "missing"
    assert re.search(r"(?i)\b(?:ran|runs|running|run)\s+(\d{1,3})\s+workers?\b", "This window Noema ran 8 workers, not dozens").group(1) == "8"
    # planted: the fourteen 2026-12-19 17:33 prompts that fell to Other (agents-1732 heads)
    planted = [
        ('Coordinator: workers W27 (U5) and W28 (U6/U7) are now swapping asset-line assets into U5-U7 fragments, which voids existing frames there. Do U2-U4 first', 'Build reviewer', [2, 3, 4]),
        ('You are R5, INDEPENDENT NON-MAKER REVIEWER (Ravi side). Review U4 beats B037-B048 vs accepted PDF unit-04-APPROVED-v7.pdf + locked transcript, from real captures.', 'Build reviewer', [4]),
        ('You are R4, INDEPENDENT NON-MAKER REVIEWER (Ravi side). Review U3 beats B022-B036 vs accepted PDF unit-03-APPROVED-v5.pdf + locked transcript, from real captures.', 'Build reviewer', [3]),
        ('You are R6, INDEPENDENT NON-MAKER REVIEWER (Ravi side) for U5-U7. Beats: U5 B049-B056, U6 B057-B065, U7 B066-B082 in video_build/STATUS.json.', 'Build reviewer', [5, 6, 7]),
        ('S5 scene/unit review findings your merge must address (verdicts U1-scene.md/U1-unit.md FAIL pending merge+G6): S3-S4 dip mismatch, vignette/carry ramp', 'Scene/unit builder', [1]),
        ('Hadi 17:22 update: U8 passes at 80; remaining issues are camera, fixed in Blender build. So in v32 DROP camera-only fixes', 'PDF builder', [8]),
        ('U9 v6 worker, Section Zero. Hadi passed Unit 8 at 80 and said start Unit 9. Work in unit-09/. Read STATUS.json, HANDOVER.md', 'PDF builder', [9]),
        ('Hadi 17:29: We already have a live page. Build into it. U8 passed beats/scenes get published to the live page through the same publish path as U1-U7 coordinator.', 'Live publisher', [8]),
        ('U8 v32 non-camera polish builder, Section Zero. Folder: unit-08/. Hadi passed Unit 8 at 80 on v31 at 17:19:59 EST.', 'PDF builder', [8]),
        ('U8 BEATMAP + JSON-SCHEMA worker (Section Zero video build, Unit 8). Build one beat at a time, beats into scenes, scenes into units, in JSON layer. Reference PDF unit-08', 'JSON beat builder', [8]),
        ('U8 CAMPATH worker (Section Zero video build, Unit 8). Camera made in Blender environment with consistent assets.', 'JSON beat builder', [8]),
        ('U8 ASSET-INV worker (Section Zero video build, Unit 8). Hadi passed Unit 8 PDF at 80, ordered the build', 'Asset builder', [8]),
        ('U8 LIB + CP1 worker (Section Zero video build, Unit 8): build shared Blender asset library and Checkpoint 1 asset sheet.', 'Asset builder', [8]),
        ('LIVE SURVEY worker for Unit 8 (Section Zero). Read-only. Build into live page.', 'Machinery', [8]),
        ('Blind non-maker score of U9 v6 PDF, gates first', 'PDF reviewer', [9]),
        ('You are the ASSET REVIEWER for Unit 5 assets', 'Asset reviewer', [5]),
        ('Fix the dashboard census classifier', 'Machinery', []),
    ]
    for prompt, want_type, want_units in planted:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == want_type and got['units'] == want_units, (prompt, got)
    assert classify({'prompt_head': 'Fix the dashboard census classifier'}, {}, {})['label'].startswith('machinery')
    # planted: the eleven 2026-12-19 18:05 prompts that fell to Other, plus the
    # U9/U10 builders misread as PDF reviewers and the U11 builder counted on U9
    planted1805 = [
        ('Hadi 17:50 asset rule: Units 1-4 share many assets and add more gradually; reuse any existing asset you can, for consistency. Main characters and anything with a lot of camera-angle change (U8: the sphere, the 13 arrows)', 'Coordinator', [8]),
        ('Timing constraint from the live survey: live and staging U8 film times differ ~6.7 s. Express every keyframe time BEAT-LOCALLY', 'JSON beat builder', [8]),
        ('Hadi 17:50 asset rule, apply to the library + manifest: reuse any existing asset you can. Main characters and anything seen from many camera angles must be BLENDER assets', 'Asset builder', []),
        ('Section Zero Unit 8 v33 cleanup + landing worker. Hadi passed U8 at 80 on v31; polish toward 99 must NOT change camera. v32 non-maker 83', 'PDF builder', [8]),
        ('STOP the trimmed-root build (Ravi publish-path correction 17:58, read LIVE_COMPILE_PATH.md). New job: publish to live page', 'Live publisher', []),
        ('You are P4 (scene carry asset retarget), VIDEO BUILD line, Section Zero.', 'Scene/unit builder', []),
        ('You are P5 (U3 FAIL fixes B031+B035), VIDEO BUILD line, Section Zero.', 'JSON beat builder', [3]),
        ('You are P6 (U4 FAIL fixes B041/B043/B045), VIDEO BUILD line, Section Zero.', 'JSON beat builder', [4]),
        ('Close Section Zero gap C050 / ask A-55 honestly. Live page compiles from muse-scene/2 root; no video.json', 'Machinery', []),
        ('Section Zero asset builder for the U3/U4 review fails (Hadi 17:50 rule: main characters / camera-moving elements are Blender assets; reuse, never duplicate).', 'Asset builder', [3, 4]),
        ('You are P7 (U3 leaf/key card check), VIDEO BUILD line, Section Zero.', 'JSON beat builder', [3]),
        ('Section Zero Unit 9 v7 builder. v6 non-maker 91, blind 79 (phone readability fails). Goal: both >=80.', 'PDF builder', [9]),
        ('Section Zero Unit 10 full PDF v2 cleanup. v1 non-maker 90, blind 79. Goal both >=80.', 'PDF builder', [10]),
        ('Section Zero Unit 11 full PDF builder. U8 passed at 80, U9 v6 and U10 full PDFs running; start U11 full PDF from its structure in unit-11/', 'PDF builder', [11]),
        ('Blind gates-first score of Section Zero Unit 11 PDF v8. You are a blind non-maker worker.', 'PDF reviewer', [11]),
        ('Score Section Zero Unit 11 full PDF v8 as a fresh independent NON-MAKER scorer.', 'PDF reviewer', [11]),
        ('Merge scene_nodes/U1.json, run G6 with scene nodes, then scene/unit review', 'Scene/unit builder', [1]),
        ('Build U5 beats B049-B056 in staging JSON, one beat at a time', 'JSON beat builder', [5]),
        ('U3/U4 asset review: verify every pin, mark PASS/FAIL', 'Asset reviewer', [3, 4]),
        ('Section Zero landing-queue drain: land queued batches in git, verify remote', 'Machinery', []),
        ('Tighten the right-first-time gate: production mints need critique', 'Machinery', []),
    ]
    for prompt, want_type, want_units in planted1805:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == want_type and got['units'] == want_units, (prompt, got)
    assert classify({'prompt_head': planted1805[8][0]}, {}, {})['label'] == 'machinery: gap'
    assert classify({'prompt_head': planted1805[19][0]}, {}, {})['label'] == 'machinery: landing'
    assert classify({'prompt_head': planted1805[20][0]}, {}, {})['label'] == 'machinery: gate'
    # retention guard: follow-up reports keep the known role; explicit assignments override
    prev_coord = {'type': 'Coordinator', 'layer': 'json', 'units': [1, 2, 3, 4, 5, 6, 7], 'unit': None, 'label': 'video build line'}
    c_asset = classify({'prompt_head': 'U3/U4 asset review done (ASSET_NEEDS_U3.md): U3 1091/1093 pass'}, {}, {})
    assert retain(prev_coord, c_asset, 'U3/U4 asset review done (ASSET_NEEDS_U3.md): U3 1091/1093 pass')['type'] == 'Coordinator'
    c_build = classify({'prompt_head': 'Section Zero Unit 9 v7 builder. v6 blind 79.'}, {}, {})
    assert retain(prev_coord, c_build, 'Section Zero Unit 9 v7 builder. v6 blind 79.')['type'] == 'PDF builder'
    assert retain({'type': 'Other', 'layer': 'other', 'units': [], 'unit': None, 'label': ''},
                  c_build, 'Section Zero Unit 9 v7 builder.')['type'] == 'PDF builder'
    # full-PDF blind rows for U9+ (planted blind_scores, structure rows excluded)
    real_load_json = load_json
    fake = {'scores': [
        {'unit': 9, 'version': 2, 'score': 89, 'scored': '2026-12-19 16:00 EST'},
        {'unit': 9, 'version': 6, 'score': 79, 'scored': '2026-12-19 17:45 EST'},
        {'unit': 10, 'version': 'full-v1', 'score': 79, 'scored': '2026-12-19 17:56 EST'},
        {'unit': 10, 'version': 'full-v2', 'score': 85, 'scored': '2026-12-19 19:00 EST'}]}
    globals()['load_json'] = lambda p: fake
    try:
        assert latest_full_blind(9, 3)['score'] == 79
        assert latest_full_blind(10, 3)['version'] == 'full-v2'
        assert latest_full_blind(11, 4) is None
    finally:
        globals()['load_json'] = real_load_json
    # planted: 18:37 Other heads (beat re-reviewers + U8 build team + asset landing)
    planted1837 = [
        ('HADI FEEDBACK 18:23 for the U8 build (B082.5-B082.8 / PDF P26-P30). His words: In the Unit 8 the last five', 'Coordinator', [8]),
        ('HADI FEEDBACK 18:23 (U8-specific, P26-P30 / B082.5-B082.8), verbatim: In the Unit 8 the last five', 'JSON beat builder', [8]),
        ('STOP the trimmed-root build (Ravi publish-path correction 17:58, read H/LIVE_COMPILE_PATH.md).', 'Live publisher', []),
        ('HADI FEEDBACK 18:23, overrides anything in your brief that conflicts. His words: In the Unit 8 the last five', 'PDF builder', [8]),
        ('Section Zero video line: pass U5 and U6 beats. Read video_build/STATUS.json', 'Build reviewer', [5, 6]),
        ('Section Zero oldest unreviewed work: dashboard 18:05 says oldest unreviewed beat 106 min', 'Build reviewer', []),
        ('Section Zero independent non-maker beat re-review, batch U1-U3. Beats: B007 B008 B010', 'Build reviewer', [1, 2, 3]),
        ('Section Zero independent non-maker beat re-review, batch U7. Beats: B066 B067', 'Build reviewer', [7]),
        ('Section Zero independent non-maker beat re-review, batch U6. Beats: B057 B058', 'Build reviewer', [6]),
        ('Section Zero independent non-maker beat re-review, batch U5. Beats: B049 B049.1', 'Build reviewer', [5]),
        ('Section Zero independent non-maker beat re-review, batch U4. Beats: B038 B039', 'Build reviewer', [4]),
        ('Section Zero Unit 2 lock prep, asset landing: U2 assets review is 769/769 PASS.', 'Asset builder', [2]),
        ('Root cause for Section Zero Unit 10 PDF rejection, plus a check that Unit 9 does not have the same problem.', 'PDF reviewer', [9, 10]),
        ('Section Zero engine merge: 5 landing-queue entries are conflict-held', 'Machinery', []),
        ('Section Zero star-ledger reconciliation (ask A-1505): headline stars moved 58 to 63', 'Machinery', []),
        ('Section Zero ask-ledger closures: manifesto 18:00 lists 18 REPEATED open asks.', 'Machinery', []),
    ]
    for prompt, want_type, want_units in planted1837:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == want_type and got['units'] == want_units, (prompt, got)
    # Hadi-reject override + description-check is not blind (planted rows)
    cell = apply_hadi_reject({'state': 'unstamped', 'pct': 65, 'blind': 81, 'version': 'full-v2'},
                             {'version': 'full-v2', 'score': '<10'})
    assert cell['pct'] == 20 and cell['state'] == 'hadi_rejected' and 'Hadi rejected' in cell['label'], cell
    assert apply_hadi_reject({'pct': 65}, None)['pct'] == 65
    fake2 = {'scores': [
        {'unit': 9, 'version': 7, 'score': 76, 'by': 'Ravi blind gates-first worker', 'scored': '2026-12-19 18:21 EST'},
        {'unit': 9, 'version': 8, 'score': 56, 'by': 'Ravi non-maker description-checked worker (NOT blind)', 'scored': '2026-12-19 EST'},
        {'unit': 9, 'version': 8, 'score': 66, 'by': 'Ravi blind gates-first worker', 'scored': '2026-12-19 18:43 EST'},
        {'unit': 9, 'version': 9, 'score': 28, 'by': 'Ravi blind gates-first worker', 'scored': '2026-12-19 18:59 EST'},
        {'unit': 8, 'version': 34, 'score': 81, 'by': 'Ravi blind gates-first worker (non-maker)', 'scored': '2026-12-19 18:49 EST'}]}
    globals()['load_json'] = lambda p: fake2
    try:
        # blind v9 28 is latest full blind; description-check 56 never multiplied;
        # genuine blind v8 66 counts beside it; blind+(non-maker) v34 counts
        assert latest_full_blind(9, 3)['version'] == 9
        assert latest_full_blind(9, 3)['score'] == 28
        assert description_checked(9)['score'] == 56
        assert blind_score(9, 8) == 66
        assert blind_score(8, 34) == 81
    finally:
        globals()['load_json'] = real_load_json
    # planted: 19:04 Other heads (U8 v35 cleanup-first + U9/U10 sketches) + scorer shapes
    planted1904 = [
        ('Small final cleanup Section Zero Unit 8 v35 from v34. Same 2D painter, NO camera change, P1 byte-identical.', 'PDF builder', [8]),
        ('Make 5-6 concept SKETCHES (not a PDF build) for Section Zero Unit 9 to Unit 10, to prove to Hadi we understand his journey.', 'PDF builder', [9, 10]),
        ('Blind gates-first score of Section Zero Unit 8 v35 PDF. You are an independent non-maker blind scorer.', 'PDF reviewer', [8]),
        ('Non-maker score of Section Zero Unit 8 v35 PDF (independent; you did not build it).', 'PDF reviewer', [8]),
        ('Score U8 v35 against the gates, G9 no sphere on any arrow tip.', 'PDF reviewer', [8]),
    ]
    for prompt, want_type, want_units in planted1904:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == want_type and got['units'] == want_units, (prompt, got)
    # pdf_line staleness: an old STATUS file reads stale, and history rows carry it
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as tf:
        tf.write('{}'); old_status = tf.name
    os.utime(old_status, (now - 7200, now - 7200))
    assert line_status(old_status, now)['state'] == 'stale'
    os.unlink(old_status)
    # planted: stale assets STATUS carries last counted values, never 0%
    # (19:34 dashboard: 74-min-old STATUS zeroed assets, whole-video -13.5)
    stale_cell = assets_cell({'assets_needed': 90, 'built': 86, 'reviewed_pass': 86,
                              'reused': 2, 'new_built': 84}, 'stale', 74)
    assert stale_cell['pct'] == 96 and stale_cell['state'] == 'stale' and stale_cell['age_min'] == 74, stale_cell
    assert stale_cell['built'] == 86 and stale_cell['passed'] == 86 and stale_cell['needed'] == 90
    fresh_cell = assets_cell({'assets_needed': 83, 'built': 83, 'reviewed_pass': 83}, 'fresh', 2)
    assert fresh_cell['pct'] == 100 and fresh_cell['state'] == 'counted' and 'age_min' not in fresh_cell
    assert assets_cell(None, 'stale', 74)['pct'] == 0  # genuinely no status still 0
    # planted: 01:35 census heads that fell to Other / wrong type (A-1608)
    planted0135 = [
        ('Coordination: a spec-gap closer (C485) also built generic ab_regions support locally with unit tests, not landed. You own the single player.js merge', 'Live publisher', []),
        ('Section Zero asset render: match the film camera for the Unit 3 runabout so the Blender asset can replace the flat one same-box.', 'Asset builder', [3]),
        ('SECOND HADI DIRECTION 23:49 EST, binding for round 3 (verbatim appended to HADI-U9U10-NESS-ARROW-STYLE-20261219-2348.md): depth is missing, origin way behind', 'PDF builder', [9, 10]),
        ('Section Zero U7 asset-kind pilot (Hadi 2026-12-20 00:42 asset-kind question; audit shows U7 has 42 whole-panel orbit plates; register scene_u07.py as the asset, render beats along the camera path)', 'Asset builder', [7]),
        ('You are an INDEPENDENT NON-MAKER REVIEWER for Section Zero\'s merged live player + in-film A/B (you did not build it)', 'Build reviewer', []),
        ('Independent non-maker re-review (you did not build these). Section Zero U3 runabout film variants v3. Request: hidden_files/assets_line/review_queue/U3-runabout-film-v3.md', 'Asset reviewer', [3]),
        ('Independent non-maker CP1 check #3 for Section Zero Unit 8. You did not build these assets. Read ASSET_NEEDS-U8.json', 'Asset reviewer', [8]),
        ('TYPE: coordinator \u00b7 DELIVERABLE: U3/live. Section Zero dashboard asks A-1608 census classification, Blender asset review words everywhere', 'Coordinator', [3]),
        ('TYPE: asset reviewer \u00b7 DELIVERABLE: U8/assets. Build the sheet', 'Asset reviewer', [8]),
        ('TYPE: A/B worker \u00b7 DELIVERABLE: U1/live. Variant packet', 'A/B worker', [1]),
        ('Section Zero A/B worker for Unit 2: build the in-video A/B region packet', 'A/B worker', [2]),
    ]
    for prompt, want_type, want_units in planted0135:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == want_type and got['units'] == want_units, (prompt, got)
    assert classify({'prompt_head': planted0135[7][0]}, {}, {})['layer'] == 'live'
    # units_live (A-1609): state units win, playUntil fallback, unknown stays None
    assert parse_live({'live_publish': {'state': 'PUBLISHED U1+U2', 'playUntil': 'B021'}}) == {
        'units': [1, 2], 'units_live': 2, 'play_until': 'B021', 'state': 'PUBLISHED U1+U2'}
    assert parse_live({'live_publish': {'playUntil': 'B036'}})['units_live'] == 3
    assert parse_live({'live_publish': {'playUntil': 'B099'}})['units_live'] is None
    assert parse_live({})['units_live'] is None
    # planted A-1622: malformed agents input refused, never a workers=0 census
    def refused(fn):
        try:
            fn()
        except CensusRefused:
            return True
        return False
    assert refused(lambda: validate_agents(  # 04:01 manual summary shape
        {'by_type_manual': {'Other': 1}, 'workers_running': 13, 'captured_est': '2026-12-20 04:01'}))
    assert refused(lambda: validate_agents(  # 04:08 parentless list shape
        [{'agent_id': '38b01eb8', 'status': 'running', 'prompt_head': 'LANE: build-fix'}]))
    assert refused(lambda: validate_agents([]))
    assert refused(lambda: build(  # running agents, none under main -> 0 kept
        [{'agent_id': 'z', 'parent_id': 'cronroot', 'status': 'running',
          'created': now - 60, 'last_activity': now, 'prompt_head': 'helper'}], now))
    assert refused(lambda: write({'ts': now, 'ravi_total': 0, 'workers': []}, '/tmp/census-refused-test'))
    assert not os.path.exists('/tmp/census-refused-test')
    # planted: unit-fix lane workers get their own category, not Other
    for prompt, want_unit in [
            ('LANE: unit-fix · TYPE: Beat builder + auditor · DELIVERABLE: U4/json (Hadi feedback)', 4),
            ('LANE: unit-fix · TYPE: Beat builder + auditor · DELIVERABLE: U5/json (Hadi feedback)', 5),
            ('LANE: unit-fix · TYPE: Auditor (fix after) · DELIVERABLE: U3/json (Hadi feedback)', 3)]:
        got = classify({'prompt_head': prompt}, {}, {})
        assert got['type'] == 'Unit fixer' and got['unit'] == want_unit and got['layer'] == 'json', (prompt, got)
    # planted A-1624: history totals include U8; verdict files count as reviews
    fake_units = {f"U{u}": {"pct": 0, "pdf": {"pct": 0, "state": "x"}, "assets": {"pct": 0, "state": "counted", "built": 0, "passed": 0, "needed": 0, "reused": 0, "new": 0},
                            "json": {"pct": 0, "built": 0, "passed": 0, "total": 0}} for u in range(1, 15)}
    for u in range(1, 8):
        fake_units[f"U{u}"]["assets"].update(built=10, passed=10, needed=10)
        fake_units[f"U{u}"]["json"].update(built=10, passed=10, total=10)
    fake_units["U8"]["assets"].update(built=31, passed=2, needed=31)
    fake_units["U8"]["json"].update(built=1, passed=1, total=15)
    fake_units["U9"]["json"].update(total=12)
    row = history_row({"ts": now, "ravi_total": 5, "whole_video_pct": 50, "workers": [],
                       "by_type": {t: {"n": 0, "finished_30": None} for t in TYPES},
                       "stalled": [], "noema": {}, "units": fake_units, "lines": {}, "stale_lines": [], "review": {}})
    assert row["assets_passed"] == 72 and row["assets_needed"] == 101, row  # 70 + U8 2/31
    assert row["beats_passed"] == 71 and row["beats_total"] == 97, row     # 70 + U8 1/15 + U9 /12
    assert parse_verdict_md("# BEAT-B079.3 — ROUND 2 VERDICT: PASS · 86/100\n", 7) == ("B079.3", "PASS", 7)
    assert parse_verdict_md("# BEAT-B079.3 — VERDICT: FAIL · 64/100\n", 5) == ("B079.3", "FAIL", 5)
    assert parse_verdict_md("# Review request BEAT-B079.3\n", 5) is None
    # planted 2026-12-20: append-only multi-round plans verdict files — last
    # verdict heading wins, ts from last reviewed_at / heading date, never
    # the append-bumped mtime (B079.6/B082.4 read FAIL, beats 35 not 37)
    multi_fp = ("# Verdict U8-B079.6 — FAIL\n## Verdict: FAIL\n"
                "## Re-review round 4 after fix round 3 — PASS (2026-12-20 ~06:55 EST)\n"
                "### Verdict: PASS\n")
    got = parse_plans_verdict(multi_fp, 9999999999)
    assert got[0] == "B079.6" and got[1] == "PASS", got
    assert got[2] == _parse_est_ts("2026-12-20 06:55"), got  # heading date, not mtime
    multi_pf = ("# Verdict U8-B079.6 — PASS\n- reviewed_at: 2026-12-20 01:00 EST\n"
                "## Re-review round 2 — FAIL (2026-12-20 ~02:00 EST)\n### Verdict: FAIL\n")
    got = parse_plans_verdict(multi_pf, 9999999999)
    assert got[1] == "FAIL" and got[2] == _parse_est_ts("2026-12-20 02:00"), got
    single = "# Verdict U8-B079.3 — PASS\n- reviewed_at: 2026-12-20 03:00 EST\n## Verdict: PASS\n"
    got = parse_plans_verdict(single, 9999999999)
    assert got == ("B079.3", "PASS", _parse_est_ts("2026-12-20 03:00")), got
    # last reviewed_at wins over an earlier one in the same file
    two_stamps = ("# Verdict U8-B079.3 — FAIL\n- reviewed_at: 2026-12-20 01:00 EST\n"
                  "## Verdict U8-B079.3-R2 — PASS\n- reviewed_at: 2026-12-20 04:00 EST\n")
    got = parse_plans_verdict(two_stamps, 9999999999)
    assert got[1] == "PASS" and got[2] == _parse_est_ts("2026-12-20 04:00"), got
    assert parse_plans_verdict("# notes, no verdict\n", 7) is None
    assert latest_beat_verdicts().get("B079.6") == "PASS"   # round-4 PASS, was FAIL
    assert latest_beat_verdicts().get("B082.4") == "PASS"
    assert latest_beat_verdicts().get("B079.4") == "PASS"   # R2 PASS 84 (09:26/09:34) over the 05:46 FAIL
    # planted (was a live-data assert, stale once B079.4 passed R2): a genuine FAIL with no later PASS stands,
    # and a FAIL reviewed AFTER a PASS replaces it -- checked on a private fixture, not on moving live files
    import tempfile, shutil
    _hf, _pl = HF, PLANS
    fx = tempfile.mkdtemp(prefix="census-fx-", dir=f"{HOME}/workspace/scratch")
    os.makedirs(f"{fx}/hf/review_line/verdicts"); os.makedirs(f"{fx}/plans/context/video_build/verdicts")
    def _v(name, job, verdict, ts):
        json.dump({"level": "beat", "job": job, "verdict": verdict, "reviewed_est": ts},
                  open(f"{fx}/hf/review_line/verdicts/{name}.json", "w"))
    _v("BEAT-B900.1", "BEAT-B900.1", "FAIL", "2026-12-20 05:46")                       # FAIL only
    _v("BEAT-B900.2", "BEAT-B900.2", "FAIL", "2026-12-20 05:46")
    _v("BEAT-B900.2-R2", "BEAT-B900.2", "PASS", "2026-12-20 09:26")                    # later PASS wins
    _v("BEAT-B900.3", "BEAT-B900.3", "PASS", "2026-12-20 05:46")
    _v("BEAT-B900.3-R2", "BEAT-B900.3", "FAIL", "2026-12-20 09:26")                    # later FAIL wins
    try:
        HF, PLANS = f"{fx}/hf", f"{fx}/plans"
        fv = latest_beat_verdicts()
        assert fv.get("B900.1") == "FAIL", fv     # genuine FAIL stands
        assert fv.get("B900.2") == "PASS", fv
        assert fv.get("B900.3") == "FAIL", fv
    finally:
        HF, PLANS = _hf, _pl
        shutil.rmtree(fx, ignore_errors=True)
    assert transcript_beat_units().get("B079.3") == 8
    assert latest_beat_verdicts().get("B079.3") == "PASS"  # round-2 PASS over round-1 FAIL
    print("census selftest OK (incl. A-1624 totals + verdict files)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--agents", help="JSON list of running agents (default stdin)")
    ap.add_argument("--self", dest="self_id", help="agent id of this dashboard run (excluded)")
    ap.add_argument("--out", default=f"{D}/census")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    agents = json.load(open(a.agents)) if a.agents else json.load(sys.stdin)
    try:
        c = build(agents, now_ts(), a.self_id)
        if a.no_write:
            print(json.dumps(c, indent=1))  # A-1607: never truncate to invalid JSON
        else:
            print(write(c, a.out))
    except CensusRefused as e:
        print(f"CENSUS REFUSED: {e}", file=sys.stderr)
        sys.exit(2)
