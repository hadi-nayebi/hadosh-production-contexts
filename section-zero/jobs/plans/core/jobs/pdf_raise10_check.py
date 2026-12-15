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
import sys, os, re, json, glob, argparse, hashlib, subprocess, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
RESERVED = {"fresh_check", "approval"}
LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
CITE = re.compile(r"\[(STD|HADI|NB):([^\]]*)\]")


def fm_of(path):
    import yaml
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def standards(path):
    d = json.load(open(path)); d = d.get("standards", d) if isinstance(d, dict) else {}
    ids, keys = set(), {}
    for g, v in (d.items() if isinstance(d, dict) else []):
        if isinstance(v, list):
            for x in v:
                if isinstance(x, dict):
                    if x.get("id"): ids.add(str(x["id"]))
                    if x.get("key"): keys[x["key"]] = x.get("value")
        elif isinstance(v, dict):
            keys.update(v)
    return ids, keys


def num_std(keys, k, errs):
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


def maker(inst):
    fm = fm_of(inst); errs = []
    chain = fm.get("chain_makers")
    if not isinstance(chain, list) or not chain or not all(isinstance(x, str) and x.strip() for x in chain):
        return ["chain_makers missing or empty: the last-maker bar cannot be enforced — instance not claimable"]
    who = {str(fm.get("claimed_by") or "").strip(), str(fm.get("maker_run") or "").strip()} - {""}
    if not who: errs.append("claimed_by/maker_run empty: nobody to compare with the chain")
    if chain[-1].strip() in who: errs.append(f"maker of the last edit ({chain[-1]}) is raising its own sha")
    return errs


def change_lines(path):
    return [m.group(1).strip() for l in open(path) for m in [LIST_LINE.match(l)] if m]


def changes(path, src_sha, unit_dir, stdp):
    errs = []
    ids, keys = standards(stdp)
    cap = num_std(keys, "pdf_raise_max_changes", errs)
    text = open(path).read()
    if not re.search(rf"^source_sha:\s*{re.escape(src_sha)}\s*$", text, re.M):
        errs.append(f"file does not name its source sha (line 'source_sha: {src_sha[:12]}…')")
    lines = change_lines(path)
    if not lines: return errs + ["no change lines"]
    if cap is not None and len(lines) > cap: errs.append(f"{len(lines)} change lines > pdf_raise_max_changes {cap}")
    parent = os.path.dirname(os.path.abspath(unit_dir.rstrip("/")))
    for l in lines:
        short = l[:70]
        if not re.search(r"\bitem:[\w.-]+", l): errs.append(f"change names no item:<id>: {short}")
        if not re.search(r"\bpage:\d+\b", l): errs.append(f"change names no page:<n> (rendered-diff proof needs the page): {short}")
        cites = CITE.findall(l)
        if not cites: errs.append(f"uncited change: {short}"); continue
        for kind, val in cites:
            val = val.strip()
            if kind == "STD" and val not in ids: errs.append(f"citation STD:{val} is not a standard id: {short}")
            if kind == "HADI" and not (val and os.path.isfile(os.path.join(unit_dir, f"HADI_FEEDBACK_{val}.md"))):
                errs.append(f"citation HADI:{val} has no HADI_FEEDBACK_{val}.md in the unit dir: {short}")
            if kind == "NB":
                m = re.fullmatch(r"([\w.-]+):p(\d+)", val)
                if not m: errs.append(f"citation NB:{val} not <unit dir>:p<n>: {short}"); continue
                nd = os.path.join(parent, m.group(1))
                pdfs = sorted(glob.glob(os.path.join(nd, "*APPROVED*.pdf")) or glob.glob(os.path.join(nd, "*storyboard-v*.pdf")), key=_vk)
                if os.path.abspath(nd) == os.path.abspath(unit_dir) or not pdfs:
                    errs.append(f"citation NB:{val} names no neighbour PDF: {short}"); continue
                n = pages(pdfs[-1])
                if n is None or int(m.group(2)) < 1 or int(m.group(2)) > n:
                    errs.append(f"citation NB:{val} page outside neighbour PDF ({n} pages): {short}")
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


def score(unit_dir, src_pdf, src_sha, src_cons, raise_file, stdp, build_entry=None):
    errs = []
    _, keys = standards(stdp)
    rise = num_std(keys, "pdf_raise_min", errs)
    allow = keys.get("pdf_build_entries")
    if not isinstance(allow, list) or not allow:
        errs.append(f"standard_missing: structure pdf_build_entries={allow!r} (non-empty allowlist required) — job must STOP")
    elif not build_entry:
        errs.append("no --build-entry named: the rebuild command is unproven")
    elif build_entry not in allow:
        errs.append(f"build entry {build_entry!r} not in pdf_build_entries allowlist {allow}")
    if not os.path.isfile(src_pdf) or sha256(src_pdf) != src_sha:
        errs.append("source PDF missing or its sha changed (edit a new version, never the source)")
    pdfs = sorted(glob.glob(os.path.join(unit_dir, "*storyboard-v*.pdf")), key=_vk)
    new = pdfs[-1] if pdfs else None
    if not new or os.path.abspath(new) == os.path.abspath(src_pdf): return errs + ["no new storyboard PDF version newer than the source"]
    if sha256(new) == src_sha: errs.append("new PDF has the source sha (unchanged rebuild)")
    po, pn = pages(src_pdf), pages(new)
    if po is None or pn is None: errs.append("page count unreadable (pdfinfo)")
    elif pn < po: errs.append(f"new PDF has {pn} pages < source {po}: a page lost its panels")
    cs = sorted(glob.glob(os.path.join(unit_dir, "consolidation*.json")), key=_vk)
    if not cs or os.path.abspath(cs[-1]) == os.path.abspath(src_cons): return errs + ["no new consolidation version"]
    try:
        old, nw = json.load(open(src_cons)), json.load(open(cs[-1]))
    except Exception as e:
        return errs + [f"consolidation unreadable: {e}"]
    oi = {i.get("id"): i for i in old.get("items", []) if isinstance(i, dict)}
    ni = {i.get("id"): i for i in nw.get("items", []) if isinstance(i, dict)}
    for k in ("hadi_score", "hadi_score_sha", "hadi_score_at"):
        if old.get(k) != nw.get(k): errs.append(f"{k} changed by the maker")
    gone = sorted(set(oi) - set(ni))
    if gone: errs.append(f"items removed: {gone}")
    lines = change_lines(raise_file) if os.path.isfile(raise_file) else []
    named = {m for l in lines for m in re.findall(r"\bitem:([\w.-]+)", l)}
    def f(x):
        try: return float(x)
        except (TypeError, ValueError): return None
    work_o = work_n = 0.0; risen = []
    for k, o in oi.items():
        n = ni.get(k)
        if n is None: continue
        if f(n.get("weight")) != f(o.get("weight")): errs.append(f"item {k}: weight changed")
        do, dn = f(o.get("done")), f(n.get("done"))
        if dn is None or not 0 <= dn <= 1: errs.append(f"item {k}: done {n.get('done')!r} not a number 0..1"); continue
        if k in RESERVED:
            if n.get("done") != o.get("done"): errs.append(f"item {k}: reserved item changed by the maker")
            continue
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
        if f(ni[k].get("done")): errs.append(f"new item {k} arrives with done>0 (new items start at 0)")
    # rendered-content proof per risen item (Noema r2 trivial-rebuild plant)
    item_pages = {}
    for l in lines:
        for iid in re.findall(r"\bitem:([\w.-]+)", l):
            pm = re.search(r"\bpage:(\d+)\b", l)
            if pm: item_pages.setdefault(iid, set()).add(int(pm.group(1)))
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
        "structure": [{"id": "S9", "key": "pdf_raise_min", "value": 5}, {"id": "S10", "key": "pdf_raise_max_changes", "value": 5}, {"key": "pdf_build_entries", "value": ["build_pdf.py"]}]}}))
    st0 = w(os.path.join(t, "std0.json"), json.dumps({"standards": {"structure": []}}))
    pdf(os.path.join(NB, "unit-b-APPROVED-v3.pdf"), 4); w(os.path.join(U, "HADI_FEEDBACK_20260101-1200.md"), "notes")
    src = pdf(os.path.join(U, "unit-a-storyboard-v1.pdf"), 3); S = sha256(src)
    items = [{"id": "words", "weight": 50, "done": 0.5, "evidence": "a"}, {"id": "look", "weight": 36, "done": 0.5, "evidence": "b"},
             {"id": "fresh_check", "weight": 14, "done": 0.0}, {"id": "approval", "weight": 0, "done": 0.0}]
    oc = w(os.path.join(U, "consolidation_v1.json"), json.dumps({"items": items}))
    good_r = w(os.path.join(U, f"RAISE10_{S}.md"), f"source_sha: {S}\n- item:words page:1 balloons cut to fit [STD:V7]\n- item:look page:2 carry-in colour from neighbour [NB:unit-b:p4] [HADI:20260101-1200]\n")
    def newver(words=0.7, look=0.6, fresh=0.0, pages=3, wt=50, ev="a2", shade=0.2):
        for p in glob.glob(os.path.join(U, "*v2*")): os.remove(p)
        pdf(os.path.join(U, "unit-a-storyboard-v2.pdf"), pages, shade=shade)
        it = json.loads(json.dumps(items)); it[0].update(done=words, weight=wt, evidence=ev); it[1].update(done=look, evidence="b2"); it[2]["done"] = fresh
        w(os.path.join(U, "consolidation_v2.json"), json.dumps({"items": it}))
    sc = lambda r=good_r, s=st, e="build_pdf.py": score(U, src, S, oc, r, s, build_entry=e)
    ch = lambda r, s=st: changes(r, S, U, s)
    def bad(errs, want):
        nonlocal n
        assert any(want in e for e in errs), (want, errs); n += 1
    newver(); assert sc() == [], sc(); n += 1
    assert ch(good_r) == [], ch(good_r); n += 1
    # deliverable 1: score falls / flat
    newver(words=0.4); bad(sc(), "work score rose")
    # deliverable 1: done flags flipped without a change line naming the item
    r1 = w(os.path.join(t, "r1.md"), f"source_sha: {S}\n- item:words page:1 balloons [STD:V7]\n")
    newver(words=0.6, look=1.0); bad(sc(r1), "no change line naming item:look")
    newver(fresh=1.0); bad(sc(), "reserved item changed")
    newver(wt=90); bad(sc(), "weight changed")
    newver(pages=2); bad(sc(), "page lost")
    newver(); bad(sc(s=st0), "standard_missing")
    newver(); r2 = w(os.path.join(t, "r2.md"), f"source_sha: {S}\n- item:words page:1 x [STD:V7]\n- item:look page:2 y [STD:V7]\n- item:approval page:3 z [STD:V7]\n")
    bad(sc(r2), "nothing changed in it")
    # deliverable 2: invented citations, >cap lines, star/numbered uncited lines, no source sha
    bad(ch(w(os.path.join(t, "c1.md"), f"source_sha: {S}\n- item:words x [STD:banana]\n")), "not a standard id")
    bad(ch(w(os.path.join(t, "c2.md"), f"source_sha: {S}\n- item:words x [HADI:never-said]\n")), "no HADI_FEEDBACK")
    bad(ch(w(os.path.join(t, "c3.md"), f"source_sha: {S}\n- item:words x [NB:unit-b:p999]\n")), "page outside")
    bad(ch(w(os.path.join(t, "c4.md"), f"source_sha: {S}\n" + "".join(f"- item:words x{i} [STD:V7]\n" for i in range(100)))), "> pdf_raise_max_changes")
    bad(ch(w(os.path.join(t, "c5.md"), f"source_sha: {S}\n* item:words star uncited\n1. item:look numbered uncited\n")), "uncited change")
    bad(ch(w(os.path.join(t, "c6.md"), "- item:words x [STD:V7]\n")), "source sha")
    bad(ch(w(os.path.join(t, "c7.md"), f"source_sha: {S}\n- x [STD:]\n")), "not a standard id")
    bad(ch(w(os.path.join(t, "c8.md"), f"source_sha: {S}\n- item:words x [STD:V7]\n"), st0), "standard_missing")
    # Noema r2 plants: trivial rebuild (same rendered pages, new sha), build entry off allowlist
    newver(shade=0.8); bad(sc(), "trivial rebuild")
    newver(); bad(sc(e="evil.sh"), "not in pdf_build_entries allowlist")
    r3 = w(os.path.join(t, "r3.md"), f"source_sha: {S}\n- item:words balloons [STD:V7]\n- item:look colour [STD:V7]\n")
    bad(ch(r3), "names no page:<n>")
    # maker bar
    i_ok = w(os.path.join(t, "i1.md"), "---\nclaimed_by: w2\nmaker_run: run-2\nchain_makers: [run-0, run-1]\n---\n")
    assert maker(i_ok) == []; n += 1
    bad(maker(w(os.path.join(t, "i2.md"), "---\nclaimed_by: w1\nmaker_run: run-1\nchain_makers: [run-0, run-1]\n---\n")), "raising its own sha")
    bad(maker(w(os.path.join(t, "i3.md"), "---\nclaimed_by: w1\nmaker_run: run-1\n---\n")), "chain_makers missing")
    shutil.rmtree(t)
    print(f"pdf_raise10_check selftest PASS {n}/{n}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit(0)
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("maker"); x.add_argument("instance")
    x = s.add_parser("changes"); x.add_argument("file"); x.add_argument("--source-sha", required=True)
    x.add_argument("--unit-dir", required=True); x.add_argument("--standards", required=True)
    x = s.add_parser("score")
    for k in ("--unit-dir", "--source-pdf", "--source-sha", "--source-consolidation", "--raise-file", "--standards", "--build-entry"):
        x.add_argument(k, required=True)
    a = ap.parse_args()
    if a.cmd == "maker": e = maker(a.instance)
    elif a.cmd == "changes": e = changes(a.file, a.source_sha, a.unit_dir, a.standards)
    else: e = score(a.unit_dir, a.source_pdf, a.source_sha, a.source_consolidation, a.raise_file, a.standards, build_entry=a.build_entry)
    print("\n".join(e) or "PASS"); sys.exit(1 if e else 0)
