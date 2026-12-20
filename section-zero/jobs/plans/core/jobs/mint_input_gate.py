#!/usr/bin/env python3
"""mint_input_gate.py -- refuse a TEST mint whose inputs can never pass (MINTGATE).

Source: Hadi 2026-12-17 01:24 audit ("did you take any shortcuts?") after three
first-block test rounds were minted on inputs that could never pass:
  * PDF-RAISE10 U10/U12 R1/R2 -- no HADI_FEEDBACK file exists for U10/U12 (only
    U1-U6 have one); the type's instance_fill requires `<unit_dir>/HADI_FEEDBACK_*.md
    @sha (non-empty)` in source, the fill simply omitted it.
  * PDF-FRESH-CHECK-U6 R7 / PDF-LEGIBILITY-U6 R9 -- pinned an assembled PDF whose
    captions are DejaVuSans, a font PDF-LEGIBILITY bans (V5, v13 r11-5); the
    stamp chain behind them could never get a legibility pass.
  * PDF-ASSEMBLE-U6 REG1 -- paired Noema's U6 segment plan with page files built on
    Ravi's PDF-SEGMENT-U6-ravi-PROD plan (A-138); grouping differs.

This module only refuses (never rewrites a fill). jobs.mint calls errors() for
run_kind == test. Local working tree (cwd = polish root, same as jobs.mint); the
landed-tree pin check stays in mint_queue_gate.py, whose A-138 ASSEMBLE plan
check is reused here through a local-tree adapter, not duplicated.

Gates
 (a) input exists: every `plans/...` source path / input-path fill exists locally,
     or a depends_on instance names it in target_files/may_create_paths (named
     producer). Feedback types (PDF-RAISE10, PDF-APPLY) additionally need >=1
     non-empty `<unit_dir>/HADI_FEEDBACK_*.md` pinned in source and present, unless a
     depends_on PDF-STAMP80 instance is the named producer of that feedback.
 (b) one producer chain: all segments.json plans reached from the fill's source and
     its depends_on chain (depth 3) must agree on panel grouping; PDF-ASSEMBLE also
     runs mint_queue_gate._assemble_plan_errors on the local tree.
 (d) PDF-RAISE10 headroom feasible (A-307): the source consolidation's work
     score (sum weight*done over non-reserved items) must leave a rise the
     score check can pass -- below the unstamped cap 79, at/above
     pdf_raise_floor, and non-reserved item headroom at least
     min(pdf_raise_min, 79 - work). U6 R4 minted at work 74.35: headroom
     4.65 < pdf_raise_min 5, both copies could only BLOCK. The consolidation
     must also be id+unit-bearing (A-708/A-709): U11/U12 R11/R12 minted on
     label-only items with no unit field, pdf_raise10_check known_items
     ={None}, both ravi copies BLOCKED at step 2/3.
 (c) pinned PDF not banned by construction: for PDF consumers (FRESH-CHECK,
     LEGIBILITY, STAMP80, FINAL100, RAISE10, APPLY) an existing pinned input PDF whose
     pdffonts list contains a font from PDF-LEGIBILITY's banned default-sans set is
     refused. LEGIBILITY/FRESH-CHECK may still mint it as a declared honest-fail round
     (D31: "typed sans failing legibility until hand lettering lands is the honest
     verdict") by filling `expected_verdict: FAIL` + `expected_verdict_reason`.

 (f) segment fill derived, never hand-filled (A-439, PDF-SEG-CONTEXT-U9S3
     REG7 BLOCKED: segment_index 2 / prev_segment S1 hand-filled for S3, whose
     segments.json order is index 3 / prev S2): any fill carrying
     segment_index/prev_segment must equal the values derived from the pinned
     segments.json segment order (1-based index; prev = previous segment id,
     'none' at index 1). Applies to every run_kind, production included --
     derive_segment_fields() is the one derivation fill builders import.

 (i) C473 asset reuse (Hadi 2026-12-19 15:22, A-1466): a fill declaring
     an asset build (asset_id/asset_ids/assets_to_build/build_assets) that
     remakes an asset already pinned in plans/context/assets/registry.json
     refuses, every run_kind, unless variant_of names that pinned asset or
     reuse_existing declares the pin. core/jobs/asset_reuse_gate.py.
 (h) fill identity (mint-mix batch 2026-12-19, A-1493/A-1513/A-1515/A-1525/
     A-1526): a clone fill kept the template unit's fills -- UNIT-PDF U11
     unit_num=9 + pdfscore.py 9, PDF-STAMP80 U11 unit_num='9' + input_space
     naming the U9 sha and nonexistent upstream rounds, ASSET-ADOPT U10
     objective ADOPT-...-STORYBOARD-V2-PDF vs plan_row ...-V1-PDF, ASSET-ADOPT
     U14 evidence citing an older storyboard sha256 than the pinned asset.
     unit_num/pdfscore must name this instance's unit, input_space instance
     ids must exist, be non-dead and agree with depends_on, objective must
     carry plan_row verbatim, evidence_sha/pdf_sha must recompute from the
     current files and evidence citing the asset with a sha256 must cite
     the current asset sha.

Usage: mint_input_gate.py --selftest | check <type> <fill.json>
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FEEDBACK_TYPES = ("PDF-RAISE10", "PDF-APPLY")
# PDF-FRESH-CHECK is NOT a consumer here: it reads consistency, not lettering, and
# its rounds on typed-sans U8-U14 PDFs were valid DONE runs (critique pass 1).
PDF_CONSUMERS = ("PDF-FRESH-CHECK", "PDF-LEGIBILITY", "PDF-STAMP80",
                 "PDF-FINAL100", "PDF-RAISE10", "PDF-APPLY")
REAL_TREE_MARKER = "plans/job_types/check_types.py"
HONEST_FAIL_OK = ("PDF-LEGIBILITY",)
PDF_KEYS = ("pdf", "pdf_path", "pdf_file", "unit_pdf", "source_pdf", "before_file")
# input-path keys checked for existence (outputs such as pdf_file on ASSEMBLE/APPLY
# are excluded below when they appear in target_files / may_create_paths)
INPUT_KEYS = ("segments_file", "panel_list", "panel_map", "assemble_record",
              "source_pdf", "source_consolidation", "unit_transcript", "transcript",
              "legibility_checklist", "legibility_note", "before_file") + PDF_KEYS


def _source_paths(fill):
    out = []
    for s in fill.get("source") or []:
        if isinstance(s, dict):
            p = s.get("path")
        elif isinstance(s, str):
            p = s.rpartition("@")[0].strip() if "@" in s else s.strip()
        else:
            p = None
        if isinstance(p, str) and p.strip():
            out.append(p.strip())
    return out


def _field(fill, k):
    r = fill.get("resolve") if isinstance(fill.get("resolve"), dict) else {}
    return fill.get(k, r.get(k))


def _outputs(fill):
    outs = set()
    for k in ("target_files", "may_create_paths"):
        v = _field(fill, k)
        if isinstance(v, list):
            outs |= {str(x) for x in v}
    return outs


def _read_inst(root, iid, reader=None):
    """front matter dict of a local instance, or None."""
    p = os.path.join(root, "plans", "job_instances", f"{iid}.md")
    if not os.path.isfile(p):
        return None
    if reader:
        try:
            return reader(p)[0]
        except Exception:
            return None
    import jobs as _j
    try:
        return _j.read(p)[0]
    except Exception:
        return None


def _deps(fill):
    d = _field(fill, "depends_on_instances")
    if isinstance(d, str):
        d = [x.strip() for x in d.split(",") if x.strip()]
    return [x for x in (d or []) if isinstance(x, str)]


def _matches(path, outputs):
    return any(path == o or ("*" in o and glob.fnmatch.fnmatch(path, o)) or
               ("*" in path and glob.fnmatch.fnmatch(o, path)) for o in outputs)


def _unit_dir(fill):
    ud = _field(fill, "unit_dir")
    if isinstance(ud, str) and ud.strip():
        return ud.strip().rstrip("/")
    sc = fill.get("scope") if isinstance(fill.get("scope"), dict) else {}
    m = re.search(r"-U(\d+)", str(fill.get("instance_id") or ""))
    for u in (_field(fill, "unit_num"), sc.get("unit"), m.group(1) if m else None):
        d = re.search(r"(\d+)", str(u)) if u is not None else None
        if d:
            return f"plans/context/units/unit-{int(d.group(1)):02d}"
    return None


def input_exists_errors(tid, fill, root=".", reader=None):
    iid = fill.get("instance_id")
    errs = []
    own_outputs = _outputs(fill)
    dep_outputs = set()
    dep_fms = {}
    for d in _deps(fill):
        fm = _read_inst(root, d, reader)
        dep_fms[d] = fm
        if fm:
            for k in ("target_files", "may_create_paths"):
                if isinstance(fm.get(k), list):
                    dep_outputs |= {str(x) for x in fm[k]}
    cands = list(_source_paths(fill))
    for k in INPUT_KEYS:
        v = _field(fill, k)
        if isinstance(v, str):
            cands.append(v)
    for k in ("pages_files",):
        v = _field(fill, k)
        if isinstance(v, list):
            cands += [x for x in v if isinstance(x, str)]
    seen = set()
    for p in cands:
        if p in seen or not p.startswith("plans/") or p in own_outputs:
            continue
        seen.add(p)
        hits = glob.glob(os.path.join(root, p)) if "*" in p else (
            [p] if os.path.exists(os.path.join(root, p)) else [])
        if hits:
            continue
        if _matches(p, dep_outputs):
            continue
        errs.append(f"{iid}: input absent at mint and no depends_on instance produces it: {p} "
                    f"-- mint on an input that exists, or name its producer in depends_on_instances (MINTGATE a)")
    if tid in FEEDBACK_TYPES:
        ud = _unit_dir(fill)
        stamp_producer = any(
            (dep_fms.get(d) or {}).get("type_id") == "PDF-STAMP80" or "PDF-STAMP80" in d
            for d in _deps(fill))
        fb_src = [p for p in _source_paths(fill) if re.search(r"/HADI_FEEDBACK_[^/]*\.md$", p)]
        live = []
        for p in fb_src:
            fp = os.path.join(root, p)
            if os.path.isfile(fp) and os.path.getsize(fp) > 0:
                live.append(p)
        present = [f for f in glob.glob(os.path.join(root, ud or "\0", "HADI_FEEDBACK_*.md"))
                   if os.path.getsize(f) > 0] if ud else []
        # RAISEFB (Hadi 2026-12-17 13:24): PDF-RAISE10 runs BEFORE PDF-STAMP80 in the
        # chain (ASSEMBLE -> FRESH+LEGIBILITY -> RAISE10 -> STAMP80), and STAMP80 is
        # what writes HADI_FEEDBACK, so requiring feedback for a pre-stamp raise was
        # a broken edge (every unit without an early Hadi note was unmintable).
        # RAISE10 now needs feedback only when the unit has some: then every
        # non-empty file must be pinned; a pinned missing/empty file still refuses.
        if tid == "PDF-RAISE10":
            bad_pin = [p for p in fb_src if p not in live]
            unpinned = [os.path.relpath(f, root) for f in present
                        if os.path.relpath(f, root) not in fb_src]
            if bad_pin:
                errs.append(f"{iid}: {tid} pins Hadi feedback {bad_pin} that is missing/empty (MINTGATE a)")
            if unpinned:
                errs.append(f"{iid}: {tid} unit has Hadi feedback {unpinned} not pinned in source -- "
                            f"a raise must read all of it (MINTGATE a)")
        elif not live and not (stamp_producer and tid == "PDF-APPLY"):
            why = (f"source pins no HADI_FEEDBACK file" if not fb_src else
                   f"pinned feedback {fb_src} missing/empty")
            have = (f"; {ud} has {len(present)} non-empty HADI_FEEDBACK file(s)"
                    if ud else "; unit_dir unresolvable")
            errs.append(f"{iid}: {tid} needs Hadi feedback for its unit -- {why}{have}. "
                        f"Mint it on a unit that has Hadi feedback (MINTGATE a)")
    return errs


def _plan_of(root, seg_path):
    # source paths are plans/-prefixed; mint cwd is polish/ (root="."), a
    # fill builder in plans/ passes the same path -- resolve both roots.
    cands = [os.path.join(root, seg_path),
             os.path.join(root, re.sub(r"^plans/", "", seg_path)),
             os.path.join(root, "..", seg_path)]
    fp = next((c for c in cands if os.path.isfile(c)), cands[0])
    try:
        doc = json.load(open(fp))
        segs = doc["segments"] if isinstance(doc, dict) else doc
        return {s["id"]: [p["id"] if isinstance(p, dict) else p for p in s["panels"]]
                for s in segs}
    except Exception:
        return None


def _chain_plans(tid, fill, root, reader=None, depth=3, scopes=None):
    """{segments.json path: via} reached from fill source + depends_on chain;
    scopes[path] = segments that path binds ('*' = whole plan)."""
    plans = {}
    scopes = {} if scopes is None else scopes
    for p in _source_paths(fill):
        if p.endswith("/segments.json"):
            plans.setdefault(p, "fill source")
            scopes.setdefault(p, set()).add("*")
    sf = _field(fill, "segments_file")
    if isinstance(sf, str) and sf.endswith("segments.json"):
        plans.setdefault(sf, "fill segments_file")
        scopes.setdefault(sf, set()).add("*")
    # S1MINT-1555: a story-order depends chain (APPLY-U11 -> STAMP80-U11
    # -> STAMP80-U10 -> ASSEMBLE-U10) reaches the PREVIOUS unit's segment
    # plan; that plan binds its own unit, never this fill's grouping.
    _sc = fill.get("scope") if isinstance(fill.get("scope"), dict) else {}
    _um = re.search(r"(\d+)", str(_sc.get("unit") or "")) or \
        re.search(r"-U(\d+)", str(fill.get("instance_id") or ""))
    fill_unit = int(_um.group(1)) if _um else None

    def _plan_unit(p):
        m = re.search(r"-U(\d+)(?:S\d+)?[-/]", p) or re.search(r"unit-(\d+)", p)
        return int(m.group(1)) if m else None

    frontier, seen = list(_deps(fill)), set()
    for _ in range(depth):
        nxt = []
        for d in frontier:
            if d in seen:
                continue
            seen.add(d)
            fm = _read_inst(root, d, reader)
            if not fm:
                continue
            for p in _source_paths(fm):
                if p.endswith("/segments.json"):
                    pu = _plan_unit(p)
                    if fill_unit is not None and pu is not None and pu != fill_unit:
                        continue
                    plans.setdefault(p, f"chain {d}")
                    sm = re.search(r"-U\d+(S\d+)\b", d)
                    # a segment-scoped producer (…-U6S1-…) only binds its own
                    # segment's grouping (mint_queue_gate "material only" rule)
                    scopes.setdefault(p, set()).add(sm.group(1) if sm else "*")
            for x in (fm.get("depends_on_instances") or []):
                if isinstance(x, str):
                    nxt.append(x)
        frontier = nxt
    return plans


def chain_errors(tid, fill, root=".", reader=None):
    iid = fill.get("instance_id")
    errs = []
    scopes = {}
    plans = _chain_plans(tid, fill, root, reader, scopes=scopes)
    parsed = {p: _plan_of(root, p) for p in plans}
    known = {p: v for p, v in parsed.items() if v}
    paths = sorted(known)
    for i, a in enumerate(paths):
        for b in paths[i + 1:]:
            pa, pb = known[a], known[b]
            sa, sb = scopes.get(a, {"*"}), scopes.get(b, {"*"})
            if "*" in sa and "*" in sb:      # both bind the whole plan
                segs = set(pa) | set(pb)
            elif "*" in sa:                    # b binds only its own segments
                segs = sb - {"*"}
            elif "*" in sb:
                segs = sa - {"*"}
            else:                              # two scoped pins conflict only where they overlap
                segs = sa & sb
            diff = sorted(s for s in segs if pa.get(s) != pb.get(s))
            if diff:
                errs.append(f"{iid}: two segment plans in one input chain disagree (A-138): "
                            f"{a} ({plans[a]}) vs {b} ({plans[b]}) differ at "
                            f"{diff} -- mint every input from one "
                            f"producer chain (MINTGATE b)")
    if tid == "PDF-ASSEMBLE":
        import mint_queue_gate as g

        class LocalTree:
            error = None

            def lookup(self, p):
                return ("blob", "local") if os.path.isfile(os.path.join(root, p)) else None

            def read(self, p):
                fp = os.path.join(root, p)
                return open(fp, "rb").read() if os.path.isfile(fp) else None
        for e in g._assemble_plan_errors(tid, iid, fill, LocalTree()):
            if "not pinned in source" in e or "plan mismatch" in e or "cover" in e \
                    or "superseded" in e or "segment_ids" in e:
                errs.append(e + " (MINTGATE b)")
    return list(dict.fromkeys(errs))


ALLOWED_FONT_PREFIX = "PatrickHand"   # STANDARDS V44 caption_font PatrickHand-Regular (FONT-0110)


def banned_fonts(root="."):
    import font_pin_check as fpc
    leg = os.path.join(root, "plans", "job_types", "pdf", "PDF-LEGIBILITY.md")
    return fpc.banned_default(leg) if os.path.isfile(leg) else None


def pdf_fonts(path):
    try:
        out = subprocess.run(["pdffonts", path], capture_output=True, text=True,
                             timeout=60).stdout
    except Exception:
        return None
    rows = [l for l in out.splitlines()[2:] if l.strip()]
    return sorted({l.split()[0].split("+")[-1] for l in rows})


def banned_pdf_errors(tid, fill, root=".", banned=None, fonts_of=pdf_fonts, reader=None):
    if tid not in PDF_CONSUMERS:
        return []
    iid = fill.get("instance_id")
    banned = banned if banned is not None else banned_fonts(root)
    banned = list(banned or [])   # GATE4-1415: the V44 allow-list below applies even with no ban list
    outs = _outputs(fill)
    cands = [p for p in _source_paths(fill) if p.lower().endswith(".pdf")]
    for k in PDF_KEYS:
        v = _field(fill, k)
        if isinstance(v, str) and v.lower().endswith(".pdf"):
            cands.append(v)
    honest = (tid in HONEST_FAIL_OK and str(_field(fill, "expected_verdict") or "").upper() == "FAIL"
              and str(_field(fill, "expected_verdict_reason") or "").strip())
    errs = []
    deps = {d: _read_inst(root, d, reader) for d in _deps(fill)}
    for p in dict.fromkeys(cands):
        if p in outs:
            continue
        fp = os.path.join(root, p)
        if not os.path.isfile(fp):
            # MINTGATE-1311 fail-closed: Noema mintall1251 (4a999af3b) minted 8
            # STAMP80 copies U8-U11 on DejaVuSans/Helvetica PDFs that this gate
            # refuses on a tree holding the bytes -- on the minting tree the
            # pinned PDF was absent (or unreadable), so (c) silently skipped.
            # Absent is allowed only for mint-ahead: a depends_on producer that
            # writes this path and is not DONE yet. A DONE producer means the
            # bytes exist in git: sync them, then mint.
            prods = [d for d, fm in deps.items() if fm and _matches(p, {
                str(x) for k in ("target_files", "may_create_paths")
                for x in (fm.get(k) or []) if isinstance(fm.get(k), list)})]
            pending = [d for d in prods if str((deps[d] or {}).get("lifecycle") or "") != "DONE"]
            if not pending:
                errs.append(f"{iid}: pinned PDF {p} absent on the minting tree"
                            + (f" though its producer {prods} is DONE" if prods else " and no pending producer writes it")
                            + " -- font cannot be verified; sync the PDF bytes and re-mint (MINTGATE c fail-closed)")
            continue
        fonts = fonts_of(fp)
        if fonts is None:
            errs.append(f"{iid}: pinned PDF {p} fonts unreadable (pdffonts missing or failed) -- "
                        f"font cannot be verified; install poppler-utils / repair the PDF and re-mint "
                        f"(MINTGATE c fail-closed)")
            continue
        # GATE4-1415: V44 allow-list, fail closed -- any font that is not PatrickHand* is refused
        # (raster pages with no fonts pass); the ban list alone let new sans faces through.
        hit = sorted(set(fonts) & set(banned) | {x for x in fonts if not str(x).startswith(ALLOWED_FONT_PREFIX)})
        if hit and not honest:
            errs.append(f"{iid}: pinned PDF {p} uses {hit}, banned by PDF-LEGIBILITY default-sans "
                        f"set (V5) -- every downstream legibility pass fails by construction; "
                        f"rebuild the PDF on standards caption_font (V44) first"
                        + (", or declare expected_verdict: FAIL + expected_verdict_reason for an "
                           "honest-fail round (D31)" if tid in HONEST_FAIL_OK else "")
                        + " (MINTGATE c)")
    return errs


# ---------------------------------------------------------------- (f) blind input
BLIND_CONSUMERS = ("PDF-FRESH-CHECK",)

def blind_leak_errors(tid, fill, root=".", text_of=None):
    """(f) ENGFIX2-1528: a FRESH-CHECK round must judge a PDF that carries no maker score. The
    ASSEMBLE cover printed the pdfscore pin (score/raw/label/cap) on page 1 of every V44 input, so
    the blind checker saw it. Refuse the mint when any pinned input PDF's text matches
    pdf_fresh_check.MAKER_SCORE_RX; unreadable text fails closed. Absent PDFs are (c)'s to judge."""
    if tid not in BLIND_CONSUMERS:
        return []
    from pdf_fresh_check import maker_score_hits, pdf_text
    text_of = text_of or pdf_text
    iid = fill.get("instance_id"); outs = _outputs(fill); errs = []
    cands = [p for p in _source_paths(fill) if p.lower().endswith(".pdf")]
    for k in PDF_KEYS:
        v = _field(fill, k)
        if isinstance(v, str) and v.lower().endswith(".pdf"): cands.append(v)
    for p in dict.fromkeys(cands):
        fp = os.path.join(root, p)
        if p in outs or not os.path.isfile(fp): continue
        txt = text_of(fp)
        if txt is None:
            errs.append(f"{iid}: pinned PDF {p} text unreadable (pdftotext) -- blindness unprovable (MINTGATE f fail-closed)")
            continue
        hits = maker_score_hits(txt)
        if hits:
            errs.append(f"{iid}: pinned PDF {p} renders a maker score {sorted(set(hits))[:4]} -- a blind FRESH-CHECK "
                        f"would read it; re-assemble without the cover score (PDF-ASSEMBLE v15) and re-mint (MINTGATE f)")
    return errs


# ---------------------------------------------------------------- (d) raise headroom
RAISE_RESERVED = {"fresh_check", "approval"}  # pdf_raise10_check.RESERVED
UNSTAMPED_CAP = 79

def _std_value(root, fill, key):
    """structure-group standard value from the fill's pinned standards file."""
    cands = [p for p in _source_paths(fill) if "STANDARDS" in os.path.basename(p)]
    for k in ("standards", "video_json", "standards_file"):
        v = _field(fill, k)
        if isinstance(v, str) and v.endswith(".json"):
            cands.append(v)
    for p in dict.fromkeys(cands):
        fp = os.path.join(root, p)
        if not os.path.isfile(fp):
            continue
        try:
            d = json.load(open(fp))
        except Exception:
            continue
        d = d.get("standards", d) if isinstance(d, dict) else {}
        groups = d.items() if isinstance(d, dict) else []
        for g, v in sorted(groups, key=lambda kv: kv[0] != "structure"):
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and x.get("key") == key \
                            and isinstance(x.get("value"), (int, float)) \
                            and not isinstance(x.get("value"), bool):
                        return float(x["value"])
    return None

def raise_headroom_errors(tid, fill, root="."):
    if tid != "PDF-RAISE10":
        return []
    iid = fill.get("instance_id")
    cons = _field(fill, "source_consolidation")
    cands = [cons] if isinstance(cons, str) and cons.endswith(".json") else []
    cands += [p for p in _source_paths(fill)
              if re.search(r"consolidation[^/]*\.json$", p)]
    ud = _unit_dir(fill) or ""
    cands.sort(key=lambda p: not (ud and p.startswith(ud + "/")))
    items = None
    doc = None
    for cons in dict.fromkeys(cands):
        if not os.path.isfile(os.path.join(root, cons)):
            continue  # existence is gate (a)'s refusal, not this one's
        try:
            doc = json.load(open(os.path.join(root, cons)))
            got = doc.get("items") if isinstance(doc, dict) else None
        except Exception:
            continue
        if isinstance(got, list) and got:
            items = got
            break
    if items is None:
        return []
    # A-708/A-709: U11/U12 R11/R12 pairs minted, pass2/pass3-approved and
    # claimed on consolidation_v2.json whose items carry no id and whose doc
    # carries no unit -- pdf_raise10_check known_items={None}, so no change
    # line can name a known item and both ravi copies BLOCKED at step 2/3.
    # The shape the score/changes checks consume is a mint-time refusal.
    ids = [i.get("id") for i in items if isinstance(i, dict)]
    shape = []
    if not (isinstance(doc, dict) and isinstance(doc.get("unit"), str)
            and doc["unit"].strip()):
        shape.append("no unit field")
    if len(ids) != len(items) or any(not (isinstance(x, str) and x.strip())
                                     for x in ids):
        shape.append(f"{sum(1 for x in ids if not (isinstance(x, str) and x.strip()))}"
                     f"/{len(items)} items without id")
    elif len(set(ids)) != len(ids):
        shape.append("duplicate item ids")
    if shape:
        return [f"{iid}: source consolidation {cons} is not id+unit-bearing "
                f"({'; '.join(shape)}) -- pdf_raise10_check cannot name its "
                f"items, so the round can only BLOCK; mint an id+unit-bearing "
                f"consolidation version and remint both copies (MINTGATE d)"]
    work = head = 0.0
    for i in items:
        if not isinstance(i, dict) or i.get("id") in RAISE_RESERVED:
            continue
        w, dn = i.get("weight"), i.get("done")
        if isinstance(w, bool) or isinstance(dn, bool) \
                or not isinstance(w, (int, float)) or not isinstance(dn, (int, float)):
            return []  # malformed items are the score check's refusal
        work += w * dn
        head += w * (1 - dn)
    raise_min = _std_value(root, fill, "pdf_raise_min")
    floor = _std_value(root, fill, "pdf_raise_floor")
    errs = []
    if work >= UNSTAMPED_CAP:
        errs.append(f"{iid}: source consolidation {cons} work score {work:.2f} is at/past the "
                    f"unstamped cap {UNSTAMPED_CAP} -- no raise can run; next is "
                    f"PDF-FRESH-CHECK/PDF-STAMP80, not PDF-RAISE10 (MINTGATE d)")
    elif raise_min is not None:
        req = min(raise_min, UNSTAMPED_CAP - work)
        if head < req - 1e-9:
            errs.append(f"{iid}: source consolidation {cons} work score {work:.2f}, non-reserved "
                        f"item headroom {head:.2f} < required rise {req:.2f} (pdf_raise_min "
                        f"{raise_min:g}, headroom to unstamped cap {UNSTAMPED_CAP} is "
                        f"{UNSTAMPED_CAP - work:.2f}) -- the score check can never pass "
                        f"(MINTGATE d)")
    if floor is not None and work < floor:
        errs.append(f"{iid}: source consolidation {cons} work score {work:.2f} below "
                    f"pdf_raise_floor {floor:g} -- a raise cannot fix it; route back to "
                    f"PDF-SEG-DRAFT (MINTGATE d)")
    return errs


# ---------------------------------------------------------------- (e) placeholders
# MINTGATE-1311: the same mintall1251 STAMP80/FINAL100 fills resolved
# legibility_instance/checklist/note (and FINAL100 applied_notes) to
# "...MISSING..." placeholder paths and listed them in target_files, so gate
# (a) read them as the instance's own outputs and passed. A placeholder is not
# an exact named input: name the producer instance in depends_on_instances
# (HELD on it) or wait until it exists.
PLACEHOLDER = re.compile(r"(?:^|[-_/.\s])MISSING(?:[-_/.\s]|$)")


def _walk_strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from _walk_strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from _walk_strings(x)


def placeholder_errors(tid, fill):
    iid = fill.get("instance_id")
    hits = []
    for k in ("source", "resolve", "depends_on_instances", "target_files", "may_create_paths") + INPUT_KEYS:
        if k in ("source", "resolve", "depends_on_instances", "target_files", "may_create_paths"):
            v = fill.get(k)
        else:
            v = _field(fill, k)
        for x in _walk_strings(v):
            if PLACEHOLDER.search(x):
                hits.append(f"{k}={x}")
    if not hits:
        return []
    return [f"{iid}: placeholder input(s) {sorted(set(hits))[:6]} -- a MISSING placeholder is not an exact "
            f"named input; name the producer instance in depends_on_instances and hold on it, or mint "
            f"when the input exists (MINTGATE e)"]


# ---------------------------------------------------------------- segment fill (A-439)
def segment_order(root, seg_path):
    """Ordered segment ids of a segments.json, or None if unreadable."""
    # source paths are plans/-prefixed; mint cwd is polish/ (root="."), a
    # fill builder in plans/ passes the same path -- resolve both roots.
    cands = [os.path.join(root, seg_path),
             os.path.join(root, re.sub(r"^plans/", "", seg_path)),
             os.path.join(root, "..", seg_path)]
    fp = next((c for c in cands if os.path.isfile(c)), cands[0])
    try:
        doc = json.load(open(fp))
        segs = doc["segments"] if isinstance(doc, dict) else doc
        ids = [s["id"] if isinstance(s, dict) else s for s in segs]
        return ids if ids and all(isinstance(x, str) and x for x in ids) else None
    except Exception:
        return None


def derive_segment_fields(root, seg_path, segment_id):
    """(segment_index, prev_segment) derived from segments.json order.

    The one derivation (A-439): fill builders import this instead of
    hand-filling; segment_fill_errors refuses any fill that disagrees.
    prev_segment is 'none' at index 1 (PDF-SEG-CONTEXT fill contract).
    Returns None when the plan or segment cannot be read."""
    order = segment_order(root, seg_path)
    if not order or segment_id not in order:
        return None
    i = order.index(segment_id)
    return (i + 1, order[i - 1] if i else "none")


def segment_fill_errors(tid, fill, root="."):
    """(f) A-439: segment_index/prev_segment must be the segments.json-derived
    values for the fill's segment; a hand-filled mismatch refuses at mint."""
    idx, prev = _field(fill, "segment_index"), _field(fill, "prev_segment")
    if idx is None and prev is None:
        return []
    iid = fill.get("instance_id")
    scope = fill.get("scope") if isinstance(fill.get("scope"), dict) else {}
    seg = scope.get("segment") or _field(fill, "segment") or _field(fill, "segment_id")
    if not seg:
        m = re.search(r"-U\d+(S\d+)\b", str(iid or ""))
        seg = m.group(1) if m else None
    if not seg:
        return [f"{iid}: fill carries segment_index={idx!r}/prev_segment={prev!r} but names no "
                f"segment (scope.segment) -- derived values cannot be checked (MINTGATE f, A-439)"]
    plans = [p for p in _source_paths(fill) if p.endswith("/segments.json")]
    sf = _field(fill, "segments_file")
    if isinstance(sf, str) and sf.endswith("segments.json") and sf not in plans:
        plans.append(sf)
    if not plans:
        return [f"{iid}: fill carries segment_index={idx!r}/prev_segment={prev!r} for {seg} but pins "
                f"no segments.json in source -- derive from the pinned plan, never hand-fill "
                f"(MINTGATE f, A-439)"]
    errs = []
    for plan in plans:
        derived = derive_segment_fields(root, plan, seg)
        if derived is None:
            errs.append(f"{iid}: segment {seg} not derivable from {plan} (unreadable plan or segment "
                        f"absent) -- segment_index/prev_segment unverifiable (MINTGATE f, A-439)")
            continue
        want_idx, want_prev = derived
        try:
            got_idx = int(idx) if idx is not None else None
        except (TypeError, ValueError):
            got_idx = idx
        got_prev = "none" if prev in (None, "") else str(prev)
        if got_idx != want_idx or got_prev != want_prev:
            errs.append(f"{iid}: segment fill mismatch for {seg}: fill segment_index={idx!r} "
                        f"prev_segment={prev!r}, derived from {plan} order segment_index={want_idx} "
                        f"prev_segment={want_prev} -- derive, never hand-fill (MINTGATE f, A-439)")
    return errs

# MINTGATE g (CHAINRT-2211, 2026-12-17): a sha a blind check later binds must
# be a full git (40 hex) or sha256 (64 hex) digest at mint. A truncated,
# padded or 63-char value seals CLAIMABLE and only BLOCKs on a lane (U12
# FRESH R101 report). Checked: keys `sha`, `*_sha`, `sha256*`, source dicts
# {"sha": ..} and source strings `<path> @<sha>`.
_SHA_OK = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_SHA_GATE = True  # selftest legacy fixtures (placeholder shas "x") predate gate g; it is tested on its own


def _is_sha_key(k):
    k = str(k)
    return k == "sha" or k.endswith("_sha") or k.startswith("sha256")


def sha_shape_errors(tid, fill):
    # scoped like the other MINTGATE checks: PDF-chain types only (the
    # engine selftest's generic T-* fixtures carry placeholder shas).
    if not str(tid).startswith("PDF-"):
        return []
    errs = []
    def chk(where, v):
        if isinstance(v, str) and not _SHA_OK.fullmatch(v.strip()):
            errs.append(f"MINTGATE g: {tid} {where} sha {v[:16]!r}... is {len(v.strip())} chars, not exactly 40 or 64 lowercase hex — refill from the file bytes")
    for k, v in (fill or {}).items():
        if _is_sha_key(k):
            chk(k, v)
    src = (fill or {}).get("source")
    for i, item in enumerate(src if isinstance(src, list) else []):
        if isinstance(item, dict):
            if "sha" in item:
                chk(f"source[{i}]", item.get("sha"))
        elif isinstance(item, str) and "@" in item:
            chk(f"source[{i}]", item.rsplit("@", 1)[1].strip())
    return errs


# MINTGATE h (mint-mix batch 2026-12-19): clone fills kept the template
# unit's identity fills and pass-1 mint critique waved them clean; only
# pass-2 caught unit_num=9/pdfscore.py 9 on a U11 round, input_space
# naming dead/nonexistent upstream + another unit's sha, an objective
# plan_row version disagreeing with plan_row, and evidence citing an
# older asset sha. Bind every identity fill to this instance at mint.
_DEAD_LIFECYCLES = ("INVALIDATED", "KILLED", "REJECTED", "CANCELLED")
_INST_ID_RX = re.compile(
    r"\b((?:PDF|OPS|ASSET)-[A-Z0-9]+(?:-[A-Z0-9]+)*-(?:ravi|noema|pool)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)\b")


def _resolve_local(root, p):
    for c in (os.path.join(root, str(p)),
              os.path.join(root, re.sub(r"^plans/", "", str(p))),
              os.path.join(root, "..", str(p)), str(p)):
        if os.path.isfile(c):
            return c
    return None


def _sha256_file(fp):
    return hashlib.sha256(open(fp, "rb").read()).hexdigest()


def fill_identity_errors(tid, fill, root=".", reader=None):
    """(h) identity fills must name THIS instance/unit/input, never the
    clone template's. Pure fill checks + local file/instance reads."""
    iid = fill.get("instance_id")
    errs = []

    def err(msg):
        errs.append(f"{iid}: {msg} (MINTGATE h, mint-mix identity)")

    # --- unit identity: scope.unit / unit / instance_id must agree, and
    # unit_num + pdfscore.py <n> must equal it.
    units = {}
    sc = fill.get("scope") if isinstance(fill.get("scope"), dict) else {}
    for label, v in (("scope.unit", sc.get("unit")), ("unit", _field(fill, "unit"))):
        m = re.fullmatch(r"unit-(\d{1,2})", str(v or ""))
        if m:
            units[label] = int(m.group(1))
    m = re.search(r"-U(\d{1,2})(?:T|S\d+|-|$)", str(iid or ""))
    if m:
        units["instance_id"] = int(m.group(1))
    if len(set(units.values())) > 1:
        err(f"unit identity disagrees {units} -- one instance, one unit")
    unit = next(iter(units.values())) if units else None
    un = _field(fill, "unit_num")
    if un is not None and str(un).strip() != "":
        try:
            un_i = int(un)
        except (TypeError, ValueError):
            un_i = None
        if unit is None:
            err(f"unit_num={un!r} but no scope.unit/unit/instance unit to bind it to")
        elif un_i != unit:
            err(f"unit_num={un!r} != unit-{unit:02d} ({units}) -- stale clone fill")
    for d in fill.get("deliverables") or []:
        if not isinstance(d, dict):
            continue
        for n in re.findall(r"pdfscore\.py\s+(\d{1,2})\b", str(d.get("check") or "")):
            if unit is not None and int(n) != unit:
                err(f"deliverable check pdfscore.py {n} != unit-{unit:02d} -- stale clone fill")

    # --- input_space: named upstream instances must exist, be non-dead,
    # and agree with depends_on (same type named there = same instance);
    # sha tokens must match a pin this instance carries.
    ispace = str(_field(fill, "input_space") or "")
    if ispace:
        deps = _deps(fill)
        dep_types = {}
        for d in deps:
            dfm = _read_inst(root, d, reader) or {}
            if dfm.get("type_id"):
                dep_types.setdefault(str(dfm["type_id"]), set()).add(d)
        for ref in sorted(set(_INST_ID_RX.findall(ispace))):
            if ref == iid:
                continue
            rfm = _read_inst(root, ref, reader)
            if rfm is None:
                err(f"input_space names nonexistent upstream {ref}")
                continue
            if str(rfm.get("lifecycle") or "") in _DEAD_LIFECYCLES:
                err(f"input_space names {rfm.get('lifecycle')} upstream {ref}")
            rt = str(rfm.get("type_id") or "")
            if rt in dep_types and ref not in dep_types[rt]:
                err(f"input_space upstream {ref} contradicts depends_on {sorted(dep_types[rt])}")
        pins = set()
        for k, v in fill.items():
            if isinstance(v, str) and _is_sha_key(k) and re.fullmatch(r"[0-9a-f]{40,64}", v.strip()):
                pins.add(v.strip())
        for s in fill.get("source") or []:
            sha = s.get("sha") if isinstance(s, dict) else (
                s.rpartition("@")[2].strip() if isinstance(s, str) and "@" in s else "")
            if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40,64}", sha.strip()):
                pins.add(sha.strip())
        if pins:
            for tok in re.findall(r"\b[0-9a-f]{8,64}\b", ispace.lower()):
                if any(c.isdigit() for c in tok) and any(c in "abcdef" for c in tok) \
                        and not any(p.startswith(tok) for p in pins):
                    err(f"input_space names sha {tok[:12]} matching no pin in this instance "
                        f"(stale clone-fill descriptive sha)")

    # --- plan_row / objective / asset version must be one identity.
    plan_row = str(_field(fill, "plan_row") or "").strip()
    objective = str(fill.get("objective") or "")
    if plan_row and objective and plan_row not in objective:
        err(f"objective does not carry plan_row {plan_row} verbatim "
            f"(objective version/identity disagrees with plan_row)")
    asset_path = str(_field(fill, "asset_path") or "")
    mv = re.search(r"STORYBOARD-V(\d+)", plan_row)
    ma = re.search(r"storyboard-v(\d+)", asset_path)
    if mv and ma and mv.group(1) != ma.group(1):
        err(f"plan_row storyboard V{mv.group(1)} != asset_path storyboard-v{ma.group(1)}")

    # --- evidence/pdf shas recompute from current files; evidence that
    # cites the asset with a sha256 must cite the CURRENT asset sha.
    ev_path = str(_field(fill, "evidence_path") or "")
    ev_sha = str(_field(fill, "evidence_sha") or "").strip()
    ev_file = _resolve_local(root, ev_path) if ev_path else None
    if ev_path and re.fullmatch(r"[0-9a-f]{64}", ev_sha):
        if ev_file is None:
            err(f"evidence_path {ev_path} not found -- evidence_sha unverifiable")
        elif _sha256_file(ev_file) != ev_sha:
            err(f"evidence_sha does not recompute from current {ev_path}")
    pdf_path = str(_field(fill, "pdf_path") or asset_path or "")
    pdf_sha = str(_field(fill, "pdf_sha") or "").strip()
    pdf_file = _resolve_local(root, pdf_path) if pdf_path else None
    cur_pdf_sha = _sha256_file(pdf_file) if pdf_file else None
    if pdf_path and re.fullmatch(r"[0-9a-f]{64}", pdf_sha):
        if pdf_file is None:
            err(f"pdf_path {pdf_path} not found -- pdf_sha unverifiable")
        elif cur_pdf_sha != pdf_sha:
            err(f"pdf_sha does not recompute from current {pdf_path}")
    if ev_file and asset_path and cur_pdf_sha:
        base = os.path.basename(asset_path)
        for line in open(ev_file, encoding="utf-8", errors="replace"):
            if asset_path in line or base in line:
                for tok in re.findall(r"sha256[:\s]+([0-9a-f]{8,64})", line.lower()):
                    if not cur_pdf_sha.startswith(tok):
                        err(f"evidence {ev_path} cites {base} sha256 {tok[:12]} "
                            f"!= current asset sha256 {cur_pdf_sha[:12]} -- "
                            f"evidence does not prove the pinned asset")
    return errs


def errors(tid, fill, root=".", reader=None, banned=None, fonts_of=pdf_fonts, text_of=None):
    # Real job tree only (cwd = polish root with the type catalog); engine
    # selftest fixtures mint fake plans/... sources in temp dirs.
    if not os.path.isfile(os.path.join(root, REAL_TREE_MARKER)):
        return []
    # (f) A-439 segment derivation binds every run_kind (production
    # SEG-CONTEXT hand-fills too); (h) identity fills likewise -- a stale
    # unit_num/input_space/evidence sha is wrong in production too.
    # The rest of MINTGATE is test-only.
    seg = segment_fill_errors(tid, fill, root)
    ident = fill_identity_errors(tid, fill, root, reader)
    # (i) C473: remake of a pinned existing asset refuses at mint.
    try:
        import asset_reuse_gate as _arg
        _reg = os.path.join(root, "plans", "context", "assets",
                            "registry.json")
        reuse = _arg.remake_errors(fill, [_reg]) \
            if os.path.isfile(_reg) else []
    except Exception as e:  # gate broken = refuse, never silently mint
        reuse = [f"C473 asset_reuse_gate failed to run: {e}"]
    if str(fill.get("run_kind") or "") != "test":
        return list(dict.fromkeys(seg + ident + reuse))
    return list(dict.fromkeys(
        seg + ident + reuse
        + input_exists_errors(tid, fill, root, reader)
        + chain_errors(tid, fill, root, reader)
        + banned_pdf_errors(tid, fill, root, banned, fonts_of, reader)
        + blind_leak_errors(tid, fill, root, text_of)
        + raise_headroom_errors(tid, fill, root)
        + placeholder_errors(tid, fill)
        + (sha_shape_errors(tid, fill) if _SHA_GATE else [])))



# ---------------------------------------------------------------- submit path
# Layer contract (Hadi 2026-12-15 23:57, TEMPLATE §3/§7): a WORKER's submit record
# lives in plans/job_instances/<instance_id>.files/submit.md; lead inboxes are
# lead-to-lead only. 65 worker-role types still carry
# plans/hq/<lead_inbox>/<instance_id>-submit.md in their deliverables/target_files
# (check_types W-LAYER front-matter flag), which is how
# hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md got written. Mint rewrites
# that one path to the contract path in every field of the instance (target_files,
# may_create_paths, deliverable path AND check string, resolve, top-level strings),
# then refuses any target still under plans/hq/inbox_* for a worker-role type.
# Lead-role types (STAMP80, FINAL100, OPS-TLDR ...) keep their inbox notes.
WORKER_LANES = ("builder", "condenser", "reviewer")
INBOX_RX = re.compile(r"plans/hq/inbox_[A-Za-z0-9_-]+/")


def contract_submit(iid):
    return f"plans/job_instances/{iid}.files/submit.md"


def remap_submit(fm, lane):
    """Rewrite plans/hq/inbox_*/<iid>-submit.md -> contract path, in place.
    Returns the number of strings changed. Worker-role lanes only."""
    if lane not in WORKER_LANES:
        return 0
    iid = str(fm.get("instance_id") or "")
    if not iid:
        return 0
    rx = re.compile(r"plans/hq/inbox_[A-Za-z0-9_-]+/" + re.escape(iid) + r"-submit\.md")
    new = contract_submit(iid)
    n = 0

    def fix(v):
        nonlocal n
        if isinstance(v, str):
            out = rx.sub(new, v)
            if out != v:
                n += 1
            return out
        if isinstance(v, list):
            return [fix(x) for x in v]
        if isinstance(v, dict):
            return {k: fix(x) for k, x in v.items()}
        return v
    for k in list(fm):
        if k in ("source", "depends_on_instances", "objective"):
            continue  # inputs/prose: another instance's note is not this one's target
        fm[k] = fix(fm[k])
    return n


def inbox_target_errors(fm, lane):
    if lane not in WORKER_LANES:
        return []
    iid = fm.get("instance_id")
    bad = []
    for k in ("target_files", "may_create_paths"):
        for x in fm.get(k) or []:
            if isinstance(x, str) and INBOX_RX.search(x):
                bad.append(x)
    for d in fm.get("deliverables") or []:
        if isinstance(d, dict) and not d.get("input") and INBOX_RX.search(str(d.get("path") or "")):   # input:true = reads another instance's note (RAISE10 legibility_note)
            bad.append(str(d.get("path")))
    return [f"{iid}: worker-role ({lane}) target under a lead inbox: {b} -- the submit record "
            f"belongs in {contract_submit(iid)}; lead inboxes are lead-to-lead only (MINTGATE layer)"
            for b in dict.fromkeys(bad)]

def selftest():
    global _SHA_GATE
    import tempfile
    d = tempfile.mkdtemp()
    _SHA_GATE = False

    def W(p, s):
        fp = os.path.join(d, p)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp, "w").write(s)
        return p

    def R(p):  # minimal front-matter reader: JSON body after '---json\n'
        return json.load(open(p)), ""

    def inst(iid, fm):
        W(f"plans/job_instances/{iid}.md", json.dumps(dict(fm, instance_id=iid)))
    ok, bad = 0, []

    def t(name, cond):
        nonlocal ok
        if cond:
            ok += 1
        else:
            bad.append(name)
    W(REAL_TREE_MARKER, "# marker")
    t("m0 no real-tree marker -> gate inert (engine fixtures)",
      errors("PDF-RAISE10", dict(run_kind="test", instance_id="Z", source=[{"path": "plans/nope.md"}]), tempfile.mkdtemp(), R) == [])
    ud = "plans/context/units/unit-10"
    W(f"{ud}/consolidation_v2.json", "{}")
    pdf10 = W("plans/job_instances/A-U10/unit-10.pdf", "%PDF")
    W("plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md", "item 1: fix it")
    base = dict(run_kind="test", side="ravi", target_files=["plans/job_instances/X.md"])
    # (a) RAISE10 on U10 with no feedback: real shape of PDF-RAISE10-U10-ravi-R1
    f = dict(base, instance_id="PDF-RAISE10-U10-ravi-R1", unit_dir=ud,
             source=[{"path": pdf10, "sha": "x"}, {"path": f"{ud}/consolidation_v2.json", "sha": "y"}])
    e = errors("PDF-RAISE10", f, d, R, banned=[], fonts_of=lambda p: [])
    t("a1 RAISE10 U10 pre-stamp, unit has no feedback: mints (RAISEFB)", not any("Hadi feedback" in x for x in e))
    W(f"{ud}/HADI_FEEDBACK_20261217-1300.md", "item 2: tighten")
    t("a1b RAISE10 unit has feedback not pinned: refused", any("not pinned" in x for x in errors("PDF-RAISE10", f, d, R, banned=[], fonts_of=lambda p: [])))
    os.remove(os.path.join(d, ud, "HADI_FEEDBACK_20261217-1300.md"))
    fa = dict(f, instance_id="PDF-APPLY-U10-ravi-R1")
    t("a1c APPLY U10 no feedback still refused", any("Hadi feedback" in x for x in errors("PDF-APPLY", fa, d, R, banned=[], fonts_of=lambda p: [])))
    f6 = dict(f, instance_id="PDF-RAISE10-U6-ravi-R1", unit_dir="plans/context/units/unit-06",
              source=f["source"] + [{"path": "plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md", "sha": "z"}])
    t("a2 RAISE10 U6 with feedback mints", errors("PDF-RAISE10", f6, d, R, banned=[], fonts_of=lambda p: []) == [])
    W("plans/context/units/unit-07/HADI_FEEDBACK_empty.md", "")
    f7 = dict(f6, instance_id="PDF-RAISE10-U7-ravi-R1", unit_dir="plans/context/units/unit-07",
              source=f["source"] + [{"path": "plans/context/units/unit-07/HADI_FEEDBACK_empty.md", "sha": "z"}])
    t("a3 empty feedback file refused", any("Hadi feedback" in x for x in errors("PDF-RAISE10", f7, d, R, banned=[], fonts_of=lambda p: [])))
    fm = dict(base, instance_id="PDF-FRESH-CHECK-U9-ravi-R1", source=[{"path": "plans/job_instances/NOPE/unit-09.pdf", "sha": "x"}])
    t("a4 absent input refused", any("input absent" in x for x in errors("PDF-FRESH-CHECK", fm, d, R, banned=[], fonts_of=lambda p: [])))
    inst("PDF-ASSEMBLE-U9-ravi-R1", {"type_id": "PDF-ASSEMBLE", "target_files": ["plans/job_instances/NOPE/unit-09.pdf"]})
    fm2 = dict(fm, depends_on_instances=["PDF-ASSEMBLE-U9-ravi-R1"])
    t("a5 absent input with named producer mints", errors("PDF-FRESH-CHECK", fm2, d, R, banned=[], fonts_of=lambda p: []) == [])
    inst("PDF-STAMP80-U8-ravi-R1", {"type_id": "PDF-STAMP80", "target_files": []})
    fa = dict(base, instance_id="PDF-APPLY-U8-ravi-R1", unit_dir="plans/context/units/unit-08",
              depends_on_instances=["PDF-STAMP80-U8-ravi-R1"], source=[])
    t("a6 APPLY held on STAMP80 producer mints", errors("PDF-APPLY", fa, d, R, banned=[], fonts_of=lambda p: []) == [])
    t("a7 production mint not gated", errors("PDF-RAISE10", dict(f, run_kind="production"), d, R, banned=[], fonts_of=lambda p: []) == [])
    # (b) two plans in one chain disagree (U6 shape: S3=P6,P7 vs S3=P6 / S4=P7..)
    W("plans/job_instances/SEG-N/segments.json", json.dumps({"segments": [
        {"id": "S1", "panels": ["P1"]}, {"id": "S3", "panels": ["P6", "P7"]}]}))
    W("plans/job_instances/SEG-R/segments.json", json.dumps({"segments": [
        {"id": "S1", "panels": ["P1"]}, {"id": "S3", "panels": ["P6"]}, {"id": "S4", "panels": ["P7"]}]}))
    inst("IMG-R", {"type_id": "PDF-SEG-IMAGE", "source": [{"path": "plans/job_instances/SEG-R/segments.json"}]})
    fb = dict(base, instance_id="PDF-FRESH-CHECK-U6-ravi-R9",
              source=[{"path": "plans/job_instances/SEG-N/segments.json", "sha": "a"}],
              depends_on_instances=["IMG-R"])
    t("b1 mixed producer chains refused", any("disagree" in x for x in errors("PDF-FRESH-CHECK", fb, d, R, banned=[], fonts_of=lambda p: [])))
    inst("DRAFT-U6S1-x", {"type_id": "PDF-SEG-DRAFT", "source": [{"path": "plans/job_instances/SEG-N/segments.json"}]})
    fb4 = dict(base, instance_id="PDF-LEGIBILITY-U6-ravi-R11",
               source=[{"path": "plans/job_instances/SEG-R/segments.json", "sha": "a"}],
               depends_on_instances=["DRAFT-U6S1-x"])
    t("b4 segment-scoped chain pin with identical grouping is provenance, mints",
      errors("PDF-LEGIBILITY", fb4, d, R, banned=[], fonts_of=lambda p: []) == [])
    inst("DRAFT-U6S3-x", {"type_id": "PDF-SEG-DRAFT", "source": [{"path": "plans/job_instances/SEG-N/segments.json"}]})
    fb5 = dict(fb4, instance_id="PDF-LEGIBILITY-U6-ravi-R12", depends_on_instances=["DRAFT-U6S1-x", "DRAFT-U6S3-x"])
    t("b5 segment-scoped chain pin with differing grouping (S3) refused",
      any("disagree" in x for x in errors("PDF-LEGIBILITY", fb5, d, R, banned=[], fonts_of=lambda p: [])))
    t("a8 unit parsed from scope 'unit-10' form", _unit_dir({"scope": {"unit": "unit-10"}}) == "plans/context/units/unit-10")
    fb2 = dict(fb, source=[{"path": "plans/job_instances/SEG-R/segments.json", "sha": "a"}])
    t("b2 one producer chain mints", errors("PDF-FRESH-CHECK", fb2, d, R, banned=[], fonts_of=lambda p: []) == [])
    # b6 S1MINT-1555: story-order chain reaches previous unit's plan
    # (APPLY-U11 -> STAMP80-U11 -> STAMP80-U10 -> ASSEMBLE-U10 plan);
    # other-unit plan must not bind this unit's grouping, same-unit must.
    W("plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json", json.dumps({"segments": [
        {"id": "S1", "panels": ["PX"]}]}))
    W("plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json", json.dumps({"segments": [
        {"id": "S1", "panels": ["P1"]}]}))
    inst("PDF-ASSEMBLE-U10-ravi-REG5", {"type_id": "PDF-ASSEMBLE",
         "source": [{"path": "plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json"}]})
    inst("PDF-STAMP80-U10-ravi-R5", {"type_id": "PDF-STAMP80",
         "depends_on_instances": ["PDF-ASSEMBLE-U10-ravi-REG5"]})
    inst("PDF-STAMP80-U11-ravi-R6", {"type_id": "PDF-STAMP80",
         "depends_on_instances": ["PDF-STAMP80-U10-ravi-R5"]})
    fb6 = dict(base, instance_id="PDF-APPLY-U11-ravi-R6", scope={"unit": "unit-11"},
               unit_dir="plans/context/units/unit-11",
               source=[{"path": "plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json", "sha": "a"}],
               depends_on_instances=["PDF-STAMP80-U11-ravi-R6"])
    t("b6 story-order other-unit plan does not bind (S1MINT-1555)",
      not any("disagree" in x for x in errors("PDF-APPLY", fb6, d, R, banned=[], fonts_of=lambda p: [])))
    inst("PDF-ASSEMBLE-U11-ravi-REG4", {"type_id": "PDF-ASSEMBLE",
         "source": [{"path": "plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json"}]})
    fb7 = dict(fb6, depends_on_instances=["PDF-ASSEMBLE-U11-ravi-REG4"])
    # same-unit chain instance pinning a plan whose path names U10: the
    # path-unit filter alone would skip it; grouping disagreement via a
    # U11-named second plan must still refuse.
    W("plans/job_instances/PDF-SEGMENT-U11-noema-PROD/segments.json", json.dumps({"segments": [
        {"id": "S1", "panels": ["PZ"]}]}))
    inst("PDF-ASSEMBLE-U11-noema-REG4", {"type_id": "PDF-ASSEMBLE",
         "source": [{"path": "plans/job_instances/PDF-SEGMENT-U11-noema-PROD/segments.json"}]})
    fb7 = dict(fb6, depends_on_instances=["PDF-ASSEMBLE-U11-noema-REG4"])
    t("b7 same-unit differing plan still refused",
      any("disagree" in x for x in errors("PDF-APPLY", fb7, d, R, banned=[], fonts_of=lambda p: [])))
    W("plans/job_instances/IMG-R/pages.json", json.dumps({"segment": "S3", "panel_ids": ["P6"]}))
    fasm = dict(base, instance_id="PDF-ASSEMBLE-U6-ravi-R9", segments_file="plans/job_instances/SEG-N/segments.json",
                pages_files=["plans/job_instances/IMG-R/pages.json"],
                source=[{"path": "plans/job_instances/SEG-N/segments.json", "sha": "a"},
                        {"path": "plans/job_instances/IMG-R/pages.json", "sha": "b"}])
    t("b3 ASSEMBLE plan mismatch refused (mint_queue_gate reused)",
      any("plan mismatch" in x for x in errors("PDF-ASSEMBLE", fasm, d, R, banned=[], fonts_of=lambda p: [])))
    # (c) pinned PDF uses a banned font
    BAN = ["Helvetica", "DejaVuSans"]
    pdf6 = W("plans/job_instances/ASM-U6/unit-06.pdf", "%PDF")
    fc = dict(base, instance_id="PDF-LEGIBILITY-U6-ravi-R9", pdf_file=pdf6, source=[{"path": pdf6, "sha": "q"}])
    dv = lambda p: ["DejaVuSans"]
    t("c1 DejaVuSans PDF refused for LEGIBILITY", any("MINTGATE c" in x for x in errors("PDF-LEGIBILITY", fc, d, R, banned=BAN, fonts_of=dv)))
    t("c2 PatrickHand PDF mints", errors("PDF-LEGIBILITY", fc, d, R, banned=BAN, fonts_of=lambda p: ["PatrickHand-Regular"]) == [])
    t("c3 declared honest-fail LEGIBILITY round mints",
      errors("PDF-LEGIBILITY", dict(fc, expected_verdict="FAIL", expected_verdict_reason="D31 typed-sans measurement"),
             d, R, banned=BAN, fonts_of=dv) == [])
    t("c4 STAMP80 cannot declare honest fail",
      any("MINTGATE c" in x for x in errors("PDF-STAMP80", dict(fc, instance_id="PDF-STAMP80-U6-ravi-R2", expected_verdict="FAIL", expected_verdict_reason="x"), d, R, banned=BAN, fonts_of=dv)))
    t("c5 raster PDF (no fonts, approved U1-U5 shape) mints", errors("PDF-LEGIBILITY", fc, d, R, banned=BAN, fonts_of=lambda p: []) == [])
    fo = dict(base, instance_id="PDF-ASSEMBLE-U6-ravi-R10", pdf_file=pdf6, target_files=[pdf6], source=[])
    t("c6 ASSEMBLE output PDF not checked", banned_pdf_errors("PDF-ASSEMBLE", fo, d, BAN, dv) == [])
    # GATE4-1415: FRESH-CHECK is a PDF consumer (U13 R7 pinned DejaVuSans ASSEMBLE-U13-ravi-R6), and
    # V44 is an allow-list: any non-PatrickHand font refused even off the ban list, fail closed.
    hv = lambda p: ["Helvetica", "Helvetica-Bold"]
    ffr = dict(fc, instance_id="PDF-FRESH-CHECK-U12-ravi-R9")
    t("g1 FRESH-CHECK on Helvetica PDF refused (U12-noema-R1 shape)", any("MINTGATE c" in x for x in errors("PDF-FRESH-CHECK", ffr, d, R, banned=BAN, fonts_of=hv)))
    t("g2 FRESH-CHECK on PatrickHand PDF mints", errors("PDF-FRESH-CHECK", ffr, d, R, banned=BAN, fonts_of=lambda p: ["PatrickHand-Regular"], text_of=lambda p: "scene: S1") == [])
    t("g3 off-ban-list sans refused by V44 allow-list", any("MINTGATE c" in x for x in errors("PDF-LEGIBILITY", fc, d, R, banned=BAN, fonts_of=lambda p: ["NotoSans"])))
    t("g4 allow-list applies with empty ban list", any("MINTGATE c" in x for x in banned_pdf_errors("PDF-LEGIBILITY", fc, d, [], hv)))
    # ENGFIX2-1528 (f): blind FRESH input must not render a maker score (U14 bf53f85a cover shape)
    _lk = lambda p: "Unit 14\nscore: 66.0 raw: 66.0 label: held\u226479 ver: v9\nchanges: visuals not stamped \u2192 cap 79\nscene: S1\n"
    _cl = lambda p: "Unit 14\nscore: withheld (blind input)\nchanges: withheld\ngaps: withheld\nscene: S1\n"
    t("f1 FRESH-CHECK on cover-score PDF refused", any("MINTGATE f" in x for x in blind_leak_errors("PDF-FRESH-CHECK", ffr, d, _lk)))
    t("f2 FRESH-CHECK on withheld-score PDF mints", blind_leak_errors("PDF-FRESH-CHECK", ffr, d, _cl) == [])
    t("f3 unreadable text fails closed", any("fail-closed" in x for x in blind_leak_errors("PDF-FRESH-CHECK", ffr, d, lambda p: None)))
    t("f4 LEGIBILITY not a blind consumer", blind_leak_errors("PDF-LEGIBILITY", fc, d, _lk) == [])
    t("g5 FRESH-CHECK cannot declare honest fail", any("MINTGATE c" in x for x in errors("PDF-FRESH-CHECK", dict(ffr, expected_verdict="FAIL", expected_verdict_reason="x"), d, R, banned=BAN, fonts_of=hv)))
    # submit path: PDF-FRESH-CHECK real shape (reviewer lane)
    fmx = {"instance_id": "PDF-FRESH-CHECK-U6-ravi-R8", "lead_inbox": "inbox_ravi",
           "target_files": ["plans/job_instances/PDF-FRESH-CHECK-U6-ravi-R8/fresh_check_x.md",
                            "plans/hq/inbox_ravi/PDF-FRESH-CHECK-U6-ravi-R8-submit.md"],
           "deliverables": [{"kind": "hq_note", "path": "plans/hq/inbox_ravi/PDF-FRESH-CHECK-U6-ravi-R8-submit.md",
                             "check": "python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_ravi/PDF-FRESH-CHECK-U6-ravi-R8-submit.md --instance PDF-FRESH-CHECK-U6-ravi-R8"}],
           "source": [{"path": "plans/hq/inbox_ravi/PDF-LEGIBILITY-U6-ravi-R10-submit.md"}]}
    t("s1 unremapped worker inbox target refused", len(inbox_target_errors(fmx, "reviewer")) == 1)
    nch = remap_submit(fmx, "reviewer")
    cs = "plans/job_instances/PDF-FRESH-CHECK-U6-ravi-R8.files/submit.md"
    t("s2 remap rewrites target, deliverable path and check", nch == 3 and cs in fmx["target_files"]
      and fmx["deliverables"][0]["path"] == cs and cs in fmx["deliverables"][0]["check"]
      and "inbox_ravi" not in fmx["deliverables"][0]["check"])
    t("s3 after remap no inbox target", inbox_target_errors(fmx, "reviewer") == [])
    t("s4 sources (another instance's note) untouched", fmx["source"][0]["path"].startswith("plans/hq/inbox_ravi/"))
    lead = {"instance_id": "PDF-STAMP80-U6-ravi-R1", "target_files": ["plans/hq/inbox_ravi/PDF-STAMP80-U6-ravi-R1-submit.md"]}
    t("s5 lead-role type keeps inbox note", remap_submit(lead, "lead") == 0 and inbox_target_errors(lead, "lead") == [])
    oth = {"instance_id": "X-1", "target_files": ["plans/hq/inbox_noema/n-9.md"]}
    t("s6 non-submit inbox write by worker refused", len(inbox_target_errors(oth, "builder")) == 1)
    rz = {"instance_id": "PDF-RAISE10-U6-ravi-R3", "target_files": ["plans/hq/inbox_ravi/PDF-RAISE10-U6-ravi-R3-submit.md"],
          "deliverables": [{"kind": "gate", "input": True, "path": "plans/hq/inbox_ravi/PDF-LEGIBILITY-U6-ravi-R9-submit.md", "check": "x"},
                           {"kind": "hq_note", "path": "plans/hq/inbox_ravi/PDF-RAISE10-U6-ravi-R3-submit.md", "check": "y"}]}
    remap_submit(rz, "builder")
    t("s7 input-gate read of another instance's inbox note kept and allowed", rz["deliverables"][0]["path"].startswith("plans/hq/inbox_ravi/PDF-LEGIBILITY")
      and inbox_target_errors(rz, "builder") == [])
    # (d) RAISE10 headroom: U6 R4 shape (work 74.35, headroom 4.65 < raise_min 5
    # pre-A-307 check; item headroom here 3.0 < required 4.65) refused; cap-landing
    # feasible shape and at-cap shape judged by the same arithmetic.
    W("plans/context/STANDARDS.draft.json", json.dumps({"structure": [
        {"key": "pdf_raise_min", "value": 5}, {"key": "pdf_raise_floor", "value": 60}]}))
    def cons_fill(name, items):
        p = W(f"plans/context/units/unit-06/{name}", json.dumps({"unit": "unit-06", "items": items}))
        return dict(f6, source=f["source"] + [
            {"path": "plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md", "sha": "z"},
            {"path": p, "sha": "c"}, {"path": "plans/context/STANDARDS.draft.json", "sha": "s"}])
    dead = cons_fill("consolidation_dead.json", [
        {"id": "comic", "weight": 77.35, "done": 0.9612}, {"id": "fresh_check", "weight": 14, "done": 0.5}])
    # work = 74.35, item headroom = 3.0 < required min(5, 79-74.35)=4.65
    t("d1 infeasible headroom refused", any("MINTGATE d" in x for x in errors("PDF-RAISE10", dead, d, R, banned=[], fonts_of=lambda p: [])))
    capok = cons_fill("consolidation_capok.json", [
        {"id": "comic", "weight": 86, "done": 0.8645}, {"id": "fresh_check", "weight": 14, "done": 0.5}])
    # work = 74.35, item headroom = 11.65 >= required 4.65: final raise to cap mints
    t("d2 cap-landing raise mints", errors("PDF-RAISE10", capok, d, R, banned=[], fonts_of=lambda p: []) == [])
    atcap = cons_fill("consolidation_atcap.json", [
        {"id": "comic", "weight": 86, "done": 0.95}, {"id": "fresh_check", "weight": 14, "done": 0.5}])
    t("d3 at/past cap refused", any("unstamped cap" in x for x in errors("PDF-RAISE10", atcap, d, R, banned=[], fonts_of=lambda p: [])))
    low = cons_fill("consolidation_low.json", [
        {"id": "comic", "weight": 86, "done": 0.5}, {"id": "fresh_check", "weight": 14, "done": 0.5}])
    t("d4 below pdf_raise_floor refused", any("pdf_raise_floor" in x for x in errors("PDF-RAISE10", low, d, R, banned=[], fonts_of=lambda p: [])))
    # A-708/A-709: U11/U12 consolidation_v2 shape -- label-only items, no
    # unit field -- minted and approved clean, then BLOCKED both ravi copies.
    noid = cons_fill("consolidation_noid.json", [
        {"label": "Locked transcript", "weight": 86, "done": 0.8645},
        {"label": "Fresh check", "weight": 14, "done": 0.5}])
    # cons_fill writes unit; strip it to the exact U11/U12 shape
    W("plans/context/units/unit-06/consolidation_noid.json", json.dumps({"items": [
        {"label": "Locked transcript", "weight": 86, "done": 0.8645},
        {"label": "Fresh check", "weight": 14, "done": 0.5}]}))
    t("d5 id-less unit-less consolidation refused",
      any("not id+unit-bearing" in x and "2/2 items without id" in x
          for x in errors("PDF-RAISE10", noid, d, R, banned=[], fonts_of=lambda p: [])))
    dup = cons_fill("consolidation_dupid.json", [
        {"id": "comic", "weight": 86, "done": 0.8645},
        {"id": "comic", "weight": 14, "done": 0.5}])
    t("d6 duplicate item ids refused",
      any("duplicate item ids" in x
          for x in errors("PDF-RAISE10", dup, d, R, banned=[], fonts_of=lambda p: [])))
    # (c fail-closed / e placeholder) MINTGATE-1311: exact Noema mintall1251
    # PDF-STAMP80-U8-noema-R3 shape (4a999af3b): source = DONE ASSEMBLE PDF in
    # DejaVuSans, resolve legibility_* = ...MISSING... placeholders also listed
    # in target_files/may_create_paths, depends_on ASSEMBLE + previous STAMP80.
    inst("PDF-ASSEMBLE-U8-ravi-R5", {"type_id": "PDF-ASSEMBLE", "lifecycle": "DONE",
         "target_files": ["plans/job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"]})
    inst("PDF-STAMP80-U7-noema-R2", {"type_id": "PDF-STAMP80", "lifecycle": "HELD", "target_files": []})
    u8 = "plans/context/units/unit-08"
    pdf8 = "plans/job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"
    W("plans/context/STANDARDS.draft.json", json.dumps({"structure": []}))
    ns = dict(run_kind="test", side="noema", instance_id="PDF-STAMP80-U8-noema-R3",
              source=[{"path": pdf8, "sha": "a87d15c1"}, {"path": "plans/context/STANDARDS.draft.json", "sha": "51d0bd76"}],
              scope={"unit": "unit-08"},
              target_files=[f"{u8}/HADI_PACKET_PDF-STAMP80-U8-noema-R3.md", f"{u8}/STAMPS.md",
                            f"{u8}/legibility_checklist_MISSING.json", f"{u8}/legibility_note_MISSING.md"],
              may_create_paths=[f"{u8}/legibility_checklist_MISSING.json"],
              depends_on_instances=["PDF-ASSEMBLE-U8-ravi-R5", "PDF-STAMP80-U7-noema-R2"],
              resolve={"unit_dir": u8, "unit_pdf": pdf8, "legibility_instance": "MISSING-no-DONE-PDF-LEGIBILITY-for-unit-08-sha",
                       "legibility_checklist": f"{u8}/legibility_checklist_MISSING.json",
                       "legibility_note": f"{u8}/legibility_note_MISSING.md"})
    # e2: PDF absent on minting tree (the bypass), producer DONE -> refused
    e = errors("PDF-STAMP80", ns, d, R, banned=BAN, fonts_of=dv)
    t("e2 Noema STAMP80 U8 shape, PDF absent + producer DONE refused fail-closed", any("fail-closed" in x for x in e))
    t("e5 MISSING placeholders refused", any("MINTGATE e" in x for x in e))
    W(pdf8, "%PDF")
    e = errors("PDF-STAMP80", ns, d, R, banned=BAN, fonts_of=dv)
    t("e1 Noema STAMP80 U8 shape, DejaVuSans PDF present refused (c)", any("MINTGATE c" in x and "DejaVuSans" in x for x in e))
    t("e4 pdffonts unreadable refused fail-closed", any("unreadable" in x for x in
      errors("PDF-STAMP80", ns, d, R, banned=BAN, fonts_of=lambda p: None)))
    clean = dict(ns, target_files=ns["target_files"][:2], may_create_paths=[],
                 depends_on_instances=ns["depends_on_instances"] + ["PDF-LEGIBILITY-U8-noema-R16"],
                 resolve={"unit_dir": u8, "unit_pdf": pdf8, "legibility_instance": "PDF-LEGIBILITY-U8-noema-R16"})
    inst("PDF-LEGIBILITY-U8-noema-R16", {"type_id": "PDF-LEGIBILITY", "lifecycle": "PENDING", "target_files": []})
    t("e6 clean shape (PatrickHand PDF, named LEGIBILITY producer) mints",
      errors("PDF-STAMP80", clean, d, R, banned=BAN, fonts_of=lambda p: ["PatrickHand-Regular"]) == [])
    ahead = dict(clean, instance_id="PDF-STAMP80-U9-noema-R4",
                 source=[{"path": "plans/job_instances/ASM-U9-pending/unit-09.pdf", "sha": "x"}],
                 depends_on_instances=["ASM-U9-pending"], resolve={"unit_dir": "plans/context/units/unit-09"}, scope={"unit": "unit-09"})
    inst("ASM-U9-pending", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE",
         "target_files": ["plans/job_instances/ASM-U9-pending/unit-09.pdf"]})
    t("e3 mint-ahead: absent PDF from a not-yet-DONE producer mints",
      errors("PDF-STAMP80", ahead, d, R, banned=BAN, fonts_of=dv) == [])
    # (f) A-439 segment fill derivation: U9S3 REG7 shape (S3 hand-filled
    # index 2 / prev S1; plan order S1..S5 derives 3 / S2) refused both
    # ways; derived fill mints; production run_kind bound too.
    segplan = W("plans/job_instances/SEG-U9/segments.json", json.dumps(
        {"unit": "unit-09", "segments": [{"id": f"S{i}"} for i in range(1, 6)]}))
    def seg_fill(**kw):
        f0 = dict(run_kind="test", side="ravi", instance_id="PDF-SEG-CONTEXT-U9S3-ravi-REG8",
                  source=[{"path": segplan, "sha": "a"}],
                  scope={"unit": "unit-09", "segment": "S3"},
                  target_files=["plans/job_instances/PDF-SEG-CONTEXT-U9S3-ravi-REG8.md"])
        f0.update(kw); return f0
    t("f0 derive_segment_fields S3 -> (3, S2), S1 -> (1, none)",
      derive_segment_fields(d, segplan, "S3") == (3, "S2")
      and derive_segment_fields(d, segplan, "S1") == (1, "none")
      and derive_segment_fields(d, segplan, "S9") is None)
    t("f1 derived fill mints", errors("PDF-SEG-CONTEXT", seg_fill(segment_index=3, prev_segment="S2"), d, R) == [])
    t("f2 U9S3 REG7 hand-fill (2/S1) refused",
      any("MINTGATE f" in x and "segment_index=3" in x for x in
          errors("PDF-SEG-CONTEXT", seg_fill(segment_index=2, prev_segment="S1"), d, R)))
    t("f3 wrong prev only refused",
      any("MINTGATE f" in x for x in errors("PDF-SEG-CONTEXT", seg_fill(segment_index=3, prev_segment="S1"), d, R)))
    t("f4 production run_kind bound by (f)",
      any("MINTGATE f" in x for x in errors("PDF-SEG-CONTEXT",
          seg_fill(run_kind="production", segment_index=2, prev_segment="S1"), d, R))
      and errors("PDF-SEG-CONTEXT", seg_fill(run_kind="production", segment_index=3, prev_segment="S2"), d, R) == [])
    t("f5 segment fields without pinned segments.json refused",
      any("MINTGATE f" in x for x in errors("PDF-SEG-CONTEXT",
          seg_fill(source=[], segment_index=3, prev_segment="S2"), d, R)))
    t("f6 no segment fields -> (f) inert",
      segment_fill_errors("PDF-SEG-CONTEXT", seg_fill(), d) == [])
    # MINTGATE g planted: the U12 FRESH R101 63-char video_json sha shape
    _SHA_GATE = True
    h64, h40 = "cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d", "8e4172e65e101169d7365445659494c84339a41f"
    good_g = dict(run_kind="test", sha=h64, input_sha=h40, video_json_sha=h64,
                  source=[f"plans/a.pdf @{h64}", {"path": "plans/b.md", "sha": h40}])
    t("g-sha1 full 64/40 hex shas pass", sha_shape_errors("PDF-FRESH-CHECK", good_g) == [])
    t("g-sha2 63-char video_json_sha refused", any("MINTGATE g" in x and "video_json_sha" in x and "63 chars" in x
      for x in sha_shape_errors("PDF-FRESH-CHECK", dict(good_g, video_json_sha=h64[:-1]))))
    t("g-sha3 63-char source @sha refused", any("source[0]" in x for x in
      sha_shape_errors("PDF-FRESH-CHECK", dict(good_g, source=[f"plans/a.pdf @{h64[1:]}"]))))
    t("g-sha4 16-char / uppercase / 65-char refused", all(sha_shape_errors("PDF-X", {"pdf_sha": v}) for v in (h64[:16], h64.upper(), h64 + "0")))
    t("g-sha5 dict source short sha refused", bool(sha_shape_errors("PDF-X", {"source": [{"path": "p", "sha": "x"}]})))
    t("g-sha7 non-PDF-chain type out of scope", sha_shape_errors("T-DECL", {"source": ["plans/a @abc"]}) == [])
    t("g-sha6 wired into errors() for test mints", any("MINTGATE g" in x for x in
      errors("PDF-FRESH-CHECK", dict(good_g, video_json_sha=h64[:-1], target_files=["plans/job_instances/X.md"]), d, R)))
    # MINTGATE h plants: exact mint-mix shapes (2026-12-19).
    _hu = dict(run_kind="test", instance_id="UNIT-PDF-U11-ravi-R8",
               scope={"unit": "unit-11"}, unit="unit-11", unit_num=9,
               deliverables=[{"kind": "file", "path": "x.md",
                              "check": "python3 plans/context/pdfscore.py 9 | true"}])
    t("h1 U11 unit_num=9 + pdfscore.py 9 refused",
      sum("MINTGATE h" in x for x in fill_identity_errors("UNIT-PDF", _hu, d, R)) == 2)
    t("h2 U11 unit_num=11 + pdfscore.py 11 clean",
      fill_identity_errors("UNIT-PDF", dict(_hu, unit_num=11, deliverables=[
          {"kind": "file", "path": "x.md", "check": "python3 plans/context/pdfscore.py 11 | true"}]), d, R) == [])
    inst("PDF-LEGIBILITY-U11-ravi-R23", {"type_id": "PDF-LEGIBILITY", "lifecycle": "DONE"})
    inst("PDF-LEGIBILITY-U9-ravi-R28", {"type_id": "PDF-LEGIBILITY", "lifecycle": "INVALIDATED"})
    _hs = dict(run_kind="test", instance_id="PDF-STAMP80-U11-ravi-R28",
               scope={"unit": "unit-11"}, unit_num="9", sha=h64,
               depends_on_instances=["PDF-LEGIBILITY-U11-ravi-R23"],
               input_space="unit-11 PDF 77d63727fa60 upstream PDF-LEGIBILITY-U11-ravi-R28")
    t("h3 STAMP80 U11 stale unit_num/input_space sha/nonexistent upstream refused",
      sum("MINTGATE h" in x for x in fill_identity_errors("PDF-STAMP80", _hs, d, R)) >= 3)
    t("h4 input_space naming INVALIDATED upstream refused",
      any("INVALIDATED upstream" in x for x in fill_identity_errors(
          "PDF-STAMP80", dict(_hs, unit_num=11,
                              input_space=f"unit-09 PDF {h64[:12]} upstream PDF-LEGIBILITY-U9-ravi-R28",
                              scope={"unit": "unit-09"}, instance_id="PDF-STAMP80-U9-ravi-R27",
                              depends_on_instances=[]), d, R)))
    t("h5 input_space naming depends_on upstream + own sha clean",
      fill_identity_errors("PDF-STAMP80", dict(
          _hs, unit_num=11,
          input_space=f"unit-11 PDF {h64[:12]} upstream PDF-LEGIBILITY-U11-ravi-R23"), d, R) == [])
    _asset = W("plans/context/units/unit-10/unit-10-storyboard-v1.pdf", "%PDF-asset")
    _asha = hashlib.sha256(b"%PDF-asset").hexdigest()
    _ev = W("plans/context/reports/EV-U10.md",
            f"plans/context/units/unit-10/unit-10-storyboard-v1.pdf sha256 {_asha}\n")
    _ha = dict(run_kind="test", instance_id="ASSET-ADOPT-U10T-ravi-R15",
               scope={"unit": "unit-10"}, unit="unit-10",
               plan_row="ADOPT-U10-STORYBOARD-V1-PDF",
               objective="adopt as ADOPT-U10-STORYBOARD-V2-PDF",
               asset_path=_asset, pdf_path=_asset, pdf_sha=_asha,
               evidence_path=_ev, evidence_sha=hashlib.sha256(open(os.path.join(d, _ev), "rb").read()).hexdigest())
    t("h6 objective plan_row V2 vs plan_row V1 refused",
      any("plan_row" in x for x in fill_identity_errors("ASSET-ADOPT", _ha, d, R)))
    t("h7 objective carrying plan_row + matching evidence clean",
      fill_identity_errors("ASSET-ADOPT", dict(
          _ha, objective="adopt as ADOPT-U10-STORYBOARD-V1-PDF"), d, R) == [])
    _ev2 = W("plans/context/reports/EV-U14.md",
             "plans/context/units/unit-10/unit-10-storyboard-v1.pdf sha256 "
             "cf2dc5f6ed03c7080424a5883ecf9165f7d9a01472454d979a0955dc6e4e3189\n")
    t("h8 evidence citing older asset sha refused (U14 shape)",
      any("evidence" in x and "current asset" in x for x in fill_identity_errors(
          "ASSET-ADOPT", dict(_ha, objective="adopt as ADOPT-U10-STORYBOARD-V1-PDF",
                              evidence_path=_ev2,
                              evidence_sha=hashlib.sha256(open(os.path.join(d, _ev2), "rb").read()).hexdigest()), d, R)))
    t("h9 stale evidence_sha refused",
      any("evidence_sha does not recompute" in x for x in fill_identity_errors(
          "ASSET-ADOPT", dict(_ha, objective="adopt as ADOPT-U10-STORYBOARD-V1-PDF",
                              evidence_sha="0" * 64), d, R)))
    t("h10 wired into errors() production too",
      any("MINTGATE h" in x for x in errors(
          "UNIT-PDF", dict(_hu, run_kind="production"), d, R)))
    n = ok + len(bad)
    print(f"mint_input_gate selftest {ok}/{n}" + (f" FAIL {bad}" if bad else ""))
    return 0 if not bad else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        sys.exit(selftest())
    if a[:1] == ["check"] and len(a) == 3:
        e = errors(a[1], json.load(open(a[2])))
        print("\n".join(e) or "OK")
        sys.exit(1 if e else 0)
    print(__doc__)
    sys.exit(2)
