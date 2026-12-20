#!/usr/bin/env python3
"""OPS-LANE-RESPOND v12 response binding (Noema r8 owner fix, dev1504; r9 owner fix, manifesto1600).

  resp_bind_check.py TLDR RESP            write-time binding (before the resp commit queues)
  resp_bind_check.py TLDR RESP --landed   re-check after landing (sprint / scoring a landed pair)
  resp_bind_check.py --selftest           planted pass/fail cases

r8-2 (a-line done bound to something landed): `a<k>: done queued` and
`a<k>: done deadbeefdead` both sealed in v10. v11 done cites the jobcommit
job id that carried the action: `a<k>: done queued <JOBID>` while the queue
drains, `a<k>: done <JOBID>` once landed. Bare `queued` and bare shas refuse.
The resp's own action (team/HQ/resp commit) cites the resp's own job id, so
write-time cannot require the ledger entry yet (queued is not landed); the
--landed re-check requires every done JOBID in plans/jobs/ledger/*.json, so a
fake id refuses deterministically on the sprint's re-check.
r9-2 (done bound to the action, not to existence): the --landed re-check parses
ledger entries and binds the cited JOBID's own entry (job_id field, never a
substring anywhere): it must be the resp's own commit (its files include this
resp file) or a commit from this TLDR on (ledger timestamp >= TLDR stem, 2-min
grace) whose files are not just the TLDR + its session log (the worker commit
predates every response action) and, when the TLDR action names paths, touch at
least one named path. Citing an unrelated old job that did land refuses.
r8-4/r9-3 (step 6 communication bound): the resp carries exactly one each of
  team_post: plans/hq/team_ravi/<file>.md   file exists, kind: end-of-run,
                                            from: <lane>, front-matter re: is
                                            exactly the TLDR stem (a stem mentioned
                                            in an old post's body refuses), and the
                                            body's first decision word is the resp's
  hq_pointer: <id>                          id exists in plans/hq/HQ.json and that
                                            message is bound to this run: structured
                                            tldr/decision/resp fields matching stem,
                                            decision and resp path, or a body naming
                                            the exact resp path whose first decision
                                            word is the resp's (an opposite-decision
                                            message naming the stem refuses)
  voice_note: <name>.mp3                    shape only: the mp3 is a side-chat
                                            attachment outside the git tree, so
                                            existence is heard by the lead/sprint,
                                            never proven here (stated, not hidden)
Paths resolve from the jobs root (plans/...) or the plans root (hq/...).
gaps2236 (C418/C194, LIFECYCLE_GAPS row 10): a routed hand-off must cite an
owned item that exists -- an ask A-<n> in hq/asks.jsonl, an r-/n- inbox note,
a job_types/_later/<TYPE>.md line, or a job_instances/<id> -- never a person
alone ("routed Ravi-main": 1625 routed a-lines, 0 owned-item tokens, census
2026-12-16 22:36). Same for `findings routed:` (non-none), and every A-<n>
the TLDR findings line names must be carried into the resp findings line.
watchdog1903: picked binding -- resp picked: must equal the TLDR picked:
instance (or both none), and decision/review text claiming "picked none"
refuses when the TLDR picked an instance (Reviews 1858 resp landed
"decision: blocked - picked none" against a TLDR that picked
PDF-FRESH-CHECK-U9-noema-R3; every other bind passed).
A-253 (2026-12-17): session-log binding -- the resp's own session log (the
`session: <id> <path>` line) must not contradict the resp. The TestB 0139
worker corrected its resp accept->blocked (side_review missing on the
picked run) but left its session log saying "decision accept exit pass";
every check sealed exit 0 and the contradiction only surfaced at fallback
review (Context 0319, OPS-LANE-RESPOND-ravi-R2 REJECTED). When the log
carries a `DECIDE <decision>` line or a `decision <d> exit <e>` phrase,
the last one must equal the resp decision/exit; appending a corrected
DECIDE line is the fix path. A named log that does not resolve refuses
(fail-closed, n-2359 shape; census 2026-12-17: 1108 resps name a log,
0 missing, 642 DECIDE lines all matching, 1 phrase contradicting = the
A-253 case itself).
A-968/C407 (2026-12-19): truncated materialization refuses for the right
reason. OPS-LANE-RESPOND-ravi-R15 was REJECTED "A-851/A-852 missing from
asks, hq_pointer unbound" though both asks (added 13:29Z) and the HQ
pointer existed; the -R sealed DONE once the reviewer fetched FULL
asks.jsonl/HQ.json via blob API byteSize-asserted, never GraphQL text.
A truncated asks.jsonl (invalid JSON line, or no trailing newline on the
append-only file) now refuses "truncated ... cited A-<n> unproven, not
invented: materialize the full file" instead of "no such ask", and a
truncated HQ.json refuses once as truncated/unproven instead of the
misleading pair "unreadable" + "not in HQ.json". An invented id against
an intact file still refuses "no such ask" (bytes + max id named).
n-3087 (2026-12-19, owner-request LxI=12 from r-2441): verified/review
lines must bind git evidence. Context 0414-resp sealed accept/pass with
verified "worker evidence in wakeup report, checks as reported" and
review "evidence supports accept" -- shape passed, substance bound
nothing. For resp stems >= 20261219-0430 exactly one verified: and one
review: line are required and each must cite evidence: a hex sha
(7-40), a plans/ path, or an instance id. Older stems grandfathered. Note exit: none beside decision blocked is the
type's own shape (lesson_exit_check), never a fault by itself.
"""
import glob, json, os, re, sys, tempfile

JOBID = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+")
A_DONE = re.compile(r"done (?:queued )?(\S+)")
OWNED = re.compile(r"\bA-\d+\b|\b[rn]-\d{3,}\b|(?:plans/)?job_types/_later/[A-Za-z0-9._-]+\.md|(?:plans/)?job_instances/[A-Za-z0-9._-]+")


def _resolve(path, roots):
    cands = [path]
    if path.startswith("plans/"):
        cands.append(path[len("plans/"):])
    else:
        cands.append("plans/" + path)
    for root in roots:
        for c in cands:
            p = os.path.join(root, c) if root else c
            if os.path.isfile(p):
                return p
    return None


def _roots(resp_path):
    # resp ancestors first (the materialized pair's own tree), cwd last:
    # a same-named file in the cwd tree must not shadow the pair's tree.
    roots = []
    d = os.path.dirname(os.path.abspath(resp_path))
    for _ in range(6):
        roots.append(d)
        d = os.path.dirname(d)
    roots.append("")
    return roots


def _one(lines, key):
    return [x[len(key) + 2:].strip() for x in lines if x.startswith(key + ": ")]


def _minus2min(ts):
    """YYYYMMDDHHMMSS minus 2 minutes (grace for a commit queued at the wake)."""
    import datetime
    try:
        d = datetime.datetime.strptime(ts, "%Y%m%d%H%M%S") - datetime.timedelta(minutes=2)
        return d.strftime("%Y%m%d%H%M%S")
    except ValueError:
        return ts


def _first_decision(text):
    m = re.search(r"\b(accept|blocked|rerun)\b", text)
    return m.group(1) if m else ""


def _owned_errs(text, roots, what):
    """gaps2236: routed text must cite an owned item that exists."""
    toks = OWNED.findall(text)
    if not toks:
        return [f"{what} routed to a person/place with no owned item "
                f"(cite an existing A-<n> ask, r-/n- note, job_types/_later/<TYPE>.md "
                f"or job_instances/<id>; add the ask first if none exists): {text!r}"]
    errs = []
    asks = _resolve("plans/hq/asks.jsonl", roots)
    asks_txt = open(asks, errors="replace").read() if asks else None
    # n-2359 fail-closed: token present + asks.jsonl unresolvable from
    # roots = refuse. Existence checks used to skip when asks was None,
    # so a materialized pair without asks.jsonl silently accepted
    # invented owned ids ("leads n-2359" passed before n-2359 existed).
    if asks is None:
        return [f"{what} cites owned item {tok} but hq/asks.jsonl is "
                f"unresolvable from the resp tree (fail closed, n-2359): {text!r}"
                for tok in toks]
    # A-968: integrity first. A truncated copy must not read as invented ids.
    asks_bad = None
    if asks_txt:
        for i, ln in enumerate(asks_txt.splitlines(), 1):
            if ln.strip():
                try:
                    json.loads(ln)
                except Exception:
                    asks_bad = f"line {i} is not valid JSON"
                    break
        if asks_bad is None and not asks_txt.endswith("\n"):
            asks_bad = "no trailing newline (append-only file cut mid-write/copy)"
    ask_ids = set()
    for ln in (asks_txt or "").splitlines():
        try:
            ask_ids.add(json.loads(ln).get("id"))
        except Exception:
            pass
    max_ask = max([int(x[2:]) for x in ask_ids if isinstance(x, str) and re.fullmatch(r"A-\d+", x)] or [0])
    for tok in toks:
        if re.fullmatch(r"A-\d+", tok):
            if tok not in ask_ids:
                if asks_bad:
                    errs.append(f"{what} cites {tok} but hq/asks.jsonl is truncated/corrupt "
                                f"({asks_bad}; {len(asks_txt)} bytes, max ask A-{max_ask}): "
                                f"{tok} unproven, not invented -- materialize the FULL "
                                f"asks.jsonl (blob API, byteSize-asserted) and re-check: {text!r}")
                else:
                    errs.append(f"{what} cites {tok} but no such ask in intact hq/asks.jsonl "
                                f"({len(asks_txt)} bytes, max ask A-{max_ask}): {text!r}")
        elif re.fullmatch(r"[rn]-\d+", tok):
            inbox = "inbox_ravi" if tok[0] == "r" else "inbox_noema"
            if _resolve(f"plans/hq/{inbox}/{tok}.md", roots) is None:
                # note files may carry a slug suffix; accept any <tok>-*.md
                found = any(glob.glob(os.path.join(r, "plans/hq", inbox, tok + "*.md")) or
                            glob.glob(os.path.join(r, "hq", inbox, tok + "*.md"))
                            for r in roots if r)
                if not found:
                    errs.append(f"{what} cites {tok} but no such note in hq/{inbox}/: {text!r}")
        else:  # _later / job_instances path
            if _resolve(tok, roots) is None:
                errs.append(f"{what} cites {tok} but that file is not in tree: {text!r}")
    return errs


def check(tldr_path, resp_path, landed=False, ledger_dir=None, hq_path=None):
    errs = []
    t = open(tldr_path).read()
    r = open(resp_path).read()
    L = r.splitlines()
    roots = _roots(resp_path)
    stem = os.path.basename(tldr_path)
    stem = stem[:-3] if stem.endswith(".md") else stem
    lane_m = re.match(r"\[LANE RESPONSE\] (\S+) [0-9]{4}$", L[0]) if L else None
    lane = lane_m.group(1) if lane_m else ""
    _lwdir = "lane_wakeup" if "/lane_wakeup/" in str(tldr_path) else "lane_tldr"  # WAKEUP rename, both dirs (Hadi 22:19-22:22)

    # --- picked binding (watchdog1903) ---
    t_picked = _one(t.splitlines(), "picked")
    r_picked = _one(L, "picked")
    def _pick_id(v):
        m = re.match(r"([A-Za-z0-9][A-Za-z0-9._-]*)", v or "")
        return m.group(1) if m else ""
    if len(t_picked) != 1:
        errs.append(f"TLDR needs exactly one picked: line, got {t_picked}")
    if len(r_picked) != 1:
        errs.append(f"resp needs exactly one picked: line bound to the TLDR, got {r_picked}")
    elif len(t_picked) == 1 and _pick_id(r_picked[0]) != _pick_id(t_picked[0]):
        errs.append(f"resp picked {_pick_id(r_picked[0])!r} != TLDR picked "
                    f"{_pick_id(t_picked[0])!r} (resp judged a different wake)")
    if len(t_picked) == 1 and _pick_id(t_picked[0]) != "none":
        for key in ("decision", "review"):
            for v in _one(L, key):
                if re.search(r"picked[ -]none", v):
                    errs.append(f"resp {key}: claims picked none but TLDR picked "
                                f"{_pick_id(t_picked[0])} (contradiction refuses): {v!r}")


    # --- verified/review evidence binding (n-3087, r-2441 LxI=12;
    # n-3088 hardening: shape alone passed "deadbee", "1234567" and a
    # fake plans/ path -- evidence must resolve or look like a sha) ---
    if stem >= "20261219-0430":
        def _evid_ok(v):
            for tok in re.findall(r"plans/[^\s,;]+", v):
                if _resolve(tok.rstrip(".)]"), roots):
                    return True
            for tok in re.findall(r"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+-(?:noema|ravi)-R[0-9]+\b", v):
                if _resolve(f"plans/job_instances/{tok}.md", roots):
                    return True
            for tok in re.findall(r"\b[0-9a-f]{7,40}\b", v):
                if any(c.isdigit() for c in tok) and any(c in "abcdef" for c in tok):
                    return True
            return False
        for key in ("verified", "review"):
            vals = _one(L, key)
            if len(vals) != 1:
                errs.append(f"resp needs exactly one {key}: line binding git evidence, got {vals}")
            elif not _evid_ok(vals[0]):
                errs.append(f"resp {key}: binds no git evidence (cite a sha with "
                            f"letters+digits, a plans/ path or instance id that "
                            f"resolves in tree; shape-only one-liner refuses, "
                            f"n-3087/n-3088): {vals[0]!r}")

    dec = _one(L, "decision")
    dec_head = dec[0].split()[0].strip("—-") if dec and dec[0].split() else ""
    if dec_head not in ("accept", "blocked", "rerun"):
        dec_head = ""

    # --- session-log binding (A-253): the resp's own log must not
    # contradict the resp decision/exit (TestB 0139 corrected the resp
    # accept->blocked, left the log at accept/pass, sealed exit 0).
    sess = _one(L, "session")
    if len(sess) > 1:
        errs.append(f"resp needs at most one session: line, got {sess}")
    elif sess:
        parts = sess[0].split()
        log_path = _resolve(parts[1], roots) if len(parts) >= 2 else None
        if not log_path:
            errs.append(f"resp session log does not resolve (fail-closed, A-253): {sess[0]!r}")
        else:
            log = open(log_path, errors="ignore").read()
            decides = re.findall(r"^DECIDE (accept|blocked|rerun)\s*$", log, re.M)
            if decides and dec_head and decides[-1] != dec_head:
                errs.append(f"resp session log DECIDE {decides[-1]} contradicts resp "
                            f"decision {dec_head} (A-253; append a corrected DECIDE line)")
            phrases = re.findall(r"decision (accept|blocked|rerun) exit (pass|fail|none)", log)
            exit_lines = _one(L, "exit")
            if phrases and dec_head and exit_lines:
                if phrases[-1] != (dec_head, exit_lines[0].strip()):
                    errs.append(f"resp session log 'decision {phrases[-1][0]} exit {phrases[-1][1]}' "
                                f"contradicts resp decision {dec_head} exit {exit_lines[0].strip()} "
                                f"(A-253; append a corrected DECIDE line)")

    # --- a-lines (r8-2) ---
    act_texts = re.findall(r"^[0-9]+\. (.*)$", t.split("\nactions:\n", 1)[1], re.M) if "\nactions:\n" in t else []
    acts = [str(i + 1) for i in range(len(act_texts))]
    none_acts = "actions: none" in t.splitlines()
    alines = [x for x in L if re.match(r"a[0-9]+: ", x)]
    jobids = []
    if none_acts:
        if alines:
            errs.append(f"a-lines present but TLDR actions: none ({len(alines)})")
    elif len(alines) != len(acts) or not acts:
        errs.append(f"a-line count {len(alines)} != TLDR actions {len(acts)}")
    else:
        for i, line in enumerate(alines):
            body = line[len(f"a{i + 1}: "):] if line.startswith(f"a{i + 1}: ") else None
            if body is None:
                errs.append(f"a-line {i + 1} out of order: {line!r}")
            elif body.startswith("routed "):
                if len(body[len("routed "):].strip()) < 3:
                    errs.append(f"a-line {i + 1} routed with no destination: {line!r}")
                else:
                    errs += _owned_errs(body[len("routed "):], roots, f"a-line {i + 1}")
            else:
                m = A_DONE.fullmatch(body)
                jid = m.group(1) if m else ""
                # TLDR- ids keep their documented families (TLDR-HHMM, TLDR-B/P HHMM);
                # an invented TLDR-X family is not a job id (lane_pair_check plant).
                bad_tldr = jid.startswith("TLDR-") and not re.fullmatch(r"TLDR-[BP]?[0-9]{4}[a-z]?", jid)
                if not m or bad_tldr or not JOBID.fullmatch(jid) or not any(c.isdigit() for c in jid):
                    errs.append(f"a-line {i + 1} done not bound to a jobcommit job id "
                                f"(want 'done queued <JOBID>' or 'done <JOBID>'; bare queued/sha refuse): {line!r}")
                else:
                    jobids.append((i, m.group(1)))
    if landed and jobids:
        ldir = ledger_dir or _resolve_dir("plans/jobs/ledger", roots) or _resolve_dir("jobs/ledger", roots)
        if not ldir:
            errs.append("landed re-check: plans/jobs/ledger not found from resp path or cwd")
        else:
            # r9-2: bind the cited JOBID's own ledger entry to this action.
            entries = {}  # job_id -> [(ledger_ts, files)]
            for f in glob.glob(os.path.join(ldir, "*.json")):
                ts_m = re.match(r"(\d{8})-(\d{6})", os.path.basename(f))
                ts = (ts_m.group(1) + ts_m.group(2)) if ts_m else ""
                try:
                    data = json.load(open(f))
                except Exception:
                    continue
                for e in data if isinstance(data, list) else []:
                    if isinstance(e, dict) and e.get("job_id"):
                        files = [str(x)[len("plans/"):] if str(x).startswith("plans/") else str(x)
                                 for x in (e.get("files") or [])]
                        entries.setdefault(str(e["job_id"]), []).append((ts, files))
            stem_m = re.fullmatch(r"(\d{8})-(\d{4})", stem)
            stem_ts = (stem_m.group(1) + stem_m.group(2) + "00") if stem_m else ""
            resp_suffix = f"hq/{_lwdir}/{lane}/{stem}-resp.md"
            tldr_files = {f"hq/{_lwdir}/{lane}/{stem}.md",
                          f"hq/{_lwdir}/{lane}/{stem}.session.log"}
            for i, jid in jobids:
                ents = entries.get(jid, [])
                if not ents:
                    errs.append(f"a{i + 1} done {jid} has no job_id entry in plans/jobs/ledger "
                                "(queued never landed, or fake id)")
                    continue
                named = {p[len("plans/"):] if p.startswith("plans/") else p
                         for p in re.findall(r"(?:plans/)?(?:hq|job_types|job_instances|core|context|plan)/[A-Za-z0-9._/-]+",
                                             act_texts[i] if i < len(act_texts) else "")}
                named = {p.rstrip(".,;:") for p in named}
                def qualifies(ts, files):
                    if resp_suffix in files:
                        return True  # the resp's own commit carried the action
                    if stem_ts and ts and ts < _minus2min(stem_ts):
                        return False  # landed before this TLDR: unrelated old job
                    if files and set(files) <= tldr_files:
                        return False  # the worker's TLDR commit predates the response
                    if named and not (named & set(files)):
                        return False  # touches none of the paths the action names
                    return True
                if not any(qualifies(ts, files) for ts, files in ents):
                    errs.append(f"a{i + 1} done {jid}: ledger entry exists but is not bound to this "
                                "action (not the resp commit, predates the TLDR, is the TLDR commit "
                                "itself, or touches none of the paths the action names)")

    # --- findings routed binding (gaps2236, C418/C194 row 10) ---
    fr = _one(L, "findings routed")
    t_find = _one(t.splitlines(), "findings")
    t_asks = re.findall(r"\bA-\d+\b", t_find[0]) if t_find else []
    if len(fr) == 1 and fr[0].strip().lower() != "none":
        errs += _owned_errs(fr[0], roots, "findings routed")
        for aid in sorted(set(t_asks)):
            if aid not in fr[0]:
                errs.append(f"findings routed drops {aid} named in TLDR findings "
                            f"(carry the owned ask id into the resp): {fr[0]!r}")
    elif len(fr) == 1 and t_asks:
        errs.append(f"findings routed: none but TLDR findings name {sorted(set(t_asks))}")

    # --- step 5 communication (r8-4) ---
    tp = _one(L, "team_post")
    if len(tp) != 1 or not re.fullmatch(r"(plans/)?hq/team_ravi/[A-Za-z0-9._-]+\.md", tp[0] if tp else ""):
        errs.append(f"need exactly one team_post: plans/hq/team_ravi/<file>.md line, got {tp}")
    else:
        p = _resolve(tp[0], roots)
        if p is None:
            errs.append(f"team_post file {tp[0]} not in tree")
        else:
            txt = open(p, errors="replace").read()
            if not re.search(r"^kind: end-of-run$", txt, re.M):
                errs.append(f"team_post {tp[0]} is not kind: end-of-run")
            want_from = "".join(c for c in lane.lower() if c.isalnum() or c == "-")
            if want_from and not re.search(rf"^from: {re.escape(want_from)}$", txt, re.M):
                errs.append(f"team_post {tp[0]} from: is not {want_from} (the responding lane)")
            # r9-3: re: must be exactly this stem (an old post mentioning the
            # stem in its body refuses), and the body's first decision word
            # must be this resp's decision.
            if not re.search(rf"^re: {re.escape(stem)}$", txt, re.M):
                errs.append(f"team_post {tp[0]} re: is not exactly the TLDR stem {stem} (post with --re {stem})")
            body = txt.split("\n---\n", 1)[1] if "\n---\n" in txt else txt
            if dec_head and _first_decision(body) != dec_head:
                errs.append(f"team_post {tp[0]} body decision {_first_decision(body)!r} != resp decision "
                            f"{dec_head!r} (body starts '<lane> <HHMM> <decision> ...')")
    hq = _one(L, "hq_pointer")
    if len(hq) != 1 or not re.fullmatch(r"\S+", hq[0] if hq else ""):
        errs.append(f"need exactly one hq_pointer: <HQ.json message id> line, got {hq}")
    else:
        hp = hq_path or _resolve("plans/hq/HQ.json", roots)
        if hp is None:
            errs.append("hq_pointer unproven: plans/hq/HQ.json not found from resp path or cwd")
        else:
            msgs, hq_bad = [], None
            try:
                msgs = json.load(open(hp)).get("messages", [])
            except Exception as e:
                hq_bad = e
            hit = [m for m in msgs if isinstance(m, dict) and m.get("id") == hq[0]]
            if hq_bad is not None:
                errs.append(f"hq_pointer {hq[0]} unproven: HQ.json truncated/unreadable "
                            f"({hq_bad}; {os.path.getsize(hp)} bytes) -- materialize the FULL "
                            f"HQ.json (blob API, byteSize-asserted) and re-check, "
                            f"never GraphQL text")
            elif not hit:
                errs.append(f"hq_pointer {hq[0]} not in intact HQ.json "
                            f"({os.path.getsize(hp)} bytes, {len(msgs)} messages)")
            else:
                # r9-3: bound to this run, not substring reuse. Structured
                # shape: tldr/decision/resp fields all match. Body shape:
                # exact resp path named and first decision word is the resp's.
                m = hit[0]
                resp_suffix = f"hq/{_lwdir}/{lane}/{stem}-resp.md"
                if any(k in m for k in ("tldr", "decision", "resp")):
                    ok = (m.get("tldr") == stem and m.get("decision") == dec_head
                          and str(m.get("resp", "")).endswith(resp_suffix))
                    shape = "structured tldr/decision/resp fields"
                else:
                    body = str(m.get("body") or m.get("text") or "")
                    ok = resp_suffix in body and _first_decision(body) == dec_head
                    shape = "body naming the exact resp path with this decision first"
                lane_field = str(m.get("lane") or m.get("from") or "")
                if lane_field and lane and lane_field.lower() != lane.lower():
                    ok = False
                if not ok:
                    errs.append(f"hq_pointer {hq[0]} message is not bound to this run "
                                f"(want {shape}: stem {stem}, decision {dec_head!r}, resp {resp_suffix})")
    vn = _one(L, "voice_note")
    if len(vn) != 1 or not re.fullmatch(r"[A-Za-z0-9._-]+\.mp3", vn[0] if vn else ""):
        errs.append(f"need exactly one voice_note: <name>.mp3 line, got {vn}")
    return errs


def _resolve_dir(path, roots):
    for root in roots:
        p = os.path.join(root, path) if root else path
        if os.path.isdir(p):
            return p
    return None


def selftest():
    with tempfile.TemporaryDirectory() as d:
        lane_dir = os.path.join(d, "plans/hq/lane_tldr/Context")
        team_dir = os.path.join(d, "plans/hq/team_ravi")
        ledger = os.path.join(d, "plans/jobs/ledger")
        for x in (lane_dir, team_dir, ledger):
            os.makedirs(x)
        tldr = os.path.join(lane_dir, "20261216-1502.md")
        resp = os.path.join(lane_dir, "20261216-1502-resp.md")
        open(tldr, "w").write("[LANE TLDR]\npicked: X\ncommit: queued TLDR-1502\n\nactions:\n"
                              "1. stamp the seal in plans/hq/lane_tldr/Context/seal.md\n2. post team/HQ\n")
        open(os.path.join(team_dir, "context-20261216-0905__context__0905.md"), "w").write(
            "---\nid: context-20261216-0905\nfrom: context\nto: main\nkind: end-of-run\n"
            "re: 20261216-0900\nrows: -\nneeds_main: no\nat: x\n---\n"
            "Context 0900 rerun; next wake 20261216-1502 pending.\n")
        open(os.path.join(team_dir, "context-20261216-1505__context__1505.md"), "w").write(
            "---\nid: context-20261216-1505\nfrom: context\nto: main\nkind: end-of-run\n"
            "re: 20261216-1502\nrows: -\nneeds_main: no\nat: x\n---\nContext 1502 accept.\n")
        open(os.path.join(d, "plans/hq/asks.jsonl"), "w").write(
            json.dumps({"ev": "add", "id": "A-1", "job": "x"}) + "\n")
        open(os.path.join(d, "plans/hq/HQ.json"), "w").write(json.dumps({"messages": [
            {"id": "ctx-lane-20261216-1502-resp", "lane": "Context", "tldr": "20261216-1502",
             "decision": "accept",
             "resp": "plans/hq/lane_tldr/Context/20261216-1502-resp.md"},
            {"id": "ctx-lane-20261216-1502-rerun", "from": "Context", "kind": "lane-resp",
             "body": "Context 1502 rerun; resp plans/hq/lane_tldr/Context/20261216-1502-resp.md"}]}))
        open(os.path.join(ledger, "20261216-150624.json"), "w").write(json.dumps([
            {"job_id": "TLDR-1502", "files": ["hq/lane_tldr/Context/20261216-1502-resp.md"]},
            {"job_id": "TLDR-1503", "files": ["hq/lane_tldr/Context/20261216-1502.md",
                                             "hq/lane_tldr/Context/20261216-1502.session.log"]},
            {"job_id": "OTHER-1504", "files": ["hq/team_ravi/unrelated.md"]}]))
        open(os.path.join(ledger, "20261216-090100.json"), "w").write(
            json.dumps([{"job_id": "TLDR-0900", "files": ["hq/lane_tldr/Context/20261216-0900.md"]}]))
        good = ("[LANE RESPONSE] Context 1505\nre: 20261216-1502\npicked: X\ndecision: accept\nflow: none\n"
                "a1: done queued TLDR-1502\na2: routed Ravi-main A-1\nfindings routed: none\n"
                "team_post: plans/hq/team_ravi/context-20261216-1505__context__1505.md\n"
                "hq_pointer: ctx-lane-20261216-1502-resp\n"
                "voice_note: ravi-20261216-1505-context.mp3\n")
        # A-253 session logs: matching, contradicting, corrected-by-append
        for name, text in (("match", "session_id: s1\nstep 1 RUN respond\nDECIDE accept\n"),
                           ("contra", "session_id: s2\nstep 1 EXIT 0 resp written decision accept exit pass lesson none\n"),
                           ("fixed", "session_id: s3\nDECIDE accept\nDECIDE blocked\n")):
            open(os.path.join(lane_dir, f"20261216-1502-{name}.session.log"), "w").write(text)
        sess_line = "session: s1 plans/hq/lane_tldr/Context/20261216-1502-%s.session.log\n"
        open(os.path.join(team_dir, "context-20261216-1506__context__1506.md"), "w").write(
            "---\nid: context-20261216-1506\nfrom: context\nto: main\nkind: end-of-run\n"
            "re: 20261216-1502\nrows: -\nneeds_main: no\nat: x\n---\nContext 1502 blocked.\n")
        hq_p = os.path.join(d, "plans/hq/HQ.json")
        hq = json.load(open(hq_p))
        hq["messages"].append({"id": "ctx-lane-20261216-1502-blocked", "lane": "Context",
                               "tldr": "20261216-1502", "decision": "blocked",
                               "resp": "plans/hq/lane_tldr/Context/20261216-1502-resp.md"})
        open(hq_p, "w").write(json.dumps(hq))
        blocked = (good.replace("decision: accept", "decision: blocked — side_review missing, owner lead")
                   .replace("flow: none", "flow: escalated lead")
                   .replace("context-20261216-1505__context__1505.md",
                            "context-20261216-1506__context__1506.md")
                   .replace("ctx-lane-20261216-1502-resp", "ctx-lane-20261216-1502-blocked")
                   + "exit: none\n")
        cases = [
            ("good pair, write-time", good, False, 0),
            ("good pair, landed re-check (job id in ledger)", good, True, 0),
            ("PLANT a1 done queued, no job id (r8-2)", good.replace("done queued TLDR-1502", "done queued"), False, 1),
            ("PLANT a1 done deadbeefdead, bare sha (r8-2)", good.replace("done queued TLDR-1502", "done deadbeefdead"), False, 1),
            ("PLANT fake job id passes write-time, refuses landed (r8-2)",
             good.replace("TLDR-1502", "FAKE-9999"), True, 1),
            ("PLANT no team post / HQ / voice lines (r8-4)",
             "".join(x for x in good.splitlines(True)
                     if not x.startswith(("team_post:", "hq_pointer:", "voice_note:"))), False, 1),
            ("PLANT hq_pointer id not in HQ.json (r8-4)",
             good.replace("ctx-lane-20261216-1502-resp", "ctx-lane-9999-resp"), False, 1),
            ("PLANT team_post file missing (r8-4)",
             good.replace("context-20261216-1505__context__1505.md", "context-9999__context__9999.md"), False, 1),
            ("PLANT a1 done TLDR-0900, unrelated old job in ledger (r9-2)",
             good.replace("done queued TLDR-1502", "done TLDR-0900"), True, 1),
            ("PLANT a1 done TLDR-1503, entry is the TLDR commit itself (r9-2)",
             good.replace("done queued TLDR-1502", "done TLDR-1503"), True, 1),
            ("PLANT a1 done OTHER-1504, contemporaneous but touches no named path (r9-2)",
             good.replace("done queued TLDR-1502", "done OTHER-1504"), True, 1),
            ("PLANT team_post old post, stem only in body, decision rerun (r9-3)",
             good.replace("context-20261216-1505__context__1505.md",
                          "context-20261216-0905__context__0905.md"), False, 1),
            ("PLANT resp picked Y != TLDR picked X (watchdog1903)",
             good.replace("picked: X", "picked: Y"), False, 1),
            ("PLANT decision claims picked none, TLDR picked X (watchdog1903)",
             good.replace("decision: accept", "decision: blocked - picked none this wake"), False, 1),
            ("PLANT resp picked line missing (watchdog1903)",
             good.replace("picked: X\n", ""), False, 1),
            ("PLANT a2 routed Ravi-main, person only (gaps2236 row10)",
             good.replace("routed Ravi-main A-1", "routed Ravi-main"), False, 1),
            ("PLANT a2 routed A-999, ask does not exist (gaps2236)",
             good.replace("A-1", "A-999"), False, 1),
            ("PLANT findings routed to a person, no owned item (gaps2236)",
             good.replace("findings routed: none", "findings routed: F1 [L:mint] to Ravi-main"), False, 1),
            ("PLANT findings routed cites invented A-999 (gaps2236)",
             good.replace("findings routed: none", "findings routed: F1 A-999"), False, 1),
            ("PLANT hq_pointer opposite-decision message naming resp path (r9-3)",
             good.replace("ctx-lane-20261216-1502-resp", "ctx-lane-20261216-1502-rerun"), False, 1),
            ("session log DECIDE matches resp decision (A-253)", good + sess_line % "match", False, 0),
            ("PLANT session log decision accept exit pass vs resp blocked/none (A-253 case)",
             blocked + sess_line % "contra", False, 1),
            ("PLANT session log DECIDE accept vs resp blocked (A-253)",
             blocked + sess_line % "match", False, 1),
            ("session log corrected DECIDE appended last (A-253 fix path)",
             blocked + sess_line % "fixed", False, 0),
            ("PLANT session log named but missing, fail-closed (A-253)",
             good + sess_line % "absent", False, 1),
        ]
        bad = 0
        for name, text, landed, want in cases:
            open(resp, "w").write(text)
            errs = check(tldr, resp, landed=landed)
            got = 1 if errs else 0
            if got != want:
                bad += 1
                print(f"FAIL {name}: {errs}")
        # n-2359 fail-closed plants, both ways: owned token + asks.jsonl
        # unresolvable refuses (A- token and r- token alike); the same
        # resp passes once asks.jsonl is back in the tree.
        asks_p = os.path.join(d, "plans/hq/asks.jsonl")
        os.rename(asks_p, asks_p + ".away")
        cwd0 = os.getcwd(); os.chdir(d)  # cwd root must not resolve the real asks.jsonl
        fc_cases = [
            ("PLANT a2 routed Ravi-main A-1, asks.jsonl unresolvable (n-2359 fail-closed)", good, 1),
            ("PLANT a2 routed leads r-9999, asks.jsonl unresolvable (n-2359 fail-closed)",
             good.replace("routed Ravi-main A-1", "routed leads r-9999"), 1),
        ]
        for name, text, want in fc_cases:
            open(resp, "w").write(text)
            errs = check(tldr, resp)
            if (1 if errs else 0) != want:
                bad += 1
                print(f"FAIL {name}: {errs}")
        os.chdir(cwd0)
        os.rename(asks_p + ".away", asks_p)
        open(resp, "w").write(good)
        if check(tldr, resp):
            bad += 1
            print(f"FAIL asks.jsonl restored, good resp passes again: {check(tldr, resp)}")
        total = len(cases) + len(fc_cases) + 1

        # A-968 truncation plants: R15-class materialization. Truncated
        # asks/HQ refuse as truncated/unproven, never "no such ask" /
        # "not in HQ.json"; restored full files pass again.
        full_asks = open(asks_p).read()
        open(asks_p, "w").write(full_asks + '{"ev": "add", "id": "A-')  # cut mid-line, A-2 beyond cut
        open(resp, "w").write(good.replace("A-1", "A-2"))
        errs = check(tldr, resp)
        if not (errs and any("truncated" in e and "unproven, not invented" in e for e in errs)
                and not any("no such ask" in e for e in errs)):
            bad += 1; print(f"FAIL PLANT truncated asks.jsonl, cited A-2 beyond cut (A-968): {errs}")
        open(asks_p, "w").write(full_asks)
        full_hq = open(hq_p).read()
        open(hq_p, "w").write(full_hq[:len(full_hq) // 2])
        open(resp, "w").write(good)
        errs = check(tldr, resp)
        if not (errs and any("HQ.json truncated" in e and "unproven" in e for e in errs)
                and not any("not in intact HQ.json" in e for e in errs)):
            bad += 1; print(f"FAIL PLANT truncated HQ.json, hq_pointer unproven (A-968): {errs}")
        open(hq_p, "w").write(full_hq)
        if check(tldr, resp):
            bad += 1; print(f"FAIL full asks/HQ restored, good resp passes again (A-968): {check(tldr, resp)}")
        total += 3

        # n-3087 verified/review evidence plants on a new-stem pair
        t2 = os.path.join(lane_dir, "20261219-0430.md")
        r2 = os.path.join(lane_dir, "20261219-0430-resp.md")
        open(t2, "w").write(open(tldr).read())
        thin = good + "verified: worker evidence in wakeup report, checks as reported\nreview: evidence supports accept\n"
        bound = good + "verified: head 6eeef2ca read back at remote\nreview: checks exit 0 at 6eeef2ca, targets in tree\n"
        for name, text, want in (
                ("PLANT thin verified+review one-liners (n-3087/r-2441 case)", thin, 1),
                ("PLANT verified bound, review thin (n-3087)",
                 bound.replace("review: checks exit 0 at 6eeef2ca, targets in tree",
                               "review: evidence supports accept"), 1),
                ("PLANT new-stem resp missing verified/review (n-3087)", good, 1),
                ("PLANT verified deadbee word-sha (n-3088)", bound.replace("head 6eeef2ca read back at remote", "deadbee"), 1),
                ("PLANT verified digits-only (n-3088)", bound.replace("head 6eeef2ca read back at remote", "1234567"), 1),
                ("PLANT verified fake plans path (n-3088)", bound.replace("head 6eeef2ca read back at remote", "plans/job_instances/NOPE-noema-R99.md DONE"), 1),
                ("evidence-bound verified+review passes (n-3087)", bound, 0)):
            open(r2, "w").write(text)
            # team_post/hq binds target the old stem by construction; this
            # plant judges only the verified/review gate's own errors.
            errs = [e for e in check(t2, r2) if "verified" in e or "review:" in e]
            if (1 if errs else 0) != want:
                bad += 1
                print(f"FAIL {name}: {errs}")
        total += 7
        print(f"resp_bind_check selftest {total - bad}/{total}")
        return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    args = [a for a in sys.argv[1:] if a != "--landed"]
    if len(args) != 2:
        sys.exit(__doc__)
    e = check(args[0], args[1], landed="--landed" in sys.argv)
    for x in e:
        print("REFUSE", x)
    if not e:
        print("resp-bind OK" + (" (landed)" if "--landed" in sys.argv else ""))
    sys.exit(1 if e else 0)
