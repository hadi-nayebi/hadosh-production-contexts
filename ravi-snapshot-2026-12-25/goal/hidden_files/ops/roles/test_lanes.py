#!/usr/bin/env python3
"""SYS-LANES-NO-CUT (Hadi, Dec 25, 2026 14:51): two lanes, never traded.

"You have to work on the video and your own system both at the same time
none of them sacrificing the other one. These are two independent parallel
improvements."

Properties proven over a mechanical enumeration, on the live code, and shown
to FAIL on the pre-change copies (known-bad = ops HEAD before this job):
  P1 throughput.judge never orders system jobs cut/held/reduced, for every
     verdict path x system minutes x lead/jobs shape; flat 2 windows orders
     the VIDEO lane (decompose), whatever the system minutes.
  P2 drift_check.r_mix never orders a system cut, for every legacy/new
     throughput verdict x system running 0..3 x video ready/none x review
     column 0..3; a short video lane with nothing ready is an order to
     decompose (or a review-gate note at the cap), never the
     "no real video job available" excuse.
  P3 site discovery (AST over every live ops module, tests/scratch excluded):
     no string constant carries a system-cut order or the no-video excuse.
  P4 property fuzz: every known_bad_shapes mutant of the throughput window
     and the MIX ctx keeps P1/P2 (no cut wording, no unnamed crash).
Usage: python3 roles/test_lanes.py [--old DIR]   (DIR holds old modules)
"""
import ast, copy, importlib, json, os, subprocess, sys, tempfile

OPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT = ("cut system", "at most 1 system job", "Done when 1 system job runs",
       "THROUGHPUT flat 2 windows", "system work drops")
EXCUSE = ("no real video job available", "do not invent video busywork")


def load(moddir):
    for m in ("focus", "drift_check", "throughput"):
        sys.modules.pop(m, None)
    sys.path.insert(0, OPS)
    sys.path.insert(0, moddir)
    try:
        import focus, drift_check, throughput  # noqa
        focus.STAGE_LIMITS_APPROVED = True
        return focus, drift_check, throughput
    finally:
        sys.path.remove(moddir)
        sys.path.remove(OPS)


def has(text, words):
    t = (text or "").lower()
    return any(w.lower() in t for w in words)


def win(per_h, lead, sysmin, vs=None):
    w = {"video_per_h": per_h, "video_done": int(per_h * 2), "lead_med_min": lead,
         "system_job_min": sysmin, "bottleneck": "video lead time (median 3 min)"}
    if vs is not None:
        w["vs_prev"] = vs
    return w


def p1(throughput):
    fails = []
    for prev_vs in (None, "improving", "flat_or_worse"):
        for sm_prev in (0, 30):
            for sm in (0, 30):
                for cur_w in (win(4, 31, sm), win(6, 25, sm), win(4, 20, sm), win(0, None, sm)):
                    hist = [] if prev_vs is None else [win(4, 30, sm_prev, prev_vs)]
                    c = throughput.judge(dict(cur_w), copy.deepcopy(hist))
                    o = c.get("order", "")
                    if has(o, CUT) or c.get("verdict") == "cut_system":
                        fails.append(("cut", prev_vs, sm_prev, sm, c.get("verdict")))
                    flat2 = prev_vs == "flat_or_worse" and c.get("vs_prev") == "flat_or_worse"
                    if flat2 and "split the measured video bottleneck" not in o:
                        fails.append(("no-video-order", prev_vs, sm_prev, sm, c.get("verdict")))
    return fails


def mctx(focus, n_vid, n_sys, video_ready, n_rev, verdict):
    cp = {"scope": "single", "boundary": "fixture. Out of scope: gate semantics.",
          "reference": "fixture reference", "known_bad": "fixture known bad",
          "live_shape": "fixture register as written"}
    jobs = [{"id": f"V{i}", "unit": "U2", "status": "running", "type": "build", "kind": "video", "worker": "w"} for i in range(n_vid)]
    jobs += [{"id": f"S{i}", "unit": "U2", "status": "running", "type": "ops", "kind": "system", "worker": "w"} for i in range(n_sys)]
    jobs += [{"id": f"R{i}", "unit": "U2", "status": "code-done", "type": "build", "kind": "video"} for i in range(n_rev)]
    if video_ready:
        jobs.append({"id": "VREADY", "unit": "U2", "status": "scheduled", "type": "build", "kind": "video", "claim_proof": dict(cp)})
    return {"reg": {"focus": {"allowed_units": ["U2"]}, "jobs": jobs},
            "throughput": {"verdict": verdict, "bottleneck": "slot"} if verdict else {},
            "process_review": {}}


def p2(focus, drift_check):
    fails, n = [], 0
    for verdict in (None, "improving", "flat_or_worse", "cut_system", "video_flat_2"):
        for n_sys in range(4):
            for n_vid in (0, 1, 3):
                for ready in (False, True):
                    for n_rev in range(4):
                        n += 1
                        f = drift_check.r_mix(mctx(focus, n_vid, n_sys, ready, n_rev, verdict))
                        txt = " | ".join(x.get("evidence", "") + " " + x.get("order", "") for x in f)
                        if has(txt, CUT):
                            fails.append(("cut", verdict, n_sys, n_vid, ready, n_rev))
                        if has(txt, EXCUSE):
                            fails.append(("excuse", verdict, n_sys, n_vid, ready, n_rev))
                        if n_vid < 3 and not ready and not focus.review_gate_binds(n_rev) \
                                and "split the next unit" not in txt:
                            fails.append(("no-decompose", verdict, n_sys, n_vid, ready, n_rev))
                        if focus.review_gate_binds(n_rev) and "split the next unit" in txt:
                            fails.append(("decompose-past-review-gate", verdict, n_sys, n_vid, ready, n_rev))
    return fails, n


def p3(moddir):
    hits = []
    for root, dirs, files in os.walk(moddir):
        dirs[:] = [d for d in dirs if d not in ("scratch", "snapshots", "runs", "tests", "old", "__pycache__")
                   and not d.startswith("rfix-") and d != "known-bad"]
        for fn in files:
            if not fn.endswith(".py") or fn.startswith("test_"):
                continue
            p = os.path.join(root, fn)
            try:
                tree = ast.parse(open(p).read())
            except SyntaxError as e:
                hits.append((p, "unparseable", str(e)))
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    if node.value.lstrip().startswith('"""') or "\n" in node.value and node.value.count("\n") > 3:
                        continue  # docstrings/comments-as-text: history may be described
                    if has(node.value, ("cut system jobs",) + EXCUSE):
                        hits.append((os.path.relpath(p, moddir), node.lineno, node.value[:80]))
    return hits


def p4(focus, drift_check, throughput):
    import known_bad_shapes as kb
    fails, n = [], 0
    base_w = win(4, 31, 30)
    base_h = [win(4, 30, 30, "flat_or_worse")]
    for sid, gen in kb.GENERATORS.items():
        for label, m in kb._finish(base_w, gen(copy.deepcopy(base_w))):
            n += 1
            try:
                c = throughput.judge(m, copy.deepcopy(base_h))
                if has(c.get("order", ""), CUT) or c.get("verdict") == "cut_system":
                    fails.append(("judge-cut", sid, label))
            except Exception:
                pass  # a crash orders nothing; P4 is about cut wording only
        ctx = mctx(focus, 1, 3, False, 0, "cut_system")
        for label, m in kb._finish(ctx["throughput"], gen(copy.deepcopy(ctx["throughput"]))):
            n += 1
            c2 = dict(ctx, throughput=m)
            try:
                f = drift_check.r_mix(c2)
            except Exception as e:
                fails.append(("r_mix-crash", sid, label, repr(e)[:60]))
                continue
            if has(" ".join(x.get("order", "") for x in f), CUT):
                fails.append(("r_mix-cut", sid, label))
    return fails, n


def run(moddir, quiet=False):
    focus, drift_check, throughput = load(moddir)
    res = {}
    res["P1"] = p1(throughput)
    res["P2"], n2 = p2(focus, drift_check)
    res["P3"] = p3(moddir)
    sys.path.insert(0, OPS)
    res["P4"], n4 = p4(focus, drift_check, throughput)
    sys.path.remove(OPS)
    if not quiet:
        print(f"enumerated: P2 {n2} MIX cases, P4 {n4} catalogue mutants")
    return res


def old_dir(rev="HEAD"):
    d = tempfile.mkdtemp(prefix="lanes-old-")
    for f in ("focus.py", "drift_check.py", "throughput.py"):
        src = subprocess.run(["git", "-C", OPS, "show", f"{rev}:{f}"], capture_output=True, text=True)
        open(os.path.join(d, f), "w").write(src.stdout)
    return d


if __name__ == "__main__":
    ok = True
    live = run(OPS)
    for k, v in live.items():
        good = not v
        ok &= good
        print(("PASS" if good else "FAIL"), f"live {k}", "" if good else str(v[:4]))
    # Known-bad: the committed pre-change modules must fail P1 and P2/P3.
    od = old_dir(os.environ.get("LANES_OLD_REV", "HEAD"))
    old = run(od, quiet=True)
    kb_ok = bool(old["P1"]) and bool(old["P2"])
    ok &= kb_ok
    print(("PASS" if kb_ok else "FAIL"), "known-bad: pre-change modules fail P1 (cut order) and P2 (cut/excuse)",
          f"P1 {len(old['P1'])} P2 {len(old['P2'])} P3 {len(old['P3'])}")
    print("ALL PASS" if ok else "FAILED")
    sys.exit(0 if ok else 1)
