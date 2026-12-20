#!/usr/bin/env python3
"""pdf_fresh_check.py — proof commands for PDF-FRESH-CHECK (video-agnostic; Noema review PDF-FRESH-CHECK r1).

  blind  <instance.md> [--instances-dir plans/job_instances]
      instance names chain_makers (non-empty list: maker_run of every instance that made or edited a PDF sha of
      this unit's raise chain); the list is verified against the job instance registry: every sealed
      PDF-ASSEMBLE / PDF-RAISE10 / PDF-APPLY instance for the same scope.unit must have its maker_run
      in chain_makers, an omission refuses (Noema PDF-FRESH-CHECK r2: completeness was minter-asserted);
      claimed_by / maker_run is none of them; source holds exactly three entries
      (PDF, transcript, standards) and nothing from a RAISE10 list or an earlier fresh check / status.
  report <fresh_check_<sha>.md> --pdf <pdf> --standards <video.json> [--groups transcript,visual,structure]
      the report names the full sha256 of the PDF (`sha256: <64 hex>`); `## Standards` has exactly one line
      `- <id> PASS|FAIL p<n>[,p<n>]: <evidence>` per standard id of the named groups (no unknown id, pages
      inside the PDF), or `- <id> N/A: <why it cannot apply to this PDF>` (v12, A-137: why >= 10 chars,
      no pages; a PASS whose evidence starts with n/a / not applicable refuses, it must be N/A; N/A is refused
      on any id the standards mark must-apply, if the standards file defines such a field (video.json
      defines none today, so none is invented); a standard marked N/A that the PDF visibly carries is the
      reviewer's to catch); `## Panels` has one line `- <panel id> p<n> PASS|FAIL: <what is seen>` per panel, at
      least one panel per page (page 1 is the panel-less cover); panel pages are derived from the
      PDF-ASSEMBLE producer pinned at mint (--panel-map order = panel order, --assemble-record
      expected_pages/panel_count/pdf_sha, visual panels_per_page): page = 2 + index//panels_per_page.
      PDF-SEGMENT segments.json (--panels) is panel identity only, never pages (v10, Noema n-2208:
      segment index as page refused honest U8/U10 reports and would pass wrong U10 pages);
      `## Panels without a visual` is present (list or `none`) and every panel
      listed there is FAIL in `## Panels`.
  status <fresh_status.json> --pdf <pdf> --report <fresh_check_<sha>.md>
      the scorer input pdfscore reads: sha256_checked equals the PDF's full sha256; done is a number 0..1;
      off is a list; off equals the ids marked FAIL in the report (standards + panels), done is the weighted
      PASS share (3 decimals) over PASS|FAIL verdicts only (N/A standards leave numerator and denominator,
      A-137: ~40 inapplicable standards marked PASS "n/a" read a wrong-kind U13 PDF as 0.810 done): each standard verdict weighs structure fresh_standard_weight (missing or
      non-positive = standard_missing, job STOPs), each panel verdict weighs 1, so many easy panel PASSes
      cannot dilute a critical standard FAIL (Noema r2); done 1.0 only with off empty; and when the PDF is the unit's newest
      storyboard, pdfscore reads this exact file (fresh_same_pdf true, not 'unverified').
  direct <direct_score_<sha>.json> --pdf <pdf>
      direct line (2026-12-19): a Hadi-stamped direct PDF has no segments.json /
      panel_map.json / producer instance, so report/status above can never be
      satisfied for it. Its fresh check is the sha-bound scorer evidence
      pdfscore reads: evidence sha256 == PDF sha, nonmaker + blind both present
      with score 0..100, each bound to that sha with a named source file, and
      gates_pass true for both. Anything less refuses (no invented fresh PASS).
      Blind gate (A-560/C178): evidence records chain_makers (non-empty list:
      every maker/editor identity in the PDF's chain) and each scorer records
      its `scorer` identity; a scorer in chain_makers (normalised identity),
      a missing chain/scorer, or nonmaker == blind refuses. pdfscore applies
      the same check, so an in-chain score never counts.
  C479: when the PDF's unit has a HADI_DESCRIPTION.md (unit derived from the
      PDF/report paths, description found beside them or at
      context/units/unit-NN/HADI_DESCRIPTION.md; --description/--unit override),
      the report must end with `## HADI_DESCRIPTION checks`, one
      `- DNN-NN: PASS|FAIL|NOT SHOWN — <evidence>` line per element
      (description_check.py); missing/incomplete checks refuse, and a
      FAIL/NOT SHOWN element enters status `off`/`done` as desc:DNN-NN, so
      fresh PASS (done 1.0) is impossible while Hadi's description is missed.
Exit 0 = pass, 1 = findings. --selftest plants every refusal named in the review plus good cases.
"""
import sys, os, re, json, glob, argparse, hashlib, subprocess, tempfile, shutil, math, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from review_checks import _fold_key_name  # shared identity canonicalisation
import description_check  # C479 scorer-vs-Hadi's-description gate
STD_LINE = re.compile(r"^-\s+(\S+)\s+(PASS|FAIL)\s+(p\d+(?:,\s*p\d+)*)\s*:\s*(\S.*)$")
STD_NA_LINE = re.compile(r"^-\s+(\S+)\s+N/A\s*:\s*(\S.*)$")  # v12 A-137: standards only, no pages
NA_PASS = re.compile(r"^\W*(n\s*/\s*a\b|na\b|not\s+applicable\b|does\s+not\s+apply\b)", re.I)
MUST_APPLY_KEYS = ("must_apply", "must-apply", "mustApply")

# ENGFIX2-1528 blindness leak: PDF-ASSEMBLE (core/pdf/build_unit_pdf.py, type v<=14 step 2) drew the
# pdfscore pin on the cover -- "score: 66.0 raw: 66.0 label: held<=79 ver: v9" and "cap 79" in the
# changes/gaps lines -- so a PDF-FRESH-CHECK worker, which must judge the PDF blind, read the
# maker-side score on page 1 of all eight V44 inputs (U6 430976d4 ... U14 bf53f85a, pdftotext p1
# 2026-12-17 15:40 EST). One rule, shared by the mint gate (mint_input_gate f) and the assembler
# self-check: any of these patterns in the PDF text is a maker score rendered into the PDF.
MAKER_SCORE_RX = re.compile(
    r"\b(?:score|raw)\s*:\s*\d"                    # score: 66.0 / raw: 81.4
    r"|\blabel\s*:\s*\S*\d"                        # label: held<=79
    r"|\bheld\s*(?:\u2264|<=|<)\s*\d"               # held<=79 anywhere
    r"|\bcap\s+\d{2,3}\b"                            # visuals not stamped -> cap 79
    r"|\b\d{1,3}(?:\.\d+)?\s*/\s*(?:100|72)\b",    # 66/100, 66/72
    re.I)


def maker_score_hits(text):
    """Matched maker-score fragments in PDF text (empty list = blind-safe)."""
    return [m.group(0) for m in MAKER_SCORE_RX.finditer(text or "")]


def pdf_text(path, last_page=None):
    """pdftotext of the PDF (first `last_page` pages when given); None when unreadable."""
    cmd = ["pdftotext"] + (["-l", str(last_page)] if last_page else []) + [path, "-"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except Exception:
        return None
    return r.stdout if r.returncode == 0 else None


def must_apply_ids(path):
    """Ids the standards file marks must-apply (v12 A-137). Reads a
    top-level/standards-level list under a must_apply key, or a truthy
    must_apply flag on an entry object. video.json defines neither today:
    the empty set is returned and no list is invented."""
    try:
        d = load_json_strict(path)
    except Exception:
        return set()
    out = set()
    for scope in (d, d.get("standards") if isinstance(d, dict) else None):
        if isinstance(scope, dict):
            for k in MUST_APPLY_KEYS:
                if isinstance(scope.get(k), list):
                    out |= {str(x) for x in scope[k]}
    st = d.get("standards", d) if isinstance(d, dict) else {}
    for g in (st.values() if isinstance(st, dict) else []):
        ents = g.items() if isinstance(g, dict) else \
            [(x.get("id"), x) for x in g if isinstance(x, dict)] if isinstance(g, list) else []
        for sid, e in ents:
            if sid and isinstance(e, dict) and any(e.get(k) is True for k in MUST_APPLY_KEYS):
                out.add(str(sid))
    return out
PANEL_LINE = re.compile(r"^-\s+(\S+)\s+p(\d+)\s+(PASS|FAIL)\s*:\s*(\S.*)$")


def _strict_hook(pairs):
    out = {}
    for k, v in pairs:
        if k in out: raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def load_json_strict(path):
    return json.load(open(path), object_pairs_hook=_strict_hook)


BOUND_FM_KEYS = {"chain_makers", "claimed_by", "maker_run", "source", "scope",
                 "type_id", "lifecycle", "instance_id"}


def norm_id(x):
    """Identity normal form via the shared _fold_key_name (r8: zero-width /
    fullwidth run-1 checked its own chain; r9: combining-mark, en-dash,
    underscore and Cyrillic-homoglyph respellings did too): NFKC/NFKD,
    drop format/zero-width and combining marks, homoglyphs to Latin,
    dash variants and underscore to hyphen, casefold. Cyrillic ghe
    (looks like r) is folded here; the shared map has no ghe entry."""
    return _fold_key_name(str(x).replace("\u0433", "r").replace("\u0413", "r"))


def _canon_unit(x):
    """scope.unit normal form (r9: zero-width unit-07 producer was
    silently skipped): NFKC/NFKD, drop format/combining chars, dash
    variants to hyphen, casefold. Underscore is NOT folded: unit_07
    stays a naming variant that refuses instead of being skipped (r7)."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", str(x or "")))
    s = "".join(c for c in s if unicodedata.category(c) not in ("Cf", "Mn", "Me"))
    for d in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212":
        s = s.replace(d, "-")
    return s.strip().casefold()


def _canon_text(raw):
    """Whole-file text canonicalised for producer detection (r9:
    zero-width type_id key / fullwidth type_id value producers were
    silently skipped): NFKC/NFKD, drop format/combining chars, dash
    variants to hyphen."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", raw or ""))
    s = "".join(c for c in s if unicodedata.category(c) not in ("Cf", "Mn", "Me"))
    for d in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212":
        s = s.replace(d, "-")
    return s


def _norm_key(k):
    return norm_id(k).replace("-", "_")


def fm_of(path):
    """Front matter refusing duplicate YAML keys at any level, capitalised
    repeats of bound keys and indented bound keys (r7: duplicate
    chain_makers last-wins, Claimed_by:/Chain_makers: beside the bound
    keys all passed)."""
    import yaml
    text = open(path).read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m: return {}
    # r9: a second front-matter block after the first (trailing
    # --- claimed_by: run-1 ---) hid a bound identity outside the parsed
    # front matter. A paired --- block in the body refuses, as does an
    # unclosed --- followed by a bound-key line.
    body_lines = text[m.end():].splitlines()
    delims = [i for i, l in enumerate(body_lines) if re.fullmatch(r"---[ \t]*", l)]
    if len(delims) >= 2:
        raise ValueError("second front-matter block in instance file "
                         "(bound identity must not hide outside the parsed front matter)")
    if delims:
        for l in body_lines[delims[0] + 1:]:
            km = re.match(r"^\s*[\"']?([^\s:\"']+)[\"']?\s*:", l)
            if km and _norm_key(km.group(1)) in BOUND_FM_KEYS:
                raise ValueError("second front-matter block in instance file "
                                 f"(unclosed --- carrying bound key {km.group(1)!r})")
    seen = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^(\s*)([A-Za-z_][\w-]*)\s*:", line)
        if not km: continue
        indent, key = km.group(1), km.group(2)
        cf = key.casefold()
        if indent:
            if cf in BOUND_FM_KEYS:
                raise ValueError(f"indented repeat of bound front-matter key {key!r}")
            continue
        if cf in seen:
            raise ValueError(f"duplicate YAML key {key!r} in front matter "
                             f"(first written {seen[cf]!r}; case-insensitive, last-wins refused)")
        seen[cf] = key
        if cf in BOUND_FM_KEYS and key != cf:
            raise ValueError(f"capitalised bound front-matter key {key!r} (bound key is {cf!r})")
    # r8: quoted "Claimed_by":, hyphenated chain-makers: and flow
    # scope {unit: unit-07, Unit: u7} passed the line scan. Walk the YAML
    # node tree: in every mapping, keys equal after casefold/hyphen
    # normalisation are duplicates, and a bound key written any other way
    # (quoted capital, hyphen) refuses.
    def walk(node):
        if isinstance(node, yaml.MappingNode):
            seen_keys = {}
            for key_node, val_node in node.value:
                k = key_node.value if isinstance(key_node, yaml.ScalarNode) else None
                if isinstance(k, str):
                    nk = _norm_key(k)
                    if nk in seen_keys:
                        raise ValueError(f"duplicate YAML key {k!r} in front matter "
                                         f"(first written {seen_keys[nk]!r}; quoted/flow/"
                                         f"case/hyphen variants refuse, last-wins refused)")
                    seen_keys[nk] = k
                    if nk in BOUND_FM_KEYS and k != nk:
                        raise ValueError(f"bound front-matter key written {k!r} "
                                         f"(bound key is {nk!r}; quoted/capitalised/hyphenated refuse)")
                walk(val_node)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)
    walk(yaml.compose(m.group(1)))
    class StrictLoader(yaml.SafeLoader): pass
    def construct_mapping(loader, node, deep=False):
        keys = []
        for key_node, _ in node.value:
            k = loader.construct_object(key_node, deep=deep)
            if k in keys:
                raise ValueError(f"duplicate YAML key {k!r} in front matter")
            keys.append(k)
        return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)
    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    return yaml.load(m.group(1), Loader=StrictLoader) or {}


def sha256(p):
    h = hashlib.sha256(); h.update(open(p, "rb").read()); return h.hexdigest()


def pages(p):
    try:
        out = subprocess.run(["pdfinfo", p], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M); return int(m.group(1)) if m else None
    except Exception:
        return None


def std_weight(path):
    """structure fresh_standard_weight; duplicate entries refuse (r7:
    weight 3-then-999 sealed report and status, first-wins)."""
    d = load_json_strict(path); d = d.get("standards", d) if isinstance(d, dict) else {}
    v = d.get("structure") if isinstance(d, dict) else None
    if v is not None and not (isinstance(v, dict) or
                              (isinstance(v, list) and all(isinstance(x, dict) for x in v))):
        raise ValueError(f"standards group 'structure' is not a group shape (got {v!r}) — job must STOP")
    if isinstance(v, dict):
        hits = [k for k in v if str(k).casefold() == "fresh_standard_weight"]
        if len(hits) > 1:
            raise ValueError(f"duplicate fresh_standard_weight keys {hits} in structure standards")
        return v.get("fresh_standard_weight")
    if isinstance(v, list):
        hits = [x for x in v if isinstance(x, dict)
                and str(x.get("key") or "").casefold() == "fresh_standard_weight"]
        if len(hits) > 1:
            raise ValueError(f"duplicate fresh_standard_weight entries "
                             f"{[x.get('value') for x in hits]} in structure standards")
        if hits and hits[0].get("key") == "fresh_standard_weight":
            return hits[0].get("value")
    return None


def std_ids(path, groups):
    d = load_json_strict(path); d = d.get("standards", d) if isinstance(d, dict) else None
    if not isinstance(d, dict):
        raise ValueError("standards is not an object of groups — job must STOP")
    ids = []
    for g in groups:
        v = d.get(g)
        # r8: transcript "banana" / visual "banana" / transcript 123 sealed
        # with that group's standards never judged (non-list non-dict was
        # silently skipped). A group is a non-empty object or entry list
        # of objects, never a scalar (same shape PDF-SEGMENT proves).
        if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            ids += [str(x["id"]) for x in v if x.get("id")]
        elif isinstance(v, dict) and v:
            # r9: visual {"V7": "banana"} sealed with the standard's
            # definition never read. Dict-form values are entry objects,
            # not banana scalars (structure fresh_standard_weight is the
            # one named numeric entry, validated by std_weight/status).
            bad_vals = [k for k, val in v.items()
                        if not (isinstance(val, dict) and val)
                        and not (g == "structure" and k == "fresh_standard_weight"
                                 and isinstance(val, (int, float))
                                 and not isinstance(val, bool))]
            if bad_vals:
                raise ValueError(f"standards group {g!r} dict-form values for "
                                 f"{bad_vals} are not entry objects "
                                 f"(banana scalar definitions refuse) — job must STOP")
            ids += [str(k) for k in v]
        else:
            raise ValueError(f"standards group {g!r} missing, empty or not a group "
                             f"shape (object/entry list, got {v!r}) — job must STOP")
    return ids


def sections(path):
    out, cur = {}, None
    for l in open(path):
        m = re.match(r"^##\s+(.+?)\s*$", l)
        if m: cur = m.group(1).strip().lower(); out[cur] = []; continue
        if cur is not None and l.strip(): out[cur].append(l.rstrip("\n"))
    return out


_CLAIM_HIST = re.compile(r"->\s*(?:CLAIMED|RUNNING)\b[^\n]*?\bby\s+([A-Za-z0-9][\w.@-]*)")


def _could_be_unit(text, unit):
    """True unless the text names units and none of them is `unit`."""
    m = re.search(r"(\d+)\s*$", str(unit or ""))
    if not m:
        return True
    n = int(m.group(1))
    nums = {int(x) for x in re.findall(r"(?:\bunit[-_ ]?|\bU)0*(\d{1,2})\b", text, re.I)}
    return not nums or n in nums


def claim_identities(ofm):
    """CHAINRT-2211: every identity that ever claimed/ran an instance:
    claimed_by, maker_run and each `->CLAIMED|RUNNING ... by <id>` history
    stamp (a re-claim overwrites claimed_by; history keeps the first maker)."""
    out = []
    for k in ("claimed_by", "maker_run"):
        v = ofm.get(k)
        if isinstance(v, str) and v.strip():
            out.append(v.strip())
    hist = ofm.get("history") or []
    if isinstance(hist, str):
        hist = [hist]
    if isinstance(hist, list):
        for h in hist:
            for m in _CLAIM_HIST.finditer(str(h)):
                out.append(m.group(1))
    return out


def upstream_claimers(fm, reg_dir, limit=200):
    """Walk depends_on_instances recursively in the registry; return
    ({norm_id: identity}, errors). A listed upstream that is missing or
    unreadable refuses: its makers cannot be excluded."""
    makers, errs, seen = {}, [], set()
    todo = list(fm.get("depends_on_instances") or []) if isinstance(fm.get("depends_on_instances"), list) else []
    while todo and len(seen) < limit:
        iid = str(todo.pop(0)).strip()
        if not iid or iid in seen:
            continue
        seen.add(iid)
        fp = os.path.join(reg_dir, iid + ".md")
        if not os.path.isfile(fp):
            errs.append(f"upstream instance {iid} missing from registry {reg_dir}: its makers cannot be excluded")
            continue
        try:
            ofm = fm_of(fp)
        except Exception as e:
            errs.append(f"upstream instance {iid} unreadable ({e}): its makers cannot be excluded")
            continue
        for ident in claim_identities(ofm):
            makers[norm_id(ident)] = ident
        nxt = ofm.get("depends_on_instances")
        if isinstance(nxt, list):
            todo.extend(nxt)
    return makers, errs


def blind(inst, instances_dir=None, minted=None):
    errs = []
    try:
        fm = fm_of(inst)
    except Exception as e:
        return [f"instance front matter refused ({e}): blindness unprovable"]
    chain = fm.get("chain_makers")
    if not isinstance(chain, list) or not chain or not all(isinstance(x, str) and x.strip() for x in chain):
        errs.append("chain_makers missing or empty: the blindness bar cannot be enforced — instance not claimable")
        chain = []
    chain_cf = [norm_id(c) for c in chain]
    if len(set(chain_cf)) != len(chain_cf):
        errs.append(f"chain_makers has duplicate entries {chain} (normalised identity): chain record ambiguous")
    # r8: claimed_by [run-1] / maker_run {run: run-1} sealed via str() of
    # any YAML type; identity fields must be strings, compared normalised
    # (NFKC + zero-width/format stripped + casefold: r7 case, r8 unicode).
    who = set()
    for k in ("claimed_by", "maker_run"):
        v = fm.get(k)
        if v is None or v == "":
            continue
        if not isinstance(v, str):
            errs.append(f"{k} {v!r} is not a string identity: refusing non-string checker identity")
        elif v.strip():
            who.add(v.strip())
    if not who: errs.append("claimed_by/maker_run empty")
    # CHAINRT-2211: chain makers are derived at RUN time (frozen fm list
    # UNION every claim identity of the unit's producers and of the
    # depends_on_instances chain), so a maker claiming upstream after mint
    # is excluded instead of making blind refuse (A-493/A-560, 6 FRESH
    # copies BLOCKED 2026-12-17). The identity check runs after the scan.
    runtime_makers = {}
    # registry completeness: chain_makers must cover every sealed producer of this unit
    unit = str((fm.get("scope") or {}).get("unit") or "").strip() if isinstance(fm.get("scope"), dict) else ""
    reg_dir = instances_dir or os.path.dirname(os.path.abspath(inst))
    if not unit:
        errs.append("scope.unit empty: chain_makers cannot be verified against the instance registry")
    elif not os.path.isdir(reg_dir):
        errs.append(f"instances registry {reg_dir} missing: chain_makers completeness unverifiable")
    else:
        # r5: completeness covered sealed lifecycles only; omitting an
        # unsealed (RUNNING) producer's maker passed. Only dead lifecycles
        # are excluded now.
        dead = {"CANCELLED", "INVALIDATED", "REJECTED", "FAILED", "KILLED"}
        registry = {}  # casefolded maker -> as written
        for f in sorted(os.listdir(reg_dir)):
            if not f.endswith(".md"): continue
            fp = os.path.join(reg_dir, f)
            raw = open(fp, errors="replace").read()
            # r7: type_id pdf-apply lowercase was silently skipped.
            # r8: quoted "type_id": PDF-APPLY was silently skipped too.
            # r9: zero-width type_id key and fullwidth type_id value were
            # silently skipped; detect producers on canonicalised text.
            raw_producer = bool(re.search(
                r"^[\"']?type[-_]?id[\"']?\s*:\s*[\"']?(PDF-ASSEMBLE|PDF-RAISE10|PDF-APPLY)[\"']?\s*$",
                _canon_text(raw), re.M | re.I))
            try: ofm = fm_of(fp)
            except Exception as e:
                # CHAINRT-2211: an unreadable producer of ANOTHER unit
                # (PDF-RAISE10-U10-noema-R8 broken YAML) refused every unit's
                # blind check; refuse only when its text could be this unit's.
                if raw_producer and _could_be_unit(f + "\n" + _canon_text(raw), unit):
                    errs.append(f"registry producer {f} unreadable ({e}): refusing instead of skipping it")
                continue
            if norm_id(ofm.get("type_id") or "") not in ("pdf-assemble", "pdf-raise10", "pdf-apply"):
                if raw_producer:
                    errs.append(f"registry producer {f} front matter unreadable/empty: refusing instead of skipping it")
                continue
            lc = str(ofm.get("lifecycle") or "").strip()
            if lc in dead: continue
            ou_raw = (ofm.get("scope") or {}).get("unit") if isinstance(ofm.get("scope"), dict) else None
            ou = str(ou_raw or "").strip()
            # r9: scope.unit canonicalised (zero-width/fullwidth unit-07
            # counts as this unit's producer, never silently skipped).
            if _canon_unit(ou) != _canon_unit(unit):
                # r6: scope.unit `7` against unit-07 was silently skipped.
                def _unum(x):
                    # r7: u7 / unit_07 naming variants were silently skipped.
                    m = re.fullmatch(r"(?:(?:unit|u)[-_ ]?)?0*(\d+)", str(x).strip(), re.I)
                    return int(m.group(1)) if m else None
                if not ou or (_unum(ou) is not None and _unum(ou) == _unum(unit)):
                    errs.append(f"registry producer {f} scope.unit {ou_raw!r} does not match unit naming {unit!r}: refusing instead of skipping it")
                continue
            maker_v = ofm.get("maker_run") or ofm.get("claimed_by") or ""
            if not isinstance(maker_v, str):
                errs.append(f"registry producer {f} for unit {unit} maker identity {maker_v!r} is not a string: refusing instead of skipping it")
                continue
            maker = maker_v.strip()
            if not maker:
                # A producer that has not run yet (exact pre-run lifecycle,
                # never claimed, never done) has made or edited no sha and
                # has no maker identity chain_makers could name: requiring
                # one made blind unsatisfiable whenever a HELD/ESCALATED/
                # PENDING producer existed for the unit (U6/U11 R12/R8,
                # 2026-12-17). DONE/RUNNING/unknown lifecycles with an
                # empty maker still refuse: a maker exists and is hidden.
                if lc in ("PENDING", "CLAIMABLE", "HELD", "ESCALATED") \
                        and not str(ofm.get("claimed_at") or "").strip() \
                        and not str(ofm.get("done_at") or "").strip():
                    continue
                errs.append(f"registry producer {f} for unit {unit} has empty maker_run and claimed_by: refusing instead of skipping it")
            else:
                registry[norm_id(maker)] = maker
            for ident in claim_identities(ofm):
                registry[norm_id(ident)] = ident
        runtime_makers.update(registry)
    # upstream dependency chain (depends_on_instances, recursive): every
    # claimer of an input the checker would judge is a maker of that input.
    dep_makers, dep_errs = upstream_claimers(fm, reg_dir)
    errs.extend(dep_errs)
    runtime_makers.update(dep_makers)
    eff_cf = set(chain_cf) | set(runtime_makers)
    hit = sorted(w for w in who if norm_id(w) in eff_cf)
    if hit:
        late = sorted(w for w in hit if norm_id(w) not in set(chain_cf))
        errs.append(f"checker {hit} made or edited a sha of this raise chain (identity normalised: NFKC/NFKD, zero-width/combining stripped, homoglyph/dash/underscore folded, case-insensitive)"
                    + (f"; {late} derived at run time from upstream claim history (not in mint-time chain_makers)" if late else ""))
    src = fm.get("source")
    if not isinstance(src, list) or len(src) != 3:
        errs.append(f"source must be exactly [PDF, transcript, standards], got {src!r}")
    else:
        # pipeline-next0735: the judged PDF itself is legitimately named
        # unit-<NN>-raise10-<side>-r<N>.pdf (FRESH-CHECK U6 R49 pair: ravi copy
        # BLOCKED by construction, noema seal same shape) -- producer name in
        # the judged .pdf filename is not a score/list leak (objective already
        # names the RAISE10-raised PDF; cover score is blind-checked in the
        # PDF text). Exempt only the raise10 token, only in a .pdf source;
        # a raise10 list (.md/.json), fresh_check/status, consolidation or
        # pdfscore source still leaks, .pdf or not.
        def _leak63(s):
            _path = str(s).split("@")[0].strip()
            _txt = re.sub(r"raise10", "", str(s), flags=re.I) if _path.lower().endswith(".pdf") else str(s)
            return re.search(r"RAISE10|fresh_check|fresh_status|consolidation|pdfscore", _txt, re.I)
        bad = [s for s in src if _leak63(s)]
        if bad: errs.append(f"source leaks non-blind inputs {bad}")
        # r6: source [banana@x, potato@y, evil@z] passed; bind to minted paths+shas.
        if not minted or len(minted) != 3:
            errs.append("minted pdf/transcript/video_json paths+shas not supplied: source binding unprovable")
        else:
            want = [f"{path} @{sha}" for path, sha in minted]
            got_src = [re.sub(r"\s+", " ", str(x)).strip() for x in src]
            if got_src != want:
                errs.append(f"source {got_src} != minted [pdf, transcript, video_json] {want}")
            # r7: minted shas banana/potato/evil matching source passed;
            # hash the actual pdf/transcript/video_json files.
            for label, (path, sha) in zip(("pdf", "transcript", "video_json"), minted):
                if not re.fullmatch(r"[0-9a-f]{64}", str(sha)):
                    errs.append(f"minted {label} sha {sha!r} is not a full sha256: refusing unhashed binding")
                elif not os.path.isfile(path):
                    errs.append(f"minted {label} file {path} missing: sha binding unprovable")
                elif sha256(path) != sha:
                    errs.append(f"minted {label} sha {sha} != actual sha256 of {path} (hash mismatch)")
    return errs


def expected_panels(path):
    """Expected panel list from the segments/consolidation producer (r5:
    invented banana/potato one-panel-per-page reports passed). JSON
    {"panels": [{"id", "page"}]} / [{"id"}] / ["P1", ...], or text lines
    "P1 p1" / "P1". Returns {id: page-or-None}."""
    text = open(path).read()
    out = {}
    if text.strip()[:1] in ("{", "["):
        # r7: duplicate segments keys (banana first, real last) passed via
        # plain json.loads last-wins; strict parse, no text fallback.
        try:
            d = json.loads(text, object_pairs_hook=_strict_hook)
        except ValueError as e:
            raise ValueError(f"panel list JSON refused (duplicate keys refuse): {e}")
    else:
        d = None
    if d is not None:
        # PDF-SEGMENT segments.json: panel IDENTITY only (v10). A segment is
        # not a page: ASSEMBLE lays panels out cover + panels_per_page grid,
        # so page truth comes from assemble_pages() below, never from here.
        # r8: extra winner/evil/page-99/verdict keys, numeric panel ids and
        # missing unit/transcript_sha all passed. Exact key sets as
        # PDF-SEGMENT names them, string ids, no surrounding whitespace.
        if isinstance(d, dict) and "segments" in d:
            if set(d) != {"transcript_sha", "unit", "segments"}:
                raise ValueError(f"segments.json top-level keys {sorted(d)} != exact shape "
                                 f"transcript_sha/unit/segments")
            for k in ("transcript_sha", "unit"):
                if not isinstance(d[k], str) or not d[k].strip() or d[k] != d[k].strip():
                    raise ValueError(f"segments.json {k} {d[k]!r} is not a non-empty string")
            if not isinstance(d["segments"], list) or not d["segments"]:
                raise ValueError("segments.json segments is not a non-empty list")
            for si, seg in enumerate(d["segments"], 1):
                if not isinstance(seg, dict):
                    raise ValueError(f"segments.json segment {si} is not an object")
                if not {"id", "beats", "panels"} <= set(seg) <= {"id", "beats", "panels", "consolidations"}:
                    raise ValueError(f"segments.json segment {si} keys {sorted(seg)} != exact shape "
                                     f"id/beats/panels[/consolidations]")
                if not isinstance(seg["id"], str) or not seg["id"].strip() or seg["id"] != seg["id"].strip():
                    raise ValueError(f"segments.json segment {si} id {seg['id']!r} is not a string id")
                if not isinstance(seg["beats"], list) or not all(isinstance(b, str) for b in seg["beats"]):
                    raise ValueError(f"segments.json segment {si} beats is not a list of beat ids")
                if not isinstance(seg["panels"], list) or not seg["panels"]:
                    raise ValueError(f"segments.json segment {si} has no panels list")
                for c in seg.get("consolidations", []):
                    if not isinstance(c, dict) or set(c) != {"panel", "beats", "why"}:
                        raise ValueError(f"segments.json segment {si} consolidation {c!r} keys != panel/beats/why")
                for r in seg["panels"]:
                    if not isinstance(r, dict) or set(r) != {"id", "beats"}:
                        raise ValueError(f"segments.json panel row {r!r} keys != exact shape id/beats")
                    if not isinstance(r["id"], str) or not r["id"].strip() or r["id"] != r["id"].strip():
                        raise ValueError(f"segments.json panel id {r['id']!r} is not a string id")
                    if not isinstance(r["beats"], list) or not all(isinstance(b, str) for b in r["beats"]):
                        raise ValueError(f"segments.json panel {r['id']} beats is not a list of beat ids")
                    pid = r["id"]
                    if pid in out: raise ValueError(f"duplicate panel id {pid} in panel list")
                    out[pid] = None  # identity only; page from ASSEMBLE panel_map
            if not out: raise ValueError("panel list is empty")
            return out
        rows = d.get("panels") if isinstance(d, dict) else d
        if not isinstance(rows, list):
            raise ValueError("panel list JSON is not a list / {panels: [...]} / segments.json")
        for r in rows:
            if isinstance(r, dict) and r.get("id"):
                pg = r.get("page")
                if pg is not None and (isinstance(pg, bool) or not isinstance(pg, int) or pg < 1):
                    raise ValueError(f"panel {r['id']} page {pg!r} is not a positive integer")
                if not isinstance(r["id"], str):
                    raise ValueError(f"panel id {r['id']!r} is not a string id")
                pid = r["id"]
                if pid in out: raise ValueError(f"duplicate panel id {pid} in panel list")
                out[pid] = pg
            elif isinstance(r, str) and r.strip():
                if r.strip() in out: raise ValueError(f"duplicate panel id {r.strip()} in panel list")
                out[r.strip()] = None
            else:
                raise ValueError(f"panel list row {r!r} has no id")
    else:
        for ln in text.splitlines():
            m = re.match(r"^-?\s*(\S+)(?:\s+p(\d+))?\s*$", ln.strip())
            if ln.strip() and m:
                pg = int(m.group(2)) if m.group(2) else None
                if pg is not None and pg < 1:
                    raise ValueError(f"panel {m.group(1)} page {pg} is not a positive integer")
                if m.group(1) in out: raise ValueError(f"duplicate panel id {m.group(1)} in panel list")
                out[m.group(1)] = pg
            elif ln.strip():
                raise ValueError(f"panel list line {ln!r} is not '<id> [p<n>]'")
    if not out:
        raise ValueError("panel list is empty")
    return out


def panels_per_page(stdp):
    """visual panels_per_page from standards; exactly one positive int
    (missing/duplicate/banana refuses, same discipline as std_weight)."""
    d = load_json_strict(stdp); d = d.get("standards", d) if isinstance(d, dict) else {}
    v = d.get("visual") if isinstance(d, dict) else None
    if v is not None and not (isinstance(v, dict) or
                              (isinstance(v, list) and all(isinstance(x, dict) for x in v))):
        raise ValueError(f"standards group 'visual' is not a group shape (got {v!r}) — job must STOP")
    hits = []
    if isinstance(v, dict):
        hits = [e.get("value") for e in v.values()
                if isinstance(e, dict) and str(e.get("key") or "").casefold() == "panels_per_page"]
    elif isinstance(v, list):
        hits = [x.get("value") for x in v
                if str(x.get("key") or "").casefold() == "panels_per_page"]
    if len(hits) != 1:
        raise ValueError(f"visual panels_per_page entries {hits} != exactly one — job must STOP")
    ppp = hits[0]
    if isinstance(ppp, bool) or not isinstance(ppp, int) or ppp < 1:
        raise ValueError(f"visual panels_per_page {ppp!r} is not a positive integer — job must STOP")
    return ppp


def assemble_pages(panel_map_file, record_file, stdp, pdf):
    """Expected panel pages from the ASSEMBLE producer (v10, Noema n-2208):
    panel_map.json {panel_id: content_sha256} in PDF order + record.txt
    (pdf_sha/panel_count/expected_pages, each exactly once) + visual
    panels_per_page. Cover is page 1 (panel-less); page = 2 + index//ppp.
    Returns {panel_id: page}; any inconsistency refuses."""
    pm = load_json_strict(panel_map_file)
    if not isinstance(pm, dict) or not pm:
        raise ValueError("ASSEMBLE panel_map is not a non-empty {panel_id: content_sha256} object")
    for pid, h in pm.items():
        if not isinstance(pid, str) or not pid.strip() or pid != pid.strip():
            raise ValueError(f"ASSEMBLE panel_map panel id {pid!r} is not a string id")
        if not isinstance(h, str) or not re.fullmatch(r"[0-9a-f]{64}", h):
            raise ValueError(f"ASSEMBLE panel_map {pid} value is not a content sha256")
    rec = {}
    for ln in open(record_file).read().splitlines():
        m = re.match(r"^(pdf_sha|panel_count|expected_pages):[ \t]+(\S+)[ \t]*$", ln)
        if m:
            if m.group(1) in rec:
                raise ValueError(f"ASSEMBLE record {m.group(1)} present more than once")
            rec[m.group(1)] = m.group(2)
    for k in ("pdf_sha", "panel_count", "expected_pages"):
        if k not in rec:
            raise ValueError(f"ASSEMBLE record has no {k} line")
    if rec["pdf_sha"] != sha256(pdf):
        raise ValueError("ASSEMBLE record pdf_sha != judged PDF sha256 (panel_map is for another PDF)")
    if not rec["panel_count"].isdigit() or int(rec["panel_count"]) != len(pm):
        raise ValueError(f"ASSEMBLE record panel_count {rec['panel_count']} != panel_map panels {len(pm)}")
    ppp = panels_per_page(stdp)
    want_pages = 1 + -(-len(pm) // ppp)
    if not rec["expected_pages"].isdigit() or int(rec["expected_pages"]) != want_pages:
        raise ValueError(f"ASSEMBLE record expected_pages {rec['expected_pages']} != cover + "
                         f"ceil({len(pm)}/{ppp}) = {want_pages}")
    n = pages(pdf)
    if n is not None and int(rec["expected_pages"]) != n:
        raise ValueError(f"ASSEMBLE record expected_pages {rec['expected_pages']} != PDF pages {n}")
    return {pid: 2 + i // ppp for i, pid in enumerate(pm)}


def parse_report(path, pdf, stdp, groups, panels_file=None, panels_sha=None,
                 panel_map_file=None, panel_map_sha=None,
                 record_file=None, record_sha=None, description=None, unit=None):
    errs = []; verdicts = {}
    text = open(path).read(); n = pages(pdf)
    if n is None: return ["PDF page count unreadable (pdfinfo)"], verdicts
    sha = sha256(pdf)
    sha_lines = re.findall(r"^sha256:.*$", text, re.M)
    first = text.splitlines()[0].strip() if text.splitlines() else ""
    if len(sha_lines) != 1 or first != f"sha256: {sha}":
        errs.append("report sha256 must be exactly one line, first, naming the judged PDF's full sha256")
    heads = [h.strip().lower() for h in re.findall(r"^##\s+(.+?)\s*$", text, re.M)]
    for h in ("standards", "panels", "panels without a visual"):
        if heads.count(h) > 1:
            errs.append(f"duplicate ## {h} section ({heads.count(h)}): later section must not hide earlier FAILs")
    # r7: extra ## Banana section with contradictory FAILs and prose before
    # Standards passed; exact shape only, in order, exact case.
    exact_heads = [h.strip() for h in re.findall(r"^##\s+(.+?)\s*$", text, re.M)]
    # C479: a unit with HADI_DESCRIPTION.md must carry per-element checks
    # as the final section; auto-derived from paths so minted report
    # commands refuse a structure-only verdict with no new flag.
    desc_path = description_check.find_description([pdf, path], explicit=description, unit=unit)
    if description and not desc_path:
        errs.append(f"HADI_DESCRIPTION: --description {description!r} unreadable/missing")
    want_heads = ["Standards", "Panels", "Panels without a visual"] + \
        (["HADI_DESCRIPTION checks"] if desc_path else [])
    if exact_heads != want_heads:
        errs.append(f"report sections {exact_heads} != exact shape {want_heads} "
                    f"(extra, missing, duplicate, reordered or capitalised sections refuse)")
    state = None
    for i, l in enumerate(text.splitlines()):
        if i == 0 or not l.strip(): continue
        hm = re.match(r"^##\s+(.+?)\s*$", l)
        if hm:
            state = hm.group(1).strip() if hm.group(1).strip() in want_heads else "extra"
            continue
        if state is None:
            errs.append(f"prose outside exact report shape before ## Standards: {l.strip()[:60]}")
    sec = sections(path)
    try:
        ids = std_ids(stdp, groups)
    except Exception as e:
        errs.append(f"standards unreadable (duplicate JSON keys refuse): {e}"); ids = []
    try:
        std_weight(stdp)  # duplicate fresh_standard_weight refuses in report too (r7)
    except Exception as e:
        errs.append(f"standards refused: {e}")
    dup_ids = sorted({i for i in ids if ids.count(i) > 1})
    if dup_ids: errs.append(f"duplicate standard ids across groups {dup_ids}: one verdict cannot cover two groups")
    if not ids: errs.append(f"standards: no ids in groups {groups} — job must STOP")
    got = {}
    must = must_apply_ids(stdp)
    for l in sec.get("standards", []):
        na = STD_NA_LINE.match(l)
        if na:
            sid, why = na.group(1), na.group(2).strip()
            if len(why) < 10:
                errs.append(f"standard {sid} N/A: why under 10 chars (say why it cannot apply to this PDF)")
            if re.search(r"(?<![A-Za-z])p\d+", why):
                errs.append(f"standard {sid} N/A carries pages: N/A names no page (a judged page means PASS|FAIL)")
            if sid in must:
                errs.append(f"standard {sid} is must-apply in the standards file: N/A refused, judge it PASS|FAIL")
            if sid in got: errs.append(f"standard {sid} has two verdicts")
            if sid not in ids: errs.append(f"standard {sid} is not in groups {groups}")
            got[sid] = "N/A"; continue
        m = STD_LINE.match(l)
        if not m: errs.append(f"standards line not '- <id> PASS|FAIL p<n>: evidence' or '- <id> N/A: why': {l[:60]}"); continue
        sid, v, pg = m.group(1), m.group(2), [int(x) for x in re.findall(r"\d+", m.group(3))]
        if v == "PASS" and NA_PASS.match(m.group(4)):
            errs.append(f"standard {sid}: PASS with n/a / not-applicable evidence refused; write '- {sid} N/A: <why>' "
                        f"(A-137: n/a-as-PASS inflates done)")
        if len({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", l.split(":",1)[1])}) < 3:
            errs.append(f"standard {sid}: evidence under 3 distinct words (substance floor; truth of the words is reviewer-only)")
        if sid in got: errs.append(f"standard {sid} has two verdicts")
        if sid not in ids: errs.append(f"standard {sid} is not in groups {groups}")
        if any(p < 1 or p > n for p in pg): errs.append(f"standard {sid}: page outside 1..{n}")
        got[sid] = v
    miss = [i for i in ids if i not in got]
    if miss: errs.append(f"standards without a verdict: {miss}")
    panels, pp, panel_pages = {}, set(), {}
    for l in sec.get("panels", []):
        if re.match(r"^-\s+\S+(\s+p\d+)?\s+N/A\b", l):
            errs.append(f"panel line uses N/A: panels are PASS|FAIL only (a panel without a visual is FAIL): {l[:60]}"); continue
        m = PANEL_LINE.match(l)
        if not m: errs.append(f"panel line not '- <id> p<n> PASS|FAIL: what is seen': {l[:60]}"); continue
        pid, pg, v = m.group(1), int(m.group(2)), m.group(3)
        if len({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", l.split(":",1)[1])}) < 3:
            errs.append(f"panel {pid}: description under 3 distinct words (substance floor; truth of the words is reviewer-only)")
        if pid in panels: errs.append(f"panel {pid} described twice")
        if pg < 1 or pg > n: errs.append(f"panel {pid}: page {pg} outside 1..{n}")
        panels[pid] = v; pp.add(pg); panel_pages[pid] = pg
    if not panels: errs.append("no panel lines in ## Panels")
    cover_only = False
    if panels_file:
        if not panels_sha:
            errs.append("panel list sha pin not supplied (--panels-sha): invented panel_list unprovable")
        elif not os.path.isfile(panels_file) or sha256(panels_file) != panels_sha:
            errs.append("panel list sha != pinned segments_sha (PDF-SEGMENT segments.json)")
        try:
            want_panels = expected_panels(panels_file)
        except (OSError, ValueError) as ex:
            errs.append(f"expected panel list unreadable: {ex}"); want_panels = None
        if want_panels is not None and panel_map_file:
            # v10: pages from the ASSEMBLE producer; segments = identity.
            for label, f, pin in (("panel_map", panel_map_file, panel_map_sha),
                                  ("assemble record", record_file, record_sha)):
                if not f or not pin:
                    errs.append(f"{label} pin not supplied (--{label.replace(' ', '-')}/"
                                f"--{label.replace(' ', '-')}-sha): page truth unprovable")
                elif not os.path.isfile(f) or sha256(f) != pin:
                    errs.append(f"{label} sha != pinned sha (PDF-ASSEMBLE producer)")
            try:
                want_panels = assemble_pages(panel_map_file, record_file, stdp, pdf) \
                    if panel_map_file and record_file else want_panels
            except (OSError, ValueError) as ex:
                errs.append(f"ASSEMBLE panel pages unreadable: {ex}"); want_panels = None
            cover_only = want_panels is not None
        elif want_panels is not None and any(pg is None for pg in want_panels.values()):
            errs.append("panel list carries identity without pages and no ASSEMBLE "
                        "panel_map pin supplied (--panel-map/--assemble-record): "
                        "segment index is not a page (v10)")
            want_panels = None
        if want_panels is not None:
            if set(panels) != set(want_panels):
                errs.append(f"panel ids {sorted(panels)} != expected panel list "
                            f"{sorted(want_panels)} (segments/consolidation producer)")
            for pid, pg in want_panels.items():
                if pg is not None and pid in panel_pages and panel_pages[pid] != pg:
                    errs.append(f"panel {pid}: page {panel_pages[pid]} != expected page {pg} "
                                f"(ASSEMBLE panel_map order, cover p1)")
    nop = [p for p in range(2 if cover_only else 1, n + 1) if p not in pp]
    if panels and nop: errs.append(f"pages with no panel described: {nop}")
    if "panels without a visual" not in sec:
        errs.append("section '## Panels without a visual' missing")
    else:
        entries = [l.strip() for l in sec["panels without a visual"]]
        nones = [e for e in entries if e.lower() in ("none", "- none")]
        # r7: none plus P3 listed together passed.
        if nones and len(entries) > 1:
            errs.append(f"panels without a visual lists none plus {entries}: none-plus-list contradiction refuses")
        seen_novis = set()
        for e in entries:
            if e.lower() in ("none", "- none"): continue
            m = re.fullmatch(r"-\s+(\S+)", e)
            if not m:
                errs.append(f"panels-without-a-visual line not '- <panel id>' or 'none': {e[:60]}"); continue
            pid = m.group(1)
            if pid in seen_novis: errs.append(f"panel without visual {pid} listed twice")
            seen_novis.add(pid)
            if pid not in panels: errs.append(f"panel without visual {pid} is not a described panel")
            elif panels[pid] != "FAIL": errs.append(f"panel {pid} has no visual but is marked PASS")
    desc_verdicts = {}
    if desc_path:
        try:
            desc_text = open(desc_path).read()
        except OSError as e:
            errs.append(f"HADI_DESCRIPTION: {desc_path} unreadable: {e}"); desc_text = None
        if desc_text is not None:
            for f in description_check.check(desc_text, text):
                errs.append(f"HADI_DESCRIPTION ({os.path.basename(os.path.dirname(desc_path))}): {f}")
            # FAIL/NOT SHOWN elements are FAIL verdicts: they enter status
            # off/done, so fresh PASS cannot ride over a missed description.
            for eid, v, _ev in description_check.CHECK.findall(text):
                desc_verdicts[f"desc:{eid}"] = "PASS" if v == "PASS" else "FAIL"
    verdicts = {**{f"std:{k}": v for k, v in got.items()},
                **{f"panel:{k}": v for k, v in panels.items()}, **desc_verdicts}
    return errs, verdicts


def report(path, pdf, stdp, groups, panels_file=None, panels_sha=None,
           panel_map_file=None, panel_map_sha=None, record_file=None, record_sha=None,
           description=None, unit=None):
    return parse_report(path, pdf, stdp, groups, panels_file, panels_sha,
                        panel_map_file, panel_map_sha, record_file, record_sha,
                        description, unit)[0]


def status(path, pdf, rep, stdp=None, groups=None, panels_file=None, panels_sha=None,
           panel_map_file=None, panel_map_sha=None, record_file=None, record_sha=None,
           description=None, unit=None):
    errs = []
    try: st = load_json_strict(path)
    except Exception as e: return [f"fresh_status unreadable (duplicate JSON keys refuse): {e}"]
    if not isinstance(st, dict): return ["fresh_status not an object"]
    extra_keys = sorted(set(st) - {"sha256_checked", "done", "off"})
    if extra_keys: errs.append(f"fresh_status unknown keys {extra_keys} (shape is sha256_checked/done/off)")
    sha = sha256(pdf)
    if st.get("sha256_checked") != sha: errs.append("sha256_checked is not the full sha256 of the judged PDF")
    d = st.get("done")
    if isinstance(d, bool) or not isinstance(d, (int, float)) or not 0 <= d <= 1:
        errs.append(f"done {d!r} is not a number 0..1"); d = None
    off = st.get("off")
    if not isinstance(off, list): errs.append("off is not a list"); off = None
    if stdp:
        rerr, v = parse_report(rep, pdf, stdp, groups or ["transcript", "visual", "structure"],
                               panels_file, panels_sha, panel_map_file, panel_map_sha,
                               record_file, record_sha, description, unit)
        try:
            w = std_weight(stdp)
        except Exception as e:
            errs.append(f"standards refused: {e}"); w = None
        if rerr: errs.append(f"report fails its own check ({len(rerr)} findings: {'; '.join(rerr[:3])}): status cannot be derived")
        elif v:
            fails = sorted(k for k, x in v.items() if x == "FAIL")
            if isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or w <= 0:
                errs.append(f"standard_missing: structure fresh_standard_weight={w!r} (positive number required) — job must STOP")
            else:
                judged = {k: x for k, x in v.items() if x in ("PASS", "FAIL")}  # v12 A-137: N/A out of both
                tot = sum(w if k.startswith("std:") else 1 for k in judged)
                share = round(sum((w if k.startswith("std:") else 1) for k, x in judged.items() if x == "PASS") / tot, 3) if tot else 0.0
                if d is not None and abs(d - share) > 1e-6:
                    errs.append(f"done {d} != weighted PASS share {share} (standard weight {w}, panel weight 1)")
            if off is not None and sorted(map(str, off)) != fails: errs.append(f"off {sorted(map(str, off))} != report FAILs {fails}")
    # pdfscore reads this exact file when the PDF is the newest storyboard
    ud = os.path.dirname(os.path.abspath(pdf))
    sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "context")))
    try:
        import pdfscore
        pdfs = sorted(glob.glob(os.path.join(ud, "*storyboard-v*.pdf")), key=pdfscore._vk)
        m = re.search(r"unit-(\d+)$", ud)
        if pdfs and os.path.abspath(pdfs[-1]) == os.path.abspath(pdf) and m and glob.glob(os.path.join(ud, "consolidation*.json")):
            fs = sorted(glob.glob(os.path.join(ud, "fresh_status*.json")), key=lambda p: (os.path.getmtime(p), pdfscore._vk(p)))
            if not fs or os.path.abspath(fs[-1]) != os.path.abspath(path): errs.append("pdfscore would read another fresh_status file (not the newest)")
            try:
                r = pdfscore.score_unit(int(m.group(1)), os.path.dirname(ud))
            except Exception as e:
                r = {"fresh": f"pdfscore crashed: {type(e).__name__}"}
            if r.get("fresh_same_pdf") is not True or "unverified" in str(r.get("fresh")):
                errs.append(f"pdfscore does not take this check for this sha (fresh {r.get('fresh')})")
    except ImportError:
        errs.append("pdfscore.py not importable from plans/context")
    return errs



def note(path, instance, status_path):
    """Submit note bound to fresh_status (r5: done: banana passed
    presence-only; r7: result DONE but nothing was checked, capitalised
    Result: FAILED and indented result: FAILED repeats, duplicate status
    done keys and status done true against note done 1 all passed).
    Exact shape only: instance/result/done lines, exact case, no indent,
    no extra lines, exact result token; status read strictly, done
    non-bool."""
    errs = []
    try:
        st = load_json_strict(status_path)
    except Exception as e:
        return [f"fresh_status unreadable (duplicate JSON keys refuse): {e}"]
    if not isinstance(st, dict):
        return ["fresh_status not an object"]
    vals = {}
    for l in open(path).read().splitlines():
        if not l.strip(): continue
        m = re.fullmatch(r"(instance|result|done):[ \t]+(\S+)", l)
        if not m:
            errs.append(f"note line outside exact instance/result/done shape "
                        f"(extra, capitalised or indented lines refuse): {l.strip()[:60]}")
            continue
        if m.group(1) in vals:
            errs.append(f"note `{m.group(1)}:` present more than once, want exactly 1")
        vals[m.group(1)] = m.group(2)
    for k in ("instance", "result", "done"):
        if k not in vals:
            errs.append(f"note `{k}:` missing, want exactly 1")
    if vals.get("instance") != instance:
        errs.append(f"note instance {vals.get('instance')!r} != {instance!r}")
    if vals.get("result") not in ("DONE", "SUBMITTED", "COMPLETE", "OK", "PASS"):
        errs.append(f"note result {vals.get('result')!r} is not an exact sealed result token")
    try:
        note_done = float(vals.get("done"))
    except (TypeError, ValueError):
        errs.append(f"note done {vals.get('done')!r} is not a number")
    else:
        sd = st.get("done")
        # r8: done: nan/NaN sealed — abs(nan - sd) > 1e-9 is False.
        if not math.isfinite(note_done):
            errs.append(f"note done {vals.get('done')!r} is not a finite number")
        elif isinstance(sd, bool) or not isinstance(sd, (int, float)) or not math.isfinite(sd):
            errs.append(f"fresh_status done {sd!r} is not a non-bool finite number")
        elif abs(note_done - sd) > 1e-9:
            errs.append(f"note done {note_done} != fresh_status done {sd!r}")
    return errs


def direct(path, pdf):
    """Fresh-check proof for a direct PDF from sha-bound scorer evidence."""
    e = []
    try:
        ev = load_json_strict(path)
    except Exception as ex:
        return [f"direct evidence unreadable: {ex}"]
    if not isinstance(ev, dict):
        return ["direct evidence is not a JSON object"]
    s = sha256(pdf) if os.path.isfile(pdf) else None
    if not s:
        return [f"direct: pdf {pdf} missing"]
    if ev.get("sha256") != s:
        e.append(f"direct evidence sha256 {ev.get('sha256')!r} != PDF sha {s}")
    if os.path.basename(path) != f"direct_score_{s}.json":
        e.append(f"direct evidence file is not direct_score_{s}.json")
    # A-560/C178 blind gate: chain_makers recorded + checked, as in blind().
    chain = ev.get("chain_makers")
    if not isinstance(chain, list) or not chain or not all(isinstance(x, str) and x.strip() for x in chain):
        e.append("direct: chain_makers missing or empty: scorer blindness cannot be enforced")
        chain = []
    chain_cf = [norm_id(c) for c in chain]
    if len(set(chain_cf)) != len(chain_cf):
        e.append(f"direct: chain_makers has duplicate entries {chain} (normalised identity)")
    scorers = {}
    for who in ("nonmaker", "blind"):
        sc = ev.get(who)
        if not isinstance(sc, dict):
            e.append(f"direct: {who} scorer missing"); continue
        v = sc.get("score")
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 100:
            e.append(f"direct: {who} score {v!r} not 0..100")
        if sc.get("sha256") != s:
            e.append(f"direct: {who} not bound to PDF sha (sha256 {sc.get('sha256')!r})")
        if not sc.get("source"):
            e.append(f"direct: {who} source file not named")
        if sc.get("gates_pass") is not True:
            e.append(f"direct: {who} gates_pass {sc.get('gates_pass')!r} is not true")
        sid = sc.get("scorer")
        if not isinstance(sid, str) or not sid.strip():
            e.append(f"direct: {who} scorer identity not recorded (scorer field)")
        else:
            scorers[who] = norm_id(sid)
            if scorers[who] in chain_cf:
                e.append(f"direct: {who} scorer {sid!r} is in chain_makers: made or edited this PDF, cannot score it")
    if len(scorers) == 2 and scorers["nonmaker"] == scorers["blind"]:
        e.append("direct: nonmaker and blind are the same scorer: two independent scorers required")
    return e

def selftest():
    t = tempfile.mkdtemp(); n = 0
    def w(p, s):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s); return p
    def pdf(p, k):
        objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(f"{3+i} 0 R" for i in range(k)), k)]
        objs += ["<< /Type /Page /Parent 2 0 R /MediaBox [0 0 10 10] >>"] * k
        out = "%PDF-1.4\n%" + os.path.basename(p) + "\n"; offs = []
        for i, o in enumerate(objs): offs.append(len(out)); out += f"{i+1} 0 obj\n{o}\nendobj\n"
        x = len(out); out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offs)
        return w(p, out + f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n")
    U = os.path.join(t, "units", "unit-07")
    P = pdf(os.path.join(U, "unit-07-storyboard-v2.pdf"), 2); S = sha256(P)
    w(os.path.join(U, "consolidation_v2.json"), json.dumps({"cover_note": "", "items": [{"id": "a", "weight": 86, "done": 1}, {"id": "fresh_check", "weight": 14, "done": 1.0}]}))
    st = w(os.path.join(t, "std.json"), json.dumps({"standards": {"transcript": [{"id": "T1"}], "visual": [{"id": "V7", "key": "panels_per_page", "value": 4}], "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}], "audio": [{"id": "A1"}]}}))
    good = f"sha256: {S}\n## Standards\n- T1 PASS p1: spoken words match transcript\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n## Panels\n- P1 p1 PASS: tray with small boats\n- P2 p1 PASS: arrows pointing rightwards clearly\n- P3 p2 FAIL: blank empty frame shown\n## Panels without a visual\n- P3\n"
    R = w(os.path.join(U, f"fresh_check_{S}.md"), good)
    G = ["transcript", "visual", "structure"]
    def bad(errs, want):
        nonlocal n
        assert any(want in e for e in errs), (want, errs); n += 1
    assert report(R, P, st, G) == [], report(R, P, st, G); n += 1
    fails = ["panel:P3", "std:S1"]
    SJ = w(os.path.join(U, "fresh_status_v2.json"), json.dumps({"sha256_checked": S, "done": round(8 / 12, 3), "off": fails}))
    assert status(SJ, P, R, st, G) == [], status(SJ, P, R, st, G); n += 1
    # review deliverable 1: only a markdown fresh check, no fresh_status json → pdfscore 'unverified'
    os.rename(SJ, SJ + ".off"); bad(status(os.path.join(U, "nope.json"), P, R, st, G), "unreadable")
    os.rename(SJ + ".off", SJ)
    # 1b: done 99, done banana, partial sha, off not matching verdicts, done 1 with FAILs
    for name, obj, want in [("d99", {"sha256_checked": S, "done": 99, "off": fails}, "not a number 0..1"),
                            ("dban", {"sha256_checked": S, "done": "banana", "off": fails}, "not a number 0..1"),
                            ("short", {"sha256_checked": S[:8], "done": round(4 / 6, 3), "off": fails}, "full sha256"),
                            ("off", {"sha256_checked": S, "done": round(8 / 12, 3), "off": []}, "!= report FAILs"),
                            ("all", {"sha256_checked": S, "done": 1.0, "off": fails}, "PASS share")]:
        bad(status(w(os.path.join(t, name + ".json"), json.dumps(obj)), P, R, st, G), want)
    # status file not the one pdfscore reads (an older status is newer by mtime)
    other = w(os.path.join(U, "fresh_status_v1.json"), json.dumps({"sha256_checked": "old", "done": 1.0, "off": []}))
    bad(status(SJ, P, R, st, G), "another fresh_status"); os.remove(other)
    # Noema r2: equal-weight dilution refused (done as plain PASS share, standard FAIL diluted)
    bad(status(w(os.path.join(t, "eq.json"), json.dumps({"sha256_checked": S, "done": 0.9, "off": fails})), P, R, st, G), "weighted PASS share")
    st_nw = w(os.path.join(t, "std_nw.json"), json.dumps({"standards": {"transcript": [{"id": "T1"}], "visual": [{"id": "V7"}], "structure": [{"id": "S1"}]}}))
    bad(status(SJ, P, R, st_nw, G), "standard_missing")
    # substance floor: one-word evidence/description refused
    bad(report(w(os.path.join(t, "r9.md"), good.replace("spoken words match transcript", "fine")), P, st, G), "substance floor")
    bad(report(w(os.path.join(t, "r10.md"), good.replace("tray with small boats", "boats")), P, st, G), "substance floor")
    # report: no sha, missing standard verdict, unknown id, page out of range, page with no panel, no-visual panel marked PASS
    bad(report(w(os.path.join(t, "r1.md"), good.replace(f"sha256: {S}", "sha256: deadbeef")), P, st, G), "full sha256")
    bad(report(w(os.path.join(t, "r2.md"), good.replace("- S1 FAIL p2: carry-out motif missing entirely\n", "")), P, st, G), "without a verdict")
    bad(report(w(os.path.join(t, "r3.md"), good.replace("- T1 PASS p1", "- A1 PASS p1: x\n- T1 PASS p1")), P, st, G), "not in groups")
    bad(report(w(os.path.join(t, "r4.md"), good.replace("- T1 PASS p1:", "- T1 PASS p9:")), P, st, G), "outside")
    bad(report(w(os.path.join(t, "r5.md"), good.replace("- P3 p2 FAIL: blank empty frame shown\n", "").replace("- P3\n", "none\n")), P, st, G), "no panel described")
    bad(report(w(os.path.join(t, "r6.md"), good.replace("- P3 p2 FAIL", "- P3 p2 PASS")), P, st, G), "marked PASS")
    bad(report(w(os.path.join(t, "r7.md"), good.replace("## Panels without a visual\n- P3\n", "")), P, st, G), "missing")
    bad(report(w(os.path.join(t, "r8.md"), "sha256: x\nPASS everything\n"), P, st, G), "no panel lines")
    # blind
    REG = os.path.join(t, "instances"); os.makedirs(REG, exist_ok=True)
    for iid, maker in (("A-1", "run-1"), ("R-1", "run-2")):
        w(os.path.join(REG, iid + ".md"),
          f"---\ninstance_id: {iid}\ntype_id: PDF-RAISE10\nlifecycle: DONE\nmaker_run: {maker}\nscope: {{unit: unit-07}}\n---\n")
    TR = w(os.path.join(U, "TRANSCRIPT_LOCKED.md"), "locked words here\n")
    VJ = w(os.path.join(t, "video.json"), open(st).read())
    MINTED = [(P, S), (TR, sha256(TR)), (VJ, sha256(VJ))]
    SRC = f"source: [{P} @{S}, {TR} @{sha256(TR)}, {VJ} @{sha256(VJ)}]"
    ok = w(os.path.join(t, "i1.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\n" + SRC + "\n---\n")
    assert blind(ok, REG, MINTED) == [], blind(ok, REG, MINTED); n += 1
    # CHAINRT-2211 (supersedes Noema r2 omission refusal): a registry maker
    # missing from the frozen chain_makers is derived at run time; a
    # non-maker checker passes, the late maker is refused.
    i6 = w(os.path.join(t, "i6.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n")
    assert blind(i6, REG, MINTED) == [], blind(i6, REG, MINTED); n += 1
    bad(blind(w(os.path.join(t, "i6b.md"), "---\nclaimed_by: run-2\nmaker_run: run-2\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG, MINTED), "derived at run time")
    bad(blind(w(os.path.join(t, "i2.md"), "---\nclaimed_by: w1\nmaker_run: run-1\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\n" + SRC + "\n---\n"), REG, MINTED), "made or edited")
    bad(blind(w(os.path.join(t, "i3.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\n" + SRC + "\n---\n"), REG, MINTED), "chain_makers missing")
    bad(blind(w(os.path.join(t, "i4.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\nsource: [pdf@a, RAISE10_a.md@x, video.json@c]\n---\n"), REG, MINTED), "leaks")
    bad(blind(w(os.path.join(t, "i5.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\nsource: [pdf@a]\n---\n"), REG, MINTED), "exactly")
    # pipeline-next0735 plants: judged raise10-named PDF clean (U6 R49 shape);
    # raise10 list and fresh_status-named PDF still leak.
    RP = pdf(os.path.join(U, "unit-07-raise10-ravi-r1.pdf"), 2); RS = sha256(RP)
    MINTED_R = [(RP, RS), (TR, sha256(TR)), (VJ, sha256(VJ))]
    SRC_R = f"source: [{RP} @{RS}, {TR} @{sha256(TR)}, {VJ} @{sha256(VJ)}]"
    assert blind(w(os.path.join(t, "i4r.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\n" + SRC_R + "\n---\n"), REG, MINTED_R) == []; n += 1
    bad(blind(w(os.path.join(t, "i4s.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\nsource: [unit-07.pdf@a, raise10_list.json@x, video.json@c]\n---\n"), REG, MINTED), "leaks")
    bad(blind(w(os.path.join(t, "i4t.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\nsource: [unit-07-fresh_status.pdf@a, transcript.md@x, video.json@c]\n---\n"), REG, MINTED), "leaks")
    # r5 plants: unsealed producer omission, invented panels, note done banana
    w(os.path.join(REG, "A-2.md"),
      "---\ninstance_id: A-2\ntype_id: PDF-APPLY\nlifecycle: RUNNING\nmaker_run: run-3\nscope: {unit: unit-07}\n---\n")
    assert blind(ok, REG, MINTED) == [], blind(ok, REG, MINTED); n += 1  # run-3 unsealed, derived at run time
    bad(blind(w(os.path.join(t, "i6c.md"), "---\nclaimed_by: run-3\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\n" + SRC + "\n---\n"), REG, MINTED), "derived at run time")
    # CHAINRT-2211 planted: producer claimed AFTER mint and re-claimed —
    # claimed_by now late-2, history keeps late-1; both refused, w9 passes.
    w(os.path.join(REG, "A-9.md"), "---\ninstance_id: A-9\ntype_id: PDF-ASSEMBLE\nlifecycle: SUBMITTED\nclaimed_by: late-2\nscope: {unit: unit-07}\nhistory:\n- 2026-12-17T21:00:00+00:00 CLAIMABLE->CLAIMED by late-1\n- 2026-12-17T22:00:00+00:00 CLAIMABLE->CLAIMED by late-2 (re-claim)\n- 2026-12-17T22:30:00+00:00 SUBMITTED->IN_REVIEW by rev-1\n---\n")
    for late in ("late-1", "late-2"):
        bad(blind(w(os.path.join(t, f"i6{late}.md"), f"---\nclaimed_by: {late}\nmaker_run: ''\nscope: {{unit: unit-07}}\nchain_makers: [run-1, run-2]\n" + SRC + "\n---\n"), REG, MINTED), "derived at run time")
    assert blind(ok, REG, MINTED) == [], blind(ok, REG, MINTED); n += 1  # reviewer rev-1 / w9 not makers
    # depends_on_instances chain (non-producer upstream, recursive) claimers refused; missing upstream refuses
    w(os.path.join(REG, "SEG-1.md"), "---\ninstance_id: SEG-1\ntype_id: PDF-SEGMENT\nlifecycle: DONE\nclaimed_by: seg-maker\nscope: {unit: unit-07}\n---\n")
    w(os.path.join(REG, "CTX-1.md"), "---\ninstance_id: CTX-1\ntype_id: PDF-SEG-CONTEXT\nlifecycle: DONE\nclaimed_by: ctx-maker\ndepends_on_instances: [SEG-1]\nscope: {unit: unit-07}\n---\n")
    for who_ in ("seg-maker", "ctx-maker"):
        bad(blind(w(os.path.join(t, f"idep-{who_}.md"), f"---\nclaimed_by: {who_}\nmaker_run: ''\nscope: {{unit: unit-07}}\nchain_makers: [run-1, run-2]\ndepends_on_instances: [CTX-1]\n" + SRC + "\n---\n"), REG, MINTED), "derived at run time")
    assert blind(w(os.path.join(t, "idep-ok.md"), "---\nclaimed_by: w9\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\ndepends_on_instances: [CTX-1]\n" + SRC + "\n---\n"), REG, MINTED) == []; n += 1
    bad(blind(w(os.path.join(t, "idep-miss.md"), "---\nclaimed_by: w9\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2]\ndepends_on_instances: [NOPE-1]\n" + SRC + "\n---\n"), REG, MINTED), "missing from registry")
    for f_ in ("A-9.md", "SEG-1.md", "CTX-1.md"): os.remove(os.path.join(REG, f_))
    w(os.path.join(REG, "PDF-RAISE10-U10-x-R8.md"), "---\ninstance_id: PDF-RAISE10-U10-x-R8\ntype_id: PDF-RAISE10\nlifecycle: DONE\nscope: {unit: unit-10}\nnote: a: b: c\n---\n")
    assert blind(ok, REG, MINTED) == [], blind(ok, REG, MINTED); n += 1  # other unit's broken YAML no longer blocks unit-07
    w(os.path.join(REG, "PDF-RAISE10-U7-x-R8.md"), "---\ninstance_id: PDF-RAISE10-U7-x-R8\ntype_id: PDF-RAISE10\nlifecycle: DONE\nscope: {unit: unit-07}\nnote: a: b: c\n---\n")
    bad(blind(ok, REG, MINTED), "unreadable")  # same unit still refuses
    for f_ in ("PDF-RAISE10-U10-x-R8.md", "PDF-RAISE10-U7-x-R8.md"): os.remove(os.path.join(REG, f_))
    plist = w(os.path.join(t, "panels.json"), json.dumps({"panels": [
        {"id": "P1", "page": 1}, {"id": "P2", "page": 1}, {"id": "P3", "page": 2}]}))
    assert report(R, P, st, G, plist, sha256(plist)) == [], report(R, P, st, G, plist, sha256(plist)); n += 1
    inv = good.replace("- P1 p1 PASS: tray with small boats\n- P2 p1 PASS: arrows pointing rightwards clearly\n- P3 p2 FAIL: blank empty frame shown",
                       "- banana p1 PASS: tray with small boats\n- potato p2 PASS: arrows pointing rightwards clearly")
    inv = inv.replace("## Panels without a visual\n- P3\n", "## Panels without a visual\nnone\n")
    bad(report(w(os.path.join(t, "r11.md"), inv), P, st, G, plist, sha256(plist)), "expected panel list")
    bad(report(w(os.path.join(t, "r12.md"), good.replace("- P3 p2 FAIL", "- P3 p1 FAIL")), P, st, G, plist, sha256(plist)),
        "expected page")
    good_note = w(os.path.join(t, "note.md"), f"instance: INST2\nresult: DONE\ndone: {round(8 / 12, 3)}\n")
    assert note(good_note, "INST2", SJ) == [], note(good_note, "INST2", SJ); n += 1
    bad(note(w(os.path.join(t, "note2.md"), "instance: INST2\nresult: DONE\ndone: banana\n"), "INST2", SJ),
        "not a number")
    bad(note(w(os.path.join(t, "note3.md"), "instance: INST2\nresult: DONE\ndone: 0.999\n"), "INST2", SJ),
        "!= fresh_status done")
    # Noema r6 plants
    bad(blind(w(os.path.join(t, "i7.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-2, run-3]\nsource: [banana@x, potato@y, evil@z]\n---\n"), REG, MINTED), "minted")
    REG2 = os.path.join(t, "instances2"); os.makedirs(REG2, exist_ok=True)
    w(os.path.join(REG2, "A-1.md"), "---\ninstance_id: A-1\ntype_id: PDF-RAISE10\nlifecycle: DONE\nmaker_run: run-1\nscope: {unit: unit-07}\n---\n")
    ok2 = w(os.path.join(t, "i8.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n")
    assert blind(ok2, REG2, MINTED) == [], blind(ok2, REG2, MINTED); n += 1
    w(os.path.join(REG2, "B-1.md"), "---\ninstance_id: B-1\ntype_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: [unclosed\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "unreadable")
    os.remove(os.path.join(REG2, "B-1.md"))
    w(os.path.join(REG2, "B-2.md"), "---\ninstance_id: B-2\ntype_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: ''\nclaimed_by: ''\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "empty maker_run")
    os.remove(os.path.join(REG2, "B-2.md"))
    # 2026-12-17 U6/U11: a not-yet-run producer (HELD/PENDING/ESCALATED/
    # CLAIMABLE, never claimed/done, empty maker) made no sha and has no
    # identity to name in chain_makers — it must not make blind
    # unsatisfiable; RUNNING empty, and HELD-but-done_at empty, refuse.
    for lc in ("HELD", "PENDING", "ESCALATED", "CLAIMABLE"):
        w(os.path.join(REG2, "B-4.md"),
          f"---\ninstance_id: B-4\ntype_id: PDF-APPLY\nlifecycle: {lc}\nmaker_run: ''\nclaimed_by: ''\nclaimed_at: ''\ndone_at: ''\nscope: {{unit: unit-07}}\n---\n")
        assert blind(ok2, REG2, MINTED) == [], (lc, blind(ok2, REG2, MINTED)); n += 1
    # ENGFIX2-1528 fix 4: PDF-ASSEMBLE-U11-ravi-PROD shape -- HELD production instance with NO maker_run
    # key at all (only claimed_by/claimed_at/done_at empty) never ran: skipped like the empty-string shape.
    w(os.path.join(REG2, "B-4.md"),
      "---\ninstance_id: B-4\ntype_id: PDF-ASSEMBLE\nlifecycle: HELD\nclaimed_by: ''\nclaimed_at: ''\ndone_at: ''\nscope: {unit: unit-07}\n---\n")
    assert blind(ok2, REG2, MINTED) == [], blind(ok2, REG2, MINTED); n += 1
    w(os.path.join(REG2, "B-4.md"),
      "---\ninstance_id: B-4\ntype_id: PDF-APPLY\nlifecycle: RUNNING\nmaker_run: ''\nclaimed_by: ''\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "empty maker_run")
    w(os.path.join(REG2, "B-4.md"),
      "---\ninstance_id: B-4\ntype_id: PDF-APPLY\nlifecycle: HELD\nmaker_run: ''\nclaimed_by: ''\ndone_at: '2026-12-17T00:00:00+00:00'\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "empty maker_run")
    os.remove(os.path.join(REG2, "B-4.md"))
    w(os.path.join(REG2, "B-3.md"), "---\ninstance_id: B-3\ntype_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: run-7\nscope: {unit: '7'}\n---\n")
    bad(blind(ok2, REG2, MINTED), "does not match unit naming")
    os.remove(os.path.join(REG2, "B-3.md"))
    # duplicate sections / second sha / sha not first
    bad(report(w(os.path.join(t, "r13.md"), good + "## Standards\n- T1 PASS p1: spoken words match transcript\n"), P, st, G), "duplicate ## standards")
    bad(report(w(os.path.join(t, "r14.md"), good + "## Panels\n- P1 p1 PASS: tray with small boats\n"), P, st, G), "duplicate ## panels")
    bad(report(w(os.path.join(t, "r15.md"), good.replace("## Panels without a visual\n- P3\n", "## Panels without a visual\n- P3\n## Panels without a visual\nnone\n")), P, st, G), "duplicate ## panels without a visual")
    bad(report(w(os.path.join(t, "r16.md"), "# title\n" + good + f"sha256: {S}\n"), P, st, G), "exactly one line, first")
    # panel_list pages positive integers + segments.json shape + sha pin
    for nm, rows in (("p0", [{"id": "P1", "page": 0}, {"id": "P2", "page": 1}, {"id": "P3", "page": 2}]),
                     ("p19", [{"id": "P1", "page": 1.9}, {"id": "P2", "page": 1}, {"id": "P3", "page": 2}])):
        pf = w(os.path.join(t, nm + ".json"), json.dumps({"panels": rows}))
        bad(report(R, P, st, G, pf, sha256(pf)), "positive integer")
    segf = w(os.path.join(U, "segments.json"), json.dumps({"transcript_sha": "x", "unit": "unit-07", "segments": [
        {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}, {"id": "P2", "beats": ["B001"]}]},
        {"id": "S2", "beats": ["B002"], "panels": [{"id": "P3", "beats": ["B002"]}]}]}))
    # v10: segments alone no longer prove pages (identity only)
    bad(report(R, P, st, G, segf, sha256(segf)), "segment index is not a page")
    bad(report(R, P, st, G, segf, "0" * 64), "sha != pinned")
    # duplicate standard id across groups
    stdup = w(os.path.join(t, "stdup.json"), json.dumps({"standards": {"transcript": [{"id": "T1"}], "visual": [{"id": "T1"}, {"id": "V7"}], "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]}}))
    bad(report(R, P, stdu := stdup, G), "duplicate standard ids")
    # status strict JSON: duplicate keys + unknown key
    bad(status(w(os.path.join(t, "sdup.json"), '{"sha256_checked": "%s", "done": 0.0, "done": 0.667, "off": [], "banana": 1}' % S), P, R, st, G), "duplicate JSON key")
    bad(status(w(os.path.join(t, "sextra.json"), json.dumps({"sha256_checked": S, "done": round(8/12, 3), "off": fails, "banana": 1})), P, R, st, G), "unknown keys")
    # Noema r7 plants — blind: casefold identity, duplicate chain/YAML,
    # capitalised bound keys, lowercase producer, unit naming variants,
    # banana minted shas / hash mismatch
    bad(blind(w(os.path.join(t, "i9.md"), "---\nclaimed_by: w9\nmaker_run: RUN-1\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "made or edited")
    bad(blind(w(os.path.join(t, "i10.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1, run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "duplicate entries")
    bad(blind(w(os.path.join(t, "i11.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-7]\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "duplicate YAML key")
    bad(blind(w(os.path.join(t, "i12.md"), "---\nclaimed_by: w9\nClaimed_by: run-1\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\nChain_makers: [banana]\n" + SRC + "\n---\n"), REG2, MINTED), "front matter refused")
    w(os.path.join(REG2, "B-4.md"), "---\ninstance_id: B-4\ntype_id: pdf-apply\nlifecycle: DONE\nmaker_run: run-8\nscope: {unit: unit-07}\n---\n")
    bad(blind(w(os.path.join(t, "ilate1092.md"), "---\nclaimed_by: run-8\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "derived at run time")  # CHAINRT-2211: producer detected, its maker excluded at run time
    os.remove(os.path.join(REG2, "B-4.md"))
    for nm, ou in (("B-5", "u7"), ("B-6", "unit_07")):
        w(os.path.join(REG2, nm + ".md"), f"---\ninstance_id: {nm}\ntype_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: run-8\nscope: {{unit: {ou}}}\n---\n")
        bad(blind(ok2, REG2, MINTED), "does not match unit naming")
        os.remove(os.path.join(REG2, nm + ".md"))
    banana_minted = [(P, "banana"), (TR, "potato"), (VJ, "evil")]
    banana_src = f"source: [{P} @banana, {TR} @potato, {VJ} @evil]"
    bad(blind(w(os.path.join(t, "i13.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + banana_src + "\n---\n"), REG2, banana_minted), "not a full sha256")
    wrong_minted = [(P, "0" * 64), (TR, sha256(TR)), (VJ, sha256(VJ))]
    wrong_src = f"source: [{P} @{'0' * 64}, {TR} @{sha256(TR)}, {VJ} @{sha256(VJ)}]"
    bad(blind(w(os.path.join(t, "i14.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + wrong_src + "\n---\n"), REG2, wrong_minted), "hash mismatch")
    # r7 report: extra section, pre-section prose, none-plus-list,
    # duplicate segments keys, duplicate fresh_standard_weight
    bad(report(w(os.path.join(t, "r17.md"), good + "## Banana\n- T1 FAIL p1: contradictory verdict here now\n- P1 FAIL\n"), P, st, G), "exact shape")
    bad(report(w(os.path.join(t, "r18.md"), good.replace("## Standards", "everything actually failed badly\n## Standards", 1)), P, st, G), "outside exact report shape")
    bad(report(w(os.path.join(t, "r19.md"), good.replace("## Panels without a visual\n- P3\n", "## Panels without a visual\nnone\n- P3\n")), P, st, G), "none-plus-list")
    segdup = w(os.path.join(t, "segdup.json"),
               '{"segments": [{"panels": [{"id": "banana"}]}], "segments": [{"panels": [{"id": "P1"}, {"id": "P2"}]}, {"panels": [{"id": "P3"}]}]}')
    bad(report(R, P, st, G, segdup, sha256(segdup)), "duplicate")
    stdw = w(os.path.join(t, "stdw.json"), json.dumps({"standards": {"transcript": [{"id": "T1"}], "visual": [{"id": "V7"}], "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}, {"key": "fresh_standard_weight", "value": 999}]}}))
    bad(report(R, P, stdw, G), "duplicate fresh_standard_weight")
    bad(status(SJ, P, R, stdw, G), "duplicate fresh_standard_weight")
    # r7 note: exact result token, capitalised/indented repeats,
    # duplicate status done keys, bool status done
    bad(note(w(os.path.join(t, "note4.md"), f"instance: INST2\nresult: DONE but nothing was checked\ndone: {round(8 / 12, 3)}\n"), "INST2", SJ), "outside exact")
    bad(note(w(os.path.join(t, "note5.md"), f"instance: INST2\nresult: DONE\nResult: FAILED\ndone: {round(8 / 12, 3)}\n"), "INST2", SJ), "outside exact")
    bad(note(w(os.path.join(t, "note6.md"), f"instance: INST2\nresult: DONE\n  result: FAILED\ndone: {round(8 / 12, 3)}\n"), "INST2", SJ), "outside exact")
    dup_status = w(os.path.join(t, "dupstatus.json"), '{"sha256_checked": "%s", "done": 0.0, "done": 0.667, "off": []}' % S)
    bad(note(good_note, "INST2", dup_status), "duplicate JSON key")
    bool_status = w(os.path.join(t, "boolstatus.json"), json.dumps({"sha256_checked": S, "done": True, "off": []}))
    bad(note(w(os.path.join(t, "note7.md"), "instance: INST2\nresult: DONE\ndone: 1\n"), "INST2", bool_status), "non-bool")
    # Noema r8 plants — blind: zero-width/fullwidth identity, non-string
    # identity, quoted/flow/hyphenated bound keys, quoted type_id producer
    for nm, fm in (("i15", "claimed_by: w9\nmaker_run: run\u200b-1\n"),
                   ("i16", "claimed_by: run-1\ufeff\nmaker_run: run-9\n"),
                   ("i17", "claimed_by: w9\nmaker_run: \uff52\uff55\uff4e\uff0d\uff11\n")):
        bad(blind(w(os.path.join(t, nm + ".md"),
                    "---\n" + fm + "scope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"),
                  REG2, MINTED), "made or edited")
    for nm, fm in (("i18", "claimed_by: [run-1]\nmaker_run: run-9\n"),
                   ("i19", "claimed_by: w9\nmaker_run: {run: run-1}\n")):
        bad(blind(w(os.path.join(t, nm + ".md"),
                    "---\n" + fm + "scope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"),
                  REG2, MINTED), "not a string identity")
    bad(blind(w(os.path.join(t, "i20.md"), "---\nclaimed_by: w9\n\"Claimed_by\": run-1\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "front matter refused")
    bad(blind(w(os.path.join(t, "i21.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07, Unit: u7}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "front matter refused")
    bad(blind(w(os.path.join(t, "i22.md"), "---\nclaimed_by: w9\nmaker_run: run-9\nscope: {unit: unit-07}\nchain_makers: [run-1]\nchain-makers: [banana]\n" + SRC + "\n---\n"), REG2, MINTED), "front matter refused")
    w(os.path.join(REG2, "B-7.md"), "---\ninstance_id: B-7\n\"type_id\": PDF-APPLY\nlifecycle: DONE\n\"maker_run\": run-8\n\"maker_run\": run-9\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "unreadable")
    os.remove(os.path.join(REG2, "B-7.md"))
    # r8 standards group shape: banana/integer group refuses report+status
    for nm, grp in (("stb1", {"transcript": "banana", "visual": [{"id": "V7"}],
                              "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]}),
                    ("stb2", {"transcript": [{"id": "T1"}], "visual": "banana",
                              "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]}),
                    ("stb3", {"transcript": 123, "visual": [{"id": "V7"}],
                              "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]})):
        stb = w(os.path.join(t, nm + ".json"), json.dumps({"standards": grp}))
        bad(report(R, P, stb, G), "not a group shape")
        bad(status(SJ, P, R, stb, G), "not a group shape")
    # r8 segments.json exact key sets + string panel ids
    seg_good = {"transcript_sha": "x", "unit": "unit-07", "segments": [
        {"id": "S1", "beats": ["B001"], "panels": [{"id": "P1", "beats": ["B001"]}, {"id": "P2", "beats": ["B001"]}]},
        {"id": "S2", "beats": ["B002"], "panels": [{"id": "P3", "beats": ["B002"]}]}]}
    import copy as _copy
    seg_plants = []
    d1 = _copy.deepcopy(seg_good); d1["winner"] = 1; seg_plants.append(d1)
    d2 = _copy.deepcopy(seg_good); d2["segments"][0]["evil"] = 1; seg_plants.append(d2)
    d3 = _copy.deepcopy(seg_good); d3["segments"][0]["panels"][0].update(page=99, verdict="FAIL"); seg_plants.append(d3)
    d4 = _copy.deepcopy(seg_good)
    for i, sg in enumerate(d4["segments"]):
        for j, pn in enumerate(sg["panels"]): pn["id"] = i * 2 + j + 1
    seg_plants.append(d4)
    d5 = _copy.deepcopy(seg_good); del d5["unit"]; del d5["transcript_sha"]; seg_plants.append(d5)
    for i, dp in enumerate(seg_plants):
        pf = w(os.path.join(t, f"segplant{i}.json"), json.dumps(dp))
        bad(report(R, P, st, G, pf, sha256(pf)), "panel list")
    # r8 note: non-finite done refuses
    for nm, dv in (("note8", "nan"), ("note9", "NaN"), ("note10", "inf")):
        bad(note(w(os.path.join(t, nm + ".md"), f"instance: INST2\nresult: DONE\ndone: {dv}\n"), "INST2", SJ),
            "finite")
    # Noema r9 plants — blind identity respellings of run-1: combining
    # mark, en-dash, underscore, Cyrillic ghe all checked their own chain
    for nm, who in (("i23", "ru\u0301n-1"), ("i24", "run\u20131"),
                    ("i25", "run_1"), ("i26", "\u0433un-1")):
        bad(blind(w(os.path.join(t, nm + ".md"),
                    f"---\nclaimed_by: w9\nmaker_run: {who}\nscope: {{unit: unit-07}}\nchain_makers: [run-1]\n" + SRC + "\n---\n"),
                  REG2, MINTED), "made or edited")
    # v10 page contract (Noema n-2208) on the REAL U8/U10 ASSEMBLE files:
    # honest pages pass, segment-index pages refuse, U10 P25 p6 refuses/p8 passes.
    INST = os.path.normpath(os.path.join(HERE, "..", "..", "job_instances"))
    STD_REAL = os.path.normpath(os.path.join(HERE, "..", "..", "context", "STANDARDS.draft.json"))
    def real_report(unit, pdf_path, seg_path, page_of):
        seg = load_json_strict(seg_path)
        pids = [pn["id"] for sg in seg["segments"] for pn in sg["panels"]]
        _sd = load_json_strict(STD_REAL); std = _sd.get("standards", _sd)
        lines = [f"sha256: {sha256(pdf_path)}", "## Standards"]
        for g in G:
            for e in std[g]:
                if isinstance(e, dict) and e.get("id"):
                    lines.append(f"- {e['id']} PASS p2: evidence words here now")
        lines.append("## Panels")
        for pid in pids:
            lines.append(f"- {pid} p{page_of(pid, pids, seg)} PASS: panel visual described here")
        lines += ["## Panels without a visual", "none"]
        _dp = description_check.find_description([pdf_path])
        if _dp:  # C479: honest report checks every Hadi-description element
            lines.append("## HADI_DESCRIPTION checks")
            lines += [f"- {eid}: PASS — element seen as described here"
                      for eid in description_check.elements(open(_dp).read())]
        return w(os.path.join(t, f"real_{unit}_{page_of.__name__}.md"), "\n".join(lines) + "\n")
    def honest(pid, pids, seg): return 2 + pids.index(pid) // 4
    def seg_index(pid, pids, seg):
        return next(i for i, sg in enumerate(seg["segments"], 1)
                    if pid in [pn["id"] for pn in sg["panels"]])
    for unit, asm, segd in (("u8", "PDF-ASSEMBLE-U8-ravi-R5", "PDF-SEGMENT-U8-ravi-PROD"),
                            ("u10", "PDF-ASSEMBLE-U10-ravi-R4", "PDF-SEGMENT-U10-ravi-PROD")):
        pdf_r = os.path.join(INST, asm, f"unit-{unit[1:]:0>2}.pdf")
        seg_r = os.path.join(INST, segd, "segments.json")
        pm_r = os.path.join(INST, asm, "panel_map.json")
        rec_r = os.path.join(INST, asm, "record.txt")
        pins = (seg_r, sha256(seg_r), pm_r, sha256(pm_r), rec_r, sha256(rec_r))
        ok_r = real_report(unit, pdf_r, seg_r, honest)
        assert report(ok_r, pdf_r, STD_REAL, G, *pins) == [], report(ok_r, pdf_r, STD_REAL, G, *pins); n += 1
        bad(report(real_report(unit, pdf_r, seg_r, seg_index), pdf_r, STD_REAL, G, *pins),
            "expected page")
    # U10 P25: old segment rule says p6 (inside the 8-page PDF, would pass);
    # ASSEMBLE truth is p8.
    pdf10 = os.path.join(INST, "PDF-ASSEMBLE-U10-ravi-R4", "unit-10.pdf")
    seg10 = os.path.join(INST, "PDF-SEGMENT-U10-ravi-PROD", "segments.json")
    pm10 = os.path.join(INST, "PDF-ASSEMBLE-U10-ravi-R4", "panel_map.json")
    rec10 = os.path.join(INST, "PDF-ASSEMBLE-U10-ravi-R4", "record.txt")
    pins10 = (seg10, sha256(seg10), pm10, sha256(pm10), rec10, sha256(rec10))
    p25_p6 = w(os.path.join(t, "u10_p25p6.md"),
               open(real_report("u10", pdf10, seg10, honest)).read().replace("- P25 p8 PASS", "- P25 p6 PASS"))
    bad(report(p25_p6, pdf10, STD_REAL, G, *pins10), "panel P25: page 6 != expected page 8")
    # r9: second front-matter block carrying claimed_by: run-1
    bad(blind(w(os.path.join(t, "i27.md"),
                open(ok2).read() + "---\nclaimed_by: run-1\n---\n"),
              REG2, MINTED), "second front-matter block")
    # r9 registry: zero-width type_id key, fullwidth type_id value and
    # zero-width scope.unit producers were silently skipped (run-7 omitted)
    w(os.path.join(REG2, "B-8.md"), "---\ninstance_id: B-8\ntype\u200b_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: run-7\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "unreadable")
    os.remove(os.path.join(REG2, "B-8.md"))
    w(os.path.join(REG2, "B-8.md"), "---\ninstance_id: B-8\ntype\u200bid: PDF-APPLY\nlifecycle: DONE\nmaker_run: run-7\nscope: {unit: unit-07}\n---\n")
    bad(blind(ok2, REG2, MINTED), "unreadable")
    os.remove(os.path.join(REG2, "B-8.md"))
    w(os.path.join(REG2, "B-9.md"), "---\ninstance_id: B-9\ntype_id: \uff30\uff24\uff26\uff0d\uff21\uff30\uff30\uff2c\uff39\nlifecycle: DONE\nmaker_run: run-7\nscope: {unit: unit-07}\n---\n")
    bad(blind(w(os.path.join(t, "ilate1237.md"), "---\nclaimed_by: run-7\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "derived at run time")  # CHAINRT-2211: producer detected, its maker excluded at run time
    os.remove(os.path.join(REG2, "B-9.md"))
    w(os.path.join(REG2, "B-10.md"), "---\ninstance_id: B-10\ntype_id: PDF-APPLY\nlifecycle: DONE\nmaker_run: run-7\nscope: {unit: unit\u200b-07}\n---\n")
    bad(blind(w(os.path.join(t, "ilate1240.md"), "---\nclaimed_by: run-7\nmaker_run: ''\nscope: {unit: unit-07}\nchain_makers: [run-1]\n" + SRC + "\n---\n"), REG2, MINTED), "derived at run time")  # CHAINRT-2211: producer detected, its maker excluded at run time
    os.remove(os.path.join(REG2, "B-10.md"))
    # r9 standards: dict-form banana value refuses report and status;
    # honest dict-form entry objects pass
    stdbanana = w(os.path.join(t, "stbanana.json"), json.dumps({"standards": {
        "transcript": [{"id": "T1"}], "visual": {"V7": "banana"},
        "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]}}))
    bad(report(R, P, stdbanana, G), "dict-form")
    bad(status(SJ, P, R, stdbanana, G), "dict-form")
    stddict = w(os.path.join(t, "stddict.json"), json.dumps({"standards": {
        "transcript": {"T1": {"rule": "locked words"}},
        "visual": {"V7": {"rule": "panels per page", "value": 4}},
        "structure": [{"id": "S1"}, {"key": "fresh_standard_weight", "value": 3}]}}))
    assert report(R, P, stddict, G) == [], report(R, P, stddict, G); n += 1
    # v12 A-137: N/A verdict for standards only
    head = f"sha256: {S}\n## Standards\n"
    tail_p = "## Panels\n- P1 p1 PASS: tray with small boats\n- P2 p1 PASS: arrows pointing rightwards clearly\n- P3 p2 FAIL: blank empty frame shown\n## Panels without a visual\n- P3\n"
    nap = w(os.path.join(t, "nap.md"), head + "- T1 PASS p1: n/a no captions exist here\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n" + tail_p)
    bad(report(nap, P, st, G), "PASS with n/a")
    nap2 = w(os.path.join(t, "nap2.md"), head + "- T1 PASS p1: Not applicable to this storyboard kind\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n" + tail_p)
    bad(report(nap2, P, st, G), "PASS with n/a")
    # N/A excluded from both sides of the share: T1 N/A → (3 + 2) / (3+3 + 3) = 5/9
    R2 = w(os.path.join(U, f"fresh_check_{S}.md"), head + "- T1 N/A: this PDF carries no spoken caption text at all\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n" + tail_p)
    assert report(R2, P, st, G) == [], report(R2, P, st, G); n += 1
    os.utime(SJ, (1, 1))
    SN = w(os.path.join(U, "fresh_status_v3.json"), json.dumps({"sha256_checked": S, "done": round(5 / 9, 3), "off": fails}))
    assert status(SN, P, R2, st, G) == [], status(SN, P, R2, st, G); n += 1
    old = w(os.path.join(t, "old.json"), json.dumps({"sha256_checked": S, "done": round(8 / 12, 3), "off": fails}))
    bad(status(old, P, R2, st, G), "weighted PASS share")  # N/A counted as PASS refuses
    # all standards N/A → share over panels only (2/3)
    R3 = w(os.path.join(U, f"fresh_check_{S}.md"), head + "- T1 N/A: this PDF carries no spoken caption text at all\n- V7 N/A: layout standard targets video frames, not pages\n- S1 N/A: no carry-out motif belongs to this unit kind\n" + tail_p)
    assert report(R3, P, st, G) == [], report(R3, P, st, G); n += 1
    os.utime(SN, (2, 2))
    SA = w(os.path.join(U, "fresh_status_v4.json"), json.dumps({"sha256_checked": S, "done": round(2 / 3, 3), "off": ["panel:P3"]}))
    assert status(SA, P, R3, st, G) == [], status(SA, P, R3, st, G); n += 1
    # N/A on a panel refused; short why refused; pages on N/A refused
    bad(report(w(os.path.join(t, "napanel.md"), head + "- T1 PASS p1: spoken words match transcript\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n## Panels\n- P1 p1 N/A: nothing to judge on this panel\n- P2 p1 PASS: arrows pointing rightwards clearly\n- P3 p2 FAIL: blank empty frame shown\n## Panels without a visual\n- P3\n"), P, st, G), "panels are PASS|FAIL only")
    bad(report(w(os.path.join(t, "nashort.md"), head + "- T1 N/A: no\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n" + tail_p), P, st, G), "why under 10")
    bad(report(w(os.path.join(t, "napg.md"), head + "- T1 N/A: no captions anywhere on p1 or p2\n- V7 PASS p1,p2: two panels each page\n- S1 FAIL p2: carry-out motif missing entirely\n" + tail_p), P, st, G), "N/A carries pages")
    # must-apply list honoured when a standards file defines one (none defined in video.json today)
    stmust = w(os.path.join(t, "stmust.json"), json.dumps({"standards": {"must_apply": ["T1"], "transcript": [{"id": "T1"}], "visual": [{"id": "V7", "key": "panels_per_page", "value": 4}], "structure": [{"id": "S1", "must_apply": True}, {"key": "fresh_standard_weight", "value": 3}]}}))
    bad(report(R2, P, stmust, G), "must-apply")
    assert must_apply_ids(stmust) == {"T1", "S1"}, must_apply_ids(stmust); n += 1
    assert must_apply_ids(st) == set(); n += 1
    # C479 planted: verdict without per-element HADI_DESCRIPTION checks
    # refused automatically; compliant report passes; FAIL element enters
    # status off (fresh PASS impossible over a missed description).
    descf = w(os.path.join(t, "HADI_DESCRIPTION.md"),
              "# U7\n- [D07-01] alpha thing described\n- [D07-02] beta thing described\n")
    bad(report(R3, P, st, G, description=descf), "HADI_DESCRIPTION")
    good_desc = w(os.path.join(t, "rdesc.md"), open(R3).read() +
                  "## HADI_DESCRIPTION checks\n"
                  "- D07-01: PASS — alpha seen on page one\n"
                  "- D07-02: PASS — beta seen on page two\n")
    assert report(good_desc, P, st, G, description=descf) == [], \
        report(good_desc, P, st, G, description=descf); n += 1
    fail_desc = w(os.path.join(t, "rdescfail.md"), open(good_desc).read().replace(
        "- D07-02: PASS", "- D07-02: FAIL"))
    assert report(fail_desc, P, st, G, description=descf) == []; n += 1  # honest FAIL report is well-formed
    _e, _v = parse_report(fail_desc, P, st, G, description=descf)
    assert _v.get("desc:D07-02") == "FAIL" and _v.get("desc:D07-01") == "PASS", _v; n += 1
    # direct-line plants (2026-12-19): sha-bound non-maker + blind evidence
    # satisfies fresh-check; missing blind / unbound / gate-fail refuse.
    DP = pdf(os.path.join(U, "unit-07-ravi-v17.pdf"), 2); DS = sha256(DP)
    def dev(nm, bl, chain=("maker-1", "maker-2")):
        return w(os.path.join(U, f"direct_score_{DS}.json"),
                 json.dumps({"unit": 7, "sha256": DS, "chain_makers": list(chain),
                             "nonmaker": nm, "blind": bl}))
    ok_nm = {"score": 83, "sha256": DS, "source": "score-v17.md", "gates_pass": True, "scorer": "scorer-a"}
    ok_bl = {"score": 82, "sha256": DS, "source": "blind-score-v17.md", "gates_pass": True, "scorer": "scorer-b"}
    assert direct(dev(ok_nm, ok_bl), DP) == []; n += 1   # clean scorers pass
    bad(direct(dev(ok_nm, None), DP), "blind scorer missing")
    bad(direct(dev(ok_nm, dict(ok_bl, sha256=None)), DP), "not bound to PDF sha")
    bad(direct(dev(ok_nm, dict(ok_bl, gates_pass=False)), DP), "gates_pass")
    bad(direct(dev(dict(ok_nm, score=101), ok_bl), DP), "not 0..100")
    # A-560 plants: maker in chain scoring own PDF refused (normalised identity:
    # case/underscore respelling), missing chain/scorer refused, same scorer refused
    bad(direct(dev(ok_nm, dict(ok_bl, scorer="Maker_1")), DP), "in chain_makers")
    bad(direct(dev(dict(ok_nm, scorer="maker-2"), ok_bl), DP), "in chain_makers")
    bad(direct(dev(ok_nm, ok_bl, chain=()), DP), "chain_makers missing")
    bad(direct(dev(ok_nm, {k: v for k, v in ok_bl.items() if k != "scorer"}), DP), "scorer identity not recorded")
    bad(direct(dev(ok_nm, dict(ok_bl, scorer="scorer-a")), DP), "same scorer")
    shutil.rmtree(t)
    print(f"pdf_fresh_check selftest PASS {n}/{n}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("blind"); x.add_argument("instance"); x.add_argument("--instances-dir", required=True)
    x.add_argument("--pdf", required=True); x.add_argument("--sha", required=True)
    x.add_argument("--transcript", required=True); x.add_argument("--transcript-sha", required=True)
    x.add_argument("--video-json", required=True); x.add_argument("--video-json-sha", required=True)
    x = s.add_parser("report"); x.add_argument("file"); x.add_argument("--pdf", required=True); x.add_argument("--standards", required=True); x.add_argument("--panels", required=True); x.add_argument("--panels-sha", required=True)
    x.add_argument("--panel-map", required=True); x.add_argument("--panel-map-sha", required=True)
    x.add_argument("--assemble-record", required=True); x.add_argument("--assemble-record-sha", required=True)
    x.add_argument("--groups", default="transcript,visual,structure")
    x.add_argument("--description"); x.add_argument("--unit", type=int)
    x = s.add_parser("status"); x.add_argument("file"); x.add_argument("--pdf", required=True); x.add_argument("--report", required=True)
    x.add_argument("--standards", required=True); x.add_argument("--groups", default="transcript,visual,structure"); x.add_argument("--panels", required=True); x.add_argument("--panels-sha", required=True)
    x.add_argument("--panel-map", required=True); x.add_argument("--panel-map-sha", required=True)
    x.add_argument("--assemble-record", required=True); x.add_argument("--assemble-record-sha", required=True)
    x.add_argument("--description"); x.add_argument("--unit", type=int)
    x = s.add_parser("note"); x.add_argument("file"); x.add_argument("--instance", required=True); x.add_argument("--status", required=True)
    x = s.add_parser("direct"); x.add_argument("file"); x.add_argument("--pdf", required=True)
    a = ap.parse_args()
    if a.cmd == "blind": e = blind(a.instance, a.instances_dir,
                                   minted=[(a.pdf, a.sha), (a.transcript, a.transcript_sha), (a.video_json, a.video_json_sha)])
    elif a.cmd == "report": e = report(a.file, a.pdf, a.standards, a.groups.split(","), a.panels, a.panels_sha,
                                       a.panel_map, a.panel_map_sha, a.assemble_record, a.assemble_record_sha,
                                       a.description, a.unit)
    elif a.cmd == "note": e = note(a.file, a.instance, a.status)
    elif a.cmd == "direct": e = direct(a.file, a.pdf)
    else: e = status(a.file, a.pdf, a.report, a.standards, a.groups.split(","), a.panels, a.panels_sha,
                     a.panel_map, a.panel_map_sha, a.assemble_record, a.assemble_record_sha,
                     a.description, a.unit)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
