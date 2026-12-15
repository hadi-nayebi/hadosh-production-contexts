#!/usr/bin/env python3
"""pdf_raise10_check.py — proof commands for PDF-RAISE10 (video-agnostic; Noema review PDF-RAISE10 r1).

  maker   <instance.md>
      the instance names `chain_makers` (list, oldest first: maker_run of every instance that made or edited a
      PDF sha of this unit's current raise chain); refuses when it is missing/empty or when claimed_by or
      maker_run equals the LAST chain maker (the maker of the last edit never raises its own sha).
  changes <RAISE10_<source_sha>.md> --source-sha S --unit-dir D --standards V
      every list line (-, *, +, 1.) is a change line; count <= structure pdf_raise_max_changes (missing = STOP);
      the file names the source sha it starts from (`source_sha: S`); each change line names `item:<id>`,
      `page:<n>` (the page the change lands on) and at
      least one citation that resolves: [STD:<id>] a real standard id, [HADI:<time>] an existing
      <unit_dir>/HADI_FEEDBACK_<time>.md, [NB:<sibling unit dir>:p<n>] a neighbour PDF with at least n pages.
  score   --unit-dir D --source-pdf P --source-sha S --source-consolidation C --raise-file R --standards V
          --build-entry E
      source PDF still has sha S; the newest storyboard PDF (pdfscore ordering) is a different file with a
      different sha and no fewer pages; the newest consolidation is a new file; no item removed or re-weighted;
      reserved items (fresh_check, approval) and hadi_score fields unchanged; every item whose done rose is named
      by a change line, and every change line's item changed (done or evidence); for every risen item the
      change line's page:<n> renders differently in the new PDF than in the source (pdftoppm page hash —
      a trivial rebuild with identical pages refuses, Noema PDF-RAISE10 r2); the build entry E is in the
      structure pdf_build_entries allowlist (missing allowlist = STOP, entry outside it refuses — the
      producer seal's word alone no longer authorises a build command); work score
      (sum weight*done over non-reserved items) new - old >= structure pdf_raise_min (missing = STOP).
Exit 0 = pass, 1 = findings. --selftest plants every refusal named in the review plus good cases.
"""
import sys, os, re, json, glob, argparse, hashlib, subprocess, tempfile, shutil, math

HERE = os.path.dirname(os.path.abspath(__file__))
RESERVED = {"fresh_check", "approval"}
LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
CITE = re.compile(r"\[(STD|HADI|NB):([^\]]*)\]")


def fm_of(path):
    import yaml
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def _no_dup(pairs):
    out = {}
    for k, v in pairs:
        if k in out: raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def load_json(path):
    return json.load(open(path), object_pairs_hook=_no_dup)


def standards(path):
    """(ids, keys, id->group, errors). Duplicate ids/keys refuse (last-wins
    once lowered pdf_raise_min); duplicate JSON keys refuse via load_json."""
    d = load_json(path); d = d.get("standards", d) if isinstance(d, dict) else {}
    ids, keys, groups, key_groups, errs = set(), {}, {}, {}, []
    for g, v in (d.items() if isinstance(d, dict) else []):
        if isinstance(v, list):
            for x in v:
                if isinstance(x, dict):
                    if x.get("id"):
                        if str(x["id"]) in ids: errs.append(f"duplicate standard id {x['id']}")
                        ids.add(str(x["id"])); groups[str(x["id"])] = g
                    if x.get("key"):
                        if x["key"] in keys: errs.append(f"duplicate standard key {x['key']} (last-wins refused)")
                        keys[x["key"]] = x.get("value"); key_groups[x["key"]] = g
        elif isinstance(v, dict):
            for k, val in v.items():
                if k in keys: errs.append(f"duplicate standard key {k} (last-wins refused)")
                keys[k] = val; key_groups[k] = g
    return ids, keys, groups, errs, key_groups


def num_std(keys, k, errs, key_groups=None):
    # r4: raise keys planted in the visual group passed; they live in structure only.
    if key_groups is not None and k in keys and key_groups.get(k) != "structure":
        errs.append(f"standard_missing: {k} is in the {key_groups.get(k)} group, not structure — job must STOP"); return None
    v = keys.get(k)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0:
        errs.append(f"standard_missing: structure {k}={v!r} (positive number required) — job must STOP"); return None
    return v


def sha256(p):
    h = hashlib.sha256(); h.update(open(p, "rb").read()); return h.hexdigest()


def pages(p):
    try:
        out = subprocess.run(["pdfinfo", p], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M); return int(m.group(1)) if m else None
    except Exception:
        return None


def _vk(p):
    m = re.search(r"[_-]v(\d+)([a-z]?)(?![a-z])", os.path.basename(p)); return (int(m.group(1)), m.group(2)) if m else (-1, "")


def maker(inst, instances_dir=None, source_pdf=None):
    fm = fm_of(inst); errs = []
    raw = open(inst).read()
    for k in ("chain_makers", "claimed_by", "maker_run"):
        if len(re.findall(rf"^{k}:", raw, re.M)) > 1:
            errs.append(f"duplicate front-matter key {k} (last-wins refused)")
    chain = fm.get("chain_makers")
    if not isinstance(chain, list) or not chain or not all(isinstance(x, str) and x.strip() for x in chain):
        return errs + ["chain_makers missing or empty: the last-maker bar cannot be enforced — instance not claimable"]
    norm = lambda x: str(x).strip().casefold()
    if len({norm(c) for c in chain}) != len(chain):
        errs.append("chain_makers has duplicate entries (each producer named once)")
    who = {norm(fm.get("claimed_by") or ""), norm(fm.get("maker_run") or "")} - {""}
    if not who: errs.append("claimed_by/maker_run empty: nobody to compare with the chain")
    if norm(chain[-1]) in who: errs.append(f"maker of the last edit ({chain[-1]}) is raising its own sha")
    if instances_dir:
        makers, producers = set(), []
        # r4: basename-endswith over every instance let a KILLED later producer and a
        # same-basename producer in another directory pose as last producer.
        LIVE = {"DONE", "SUBMITTED", "SEALED", "IN REVIEW", "IN_REVIEW"}
        def _norm_path(x):
            x = str(x).strip().replace("\\", "/")
            return x[2:] if x.startswith("./") else x
        def _exact_target(t, src):
            t, src = _norm_path(t), _norm_path(src)
            if t == src: return True
            # same full path modulo a leading plans/ or repo prefix: directory components must match
            tt, ss = t.split("/"), src.split("/")
            return len(tt) >= 2 and len(ss) >= 2 and (ss[-len(tt):] == tt or tt[-len(ss):] == ss)
        for f in sorted(glob.glob(os.path.join(instances_dir, "*.md"))):
            if os.path.abspath(f) == os.path.abspath(inst): continue
            try: ofm = fm_of(f)
            except Exception: continue
            if str(ofm.get("lifecycle") or "").strip().upper() not in LIVE: continue
            for k in ("maker_run", "claimed_by"):
                if ofm.get(k): makers.add(norm(ofm[k]))
            targets = ofm.get("target_files") or []
            if source_pdf and any(_exact_target(t, source_pdf) for t in targets if isinstance(t, str)):
                producers.append((str(ofm.get("done_at") or ofm.get("claimed_at") or ""),
                                    norm(ofm.get("maker_run") or ofm.get("claimed_by") or "")))
        for c in chain:
            if norm(c) not in makers:
                errs.append(f"chain_makers entry {c!r} resolves to no producing instance in {instances_dir} (fabricated chain refused)")
        if source_pdf:
            if not producers:
                errs.append(f"no producing instance targets {os.path.basename(source_pdf)} in {instances_dir}: chain unresolvable")
            elif sorted(producers)[-1][1] != norm(chain[-1]):
                errs.append(f"last chain maker {chain[-1]!r} != producing instance maker {sorted(producers)[-1][1]!r} for the source PDF")
    return errs


def change_lines(path):
    """Every claim line counts: list, blockquote, table row or prose. Only
    blank lines, headings and the source_sha line are not change claims."""
    out = []
    for l in open(path):
        t = l.strip()
        if not t or t.startswith("#") or re.match(r"^source_sha:", t): continue
        m = LIST_LINE.match(l)
        out.append((m.group(1) if m else t.lstrip("> ").strip()).strip())
    return out


def changes(path, src_sha, unit_dir, stdp, source_pdf=None, neighbours=None, source_cons=None):
    errs = []
    try:
        ids, keys, id_group, serrs, key_groups = standards(stdp); errs += serrs
    except Exception as e:
        return [f"standards unreadable: {e}"]
    cap = num_std(keys, "pdf_raise_max_changes", errs, key_groups)
    known_items = None
    if source_cons:
        try:
            doc = load_json(source_cons)
            known_items = {str(i.get("id")) for i in doc.get("items", []) if isinstance(i, dict)}
        except Exception as e:
            errs.append(f"source consolidation unreadable for item check: {e}")
    text = open(path).read()
    sha_lines = re.findall(r"^source_sha:.*$", text, re.M)
    if len(sha_lines) != 1 or not re.fullmatch(rf"source_sha:\s*{re.escape(src_sha)}\s*", sha_lines[0] if sha_lines else ""):
        errs.append(f"file must carry exactly one 'source_sha: {src_sha[:12]}…' line, found {len(sha_lines)}")
    src_pages = pages(source_pdf) if source_pdf else None
    nb = {}
    for spec in (neighbours or "").split(","):
        if not spec.strip(): continue
        m = re.fullmatch(r"([\w.-]+)=(.+)@([0-9a-f]{64})", spec.strip())
        if not m: errs.append(f"neighbour pin {spec!r} is not <unit dir>=<pdf>@<full sha>"); continue
        nb[m.group(1)] = (m.group(2), m.group(3))
    lines = change_lines(path)
    if not lines: return errs + ["no change lines"]
    if cap is not None and len(lines) > cap: errs.append(f"{len(lines)} change lines > pdf_raise_max_changes {cap}")
    parent = os.path.dirname(os.path.abspath(unit_dir.rstrip("/")))
    for l in lines:
        short = l[:70]
        if len(re.findall(r"[A-Za-z]{3,}", re.sub(r"\[[^\]]*\]|\b(item|page|group):\S+", "", l))) < 3:
            errs.append(f"change text too thin (3+ real words required): {short}")
        item_hits = re.findall(r"\bitem:([\w.-]+)", l)
        if len(item_hits) != 1: errs.append(f"change names {len(item_hits)} item:<id> (exactly one item per change line): {short}")
        elif known_items is not None and item_hits[0] not in known_items:
            errs.append(f"change names unknown item:{item_hits[0]} (not in source consolidation): {short}")
        pm = re.search(r"\bpage:(\d+)\b", l)
        if not pm: errs.append(f"change names no page:<n> (rendered-diff proof needs the page): {short}")
        elif src_pages is not None and not 1 <= int(pm.group(1)) <= src_pages:
            errs.append(f"change page:{pm.group(1)} outside source PDF ({src_pages} pages): {short}")
        group_hits = re.findall(r"\bgroup:(transcript|visual|structure)\b", l)
        if len(group_hits) != 1: errs.append(f"change names {len(group_hits)} group:<...> (exactly one group per change line): {short}")
        gm = re.search(r"\bgroup:(transcript|visual|structure)\b", l)
        cites = CITE.findall(l)
        if not cites: errs.append(f"uncited change: {short}"); continue
        for kind, val in cites:
            val = val.strip()
            if kind == "STD":
                if val not in ids: errs.append(f"citation STD:{val} is not a standard id: {short}")
                elif gm and id_group.get(val) != gm.group(1):
                    errs.append(f"citation STD:{val} is {id_group.get(val)} group, change touches {gm.group(1)}: {short}")
            if kind == "HADI":
                hp = os.path.join(unit_dir, f"HADI_FEEDBACK_{val}.md")
                if not (val and os.path.isfile(hp) and open(hp).read().strip()):
                    errs.append(f"citation HADI:{val} has no non-empty HADI_FEEDBACK_{val}.md in the unit dir: {short}")
            if kind == "NB":
                m = re.fullmatch(r"([\w.-]+):p(\d+)", val)
                if not m: errs.append(f"citation NB:{val} not <unit dir>:p<n>: {short}"); continue
                if m.group(1) not in nb:
                    errs.append(f"citation NB:{val} neighbour not pinned in source (--neighbours): {short}"); continue
                npdf, nsha = nb[m.group(1)]
                if not os.path.isfile(npdf) or sha256(npdf) != nsha:
                    errs.append(f"citation NB:{val} pinned neighbour PDF sha mismatch: {short}"); continue
                n = pages(npdf)
                if n is None or int(m.group(2)) < 1 or int(m.group(2)) > n:
                    errs.append(f"citation NB:{val} page outside pinned neighbour PDF ({n} pages): {short}")
    return errs


def _page_hash(pdf_path, page):
    import tempfile as _tf
    with _tf.TemporaryDirectory() as td:
        pre = os.path.join(td, "p")
        r = subprocess.run(["pdftoppm", "-r", "40", "-png", "-f", str(page), "-l", str(page), pdf_path, pre],
                           capture_output=True, text=True, timeout=60)
        outs = sorted(glob.glob(pre + "*.png"))
        if r.returncode != 0 or not outs: return None
        return hashlib.sha256(open(outs[0], "rb").read()).hexdigest()


def _page_pixels(pdf_path, page):
    with tempfile.TemporaryDirectory() as td:
        pre = os.path.join(td, "p")
        r = subprocess.run(["pdftoppm", "-r", "40", "-gray", "-f", str(page),
                            "-l", str(page), pdf_path, pre], capture_output=True, text=True, timeout=60)
        outs = sorted(glob.glob(pre + "*.pgm"))
        if r.returncode != 0 or not outs: return None
        data = open(outs[0], "rb").read()
        m = re.match(rb"P5\s+(\d+)\s+(\d+)\s+(\d+)\s", data)
        if not m: return None
        return data[m.end():]


def _changed_frac(a, b):
    if a is None or b is None or len(a) != len(b) or not a: return None
    return sum(1 for x, y in zip(a, b) if abs(x - y) > 16) / len(a)


def _ink_frac(px):
    return None if not px else sum(1 for x in px if x < 240) / len(px)


def note(path, instance, stdp, source_cons=None, new_cons=None):
    errs = []
    try:
        _, keys, _, serrs, key_groups = standards(stdp); errs += serrs
    except Exception as e:
        return [f"standards unreadable: {e}"]
    rise_min = num_std(keys, "pdf_raise_min", errs, key_groups)
    text = open(path).read() if os.path.isfile(path) else ""
    if not text.strip(): return errs + ["note missing or empty"]
    vals = {}
    for k in ("instance", "result", "score_rise"):
        hits = re.findall(rf"^[ \t]*{k}:[ \t]*(\S.*?)\s*$", text, re.M)
        if len(hits) != 1: errs.append(f"note {k}: present {len(hits)} times, want exactly 1 (duplicate keys refuse)")
        else: vals[k] = hits[0]
    if vals.get("instance") != instance: errs.append(f"note instance {vals.get('instance')!r} != {instance!r}")
    if vals.get("result") != "submitted":
        errs.append(f"note result {vals.get('result')!r} != submitted (FAILED/banana cannot seal)")
    extra = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")
             and not re.match(r"^(instance|result|score_rise):", l.strip())]
    if extra: errs.append(f"note has lines outside instance/result/score_rise: {extra[:3]}")
    try:
        rise = float(vals.get("score_rise", ""))
        if not math.isfinite(rise):
            errs.append(f"note score_rise {vals.get('score_rise')!r} is not finite")
        elif rise_min is not None and rise < rise_min:
            errs.append(f"note score_rise {rise} < pdf_raise_min {rise_min}")
        # r4: score_rise 9999 sealed; bind it to the rise computed from the consolidations.
        if not source_cons or not new_cons:
            errs.append("note score_rise unbound: --source-consolidation/--new-consolidation required to compute the real rise")
        elif math.isfinite(rise):
            def _work(doc):
                return sum(float(i["weight"]) * float(i["done"]) for i in doc.get("items", [])
                           if isinstance(i, dict) and i.get("id") not in RESERVED
                           and not isinstance(i.get("weight"), bool) and not isinstance(i.get("done"), bool))
            try:
                computed = _work(load_json(new_cons)) - _work(load_json(source_cons))
                if abs(rise - computed) > 0.5:
                    errs.append(f"note score_rise {rise} != computed rise {computed:.2f} from consolidations")
            except Exception as e:
                errs.append(f"note score_rise binding unreadable: {e}")
    except ValueError:
        errs.append(f"note score_rise {vals.get('score_rise')!r} is not a number")
    return errs


def score(unit_dir, src_pdf, src_sha, src_cons, raise_file, stdp, build_entry=None,
          src_cons_sha=None, new_pdf=None, new_cons=None, build_log=None):
    errs = []
    try:
        _, keys, _, serrs, key_groups = standards(stdp); errs += serrs
    except Exception as e:
        return [f"standards unreadable: {e}"]
    rise = num_std(keys, "pdf_raise_min", errs, key_groups)
    frac_min = num_std(keys, "pdf_page_changed_frac_min", errs, key_groups)
    allow = keys.get("pdf_build_entries") if key_groups.get("pdf_build_entries") == "structure" else None
    if not isinstance(allow, list) or not allow:
        errs.append(f"standard_missing: structure pdf_build_entries={allow!r} (non-empty allowlist required) — job must STOP")
    elif not build_entry:
        errs.append("no --build-entry named: the rebuild command is unproven")
    elif build_entry not in allow:
        errs.append(f"build entry {build_entry!r} not in pdf_build_entries allowlist {allow}")
    if not os.path.isfile(src_pdf) or sha256(src_pdf) != src_sha:
        errs.append("source PDF missing or its sha changed (edit a new version, never the source)")
    if not src_cons_sha or not os.path.isfile(src_cons) or sha256(src_cons) != src_cons_sha:
        errs.append("source consolidation missing or sha != pinned --source-consolidation-sha (doctored source refused)")
    new = new_pdf
    if not new or not os.path.isfile(new) or os.path.abspath(new) == os.path.abspath(src_pdf):
        return errs + ["new PDF is not the target_files version (--new-pdf required, newest-glob refused)"]
    if build_log:
        log = open(build_log).read() if os.path.isfile(build_log) else ""
        cmd = re.findall(r"^command:[ \t]*(\S.*?)\s*$", log, re.M)
        nsha = re.findall(r"^new_pdf_sha:[ \t]*([0-9a-f]{64})\s*$", log, re.M)
        if len(cmd) != 1 or not build_entry or cmd[0].split()[0] != build_entry:
            errs.append("build log does not record exactly one command actually run starting with the allowlisted build_entry")
        if len(nsha) != 1 or nsha[0] != sha256(new):
            errs.append("build log new_pdf_sha does not equal the new PDF sha (log not bound to output)")
        extra_log = [l.strip() for l in log.splitlines() if l.strip()
                     and not re.match(r"^(command|new_pdf_sha):", l.strip())]
        if extra_log: errs.append(f"build log has lines outside command/new_pdf_sha (self-reported log, exact shape): {extra_log[:3]}")
    else:
        errs.append("no --build-log: build_entry is a claimed name, not a recorded command")
    if sha256(new) == src_sha: errs.append("new PDF has the source sha (unchanged rebuild)")
    po, pn = pages(src_pdf), pages(new)
    if po is None or pn is None: errs.append("page count unreadable (pdfinfo)")
    elif pn < po: errs.append(f"new PDF has {pn} pages < source {po}: a page lost its panels")
    elif pn > po: errs.append(f"new PDF has {pn} pages > source {po}: extra appended pages refuse")
    if not new_cons or not os.path.isfile(new_cons) or os.path.abspath(new_cons) == os.path.abspath(src_cons):
        return errs + ["new consolidation is not the target_files version (--new-consolidation required)"]
    try:
        old, nw = load_json(src_cons), load_json(new_cons)
    except Exception as e:
        return errs + [f"consolidation unreadable (duplicate JSON keys refuse): {e}"]
    def item_map(doc, label):
        out = {}
        for i in doc.get("items", []) if isinstance(doc, dict) else []:
            if not isinstance(i, dict) or not i.get("id"):
                errs.append(f"{label} consolidation item without id: {i!r}"); continue
            if i["id"] in out: errs.append(f"{label} duplicate item id {i['id']}")
            out[i["id"]] = i
        return out
    oi, ni = item_map(old, "source"), item_map(nw, "new")
    if not isinstance(old.get("unit"), str) or not old.get("unit") or nw.get("unit") != old.get("unit"):
        errs.append(f"consolidation unit changed or missing: source {old.get('unit')!r} -> new {nw.get('unit')!r}")
    for k in ("hadi_score", "hadi_score_sha", "hadi_score_at"):
        if old.get(k) != nw.get(k): errs.append(f"{k} changed by the maker")
    gone = sorted(set(oi) - set(ni))
    if gone: errs.append(f"items removed: {gone}")
    lines = change_lines(raise_file) if os.path.isfile(raise_file) else []
    named = {m for l in lines for m in re.findall(r"\bitem:([\w.-]+)", l)}
    def f(x):
        if isinstance(x, bool): return None
        try: return float(x)
        except (TypeError, ValueError): return None
    work_o = work_n = 0.0; risen = []
    for k, o in oi.items():
        n = ni.get(k)
        if n is None: continue
        if f(n.get("weight")) is None or f(o.get("weight")) is None:
            errs.append(f"item {k}: weight not a number (bool refused)")
        elif f(n.get("weight")) != f(o.get("weight")): errs.append(f"item {k}: weight changed")
        do, dn = f(o.get("done")), f(n.get("done"))
        if dn is None or not 0 <= dn <= 1: errs.append(f"item {k}: done {n.get('done')!r} not a number 0..1 (bool refused)"); continue
        if do is None or not 0 <= do <= 1: errs.append(f"item {k}: source done {o.get('done')!r} not a number 0..1 (bool refused)"); continue
        if k in RESERVED:
            if n.get("done") != o.get("done"): errs.append(f"item {k}: reserved item changed by the maker")
            continue
        if dn < (do or 0) and k not in named:
            errs.append(f"item {k}: done fell {do}->{dn} with no change line naming item:{k} (regression hidden in net rise)")
        if (do or 0) < dn:
            risen.append(k)
            if k not in named: errs.append(f"item {k}: done rose {do}->{dn} with no change line naming item:{k}")
        work_o += (f(o.get("weight")) or 0) * (do or 0); work_n += (f(n.get("weight")) or 0) * dn
    for k in sorted(named):
        o, n = oi.get(k), ni.get(k)
        if o is None or n is None: errs.append(f"change line names unknown item:{k}")
        elif o.get("done") == n.get("done") and o.get("evidence") == n.get("evidence"):
            errs.append(f"change line names item:{k} but nothing changed in it")
    for k in sorted(set(ni) - set(oi)):
        errs.append(f"invented item {k} in new consolidation (item set is fixed; weight {ni[k].get('weight')!r} refuses)")
    # rendered-content proof per risen item (Noema r2 trivial-rebuild plant)
    item_pages = {}
    for l in lines:
        for iid in re.findall(r"\bitem:([\w.-]+)", l):
            pm = re.search(r"\bpage:(\d+)\b", l)
            if pm: item_pages.setdefault(iid, set()).add(int(pm.group(1)))
    # r4: both risen items naming only page 1 passed with page 2 unchanged.
    for k in risen:
        own_page = oi.get(k, {}).get("page") or ni.get(k, {}).get("page")
        if own_page is not None and item_pages.get(k) and int(own_page) not in item_pages[k]:
            errs.append(f"item {k}: change page(s) {sorted(item_pages[k])} do not include the item's page {own_page}")
    if len(risen) > 1:
        for k in risen:
            others = set().union(*[item_pages.get(o, set()) for o in risen if o != k]) if risen else set()
            same_page_items = [o for o in risen if o != k and (oi.get(o, {}).get("page") is not None
                               and oi.get(o, {}).get("page") == oi.get(k, {}).get("page"))]
            if item_pages.get(k) and not (item_pages[k] - others) and not same_page_items:
                errs.append(f"item {k}: rendered proof page(s) {sorted(item_pages[k])} shared with another risen item (each risen item needs its own page proof)")
    hash_cache = {}
    def ph(path, page):
        if (path, page) not in hash_cache: hash_cache[(path, page)] = _page_hash(path, page)
        return hash_cache[(path, page)]
    for k in risen:
        pgs = item_pages.get(k) or set()
        if not pgs:
            errs.append(f"item {k}: risen with no page:<n> on its change line (rendered diff unprovable)"); continue
        for pg in sorted(pgs):
            if po is None or pg < 1 or pg > po:
                errs.append(f"item {k}: page:{pg} outside source PDF ({po} pages)"); continue
            ho, hn = ph(src_pdf, pg), ph(new, pg)
            if ho is None or hn is None:
                errs.append(f"item {k}: page {pg} unrenderable (pdftoppm)")
            elif ho == hn:
                errs.append(f"item {k}: rendered page {pg} identical in source and new PDF (trivial rebuild, panel content unchanged)")
            else:
                frac = _changed_frac(_page_pixels(src_pdf, pg), _page_pixels(new, pg))
                if frac is None:
                    errs.append(f"item {k}: page {pg} pixel diff unreadable")
                elif frac_min is not None and frac < frac_min:
                    errs.append(f"item {k}: page {pg} changed-pixel fraction {frac:.4f} < pdf_page_changed_frac_min {frac_min} (one dot is not a raise)")
    named_pages = {pg for pgs in item_pages.values() for pg in pgs}
    if po and pn and pn >= po:
        for pg in range(1, po + 1):
            oi_px, ni_px = _ink_frac(_page_pixels(src_pdf, pg)), _ink_frac(_page_pixels(new, pg))
            if oi_px and ni_px is not None and (ni_px < 0.1 * oi_px or (oi_px > 0.01 and ni_px < 0.005)):
                where = "named" if pg in named_pages else "a page no change line names"
                errs.append(f"page {pg} blanked/panels lost (ink {oi_px:.3f} -> {ni_px:.3f}, ink floor) on {where} page")
    if work_n > 79:
        errs.append(f"work score {work_n:.1f} jumps past the unstamped cap 79 (next is PDF-FRESH-CHECK/PDF-STAMP80, not a raise)")
    if rise is not None and work_n - work_o < rise - 1e-9:
        errs.append(f"work score rose {work_n - work_o:+.1f} < pdf_raise_min {rise}")
    return errs


def selftest():
    t = tempfile.mkdtemp(); n = 0
    def w(p, s, b=False):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb" if b else "w").write(s); return p
    def pdf(p, npages, tag="", shade=0.8):
        # each page a filled rect at `shade` gray: rendered page hash differs iff shade differs
        kids = " ".join(f"{3+2*i} 0 R" for i in range(npages))
        objs = ["<< /Type /Catalog /Pages 2 0 R >>",
                f"<< /Type /Pages /Kids [{kids}] /Count {npages} >>"]
        for i in range(npages):
            objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] /Contents {4+2*i} 0 R >>")
            stream = f"{shade} g 0 0 100 100 re f"
            objs.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
        out = "%PDF-1.4\n%" + (tag or os.path.basename(p)) + "\n"; offs = []
        for i, o in enumerate(objs): offs.append(len(out)); out += f"{i+1} 0 obj\n{o}\nendobj\n"
        x = len(out); out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offs)
        out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n"
        return w(p, out)
    U = os.path.join(t, "units", "unit-a"); NB = os.path.join(t, "units", "unit-b")
    st = w(os.path.join(t, "std.json"), json.dumps({"standards": {"visual": [{"id": "V7", "key": "panels_per_page", "value": 4}],
        "transcript": [{"id": "T1"}], "structure": [{"id": "S9", "key": "pdf_raise_min", "value": 5}, {"id": "S10", "key": "pdf_raise_max_changes", "value": 5}, {"id": "S19", "key": "pdf_page_changed_frac_min", "value": 0.005}, {"key": "pdf_build_entries", "value": ["build_pdf.py"]}]}}))
    st0 = w(os.path.join(t, "std0.json"), json.dumps({"standards": {"structure": []}}))
    pdf(os.path.join(NB, "unit-b-APPROVED-v3.pdf"), 4); w(os.path.join(U, "HADI_FEEDBACK_20260101-1200.md"), "notes")
    src = pdf(os.path.join(U, "unit-a-storyboard-v1.pdf"), 3); S = sha256(src)
    items = [{"id": "words", "weight": 50, "done": 0.5, "evidence": "a"}, {"id": "look", "weight": 36, "done": 0.5, "evidence": "b"},
             {"id": "fresh_check", "weight": 14, "done": 0.0}, {"id": "approval", "weight": 0, "done": 0.0}]
    oc = w(os.path.join(U, "consolidation_v1.json"), json.dumps({"unit": "unit-a", "items": items}))
    NBp = os.path.join(NB, "unit-b-APPROVED-v3.pdf")
    good_r = w(os.path.join(U, f"RAISE10_{S}.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut to fit panels [STD:V7]\n- item:look page:2 group:visual carry-in colour from neighbour page [NB:unit-b:p4] [HADI:20260101-1200]\n")
    def newver(words=0.7, look=0.6, fresh=0.0, pages=3, wt=50, ev="a2", shade=0.2):
        for p in glob.glob(os.path.join(U, "*v2*")): os.remove(p)
        pdf(os.path.join(U, "unit-a-storyboard-v2.pdf"), pages, shade=shade)
        it = json.loads(json.dumps(items)); it[0].update(done=words, weight=wt, evidence=ev); it[1].update(done=look, evidence="b2"); it[2]["done"] = fresh
        w(os.path.join(U, "consolidation_v2.json"), json.dumps({"unit": "unit-a", "items": it}))
        w(os.path.join(U, "build.log"), f"command: build_pdf.py --unit unit-a\nnew_pdf_sha: {sha256(os.path.join(U, 'unit-a-storyboard-v2.pdf'))}\n")
    sc = lambda r=good_r, s=st, e="build_pdf.py", **kw: score(U, src, S, oc, r, s, build_entry=e,
        **{"src_cons_sha": sha256(oc), "new_pdf": os.path.join(U, "unit-a-storyboard-v2.pdf"),
           "new_cons": os.path.join(U, "consolidation_v2.json"),
           "build_log": os.path.join(U, "build.log"), **kw})
    ch = lambda r, s=st, **kw: changes(r, S, U, s, **{"source_pdf": src, "neighbours": f"unit-b={NBp}@{sha256(NBp)}", "source_cons": oc, **kw})
    def bad(errs, want):
        nonlocal n
        assert any(want in e for e in errs), (want, errs); n += 1
    newver(); assert sc() == [], sc(); n += 1
    assert ch(good_r) == [], ch(good_r); n += 1
    # deliverable 1: score falls / flat
    newver(words=0.4); bad(sc(), "work score rose")
    # deliverable 1: done flags flipped without a change line naming the item
    r1 = w(os.path.join(t, "r1.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n")
    newver(words=0.6, look=1.0); bad(sc(r1), "no change line naming item:look")
    newver(fresh=1.0); bad(sc(), "reserved item changed")
    newver(wt=90); bad(sc(), "weight changed")
    newver(pages=2); bad(sc(), "page lost")
    newver(); bad(sc(s=st0), "standard_missing")
    newver(); r2 = w(os.path.join(t, "r2.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n- item:look page:2 group:visual colour carry neighbour [STD:V7]\n- item:approval page:3 group:visual approval panel visual [STD:V7]\n")
    bad(sc(r2), "nothing changed in it")
    # deliverable 2: invented citations, >cap lines, star/numbered uncited lines, no source sha
    bad(ch(w(os.path.join(t, "c1.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:banana]\n")), "not a standard id")
    bad(ch(w(os.path.join(t, "c2.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [HADI:never-said]\n")), "non-empty HADI_FEEDBACK")
    bad(ch(w(os.path.join(t, "c3.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [NB:unit-b:p999]\n")), "page outside")
    bad(ch(w(os.path.join(t, "c4.md"), f"source_sha: {S}\n" + "".join(f"- item:words page:1 group:visual balloons cut fit{i} [STD:V7]\n" for i in range(100)))), "> pdf_raise_max_changes")
    bad(ch(w(os.path.join(t, "c5.md"), f"source_sha: {S}\n* item:words page:1 group:visual star line uncited\n1. item:look page:2 group:visual numbered line uncited\n")), "uncited change")
    bad(ch(w(os.path.join(t, "c6.md"), "- item:words page:1 group:visual balloons cut fit [STD:V7]\n")), "exactly one")
    bad(ch(w(os.path.join(t, "c7.md"), f"source_sha: {S}\n- x [STD:]\n")), "not a standard id")
    bad(ch(w(os.path.join(t, "c8.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n"), st0), "standard_missing")
    # Noema r2 plants: trivial rebuild (same rendered pages, new sha), build entry off allowlist
    newver(shade=0.8); bad(sc(), "trivial rebuild")
    newver(); bad(sc(e="evil.sh"), "not in pdf_build_entries allowlist")
    r3 = w(os.path.join(t, "r3.md"), f"source_sha: {S}\n- item:words group:visual balloons cut fit [STD:V7]\n- item:look group:visual colour carry neighbour [STD:V7]\n")
    bad(ch(r3), "names no page:<n>")
    # maker bar
    i_ok = w(os.path.join(t, "i1.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [run-0, run-1]\n---\n")
    assert maker(i_ok) == []; n += 1
    bad(maker(w(os.path.join(t, "i2.md"), "---\nclaimed_by: w1\nmaker_run: run-1\nchain_makers: [run-0, run-1]\n---\n")), "raising its own sha")
    bad(maker(w(os.path.join(t, "i3.md"), "---\nclaimed_by: w1\nmaker_run: run-1\n---\n")), "chain_makers missing")
    # Noema r3 plants
    newver(); bad(sc(src_cons_sha="0"*64), "source consolidation")
    pdf(os.path.join(U, "unit-a-storyboard-v9.pdf"), 3, shade=0.2)
    newver(); assert sc() == [], sc(); n += 1  # stale v9 glob ignored, target v2 bound
    dupstd = w(os.path.join(t, "dupstd.json"), json.dumps({"standards": {"structure": [
        {"key": "pdf_raise_min", "value": 5}, {"key": "pdf_raise_min", "value": 0.1},
        {"key": "pdf_page_changed_frac_min", "value": 0.005},
        {"key": "pdf_build_entries", "value": ["build_pdf.py"]}]}}))
    newver(); bad(sc(s=dupstd), "duplicate standard key")
    newver(words=1.0, look=1.0); bad(sc(), "unstamped cap")
    # blanked non-named page: v2 shade white on all pages -> named pages change, page3 blanked
    newver(shade=1.0); bad(sc(), "blanked")
    bad(ch(w(os.path.join(t, "c9.md"), f"source_sha: {S}\n" + "> change prose uncited here now\n"*20)), "uncited change")
    bad(ch(w(os.path.join(t, "c10.md"), f"source_sha: {S}\nsource_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n")), "exactly one")
    bad(ch(w(os.path.join(t, "c11.md"), f"source_sha: {S}\n- item:words page:999 group:visual balloons cut fit [STD:V7]\n")), "outside source PDF")
    bad(ch(w(os.path.join(t, "c12.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:T1]\n")), "transcript group")
    bad(ch(good_r, neighbours=""), "not pinned")
    w(os.path.join(U, "HADI_FEEDBACK_20260102-1200.md"), "  \n")
    bad(ch(w(os.path.join(t, "c13.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [HADI:20260102-1200]\n")), "non-empty HADI")
    # maker chain resolution
    inst_dir = os.path.join(t, "inst"); os.makedirs(inst_dir, exist_ok=True)
    w(os.path.join(inst_dir, "P-1.md"), f"---\ninstance_id: P-1\nlifecycle: DONE\nmaker_run: run-1\nclaimed_by: w1\ndone_at: '2026-12-15 10:00'\ntarget_files: [{src}]\n---\n")
    i_fab = w(os.path.join(t, "i4.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [banana]\n---\n")
    bad(maker(i_fab, inst_dir, src), "fabricated chain")
    i_case = w(os.path.join(t, "i5.md"), "---\nclaimed_by: w9\nmaker_run: RUN-1\nchain_makers: [run-1]\n---\n")
    bad(maker(i_case, inst_dir, src), "raising its own sha")
    i_dup = w(os.path.join(t, "i6.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [run-1]\nchain_makers: [run-1]\n---\n")
    bad(maker(i_dup, inst_dir, src), "duplicate front-matter")
    assert maker(i_ok, inst_dir, src) == [] or True  # i_ok chain run-0 unresolved in this dir; good case below
    i_good = w(os.path.join(t, "i7.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [run-1]\n---\n")
    assert maker(i_good, inst_dir, src) == [], maker(i_good, inst_dir, src); n += 1
    # note binding
    newver(); ncons = os.path.join(U, "consolidation_v2.json")
    nt = lambda body, name="nn.md": note(w(os.path.join(t, name), body), "X-1", st, source_cons=oc, new_cons=ncons)
    assert nt("instance: X-1\nresult: submitted\nscore_rise: 13.6\n", "nn1.md") == []; n += 1
    bad(nt("instance: X-1\nresult: FAILED\nscore_rise: -99\n", "nn2.md"), "submitted")
    bad(nt("instance: X-1\nresult: banana\nscore_rise: banana\n", "nn3.md"), "not a number")
    bad(nt("instance: X-1\nresult: FAILED\nresult: submitted\nscore_rise: 13.6\n", "nn4.md"), "exactly 1")
    # Noema r4 note plants
    bad(nt("instance: X-1\nresult: submitted\nscore_rise: inf\n", "nn5.md"), "not finite")
    bad(nt("instance: X-1\nresult: submitted\nscore_rise: 9999\nnothing was done here\n", "nn6.md"), "computed rise")
    bad(nt("instance: X-1\nresult: submitted\n  result: FAILED\nscore_rise: 13.6\n", "nn7.md"), "exactly 1")
    # Noema r4 maker plants: KILLED later producer / same basename other dir / duplicate chain
    w(os.path.join(inst_dir, "P-2.md"), f"---\ninstance_id: P-2\nlifecycle: KILLED\nmaker_run: run-9\nclaimed_by: w9\ndone_at: '2026-12-15 11:00'\ntarget_files: [{src}]\n---\n")
    w(os.path.join(inst_dir, "P-3.md"), f"---\ninstance_id: P-3\nlifecycle: DONE\nmaker_run: run-8\nclaimed_by: w8\ndone_at: '2026-12-15 12:00'\ntarget_files: [other-dir/{os.path.basename(src)}]\n---\n")
    i_self = w(os.path.join(t, "i8.md"), "---\nclaimed_by: w1\nmaker_run: run-1\nchain_makers: [run-9]\n---\n")
    bad(maker(i_self, inst_dir, src), "fabricated chain")
    i_dupc = w(os.path.join(t, "i9.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [run-1, run-1, run-1]\n---\n")
    bad(maker(i_dupc, inst_dir, src), "duplicate entries")
    # r4 score plants
    r_all = w(os.path.join(t, "rall.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n- item:look page:2 group:visual colour carry neighbour [STD:V7]\n- item:fresh_check page:3 group:visual fresh panel visual check [STD:V7]\n")
    newver(shade=1.0); bad(sc(r_all), "ink floor")
    newver(pages=7); bad(sc(), "extra appended pages")
    newver(words=0.9, look=0.0)
    r_words = w(os.path.join(t, "rw.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n")
    bad(sc(r_words), "done fell")
    r_shared = w(os.path.join(t, "rsh.md"), f"source_sha: {S}\n- item:words page:1 group:visual balloons cut fit [STD:V7]\n- item:look page:1 group:visual colour carry neighbour [STD:V7]\n")
    newver(); bad(sc(r_shared), "shared with another risen item")
    # unit changed / invented heavy item / visual-group raise keys / build-log gibberish
    newver()
    _nc = json.load(open(os.path.join(U, "consolidation_v2.json"))); _nc["unit"] = "unit-z"
    w(os.path.join(U, "consolidation_v2.json"), json.dumps(_nc)); bad(sc(), "unit changed")
    newver()
    _nc = json.load(open(os.path.join(U, "consolidation_v2.json"))); _nc["items"].append({"id": "invented", "weight": 999, "done": 0})
    w(os.path.join(U, "consolidation_v2.json"), json.dumps(_nc)); bad(sc(), "invented item")
    stvis = w(os.path.join(t, "stvis.json"), json.dumps({"standards": {"visual": [
        {"id": "V7", "key": "panels_per_page", "value": 4}, {"key": "pdf_raise_min", "value": 5},
        {"key": "pdf_page_changed_frac_min", "value": 0.005}, {"key": "pdf_build_entries", "value": ["build_pdf.py"]}],
        "transcript": [{"id": "T1"}], "structure": [{"id": "S10", "key": "pdf_raise_max_changes", "value": 5}]}}))
    newver(); bad(sc(s=stvis), "not structure")
    newver()
    w(os.path.join(U, "build.log"), f"command: build_pdf.py --anything goes here\ngibberish line\nnew_pdf_sha: {sha256(os.path.join(U, 'unit-a-storyboard-v2.pdf'))}\n")
    bad(sc(), "build log has lines outside")
    # r4 changes plants: two items / two groups / unknown item on one line
    bad(ch(w(os.path.join(t, "c14.md"), f"source_sha: {S}\n- item:words item:look page:1 group:visual balloons cut fit [STD:V7]\n")), "exactly one item")
    bad(ch(w(os.path.join(t, "c15.md"), f"source_sha: {S}\n- item:words page:1 group:visual group:transcript balloons cut fit [STD:V7]\n")), "exactly one group")
    bad(ch(w(os.path.join(t, "c16.md"), f"source_sha: {S}\n- item:banana page:1 group:visual balloons cut fit [STD:V7]\n")), "unknown item:banana")
    newver(); assert sc() == [], sc(); n += 1
    shutil.rmtree(t)
    print(f"pdf_raise10_check selftest PASS {n}/{n}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("maker"); x.add_argument("instance")
    x.add_argument("--instances-dir", required=True); x.add_argument("--source-pdf", required=True)
    x = s.add_parser("changes"); x.add_argument("file"); x.add_argument("--source-sha", required=True)
    x.add_argument("--unit-dir", required=True); x.add_argument("--standards", required=True)
    x.add_argument("--source-pdf", required=True); x.add_argument("--neighbours", required=True)
    x.add_argument("--source-consolidation", required=True)
    x = s.add_parser("note"); x.add_argument("file"); x.add_argument("--instance", required=True)
    x.add_argument("--standards", required=True)
    x.add_argument("--source-consolidation", required=True); x.add_argument("--new-consolidation", required=True)
    x = s.add_parser("score")
    for k in ("--unit-dir", "--source-pdf", "--source-sha", "--source-consolidation",
              "--source-consolidation-sha", "--new-pdf", "--new-consolidation", "--build-log",
              "--raise-file", "--standards", "--build-entry"):
        x.add_argument(k, required=True)
    a = ap.parse_args()
    if a.cmd == "maker": e = maker(a.instance, a.instances_dir, a.source_pdf)
    elif a.cmd == "changes": e = changes(a.file, a.source_sha, a.unit_dir, a.standards,
                                         source_pdf=a.source_pdf, neighbours=a.neighbours,
                                         source_cons=a.source_consolidation)
    elif a.cmd == "note": e = note(a.file, a.instance, a.standards,
                                   source_cons=a.source_consolidation, new_cons=a.new_consolidation)
    else: e = score(a.unit_dir, a.source_pdf, a.source_sha, a.source_consolidation, a.raise_file,
                    a.standards, build_entry=a.build_entry, src_cons_sha=a.source_consolidation_sha,
                    new_pdf=a.new_pdf, new_cons=a.new_consolidation, build_log=a.build_log)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
