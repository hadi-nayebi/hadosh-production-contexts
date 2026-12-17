#!/usr/bin/env python3
"""unit_pdfs.py - build the per-unit PDF manifest the live page's "Unit PDFs" menu reads.

Video-agnostic: everything is read from git (a local mirror of the jobs branch), nothing is hardcoded per unit.
For each unit 1..N it picks the newest PDF at ANY score (Hadi 2026-12-16 18:53: "a drop down menu link to all
final pdf for all units. Final version at any score"):

  primary  = the Hadi-stamped FINAL bytes (sha256 listed FINAL in context/units/unit-NN/STAMPS.md), else the
             highest unit-NN-storyboard-vK.pdf, else the newest other PDF under context/units/unit-NN/, else the
             newest job-instance PDF for the unit (e.g. PDF-ASSEMBLE-U<n>-*/unit-NN.pdf).
  alt      = when primary is not a FINAL stamp: the newest (by commit time) job-chain PDF that is not the
             primary (assembled test runs, execution drafts) - shown second, labelled test.

Scores: FINAL stamps -> APPROVED 100. Other files take their score from context/units/PDF_SCORES.json
({"<path under plans/>": {"score": 79, "kind": "internal", "note": "..."}}) when listed, else unscored.
URLs are raw.githubusercontent.com at the full commit SHA (immutable); sha256 is computed from the git blob.
--local-root: a storyboard version present only in the local tree (the jobs pusher refuses binary outside
job_instances/) is copied to --publish-dir and linked at --publish-base (the page's own host).
--scores: extra {"<plans-relative path>": {"score","kind","note"}} merged over PDF_SCORES.json.

usage: unit_pdfs.py --repo-dir ~/workspace/section-zero/repo [--ref FETCH_HEAD] [--units 14] --out unit_pdfs.json
       unit_pdfs.py --selftest
"""
import argparse, datetime, hashlib, json, re, subprocess, sys

PLANS = "section-zero/jobs/plans"
REPO = "hadi-nayebi/hadosh-production-contexts"


def git(repo_dir, *a, binary=False):
    r = subprocess.run(["git", "-C", repo_dir, *a], capture_output=True)
    if r.returncode:
        raise SystemExit("git %s failed: %s" % (" ".join(a), r.stderr.decode()[:300]))
    return r.stdout if binary else r.stdout.decode()


def unit_of(rel, n_units):
    """unit number a plans-relative PDF path belongs to, or None."""
    m = re.match(r"context/units/unit-(\d\d)(?:/|-)", rel)
    if m:
        return int(m.group(1))
    m = re.match(r"job_instances/PDF-[A-Z-]+-U(\d+)-[^/]+/[^/]+\.pdf$", rel)
    if m:
        return int(m.group(1))
    return None


def version_of(rel):
    name = rel.rsplit("/", 1)[-1]
    m = re.search(r"-v(\d+)\.pdf$", name) or re.search(r"APPROVED-v(\d+)", name)
    if m:
        return "v" + m.group(1)
    m = re.match(r"job_instances/PDF-([A-Z-]+?)-U\d+-(\w+)-(R\d+\w*)/", rel)
    if m:
        return "%s %s (%s)" % (m.group(1).lower(), m.group(3), m.group(2))
    return name[:-4]


def pick(paths, finals_sha, sha_of, ctime):
    """returns (primary, alt) plans-relative paths for one unit; pure given its callables (selftested)."""
    if not paths:
        return None, None
    ctx = [p for p in paths if p.startswith("context/")]
    approved = [p for p in ctx if "APPROVED" in p]
    for p in approved:                      # only bytes matching a FINAL stamp count as approved
        if sha_of(p) in finals_sha:
            return p, None
    sb = [p for p in ctx if re.search(r"storyboard-v\d+\.pdf$", p)]
    if sb:
        primary = max(sb, key=lambda p: int(re.search(r"-v(\d+)\.pdf$", p).group(1)))
    else:
        other = [p for p in ctx if p not in approved] or [p for p in paths if p not in approved]
        primary = max(other, key=ctime) if other else None
    chain = [p for p in paths if p != primary and p not in sb and p not in approved
             and (p.startswith("job_instances/") or re.search(r"-exec\d+\.pdf$", p))]
    alt = max(chain, key=ctime) if chain else None
    return primary, alt


def build(repo_dir, ref, n_units, local_root=None, publish_dir=None, publish_base=None, scores_file=None):
    commit = git(repo_dir, "rev-parse", ref).strip()
    files = [l for l in git(repo_dir, "ls-tree", "-r", "--name-only", commit, "--",
                            PLANS + "/context/units", PLANS + "/job_instances").splitlines()
             if l.lower().endswith(".pdf")]
    rels = [f[len(PLANS) + 1:] for f in files]
    try:
        scores = json.loads(git(repo_dir, "show", "%s:%s/context/units/PDF_SCORES.json" % (commit, PLANS)))
    except SystemExit:
        scores = {}
    if scores_file:
        scores.update(json.load(open(scores_file)))
    shas, times = {}, {}
    # LOCAL-NEWER: storyboards that exist only in the local working tree (the jobs-branch pusher refuses binary
    # outside job_instances/) are published beside the page when their version is newer than git's.
    local = {}
    if local_root:
        import glob, os
        for f in glob.glob(os.path.join(local_root, "unit-*", "unit-*-storyboard-v*.pdf")):
            rel = "context/units/" + os.path.relpath(f, local_root)
            if rel not in rels:
                local[rel] = f
                rels.append(rel)

    def sha_of(rel):
        if rel in local and rel not in shas:
            shas[rel] = hashlib.sha256(open(local[rel], "rb").read()).hexdigest()
        if rel not in shas:
            shas[rel] = hashlib.sha256(git(repo_dir, "cat-file", "blob", "%s:%s/%s" % (commit, PLANS, rel),
                                           binary=True)).hexdigest()
        return shas[rel]

    def ctime(rel):
        if rel in local and rel not in times:
            import os
            times[rel] = int(os.path.getmtime(local[rel]))
        if rel not in times:
            out = git(repo_dir, "log", "-1", "--format=%ct", commit, "--", PLANS + "/" + rel).strip()
            times[rel] = int(out or 0)
        return times[rel]

    def entry(rel, approved):
        sc = scores.get(rel, {})
        if rel in local:
            import os, shutil
            name = rel.rsplit("/", 1)[-1]
            if not (publish_dir and publish_base):
                raise SystemExit("local-only pick %s needs --publish-dir and --publish-base" % rel)
            os.makedirs(publish_dir, exist_ok=True)
            shutil.copyfile(local[rel], os.path.join(publish_dir, name))
            e = {"file": rel, "version": version_of(rel), "url": publish_base.rstrip("/") + "/" + name,
                 "where": "published beside the page (not yet on %s)" % ref}
        else:
            raw = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (REPO, commit, PLANS, rel)
            e = {"file": rel, "version": version_of(rel), "url": raw,
                 "view": "https://github.com/%s/blob/%s/%s/%s" % (REPO, commit, PLANS, rel)}
        e.update({
             "sha256": sha_of(rel),
             "committed": datetime.datetime.fromtimestamp(ctime(rel), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")})
        if approved:
            e.update(status="APPROVED", score=100, score_kind="Hadi stamp FINAL")
        else:
            e.update(status="test" if rel.startswith("job_instances/") else "draft",
                     score=sc.get("score"), score_kind=sc.get("kind"), note=sc.get("note"))
        return e

    units = []
    for n in range(1, n_units + 1):
        nn = "%02d" % n
        paths = [r for r in rels if unit_of(r, n_units) == n]
        finals = set()
        try:
            st = git(repo_dir, "show", "%s:%s/context/units/unit-%s/STAMPS.md" % (commit, PLANS, nn))
            finals = {m.group(1) for m in re.finditer(r"\|\s*([0-9a-f]{64})\s*\|[^\n]*\|\s*FINAL\s*\|", st)}
        except SystemExit:
            pass
        label = "Unit %d" % n
        try:
            u = json.loads(git(repo_dir, "show", "%s:%s/context/compartments/unit-%s.json" % (commit, PLANS, nn)))["unit"]
            label = u.get("name") or label
        except (SystemExit, KeyError, ValueError):
            pass
        primary, alt = pick(paths, finals, sha_of, ctime)
        units.append({"unit": n, "id": "unit-" + nn, "label": label,
                      "primary": entry(primary, primary and sha_of(primary) in finals) if primary else None,
                      "alt": entry(alt, False) if alt else None})
    return {"schema": "unit_pdfs/1",
            "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "source": {"repo": REPO, "ref": ref, "commit": commit, "plans": PLANS},
            "units": units}


def selftest():
    ok = True
    def chk(name, got, want):
        nonlocal ok
        good = got == want
        ok &= good
        print(("PASS " if good else "FAIL ") + name + ("" if good else " got %r want %r" % (got, want)))
    t = {"context/units/unit-02-APPROVED-v5.pdf": 1, "context/units/unit-02/unit-02-storyboard-v5.pdf": 2,
         "context/units/unit-07/unit-07-storyboard-v7.pdf": 3, "context/units/unit-07/unit07-v6-next-exec1341.pdf": 9,
         "context/units/unit-07/unit07-v6-next-exec1211.pdf": 5, "job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf": 8,
         "context/units/unit-08/unit-08-storyboard-v2.pdf": 4, "context/units/unit-08/unit-08-storyboard-v10.pdf": 1}
    sha = {"context/units/unit-02-APPROVED-v5.pdf": "aa"}
    s, c = (lambda p: sha.get(p, "zz")), (lambda p: t[p])
    chk("approved bytes matching FINAL win", pick(["context/units/unit-02-APPROVED-v5.pdf",
        "context/units/unit-02/unit-02-storyboard-v5.pdf"], {"aa"}, s, c), ("context/units/unit-02-APPROVED-v5.pdf", None))
    chk("APPROVED name without FINAL sha is NOT approved", pick(["context/units/unit-02-APPROVED-v5.pdf",
        "context/units/unit-02/unit-02-storyboard-v5.pdf"], {"bb"}, s, c)[0], "context/units/unit-02/unit-02-storyboard-v5.pdf")
    chk("highest storyboard version numeric (v10 > v2), alt = newest chain pdf", pick(["context/units/unit-08/unit-08-storyboard-v2.pdf",
        "context/units/unit-08/unit-08-storyboard-v10.pdf", "job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"], set(), s, c),
        ("context/units/unit-08/unit-08-storyboard-v10.pdf", "job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"))
    chk("exec drafts: alt is newest by commit time", pick(["context/units/unit-07/unit-07-storyboard-v7.pdf",
        "context/units/unit-07/unit07-v6-next-exec1211.pdf", "context/units/unit-07/unit07-v6-next-exec1341.pdf"], set(), s, c),
        ("context/units/unit-07/unit-07-storyboard-v7.pdf", "context/units/unit-07/unit07-v6-next-exec1341.pdf"))
    chk("only a test assemble -> primary test, no alt", pick(["job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"], set(), s, c),
        ("job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf", None))
    chk("no pdf -> none", pick([], set(), s, c), (None, None))
    chk("unit_of root approved", unit_of("context/units/unit-03-APPROVED-v5.pdf", 14), 3)
    chk("unit_of assemble", unit_of("job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf", 14), 12)
    chk("unit_of unrelated", unit_of("job_instances/PDF-FRESH-CHECK-U8-ravi-R1/notes.md", 14), None)
    chk("version assemble", version_of("job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf"), "assemble R5 (ravi)")
    print("selftest " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir"); ap.add_argument("--ref", default="FETCH_HEAD")
    ap.add_argument("--units", type=int, default=14); ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--local-root", help="local context/units dir; newer storyboards there are published")
    ap.add_argument("--publish-dir"); ap.add_argument("--publish-base"); ap.add_argument("--scores")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    m = build(a.repo_dir, a.ref, a.units, a.local_root, a.publish_dir, a.publish_base, a.scores)
    txt = json.dumps(m, indent=1, ensure_ascii=False) + "\n"
    if a.out:
        open(a.out, "w").write(txt)
    else:
        sys.stdout.write(txt)
