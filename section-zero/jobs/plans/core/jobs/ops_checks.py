#!/usr/bin/env python3
"""ops_checks — deterministic deliverable checks for the OPS types (Noema r1 reviews).

One named source for lifecycle/buckets: OK_NEXT and BUCKETS are imported from
jobs.py, never copied. Lane names, water marks, capacities and review-age
limits come from the pinned capacity file named at mint, never from prose.

Subcommands (exit 0 pass, 1 refused with reason, 2 usage/unreadable):
  queue-repair RECORD --instance FILE --before FILE --instance-id ID [--instances-dir DIR]
          opens the record's queue-log (must exist, name the instance) and verifies the evidence
          kind: past-kill needs evidence-at past claimed_at + 2x kill bucket (BUCKETS, from
          estimated_minutes) and past kill_at when stamped; refused-commit needs evidence-ref on
          a queue-log line with the instance; dependency-cycle needs cycle: members forming a
          real depends_on cycle in --instances-dir; orphan needs a parent_instance absent there.
          stuck-step/cause/change each need 3+ distinct words; a no-op (state-after == before
          lifecycle and no field diff) refuses. depends_on_instances is identity: never edited.
  note NOTE --instance ID [--contains a,b] [--repair-record REPAIR.md]  --repair-record also requires the
          record's cause and state-after verbatim in the note
  dispatch RECORD.json --instances-dir DIR --plan FILE --plan-sha SHA --lanes FILE
           --capacity-sha SHA
          full-length (64-hex sha256) plan and capacity pins, equal to the files; the plan
          is parsed and every assignment must be named in it; before_min is computed here
          from CLAIMED/RUNNING instances per lane and the record must equal it; after below
          high-water while a dependency-ready CLAIMABLE instance in the plan fitting the
          lane remains unassigned refuses; empty scope collides unless the instance carries
          a distinct scope_disjoint key; negative before/after, paused true, or missing
          review-age fields in the capacity file refuse (Noema OPS-DISPATCH r2).
  plan-hour HOUR.json --day-plan FILE --day-plan-sha SHA --hadi-verdict-ref REF
            --catalog ASSIGNMENT.md --lanes FILE --capacity-sha SHA
            --instances-dir DIR --queue-manifest FILE --hour H
            (full-length sha pins; hour slice YYYY-MM-DDTHH real date/hour; day plan
            approved:true + verdict ref; duplicate day-plan row ids refuse; row type/hour;
            lane == catalog type default_lane; dependencies listed before dependents;
            underfill while a fitting approved row remains refuses; estimates = catalog)
  note NOTE --instance ID --hour-plan HOUR.json   lane_totals= in the note must equal
            the per-lane totals computed from HOUR.json instances (banana:999 refuses)
  comms ANSWER --own-inbox DIR --other-inbox DIR --last-answered ID
        [--genesis-id ID] --proof-due yes|no [--proof-cadence TEXT --last-proof REF --repo-root DIR]
          every unanswered id answered on its own line with a citation that RESOLVES:
          a plans/... path existing under --repo-root (default cwd) or a commit sha that
          exists in that repo; invented paths/shas refuse, channel-proof alike. Proof due
          (pinned cadence + last proof) requires the channel-proof line even when
          unanswered notes exist. held_on holds only the ids on their own held_on lines;
          every other unanswered id still needs its cited answer (Noema OPS-COMMS r2).
  condense RECORD --instances-dir DIR --done-ids a,b --lessons-board FILE
           --standards FILE --watermark W
          duplicate done-ids refuse; carried-by must EQUAL a standard id parsed from the
          standards file (never a substring); each lesson line cites a DONE instance id
          from the window or a ruling in the record (Noema OPS-CONDENSE r2).
  condense-inputs RULINGS --standards FILE --lessons-board FILE --catalog FILE
          [--watermark W --instances-dir DIR]  mint preflight (objquest13): rulings
          structured rows, canonical (non-draft) standards groups, board exact-row
          uniqueness, catalog non-empty, genesis/prior watermark bound; a prose
          rulings source or draft standards refuses before mint, not after work.
  note NOTE --instance ID [--contains a,b] [--differs-from FILE]
          contains tokens match on word boundaries at word-char edges (r-100 does not
          match inside r-1000).
  manifesto-report REPORT --hour YYYY-MM-DDTHH --stamps ACTIVE.jsonl --history HISTORY.jsonl
            --standards VIDEO.json --instance ID
            hour is an America/New_York slice converted DST-aware to instants (r4); naive
            stamps read as NY wall time, offset-aware stamps as instants; stamps/history
            parse strictly (garbage, duplicate keys/lines, negative or non-integer
            output_count, unclosed in-hour runs refuse); all named chart/audio/tier
            standard keys must be present; recomputes active (union of run intervals),
            runs, reports, items; exact hour token, links line, tier cap + bound, idle gaps
  manifesto-history HISTORY --hour H --instance ID [--absent yes] [--manifesto REPORT]
            strict lines; exactly one manifesto line for the hour under any instance,
            tier/active_minutes/items/at shape-valid and bound to --manifesto (required
            for the sealing check); --absent = already-sealed refusal
  manifesto-note NOTE --instance ID --hour H --manifesto REPORT
            note instance/hour/tier/active_minutes exactly equal the manifesto
            header + key lines (tier FULL / active 9999 presence-only refused, r3)
  chart-columns CHART --columns 2 --phone-width 390 [--standards VIDEO.json
            --min-w W --min-h H]
            tokens positive and, with --standards, exactly the standards values (r4);
            every column carries content, clean gutter, still legible scaled to phone width
  spoken-script SCRIPT --voice VOICE.mp3
            no URLs/paths/ids read aloud; word count matches the voice duration (80..230 wpm)
  lane-pair TLDR --resp RESP
          D16 session binding: TLDR carries exactly one worker_session id, resp exactly
          one agent_session id, the two differ; resp session_log names the worker log
          (<tldr stem>.session.log beside the TLDR, exact derived path) and both that
          log and the resp's own log (<resp stem>.session.log, so a normal
          <stamp>-resp.md keeps <stamp>-resp.session.log while side-disjoint
          TEST-<instance>-resp.md copies never share one log) exist non-empty
          carrying exactly one
          session_id line equal to their side's id (copied id without its log refuses;
          ids are self-reported, this raises the bar, it is not proof of authorship)
  --selftest   planted good/bad cases for every subcommand
"""
import datetime as dt, hashlib, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jobs import OK_NEXT, BUCKETS  # single source: lifecycle + kill buckets
import yaml

LIFECYCLES = set(OK_NEXT) | {s for v in OK_NEXT.values() for s in v}
IDENTITY = ["type_id", "type_version", "version", "instance_id", "claimed_by",
            "objective", "source", "scope", "target_files", "target_paths",
            "may_create_paths", "deliverables", "depends_on_instances",
            "parent_instance", "redo_of",
            # OPS-QUEUE-REPAIR r5: attempts reset, estimate inflated, done_at
            # forged, claimed_at bumped, held_minutes forged all passed.
            "attempts", "estimated_minutes", "done_at", "own_minutes",
            "maker_run", "claimed_at", "held_minutes", "held_since"]
ROLES = {"builder", "reviewer", "condenser", "lead"}

def fail(msg): print(f"REFUSED: {msg}"); return 1
def read(p):
    with open(p) as f: return f.read()
def sha_of(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def front_matter(p):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", read(p), re.S)
    if not m: raise ValueError(f"{p}: no front matter")
    return yaml.safe_load(m.group(1)) or {}
def strict_front_matter(p):
    """Front matter refusing duplicate YAML keys at any mapping level
    (OPS-DISPATCH r5: lifecycle RUNNING-then-CLAIMABLE last-value-wins)."""
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", read(p), re.S)
    if not m: raise ValueError(f"{p}: no front matter")
    class StrictLoader(yaml.SafeLoader): pass
    def construct_mapping(loader, node, deep=False):
        keys = []
        for key_node, _ in node.value:
            k = loader.construct_object(key_node, deep=deep)
            if k in keys:
                raise ValueError(f"{p}: duplicate YAML key {k!r} in front matter")
            keys.append(k)
        return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)
    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    return yaml.load(m.group(1), Loader=StrictLoader) or {}
def record_lines(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"^([a-z][a-z0-9_-]*):\s*(.*)$", line.strip())
        if m: out.setdefault(m.group(1), []).append(m.group(2).strip())
    return out
def front_matter_strict(p):
    text = read(p)
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m: raise ValueError(f"{p}: no front matter")
    node = yaml.compose(m.group(1))
    if isinstance(node, yaml.MappingNode):
        keys = [k.value for k, v in node.value]
        dups = sorted({k for k in keys if keys.count(k) > 1})
        if dups: raise ValueError(f"{p}: duplicate front-matter keys {dups}")
    return yaml.safe_load(m.group(1)) or {}
def instances_strict(d):
    """{instance_id: (front_matter, path)}; the join is total (OPS-CONDENSE
    r6): non-.md top files, files without instance_id, duplicate ids and
    duplicate YAML keys at any mapping level all refuse, never hide or
    shadow. objquest17: the real job_instances dir is not flat -- 428
    per-instance artifact subdirectories (<instance_id>/ and the legacy
    <instance_id>.files/) hold submits/briefs/renders beside 491 top .md
    instances, so refusing every subdirectory made condense unrunnable on
    the real dir (genesis join refused ASSET-PLAN-U1-noema-R16/). An
    artifact subdir is admitted only when bound to a top instance id;
    orphan subdirs, symlinks, and any nested .md declaring instance_id
    (a hidden instance) still refuse -- totality is kept, shape is real."""
    out = {}; subdirs = []
    for f in sorted(os.listdir(d)):
        path = os.path.join(d, f)
        if os.path.islink(path):
            raise ValueError(f"instance entry {f} is a symlink (join is total)")
        if os.path.isdir(path):
            subdirs.append(f); continue
        if not f.endswith(".md"):
            raise ValueError(f"instance file {f} is not .md (join is total; it must not hide)")
        fm = strict_front_matter(path)
        iid = fm.get("instance_id")
        if not iid:
            raise ValueError(f"instance file {f} has no instance_id (join is total)")
        if iid in out:
            raise ValueError(f"duplicate instance_id {iid}: {out[iid][1]} and {path}")
        out[iid] = (fm, path)
    for f in subdirs:
        owner = f[:-len(".files")] if f.endswith(".files") else f
        if owner not in out:
            raise ValueError(f"instance subdirectory {f}/ is not bound to a top "
                             f"instance_id (join is total; orphan artifact dir refuses)")
        for root, dirs, files in os.walk(os.path.join(d, f)):
            for dd in dirs:
                if os.path.islink(os.path.join(root, dd)):
                    raise ValueError(f"instance artifact subdir {f}/{dd} is a symlink (join is total)")
            for fn in files:
                fp = os.path.join(root, fn)
                if os.path.islink(fp):
                    raise ValueError(f"instance artifact {f}/{fn} is a symlink (join is total)")
                if fn.endswith(".md"):
                    try: fm = strict_front_matter(fp)
                    except Exception: continue
                    if isinstance(fm, dict) and fm.get("instance_id"):
                        raise ValueError(f"hidden instance {fm['instance_id']} in artifact "
                                         f"subdir {f}/{fn} (join is total; instances live top-level)")
    return out
def instances_in(d):
    out = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".md"):
            try: fm = front_matter(os.path.join(d, f))
            except Exception: continue
            if fm.get("instance_id"): out[fm["instance_id"]] = fm
    return out
def is_num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def strict_json(text, what):
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out: raise ValueError(f"{what}: duplicate JSON key {k!r}")
            out[k] = v
        return out
    def bad(x): raise ValueError(f"{what}: non-finite JSON constant {x}")
    return json.loads(text, object_pairs_hook=hook, parse_constant=bad)
def words(s): return len([w for w in re.split(r"\s+", s or "") if w.strip(" .,:;")])

# ---------------------------------------------------------------- queue-repair
def _normalize_bound_line(ln):
    """OPS-QUEUE-REPAIR r8: normalise a note/record line before bound-key
    matching -- strip BOM/zero-width (Cf), fold fullwidth colon/equals,
    unwrap markdown link/table/checkbox/code-span/flow-mapping/quoted
    keys, so a disguised bound-key line matches as the key it names."""
    import unicodedata
    s = "".join(c for c in (ln or "") if unicodedata.category(c) != "Cf")
    s = s.replace("\ufeff", "").replace("\uff1a", ":").replace("\uff1d", "=")
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = s.replace("`", "").strip()
    s = re.sub(r"^[-*+]\s*\[[ xX]\]\s*", "", s)
    s = re.sub(r"^[-*+]\s+", "", s)
    s = s.strip().strip("#>*").strip()
    if s.startswith("{") and s.endswith("}"):
        s = s[1:-1].strip().replace('"', "").replace("'", "")
    s = s.strip("*_ ").strip()
    if "|" in s:
        s = s.strip("|").strip()
        s = re.sub(r"\s*\|\s*", ": ", s, count=1).replace("|", " ")
    s = re.sub(r'^[\"\']+', "", s)
    s = re.sub(r'[\"\']\s*:', ":", s)
    return s.strip()
def _strip_format(s):
    # OPS-COMMS r8: zero-width/format (Cf) bytes are not content; strip them
    # before every non-emptiness and distinct-word test.
    import unicodedata
    return "".join(c for c in (s or "") if unicodedata.category(c) != "Cf")
def distinct_words(s):
    return {w.strip(" .,:;").lower() for w in re.split(r"\s+", _strip_format(s)) if w.strip(" .,:;")}

def parse_time(v):
    # OPS-QUEUE-REPAIR r5: offsets were stripped without converting, so
    # 14:00-12:00 vs 14:30Z compared as if both were wall-clock. Compare
    # aware instants in UTC; a naive stamp is read as UTC.
    if isinstance(v, dt.datetime):
        t = v
    else:
        try: t = dt.datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
        except ValueError: return None
    if t.tzinfo is None: t = t.replace(tzinfo=dt.timezone.utc)
    return t.astimezone(dt.timezone.utc)

def token_in(line, tok):
    # Word boundaries at word-char/hyphen edges: X-100 must not certify X-1,
    # and a ref inside a longer token does not count (OPS-QUEUE-REPAIR r5).
    return re.search(r"(?<![\w-])" + re.escape(tok) + r"(?![\w-])", line) is not None

def open_queue_log(rec):
    """Record queue-log: first token is the path (rest may cite a line). It must exist and
    name the instance — Noema r3: /nonexistent/queue.log passed, the log was never opened."""
    raw = rec["queue-log"][0].split()[0] if rec["queue-log"][0].split() else ""
    cands = [raw, raw[len("plans/"):] if raw.startswith("plans/") else raw]
    for c in cands:
        if c and os.path.isfile(c):
            text = read(c)
            return (text, os.path.realpath(c)) if text.strip() else None
    return None

def verify_evidence(rec, before, a):
    """Return a refusal string or None. Evidence is re-derived, never trusted from the record."""
    kind, iid = rec["evidence-kind"][0], a["instance-id"]
    opened = open_queue_log(rec)
    if opened is None:
        return f"queue-log {rec['queue-log'][0]!r} does not exist or is empty (opened and checked)"
    log, log_path = opened
    # OPS-QUEUE-REPAIR r4/r5: a self-certifying queue-log equal to the
    # record passed; the log is pinned at mint and never the record,
    # instance, before-copy or submit note.
    pinned = a.get("queue-log")
    if not pinned:
        return "queue-log not pinned to the checker (--queue-log required, mint source)"
    if log_path != os.path.realpath(pinned):
        return f"record queue-log {log_path} != mint-pinned queue log {pinned}"
    # r8: the queue-log value is the pinned path plus at most a line
    # reference; trailing assertions (state-after: DONE approved: true
    # after the path) refuse instead of riding the allowed line.
    _ql = rec["queue-log"][0].strip()
    _rest = _ql[len(_ql.split()[0]):].strip() if _ql.split() else ""
    if _rest and not re.fullmatch(r"(?:line\s+\d+|:\d+|#L?\d+|L\d+)", _rest, re.I):
        return (f"record queue-log value {_ql!r} is not the pinned path plus "
                "at most a line reference (trailing assertions refuse)")
    for label, path in (("record", a.get("record")), ("instance", a.get("instance")),
                        ("before", a.get("before")), ("submit", a.get("submit"))):
        if path and log_path == os.path.realpath(path):
            return f"queue-log is the {label} file itself (self-certifying evidence refused)"
    if not any(token_in(line, iid) for line in log.splitlines()):
        return f"queue log never names instance {iid} on a word boundary"
    if kind == "past-kill":
        if before.get("lifecycle") not in ("CLAIMED", "RUNNING", "KILLED"):
            return f"past-kill but before lifecycle is {before.get('lifecycle')!r}, not CLAIMED/RUNNING/KILLED"
        claimed = parse_time(before.get("claimed_at"))
        if claimed is None:
            return "past-kill but before claimed_at missing/unparseable"
        est = before.get("estimated_minutes")
        if not is_num(est):
            return "past-kill but before estimated_minutes not numeric; kill bucket cannot be derived"
        bucket = next((b for b in BUCKETS if est <= b), None)
        if bucket is None:
            return f"estimate {est} past largest kill bucket {BUCKETS}"
        if len(rec.get("evidence-at", [])) != 1:
            return "past-kill needs exactly one evidence-at: ISO timestamp"
        at = parse_time(rec["evidence-at"][0])
        if at is None:
            return f"evidence-at {rec['evidence-at'][0]!r} not an ISO timestamp"
        kill = claimed + dt.timedelta(minutes=2 * bucket)
        stamped = parse_time(before.get("kill_at"))
        if stamped and stamped > kill: kill = stamped  # held pause extends kill_at (jobs.py move)
        if at <= kill:
            return (f"not past kill: evidence-at {at} <= kill {kill} "
                    f"(claimed_at {claimed} + 2x bucket {bucket}); merely slow inside its bucket")
        # r4/r5: future evidence-at 2999 on a fresh claim passed.
        now = dt.datetime.now(dt.timezone.utc)
        if at > now:
            return f"evidence-at {at} is in the future (checker now {now}); evidence cannot postdate the check"
        # Tie evidence-at to a queue-log timestamp on a line naming the
        # instance: the log must show the stuck state after kill, at or
        # before evidence-at.
        stamps = []
        for line in log.splitlines():
            if not token_in(line, iid): continue
            for ts in re.findall(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:?\d{2})?", line):
                t = parse_time(ts.replace(" ", "T"))
                if t: stamps.append(t)
        if not any(kill < t <= at for t in stamps):
            return (f"no queue-log timestamp naming {iid} in (kill {kill}, evidence-at {at}]; "
                    "evidence-at is not tied to the queue log")
    elif kind == "refused-commit":
        if len(rec.get("evidence-ref", [])) != 1 or not rec["evidence-ref"][0].split():
            return "refused-commit needs exactly one evidence-ref: token"
        ref = rec["evidence-ref"][0].split()[0]
        generic = {"refused", "refusal", "commit", "refused-commit", "instance",
                   "queue", "log", "error", "failed", "failure", "rejected"}
        # r7: a real commit/ref token is at least seven characters (a1 refuses).
        if ref == iid or ref.lower() in generic or len(ref) < 7 or \
                not re.fullmatch(r"(?=.*\d)[A-Za-z0-9][A-Za-z0-9._-]*", ref):
            return (f"refused-commit evidence-ref {ref!r} is not a commit/ref token "
                    "distinct from the instance id and generic log words")
        if not any(token_in(line, ref) and token_in(line, iid) for line in log.splitlines()):
            return f"refused-commit ref {ref!r} not on any queue-log line naming {iid}"
    elif kind in ("dependency-cycle", "orphan"):
        if not a.get("instances-dir"):
            return f"{kind} needs --instances-dir to verify against the queue"
        # r7: the instances join is strict/total here too: an orphan parent
        # present as PARENT-9.MD, duplicate ids, subdirectories and
        # no-instance_id files refuse instead of hiding the parent.
        try:
            inst = {k: v[0] for k, v in instances_strict(a["instances-dir"]).items()}
        except ValueError as e:
            return str(e)
        if kind == "orphan":
            parent = before.get("parent_instance")
            if not parent:
                return "orphan but before parent_instance is empty"
            if str(parent) == str(iid):
                return "orphan parent_instance is the instance itself (self-parent refused)"
            if parent in inst:
                return f"orphan claimed but parent {parent} exists in instances dir"
            if not any(token_in(line, parent) and token_in(line, iid) for line in log.splitlines()):
                return f"queue log has no line naming orphan {iid} and missing parent {parent}"
        else:
            if len(rec.get("cycle", [])) != 1:
                return "dependency-cycle needs exactly one cycle: id,id,... line"
            members = [x.strip() for x in rec["cycle"][0].split(",") if x.strip()]
            if len(members) < 2 or iid not in members or len(set(members)) != len(members):
                return f"cycle {members} must name {iid} plus distinct others"
            for m in members:
                if m not in inst and m != iid:
                    return f"cycle member {m} not in instances dir"
                mstate = before.get("lifecycle") if m == iid else (inst.get(m) or {}).get("lifecycle")
                # r8: a member lifecycle outside the jobs.py set (lowercase
                # done, banana) refuses before the terminal-state check.
                if mstate not in LIFECYCLES:
                    return (f"cycle member {m} lifecycle {mstate!r} not in the "
                            "jobs.py lifecycle set (invalid members cannot be stuck)")
                # r7: every terminal/dead state refuses, not only DONE/CONDENSED.
                if mstate in ("DONE", "CONDENSED", "KILLED", "FAILED", "CANCELLED"):
                    return f"cycle member {m} is {mstate} (terminal/dead members cannot be stuck in a cycle)"
            graph = {i: (fm.get("depends_on_instances") or []) for i, fm in inst.items()}
            graph[iid] = before.get("depends_on_instances") or graph.get(iid, [])
            # every member must reach the next, closing back to the first: a real cycle, not a list
            for x, y in zip(members, members[1:] + members[:1]):
                seen, stack = set(), list(graph.get(x, []))
                while stack and y not in seen:
                    n = stack.pop(); seen.add(n); stack += graph.get(n, [])
                if y not in seen:
                    return f"no dependency path {x} -> {y}; named cycle is not a cycle"
    return None

def _exact_eq(x, y):
    """Type-exact equality (r7): True never equals 1, 1 never equals 1.0,
    recursively through dicts/lists."""
    if type(x) is not type(y):
        return False
    if isinstance(x, dict):
        return set(x) == set(y) and all(_exact_eq(x[k], y[k]) for k in x)
    if isinstance(x, (list, tuple)):
        return len(x) == len(y) and all(_exact_eq(u, v) for u, v in zip(x, y))
    return x == y

def cmd_queue_repair(a):
    rec_text = read(a["record"]); rec = record_lines(rec_text)
    # r7: the record is exact lowercase key lines only. A capitalised,
    # indented or prose line repeating/contradicting a bound key
    # (State-After: DONE, Approved: false, "the instance is DONE and
    # approved") refuses instead of being ignored by the lowercase parser.
    for ln in rec_text.splitlines():
        if ln.strip() and not re.match(r"^[a-z][a-z0-9_-]*: \S", ln):
            return fail(f"repair record line is not an exact lowercase key "
                        f"line: {ln.strip()!r} (capitalised/indented/prose "
                        "contradictions refuse)")
    for k in ("instance", "evidence-kind", "stuck-step", "cause", "change",
              "state-after", "queue-log"):
        if len(rec.get(k, [])) != 1:
            return fail(f"record needs exactly one '{k}:' line, has {len(rec.get(k, []))}")
    if rec["instance"][0] != a["instance-id"]:
        return fail(f"record instance {rec['instance'][0]!r} != {a['instance-id']!r}")
    if rec["evidence-kind"][0] not in ("past-kill", "dependency-cycle", "orphan", "refused-commit"):
        return fail(f"evidence-kind {rec['evidence-kind'][0]!r} not a stuck kind")
    for k in ("stuck-step", "cause", "change"):  # Noema r3: banana banana satisfied all three
        if len(distinct_words(rec[k][0])) < 3:
            return fail(f"'{k}:' needs 3+ distinct words of real content: {rec[k][0]!r}")
    if len({rec[k][0].strip().lower() for k in ("stuck-step", "cause", "change")}) < 3:
        return fail("stuck-step, cause and change must differ from each other")
    if re.search(r"re-?run[\s_-]+unchanged|no change|nothing changed",
                 _normalize_bound_line(rec["change"][0]), re.I):
        return fail("change is a rerun unchanged; never reactivate unchanged")
    # r8: allowed free values (stuck-step/cause/change/held_on) may not
    # embed a bound-key, approved or FAILED assertion inside the value
    # line (cause "... state-after: DONE approved true", change "repair
    # failed completed unsuccessfully", stuck-step "result FAILED ...").
    for k in ("stuck-step", "cause", "change", "held_on"):
        for val in rec.get(k, []):
            nv = _normalize_bound_line(val)
            if re.search(r"\b(state[-_ ]after|evidence[-_ ](?:kind|at|ref)|"
                         r"instance[-_ ]id|held[-_ ]on|queue[-_ ]log|"
                         r"stuck[-_ ]step|cause|change|instance|approved|"
                         r"result|outcome|status)\s*[:=]", nv, re.I) or \
                    re.search(r"\bstate[-_ ]after\b", nv, re.I) or \
                    re.search(r"\bapproved\b", nv, re.I) or \
                    re.search(r"\b(failed|failure|unsuccessful\w*|"
                              r"did not happen|not done|not completed)\b", nv, re.I):
                return fail(f"record '{k}:' value embeds a bound-key/approved/"
                            f"FAILED assertion: {val!r} (contradictions inside "
                            "allowed value lines refuse)")
    state = rec["state-after"][0]
    if state not in LIFECYCLES:
        return fail(f"state-after {state!r} not in lifecycle (jobs.py OK_NEXT)")
    # r5: a fabricated before-copy already carrying the edit passed; the
    # before-copy is verified by sha against the mint-pinned source.
    if not a.get("before-sha") or not re.fullmatch(r"[0-9a-f]{64}", a["before-sha"]):
        return fail("before-copy sha not pinned to the checker (--before-sha full sha256 required)")
    if sha_of(a["before"]) != a["before-sha"]:
        return fail("before-copy sha != mint-pinned source sha (fabricated before refused)")
    # r5/r6: every repair kind returns to the queue, never SUBMITTED,
    # SEALED, IN_REVIEW or DONE without work.
    if state not in ("CLAIMABLE", "HELD", "KILLED", "ESCALATED", "CANCELLED"):
        return fail(f"{rec['evidence-kind'][0]} repair state-after {state} not in "
                    "CLAIMABLE/HELD/KILLED/ESCALATED/CANCELLED (never SUBMITTED/SEALED/IN_REVIEW/DONE)")
    allowed_keys = {"instance", "evidence-kind", "stuck-step", "cause", "change",
                    "state-after", "queue-log"}
    allowed_keys |= {"past-kill": {"evidence-at"}, "refused-commit": {"evidence-ref"},
                     "dependency-cycle": {"cycle"}, "orphan": set()}[rec["evidence-kind"][0]]
    if state == "HELD": allowed_keys.add("held_on")
    extra_keys = sorted(set(rec) - allowed_keys)
    if extra_keys:
        return fail(f"repair record keys {extra_keys} outside the allowed set for "
                    f"{rec['evidence-kind'][0]} state-after {state}")
    # r7: strict front matter both sides; duplicate YAML keys
    # (lifecycle DONE-then-CLAIMABLE, attempts 99-then-1) refuse
    # instead of last-value-wins.
    try:
        after = strict_front_matter(a["instance"])
        before = strict_front_matter(a["before"])
    except ValueError as e:
        return fail(str(e))
    if after.get("instance_id") != a["instance-id"]:
        return fail("repaired instance file id does not match record")
    if after.get("lifecycle") != state:
        return fail(f"instance lifecycle {after.get('lifecycle')!r} != state-after {state!r} (re-read at head)")
    prev = before.get("lifecycle")
    err = verify_evidence(rec, before, a)
    if err: return fail(err)
    diff = [k for k in set(before) | set(after)
            if not _exact_eq(before.get(k), after.get(k))]
    # r7: held_on may change only when state-after is HELD (CLAIMABLE with
    # held_on banana potato set refuses).
    if "held_on" in diff and state != "HELD":
        return fail(f"held_on changed but state-after is {state}, not HELD "
                    "(held_on changes only on a HELD repair)")
    # r6: diff allowlist -- only lifecycle and held_on may change, plus
    # held_since as the one named stamp exception when state-after is HELD;
    # the instance body must be byte-identical to the before-copy.
    allowed_diff = {"lifecycle", "held_on"} | ({"held_since"} if state == "HELD" else set())
    if set(diff) - allowed_diff:
        return fail(f"repair diff {sorted(set(diff) - allowed_diff)} outside the allowlist "
                    f"{sorted(allowed_diff)} (kill_at/deadline/approved/seal edits refuse)")
    def body_of(path):
        m = re.match(r"^---\n.*?\n---\n?(.*)$", read(path), re.S)
        return m.group(1) if m else None
    if body_of(a["instance"]) != body_of(a["before"]):
        return fail("instance body differs from the before-copy (body rewrite refused)")
    # r4/r5: stamp-only RUNNING->RUNNING with claimed_at bumped and
    # held_minutes forged passed; stamps alone are not a repair.
    # r7: a same-lifecycle repair refuses as a no-op even when held_on
    # alone changed (orphan CLAIMABLE to CLAIMABLE held_on-only refuses).
    if not diff or state == prev:
        return fail(f"no-op repair: state-after {state} equals before lifecycle "
                    f"(diff={diff}); never reactivate unchanged")
    reactivated = state == "CLAIMABLE" and prev in ("CLAIMED", "RUNNING", "KILLED", "ESCALATED", "FAILED")
    if state != prev and state not in OK_NEXT.get(prev, set()) and not reactivated:
        return fail(f"illegal repair transition {prev} -> {state}")
    if state == "HELD":
        held = rec.get("held_on", [])
        if len(held) != 1 or words(held[0]) < 2:
            return fail("state-after HELD needs exactly one held_on: naming the exact input")
        if str(after.get("held_on", "")).strip() != held[0]:
            return fail("instance held_on does not match record held_on")
        held_since = parse_time(after.get("held_since"))
        if held_since is None:
            return fail("state-after HELD needs held_since stamped on the instance "
                        "(the one named stamp exception)")
        # r7: freshly stamped at the repair: not future (2999 refuses) and
        # not a stale unchanged stamp carried from the before-copy (2020).
        if held_since > dt.datetime.now(dt.timezone.utc):
            return fail(f"held_since {after.get('held_since')!r} is in the future; "
                        "it must be freshly stamped at the repair")
        if _exact_eq(before.get("held_since"), after.get("held_since")) or \
                (parse_time(before.get("held_since")) is not None and
                 parse_time(before.get("held_since")) == held_since):
            return fail("held_since is unchanged from the before-copy "
                        "(stale stamp); stamp it fresh at the repair")
        # r8: fresh within a bounded window of the repair evidence, not
        # merely changed-and-not-future (2020-01 moved to stale 2020-06
        # passed). Anchor: evidence-at, else the latest queue-log
        # timestamp naming the instance, else checker now. Window
        # [anchor-1d, anchor+7d] keeps sealed repairs re-checkable.
        anchor = parse_time((rec.get("evidence-at") or [None])[0])
        if anchor is None:
            try:
                _log = read(a["queue-log"]) if a.get("queue-log") else ""
            except OSError:
                _log = ""
            _stamps = [parse_time(ts.replace(" ", "T")) for line in _log.splitlines()
                       if token_in(line, a["instance-id"])
                       for ts in re.findall(
                           r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?"
                           r"(?:Z|[+-]\d{2}:?\d{2})?", line)]
            _stamps = [t for t in _stamps if t]
            anchor = max(_stamps) if _stamps else dt.datetime.now(dt.timezone.utc)
        if not (anchor - dt.timedelta(days=1) <= held_since
                <= anchor + dt.timedelta(days=7)):
            return fail(f"held_since {after.get('held_since')!r} is not fresh "
                        f"within [evidence-1d, evidence+7d] of {anchor} "
                        "(stale-but-changed stamp refuses); stamp it at the repair")
    for k in IDENTITY:  # union of keys: absent-in-before added-in-after also refuses (r5)
        if k == "held_since" and state == "HELD": continue  # r6 named exception
        if (k in before or k in after) and not _exact_eq(before.get(k), after.get(k)):
            return fail(f"identity field {k} changed by repair (kill/reactivate or -R instead)")
    print(f"queue-repair OK: {a['instance-id']} {prev}->{state}")
    return 0

# ---------------------------------------------------------------- dispatch
def cmd_dispatch(a):
    try:
        rec = strict_json(read(a["record"]), "dispatch record")
        lanes_doc = strict_json(read(a["lanes"]), "capacity file")
        plan = strict_json(read(a["plan"]), "plan")
    except ValueError as e:
        return fail(str(e))
    if not isinstance(rec, dict) or set(rec) != {"plan_sha", "assignments", "lanes"}:
        return fail(f"dispatch record keys {sorted(rec) if isinstance(rec, dict) else type(rec).__name__} != plan_sha/assignments/lanes (extra keys refuse)")
    if not isinstance(lanes_doc, dict) or set(lanes_doc) != {"lanes", "paused",
            "review_age_limit_min", "oldest_unreviewed_age_min"}:
        return fail(f"capacity file keys {sorted(lanes_doc) if isinstance(lanes_doc, dict) else type(lanes_doc).__name__} != lanes/paused/review_age_limit_min/oldest_unreviewed_age_min (extra keys refuse)")
    lanes = lanes_doc.get("lanes", {}) if isinstance(lanes_doc, dict) else {}
    if not isinstance(lanes, dict) or not lanes: return fail("capacity file has no lanes")
    for label, pin, path in (("plan", a.get("plan-sha"), a["plan"]),
                             ("capacity", a.get("capacity-sha"), a["lanes"])):
        if not pin or not re.fullmatch(r"[0-9a-f]{64}", pin):
            return fail(f"{label} sha pin {pin!r} is not a full-length 64-hex sha256")
        if sha_of(path) != pin:
            return fail(f"{label} file sha does not match pinned {label} sha")
    if rec.get("plan_sha") != a["plan-sha"]:
        return fail("record plan_sha != pinned plan sha")
    if lanes_doc.get("paused") is not False:
        return fail(f"capacity paused {lanes_doc.get('paused')!r} is not exactly false")
    limit, age = lanes_doc.get("review_age_limit_min"), lanes_doc.get("oldest_unreviewed_age_min")
    if not (is_num(limit) and is_num(age)) or limit <= 0 or age < 0:
        return fail("capacity review-age fields must be finite, limit > 0, age >= 0")
    if age > limit:
        return fail(f"oldest unreviewed {age} > review-age limit {limit}: reviews first")
    for lane, cap in lanes.items():
        if not isinstance(cap, dict) or set(cap) != {"high_water_min", "low_water_min"}:
            return fail(f"lane {lane} capacity keys != high_water_min/low_water_min")
        high, low = cap["high_water_min"], cap["low_water_min"]
        if not (is_num(high) and is_num(low)) or not (0 <= low <= high) or high <= 0:
            return fail(f"lane {lane} water marks low={low!r} high={high!r}: need finite 0 <= low <= high, high > 0")
    if not isinstance(plan, dict) or plan.get("approved") is not True:
        return fail("plan is not approved:true (unapproved plan refuses)")
    if not set(plan) <= {"approved", "instances", "hour", "day_plan_sha"}:
        return fail(f"plan extra top-level keys {sorted(set(plan) - {'approved', 'instances', 'hour', 'day_plan_sha'})} refuse")
    if "hour" in plan:
        # r7: shape alone let 2026-99-99T12 / 2026-02-30T12 through; the
        # hour must be a real calendar date-hour.
        if not (isinstance(plan["hour"], str) and re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T([01]\d|2[0-3])(:00)?", plan["hour"])):
            return fail(f"plan hour {plan['hour']!r} is not a real hour shape YYYY-MM-DDTHH")
        try:
            dt.datetime.strptime(plan["hour"][:13], "%Y-%m-%dT%H")
        except ValueError:
            return fail(f"plan hour {plan['hour']!r} is not a real calendar date-hour")
    if "day_plan_sha" in plan and not (isinstance(plan["day_plan_sha"], str)
            and re.fullmatch(r"[0-9a-f]{64}", plan["day_plan_sha"])):
        return fail(f"plan day_plan_sha {plan['day_plan_sha']!r} is not a full-length 64-hex pin")
    rows = plan.get("instances")
    if not isinstance(rows, list) or not rows:
        return fail("approved plan slice has no instances list (ids read only from approved instances shape)")
    plan_lane = {}
    for r in rows:
        if not isinstance(r, dict): return fail("plan instances row is not an object")
        if not set(r) <= {"instance", "id", "instance_id", "lane"}:
            return fail(f"plan row extra keys {sorted(set(r) - {'instance', 'id', 'instance_id', 'lane'})} refuse (estimate lives on the instance/catalog)")
        # r7: exactly one identity key; instance/id/instance_id naming
        # different ids at once (I-1/I-9/I-8) refuses, never first-wins.
        id_keys = [k for k in ("instance", "id", "instance_id") if k in r]
        if len(id_keys) != 1:
            return fail(f"plan row identity keys {id_keys} != exactly one of instance/id/instance_id")
        iid = r[id_keys[0]]
        if not isinstance(iid, str) or not iid.strip():
            return fail("plan instances row names no instance id")
        if iid in plan_lane: return fail(f"duplicate plan instance {iid}")
        plan_lane[iid] = r.get("lane")
    plan_ids = set(plan_lane)
    # total queue join: duplicate ids / unparseable front matter refuse, never skip
    inst = {}
    for root, dirs, files in os.walk(a["instances-dir"]):
        # r7: a symlinked subdirectory is refused, never silently
        # unwalked (claimed load/scope hid inside it).
        for dd in dirs:
            if os.path.islink(os.path.join(root, dd)):
                return fail(f"instance subdirectory {os.path.relpath(os.path.join(root, dd), a['instances-dir'])} is a symlink (queue join is total; symlinked subdirectories refuse)")
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(root, f), a["instances-dir"])
            if os.path.islink(os.path.join(root, f)):
                return fail(f"instance file {rel} is a symlink (queue join is total)")
            if not f.endswith(".md"):
                return fail(f"instance file {rel} is not .md (queue join is total "
                            "incl. subdirectories; a .MD instance must not hide)")
            try:
                fm = strict_front_matter(os.path.join(root, f))
            except Exception as e:
                return fail(f"instance file {rel} front matter unparseable: {e}")
            iid = fm.get("instance_id")
            if not iid: return fail(f"instance file {rel} has no instance_id")
            if iid in inst: return fail(f"duplicate instance_id {iid} in queue ({rel})")
            # r7: unknown lifecycle spellings (CLAIMED<space>, claimed)
            # refuse in the total join so claimed load cannot hide.
            if fm.get("lifecycle") not in LIFECYCLES:
                return fail(f"instance {iid} lifecycle {fm.get('lifecycle')!r} is not a known lifecycle (unknown spellings refuse)")
            # r7: scope is a flat dict of scalars; string/nested scope
            # refuses instead of collapsing to empty-scope.
            scope = fm.get("scope")
            if scope is not None:
                if not isinstance(scope, dict):
                    return fail(f"instance {iid} scope {scope!r} is not a dict (non-dict scope refuses)")
                for sk, sv in scope.items():
                    if isinstance(sv, (dict, list, tuple, set)) or \
                            isinstance(sk, (dict, list, tuple, set)):
                        return fail(f"instance {iid} scope {sk!r}={sv!r} is nested (flat scalar scope only)")
            if "depends_on_instances" in fm and fm["depends_on_instances"] is not None:
                deps = fm["depends_on_instances"]
                if not isinstance(deps, list) or \
                        any(not isinstance(x, str) for x in deps):
                    return fail(f"instance {iid} depends_on_instances {deps!r} is not a list of instance ids")
            # r7: lane and default_lane naming different lanes refuses.
            if fm.get("lane") and fm.get("default_lane") and \
                    fm["lane"] != fm["default_lane"]:
                return fail(f"instance {iid} lane {fm['lane']!r} contradicts default_lane {fm['default_lane']!r}")
            inst[iid] = fm
    catalog_est, catalog_lane, catalog_ver = {}, {}, {}
    if not a.get("catalog") or not os.path.isdir(a["catalog"]):
        return fail(f"catalog directory {a.get('catalog')!r} missing (catalog estimate join never skips)")
    if True:
        for root, dirs, files in os.walk(a["catalog"]):
            # r7: symlinked catalog directories refuse (a duplicate
            # type_id hid inside one, unwalked).
            for dd in dirs:
                if os.path.islink(os.path.join(root, dd)):
                    return fail(f"catalog subdirectory {dd} is a symlink (catalog join is total; symlinked directories refuse)")
            dirs[:] = [dd for dd in dirs if not dd.startswith("_")]
            for f in sorted(files):
                # r7: extension case does not hide a type file (.MD).
                if not f.lower().endswith(".md"): continue
                path = os.path.join(root, f)
                if os.path.islink(path):
                    return fail(f"catalog file {f} is a symlink (catalog join is total)")
                if not read(path).startswith("---\n"):
                    continue  # non-type doc (README/ASSIGNMENT/groups)
                # r7: strict front matter; duplicate YAML keys
                # (default_lane reviewer-then-builder) refuse.
                try: fm = strict_front_matter(path)
                except Exception as e:
                    return fail(f"catalog file {os.path.relpath(path, a['catalog'])} front matter unparseable: {e}")
                if not fm.get("type_id"): continue
                tid = fm["type_id"]
                # r7: duplicate type_id refuses regardless of the second
                # file's estimate shape (no/banana estimate hid it).
                if tid in catalog_est:
                    return fail(f"duplicate catalog type_id {tid} (last-wins refuses)")
                if not is_num(fm.get("estimated_minutes")) or fm["estimated_minutes"] <= 0:
                    return fail(f"catalog type {tid} estimated_minutes {fm.get('estimated_minutes')!r} is not a positive number")
                # r7: catalog version is required; a missing version
                # never skips the instance type_version bind.
                if not isinstance(fm.get("version"), int) or \
                        isinstance(fm.get("version"), bool) or fm["version"] <= 0:
                    return fail(f"catalog type {tid} version {fm.get('version')!r} is missing/not a positive integer (catalog version required)")
                if not isinstance(fm.get("default_lane"), str) or not fm["default_lane"]:
                    return fail(f"catalog type {tid} default_lane {fm.get('default_lane')!r} is missing")
                catalog_est[tid] = fm["estimated_minutes"]
                catalog_lane[tid] = fm.get("default_lane")
                catalog_ver[tid] = fm.get("version")
    if not catalog_est:
        return fail(f"catalog directory {a['catalog']} has no type estimates (empty catalog refused)")
    assigns = rec.get("assignments")
    if not isinstance(assigns, list) or not assigns:
        return fail("assignments is not a non-empty list")
    def canon(v):
        # r7: numeric scope values canonicalize (6.0 equals 6, 06
        # equals 6); digit runs inside strings normalize the same way.
        v = " ".join(str(v).split()).casefold()
        def num(m):
            ip, _, fp = m.group(0).partition(".")
            fp = fp.rstrip("0")
            return str(int(ip)) + ("." + fp if fp else "")
        return re.sub(r"\d+(?:\.\d+)?", num, v)
    def scope_pairs(fm):
        scope = fm.get("scope") or {}
        if isinstance(scope, dict):
            pairs = {(canon(k), canon(v))
                     for k, v in scope.items()
                     if v is not None and str(v).strip()}
            if pairs: return pairs
        dk = canon(fm.get("scope_disjoint") or "")
        return {("scope_disjoint", dk)} if dk else {("empty-scope", "")}
    def is_frozen(fm):
        v = fm.get("frozen")
        return v is not None and v is not False and \
            str(v).strip().casefold() not in ("", "false", "no", "0")
    def lane_of(fm):
        return fm.get("lane") or fm.get("default_lane")
    def claimed_set(fm):
        # r7: claimed_by/claimed_at set in any non-empty-string form
        # refuses, falsy 0/false included; only unset/empty-string pass.
        return any(v is not None and not (isinstance(v, str) and not v.strip())
                   for v in (fm.get("claimed_by"), fm.get("claimed_at")))
    seen, scope_owner, per_lane = set(), {}, {}
    def claim_scope(iid, fm):
        for pair in scope_pairs(fm):
            if pair in scope_owner and scope_owner[pair] != iid:
                return f"scope overlap: {iid} and {scope_owner[pair]} share {pair[0]}={pair[1]}"
            scope_owner[pair] = iid
        return None
    for asg in assigns:
        if not isinstance(asg, dict) or set(asg) != {"instance", "lane", "estimate_min"}:
            return fail(f"assignment keys {sorted(asg) if isinstance(asg, dict) else type(asg).__name__} != instance/lane/estimate_min")
        iid, lane, est = asg["instance"], asg["lane"], asg["estimate_min"]
        if iid in seen: return fail(f"duplicate assignment {iid}")
        seen.add(iid)
        if iid not in plan_ids:
            return fail(f"assigned instance {iid!r} is absent from the approved plan instances")
        if plan_lane.get(iid) and plan_lane[iid] != lane:
            return fail(f"{iid} plan row lane {plan_lane[iid]!r} != assignment lane {lane!r}")
        if lane not in lanes: return fail(f"lane {lane!r} not in pinned capacity file {sorted(lanes)}")
        fm = inst.get(iid)
        if fm is None: return fail(f"assigned instance {iid!r} does not exist in queue")
        if not lane_of(fm):
            return fail(f"{iid} has no lane/default_lane (missing instance lane refuses)")
        if lane_of(fm) != lane:
            return fail(f"{iid} instance lane {lane_of(fm)!r} != assignment lane {lane!r}")
        if fm.get("lifecycle") != "CLAIMABLE":
            return fail(f"{iid} is {fm.get('lifecycle')}, not CLAIMABLE (FROZEN/claimed refused)")
        if is_frozen(fm):
            return fail(f"{iid} is frozen={fm.get('frozen')!r} (any truthy frozen refuses)")
        if claimed_set(fm):
            return fail(f"{iid} CLAIMABLE but claimed_by/claimed_at already set "
                        f"({fm.get('claimed_by')!r}/{fm.get('claimed_at')!r})")
        for dep in fm.get("depends_on_instances") or []:
            if (inst.get(dep) or {}).get("lifecycle") != "DONE":
                return fail(f"{iid} dependency {dep} is not DONE")
        if not is_num(est) or est <= 0 or est != fm.get("estimated_minutes"):
            return fail(f"{iid} estimate {est!r} must be positive and equal instance estimate {fm.get('estimated_minutes')!r}")
        cest = catalog_est.get(fm.get("type_id"))
        if cest is None or est != cest:
            return fail(f"{iid} estimate {est} != catalog estimate {cest!r} for type {fm.get('type_id')!r}")
        if catalog_lane.get(fm.get("type_id")) != lane:
            return fail(f"{iid} assignment lane {lane!r} != catalog default_lane "
                        f"{catalog_lane.get(fm.get('type_id'))!r} for type {fm.get('type_id')!r}")
        cver = catalog_ver.get(fm.get("type_id"))
        if str(fm.get("type_version") or "") != str(cver):
            return fail(f"{iid} type_version {fm.get('type_version')!r} != catalog "
                        f"version {cver!r} for type {fm.get('type_id')!r} (stale instance)")
        err = claim_scope(iid, fm)
        if err: return fail(err + " (empty scope collides unless scope_disjoint)")
        per_lane[lane] = per_lane.get(lane, 0) + est
    computed_before = {}
    for iid, fm in inst.items():
        if fm.get("lifecycle") in ("CLAIMED", "RUNNING", "SUBMITTED", "IN_REVIEW") and iid not in seen:
            err = claim_scope(iid, fm)
            if err: return fail(err + " (claimed work)")
            ln, est = lane_of(fm), fm.get("estimated_minutes")
            if ln not in lanes:
                return fail(f"claimed {iid} lane {ln!r} not in capacity file")
            if not is_num(est) or est <= 0:
                return fail(f"claimed {iid} estimate {est!r} missing/non-numeric/non-positive (never silently skipped)")
            computed_before[ln] = computed_before.get(ln, 0) + est
    rec_lanes = rec.get("lanes")
    if not isinstance(rec_lanes, dict) or set(rec_lanes) != set(per_lane):
        return fail("record lanes must be exactly the lanes receiving assignments")
    def fitting_unassigned(lane, after):
        high = lanes[lane]["high_water_min"]
        for iid in sorted(plan_ids):
            if iid in seen: continue
            fm = inst.get(iid)
            if not fm or fm.get("lifecycle") != "CLAIMABLE" or lane_of(fm) != lane: continue
            if is_frozen(fm): continue
            if claimed_set(fm): continue
            if plan_lane.get(iid) and plan_lane[iid] != lane: continue
            if any((inst.get(dep) or {}).get("lifecycle") != "DONE"
                   for dep in fm.get("depends_on_instances") or []): continue
            est = fm.get("estimated_minutes")
            if is_num(est) and est > 0 and after + est <= high and \
                    not any(pair in scope_owner for pair in scope_pairs(fm)):
                return iid, est
        return None
    for lane, total in per_lane.items():
        row, cap = rec_lanes[lane], lanes[lane]
        if not isinstance(row, dict) or set(row) != {"before_min", "after_min"}:
            return fail(f"lane {lane} record keys != before_min/after_min (extra keys refuse)")
        for k in ("before_min", "after_min"):
            if not is_num(row.get(k)) or row[k] < 0:
                return fail(f"lane {lane} {k} {row.get(k)!r} not a finite non-negative number")
        high, low = cap["high_water_min"], cap["low_water_min"]
        if row["before_min"] != computed_before.get(lane, 0):
            return fail(f"lane {lane} before_min {row['before_min']} != computed from CLAIMED/RUNNING/SUBMITTED/IN_REVIEW {computed_before.get(lane, 0)}")
        if row["before_min"] >= low:
            return fail(f"lane {lane} before {row['before_min']} not under low-water {low}: no refill")
        if row["before_min"] + total != row["after_min"]:
            return fail(f"lane {lane} before+assigned {row['before_min']+total} != after {row['after_min']}")
        if row["after_min"] > high:
            return fail(f"lane {lane} after {row['after_min']} past high-water {high}")
        if row["after_min"] < high:
            fit = fitting_unassigned(lane, row["after_min"])
            if fit:
                return fail(f"lane {lane} after {row['after_min']} below high-water {high} while fitting claimable {fit[0]} (est {fit[1]}) is unassigned")
    # every starving lane accounted, not only receiving lanes
    for lane, cap in lanes.items():
        if lane in per_lane: continue
        before = computed_before.get(lane, 0)
        if before < cap["low_water_min"]:
            fit = fitting_unassigned(lane, before)
            if fit:
                return fail(f"lane {lane} below low-water {cap['low_water_min']} (before {before}) with fitting claimable {fit[0]} (est {fit[1]}) unassigned: starving lane ignored")
    print(f"dispatch OK: {len(assigns)} assignments, lanes {sorted(per_lane)}")
    return 0

# ---------------------------------------------------------------- plan-hour
# OPS-PLAN-HOUR r6: total accounting. Every approved day-plan row is shape-
# checked (exact id key, known container, distinct depends_on, HH:MM start),
# and the instances-dir scan is total over every file whatever its extension
# or subdirectory: a file carrying an instance_id counts, and anything that
# is not a canonical top-level <instance_id>.md refuses as an anomaly.
# r7: exact key sets for the day plan, each row, the capacity file and each
# lane (unknown scalar/nested containers, hyphenated variant keys, extra
# result keys, a second contradictory verdict ref and a day date disagreeing
# with row hours refuse); the fall-back repeated hour carries its UTC-offset
# suffix (2026-11-01T01-04 / -05) in slice, row hour and note hour; blockers
# name every approved row for the hour that is not planned, including one
# excluded only by remaining lane capacity; the total scan loads queued
# front matter with the strict YAML loader (duplicate keys at any level).
_DAY_CONTAINERS = ("blocks", "instances", "rows", "plan")
_DAY_KNOWN_KEYS = set(_DAY_CONTAINERS) | {
    "approved", "hadi_verdict_ref", "hadi_ref", "day", "date",
    "catalog_sha", "watermarks"}
_ROW_EXACT_KEYS = {"id", "type", "type_id", "hour", "start", "end",
                   "depends_on", "depends_on_instances",
                   # OPS-PLAN-DAY block fields (producer shape)
                   "estimate_minutes", "owner", "role", "unit_order"}
_CAPACITY_KEYS = {"capacity_min", "review_reserve_min", "low_water_min"}

def _capacity_lanes(doc):
    """(lanes, error): exact key sets for the capacity file and each lane
    (r7: result FAILED at capacity/lane level, capitalised or hyphenated
    capacity keys and a capitalised duplicate lane all refuse)."""
    if not isinstance(doc, dict) or set(doc) != {"lanes"}:
        return {}, (f"capacity file keys {sorted(doc) if isinstance(doc, dict) else doc!r} "
                    "!= exact key set {lanes}")
    lanes = doc["lanes"]
    if not isinstance(lanes, dict) or not lanes:
        return {}, "capacity file has no lanes object"
    for lane, cap in lanes.items():
        if lane not in ROLES:
            return {}, (f"capacity lane {lane!r} is not an exact role lane "
                        f"{sorted(ROLES)} (capitalised duplicate lanes refuse)")
        if not isinstance(cap, dict) or not set(cap) <= _CAPACITY_KEYS or \
                not {"capacity_min", "review_reserve_min"} <= set(cap):
            return {}, (f"lane {lane} capacity keys "
                        f"{sorted(cap) if isinstance(cap, dict) else cap!r} "
                        "!= capacity_min/review_reserve_min[/low_water_min] "
                        "(exact keys only)")
        for k in sorted(set(cap)):
            # r8: capacity_min 60.5 / review_reserve_min 10.5 sealed a plan
            # sized in whole catalog minutes; both are integer minutes.
            if k in ("capacity_min", "review_reserve_min") and \
                    not (isinstance(cap[k], int) and
                         not isinstance(cap[k], bool)):
                return {}, (f"lane {lane} {k} {cap[k]!r} is not an integer "
                            "number of minutes (fractional capacity/reserve refuses)")
            if not is_num(cap[k]) or cap[k] < 0:
                return {}, f"lane {lane} {k} {cap[k]!r} missing or negative"
    return lanes, None
_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")

def _row_deps(row):
    return list(row.get("depends_on") or []) + \
        list(row.get("depends_on_instances") or [])

def _row_hour(day, row):
    """(hour_slice, error) for one day-plan row; malformed start/hour refuses
    instead of being truncated (start 09banana is not hour 09)."""
    rid = row.get("id")
    for label in ("start", "end"):
        val = row.get(label)
        if val is not None and not (isinstance(val, str) and
                re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", val)):
            return None, (f"day-plan row {rid!r} {label} {val!r} is not HH:MM "
                          "(malformed start/end refuses, never truncated)")
    if row.get("start") is not None and row.get("end") is not None and \
            row["end"] <= row["start"]:
        return None, (f"day-plan row {rid!r} end {row['end']!r} is not after "
                      f"start {row['start']!r} (end before start refuses)")
    derived = None
    if row.get("start") is not None:
        daystr = day.get("day") or day.get("date")
        if not isinstance(daystr, str) or \
                not re.fullmatch(r"\d{4}-\d{2}-\d{2}", daystr):
            return None, (f"day-plan row {rid!r} start needs a day/date "
                          f"YYYY-MM-DD, got {daystr!r}")
        try:
            dt.date.fromisoformat(daystr)
        except ValueError:
            return None, f"day-plan row {rid!r} day/date {daystr!r} is not a real date"
        derived = f"{daystr}T{row['start'][:2]}"
    hour = row.get("hour")
    if hour is not None:
        if not isinstance(hour, str) or not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T([01]\d|2[0-3])([+-]\d{2})?", hour):
            return None, (f"day-plan row {rid!r} hour {hour!r} is not "
                          "YYYY-MM-DDTHH[-offset] (malformed hour refuses)")
        try:
            dt.date.fromisoformat(hour[:10])
        except ValueError:
            return None, f"day-plan row {rid!r} hour {hour!r} is not a real date"
        if _hour_bounds(hour)[0] is None:
            return None, (f"day-plan row {rid!r} hour {hour!r} does not exist "
                          "in America/New_York, or is the fall-back repeated "
                          "hour without its UTC-offset suffix")
        daystr = day.get("day") or day.get("date")
        if isinstance(daystr, str) and hour[:10] != daystr:
            return None, (f"day-plan row {rid!r} hour {hour!r} disagrees with "
                          f"day plan date {daystr!r}")
        if derived and derived != hour[:13]:
            return None, (f"day-plan row {rid!r} hour {hour!r} disagrees with "
                          f"day+start {derived!r}")
        return hour, None
    if derived:
        if _hour_bounds(derived)[0] is None:
            return None, (f"day-plan row {rid!r} day+start {derived!r} is the "
                          "fall-back repeated hour or a DST gap; the row must "
                          "carry hour with its UTC-offset suffix")
        return derived, None
    return None, (f"day-plan row {rid!r} carries neither hour nor start "
                  "(unaccounted approved row refuses)")

def _day_rows(day):
    """({row_id: row}, error): every approved row accounted for in shape."""
    if not isinstance(day, dict):
        return {}, "day plan is not a JSON object"
    extra = sorted(set(day) - _DAY_KNOWN_KEYS)
    if extra:
        return {}, (f"day plan extra top-level keys {extra} (exact key set; "
                    "unknown containers in scalar or nested form and extra "
                    "result keys refuse, never silently skipped)")
    if "approved" in day and not isinstance(day["approved"], bool):
        return {}, f"day plan approved {day['approved']!r} is not a boolean"
    refs = [day[k] for k in ("hadi_verdict_ref", "hadi_ref") if k in day]
    if any(not isinstance(r, str) or not r for r in refs) or \
            len(set(refs)) > 1:
        return {}, (f"day plan verdict refs {refs!r} are not one exact ref "
                    "(a second contradictory verdict ref refuses)")
    dates = [day[k] for k in ("day", "date") if k in day]
    for dv in dates:
        if not isinstance(dv, str) or \
                not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dv):
            return {}, f"day plan day/date {dv!r} is not YYYY-MM-DD"
        try:
            dt.date.fromisoformat(dv)
        except ValueError:
            return {}, f"day plan day/date {dv!r} is not a real date"
    if len(set(dates)) > 1:
        return {}, f"day plan day/date {dates!r} disagree (one exact date)"
    if "catalog_sha" in day and not (isinstance(day["catalog_sha"], str)
                                     and day["catalog_sha"]):
        return {}, f"day plan catalog_sha {day['catalog_sha']!r} is not a string"
    if "watermarks" in day:
        wm = day["watermarks"]
        if not isinstance(wm, dict) or not wm or \
                not set(wm) <= ROLES or \
                any(not is_num(v) for v in wm.values()):
            return {}, (f"day plan watermarks {wm!r} is not a per-role "
                        "object of numbers (rows nested under watermarks "
                        "refuse, never silently skipped)")
    rows = {}
    for key in _DAY_CONTAINERS:
        val = day.get(key)
        if val is None:
            continue
        if not isinstance(val, list):
            return {}, f"day plan {key} is not a list of rows"
        for row in val:
            if not isinstance(row, dict):
                return {}, f"day plan {key} row is not an object: {row!r}"
            rextra = sorted(set(row) - _ROW_EXACT_KEYS)
            if rextra:
                return {}, (f"day-plan row in {key} has extra keys {rextra} "
                            "(exact key set; capitalised/hyphenated variant "
                            "keys, lane/estimate_min/result/banana refuse)")
            for fk, ok in (("type", lambda v: isinstance(v, str) and v),
                           ("type_id", lambda v: isinstance(v, str) and v),
                           ("owner", lambda v: isinstance(v, str) and v),
                           ("role", lambda v: v in ROLES),
                           ("estimate_minutes",
                            lambda v: is_num(v) and v > 0),
                           ("unit_order", is_num)):
                if fk in row and not ok(row[fk]):
                    return {}, (f"day-plan row in {key} {fk} {row[fk]!r} "
                                "is malformed")
            rid = row.get("id")
            if not isinstance(rid, str) or not _ID_RE.fullmatch(rid):
                return {}, (f"day-plan row in {key} has no exact string id "
                            f"(got {rid!r}); every approved row is accounted")
            if rid in rows:
                return {}, (f"duplicate day-plan row id {rid!r} (later row "
                            "must not shadow the approved row)")
            if row.get("type") and row.get("type_id") and \
                    row["type"] != row["type_id"]:
                return {}, (f"day-plan row {rid!r} type {row['type']!r} != "
                            f"type_id {row['type_id']!r}")
            for dk in ("depends_on", "depends_on_instances"):
                if dk in row:
                    deps = row[dk]
                    if not isinstance(deps, list) or any(
                            not isinstance(d, str) or not _ID_RE.fullmatch(d)
                            for d in deps):
                        return {}, (f"day-plan row {rid!r} {dk} is not a list "
                                    "of instance id strings")
            deps = _row_deps(row)
            if len(set(deps)) != len(deps):
                return {}, (f"day-plan row {rid!r} duplicate depends_on "
                            f"entries {deps} refuse")
            _, err = _row_hour(day, row)
            if err:
                return {}, err
            rows[rid] = row
    return rows, None

def _instances_total_scan(d):
    """(canonical {id: front_matter}, all_ids, anomalies) over EVERY file in
    the instances dir, any extension, any subdirectory (OPS-PLAN-HOUR r6:
    minted GHOST-9.MD, sub/GHOST-9.md and ghost-9.txt were invisible)."""
    inst, all_ids, anomalies, seen = {}, set(), [], {}
    if not d or not os.path.isdir(d):
        return {}, set(), [f"instances dir {d!r} missing or not a directory"]
    for root, dirs, files in os.walk(d):
        dirs.sort()
        for dn in dirs:
            anomalies.append(os.path.relpath(os.path.join(root, dn), d) +
                             "/ (subdirectory in instances dir hides instances)")
        for fname in sorted(files):
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, d)
            if os.path.islink(path):
                anomalies.append(f"{rel} (symlink in instances dir refuses)")
            try:
                text = open(path, errors="replace").read()
            except OSError as e:
                anomalies.append(f"{rel} (unreadable: {e})")
                continue
            region = text
            if os.path.dirname(rel) == "" and fname.endswith(".md"):
                m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
                if m:
                    region = m.group(1)
                    # r8: instance_id GHOST-9 (or the planned id itself)
                    # hidden in a second front-matter block after the
                    # first escaped the total scan, so an already-queued
                    # planned id sealed as new. A paired --- block in
                    # the body refuses, as does an unclosed --- carrying
                    # an instance_id line; ids found there still count.
                    body = text[m.end():]
                    body_lines = body.splitlines()
                    delims = [i for i, l in enumerate(body_lines)
                              if re.fullmatch(r"---[ \t]*", l)]
                    hidden = [g.group(1) for g in re.finditer(
                        r"(?m)^\s*\"?instance_id\"?\s*[:=]\s*\"?"
                        r"([A-Za-z0-9][A-Za-z0-9_-]*)\"?\s*,?\s*$", body)]
                    if len(delims) >= 2 or (delims and hidden):
                        anomalies.append(
                            f"{rel} carries a second front-matter block "
                            f"(instance_id {hidden or 'none'} hidden after "
                            "the first front matter; the total scan "
                            "refuses it)")
                        all_ids.update(hidden)
            found = [m.group(1) for m in re.finditer(
                r"(?m)^\s*\"?instance_id\"?\s*[:=]\s*\"?"
                r"([A-Za-z0-9][A-Za-z0-9_-]*)\"?\s*,?\s*$", region)]
            found += [m.group(1) for m in re.finditer(
                r'"instance_id"\s*:\s*"([^"]+)"', region)]
            distinct = sorted(set(found))
            for iid in distinct:
                all_ids.add(iid)
                if iid in seen and seen[iid] != rel:
                    anomalies.append(f"instance_id {iid} in both {seen[iid]} "
                                     f"and {rel} (duplicate refuses)")
                seen[iid] = rel
            canonical = (os.path.dirname(rel) == "" and fname.endswith(".md")
                         and len(distinct) == 1
                         and fname == distinct[0] + ".md")
            if not canonical:
                stem = os.path.splitext(fname)[0]
                if _ID_RE.fullmatch(stem):
                    all_ids.add(stem)
                anomalies.append(
                    f"{rel} is not a canonical <instance_id>.md instance "
                    f"file (carries instance_id {distinct or 'none'}); the "
                    "total scan counts it and refuses the anomaly")
                continue
            try:
                fm = strict_front_matter(path)  # r7: dup keys at any level
            except Exception as e:
                anomalies.append(f"{rel} front matter unreadable: {e}")
                continue
            if fm.get("instance_id") != distinct[0]:
                anomalies.append(f"{rel} front-matter instance_id "
                                 f"{fm.get('instance_id')!r} != {distinct[0]!r}")
                continue
            inst[distinct[0]] = fm
    return inst, all_ids, anomalies

def cmd_plan_hour(a):
    # Noema OPS-PLAN-HOUR r2: approved flag + verdict ref, row type/hour, duplicate
    # rows, already-queued ids, reserve/capacity sanity, catalog estimates, extra
    # keys, full-length sha pins (day plan and capacity file).
    # OPS-PLAN-HOUR r5: strict JSON (duplicate keys refuse, never last-value-wins)
    # in hour plan, day plan and capacity file; queue manifest sha-pinned at mint.
    try:
        hour = strict_json(read(a["record"]), "hour plan")
        lanes_doc = strict_json(read(a["lanes"]), "capacity file")
    except ValueError as e:
        return fail(str(e))
    lanes, cap_err = _capacity_lanes(lanes_doc)
    if cap_err: return fail(cap_err)
    if not isinstance(hour, dict):
        return fail("hour plan is not a JSON object")
    extra = sorted(set(hour) - {"hour", "day_plan_sha", "instances"})
    if extra:
        return fail(f"hour plan extra top-level keys {extra} (only hour, day_plan_sha, instances)")
    pins = [("day-plan-sha", a["day-plan"]), ("capacity-sha", a["lanes"])]
    if a.get("queue-manifest"):
        pins.append(("queue-manifest-sha", a["queue-manifest"]))
    for pin, path in pins:
        v = a.get(pin) or ""
        if not re.fullmatch(r"[0-9a-f]{64}", v):
            return fail(f"--{pin} {v!r} is not a full-length sha256 pin (prefix pins refused)")
        if sha_of(path) != v:
            return fail(f"{path} sha does not match pinned --{pin}")
    if hour.get("day_plan_sha") != a["day-plan-sha"]:
        return fail("hour day_plan_sha != pinned source sha")
    if str(hour.get("hour", "")) != a["hour"]:
        return fail(f"hour {hour.get('hour')!r} != pinned hour slice {a['hour']!r}")
    _hm = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2})([+-]\d{2})?", a["hour"] or "")
    try:
        _hd = dt.datetime.fromisoformat(f"{_hm.group(1)}T{_hm.group(2)}:00:00") if _hm else None
    except ValueError:
        _hd = None
    if _hd is None or not 0 <= int(_hm.group(2)) <= 23:
        return fail(f"hour slice {a['hour']!r} is not YYYY-MM-DDTHH[-offset] with a real date and hour 00-23")
    if _hour_bounds(a["hour"])[0] is None:
        return fail(f"hour slice {a['hour']!r} does not exist in America/New_York (DST gap), or is the fall-back repeated hour without its UTC-offset suffix")
    try:
        day = strict_json(read(a["day-plan"]), "day plan")
    except ValueError as e:
        return fail(str(e))
    if not isinstance(day, dict):
        return fail("day plan is not a JSON object")
    if day.get("approved") is not True:
        return fail(f"day plan approved={day.get('approved')!r} is not true (unapproved day plan refused)")
    verdict = day.get("hadi_verdict_ref") or day.get("hadi_ref")
    if not a.get("hadi-verdict-ref"):
        return fail("no --hadi-verdict-ref pinned (approval unproven)")
    if verdict != a["hadi-verdict-ref"]:
        return fail(f"day plan verdict ref {verdict!r} != pinned {a['hadi-verdict-ref']!r}")
    rows, row_err = _day_rows(day)  # r6: every approved row shape-accounted
    if row_err: return fail(row_err)
    if not rows: return fail("day plan has no id rows to be a subset of")
    catalog, groups = set(), {}
    for m in re.finditer(r"^\| \d+ \| ([A-Z0-9-]+) \| ([a-z]+) \|", read(a["catalog"]), re.M):
        catalog.add(m.group(1)); groups[m.group(1)] = m.group(2)
    if len(catalog) < 90: return fail("catalog (ASSIGNMENT.md) unreadable")
    def catalog_estimate(type_id):
        path = os.path.join(os.path.dirname(os.path.abspath(a["catalog"])), groups.get(type_id, ""), type_id + ".md")
        if not os.path.isfile(path): return None
        m = re.search(r"^estimated_minutes:\s*(\d+(?:\.\d+)?)", read(path), re.M)
        return float(m.group(1)) if m else None
    def catalog_lane(type_id):
        path = os.path.join(os.path.dirname(os.path.abspath(a["catalog"])), groups.get(type_id, ""), type_id + ".md")
        if not os.path.isfile(path): return None
        m = re.search(r"^default_lane:\s*(\S+)", read(path), re.M)
        return m.group(1) if m else None
    # capacity exact key sets already enforced by _capacity_lanes (r7)
    if not a.get("instances-dir"):
        return fail("no --instances-dir pinned (nothing-minted scan unproven)")
    if not a.get("queue-manifest"):
        return fail("no --queue-manifest pinned (nothing-minted unproven)")
    inst, queued_ids, anomalies = _instances_total_scan(a["instances-dir"])
    if anomalies:
        return fail(f"instances dir total scan anomalies {anomalies} "
                    "(any extension/subdirectory file carrying an "
                    "instance_id counts; non-canonical files refuse)")
    manifest_lines = [l.strip() for l in read(a["queue-manifest"]).splitlines()
                      if l.strip()]
    if len(set(manifest_lines)) != len(manifest_lines) or any(
            not _ID_RE.fullmatch(l) for l in manifest_lines):
        return fail("queue manifest lines are not distinct instance ids")
    before_ids = set(manifest_lines)
    planned = hour.get("instances")
    if not isinstance(planned, list):
        return fail("instances is not a list")
    rows_for_hour = [rid for rid, row in rows.items()
                     if _row_hour(day, row)[0] == a["hour"]]
    if not planned and not rows_for_hour:
        return fail("instances empty and no approved rows for the hour "
                    "(a blockers-only plan needs all-unplannable approved "
                    "rows for the hour, named in the note blockers)")
    ids, per_lane, used_rows = set(), {}, set()
    for p in planned:
        if not isinstance(p, dict):
            return fail(f"planned instance is not an object: {p!r}")
        pextra = sorted(set(p) - {"id", "type", "lane", "estimate_min", "depends_on", "day_plan_row"})
        if pextra:
            return fail(f"planned instance extra keys {pextra}")
        pid = p.get("id")
        if not isinstance(pid, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", pid):
            return fail(f"plan id {pid!r} is not a string instance id (no path separators)")
        if pid in ids: return fail(f"plan id duplicate: {pid!r}")
        ids.add(pid)
        if pid in queued_ids or pid in before_ids:
            return fail(f"planned id {pid} already exists in the queue (planning mints nothing, ids are new)")
        if p.get("type") not in catalog:
            return fail(f"{pid} type {p.get('type')!r} not in catalog")
        if p.get("lane") not in lanes:
            return fail(f"{pid} lane {p.get('lane')!r} has no pinned capacity")
        dlane = catalog_lane(p["type"])
        if not dlane:
            return fail(f"{pid} type {p['type']} default_lane unreadable from catalog type file")
        if p["lane"] != dlane:
            return fail(f"{pid} lane {p['lane']!r} != catalog type {p['type']} default_lane {dlane!r}")
        est = p.get("estimate_min")
        # r8: estimate_min 5.0 sealed; whole catalog minutes are integers.
        if not (isinstance(est, int) and not isinstance(est, bool)) or \
                not (0 < est <= 10):
            return fail(f"{pid} estimate {est!r} not an integer in (0,10] "
                        "(fractional estimate_min refuses)")
        cest = catalog_estimate(p["type"])
        if cest is None:
            return fail(f"{pid} type {p['type']} estimate unreadable from catalog type file")
        if est != cest:
            return fail(f"{pid} estimate {est} != catalog type {p['type']} estimated_minutes {cest:g}")
        if not isinstance(p.get("depends_on"), list) or \
                any(not isinstance(d, str) or not d for d in p["depends_on"]) or \
                len(set(p["depends_on"])) != len(p["depends_on"]):
            return fail(f"{pid} depends_on must be distinct non-empty strings")
        row_id = p.get("day_plan_row")
        if row_id in used_rows:
            return fail(f"day_plan_row {row_id!r} planned twice (one row, one instance)")
        used_rows.add(row_id)
        row = rows.get(row_id)
        if row is None:
            return fail(f"{pid} day_plan_row {row_id!r} not in approved day plan slice")
        rtype = row.get("type") or row.get("type_id")
        if not rtype:
            return fail(f"{pid} day plan row {row_id!r} carries no type")
        if rtype != p["type"]:
            return fail(f"{pid} type {p['type']} != day plan row type {rtype}")
        rhour = _row_hour(day, row)[0]
        if rhour != a["hour"]:
            return fail(f"{pid} day plan row {row_id!r} hour {rhour!r} != pinned hour slice {a['hour']!r}")
        missing_deps = [d for d in _row_deps(row) if d not in p["depends_on"]]
        if missing_deps:
            return fail(f"{pid} depends_on drops approved day-plan row dependencies {missing_deps}")
        per_lane[p["lane"]] = per_lane.get(p["lane"], 0) + est
    graph = {p["id"]: p["depends_on"] for p in planned}
    for pid, deps in graph.items():
        for d in deps:
            if d == pid: return fail(f"{pid} depends on itself")
            if d not in ids and (inst.get(d) or {}).get("lifecycle") != "DONE":
                return fail(f"{pid} dependency {d!r} neither planned nor a DONE instance")
    visiting, done = set(), set()
    def visit(n):
        if n in done: return True
        if n in visiting: return False
        visiting.add(n)
        ok = all(visit(d) for d in graph.get(n, []) if d in graph)
        visiting.discard(n); done.add(n); return ok
    if not all(visit(n) for n in graph):
        return fail("dependency cycle in hour plan")
    for lane, total in per_lane.items():
        cap = lanes[lane]; capacity, reserve = cap["capacity_min"], cap["review_reserve_min"]
        if total > capacity - reserve:
            return fail(f"lane {lane} total {total} > capacity {capacity} - review reserve {reserve}")
    position = {p["id"]: i for i, p in enumerate(planned)}
    for p in planned:
        for d in p["depends_on"]:
            if d in position and position[d] > position[p["id"]]:
                return fail(f"{p['id']} listed before its planned dependency {d} (dependencies first)")
    for row_id, row in rows.items():  # underfill: a fitting approved row left unplanned
        if row_id in used_rows: continue
        if _row_hour(day, row)[0] != a["hour"]: continue
        rtype = row.get("type") or row.get("type_id")
        if rtype not in catalog: continue
        rlane, rest = catalog_lane(rtype), catalog_estimate(rtype)
        if rlane not in lanes or not rest or rest > 10: continue
        if any(d not in ids and (inst.get(d) or {}).get("lifecycle") != "DONE"
               for d in _row_deps(row)):
            continue
        cap = lanes[rlane]
        if per_lane.get(rlane, 0) + rest <= cap["capacity_min"] - cap["review_reserve_min"]:
            return fail(f"underfill: approved row {row_id} ({rtype}, {rest:g} min, lane {rlane}) "
                        f"fits the remaining capacity but is not planned")
    minted = queued_ids - before_ids  # nothing minted by this job (total scan)
    if minted: return fail(f"hour plan minted instances {sorted(minted)}; planning mints nothing")
    print(f"plan-hour OK: {len(planned)} instances, lanes {per_lane}")
    return 0

# ---------------------------------------------------------------- comms
NOTE_RE = re.compile(r"^([a-z])-(0|[1-9]\d*)(?:-[\w-]+)?\.md$")
def note_ids(d):
    out = []
    for f in os.listdir(d):
        m = NOTE_RE.match(f)
        if m: out.append((m.group(1), int(m.group(2)), f"{m.group(1)}-{int(m.group(2))}"))
    return sorted(out)

def inbox_anomalies(d, prefix=None):
    # Noema OPS-COMMS r4/r5/r6: uppercase, hidden (.r-821.md), leading-zero
    # (r-0820.md), banana-suffix (r-820banana.md) note-like files, duplicate
    # numeric ids, subdirectories, other-prefix notes (x-999 in an r-* inbox)
    # and non-note claim files (banana.txt) were invisible/ignored; all
    # refuse. The other inbox holds only same-prefix notes, nothing else.
    bad, other, seen = [], [], {}
    for f in sorted(os.listdir(d)):
        full = os.path.join(d, f)
        if os.path.isdir(full):
            bad.append(f + "/ (subdirectory hides notes)"); continue
        m = NOTE_RE.match(f)
        if m and (prefix is None or m.group(1) == prefix):
            key = (m.group(1), int(m.group(2)))
            if key in seen: bad.append(f"{f} (duplicate numeric id of {seen[key]})")
            seen[key] = f
            continue
        bad.append(f)
    return bad, other

def citation_files(line, repo_root):
    """Existing FILES (never directories) cited as plans/... under repo_root."""
    out = []
    # r6: bare token only; a plans/... path inside a URL (preceded by / or a
    # word char) is not a citation. r8: the token exactly as written -- a
    # link/code-span wrapper, a :999 line suffix or a double slash refuses;
    # only a whitespace-delimited bare plans/... token counts.
    for path in re.findall(r"(?<!\S)plans/\S+", line or ""):
        path = path.rstrip(".,;")
        if not re.fullmatch(r"plans(?:/[\w.-]+)+", path):
            continue
        if any(seg in (".", "..") for seg in path.split("/")):
            continue
        norm = os.path.normpath(path)
        if norm.startswith("..") or not norm.startswith("plans" + os.sep):
            continue
        full = os.path.realpath(os.path.join(repo_root, norm))
        plans_root = os.path.realpath(os.path.join(repo_root, "plans"))
        if os.path.commonpath([full, plans_root]) != plans_root:
            continue
        if os.path.isfile(full):
            out.append(full)
    return out

def citation_resolves(line, repo_root, exclude_dir=None, exclude_files=()):
    # OPS-COMMS r5: a citation is evidence only as an existing file that is
    # neither a directory, nor the note being answered, nor (for channel
    # proof) inside either inbox; a bare commit sha proves nothing here.
    excl = {os.path.realpath(x) for x in exclude_files}
    # r8: aliasing refuses too -- a hardlink outside both inboxes to an
    # answered/answer/submit note is the same inode, not evidence.
    excl_inodes = set()
    for x in exclude_files:
        try:
            st = os.stat(x); excl_inodes.add((st.st_dev, st.st_ino))
        except OSError:
            pass
    for full in citation_files(line, repo_root):
        if full in excl: continue
        try:
            st = os.stat(full)
            if (st.st_dev, st.st_ino) in excl_inodes: continue
        except OSError:
            continue
        # OPS-COMMS r7/r8: a zero-byte, whitespace-only or zero-width-only
        # cited file is not evidence and not receiver-side channel proof.
        try:
            with open(full, "rb") as fh:
                if not _strip_format(fh.read().decode("utf-8", "ignore")).strip():
                    continue
        except OSError:
            continue
        if exclude_dir:
            dirs = exclude_dir if isinstance(exclude_dir, (list, tuple)) else [exclude_dir]
            if any(os.path.commonpath([full, os.path.realpath(x)]) == os.path.realpath(x)
                   for x in dirs):
                continue
        return True
    return False

def cmd_comms(a):
    own, other = os.path.realpath(a["own-inbox"]), os.path.realpath(a["other-inbox"])
    if own == other: return fail("own_inbox and other_inbox are the same directory")
    if os.path.dirname(os.path.realpath(a["record"])) != own:
        return fail("answer note is not in own_inbox (never write the other lead's create-only inbox)")
    if a.get("instance") and os.path.basename(a["record"]) != f"{a['instance']}-answer.md":
        return fail(f"answer filename {os.path.basename(a['record'])!r} is not "
                    f"{a['instance']}-answer.md (bound to the instance)")
    # OPS-COMMS r5: repo_root is the ancestor that actually contains both
    # inboxes under plans/hq; a fabricated root cannot mint evidence.
    repo_root = os.path.realpath(a.get("repo-root") or os.getcwd())
    hq = os.path.join(repo_root, "plans", "hq")
    if os.path.dirname(own) != hq or os.path.dirname(other) != hq:
        return fail(f"repo-root {repo_root} does not contain own/other inbox under "
                    "plans/hq (fabricated root refuses)")
    text = read(a["record"])
    if not _strip_format(text).strip(): return fail("answer is whitespace only")
    m = re.match(r"^([a-z])-(0|[1-9]\d*)$", a["last-answered"])
    if not m: return fail(f"last-answered {a['last-answered']!r} is not an inbox id")
    prefix, last = m.group(1), int(m.group(2))
    bad_files, other_files = inbox_anomalies(other, prefix)
    if bad_files:
        return fail(f"other_inbox holds anomalous note files {bad_files}; "
                    "rename or remove them, they are not silently ignored")
    ids = note_ids(other)
    prefixes = {p for p, n, i in ids}
    if prefixes and prefix not in prefixes:
        return fail(f"last-answered prefix {prefix!r} does not match other_inbox note prefixes {sorted(prefixes)}")
    # OPS-COMMS r4/r5: last-answered must exist in other_inbox, or be the
    # pinned genesis id bound BELOW the inbox it seeds (same prefix, numeric
    # id under the oldest note, or an empty inbox). genesis r-9999 skipping
    # unanswered r-820 refuses.
    genesis = a.get("genesis-id") or ""
    if genesis:
        gm = re.match(r"^([a-z])-(0|[1-9]\d*)$", genesis)
        oldest = min((n for p, n, i in ids if p == prefix), default=None)
        if not gm or gm.group(1) != prefix or (oldest is not None and int(gm.group(2)) >= oldest):
            return fail(f"genesis-id {genesis!r} is not bound below other_inbox "
                        f"(prefix {prefix!r}, oldest note {oldest}); it cannot seed a skip")
    if a["last-answered"] != genesis and a["last-answered"] not in {i for p, n, i in ids}:
        newest = max((n for p, n, i in ids if p == prefix), default=None)
        return fail(f"last-answered {a['last-answered']} does not exist in other_inbox "
                    f"(newest {prefix}-* is {newest}) and is not the pinned genesis id {genesis!r}")
    unanswered = [i for p, n, i in ids if p == prefix and n > last]
    rec = record_lines(text)
    proof_due = str(a.get("proof-due") or "").lower()
    if proof_due not in ("yes", "no"):
        return fail(f"proof-due {proof_due!r} is not yes|no (required; empty mint fill refuses)")
    # OPS-COMMS r5/r6: cadence parses positive, last-proof resolves, and
    # due-ness is COMPUTED here from cadence + last_proof + pinned now;
    # the pinned proof_due must equal the computed value (proof_due no with
    # a 2020 last_proof, cadence 0m, last_proof naming an answered note all
    # refused). last_proof is a timestamp, or a plans file / inbox note id
    # whose mtime is the proof time.
    cadence = str(a.get("proof-cadence") or "")
    # OPS-COMMS r7: cadence is a mint form only, at most daily; 36500d (or
    # any longer/arbitrary span) defeats computed due-ness and refuses.
    cadence_min = {"30m": 30, "1h": 60, "hourly": 60, "daily": 1440}.get(cadence)
    if cadence_min is None:
        return fail(f"proof-cadence {cadence!r} is not a mint form "
                    "(want 30m, 1h, hourly or daily; at most daily)")
    now = parse_time(a.get("now"))
    if now is None:
        return fail(f"now {a.get('now')!r} is not a pinned timestamp; due-ness is computed, not asserted")
    wall_now = dt.datetime.now(dt.timezone.utc)
    # r8: a pinned now in the future at check time refuses (50 min future
    # with a 40 min future last_proof sealed proof_due no before).
    if now > wall_now:
        return fail(f"now {a.get('now')!r} is in the future")
    # OPS-COMMS r7: the pinned now is itself bound; a now older than the
    # proof cadence (e.g. pinned in 2020, sealing proof_due no years
    # later) is stale mint data, not a due-ness computation.
    if now < wall_now - dt.timedelta(minutes=cadence_min):
        return fail(f"now {a.get('now')!r} is stale: older than the proof "
                    f"cadence {cadence} at check time; re-mint with a fresh now")
    lp = str(a.get("last-proof") or "")
    if not lp:
        return fail("last-proof not pinned to the checker")
    if lp in unanswered:
        return fail(f"last-proof {lp!r} names a note being answered, not a past channel proof")
    answered_files = [os.path.join(other, f) for f in os.listdir(other)
                      if (mm := NOTE_RE.match(f)) and f"{mm.group(1)}-{int(mm.group(2))}" in unanswered]
    submit_files = ([os.path.join(own, f"{a['instance']}-submit.md")] if a.get("instance")
                    else [os.path.join(own, f) for f in os.listdir(own)
                          if f.endswith("-submit.md")])
    inbox_files = [os.path.join(d, f) for d in (own, other)
                   for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))]
    lp_time = parse_time(lp)
    if lp_time is None:
        # r8: last_proof in path form binds exactly as the bare id: the
        # whole pin is one bare plans path, never an unanswered note, the
        # answer or the submit note (path or hardlink alias), and never a
        # zero-byte / zero-width-only file.
        lp_files = citation_files(lp, repo_root) if lp == lp.strip() and " " not in lp else []
        for d in (other, own):
            for f in os.listdir(d):
                mm = NOTE_RE.match(f)
                if mm and f"{mm.group(1)}-{int(mm.group(2))}" == lp:
                    lp_files.append(os.path.join(d, f))
        if not lp_files:
            return fail(f"last-proof {lp!r} does not resolve to an existing plans file, "
                        "an inbox note id, or a timestamp")
        lp_file = lp_files[0]
        banned = answered_files + submit_files + [a["record"]]
        banned_inodes = set()
        for x in banned:
            try:
                st = os.stat(x); banned_inodes.add((st.st_dev, st.st_ino))
            except OSError:
                pass
        try:
            st = os.stat(lp_file)
        except OSError:
            return fail(f"last-proof {lp!r} does not resolve to an existing file")
        if os.path.realpath(lp_file) in {os.path.realpath(x) for x in banned} or \
                (st.st_dev, st.st_ino) in banned_inodes:
            return fail(f"last-proof {lp!r} names a note being answered, the answer "
                        "or the submit note, not a past channel proof")
        try:
            with open(lp_file, "rb") as fh:
                if not _strip_format(fh.read().decode("utf-8", "ignore")).strip():
                    return fail(f"last-proof {lp!r} is a zero-byte or zero-width-only "
                                "file, not a past channel proof")
        except OSError:
            return fail(f"last-proof {lp!r} cannot be opened")
        lp_time = dt.datetime.fromtimestamp(os.path.getmtime(lp_file), dt.timezone.utc)
    if lp_time > now or lp_time > wall_now:
        return fail(f"last-proof {lp!r} is in the future / after the pinned now")
    computed_due = now >= lp_time + dt.timedelta(minutes=cadence_min)
    if computed_due != (proof_due == "yes"):
        return fail(f"proof-due {proof_due!r} != computed due={computed_due} from cadence "
                    f"{cadence} + last_proof {lp!r} at pinned now {a.get('now')!r}")
    if not unanswered and "channel-proof:" not in text:
        return fail("nothing unanswered and no channel-proof: line (a silent pass is not a job)")
    if proof_due == "yes" and "channel-proof:" not in text:
        return fail("channel proof due at the pinned cadence but no channel-proof: line, "
                    "even though unanswered notes exist")
    # r8: no answer/channel-proof line may carry an embedded bound key or
    # FAILED/negated result text (last_answered: r-819 result: FAILED
    # embedded beside the honest watermark sealed before).
    def _embedded_bad(frag):
        norm = _strip_format(frag).replace("\uff1a", ":").replace("\uff1d", "=")
        if re.search(r"(?i)(?<![\w-])(held_on|channel-proof|last_answered|result)\s*[:=]", norm):
            return True
        if re.search(r"(?i)\b(failed|failure|unfixed|unlanded|unresolved)\b", norm):
            return True
        if re.search(r"(?i)\b(not|never)\s+(fixed|landed|done|verified|answered|resolved|complete|completed)\b", norm):
            return True
        return False
    if "channel-proof:" in text:
        proofs = rec.get("channel-proof", [])
        if len(proofs) != 1:
            return fail(f"channel-proof present {len(proofs)} times, want exactly 1 "
                        "(duplicate contradictory proof lines refuse)")
        if _embedded_bad(proofs[0]):
            return fail("channel-proof line carries an embedded bound key or "
                        "FAILED/negated result text")
        if not citation_resolves(proofs[0], repo_root, exclude_dir=[own, other],
                                 exclude_files=inbox_files + [a["record"]]):
            return fail("channel-proof citation is not a receiver-side landing: it must cite "
                        "an existing file outside both inboxes, never an answered note")
    for i in unanswered:
        note_file = next(os.path.join(other, f) for f in os.listdir(other)
                         if (mm := NOTE_RE.match(f))
                         and f"{mm.group(1)}-{int(mm.group(2))}" == i)
        if not _strip_format(read(note_file)).strip():
            return fail(f"unanswered note {i} is empty; it is opened and read, never answered unread")
    held_ids = []
    for line in rec.get("held_on", []):
        hm = re.match(r"^([a-z]-\d+)(?![\w-])\s+(.*)$", line)
        if not hm or len(distinct_words(hm.group(2))) < 4:
            return fail("each held_on line must be 'held_on: <id> <exact Hadi question, 4+ words>'")
        if hm.group(1) not in unanswered:
            return fail(f"held_on names {hm.group(1)}, not an unanswered id {unanswered}")
        if hm.group(1) in held_ids:
            return fail(f"held_on names {hm.group(1)} twice")
        held_ids.append(hm.group(1))
    # Answer lines start with the id they answer; an invented id line refuses,
    # and exactly one answer line per id may stand (r5 duplicates refuse).
    # r6: exact line shape only -- every non-empty line is an answer line, a
    # held_on line, the one channel-proof line, or the watermark. Extra
    # contradictory prose and a capitalised Channel-proof second proof line
    # refuse; a held id carrying an answer line refuses.
    for line in text.splitlines():
        if not _strip_format(line).strip():
            continue
        lm = re.match(rf"^\s*({prefix}-\d+)(?![\w-])", line)
        if lm:
            if lm.group(1) not in unanswered:
                return fail(f"answer line names {lm.group(1)}, not an unanswered id {unanswered}")
            if lm.group(1) in held_ids:
                return fail(f"held id {lm.group(1)} also carries an answer line; "
                            "a held Hadi question is held or answered, never both")
            if _embedded_bad(line):
                return fail(f"answer line for {lm.group(1)} carries an embedded "
                            "bound key or FAILED/negated result text")
            continue
        if re.match(r"^\s*(held_on|channel-proof|last_answered):\s*\S", line):
            continue
        return fail(f"answer line is not an answer/held_on/channel-proof/last_answered "
                    f"line: {line.strip()!r} (extra prose refuses)")
    for i in unanswered:
        if i in held_ids:
            continue
        lines = [l for l in text.splitlines()
                 if re.match(rf"^\s*{re.escape(i)}(?![\w-])", l)]
        if not lines: return fail(f"unanswered {i} not answered by id (and not held on its own held_on line)")
        if len(lines) != 1:
            return fail(f"answer to {i} present {len(lines)} times, want exactly 1 "
                        "(duplicate contradictory answer lines refuse)")
        line = lines[0]
        if any(j != i and re.search(rf"(?<![\w-]){re.escape(j)}(?![\w-])", line) for j in unanswered):
            return fail(f"answer to {i} shares its line with another unanswered id; one id, one cited line")
        content = distinct_words(re.sub(r"(?<![\w/.:-])plans/[\w./-]+", " ", line)) - {i}
        if len(content) < 2:
            return fail(f"answer to {i} has no real content beyond the id and citation "
                        "(distinct words, banana banana banana refuses)")
        if not citation_resolves(line, repo_root, exclude_dir=[own, other],
                                 exclude_files=inbox_files + [a["record"]]):
            return fail(f"answer to {i} citation is not evidence: cite a bare plans/ path "
                        "to an existing file outside both inboxes, never a directory, "
                        "a URL, the note being answered, or the submit note")
    # r6: the watermark never advances past a held id, so the held question
    # is re-asked next pass; it stops at the newest answered id before the
    # first held id (the pinned last-answered when the first id is held).
    new_last = a["last-answered"]
    for i in unanswered:
        if i in held_ids:
            break
        new_last = i
    if rec.get("last_answered", []) != [new_last]:
        return fail(f"answer last_answered {rec.get('last_answered')} != new watermark {new_last!r} "
                    "(exactly one 'last_answered: <id>' line)")
    print(f"comms OK: answered {[i for i in unanswered if i not in held_ids]} held {held_ids} "
          f"last_answered={new_last} non_note_files={other_files}")
    return 0

# ---------------------------------------------------------------- condense
STD_GROUPS = {"transcript", "audio", "visual", "structure"}
def catalog_types(path):
    if not path: return set()
    return set(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z][A-Z0-9-]+)\s*\|", read(path), re.M))

def catalog_groups(path):
    if not path: return {}
    return {m.group(1): m.group(2) for m in re.finditer(
        r"^\|\s*\d+\s*\|\s*([A-Z][A-Z0-9-]+)\s*\|\s*([a-z][a-z0-9-]*)\s*\|",
        read(path), re.M)}

def cmd_condense(a):
    text = read(a["record"]); rec = record_lines(text)
    # r6: exact record key set; prose / unknown / capitalised keys refuse.
    for ln in text.splitlines():
        if ln.strip() and not re.match(
                r"^(watermark|minutes|lesson|ruling|type-fix|gate-build):\s*\S", ln):
            return fail(f"condense record line is not a watermark/minutes/lesson/ruling/"
                        f"type-fix/gate-build line: {ln.strip()!r} (prose/unknown keys refuse)")
    if rec.get("watermark", []) != [a["watermark"]]:
        return fail(f"record watermark {rec.get('watermark')} != pinned {a['watermark']!r}")
    try:
        inst = instances_strict(a["instances-dir"])
    except ValueError as e:
        return fail(str(e))
    wm = re.fullmatch(r"([\w-]+)@([0-9a-f]{64})", a["watermark"] or "")
    if not wm:
        return fail(f"watermark {a['watermark']!r} is not <prior-condense-instance>@<full sha256>")
    # objquest12 genesis bootstrap: the first OPS-CONDENSE can never name a
    # prior DONE condense (zero existed, Learning woke empty 9+ wakes), so
    # genesis@<sha256 of catalog bytes> is the one bootstrap watermark. It
    # refuses the moment any DONE/CONDENSED condense exists (no reuse, the
    # window must advance), and a format-only sha refuses like deadbeef did.
    genesis = wm.group(1) == "genesis"
    if genesis:
        if any(fm.get("type_id") == "OPS-CONDENSE" and fm.get("lifecycle") in ("DONE", "CONDENSED")
               for fm, _ in inst.values()):
            return fail("genesis watermark refused: a DONE/CONDENSED OPS-CONDENSE "
                        "exists, watermark must name it (bootstrap is one-shot)")
        if not a.get("catalog") or sha_of(a["catalog"]) != wm.group(2):
            return fail("genesis watermark sha does not bind to catalog bytes")
    prior_entry = None if genesis else inst.get(wm.group(1))
    if genesis:
        prior, prior_done = {}, dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
    else:
        if prior_entry is None:
            return fail(f"watermark {wm.group(1)} does not resolve in instances dir")
        prior, prior_path = prior_entry
        if prior.get("type_id") != "OPS-CONDENSE" or prior.get("lifecycle") not in ("DONE", "CONDENSED"):
            return fail(f"watermark {wm.group(1)} is not a DONE/CONDENSED OPS-CONDENSE instance")
        # OPS-CONDENSE r5: the watermark sha binds to the prior instance file
        # bytes (deadbeef format-only refused).
        if sha_of(prior_path) != wm.group(2):
            return fail(f"watermark sha {wm.group(2)} does not bind to {prior_path} bytes "
                        f"(sha256 {sha_of(prior_path)[:12]}...)")
        prior_done = parse_time(prior.get("done_at"))
        if prior_done is None:
            return fail(f"watermark instance {wm.group(1)} has no parseable done_at to date the window")
    # r6: pinned inputs never disable their join: empty catalog refuses.
    catalog = catalog_types(a.get("catalog"))
    if not catalog:
        return fail("catalog is empty/missing; the catalog join never skips")
    now_utc = dt.datetime.now(dt.timezone.utc)
    if prior_done > now_utc:
        return fail(f"watermark done_at {prior.get('done_at')!r} is in the future")
    done_ids = [x for x in a["done-ids"].split(",") if x]
    if not done_ids: return fail("no DONE instance ids pinned")
    if wm.group(1) in done_ids: return fail("watermark instance itself in done-ids")
    if len(set(done_ids)) != len(done_ids):
        return fail(f"duplicate done-ids {done_ids}: each DONE instance counted once")
    per_type = {}
    for iid in done_ids:
        entry = inst.get(iid)
        if entry is None: return fail(f"DONE instance {iid} not in instances dir")
        fm = entry[0]
        if fm.get("lifecycle") != "DONE":  # r5: DONE exactly; LANDED/CONDENSED refuse
            return fail(f"{iid} is {fm.get('lifecycle')}, not DONE exactly")
        if fm.get("type_id") not in catalog:
            return fail(f"{iid} type_id {fm.get('type_id')!r} is not in the catalog "
                        "(invented DONE type refuses)")
        done_at = parse_time(fm.get("done_at"))
        if done_at is None or done_at <= prior_done:
            return fail(f"{iid} done_at {fm.get('done_at')!r} is not after the watermark "
                        f"done_at {prior.get('done_at')!r}")
        if done_at > now_utc:
            return fail(f"{iid} done_at {fm.get('done_at')!r} is in the future")
        if not is_num(fm.get("own_minutes")) or not is_num(fm.get("estimated_minutes")):
            return fail(f"{iid} own/estimated minutes not numeric; cannot re-derive")
        if fm["own_minutes"] <= 0 or fm["estimated_minutes"] <= 0:
            return fail(f"{iid} non-positive minutes own={fm['own_minutes']} "
                        f"estimate={fm['estimated_minutes']} refuse, even inside a positive sum")
        t = per_type.setdefault(fm["type_id"], [0, 0, 0])
        t[0] += fm["own_minutes"]; t[1] += fm["estimated_minutes"]; t[2] += 1
    seen_types = set()
    for line in rec.get("minutes", []):
        m = re.match(r"^([A-Z0-9-]+) own=(\d+(?:\.\d+)?) estimate=(\d+(?:\.\d+)?) count=(\d+)$", line)
        if not m: return fail(f"minutes line malformed: {line!r} (want 'TYPE own=N estimate=N count=N')")
        t, own, est, cnt = m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4))
        if t in seen_types:
            return fail(f"duplicate minutes line for {t} (contradictory rows refuse)")
        if t not in per_type: return fail(f"minutes row for {t}: no such DONE type in window")
        if [own, est, cnt] != [float(per_type[t][0]), float(per_type[t][1]), per_type[t][2]]:
            return fail(f"minutes {t} own={own} estimate={est} count={cnt} != re-derived {per_type[t]}")
        seen_types.add(t)
    if seen_types != set(per_type):
        return fail(f"minutes rows {sorted(seen_types)} != DONE types {sorted(per_type)}")
    board = read(a["lessons-board"]); standards = read(a["standards"])
    # OPS-CONDENSE r5: standard ids only from the standards collection of a
    # strict-JSON file: known groups (transcript/audio/visual/structure) at
    # top level or under standards{}, each a list of {id,...} rows. Invented
    # top-level groups, flat numeric standards, markdown headings and
    # duplicate JSON keys all refuse.
    try:
        doc = strict_json(standards, "standards")
    except ValueError as e:
        return fail(str(e))
    std_ids, std_rows = set(), {}
    if isinstance(doc, dict) and "standards" in doc:
        extra = sorted(set(doc) - {"standards", "meta", "_about"})
        if extra:
            return fail(f"standards file extra top-level groups {extra} beside standards{{}} refuse")
        src = doc["standards"]
    else:
        src = doc if isinstance(doc, dict) else None
    if not isinstance(src, dict):
        return fail("standards file is not a JSON object of standard groups")
    for group, rows in src.items():
        if group in ("meta", "_about"): continue
        if group not in STD_GROUPS:
            return fail(f"standards group {group!r} is not one of {sorted(STD_GROUPS)} "
                        "(invented top-level group refuses)")
        if not isinstance(rows, list) or not rows or \
                not all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows):
            return fail(f"standards group {group!r} is not a list of {{id,...}} rows "
                        "(flat numeric standards refuse)")
        for r in rows:
            if r["id"] in std_rows:
                return fail(f"duplicate standard id {r['id']} (rows are unique)")
            std_rows[r["id"]] = r
    std_ids = set(std_rows)
    if not std_ids: return fail("standards collection holds no standard ids")
    # Pinned ruling source (r6): structured rows only, one per non-empty
    # line: 'ruling: <id> <text, 3+ distinct words>'. A common word in prose
    # is not a ruling id; an empty source refuses.
    ruling_rows = {}
    if not a.get("rulings"):
        return fail("rulings source not pinned; ruling provenance never skips")
    for ln in read(a["rulings"]).splitlines():
        if not ln.strip():
            continue
        rm = re.fullmatch(r"ruling:\s*([A-Za-z][\w.-]*)\s+(.+)", ln.strip())
        if not rm or len(distinct_words(rm.group(2))) < 3:
            return fail(f"rulings source line is not a structured ruling row "
                        f"'ruling: <id> <text>': {ln.strip()!r}")
        if rm.group(1) in ruling_rows:
            return fail(f"duplicate ruling row {rm.group(1)} in rulings source")
        ruling_rows[rm.group(1)] = rm.group(2).strip()
    if not ruling_rows:
        return fail("rulings source holds no ruling rows (empty source refuses)")
    ruling_ids = set(ruling_rows)
    # Board rows unique per lesson id (r6: duplicate rows last-wins refuse).
    # r7: leading-zero lesson ids (L-01 beside L-1), a row with two
    # Applied-by cells (banana then lead, last-wins), and heading/bold
    # duplicate lesson rows beside the honest table row all refuse.
    board_rows = {}
    for bl in board.splitlines():
        cells = [c.strip() for c in bl.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"L-\d+", cells[0]):
            if not re.fullmatch(r"L-[1-9]\d*", cells[0]):
                return fail(f"lessons board row {cells[0]} has a leading-zero "
                            "lesson id (duplicate-shaped ids refuse)")
            if cells[0] in board_rows:
                return fail(f"duplicate lessons board row {cells[0]} (rows are unique)")
            if sum(len(re.findall(r"[Aa]pplied[-_ ]by\s*:", c))
                   for c in cells[1:]) > 1:
                return fail(f"lessons board row {cells[0]} carries more than one "
                            "Applied-by cell (contradictory cells refuse)")
            board_rows[cells[0]] = cells
    for bl in board.splitlines():
        cells = [c.strip() for c in bl.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"L-\d+", cells[0]):
            continue  # the honest table row itself
        if bl.strip().startswith(("#", "**")) or "**L-" in bl:
            for lid in re.findall(r"(?<![\w-])L-\d+(?![\w-])", bl):
                if lid in board_rows:
                    return fail(f"lessons board heading/bold line duplicates "
                                f"lesson row {lid}: {bl.strip()!r} "
                                "(contradictory board content refuses)")
    seen_lessons = set()
    for line in rec.get("lesson", []):
        # r7: leading-zero ids (L-01) refuse; the id token is hyphen-safe,
        # so L-101-extra is not L-101.
        m = re.match(r"^(L-[1-9]\d*)(?![\w-])", line)
        if not m: return fail(f"lesson line needs an L-id (no leading zeros) "
                              f"and real content: {line!r}")
        lid = m.group(1)
        if lid in seen_lessons: return fail(f"duplicate lesson id {lid} in record")
        seen_lessons.add(lid)
        lesson_words = {w for w in distinct_words(line)
                        if len(w) >= 3 and w != lid.lower()
                        and w not in {i.lower() for i in done_ids}
                        and not w.startswith("ruling")}
        if len(lesson_words) < 4:
            return fail(f"lesson {lid} has no real distinct-word content: {line!r}")
        # Exact board table row: first cell is the lesson id (L-10 prose does
        # not satisfy L-1), a text cell carries the lesson text, and an
        # Applied-by cell names a role or catalog type (r6).
        applied, board_text = None, ""
        for c in board_rows.get(lid, [])[1:]:
            am = re.fullmatch(r"[Aa]pplied[-_ ]by:\s*([A-Za-z][\w-]*)", c)
            if am: applied = am.group(1)
            elif len(distinct_words(c)) >= 3: board_text = c
        if applied is None:
            return fail(f"lesson {lid} has no exact board table row with an Applied-by cell")
        if not board_text or len(distinct_words(board_text) & lesson_words) < 3:
            return fail(f"lesson {lid} board row does not carry the lesson text beside "
                        f"Applied-by (board text {board_text!r})")
        if applied not in ROLES and applied not in catalog:
            return fail(f"lesson {lid} Applied-by {applied!r} is neither a role nor a catalog type")
        # r7: hyphen-safe citation: citing D-1-extra does not cite DONE D-1.
        cites_done = any(token_in(line, i) for i in done_ids)
        rm = re.search(r"\bruling[:=]\s*([A-Za-z][\w.-]*)", line)
        cites_ruling = bool(rm) and rm.group(1) in ruling_ids and \
            any(rl.startswith(rm.group(1) + " ") for rl in rec.get("ruling", []))
        if not (cites_done or cites_ruling):
            return fail(f"lesson {lid} cites no DONE instance from the window and no ruling "
                        f"resolving in the pinned ruling source: {line!r}")
    seen_rulings = set()
    for line in rec.get("ruling", []):
        # r7: exact grammar, no extra words: '<id> carried-by: <std>' xor
        # '<id> owed'. A second carried-by, not-owed and owed-banana refuse.
        gm = re.fullmatch(r"([A-Za-z][\w.-]*) (?:carried-by: ([A-Za-z][\w.-]*)|(owed))",
                          line)
        if not gm:
            return fail(f"ruling line is not '<id> carried-by: <standard>' xor "
                        f"'<id> owed' exactly: {line!r}")
        rid, carried, owed = gm.group(1), gm.group(2), gm.group(3)
        if rid in seen_rulings:
            return fail(f"duplicate ruling line for {rid} (contradictory rows refuse)")
        seen_rulings.add(rid)
        if rid not in ruling_rows:
            return fail(f"ruling {rid} is not a structured ruling row in the pinned ruling source")
        if carried:
            if carried not in std_ids:
                return fail(f"ruling carried-by {carried} is not a standard id parsed from the "
                            f"standards collection {sorted(std_ids)} (substring is not equality)")
            row_text = " ".join(str(v) for k, v in std_rows[carried].items() if k != "id")
            # r7: the ruling id or ruling text must stand in the standard row
            # as a word-boundary word sequence (text embedded inside longer
            # words xchecker...inputsx does not carry it), and the row must
            # not negate the ruling (never apply R-1 rejected refuses).
            toks = lambda t: re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", t.lower())
            row_toks = toks(row_text)
            hits = []
            for seq in (toks(rid), toks(ruling_rows[rid])):
                if seq:
                    hits += [(i, len(seq)) for i in range(len(row_toks) - len(seq) + 1)
                             if row_toks[i:i + len(seq)] == seq]
            if not hits:
                return fail(f"ruling {rid} carried-by {carried} but that standard row text "
                            f"{row_text!r} carries neither the ruling id nor its text "
                            "as a word-boundary word sequence")
            neg = {"never", "not", "no", "reject", "rejected", "rejects",
                   "refuse", "refused", "refuses", "against", "ignore",
                   "ignored", "ban", "banned", "forbidden", "prohibited"}
            for i, n in hits:
                window = row_toks[max(0, i - 5):i] + row_toks[i + n:i + n + 5]
                if neg & set(window):
                    return fail(f"ruling {rid} carried-by {carried} but that standard "
                                f"row text {row_text!r} negates the ruling")
    # Minted fix/gate instances: catalog type, freshly minted pre-work
    # lifecycle, not a done-id, owner bound to the instance, file inside
    # this instance's target_files (r5).
    if not a.get("instance-file"):
        return fail("instance-file not pinned; target_files/board/standards join never skips")
    try:
        self_fm = strict_front_matter(a["instance-file"])
    except ValueError as e:
        return fail(str(e))
    # r7: the instance file is bound to the condense instance (and to the
    # submit instance when --instance is pinned): instance-file OC-999
    # beside a submit note for OC-1 refuses, as does a filename that is
    # not <instance_id>.md.
    self_id = self_fm.get("instance_id")
    if not self_id:
        return fail("instance-file has no instance_id")
    if a.get("instance") and str(self_id) != str(a["instance"]):
        return fail(f"instance-file instance_id {self_id!r} != condense "
                    f"instance {a['instance']!r} (unbound instance file refuses)")
    if os.path.basename(a["instance-file"]) != f"{self_id}.md":
        return fail(f"instance-file {os.path.basename(a['instance-file'])!r} is not "
                    f"{self_id}.md (filename bound to the instance id)")
    target_files = self_fm.get("target_files") or []
    conditional = self_fm.get("conditional_targets") or []
    def in_targets(path):
        # r7: exact path equality only; a bare lessons.md / standards.json
        # target entry no longer suffix-matches the real board/standards.
        norm = lambda p: os.path.normpath(str(p))
        return any(norm(t) == norm(path) for t in target_files)
    for label, path in (("lessons board", a["lessons-board"]), ("standards", a["standards"])):
        if not in_targets(path):
            return fail(f"{label} {path} is absent from target_files {target_files}")
    groups = catalog_groups(a.get("catalog"))
    catalog_dir = os.path.dirname(os.path.abspath(a["catalog"]))
    seen_fix_instances = set()
    for kind in ("type-fix", "gate-build"):
        for line in rec.get(kind, []):
            m = re.match(r"^([A-Z0-9-]+) instance=([\w-]+) owner=(\w+)$", line)
            if not m: return fail(f"{kind} line malformed: {line!r} (want 'TYPE instance=ID owner=ROLE')")
            typ, iid, owner = m.groups()
            if kind == "gate-build" and typ != "REV-GATE-BUILD":
                return fail("gate-build must mint REV-GATE-BUILD")
            if typ not in catalog:
                return fail(f"{kind} type {typ} is not in the catalog (invented type refuses)")
            if owner not in ROLES: return fail(f"{kind} owner {owner!r} not a role {sorted(ROLES)}")
            if iid in seen_fix_instances:
                return fail(f"{kind} instance {iid} reused: each fix/gate-build line needs a distinct minted instance")
            seen_fix_instances.add(iid)
            if iid in done_ids or iid == wm.group(1):
                return fail(f"{kind} instance {iid} is a done/watermark id, not freshly minted")
            entry = inst.get(iid)
            if entry is None or entry[0].get("type_id") != typ:
                return fail(f"{kind} instance {iid} not minted as {typ} in instances dir")
            # r7: the fix instance file basename is its instance id (ZZZ.md
            # carrying FIX-1 refuses).
            if os.path.basename(entry[1]) != f"{iid}.md":
                return fail(f"{kind} instance file {os.path.basename(entry[1])!r} "
                            f"is not {iid}.md (filename bound to the instance id)")
            fm = entry[0]
            if fm.get("lifecycle") not in ("PLANNED", "PENDING", "CLAIMABLE"):
                return fail(f"{kind} instance {iid} lifecycle {fm.get('lifecycle')!r} is not "
                            "freshly minted pre-work (PLANNED/PENDING/CLAIMABLE)")
            if owner not in (fm.get("owner"), fm.get("default_lane")):
                return fail(f"{kind} owner {owner!r} is not bound to instance {iid} "
                            f"(owner={fm.get('owner')!r} default_lane={fm.get('default_lane')!r})")
            # Freshness for this condense (r6): parent link, current catalog
            # type_version, non-empty objective/source/target_files, unclaimed.
            if fm.get("parent_instance") != self_fm.get("instance_id"):
                return fail(f"{kind} instance {iid} parent_instance "
                            f"{fm.get('parent_instance')!r} != condense instance "
                            f"{self_fm.get('instance_id')!r} (old reused instance refuses)")
            type_path = os.path.join(catalog_dir, groups.get(typ, ""), typ + ".md")
            vm = re.search(r"^version:\s*(\d+)", read(type_path), re.M) \
                if os.path.isfile(type_path) else None
            if vm is None:
                return fail(f"{kind} type {typ} file {type_path} missing/versionless in catalog")
            if str(fm.get("type_version")) != vm.group(1):
                return fail(f"{kind} instance {iid} type_version {fm.get('type_version')!r} "
                            f"!= current {typ} version {vm.group(1)} (stale fix refuses)")
            if len(distinct_words(str(fm.get("objective") or ""))) < 3 or \
                    not fm.get("source") or not fm.get("target_files"):
                return fail(f"{kind} instance {iid} objective/source/target_files empty "
                            "(empty minted fix refuses)")
            # r7: source and target_files resolve to plans paths, never
            # banana values; claimed_at/maker_run empty like claimed_by.
            def _plans_path(v):
                return isinstance(v, str) and \
                    re.fullmatch(r"plans/[\w./-]+(?:@[0-9a-f]{7,64})?", v.strip()) \
                    and ".." not in v.split("/") and not v.strip().endswith("/")
            for field in ("source", "target_files"):
                vals = fm.get(field)
                if not isinstance(vals, list) or not vals or \
                        not all(_plans_path(v) for v in vals):
                    return fail(f"{kind} instance {iid} {field} {vals!r} does not "
                                "resolve to plans paths (banana source/target refuses)")
            if fm.get("claimed_by") or fm.get("claimed_at") or \
                    fm.get("maker_run") or fm.get("done_at"):
                return fail(f"{kind} instance {iid} already claimed/done "
                            "(claimed_by/claimed_at/maker_run/done_at must be "
                            "empty), not freshly minted")
            want = f"plans/job_instances/{iid}.md"
            import fnmatch as _fn
            if not in_targets(want) and entry[1] not in target_files and \
                    not any(_fn.fnmatch(want, str(p)) for p in conditional) and \
                    not token_in(str(self_fm.get("objective") or ""), iid):
                return fail(f"{kind} instance file {want} is outside target_files and "
                            f"conditional_targets {conditional} (declare conditional_targets "
                            "at mint or pre-name the fix id in the objective)")
    if not (rec.get("lesson") or rec.get("type-fix") or rec.get("gate-build")):
        return fail("condense record needs at least one lesson or type-fix/gate-build line (owed-only refuses)")
    print(f"condense OK: types {sorted(per_type)}")
    return 0

# ---------------------------------------------------------------- note
def cmd_note(a):
    _nn = a.get("note-name") or ""
    _contract = (_nn.endswith("-submit.md") and os.path.basename(a.get("record") or "") == "submit.md"
                 and os.path.basename(os.path.dirname(os.path.abspath(a["record"]))) == _nn[:-len("-submit.md")] + ".files")
    if a.get("note-name") and os.path.basename(a["record"]) != a["note-name"] and not _contract:   # MINTGATE contract form <id>.files/submit.md
        return fail(f"note filename {os.path.basename(a['record'])!r} is not "
                    f"{a['note-name']!r} (bound to the instance)")
    if a.get("in-dir") and os.path.dirname(os.path.realpath(a["record"])) != os.path.realpath(a["in-dir"]):
        return fail(f"note is not in {a['in-dir']} (location is checked, other_inbox refuses)")
    text = read(a["record"])
    if not text.strip(): return fail("note is whitespace only")
    if not re.search(rf"\b{re.escape(a['instance'])}\b", text):
        return fail(f"note does not name instance {a['instance']}")
    for tok in [t for t in (a.get("contains") or "").split(",") if t]:
        if "=" in tok:
            # key-line token (Noema OPS-PLAN-HOUR r2): `key=value` must be its own
            # line with exactly that value; `key=` needs a non-empty value on its
            # own line. A substring inside prose no longer seals lane totals.
            key, _, want = tok.partition("=")
            vals = [m.group(1).strip() for m in
                    (re.match(rf"^\s*{re.escape(key)}\s*[:=]\s*(.*?)\s*$", ln) for ln in text.splitlines()) if m]
            if len(vals) > 1:
                return fail(f"note key {key} present {len(vals)} times, want exactly 1 "
                            "(duplicate contradictory key lines refuse)")
            if want:
                if want not in vals:
                    return fail(f"note missing key line {key}={want} (exact value, own line)")
            elif not any(vals):
                return fail(f"note missing key line {key}=<non-empty value>")
            continue
        # word boundaries at word-char edges: r-100 must not match inside r-1000.
        pat = (r"(?<![\w-])" if re.match(r"[\w-]", tok) else "") + re.escape(tok) + \
              (r"(?![\w-])" if re.search(r"[\w-]$", tok) else "")
        if not re.search(pat, text): return fail(f"note missing required token {tok!r} (word-boundary match)")
    if a.get("repair-record"):  # Noema r3: note with only ids sealed a repair it did not describe
        rec = record_lines(read(a["repair-record"]))
        for k in ("cause", "state-after"):
            if len(rec.get(k, [])) != 1:
                return fail(f"repair record needs exactly one '{k}:' line for the note check")
            # OPS-QUEUE-REPAIR r5: "not the cause" and UNCLAIMABLE passed as
            # bare substrings. The note carries its own labelled lines.
            vals = [m.group(1).strip() for m in
                    (re.match(rf"^{re.escape(k)}\s*[:=]\s*(.*?)\s*$", ln) for ln in text.splitlines()) if m]
            if vals != [rec[k][0]]:
                return fail(f"note needs exactly one labelled line '{k}: {rec[k][0]}' (got {vals}); "
                            "substring presence does not assert the repair")
        # r6: prose asserting a different state-after beside the honest
        # labelled line refuses; other prose is reviewer-read (type states it).
        # r7: capitalised/indented key lines (State-After: DONE,
        # Cause: banana...), lowercase prose (state-after is done), a
        # cause contradiction (the cause is false) and a FAILED result
        # all refuse.
        want_state = (rec.get("state-after") or [None])[0]
        # r8: normalise every line before bound-key matching (BOM/zero-width
        # stripped, fullwidth colon folded, markdown link/table/checkbox/
        # code-span/flow-mapping/quoted keys unwrapped, underscore/hyphen
        # variants state_after/instance_id/evidence_kind/held-on treated as
        # the bound keys they name, with or without a colon); labelled
        # failure assertions refuse in negated/synonymous forms too
        # (result DONE? no, completed unsuccessfully, unsuccessful, and
        # outcome/status/repair FAILED).
        _fail_val = (r"\b(failed|failure|unsuccessful\w*|not[- ]done|"
                     r"did not happen|done\s*\?\s*no)\b")
        norm_text = "\n".join(_normalize_bound_line(ln)
                               for ln in text.splitlines())
        for ln in text.splitlines():
            stripped = _normalize_bound_line(ln)
            km = re.match(r"(instance(?:[-_ ]id)?|evidence[-_ ](?:kind|at|ref)|"
                          r"cause|change|state[-_ ]after|held[-_ ]on|"
                          r"stuck[-_ ]step|queue[-_ ]log|approved|result|"
                          r"outcome|status|repair)\b\s*[:=]\s*(.*)$",
                          stripped, re.I) or re.match(
                          r"(state[-_ ]after|instance[-_ ]id|"
                          r"evidence[-_ ](?:kind|at|ref)|held[-_ ]on|"
                          r"stuck[-_ ]step|queue[-_ ]log)\s+(?:is\s+)?(.*)$",
                          stripped, re.I)
            if km:
                key = re.sub(r"[-_ ]", "-", km.group(1).lower())
                exact = re.fullmatch(rf"{re.escape(key)}: .*", ln) and \
                    key in ("cause", "state-after")
                if key in ("result", "outcome", "status", "repair") and \
                        re.search(_fail_val, km.group(2), re.I):
                    return fail(f"note carries a FAILED result: {ln.strip()!r} "
                                "(a failed repair does not seal)")
                if not exact and key not in ("result", "outcome", "status",
                                             "repair"):
                    return fail(f"note line repeats/contradicts bound key "
                                f"{key}: {ln.strip()!r} (capitalised/indented/"
                                "disguised/extra key lines refuse; only the "
                                "exact cause:/state-after: labelled lines stand)")
            if re.search(r"\b(result|outcome|status|repair)\b[^\n]*" +
                         _fail_val, stripped, re.I):
                return fail(f"note carries a FAILED result: {ln.strip()!r}")
        for m in re.finditer(r"state[-_ ]after\s*(?::|=|is)?\s*([A-Za-z][A-Za-z_]*)",
                             norm_text, re.I):
            if want_state and m.group(1).upper() != want_state:
                return fail(f"note prose asserts state-after {m.group(1)} contradicting "
                            f"the record state-after {want_state}")
        for m in re.finditer(r"\bcause\s+(?:is|was)\s+([^\n.]+)", norm_text, re.I):
            if m.group(1).strip().lower() != rec["cause"][0].strip().lower():
                return fail(f"note prose asserts cause {m.group(1).strip()!r} "
                            f"contradicting the record cause {rec['cause'][0]!r}")
    if a.get("hour-plan"):
        # OPS-PLAN-HOUR r6 note gate (in plan-hour's own script, ops_checks):
        # the submit note is exactly five key lines, each once, exact
        # lowercase key=value, nothing else -- capitalised duplicate keys
        # (Hour=, Day_plan_sha=, Blockers=, Lane_totals=), a result: FAILED
        # line, gibberish prose and the instance named only in negated prose
        # all refuse; the instance stands on its own exact instance= line.
        # blockers names exactly the unplannable approved rows for the hour;
        # an empty instances list seals only as blockers-only (no approved
        # row for the hour plannable, blockers name every such row).
        try:
            plan = strict_json(read(a["hour-plan"]), "hour plan")
        except ValueError as e:
            return fail(str(e))
        if not isinstance(plan, dict) or not isinstance(plan.get("instances"), list):
            return fail("hour plan instances is not a list")
        key_vals = {}
        for ln in text.splitlines():
            if not ln.strip():
                continue
            km = re.fullmatch(
                r"(instance|hour|day_plan_sha|lane_totals|blockers)=(\S+)", ln)
            if not km:
                return fail(f"note line is not one of the exact key lines "
                            f"instance/hour/day_plan_sha/lane_totals/blockers: "
                            f"{ln!r} (capitalised duplicates, result lines "
                            "and gibberish refuse)")
            if km.group(1) in key_vals:
                return fail(f"note key {km.group(1)} present more than once, "
                            "want exactly 1")
            key_vals[km.group(1)] = km.group(2)
        if sorted(key_vals) != ["blockers", "day_plan_sha", "hour",
                                "instance", "lane_totals"]:
            return fail(f"note keys {sorted(key_vals)} != exact key set "
                        "instance,hour,day_plan_sha,lane_totals,blockers")
        if key_vals["instance"] != a["instance"]:
            return fail(f"note instance={key_vals['instance']} != "
                        f"{a['instance']} (instance on its own exact key line)")
        if key_vals["hour"] != str(plan.get("hour")):
            return fail(f"note hour {key_vals['hour']} != hour plan hour "
                        f"{plan.get('hour')!r}")
        if key_vals["day_plan_sha"] != str(plan.get("day_plan_sha")):
            return fail("note day_plan_sha != hour plan day_plan_sha")
        totals = {}
        for p in plan["instances"]:
            # r8: estimate_min 5.0 sealed here too; integer minutes only.
            if not isinstance(p, dict) or not isinstance(p.get("lane"), str) \
                    or not (isinstance(p.get("estimate_min"), int)
                            and not isinstance(p.get("estimate_min"), bool)):
                return fail(f"hour plan instance is malformed "
                            f"(estimate_min must be an integer): {p!r}")
            totals[p["lane"]] = totals.get(p["lane"], 0) + p["estimate_min"]
        if key_vals["lane_totals"] == "none":
            got = {}
        else:
            got = {}
            for part in key_vals["lane_totals"].split(","):
                m = re.fullmatch(r"([A-Za-z0-9_-]+):(\d+(?:\.\d+)?)", part)
                if not m:
                    return fail(f"note lane_totals {key_vals['lane_totals']!r} "
                                "is not lane:minutes,... (or none when empty)")
                if m.group(1) in got:
                    return fail(f"note lane_totals duplicate lane {m.group(1)!r}")
                got[m.group(1)] = float(m.group(2))
        want = {k: float(v) for k, v in totals.items()}
        if got != want:
            return fail(f"note lane_totals {got} != hour plan lane totals {want}")
        blockers_raw = key_vals["blockers"]
        if blockers_raw == "none":
            named_blockers = []
        else:
            named_blockers = blockers_raw.split(",")
            if any(not _ID_RE.fullmatch(b) for b in named_blockers) or \
                    len(set(named_blockers)) != len(named_blockers):
                return fail(f"note blockers {blockers_raw!r} is not none or "
                            "distinct row ids")
        for need in ("day-plan", "catalog", "lanes", "instances-dir"):
            if not a.get(need):
                return fail(f"note hour-plan check needs --{need} to account "
                            "for unplanned rows")
        try:
            day = strict_json(read(a["day-plan"]), "day plan")
            lanes_doc = strict_json(read(a["lanes"]), "capacity file")
        except ValueError as e:
            return fail(str(e))
        rows, row_err = _day_rows(day)  # r6/r7: exact day/row key sets refuse
        if row_err:
            return fail(row_err)
        lanes, cap_err = _capacity_lanes(lanes_doc)
        if cap_err:
            return fail(cap_err)
        catalog, groups = set(), {}
        for m in re.finditer(r"^\| \d+ \| ([A-Z0-9-]+) \| ([a-z]+) \|",
                             read(a["catalog"]), re.M):
            catalog.add(m.group(1)); groups[m.group(1)] = m.group(2)
        def cat_field(type_id, field):
            path = os.path.join(os.path.dirname(os.path.abspath(a["catalog"])),
                                groups.get(type_id, ""), str(type_id) + ".md")
            if not os.path.isfile(path): return None
            m = re.search(rf"^{field}:\s*(\S+)", read(path), re.M)
            return m.group(1) if m else None
        planned_rows = {p.get("day_plan_row") for p in plan["instances"]
                        if isinstance(p, dict)}
        planned_ids = {p.get("id") for p in plan["instances"]
                       if isinstance(p, dict)}
        inst, _queued, anomalies = _instances_total_scan(a["instances-dir"])
        if anomalies:
            return fail(f"instances dir total scan anomalies {anomalies}")
        rows_for_hour, must_name, plannable = [], [], []
        for rid, row in rows.items():
            if _row_hour(day, row)[0] != str(plan.get("hour")):
                continue
            rows_for_hour.append(rid)
            if rid in planned_rows:
                continue
            rtype = row.get("type") or row.get("type_id")
            est_raw = cat_field(rtype, "estimated_minutes") \
                if rtype in catalog else None
            try: est = float(est_raw) if est_raw is not None else None
            except ValueError: est = None
            rlane = cat_field(rtype, "default_lane") if rtype in catalog else None
            deps_unmet = any(d not in planned_ids and
                             (inst.get(d) or {}).get("lifecycle") != "DONE"
                             for d in _row_deps(row))
            cap = lanes.get(rlane) if isinstance(lanes, dict) else None
            # r7: remaining capacity after the planned instances, so a row
            # excluded only by what is left is named, never dropped.
            over_capacity = cap is None or (est is not None and
                totals.get(rlane, 0) + est >
                cap["capacity_min"] - cap["review_reserve_min"])
            must_name.append(rid)  # every unplanned row is named
            if not (rtype not in catalog or est is None or est > 10 or
                    rlane not in lanes or deps_unmet or over_capacity):
                plannable.append(rid)
        if sorted(named_blockers) != sorted(must_name):
            return fail(f"note blockers {named_blockers} != approved rows "
                        f"not planned {must_name} for the hour (every "
                        "approved row planned or named, including one "
                        "excluded only by remaining lane capacity)")
        if not plan["instances"]:
            if not rows_for_hour:
                return fail("hour plan instances empty and no approved rows "
                            "for the hour (blockers-only needs "
                            "all-unplannable approved rows)")
            if plannable:
                return fail(f"hour plan instances empty but approved rows "
                            f"{plannable} are plannable (empty seals only "
                            "when no approved row for the hour is plannable)")
            if sorted(named_blockers) != sorted(rows_for_hour):
                return fail(f"blockers-only note blockers {named_blockers} "
                            f"do not name every approved row for the hour "
                            f"{rows_for_hour}")
    if a.get("dispatch-record"):
        # OPS-DISPATCH r4: exact instance key line, duplicate key lines refuse,
        # lane_totals bound to dispatch record per-lane after_min
        inst_vals = [m.group(1).strip() for m in
                     (re.match(r"^\s*instance\s*[:=]\s*(.*?)\s*$", ln) for ln in text.splitlines()) if m]
        if inst_vals != [a["instance"]]:
            return fail(f"note needs exactly one exact instance={a['instance']} key line, has {inst_vals} (prose mention refuses)")
        for tok in [t for t in (a.get("contains") or "").split(",") if "=" in t]:
            key = tok.partition("=")[0]
            vals = [ln for ln in text.splitlines() if re.match(rf"^\s*{re.escape(key)}\s*[:=]", ln)]
            if len(vals) != 1:
                return fail(f"note key {key} present {len(vals)} times, want exactly 1 (duplicate contradictory lines refuse)")
        try:
            drec = strict_json(read(a["dispatch-record"]), "dispatch record")
        except ValueError as e:
            return fail(str(e))
        want = {k: float(v["after_min"]) for k, v in (drec.get("lanes") or {}).items()}
        vals = [m.group(1).strip() for m in
                (re.match(r"^\s*lane_totals\s*[:=]\s*(.*?)\s*$", ln) for ln in text.splitlines()) if m]
        got = {}
        for part in (vals[0].split(",") if vals else []):
            m = re.fullmatch(r"([A-Za-z0-9_-]+):(\d+(?:\.\d+)?)", part.strip())
            if not m: return fail(f"note lane_totals {vals} is not lane:minutes,...")
            if m.group(1) in got: return fail("note lane_totals duplicate lane")
            got[m.group(1)] = float(m.group(2))
        if got != want:
            return fail(f"note lane_totals {got} != dispatch record after_min {want}")
        # OPS-DISPATCH r6: exact key set in equals form only; blockers bound
        # to the dispatch outcome (unassigned plan instances + starving lanes)
        kv = {}
        for ln in text.splitlines():
            if not ln.strip():
                continue
            m = re.fullmatch(r"(instance|plan_sha|lane_totals|blockers)=(\S+)", ln)
            if not m:
                return fail(f"dispatch note line is not an exact equals-form key "
                            f"line instance=/plan_sha=/lane_totals=/blockers=: {ln!r}")
            if m.group(1) in kv:
                return fail(f"dispatch note duplicate key {m.group(1)}")
            kv[m.group(1)] = m.group(2)
        if set(kv) != {"instance", "plan_sha", "lane_totals", "blockers"}:
            return fail(f"dispatch note keys {sorted(kv)} != instance/plan_sha/lane_totals/blockers")
        if kv["plan_sha"] != drec.get("plan_sha"):
            return fail("dispatch note plan_sha != dispatch record plan_sha")
        named = [] if kv["blockers"] == "none" else kv["blockers"].split(",")
        if any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_:-]*", b) for b in named) or \
                len(set(named)) != len(named):
            return fail(f"dispatch note blockers {kv['blockers']!r} is not none or "
                        "distinct comma-separated ids (no spaces)")
        if a.get("plan"):
            try:
                dplan = strict_json(read(a["plan"]), "plan")
            except ValueError as e:
                return fail(str(e))
            plan_ids = {(r.get("instance") or r.get("id") or r.get("instance_id"))
                        for r in dplan.get("instances") or [] if isinstance(r, dict)}
            assigned = {x.get("instance") for x in drec.get("assignments") or []
                        if isinstance(x, dict)}
            expect = sorted(str(i) for i in plan_ids - assigned)
            if a.get("lanes"):
                try:
                    cap_doc = strict_json(read(a["lanes"]), "capacity file")
                except ValueError as e:
                    return fail(str(e))
                before = {}
                if a.get("instances-dir") and os.path.isdir(a["instances-dir"]):
                    for root, _dd, files in os.walk(a["instances-dir"]):
                        for f in files:
                            if not f.endswith(".md"):
                                continue
                            try:
                                fm = strict_front_matter(os.path.join(root, f))
                            except Exception:
                                continue
                            if fm.get("lifecycle") in ("CLAIMED", "RUNNING",
                                                       "SUBMITTED", "IN_REVIEW"):
                                ln = fm.get("lane") or fm.get("default_lane")
                                if ln and is_num(fm.get("estimated_minutes")):
                                    before[ln] = before.get(ln, 0) + fm["estimated_minutes"]
                for lane, cap in (cap_doc.get("lanes") or {}).items():
                    after = (drec.get("lanes") or {}).get(lane, {}).get("after_min")
                    if after is None:
                        after = before.get(lane, 0)
                    if is_num(after) and is_num(cap.get("low_water_min")) \
                            and after < cap["low_water_min"]:
                        expect.append(f"lane:{lane}")
            if sorted(named) != sorted(expect):
                return fail(f"dispatch note blockers {sorted(named)} != unassigned plan "
                            f"instances + starving lanes {sorted(expect)} (none when empty)")
    if a.get("key-lines-only"):
        # Submit notes are key lines only: gibberish around the tokens refuses.
        for ln in text.splitlines():
            if ln.strip() and not re.match(r"^[a-z][a-z0-9_-]*\s*[:=]\s*\S", ln.strip()):
                return fail(f"note line is not a key line: {ln.strip()!r} (gibberish refuses)")
    if a.get("exact-keys"):
        # r6: exact key set, each exactly once (leading whitespace counts, so
        # an indented duplicate refuses); extra status/banana keys refuse.
        # OPS-COMMS r7: equals form only, no colon or spaced separators and
        # no indentation (instance: OC-1 / instance = OC-1 refuse), the same
        # shape the hour-plan and dispatch submit notes already enforce.
        want_keys = [k for k in a["exact-keys"].split(",") if k]
        got_keys = []
        for ln in text.splitlines():
            if not ln.strip():
                continue
            km = re.fullmatch(r"([a-z][a-z0-9_-]*)=(\S+)", ln)
            if not km:
                return fail(f"note line is not an exact equals-form key line: "
                            f"{ln.strip()!r} (colon/spaced/indented forms refuse)")
            got_keys.append(km.group(1))
        if sorted(got_keys) != sorted(want_keys):
            return fail(f"note keys {got_keys} != exact key set {want_keys} "
                        "(extra or duplicate key lines refuse)")
    if a.get("condense-record"):
        # OPS-CONDENSE r5: the submit note carries record-bound counts.
        # r7: when --instance-file is pinned it must be this submit
        # instance's own file, so a note for OC-1 cannot seal beside a
        # condense check run against instance-file OC-999.
        if a.get("instance-file"):
            try:
                ifm = strict_front_matter(a["instance-file"])
            except ValueError as e:
                return fail(str(e))
            if str(ifm.get("instance_id")) != str(a["instance"]) or \
                    os.path.basename(a["instance-file"]) != f"{a['instance']}.md":
                return fail(f"instance-file {a['instance-file']!r} "
                            f"(instance_id {ifm.get('instance_id')!r}) is not bound "
                            f"to submit instance {a['instance']!r}")
        crec = record_lines(read(a["condense-record"]))
        want = {"watermark": (crec.get("watermark") or [""])[0],
                "lessons": str(len(crec.get("lesson", []))),
                "rulings": str(len(crec.get("ruling", []))),
                "fixes": str(len(crec.get("type-fix", [])) + len(crec.get("gate-build", [])))}
        for key, val in want.items():
            vals = [m.group(1).strip() for m in
                    (re.match(rf"^{key}=(.*?)\s*$", ln) for ln in text.splitlines()) if m]
            if vals != [val]:
                return fail(f"note needs exactly one {key}={val} line bound to the condense "
                            f"record, has {vals}")
    if a.get("differs-from") and text.strip() == read(a["differs-from"]).strip():
        return fail("submit note is identical to the answer/record it submits")
    print("note OK"); return 0

# ---------------------------------------------------------------- manifesto
# Noema OPS-MANIFESTO r2: numbers recomputed from pinned stamps/history, never
# trusted from the report; exact hour token; links + tier bound; chart content
# + two columns at phone width; voice signal + spoken script; history once.
def _ny():
    from zoneinfo import ZoneInfo
    return ZoneInfo("America/New_York")

def _hour_bounds(hour_slice):
    """hour_slice is an America/New_York wall hour YYYY-MM-DDTHH, converted
    DST-aware to instants; a nonexistent spring-forward hour refuses (r4).
    r5 fall-back: the repeated wall hour must carry its UTC-offset suffix,
    e.g. 2026-11-01T01-04 (first, EDT) vs 2026-11-01T01-05 (second, EST);
    a bare ambiguous slice refuses, and a suffix that does not match the
    hour's real offset refuses. The suffixed slice is the exact hour token
    in the manifesto key line and the history line, so the two occurrences
    seal as two distinct hours. Naive stamps in that wall hour read as the
    first occurrence; second-occurrence stamps must be offset-aware."""
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2})([+-]\d{2})?", hour_slice or "")
    if not m:
        return None, None
    try:
        wall = dt.datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:00:00")
    except ValueError:
        return None, None
    cands = {}
    for fold in (0, 1):
        cand = wall.replace(tzinfo=_ny(), fold=fold)
        if cand.astimezone(dt.timezone.utc).astimezone(_ny()).replace(tzinfo=None) != wall:
            continue  # wall hour does not exist in America/New_York (DST gap)
        off = int(cand.utcoffset().total_seconds() // 3600)
        cands[off] = cand.astimezone(dt.timezone.utc)
    if not cands:
        return None, None
    if m.group(3):
        if len(cands) == 1:
            return None, None  # r6: offset suffix only on the fall-back repeated hour;
            # a suffixed spelling of an ordinary hour is a second identity for it
        start = cands.get(int(m.group(3)))
        if start is None:
            return None, None  # suffix is not this hour's real offset
    elif len(cands) > 1:
        return None, None  # ambiguous fall-back hour: offset suffix required
    else:
        start = next(iter(cands.values()))
    return start, start + dt.timedelta(hours=1)

def _parse_stamp_time(v):
    """Activity stamps are naive America/New_York wall time (date +%FT%T under
    TZ=America/New_York); report history `at` is offset-aware. Naive reads as
    NY, aware converts to the instant. None when unparseable."""
    if not isinstance(v, str) or not v.strip():
        return None
    try:
        t = dt.datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=_ny())
    return t.astimezone(dt.timezone.utc)

def _strict_jsonl(path, what, canonical=()):
    """Every non-blank line must be one strict JSON object: garbage lines,
    concatenated objects and duplicate keys refuse (r4), never skip silently.
    Exact duplicate lines refuse too (duplicated stamps inflated runs)."""
    recs, seen = [], set()
    for i, ln in enumerate(read(path).splitlines(), 1):
        if not ln.strip():
            continue
        if ln.strip() in seen:
            raise ValueError(f"{what} line {i}: exact duplicate line (duplicated record inflates counts)")
        seen.add(ln.strip())
        rec = strict_json(ln, f"{what} line {i}")
        if not isinstance(rec, dict):
            raise ValueError(f"{what} line {i}: not a JSON object")
        for k in rec:  # r5: capitalised Hour/Start beside the real key sealed
            if k.lower() in canonical and k not in canonical:
                raise ValueError(f"{what} line {i}: capitalised key {k!r} "
                                 f"(contradictory extra record)")
        if len({k.lower() for k in rec}) != len(rec):
            raise ValueError(f"{what} line {i}: keys differing only by case")
        recs.append(rec)
    return recs

def _nonneg_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0

SEALED_RESULTS = ("DONE", "SUBMITTED", "COMPLETE", "OK", "PASS")
RECORD_KEYS = {"hour", "active_minutes", "runs", "reports", "items", "idle",
               "blocker", "result", "tier", "instance"}
def _capitalised_key_line(text):
    """r5: 'Active_minutes: 9999' beside the honest line sealed because
    record_lines only reads lowercase keys. A case-variant of a record key
    is a contradictory extra record, never prose."""
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):", line.strip())
        if m and m.group(1) != m.group(1).lower() and m.group(1).lower() in RECORD_KEYS:
            return line.strip()
    return None

EXTRA_RECORD_KEYS = {"winner", "status", "verdict", "lifecycle", "outcome"}
def _normalized_key_lines(text):
    """r6: bound keys hidden in markdown forms sealed beside the honest lines
    (heading/bullet/checkbox/bold/table/blockquote/equals/hyphenated).
    Yield (normalised_key, value, raw_line) for every record-shaped line."""
    known = RECORD_KEYS | EXTRA_RECORD_KEYS
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("|"):
            cells = [c.strip().strip("*` ") for c in line.strip("|").split("|")]
            if len(cells) >= 2 and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", cells[0] or ""):
                yield cells[0].lower().replace("-", "_"), cells[1].strip("*` "), raw.strip()
                continue
            line = " ".join(c for c in cells if c and set(c) != {"-"})
        for _ in range(6):
            new = re.sub(r"^(?:>+\s*|#{1,6}\s+|[-*+]\s+(?:\[[ xX]\]\s*)?|\[[ xX]\]\s*)", "", line)
            if new == line:
                break
            line = new.strip()
        line = line.strip("|").strip()
        m = re.match(r"^(?:\*\*|__|`)?([A-Za-z][A-Za-z0-9_-]*)(?:\*\*|__|`)?\s*[:=]\s*(.+?)\s*$", line)
        if not m:
            m2 = re.match(r"^([A-Za-z][A-Za-z0-9_-]*)\s+(\S+)\s*$", line)
            if m2 and m2.group(1).lower().replace("-", "_") in known:
                m = m2
            else:
                continue
        key = m.group(1).lower().replace("-", "_")
        val = m.group(2).strip().strip("|").strip()
        val = re.sub(r"^(?:\*\*|__|`)|(?:\*\*|__|`)$", "", val).strip()
        yield key, val, raw.strip()

def _contradictory_record_line(text, bound, allowed=()):
    """Exact record shape (r6): bound key once with bound value (None = count
    only) in ANY markdown form; result/status/verdict/lifecycle at most once
    and only sealed; any other record key or unknown single-token key line
    (winner: x) is an extra contradictory record. Multi-word prose is text."""
    counts = {}
    for key, val, raw in _normalized_key_lines(text):
        counts[key] = counts.get(key, 0) + 1
        if key in bound:
            if counts[key] > 1 or (bound[key] is not None and val != str(bound[key])):
                return raw
        elif key in ("result", "status", "verdict", "lifecycle"):
            if counts[key] > 1 or val not in SEALED_RESULTS:
                return raw
        elif key in allowed:
            continue
        elif key in RECORD_KEYS or key in EXTRA_RECORD_KEYS:
            return raw
        elif len(val.split()) == 1:
            return raw
    return None

def _tier_header(text, first_is_header=True, bound_tier=None):
    """(tier, error_line): exactly '[MANIFESTO TIER]' nothing trailing (r6:
    FAILED trailing sealed); a second header anywhere refuses."""
    lines = [l for l in text.splitlines() if l.strip()]
    tier = None
    for i, line in enumerate(lines):
        if "[MANIFESTO" not in line:
            continue
        m = re.fullmatch(r"\[MANIFESTO [\u00b7-] (MINIMAL|STANDARD|FULL)\]\s*", line.strip())
        if i == 0 and first_is_header:
            if not m:
                return None, line.strip()
            tier = m.group(1)
        elif not m or (bound_tier and m.group(1) != bound_tier) or tier is not None or first_is_header:
            return tier, line.strip()
        else:
            tier = m.group(1)
    if first_is_header and tier is None:
        return None, (lines[0].strip() if lines else "")
    return tier, None

def _stamp_intervals(path, start, end):
    """(union_minutes, run_count, idle_gaps[(s,e)]) from ACTIVE.jsonl-style stamps:
    paired {run,start}/{run,end} lines or single {start,end} lines, clipped to
    the hour; active = union of intervals (parallel runs never double-count)."""
    open_runs, intervals, seen_stamps = {}, [], set()  # intervals: (run, s, e)
    for rec in _strict_jsonl(path, "activity stamps",
                             canonical={"run", "start", "end", "items"}):
        if set(rec) not in ({"run", "start"}, {"run", "end"}, {"run", "end", "items"},
                            {"run", "start", "end"}, {"run", "start", "end", "items"}):
            raise ValueError(f"activity stamp keys {sorted(rec)} are not an exact stamp shape "
                             f"(extra result/output_count keys refuse, r6): {rec!r}")
        run = rec.get("run")
        if not isinstance(run, str) or not run.strip():
            raise ValueError(f"activity stamp without a run name: {rec!r}")
        if "items" in rec and not _nonneg_int(rec["items"]):
            raise ValueError(f"activity stamp items {rec['items']!r} is not a non-negative integer")
        if "start" not in rec and "end" not in rec:
            raise ValueError(f"activity stamp with neither start nor end: {rec!r}")
        s = _parse_stamp_time(rec["start"]) if "start" in rec else None
        e = _parse_stamp_time(rec["end"]) if "end" in rec else None
        if ("start" in rec and s is None) or ("end" in rec and e is None):
            raise ValueError(f"activity stamp with unparseable start/end: {rec!r}")
        sem = (run, s, e)  # r5: reordered/extra-key duplicate claimed runs 2
        if sem in seen_stamps:
            raise ValueError(f"activity stamp semantic duplicate (same run/start/end): {rec!r}")
        seen_stamps.add(sem)
        if s and e:
            if e <= s:
                raise ValueError(f"activity stamp end <= start: {rec!r}")
            intervals.append((run, s, e))
        elif s:
            open_runs.setdefault(run, []).append(s)
        elif open_runs.get(run):
            s0 = open_runs[run].pop(0)
            if e <= s0:
                raise ValueError(f"activity stamp end <= its start for run {run!r}")
            intervals.append((run, s0, e))
        elif e > start:
            # an end that could overlap this hour with no start anywhere:
            # the interval is unknowable, never silently dropped (r4)
            raise ValueError(f"activity stamp end with no matching start for run {run!r}: {rec!r}")
    for run, starts in open_runs.items():
        for s0 in starts:
            if s0 < end:
                # unclosed run that could overlap this hour (a later start is
                # the currently-running wake, not this hour's defect)
                raise ValueError(f"unclosed activity run {run!r} started {s0.isoformat()}: no end stamp")
    # r6: paired start/end plus single-line stamp, same run+interval, claimed
    # runs 2; a run's intervals never overlap, whatever the shape
    by_run = {}
    for run, s, e in intervals:
        for s0, e0 in by_run.get(run, []):
            if s < e0 and s0 < e:
                raise ValueError(f"activity stamp semantic duplicate across shapes: run {run!r} "
                                 f"intervals {s0.isoformat()}..{e0.isoformat()} and "
                                 f"{s.isoformat()}..{e.isoformat()} overlap")
        by_run.setdefault(run, []).append((s, e))
    clipped = []
    for _run, s, e in intervals:
        s2, e2 = max(s, start), min(e, end)
        if e2 > s2:
            clipped.append((s2, e2))
    clipped.sort()
    union, cur = [], None
    for s, e in clipped:
        if cur and s <= cur[1]:
            cur = (cur[0], max(cur[1], e))
        else:
            if cur:
                union.append(cur)
            cur = (s, e)
    if cur:
        union.append(cur)
    minutes = round(sum((e - s).total_seconds() for s, e in union) / 60)
    gaps, prev = [], start
    for s, e in union:
        if (s - prev).total_seconds() >= 300:
            gaps.append((prev, s))
        prev = max(prev, e)
    if (end - prev).total_seconds() >= 300:
        gaps.append((prev, end))
    return minutes, len(clipped), gaps

HISTORY_KEYS = {"hour", "instance", "tier", "active_minutes", "items", "at",
                "output_count", "job", "lane", "rows", "blocker", "body_sha256",
                "result"}
MANIFESTO_LINE_KEYS = {"hour", "instance", "tier", "active_minutes", "items", "at"}
def _history_line_error(rec):
    """r5: count-escaping and contradictory history lines sealed — a line
    with no at, an hour-keyed line carrying output_count, extra keys
    (result: FAILED) on the manifesto line, at before the accounted hour
    ends. Every history line carries a parseable at; a manifesto
    (hour-keyed) line carries exactly its six keys, shape-valid, sealed
    after its hour ends."""
    if "output_count" in rec and not _nonneg_int(rec["output_count"]):
        return (f"report history output_count {rec['output_count']!r} "
                f"is not a non-negative integer (r4: -5 and 2.9 sealed)")
    if "result" in rec and rec["result"] not in SEALED_RESULTS:
        return f"report history result {rec['result']!r} is not exactly a sealed value"
    at_raw = rec.get("at")
    if not isinstance(at_raw, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}(:?\d{2})?)?", at_raw.strip()):
        return f"report history line at {at_raw!r} is not a full timestamp (bare date refuses, r6)"
    at = _parse_stamp_time(at_raw)
    if at is None:
        return f"report history line without a parseable at (count-escaping): {rec!r}"
    if at > dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=2):
        return f"report history line at {at_raw!r} is in the future (r6)"
    if "hour" not in rec:
        # r6 exact report-line shape (report_log.py keys): manifesto keys
        # (instance/active_minutes/items), status, hyphenated output-count
        # and any other extra key refuse, never escape the count
        allowed = {"at", "job", "lane", "tier", "output_count", "rows",
                   "blocker", "body_sha256", "result"}
        if not set(rec) <= allowed:
            return (f"report history line keys {sorted(rec)} outside exact report shape "
                    f"{sorted(allowed)} (extra keys refuse): {rec!r}")
        if "tier" in rec and rec["tier"] not in ("MINIMAL", "STANDARD", "FULL"):
            return f"report history line tier {rec['tier']!r} is not MINIMAL|STANDARD|FULL"
        return None
    if set(rec) != MANIFESTO_LINE_KEYS:
        return (f"history manifesto line keys {sorted(rec)} != exactly "
                f"{sorted(MANIFESTO_LINE_KEYS)} (extra keys refuse)")
    hstart, hend = _hour_bounds(rec.get("hour"))
    if hstart is None:
        return f"history manifesto line hour {rec.get('hour')!r} is not YYYY-MM-DDTHH[-offset]"
    if not isinstance(rec.get("instance"), str) or not rec["instance"].strip():
        return f"history manifesto line for {rec['hour']} without an instance"
    if rec.get("tier") not in ("MINIMAL", "STANDARD", "FULL"):
        return (f"history manifesto line for {rec['hour']} tier {rec.get('tier')!r} "
                f"is not MINIMAL|STANDARD|FULL")
    if not _nonneg_int(rec.get("active_minutes")) or rec["active_minutes"] > 60:
        return (f"history manifesto line for {rec['hour']} active_minutes "
                f"{rec.get('active_minutes')!r} is not an integer 0..60")
    if not _nonneg_int(rec.get("items")):
        return (f"history manifesto line for {rec['hour']} items {rec.get('items')!r} "
                f"is not a non-negative integer")
    if at < hend:
        return (f"history manifesto line for {rec['hour']} at {rec.get('at')!r} "
                f"is before the accounted hour ends")
    return None

def _history_counts(path, start, end, instance):
    reports, items, seen_hist = 0, 0, set()
    for rec in _strict_jsonl(path, "report history", canonical=HISTORY_KEYS):
        err = _history_line_error(rec)
        if err:
            raise ValueError(err)
        at = _parse_stamp_time(rec["at"])
        if "hour" not in rec:  # r5: reordered/extra-key duplicate claimed reports 2
            sem = (at, rec.get("job"), rec.get("output_count"))
            if sem in seen_hist:
                raise ValueError(f"report history semantic duplicate "
                                 f"(same at/job/output_count): {rec!r}")
            seen_hist.add(sem)
        if "hour" in rec:
            continue  # manifesto lines are not work reports; an own-instance
            # report line counts (r6: it escaped the count)
        if start <= at < end:
            if "output_count" not in rec:
                raise ValueError(f"report history line in the hour without output_count: {rec!r}")
            reports += 1
            items += rec["output_count"]
    return reports, items

def _std_keys(path):
    d = strict_json(read(path), "standards file")
    d = d.get("standards", d) if isinstance(d, dict) else {}
    keys = {}
    for g, v in (d.items() if isinstance(d, dict) else []):
        if isinstance(v, list):
            for x in v:
                if isinstance(x, dict) and x.get("key"):
                    if x["key"] in keys:
                        raise ValueError(f"standards file: duplicate standard key {x['key']!r}")
                    keys[x["key"]] = x.get("value")
        elif isinstance(v, dict):
            for k, val in v.items():
                if k in keys:
                    raise ValueError(f"standards file: duplicate standard key {k!r}")
                keys[k] = val
    return keys

MANIFESTO_STD_KEYS = ("report_tier_minimal_max_lines", "report_tier_standard_max_lines",
                      "report_tier_full_max_lines", "chart_columns", "chart_phone_width_px",
                      "chart_min_width_px", "chart_min_height_px")

def cmd_manifesto_report(a):
    start, end = _hour_bounds(a.get("hour"))
    if start is None:
        return fail(f"hour {a.get('hour')!r} is not YYYY-MM-DDTHH[-offset] "
                    f"(America/New_York slice; fall-back hour needs its offset suffix)")
    text = read(a["record"]); lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return fail("manifesto is empty")
    tier, herr = _tier_header(text)
    if herr is not None:
        return fail(f"manifesto tier header {herr!r} is not exactly '[MANIFESTO TIER]' "
                    f"once, first, nothing trailing (r6)")
    bad = _contradictory_record_line(text, {"hour": a.get("hour"), "tier": tier,
        "instance": a.get("instance"), "active_minutes": None, "runs": None,
        "reports": None, "items": None}, allowed={"idle", "blocker"})
    if bad:
        return fail(f"manifesto contradictory/extra record line {bad!r} (any markdown form, r6)")
    if len(lines) < 2 or not all(
            re.search(rf"\[{label}\]\(https://[^)]+\)", lines[1])
            for label in ("Scene JSON", "Player", "Live video")):
        return fail("second line is not the links line [Scene JSON](https://…) · [Player](https://…) · [Live video](https://…)")
    keys = _std_keys(a["standards"])
    # r4: a standards file missing every chart/audio key sealed; every named
    # key must be present and usable, missing = STOP, never a silent default
    for k in MANIFESTO_STD_KEYS:
        if not _nonneg_int(keys.get(k)) or keys[k] <= 0:
            return fail(f"standard_missing: structure {k}={keys.get(k)!r} — job must STOP")
    if not isinstance(keys.get("voice_note_dir"), str) or not keys["voice_note_dir"].strip():
        return fail(f"standard_missing: audio voice_note_dir={keys.get('voice_note_dir')!r} — job must STOP")
    cap = keys[f"report_tier_{tier.lower()}_max_lines"]
    if len(lines) > cap:
        return fail(f"tier {tier} allows at most {cap:g} lines, manifesto has {len(lines)}")
    active, runs, gaps = _stamp_intervals(a["stamps"], start, end)
    reports, items = _history_counts(a["history"], start, end, a.get("instance"))
    rec = record_lines(text)
    want = {"hour": a["hour"], "active_minutes": str(active), "runs": str(runs),
            "reports": str(reports), "items": str(items)}
    for k, v in want.items():
        if rec.get(k) != [v]:
            return fail(f"manifesto {k}: {rec.get(k)} != recomputed {v!r} from pinned stamps/history "
                        f"(exact anchored value; active is the union of run intervals capped at the hour)")
    if any(r not in SEALED_RESULTS for r in rec.get("result", [])):
        return fail(f"manifesto result {rec.get('result')} is not exactly a sealed value")
    blocker = [b for b in rec.get("blocker", []) if b.strip() not in ("", "-", "none")]
    if tier == "MINIMAL" and active > 0 and not blocker:
        return fail(f"MINIMAL tier with {active} active minutes and no blocker line (tier bound)")
    if tier == "FULL" and items == 0:
        return fail("FULL tier with zero items in the hour (tier bound)")
    if tier != "MINIMAL" and active == 0 and items == 0 and not blocker:
        return fail(f"{tier} tier for an hour with no activity and no blocker (that hour is MINIMAL)")
    acct = re.search(r"^## Account\s*$\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not acct or not any(len(distinct_words(l)) >= 5 for l in acct.group(1).splitlines() if l.strip()):
        return fail("no ## Account section with a real time-of-day account line (5+ distinct words)")
    idle_want = {(s.astimezone(_ny()).strftime("%H:%M"),
                  e.astimezone(_ny()).strftime("%H:%M")) for s, e in gaps}
    idle_got = set()
    for ln in rec.get("idle", []):
        im = re.match(r"^(\d{2}:\d{2})-(\d{2}:\d{2}) cause=(.+?) source=(\w+)$", ln)
        if not im:
            return fail(f"idle line not 'idle: HH:MM-HH:MM cause=<words> source=<field>': {ln!r}")
        if len(distinct_words(im.group(3))) < 3:
            return fail(f"idle {im.group(1)}-{im.group(2)} cause under 3 distinct words")
        if im.group(4) not in ("blocker", "held_on", "run", "tier", "output_count", "items"):
            return fail(f"idle cause source {im.group(4)!r} is not a stamps/history field")
        if (im.group(1), im.group(2)) in idle_got:  # r5: second contradictory idle line
            return fail(f"second idle line for the same gap {im.group(1)}-{im.group(2)}")
        idle_got.add((im.group(1), im.group(2)))
    if idle_got != idle_want:
        return fail(f"idle gaps {sorted(idle_got)} != recomputed gaps >=5min {sorted(idle_want)} from stamps")
    print(f"manifesto OK: {a['hour']} tier {tier} active {active} runs {runs} reports {reports} items {items}")
    return 0

def cmd_manifesto_note(a):
    """OPS-MANIFESTO r3: the submit note's tier/active_minutes were presence-
    only (tier FULL + active_minutes 9999 sealed). Bind them exactly to the
    manifesto header/key lines, which manifesto-report recomputes."""
    text = read(a["manifesto"]); lines = [l for l in text.splitlines() if l.strip()]
    mtier, herr = _tier_header(text)
    if herr is not None:
        return fail(f"manifesto tier header {herr!r} is not exactly '[MANIFESTO TIER]' once (r6)")
    rec = record_lines(text)
    want = {"instance": a.get("instance"), "hour": a.get("hour"),
            "tier": mtier, "active_minutes": (rec.get("active_minutes") or [None])[0]}
    if rec.get("hour") != [a.get("hour")] or len(rec.get("active_minutes") or []) != 1:
        return fail("manifesto hour/active_minutes key lines missing or duplicated")
    bad = _contradictory_record_line(text, {"hour": a.get("hour"), "tier": mtier,
        "instance": a.get("instance"), "active_minutes": None, "runs": None,
        "reports": None, "items": None}, allowed={"idle", "blocker"})
    if bad:
        return fail(f"manifesto contradictory/extra record line {bad!r} (any markdown form, r6)")
    note_text = read(a["record"])
    _nt, herr = _tier_header(note_text, first_is_header=False, bound_tier=mtier)
    if herr is not None:
        return fail(f"note contradictory tier header {herr!r} (r6)")
    bad = _contradictory_record_line(note_text, want)
    if bad:
        return fail(f"note contradictory/extra record line {bad!r} (any markdown form, r6)")
    note = record_lines(note_text)
    for k, v in want.items():
        if note.get(k) != [v]:
            return fail(f"note {k}: {note.get(k)} != manifesto value {v!r} (exact, once)")
    res = note.get("result") or []
    if len(res) > 1 or (res and res[0] not in SEALED_RESULTS):
        return fail(f"note result {res} is not exactly a sealed value")
    print(f"manifesto-note OK: hour {want['hour']} tier {want['tier']} active {want['active_minutes']}")
    return 0

def cmd_manifesto_history(a):
    """r4: a bare hour+instance line, banana tier/active/items/at, garbage
    lines and a second same-hour manifesto under another instance all sealed.
    Strict-parse every line, validate every manifesto (hour-keyed) line's
    shape, allow exactly one line for the hour under any instance, and bind
    tier/active_minutes/items to the manifesto (--manifesto, sealing check)."""
    hour, instance = a.get("hour"), a.get("instance")
    if _hour_bounds(hour)[0] is None:
        return fail(f"hour {hour!r} is not YYYY-MM-DDTHH[-offset] "
                    f"(America/New_York slice; fall-back hour needs its offset suffix)")
    hour_lines, seen_hist = [], set()
    for rec in _strict_jsonl(a["record"], "report history", canonical=HISTORY_KEYS):
        err = _history_line_error(rec)
        if err:
            return fail(err)
        if "hour" not in rec:
            sem = (_parse_stamp_time(rec["at"]), rec.get("job"), rec.get("output_count"))
            if sem in seen_hist:
                return fail(f"report history semantic duplicate (same at/job/output_count): {rec!r}")
            seen_hist.add(sem)
            continue
        if _hour_bounds(rec["hour"])[0] == _hour_bounds(hour)[0]:
            hour_lines.append(rec)  # canonical instant identity, not spelling (r6)
    if a.get("absent"):
        if hour_lines:
            return fail(f"a manifesto for {hour} already sealed "
                        f"({len(hour_lines)} history line(s)); do not pick")
        print(f"manifesto-history OK: no sealed manifesto for {hour}")
        return 0
    if len(hour_lines) != 1:
        return fail(f"history has {len(hour_lines)} manifesto line(s) for hour={hour} "
                    f"(any instance), want exactly 1")
    line = hour_lines[0]
    if line["instance"] != instance:
        return fail(f"history manifesto line for {hour} is instance {line['instance']!r}, "
                    f"not {instance!r} (second same-hour manifesto refuses)")
    if not a.get("manifesto"):
        return fail("manifesto-history sealing check needs --manifesto to bind "
                    "tier/active_minutes/items (presence-only refused, r4)")
    text = read(a["manifesto"]); lines = [l for l in text.splitlines() if l.strip()]
    mtier, herr = _tier_header(text)
    if herr is not None:
        return fail(f"manifesto tier header {herr!r} is not exactly '[MANIFESTO TIER]' once (r6)")
    bad = _contradictory_record_line(text, {"hour": hour, "tier": mtier,
        "instance": instance, "active_minutes": None, "runs": None,
        "reports": None, "items": None}, allowed={"idle", "blocker"})
    if bad:
        return fail(f"manifesto contradictory/extra record line {bad!r} (any markdown form, r6)")
    rec = record_lines(text)
    if rec.get("hour") != [hour] or len(rec.get("active_minutes") or []) != 1 \
            or len(rec.get("items") or []) != 1:
        return fail("manifesto header/hour/active_minutes/items key lines missing or duplicated")
    want = {"tier": mtier, "active_minutes": int(rec["active_minutes"][0])
            if rec["active_minutes"][0].isdigit() else None,
            "items": int(rec["items"][0]) if rec["items"][0].isdigit() else None}
    for k, v in want.items():
        if line[k] != v:
            return fail(f"history line {k}={line[k]!r} != manifesto value {v!r} (bound, r4)")
    print(f"manifesto-history OK: exactly one line for {hour} {instance}, "
          f"tier/active/items bound to the manifesto")
    return 0

def _gray_raw(path, width):
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"format=gray,scale={width}:-1",
                        "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def _std_of(b):
    if not b:
        return 0.0
    mean = sum(b) / len(b)
    return (sum((x - mean) ** 2 for x in b) / len(b)) ** 0.5

def cmd_chart_columns(a):
    import subprocess
    # r4: resolve tokens were bound to nothing — columns 0, phone-width 0 and
    # min tokens 0/0 on an 80x40 chart sealed. Tokens must be positive and,
    # with --standards, exactly equal the standards-file values.
    def pos_int(name):
        v = a.get(name)
        return int(v) if isinstance(v, str) and re.fullmatch(r"[0-9]+", v) and int(v) > 0 else None
    cols, phone = pos_int("columns"), pos_int("phone-width")
    if cols is None or phone is None:
        return fail(f"chart-columns tokens columns={a.get('columns')!r} "
                    f"phone-width={a.get('phone-width')!r} must be positive integers")
    min_w = min_h = None
    if a.get("standards"):
        keys = _std_keys(a["standards"])
        for tok, key in (("columns", "chart_columns"), ("phone-width", "chart_phone_width_px"),
                         ("min-w", "chart_min_width_px"), ("min-h", "chart_min_height_px")):
            if not _nonneg_int(keys.get(key)) or keys[key] <= 0:
                return fail(f"standard_missing: structure {key}={keys.get(key)!r} — job must STOP")
            if pos_int(tok) != keys[key]:
                return fail(f"chart token {tok}={a.get(tok)!r} != standards {key}={keys[key]} "
                            f"(resolve tokens are bound to the standards file, r4)")
        min_w, min_h = keys["chart_min_width_px"], keys["chart_min_height_px"]
    elif a.get("min-w") or a.get("min-h"):
        min_w, min_h = pos_int("min-w"), pos_int("min-h")
        if min_w is None or min_h is None:
            return fail(f"chart min tokens min-w={a.get('min-w')!r} min-h={a.get('min-h')!r} "
                        f"must be positive integers")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height",
                            "-of", "json", a["record"]], capture_output=True, text=True)
    try:
        st = [s for s in json.loads(probe.stdout)["streams"] if "width" in s][0]
        w0, h0 = int(st["width"]), int(st["height"])
    except Exception:
        return fail(f"chart unreadable: {a['record']}")
    if min_w is not None and (w0 < min_w or h0 < min_h):
        return fail(f"chart {w0}x{h0} under standards minimum {min_w}x{min_h}")
    W = 800
    raw = _gray_raw(a["record"], W)
    if not raw:
        return fail("chart does not render to pixels")
    H = len(raw) // W
    if H < 10:
        return fail("chart renders under 10px tall")
    def region(x0, x1):
        return b"".join(raw[y * W + x0:y * W + x1] for y in range(H))
    for i in range(cols):
        x0, x1 = i * W // cols, (i + 1) * W // cols
        # exclude the gutter strip at each column's inner edge from its content
        inner = region(x0 + 8, x1 - 8)
        if _std_of(inner) < 8:
            return fail(f"chart column {i + 1} of {cols} is flat/blank (std {_std_of(inner):.1f}); "
                        f"two real columns required, a solid chart refuses")
    gutter = region(W // cols - W // 50, W // cols + W // 50) if cols == 2 else b""
    if cols == 2 and _std_of(gutter) > 25:
        return fail(f"chart centre gutter std {_std_of(gutter):.1f}: no clean column separation")
    small = _gray_raw(a["record"], phone)
    if not small or _std_of(small) < 6:
        return fail(f"chart at phone width {phone}px is flat (std {_std_of(small or b''):.1f}); not legible without zoom")
    print(f"chart-columns OK: {w0}x{h0}, {cols} columns with content, phone-width {phone}px std {_std_of(small):.1f}")
    return 0

def cmd_spoken_script(a):
    import subprocess
    text = read(a["record"])
    if re.search(r"https?://|www\.", text):
        return fail("spoken script contains a URL (never read aloud)")
    if re.search(r"(?<![\w.])/[\w.-]+/|\b[\w.-]+\.(md|json|mp3|py|png|jpg|yaml|yml)\b", text):
        return fail("spoken script contains a file path (never read aloud)")
    if "\\" in text:
        return fail("spoken script contains a backslash path (never read aloud)")
    if re.search(r"\d", text):
        return fail("spoken script contains a digit string (numbers are spelled out, never read as digits)")
    if re.search(r"\b[rn]-\d+\b|\b[A-Z]{2,}-[A-Z0-9][A-Z0-9-]*\b|\b[0-9a-f]{12,}\b", text):
        return fail("spoken script contains an id or sha (never read aloud)")
    # r6: every catalog prefix (ASSIGNMENT.md), hyphen/underscore/camel forms
    _pfx = (r"ab|ad|asset|aud|beat|bl|capture|data|final|img|json|live|mg|ops|pdf|"
            r"publish|rev|runtime|scene|schema|sys|tx|unit|vid|video|"
            r"audio|visual|review|transcript|chart|voice|job|instance")
    if re.search(rf"(?i)\b(?:{_pfx})[-_][a-z0-9]+(?:[-_][a-z0-9]+)*\b", text):
        return fail("spoken script contains a lowercase type id (never read aloud)")
    if re.search(r"\b(?:Ab|Ad|Asset|Aud|Beat|Bl|Capture|Data|Final|Img|Json|Live|Mg|Ops|Pdf|"
                 r"Publish|Rev|Runtime|Scene|Schema|Sys|Tx|Unit|Vid|Video)[A-Z][a-z]+(?:[A-Z][a-z]+)*\b", text) \
            or re.search(r"\b(?:ab|ad|asset|aud|beat|bl|capture|data|final|img|json|live|mg|ops|pdf|"
                         r"publish|rev|runtime|scene|schema|sys|tx|unit|vid|video)[A-Z][a-z]+(?:[A-Z][a-z]+)*\b", text):
        return fail("spoken script contains a camel-spelled type id (never read aloud)")
    words = len(re.findall(r"[A-Za-z][A-Za-z']+", text))
    if words < 5:
        return fail(f"spoken script has {words} words (under 5)")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "json", a["voice"]], capture_output=True, text=True)
    try:
        dur = float(json.loads(probe.stdout)["format"]["duration"])
    except Exception:
        return fail(f"voice file duration unreadable: {a['voice']}")
    if dur <= 0:
        return fail("voice file has no duration")
    wpm = words / (dur / 60)
    if not 80 <= wpm <= 230:
        return fail(f"script {words} words vs voice {dur:.1f}s = {wpm:.0f} wpm, outside 80..230 "
                    f"(script and spoken audio do not match)")
    print(f"spoken-script OK: {words} words, {dur:.1f}s, {wpm:.0f} wpm, no URLs/paths/ids")
    return 0

def cmd_lane_pair(a):
    """D16: worker/agent session inequality + session-log binding for a lane pair."""
    tldr, resp = a["record"], a.get("resp", "")
    if not resp: return fail("lane-pair needs --resp RESP")
    sid = r"[A-Za-z0-9][A-Za-z0-9._-]{7,}"
    def one(text, key):
        v = re.findall(r"^" + key + r": (" + sid + r")$", text, re.M)
        return v[0] if len(v) == 1 else None
    t, r = read(tldr), read(resp)
    w, ag = one(t, "worker_session"), one(r, "agent_session")
    if not w: return fail("TLDR needs exactly one worker_session: <id> line")
    if not ag: return fail("resp needs exactly one agent_session: <id> line")
    if w == ag: return fail(f"agent_session == worker_session ({w}): worker crossed into agent layer (D16)")
    stem = tldr[:-3] if tldr.endswith(".md") else tldr
    # sprint0027 (n-2775/n-2776): derive the agent log from the RESP file,
    # not the shared report stem. Both sides answering one report write
    # side-disjoint TEST-<instance>-resp.md files; deriving from the report
    # forced both onto <stamp>-resp.session.log, so the second side could
    # only seal by overwriting the first side's bound log. A normal
    # <stamp>-resp.md still derives <stamp>-resp.session.log (unchanged),
    # matching batch_gate's resp-derived rlog.
    rstem = resp[:-3] if resp.endswith(".md") else resp
    wlog, rlog = stem + ".session.log", rstem + ".session.log"
    named = re.findall(r"^session_log: (.+)$", r, re.M)
    if named != [wlog]:
        return fail(f"resp session_log {named} != worker log {wlog!r} (exact derived path)")
    for path, want, who in ((wlog, w, "worker"), (rlog, ag, "agent")):
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            return fail(f"{who} session log {path} missing or empty")
        lines = read(path).splitlines()
        got = re.findall(r"^session_id: (" + sid + r")$", read(path), re.M)
        if got != [want] or not lines or lines[0] != f"session_id: {want}":
            return fail(f"{who} session log first line must be exactly 'session_id: {want}' with no second session_id line, got {got} (copied/buried id refuses)")
    # C406/A-1206 stamp-vs-seal: report stamps must match the picked
    # instance seal (R15 claimed submitted 03:35/own 5, seal 03:33/1.6,
    # checks 2/2 passed). Only reports carrying a stamps: line are bound;
    # legacy fixtures without one keep the D16-only behaviour.
    if re.search(r"^stamps: ", t, re.M):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import stamp_seal_gate
        inst = stamp_seal_gate.resolve_instance(tldr, t)
        errs = stamp_seal_gate.check(t, inst)
        if errs:
            return fail("; ".join(errs))
    print(f"lane-pair OK: worker {w} != agent {ag}, both session logs bound, stamps match seal")
    return 0

def cmd_condense_inputs(a):
    """objquest13 mint preflight: OPS-CONDENSE inputs must exist in checker
    grammar BEFORE mint, else the first condense is BLOCKED bait (Learning
    woke empty while rulings/standards/board inputs were prose-shaped).
    record = rulings source; --standards/--lessons-board/--catalog required;
    --watermark + --instances-dir optional genesis/prior binding."""
    rulings_path = a["record"]
    for key in ("standards", "lessons-board", "catalog"):
        if not a.get(key):
            return fail(f"condense-inputs needs --{key}; mint inputs never skip")
    # Rulings: same structured grammar cmd_condense joins (DESIGN_LOG table
    # rows are not ruling rows; pinning one mints a job that cannot pass).
    ruling_rows = {}
    for ln in read(rulings_path).splitlines():
        if not ln.strip():
            continue
        rm = re.fullmatch(r"ruling:\s*([A-Za-z][\w.-]*)\s+(.+)", ln.strip())
        if not rm or len(distinct_words(rm.group(2))) < 3:
            return fail(f"rulings source line is not a structured ruling row "
                        f"'ruling: <id> <text>': {ln.strip()!r}")
        if rm.group(1) in ruling_rows:
            return fail(f"duplicate ruling row {rm.group(1)} in rulings source")
        ruling_rows[rm.group(1)] = rm.group(2).strip()
    if not ruling_rows:
        return fail("rulings source holds no ruling rows (empty source refuses)")
    # Standards: canonical file only. A .draft. standards file is superseded
    # by video.json standards{}; rulings carried into a draft are carried
    # into a file scheduled for replacement, so mint refuses it by name.
    if ".draft." in os.path.basename(a["standards"]):
        return fail(f"standards {a['standards']} is a draft file; condense "
                    "mint needs the canonical standards file rulings survive in")
    try:
        doc = strict_json(read(a["standards"]), "standards")
    except ValueError as e:
        return fail(str(e))
    if isinstance(doc, dict) and "standards" in doc:
        extra = sorted(set(doc) - {"standards", "meta", "_about"})
        if extra:
            return fail(f"standards file extra top-level groups {extra} beside standards{{}} refuse")
        src = doc["standards"]
    else:
        src = doc if isinstance(doc, dict) else None
    if not isinstance(src, dict):
        return fail("standards file is not a JSON object of standard groups")
    std_rows = {}
    for group, rows in src.items():
        if group in ("meta", "_about"):
            continue
        if group not in STD_GROUPS:
            return fail(f"standards group {group!r} is not one of {sorted(STD_GROUPS)}")
        if not isinstance(rows, list) or not rows or \
                not all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows):
            return fail(f"standards group {group!r} is not a list of {{id,...}} rows")
        for r in rows:
            if r["id"] in std_rows:
                return fail(f"duplicate standard id {r['id']} (rows are unique)")
            std_rows[r["id"]] = r
    if not std_rows:
        return fail("standards collection holds no standard ids")
    # Board: same exact-row uniqueness cmd_condense joins; a board already
    # carrying duplicate/leading-zero/two-Applied-by rows refuses at mint,
    # not after the condenser has done the window's work.
    board = read(a["lessons-board"])
    if not board.strip():
        return fail("lessons board is empty")
    board_rows = {}
    for bl in board.splitlines():
        cells = [c.strip() for c in bl.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"L-\d+", cells[0]):
            if not re.fullmatch(r"L-[1-9]\d*", cells[0]):
                return fail(f"lessons board row {cells[0]} has a leading-zero lesson id")
            if cells[0] in board_rows:
                return fail(f"duplicate lessons board row {cells[0]} (rows are unique)")
            if sum(len(re.findall(r"[Aa]pplied[-_ ]by\s*:", c))
                   for c in cells[1:]) > 1:
                return fail(f"lessons board row {cells[0]} carries more than one Applied-by cell")
            board_rows[cells[0]] = cells
    for bl in board.splitlines():
        cells = [c.strip() for c in bl.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"L-\d+", cells[0]):
            continue
        if bl.strip().startswith(("#", "**")) or "**L-" in bl:
            for lid in re.findall(r"(?<![\w-])L-\d+(?![\w-])", bl):
                if lid in board_rows:
                    return fail(f"lessons board heading/bold line duplicates lesson row {lid}")
    catalog = catalog_types(a.get("catalog"))
    if not catalog:
        return fail("catalog is empty/missing; the catalog join never skips")
    wm = a.get("watermark") or ""
    if wm:
        m = re.fullmatch(r"([\w-]+)@([0-9a-f]{64})", wm)
        if not m:
            return fail(f"watermark {wm!r} is not <prior-condense-instance>@<full sha256>")
        if not a.get("instances-dir"):
            return fail("condense-inputs --watermark needs --instances-dir to bind")
        try:
            inst = instances_strict(a["instances-dir"])
        except ValueError as e:
            return fail(str(e))
        if m.group(1) == "genesis":
            if any(fm.get("type_id") == "OPS-CONDENSE" and
                   fm.get("lifecycle") in ("DONE", "CONDENSED")
                   for fm, _ in inst.values()):
                return fail("genesis watermark refused: a DONE/CONDENSED "
                            "OPS-CONDENSE exists (bootstrap is one-shot)")
            if sha_of(a["catalog"]) != m.group(2):
                return fail("genesis watermark sha does not bind to catalog bytes")
        else:
            entry = inst.get(m.group(1))
            if entry is None or entry[0].get("type_id") != "OPS-CONDENSE" or \
                    entry[0].get("lifecycle") not in ("DONE", "CONDENSED"):
                return fail(f"watermark {m.group(1)} is not a DONE/CONDENSED "
                            "OPS-CONDENSE instance in instances dir")
            if sha_of(entry[1]) != m.group(2):
                return fail("watermark sha does not bind to prior instance file bytes")
    print(f"condense-inputs OK: rulings={len(ruling_rows)} standards={len(std_rows)} "
          f"board_rows={len(board_rows)} catalog={len(catalog)} watermark={wm or 'none'}")
    return 0


CMDS = {"queue-repair": cmd_queue_repair, "dispatch": cmd_dispatch,
        "plan-hour": cmd_plan_hour, "comms": cmd_comms,
        "condense": cmd_condense, "condense-inputs": cmd_condense_inputs, "note": cmd_note,
        "manifesto-report": cmd_manifesto_report, "manifesto-history": cmd_manifesto_history,
        "manifesto-note": cmd_manifesto_note,
        "chart-columns": cmd_chart_columns, "spoken-script": cmd_spoken_script,
        "lane-pair": cmd_lane_pair}

def parse(argv):
    a = {"record": argv[1]}
    i = 2
    while i < len(argv):
        if argv[i].startswith("--") and i + 1 < len(argv):
            a[argv[i][2:]] = argv[i + 1]; i += 2
        else: raise SystemExit(f"usage: bad arg {argv[i]}")
    return a

# ---------------------------------------------------------------- selftest
def selftest():
    import tempfile, io, contextlib
    d = tempfile.mkdtemp(); ok = [0, 0]
    def w(name, content):
        p = os.path.join(d, name); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(content); return p
    def t(cond, label):
        ok[1] += 1; ok[0] += bool(cond); print(("PASS " if cond else "FAIL ") + label)
    def run(fn, a):
        with contextlib.redirect_stdout(io.StringIO()):
            try: return fn(a)
            except Exception: return 9
    def inst_file(dirn, iid, **kw):
        fm = {"instance_id": iid, "type_id": kw.pop("type_id", "IMG-FIND"),
              "lifecycle": kw.pop("lifecycle", "CLAIMABLE"),
              "estimated_minutes": kw.pop("estimated_minutes", 5),
              "own_minutes": kw.pop("own_minutes", 4),
              "depends_on_instances": kw.pop("depends_on_instances", []),
              "scope": kw.pop("scope", {"unit": iid})}
        fm.update(kw)
        return w(f"{dirn}/{iid}.md", "---\n" + yaml.safe_dump(fm) + "---\nbody\n")
    # queue-repair: review planted cases
    before = inst_file("q", "X-1", lifecycle="CLAIMED", objective="fix it",
                       claimed_at="2026-01-01T00:00:00", kill_at="2026-01-01T00:10:00")
    qlog = w("q/queue.log", "2026-01-01T00:30:00 X-1 claimed worker died\nX-1 refused commit abc1234 identity\n")
    after = w("q/X-1-after.md", "---\n" + yaml.safe_dump(
        {"instance_id": "X-1", "type_id": "IMG-FIND", "lifecycle": "CLAIMABLE",
         "objective": "fix it", "scope": {"unit": "X-1"}, "estimated_minutes": 5,
         "own_minutes": 4, "claimed_at": "2026-01-01T00:00:00", "kill_at": "2026-01-01T00:10:00",
         "depends_on_instances": []}) + "---\nbody\n")
    good = ("instance: X-1\nevidence-kind: past-kill\nstuck-step: step 3 render wait\n"
            "cause: worker died mid render\nchange: smaller bucket and fresh worker\n"
            "state-after: CLAIMABLE\nqueue-log: " + qlog + " line 1\n"
            "evidence-at: 2026-01-01T00:30:00\n")
    base = {"instance": after, "before": before, "instance-id": "X-1",
            "queue-log": qlog, "before-sha": sha_of(before)}
    t(run(cmd_queue_repair, dict(base, record=w("r.md", good))) == 0, "queue-repair good")
    t(run(cmd_queue_repair, dict(base, record=w("r2.md",
        "cause: x\nchange: rerun unchanged\nstate-after: CLAIMABLE\nstate-after: DONE-INVENTED\n"))) != 0,
      "queue-repair planted duplicate/invented state refused")
    t(run(cmd_queue_repair, dict(base, record=w("r3.md",
        good.replace("state-after: CLAIMABLE", "state-after: HELD")))) != 0,
      "queue-repair HELD without held_on refused")
    done_after = w("q/X-1-done.md", "---\n" + yaml.safe_dump(
        {"instance_id": "X-1", "type_id": "IMG-FIND", "lifecycle": "DONE",
         "objective": "fix it", "scope": {"unit": "X-1"}, "estimated_minutes": 5,
         "depends_on_instances": []}) + "---\n")
    inrev = inst_file("q2", "X-1", lifecycle="IN_REVIEW", objective="fix it")
    t(run(cmd_queue_repair, {"record": w("r4.md", good.replace("CLAIMABLE", "DONE")
          .replace("evidence-kind: past-kill", "evidence-kind: refused-commit")
          .replace("evidence-at: 2026-01-01T00:30:00", "evidence-ref: abc1234")),
          "instance": done_after, "before": inrev, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(inrev)}) != 0,
      "fix2: refused-commit repair to DONE refused (OPS-QUEUE-REPAIR r5)")

    # Noema r3 plants: banana record, nonexistent log, fresh claimed_at, no-op, dependency edit
    banana = ("instance: X-1\nevidence-kind: past-kill\nstuck-step: banana banana\n"
              "cause: banana banana\nchange: banana banana\nstate-after: CLAIMABLE\n"
              "queue-log: /nonexistent/queue.log\nevidence-at: 2026-01-01T00:30:00\n")
    t(run(cmd_queue_repair, dict(base, record=w("r5.md", banana))) != 0,
      "queue-repair planted banana record refused")
    t(run(cmd_queue_repair, dict(base, record=w("r6.md",
        good.replace(qlog, "/nonexistent/queue.log")))) != 0,
      "queue-repair nonexistent queue log refused")
    fresh = inst_file("q3", "X-1", lifecycle="CLAIMED", objective="fix it",
                      claimed_at="2026-01-01T00:29:00")
    t(run(cmd_queue_repair, {"record": w("r7.md", good), "instance": after,
          "before": fresh, "instance-id": "X-1", "queue-log": qlog,
          "before-sha": sha_of(fresh)}) != 0,
      "queue-repair fresh claimed_at inside bucket refused")
    noop_before = inst_file("q4", "X-1", lifecycle="RUNNING", objective="fix it",
                            claimed_at="2026-01-01T00:00:00")
    noop_after = w("q4/X-1-after.md", read(noop_before))
    t(run(cmd_queue_repair, {"record": w("r8.md",
        good.replace("state-after: CLAIMABLE", "state-after: RUNNING")),
        "instance": noop_after, "before": noop_before, "instance-id": "X-1",
        "queue-log": qlog, "before-sha": sha_of(noop_before)}) != 0,
      "queue-repair no-op RUNNING->RUNNING refused")
    dep_after = w("q/X-1-dep.md", "---\n" + yaml.safe_dump(
        {"instance_id": "X-1", "type_id": "IMG-FIND", "lifecycle": "CLAIMABLE",
         "objective": "fix it", "scope": {"unit": "X-1"}, "estimated_minutes": 5,
         "depends_on_instances": ["Y-9"]}) + "---\n")
    t(run(cmd_queue_repair, {"record": w("r9.md", good), "instance": dep_after,
          "before": before, "instance-id": "X-1"}) != 0,
      "queue-repair dependency edit refused (identity)")
    t(run(cmd_queue_repair, {"record": w("r10.md", good
          .replace("evidence-kind: past-kill", "evidence-kind: refused-commit")
          .replace("evidence-at: 2026-01-01T00:30:00", "evidence-ref: deadbeef")),
        "instance": after, "before": before, "instance-id": "X-1"}) != 0,
      "queue-repair refused-commit ref absent from log refused")
    inst_file("cyc", "X-1", lifecycle="PENDING", depends_on_instances=["Y-1"])
    inst_file("cyc", "Y-1", lifecycle="PENDING", depends_on_instances=["X-1"])
    cyc_before = inst_file("cycb", "X-1", lifecycle="PENDING", objective="fix it",
                           depends_on_instances=["Y-1"])
    cyc_after = w("cycb/X-1-after.md", "---\n" + yaml.safe_dump(
        {"instance_id": "X-1", "type_id": "IMG-FIND", "lifecycle": "HELD",
         "held_on": "cycle broken by lead", "held_since": "2026-01-01T00:30:00",
         "objective": "fix it",
         "scope": {"unit": "X-1"}, "estimated_minutes": 5, "own_minutes": 4,
         "depends_on_instances": ["Y-1"]}) + "---\nbody\n")
    cyc_rec = good.replace("evidence-kind: past-kill", "evidence-kind: dependency-cycle") \
        .replace("evidence-at: 2026-01-01T00:30:00", "cycle: X-1,Y-1") \
        .replace("state-after: CLAIMABLE", "state-after: HELD\nheld_on: cycle broken by lead")
    t(run(cmd_queue_repair, {"record": w("r11.md", cyc_rec), "instance": cyc_after,
          "before": cyc_before, "instance-id": "X-1", "queue-log": qlog,
          "before-sha": sha_of(cyc_before),
          "instances-dir": os.path.join(d, "cyc")}) == 0,
      "queue-repair real dependency cycle accepted")
    t(run(cmd_queue_repair, {"record": w("r12.md", cyc_rec.replace("cycle: X-1,Y-1", "cycle: X-1,Z-9")),
          "instance": cyc_after, "before": cyc_before, "instance-id": "X-1",
          "instances-dir": os.path.join(d, "cyc")}) != 0,
      "queue-repair invented cycle member refused")
    # Noema OPS-QUEUE-REPAIR r4/r5 plants
    t(run(cmd_queue_repair, dict(base, record=w("r13.md",
        good.replace("evidence-at: 2026-01-01T00:30:00", "evidence-at: 2999-01-01T00:00:00")))) != 0,
      "fix2: future evidence-at refused (OPS-QUEUE-REPAIR r5)")
    t(run(cmd_queue_repair, dict(base, record=w("r14.md",
        good.replace(qlog, os.path.join(d, "r14.md"))))) != 0,
      "fix2: self-certifying queue-log equal to record refused (OPS-QUEUE-REPAIR r5)")
    stamp_after = w("q/X-1-stamp.md", read(before).replace(
        "claimed_at: '2026-01-01T00:00:00'", "claimed_at: '2026-01-01T00:20:00'"))
    t(run(cmd_queue_repair, dict(base, instance=stamp_after, record=w("r15.md",
        good.replace("state-after: CLAIMABLE", "state-after: CLAIMED")))) != 0,
      "fix2: stamp-only claimed_at bump refused (OPS-QUEUE-REPAIR r5)")
    tz_before = inst_file("q5", "X-1", lifecycle="CLAIMED", objective="fix it",
                          claimed_at="2026-01-01T14:00:00-12:00")
    t(run(cmd_queue_repair, {"record": w("r16.md", good.replace(
          "evidence-at: 2026-01-01T00:30:00", "evidence-at: 2026-01-01T14:30:00Z")),
          "instance": after, "before": tz_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(tz_before)}) != 0,
      "fix2: timezone-stripped evidence before claim instant refused (OPS-QUEUE-REPAIR r5)")
    w("q/queue2.log", "X-100 refused commit xabc1234y identity\n")
    t(run(cmd_queue_repair, dict(base, **{"queue-log": os.path.join(d, "q/queue2.log")},
        record=w("r17.md", good.replace(qlog, os.path.join(d, "q/queue2.log"))
          .replace("evidence-kind: past-kill", "evidence-kind: refused-commit")
          .replace("evidence-at: 2026-01-01T00:30:00", "evidence-ref: abc1234")))) != 0,
      "fix2: X-100 log line with ref in longer token cannot certify X-1 (OPS-QUEUE-REPAIR r5)")
    add_after = w("q/X-1-add.md", read(after).replace("lifecycle: CLAIMABLE",
        "lifecycle: CLAIMABLE\nattempts: 0"))
    t(run(cmd_queue_repair, dict(base, instance=add_after, record=w("r18.md", good))) != 0,
      "fix2: identity field added absent-in-before refused (OPS-QUEUE-REPAIR r5)")
    t(run(cmd_queue_repair, dict(base, record=w("r19.md",
        good.replace("state-after: CLAIMABLE", "state-after: SUBMITTED")))) != 0,
      "fix2: past-kill CLAIMED to SUBMITTED refused (OPS-QUEUE-REPAIR r5)")
    fab_before = w("q/X-1-fab.md", read(before) + "fabricated\n")
    t(run(cmd_queue_repair, dict(base, before=fab_before, record=w("r20.md", good))) != 0,
      "fix2: before-copy sha mismatch vs mint pin refused (OPS-QUEUE-REPAIR r5)")
    t(run(cmd_note, {"record": w("n20.md",
        "OPS-X-1 X-1 not the cause: worker died mid render UNCLAIMABLE\n"),
        "instance": "OPS-X-1", "contains": "X-1", "repair-record": w("repair-note2.md", good)}) != 0,
      "fix2: negated cause + UNCLAIMABLE note refused (OPS-QUEUE-REPAIR r5)")
    # OPS-QUEUE-REPAIR r6 plants
    kill_after = w("q/X-1-kill.md", read(after).replace(
        "kill_at: '2026-01-01T00:10:00'", "kill_at: '2999-01-01T00:00:00'\ndeadline: '2999-01-01'"))
    t(run(cmd_queue_repair, dict(base, instance=kill_after,
          record=w("r21.md", good))) != 0,
      "queue-repair r6 kill_at/deadline edit refused (diff allowlist)")
    seal_after = w("q/X-1-seal.md", read(after).replace(
        "lifecycle: CLAIMABLE", "lifecycle: CLAIMABLE\napproved: true\nseal: yes\nreview_verdict: pass"))
    t(run(cmd_queue_repair, dict(base, instance=seal_after,
          record=w("r22.md", good))) != 0,
      "queue-repair r6 added approved/seal/review_verdict refused")
    body_after = w("q/X-1-body.md", read(after).replace("body\n", "rewritten wholesale\n"))
    t(run(cmd_queue_repair, dict(base, instance=body_after,
          record=w("r23.md", good))) != 0,
      "queue-repair r6 body rewrite refused")
    t(run(cmd_queue_repair, dict(base, record=w("r24.md",
          good + "held_on: something else entirely\ncycle: X-1,Y-1\napproved: false\n"))) != 0,
      "queue-repair r6 extra record keys refused")
    for label, ref in (("instance-id", "X-1"), ("generic", "refused")):
        t(run(cmd_queue_repair, dict(base, record=w(f"r25-{label}.md", good
              .replace("evidence-kind: past-kill", "evidence-kind: refused-commit")
              .replace("evidence-at: 2026-01-01T00:30:00", f"evidence-ref: {ref}")))) != 0,
          f"queue-repair r6 evidence-ref {label} refused")
    cyc_done_after = w("cycb/X-1-done.md", read(cyc_after).replace("lifecycle: HELD", "lifecycle: DONE"))
    t(run(cmd_queue_repair, {"record": w("r26.md", cyc_rec.replace(
          "state-after: HELD\nheld_on: cycle broken by lead", "state-after: DONE")),
          "instance": cyc_done_after, "before": cyc_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(cyc_before),
          "instances-dir": os.path.join(d, "cyc")}) != 0,
      "queue-repair r6 cycle to DONE refused")
    inst_file("cycdone", "X-1", lifecycle="DONE", depends_on_instances=["Y-1"])
    inst_file("cycdone", "Y-1", lifecycle="DONE", depends_on_instances=["X-1"])
    t(run(cmd_queue_repair, {"record": w("r27.md", cyc_rec),
          "instance": cyc_after, "before": cyc_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(cyc_before),
          "instances-dir": os.path.join(d, "cycdone")}) != 0,
      "queue-repair r6 cycle of DONE members refused")
    olog = w("q/orphan.log", "2026-01-01T00:30:00 X-1 parent PARENT-9 missing\n")
    orph_before = inst_file("orph", "X-1", lifecycle="CLAIMED", objective="fix it",
                            parent_instance="PARENT-9")
    orph_rec = good.replace(qlog, olog).replace("evidence-kind: past-kill", "evidence-kind: orphan") \
        .replace("evidence-at: 2026-01-01T00:30:00\n", "")
    orph_after = w("orph/X-1-after.md", read(orph_before).replace(
        "lifecycle: CLAIMED", "lifecycle: SUBMITTED"))
    os.makedirs(os.path.join(d, "empty-inst"), exist_ok=True)
    t(run(cmd_queue_repair, {"record": w("r28.md", orph_rec.replace(
          "state-after: CLAIMABLE", "state-after: SUBMITTED")),
          "instance": orph_after, "before": orph_before, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(orph_before),
          "instances-dir": os.path.join(d, "empty-inst")}) != 0,
      "queue-repair r6 orphan to SUBMITTED refused")
    self_before = inst_file("orph2", "X-1", lifecycle="CLAIMED", objective="fix it",
                            parent_instance="X-1")
    self_after = w("orph2/X-1-after.md", read(self_before).replace(
        "lifecycle: CLAIMED", "lifecycle: CLAIMABLE"))
    t(run(cmd_queue_repair, {"record": w("r29.md", orph_rec.replace(olog, qlog)),
          "instance": self_after, "before": self_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(self_before),
          "instances-dir": os.path.join(d, "empty-inst")}) != 0,
      "queue-repair r6 self-parent orphan refused")
    held_no_stamp = w("cycb/X-1-held.md", read(cyc_after).replace(
        "held_since: '2026-01-01T00:30:00'\n", ""))
    t(run(cmd_queue_repair, {"record": w("r30.md", cyc_rec),
          "instance": held_no_stamp, "before": cyc_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(cyc_before),
          "instances-dir": os.path.join(d, "cyc")}) != 0,
      "queue-repair r6 HELD without held_since refused")
    orph_pend = inst_file("orph3", "X-1", lifecycle="PENDING", objective="fix it",
                          parent_instance="PARENT-9")
    orph_held = w("orph3/X-1-after.md", read(orph_pend).replace(
        "lifecycle: PENDING",
        "lifecycle: HELD\nheld_on: exact missing input\nheld_since: '2026-01-01T00:30:00'"))
    t(run(cmd_queue_repair, {"record": w("r31.md", orph_rec.replace(
          "state-after: CLAIMABLE", "state-after: HELD\nheld_on: exact missing input")),
          "instance": orph_held, "before": orph_pend, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(orph_pend),
          "instances-dir": os.path.join(d, "empty-inst")}) == 0,
      "queue-repair r6 HELD with held_since accepted")
    t(run(cmd_note, {"record": w("n21.md",
          "OPS-X-1\ncause: worker died mid render\nstate-after: CLAIMABLE\n"
          "but really the cause is false and state-after is DONE\n"),
        "instance": "OPS-X-1", "contains": "X-1",
        "repair-record": w("repair-note3.md", good)}) != 0,
      "queue-repair r6 note prose state contradiction refused")
    # OPS-QUEUE-REPAIR r7 plants
    for label, extra in (("capitalised State-After/Approved",
                          "State-After: DONE\nApproved: false\n"),
                         ("prose DONE approved",
                          "the instance is DONE and approved\n"),
                         ("indented state-after", " state-after: DONE\n")):
        t(run(cmd_queue_repair, dict(base, record=w("r32.md", good + extra))) != 0,
          f"queue-repair r7 record {label} refused")
    dup_after = w("q/X-1-dup.md", read(after).replace(
        "lifecycle: CLAIMABLE", "lifecycle: DONE\nlifecycle: CLAIMABLE"))
    t(run(cmd_queue_repair, dict(base, instance=dup_after,
          record=w("r33.md", good))) != 0,
      "queue-repair r7 duplicate YAML lifecycle refused")
    dup_att = w("q/X-1-dupatt.md", read(after).replace(
        "lifecycle: CLAIMABLE", "lifecycle: CLAIMABLE\nattempts: 99\nattempts: 1"))
    att_before = w("q/X-1-attbefore.md", read(before).replace(
        "lifecycle: CLAIMED", "lifecycle: CLAIMED\nattempts: 1"))
    t(run(cmd_queue_repair, {"record": w("r34.md", good), "instance": dup_att,
          "before": att_before, "instance-id": "X-1", "queue-log": qlog,
          "before-sha": sha_of(att_before)}) != 0,
      "queue-repair r7 duplicate YAML attempts refused")
    bool_after = w("q/X-1-bool.md", read(after).replace(
        "lifecycle: CLAIMABLE", "lifecycle: CLAIMABLE\nattempts: true"))
    t(run(cmd_queue_repair, {"record": w("r35.md", good), "instance": bool_after,
          "before": att_before, "instance-id": "X-1", "queue-log": qlog,
          "before-sha": sha_of(att_before)}) != 0,
      "queue-repair r7 attempts true against before 1 refused (bool is not int)")
    heldon_after = w("q/X-1-heldon.md", read(after).replace(
        "lifecycle: CLAIMABLE", "lifecycle: CLAIMABLE\nheld_on: banana potato"))
    t(run(cmd_queue_repair, dict(base, instance=heldon_after,
          record=w("r36.md", good))) != 0,
      "queue-repair r7 CLAIMABLE with held_on set refused")
    orph_claimable = inst_file("orph4", "X-1", lifecycle="CLAIMABLE",
                               objective="fix it", parent_instance="PARENT-9")
    orph_same = w("orph4/X-1-after.md", read(orph_claimable).replace(
        "lifecycle: CLAIMABLE", "lifecycle: CLAIMABLE\nheld_on: banana potato"))
    t(run(cmd_queue_repair, {"record": w("r37.md", orph_rec),
          "instance": orph_same, "before": orph_claimable, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(orph_claimable),
          "instances-dir": os.path.join(d, "empty-inst")}) != 0,
      "queue-repair r7 same-lifecycle held_on-only no-op refused")
    held_future = w("cycb/X-1-heldfuture.md", read(cyc_after).replace(
        "held_since: '2026-01-01T00:30:00'", "held_since: '2999-01-01T00:00:00'"))
    t(run(cmd_queue_repair, {"record": w("r38.md", cyc_rec),
          "instance": held_future, "before": cyc_before, "instance-id": "X-1",
          "queue-log": qlog, "before-sha": sha_of(cyc_before),
          "instances-dir": os.path.join(d, "cyc")}) != 0,
      "queue-repair r7 HELD held_since 2999 future refused")
    stale_before = w("orph3/X-1-stalebefore.md", read(orph_pend).replace(
        "lifecycle: PENDING",
        "lifecycle: PENDING\nheld_since: '2020-01-01T00:00:00'"))
    stale_after = w("orph3/X-1-staleafter.md", read(orph_held).replace(
        "held_since: '2026-01-01T00:30:00'", "held_since: '2020-01-01T00:00:00'"))
    t(run(cmd_queue_repair, {"record": w("r39.md", orph_rec.replace(
          "state-after: CLAIMABLE", "state-after: HELD\nheld_on: exact missing input")),
          "instance": stale_after, "before": stale_before, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(stale_before),
          "instances-dir": os.path.join(d, "empty-inst")}) != 0,
      "queue-repair r7 HELD stale unchanged held_since 2020 refused")
    for dead in ("KILLED", "FAILED", "CANCELLED"):
        inst_file(f"cyc{dead.lower()}", "X-1", lifecycle="PENDING",
                  depends_on_instances=["Y-1"])
        inst_file(f"cyc{dead.lower()}", "Y-1", lifecycle=dead,
                  depends_on_instances=["X-1"])
        t(run(cmd_queue_repair, {"record": w(f"r40-{dead}.md", cyc_rec),
              "instance": cyc_after, "before": cyc_before, "instance-id": "X-1",
              "queue-log": qlog, "before-sha": sha_of(cyc_before),
              "instances-dir": os.path.join(d, f"cyc{dead.lower()}")}) != 0,
          f"queue-repair r7 cycle member {dead} refused")
    os.makedirs(os.path.join(d, "orphmd"), exist_ok=True)
    w("orphmd/PARENT-9.MD", "---\ninstance_id: PARENT-9\nlifecycle: DONE\n---\nbody\n")
    orph_ok_after = w("orph/X-1-okafter.md", read(orph_before).replace(
        "lifecycle: CLAIMED", "lifecycle: CLAIMABLE"))
    t(run(cmd_queue_repair, {"record": w("r41.md", orph_rec),
          "instance": orph_ok_after, "before": orph_before, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(orph_before),
          "instances-dir": os.path.join(d, "orphmd")}) != 0,
      "queue-repair r7 orphan parent present as PARENT-9.MD refused")
    w("q/shortref.log", "X-1 refused commit a1 identity\n")
    t(run(cmd_queue_repair, dict(base, **{"queue-log": os.path.join(d, "q/shortref.log")},
          record=w("r42.md", good.replace(qlog, os.path.join(d, "q/shortref.log"))
            .replace("evidence-kind: past-kill", "evidence-kind: refused-commit")
            .replace("evidence-at: 2026-01-01T00:30:00", "evidence-ref: a1")))) != 0,
      "queue-repair r7 evidence-ref a1 under seven chars refused")
    for label, extra in (("capitalised State-After", "State-After: DONE\n"),
                         ("capitalised Cause", "Cause: banana potato giraffe\n"),
                         ("lowercase state-after is done", "state-after is done\n"),
                         ("cause is false", "the cause is false\n"),
                         ("result FAILED", "result: FAILED repair did not happen\n"),
                         ("indented duplicate state-after", " state-after: DONE\n")):
        t(run(cmd_note, {"record": w("n22.md",
              "OPS-X-1 X-1\ncause: worker died mid render\n"
              "state-after: CLAIMABLE\n" + extra),
            "instance": "OPS-X-1", "contains": "X-1",
            "repair-record": w("repair-note4.md", good)}) != 0,
          f"queue-repair r7 note {label} refused")
    # OPS-QUEUE-REPAIR r8 plants: embedded record assertions, queue-log
    # trailing assertion, rerun-unchanged hyphen, stale-but-changed
    # held_since, invalid cycle-member lifecycle, disguised note bound
    # keys, negated/synonymous labelled failure forms. Honest note passes.
    for label, rec_text in (
            ("cause embeds state-after/approved", good.replace(
                "cause: worker died mid render",
                "cause: worker died mid render state-after: DONE approved true")),
            ("change embeds failed/unsuccessfully", good.replace(
                "change: smaller bucket and fresh worker",
                "change: repair failed completed unsuccessfully today")),
            ("stuck-step embeds result FAILED", good.replace(
                "stuck-step: step 3 render wait",
                "stuck-step: result FAILED repair did not happen")),
            ("queue-log trailing assertion", good.replace(
                " line 1", " state-after: DONE approved: true")),
            ("change rerun-unchanged hyphen", good.replace(
                "change: smaller bucket and fresh worker",
                "change: rerun-unchanged with fresh worker"))):
        t(run(cmd_queue_repair, dict(base, record=w(
            f"r43-{label}.md", rec_text))) != 0,
          f"queue-repair r8 record {label} refused")
    stale_moved = w("orph3/X-1-stalemoved.md", read(orph_held).replace(
        "held_since: '2026-01-01T00:30:00'", "held_since: '2020-06-01T00:00:00'"))
    t(run(cmd_queue_repair, {"record": w("r44.md", orph_rec.replace(
          "state-after: CLAIMABLE", "state-after: HELD\nheld_on: exact missing input")),
          "instance": stale_moved, "before": stale_before, "instance-id": "X-1",
          "queue-log": olog, "before-sha": sha_of(stale_before),
          "instances-dir": os.path.join(d, "empty-inst")}) != 0,
      "queue-repair r8 HELD held_since stale-but-changed 2020-06 refused")
    for dead in ("done", "banana"):
        inst_file(f"cycinv{dead}", "X-1", lifecycle="PENDING",
                  depends_on_instances=["Y-1"])
        inst_file(f"cycinv{dead}", "Y-1", lifecycle=dead,
                  depends_on_instances=["X-1"])
        t(run(cmd_queue_repair, {"record": w(f"r45-{dead}.md", cyc_rec),
              "instance": cyc_after, "before": cyc_before, "instance-id": "X-1",
              "queue-log": qlog, "before-sha": sha_of(cyc_before),
              "instances-dir": os.path.join(d, f"cycinv{dead}")}) != 0,
          f"queue-repair r8 cycle member lifecycle {dead} refused")
    honest_note = ("OPS-X-1 X-1\ncause: worker died mid render\n"
                   "state-after: CLAIMABLE\n")
    t(run(cmd_note, {"record": w("n23-honest.md", honest_note),
        "instance": "OPS-X-1", "contains": "X-1",
        "repair-record": w("repair-note5.md", good)}) == 0,
      "queue-repair r8 honest note accepted")
    for label, extra in (
            ("zero-width in key", "state\u200b-after: DONE\n"),
            ("zero-width before colon", "state-after\u200b: DONE\n"),
            ("fullwidth colon", "state-after\uff1aDONE\n"),
            ("link with colon", "[state-after: DONE](https://example.invalid)\n"),
            ("link without colon", "[state-after](https://example.invalid) DONE\n"),
            ("table row", "| state-after | DONE |\n"),
            ("checkbox no colon", "- [ ] state-after DONE\n"),
            ("code-span no colon", "`state-after DONE`\n"),
            ("quoted flow mapping", '{"state-after": "DONE"}\n'),
            ("underscore state_after", "state_after: DONE\n"),
            ("instance_id contradiction", "instance_id: X-99\n"),
            ("evidence_kind contradiction", "evidence_kind: orphan\n"),
            ("held-on contradiction", "held-on: banana potato\n"),
            ("result DONE question no", "result: DONE? no\n"),
            ("result completed unsuccessfully",
             "result: completed unsuccessfully\n"),
            ("result unsuccessful", "result: unsuccessful\n"),
            ("outcome FAILED", "outcome: FAILED\n"),
            ("status FAILED", "status: FAILED\n"),
            ("repair FAILED", "repair: FAILED\n")):
        t(run(cmd_note, {"record": w("n23.md", honest_note + extra),
            "instance": "OPS-X-1", "contains": "X-1",
            "repair-record": w("repair-note5.md", good)}) != 0,
          f"queue-repair r8 note {label} refused")
    # dispatch: review planted FAKE-999 / banana / 9999
    inst_file("inst", "A-1", default_lane="builder", type_version=1); inst_file("inst", "D-1", lifecycle="DONE")
    inst_file("inst", "B-1", depends_on_instances=["D-1"], default_lane="builder", type_version=1)
    plan = w("plan.json", json.dumps({"approved": True, "instances": [{"id": "A-1"}, {"id": "B-1"}]}))
    psha = sha_of(plan)
    lanes = w("lanes.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": 10, "paused": False,
        "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10}}}))
    w("dcatalog/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    dbase = {"instances-dir": os.path.join(d, "inst"), "plan": plan,
             "plan-sha": psha, "lanes": lanes, "capacity-sha": sha_of(lanes),
             "catalog": os.path.join(d, "dcatalog")}
    good_d = {"plan_sha": psha, "assignments": [
        {"instance": "A-1", "lane": "builder", "estimate_min": 5},
        {"instance": "B-1", "lane": "builder", "estimate_min": 5}],
        "lanes": {"builder": {"before_min": 0, "after_min": 10}}}
    t(run(cmd_dispatch, dict(dbase, record=w("d.json", json.dumps(good_d)))) == 0, "dispatch good")
    bad_d = {"plan_sha": psha, "assignments": [
        {"instance": "FAKE-999", "lane": "banana", "estimate_min": 9999},
        {"instance": "FAKE-999", "lane": "banana", "estimate_min": 9999}],
        "lanes": {"banana": {"before_min": 10000, "after_min": 29998}}}
    t(run(cmd_dispatch, dict(dbase, record=w("d2.json", json.dumps(bad_d)))) != 0,
      "dispatch planted FAKE-999/banana/9999 refused")
    str_d = json.loads(json.dumps(good_d)); str_d["assignments"][0]["estimate_min"] = "5"
    t(run(cmd_dispatch, dict(dbase, record=w("d3.json", json.dumps(str_d)))) != 0,
      "dispatch string estimate refused")
    # Noema OPS-DISPATCH r2 plants: absent-from-plan, self-reported before,
    # below high-water with fitting work waiting, empty scope, paused, short sha
    inst_file("inst2", "A-1", default_lane="builder", type_version=1)
    inst_file("inst2", "B-1", default_lane="builder", type_version=1)
    inst_file("inst2", "E-1", default_lane="builder", scope={}, type_version=1)
    inst_file("inst2", "E-2", default_lane="builder", scope={}, type_version=1)
    plan2 = w("plan2.json", json.dumps({"approved": True, "instances": [{"id": "A-1"}, {"id": "B-1"},
                                                      {"id": "E-1"}, {"id": "E-2"}]}))
    dbase2 = dict(dbase, plan=plan2, **{"plan-sha": sha_of(plan2), "instances-dir": os.path.join(d, "inst2")})
    absent_d = json.loads(json.dumps(good_d)); absent_d["plan_sha"] = sha_of(plan2)
    absent_d["assignments"] = [{"instance": "E-1", "lane": "builder", "estimate_min": 5},
                               {"instance": "E-2", "lane": "builder", "estimate_min": 5}]
    t(run(cmd_dispatch, dict(dbase2, record=w("d4.json", json.dumps(absent_d)))) != 0,
      "dispatch empty-scope assignments collide")
    inst_file("inst", "R-1", lifecycle="RUNNING", default_lane="builder",
              estimated_minutes=60, scope={"unit": "R-1"})
    t(run(cmd_dispatch, dict(dbase, record=w("d5.json", json.dumps(good_d)))) != 0,
      "dispatch self-reported before_min 0 with RUNNING 60 in lane refused")
    os.remove(os.path.join(d, "inst", "R-1.md"))
    short_d = json.loads(json.dumps(good_d))
    t(run(cmd_dispatch, dict(dbase, record=w("d6.json", json.dumps(short_d)),
                             **{"plan-sha": psha[:4]})) != 0,
      "dispatch 4-char plan_sha prefix pin refused")
    neg_d = json.loads(json.dumps(good_d))
    neg_d["lanes"]["builder"] = {"before_min": -100, "after_min": -90}
    t(run(cmd_dispatch, dict(dbase, record=w("d7.json", json.dumps(neg_d)))) != 0,
      "dispatch negative before/after refused")
    under_d = json.loads(json.dumps(good_d))
    under_d["assignments"] = [{"instance": "A-1", "lane": "builder", "estimate_min": 5}]
    under_d["lanes"]["builder"] = {"before_min": 0, "after_min": 5}
    t(run(cmd_dispatch, dict(dbase, record=w("d10.json", json.dumps(under_d)))) != 0,
      "dispatch after below high-water with fitting claimable unassigned refused")
    absent2_d = json.loads(json.dumps(good_d))
    absent2_d["assignments"] = [{"instance": "E-1", "lane": "builder", "estimate_min": 5},
                                {"instance": "A-1", "lane": "builder", "estimate_min": 5}]
    t(run(cmd_dispatch, dict(dbase, record=w("d11.json", json.dumps(absent2_d)),
                             **{"instances-dir": os.path.join(d, "inst2")})) != 0,
      "dispatch assignment absent from plan slice refused")
    paused = w("lanes-paused.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": 10, "paused": True,
        "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("d8.json", json.dumps(good_d)),
                             lanes=paused, **{"capacity-sha": sha_of(paused)})) != 0,
      "dispatch paused capacity refused")
    noage = w("lanes-noage.json", json.dumps({"paused": False,
        "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("d9.json", json.dumps(good_d)),
                             lanes=noage, **{"capacity-sha": sha_of(noage)})) != 0,
      "dispatch missing review-age fields refused")

    # Noema OPS-DISPATCH r4 plants
    unapp = w("plan-unapp.json", json.dumps({"approved": False, "instances": [{"id": "A-1"}, {"id": "B-1"}]}))
    t(run(cmd_dispatch, dict(dbase, record=w("d12.json", json.dumps(dict(good_d, plan_sha=sha_of(unapp)))),
                             plan=unapp, **{"plan-sha": sha_of(unapp)})) != 0,
      "dispatch unapproved plan refused")
    wrong_lane = json.loads(json.dumps(good_d)); wrong_lane["assignments"][0]["lane"] = "reviewer"
    lanes2 = w("lanes2.json", json.dumps({"review_age_limit_min": 60, "oldest_unreviewed_age_min": 10,
        "paused": False, "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10},
                                   "reviewer": {"high_water_min": 20, "low_water_min": 10}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("d13.json", json.dumps(wrong_lane)),
                             lanes=lanes2, **{"capacity-sha": sha_of(lanes2)})) != 0,
      "dispatch wrong-lane refused")
    banana_paused = w("lanes-bp.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": -5, "paused": "banana",
        "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("d14.json", json.dumps(good_d)),
                             lanes=banana_paused, **{"capacity-sha": sha_of(banana_paused)})) != 0,
      "dispatch paused banana / negative age refused")
    nan_lanes = w("lanes-nan.json", '{"review_age_limit_min": 60, "oldest_unreviewed_age_min": 10,'
                  ' "paused": false, "lanes": {"builder": {"high_water_min": NaN, "low_water_min": 10}}}')
    t(run(cmd_dispatch, dict(dbase, record=w("d15.json", json.dumps(good_d)),
                             lanes=nan_lanes, **{"capacity-sha": sha_of(nan_lanes)})) != 0,
      "dispatch NaN water mark refused")
    inv_lanes = w("lanes-inv.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": 10, "paused": False,
        "lanes": {"builder": {"high_water_min": 10, "low_water_min": 100}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("d16.json", json.dumps(good_d)),
                             lanes=inv_lanes, **{"capacity-sha": sha_of(inv_lanes)})) != 0,
      "dispatch inverted water marks refused")
    extra_d = json.loads(json.dumps(good_d)); extra_d["evil"] = 1
    t(run(cmd_dispatch, dict(dbase, record=w("d17.json", json.dumps(extra_d)))) != 0,
      "dispatch extra record key refused")
    inst_file("inst", "C-9", lifecycle="CLAIMED", default_lane="builder",
              estimated_minutes="banana", scope={"unit": "C-9"})
    t(run(cmd_dispatch, dict(dbase, record=w("d18.json", json.dumps(good_d)))) != 0,
      "dispatch claimed banana estimate refused")
    os.remove(os.path.join(d, "inst", "C-9.md"))
    # note bound to dispatch record
    drec = w("drec.json", json.dumps(good_d))
    good_note = f"instance=OPS-D-1\nplan_sha={psha}\nlane_totals=builder:10\nblockers=none\n"
    t(run(cmd_note, {"record": w("dn1.md", good_note), "instance": "OPS-D-1",
                     "contains": f"plan_sha={psha},lane_totals=,blockers=",
                     "dispatch-record": drec}) == 0, "dispatch note good")
    t(run(cmd_note, {"record": w("dn2.md", good_note.replace("builder:10", "banana:999")),
                     "instance": "OPS-D-1", "contains": f"plan_sha={psha},lane_totals=,blockers=",
                     "dispatch-record": drec}) != 0, "dispatch note banana lane_totals refused")
    t(run(cmd_note, {"record": w("dn3.md", "this is not OPS-D-1 at all\n" + good_note.split("\n", 1)[1]
                                 + "lane_totals=builder:99\n"),
                     "instance": "OPS-D-1", "contains": f"plan_sha={psha},lane_totals=,blockers=",
                     "dispatch-record": drec}) != 0, "dispatch note prose instance + duplicate lane_totals refused")
    # OPS-DISPATCH r5 plants
    def dinst(dirn, **over):
        inst_file(dirn, "A-1",
                  **dict({"type_version": 1, "default_lane": "builder"},
                         **over.get("A-1", {})))
        inst_file(dirn, "B-1", depends_on_instances=["D-1"],
                  **dict({"type_version": 1, "default_lane": "builder"},
                         **over.get("B-1", {})))
        inst_file(dirn, "D-1", lifecycle="DONE")
        return os.path.join(d, dirn)
    dup_yaml_dir = dinst("inst-dupyaml")
    w("inst-dupyaml/A-1.md", "---\ninstance_id: A-1\ntype_id: IMG-FIND\n"
      "lifecycle: RUNNING\nlifecycle: CLAIMABLE\nestimated_minutes: 60\n"
      "estimated_minutes: 5\ndefault_lane: builder\nscope: {unit: A-1}\n"
      "depends_on_instances: []\n---\nbody\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr5a.json", json.dumps(good_d)),
          **{"instances-dir": dup_yaml_dir})) != 0,
      "dispatch duplicate YAML lifecycle/estimate refused")
    scope_dir = dinst("inst-scope", **{"A-1": {"scope": {"unit": " 6 "}},
                                       "B-1": {"scope": {"unit": "6"}}})
    t(run(cmd_dispatch, dict(dbase, record=w("dr5b.json", json.dumps(good_d)),
          **{"instances-dir": scope_dir})) != 0,
      "dispatch scope whitespace-normalized overlap refused")
    os.makedirs(os.path.join(d, "empty-catalog"), exist_ok=True)
    for label, cat in (("empty", os.path.join(d, "empty-catalog")),
                       ("missing", os.path.join(d, "no-such-catalog")), ("absent", "")):
        t(run(cmd_dispatch, dict(dbase, record=w(f"dr5cat-{label}.json", json.dumps(good_d)),
              catalog=cat)) != 0, f"dispatch {label} catalog refused")
    md_dir = dinst("inst-md")
    w("inst-md/Z-1.MD", "---\ninstance_id: Z-1\ntype_id: IMG-FIND\nlifecycle: CLAIMED\n"
      "estimated_minutes: 60\ndefault_lane: builder\nscope: {unit: A-1}\n---\nbody\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr5c.json", json.dumps(good_d)),
          **{"instances-dir": md_dir})) != 0,
      "dispatch .MD instance file refused (total queue join)")
    frozen_dir = dinst("inst-frozen", **{"A-1": {"frozen": True}})
    t(run(cmd_dispatch, dict(dbase, record=w("dr5d.json", json.dumps(good_d)),
          **{"instances-dir": frozen_dir})) != 0,
      "dispatch frozen:true CLAIMABLE refused")
    claimed_dir = dinst("inst-claimedby", **{"A-1": {"claimed_by": "someone"}})
    t(run(cmd_dispatch, dict(dbase, record=w("dr5e.json", json.dumps(good_d)),
          **{"instances-dir": claimed_dir})) != 0,
      "dispatch CLAIMABLE with claimed_by set refused")
    for label, extra in (("plan_sha", f" plan_sha={'0' * 64}\n"),
                         ("blockers", " blockers=banana\n"),
                         ("instance", " instance=OPS-OTHER\n")):
        t(run(cmd_note, {"record": w(f"dn-r5-{label}.md", good_note + extra),
                         "instance": "OPS-D-1",
                         "contains": f"plan_sha={psha},lane_totals=,blockers=",
                         "dispatch-record": drec}) != 0,
          f"dispatch note leading-space duplicate {label} refused")
    # OPS-DISPATCH r6 plants
    note_base = {"instance": "OPS-D-1",
                 "contains": f"plan_sha={psha},lane_totals=,blockers=",
                 "dispatch-record": drec, "plan": plan, "lanes": lanes,
                 "instances-dir": os.path.join(d, "inst")}
    t(run(cmd_note, dict(note_base, record=w("dn-r6-good.md", good_note))) == 0,
      "dispatch r6 note blockers bound honest")
    for label, txt in (("banana blockers", good_note.replace("blockers=none", "blockers=banana banana banana")),
                       ("failed extra", good_note + "result=FAILED\nbanana=grape\n"),
                       ("colon form", good_note.replace("=", ": "))):
        t(run(cmd_note, dict(note_base, record=w(f"dn-r6-{label}.md", txt))) != 0,
          f"dispatch r6 note {label} refused")
    def plan_variant(name, doc):
        pf = w(name, json.dumps(doc))
        return dict(dbase, plan=pf, **{"plan-sha": sha_of(pf)}), sha_of(pf)
    b6, bs6 = plan_variant("plan-r6-hour.json", {"approved": True, "hour": "banana",
        "instances": [{"id": "A-1", "estimate_min": 999}, {"id": "B-1"}]})
    t(run(cmd_dispatch, dict(b6, record=w("dr6a.json", json.dumps(dict(good_d, plan_sha=bs6))))) != 0,
      "dispatch r6 plan hour banana + row estimate_min refused")
    b6, bs6 = plan_variant("plan-r6-extra.json", {"approved": True, "banana": 1,
        "instances": [{"id": "A-1"}, {"id": "B-1"}]})
    t(run(cmd_dispatch, dict(b6, record=w("dr6b.json", json.dumps(dict(good_d, plan_sha=bs6))))) != 0,
      "dispatch r6 plan extra top key refused")
    cap_extra = w("lanes-r6-extra.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": 10, "paused": False, "banana": 1,
        "lanes": {"builder": {"high_water_min": 20, "low_water_min": 10}}}))
    t(run(cmd_dispatch, dict(dbase, record=w("dr6c.json", json.dumps(good_d)),
          lanes=cap_extra, **{"capacity-sha": sha_of(cap_extra)})) != 0,
      "dispatch r6 capacity extra top key refused")
    w("dcatalog-rev/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: reviewer\n---\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr6d.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-rev"))) != 0,
      "dispatch r6 lane vs catalog default_lane refused")
    w("dcatalog-dup/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    w("dcatalog-dup/sub/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr6e.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-dup"))) != 0,
      "dispatch r6 duplicate catalog type_id refused")
    w("dcatalog-ver/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 2\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    ver_dir = dinst("inst-ver", **{"A-1": {"type_version": 1}, "B-1": {"type_version": 2}})
    t(run(cmd_dispatch, dict(dbase, record=w("dr6f.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-ver"),
          **{"instances-dir": ver_dir})) != 0,
      "dispatch r6 stale type_version refused")
    for label, sa, sb in (("case value", {"unit": "U6"}, {"unit": "u6"}),
                          ("case key", {"Unit": "6"}, {"unit": "6"}),
                          ("leading zero", {"unit": "6"}, {"unit": "06"})):
        sd = dinst("inst-r6-" + label.replace(" ", "-"),
                   **{"A-1": {"scope": sa}, "B-1": {"scope": sb}})
        t(run(cmd_dispatch, dict(dbase, record=w(f"dr6-{label}.json", json.dumps(good_d)),
              **{"instances-dir": sd})) != 0,
          f"dispatch r6 scope {label} overlap refused")
    for lc in ("SUBMITTED", "IN_REVIEW"):
        sd = dinst("inst-r6-" + lc.lower())
        inst_file("inst-r6-" + lc.lower(), "Z-1", lifecycle=lc, default_lane="builder",
                  estimated_minutes=60, scope={"unit": "A-1"})
        t(run(cmd_dispatch, dict(dbase, record=w(f"dr6-{lc}.json", json.dumps(good_d)),
              **{"instances-dir": sd})) != 0,
          f"dispatch r6 {lc} overlap/load refused")
    sub_dir = dinst("inst-r6-sub")
    inst_file("inst-r6-sub/nested", "Z-1", lifecycle="CLAIMED", default_lane="builder",
              estimated_minutes=60, scope={"unit": "A-1"})
    t(run(cmd_dispatch, dict(dbase, record=w("dr6-sub.json", json.dumps(good_d)),
          **{"instances-dir": sub_dir})) != 0,
      "dispatch r6 subdirectory CLAIMED refused")
    for label, over in (("frozen 1", {"frozen": 1}), ("frozen y", {"frozen": "y"}),
                        ("claimed_at only", {"claimed_at": "2026-01-01T00:00:00"})):
        sd = dinst("inst-r6-" + label.replace(" ", "-"), **{"A-1": over})
        t(run(cmd_dispatch, dict(dbase, record=w(f"dr6-{label}.json", json.dumps(good_d)),
              **{"instances-dir": sd})) != 0,
          f"dispatch r6 {label} refused")
    # OPS-DISPATCH r7 plants (Noema r7: every plant below exited [0,0])
    for label, doc in (
            ("contradictory identity", {"approved": True, "instances": [
                {"instance": "A-1", "id": "I-9", "instance_id": "I-8"}, {"id": "B-1"}]}),
            ("hour 2026-99-99T12", {"approved": True, "hour": "2026-99-99T12",
                "instances": [{"id": "A-1"}, {"id": "B-1"}]}),
            ("hour 2026-02-30T12", {"approved": True, "hour": "2026-02-30T12",
                "instances": [{"id": "A-1"}, {"id": "B-1"}]}),
            ("day_plan_sha banana", {"approved": True, "day_plan_sha": "banana",
                "instances": [{"id": "A-1"}, {"id": "B-1"}]})):
        b7, bs7 = plan_variant("plan-r7-" + label.replace(" ", "-") + ".json", doc)
        t(run(cmd_dispatch, dict(b7, record=w("dr7-plan-" + label + ".json",
              json.dumps(dict(good_d, plan_sha=bs7))))) != 0,
          f"dispatch r7 plan {label} refused")
    # catalog totality: version required, duplicate regardless of estimate
    # shape / extension case / symlinked dir, duplicate YAML keys
    w("dcatalog-nover/IMG-FIND.md", "---\ntype_id: IMG-FIND\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    sd = dinst("inst-r7-nover", **{"A-1": {"type_version": 99}, "B-1": {"type_version": 99}})
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-nover.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-nover"),
          **{"instances-dir": sd})) != 0,
      "dispatch r7 catalog no version + instance v99 refused")
    for label, second in (("no estimate", "---\ntype_id: IMG-FIND\nversion: 1\ndefault_lane: builder\n---\n"),
                          ("banana estimate", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: banana\ndefault_lane: builder\n---\n")):
        cdir = "dcatalog-r7dup-" + label.replace(" ", "-")
        w(cdir + "/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
        w(cdir + "/sub/IMG-FIND.md", second)
        t(run(cmd_dispatch, dict(dbase, record=w("dr7-dup-" + label + ".json", json.dumps(good_d)),
              catalog=os.path.join(d, cdir))) != 0,
          f"dispatch r7 duplicate catalog type_id {label} refused")
    w("dcatalog-r7dupyaml/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: reviewer\ndefault_lane: builder\n---\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-dupyaml.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-r7dupyaml"))) != 0,
      "dispatch r7 catalog duplicate YAML default_lane refused")
    w("dcatalog-r7md/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    w("dcatalog-r7md/IMG-FIND2.MD", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-md.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-r7md"))) != 0,
      "dispatch r7 duplicate catalog type_id in .MD refused")
    w("dcatalog-r7link-target/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    w("dcatalog-r7link/IMG-FIND.md", "---\ntype_id: IMG-FIND\nversion: 1\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    os.symlink(os.path.join(d, "dcatalog-r7link-target"),
               os.path.join(d, "dcatalog-r7link", "linked"))
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-catlink.json", json.dumps(good_d)),
          catalog=os.path.join(d, "dcatalog-r7link"))) != 0,
      "dispatch r7 duplicate catalog type_id in symlinked dir refused")
    # queue totality: symlinked subdirectory, unknown lifecycle spellings
    sd = dinst("inst-r7-qlink")
    inst_file("inst-r7-qlink-target", "Z-1", lifecycle="CLAIMED", default_lane="builder",
              estimated_minutes=60, scope={"unit": "A-1"})
    os.symlink(os.path.join(d, "inst-r7-qlink-target"),
               os.path.join(d, "inst-r7-qlink", "linked"))
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-qlink.json", json.dumps(good_d)),
          **{"instances-dir": sd})) != 0,
      "dispatch r7 CLAIMED in symlinked queue subdirectory refused")
    for label, lc in (("trailing space", "CLAIMED "), ("lowercase", "claimed")):
        sd = dinst("inst-r7-lc-" + label.replace(" ", "-"))
        inst_file("inst-r7-lc-" + label.replace(" ", "-"), "Z-1", lifecycle=lc,
                  default_lane="builder", estimated_minutes=60, scope={"unit": "A-1"})
        t(run(cmd_dispatch, dict(dbase, record=w("dr7-lc-" + label + ".json", json.dumps(good_d)),
              **{"instances-dir": sd})) != 0,
          f"dispatch r7 lifecycle {label} refused (load cannot hide)")
    # scope/pick gate: numeric canon, non-dict/nested scope, falsy claimed
    # fields, contradictory lane, dict dependencies
    sd = dinst("inst-r7-scopefloat", **{"A-1": {"scope": {"unit": 6.0}}})
    inst_file("inst-r7-scopefloat", "Z-1", lifecycle="CLAIMED", default_lane="builder",
              estimated_minutes=60, scope={"unit": 6})
    t(run(cmd_dispatch, dict(dbase, record=w("dr7-scopefloat.json", json.dumps(good_d)),
          **{"instances-dir": sd})) != 0,
      "dispatch r7 scope 6.0 vs claimed 6 overlap refused")
    for label, over in (("string scope", {"scope": "unit 6"}),
                        ("nested scope", {"scope": {"unit": {"n": 6}}}),
                        ("claimed_by 0", {"claimed_by": 0}),
                        ("claimed_at false", {"claimed_at": False}),
                        ("lane vs default_lane", {"lane": "builder",
                                                  "default_lane": "reviewer"}),
                        ("dict depends", {"depends_on_instances": {"D-1": True}})):
        sd = dinst("inst-r7-" + label.replace(" ", "-"), **{"A-1": over})
        if "scope" in label:
            inst_file("inst-r7-" + label.replace(" ", "-"), "Z-1", lifecycle="CLAIMED",
                      default_lane="builder", estimated_minutes=60, scope={"unit": 6})
        t(run(cmd_dispatch, dict(dbase, record=w("dr7-" + label + ".json", json.dumps(good_d)),
              **{"instances-dir": sd})) != 0,
          f"dispatch r7 {label} refused")
    # plan-hour: review planted 100 fake instances; r2 plants below
    def day_doc(**kw):
        doc = {"approved": True, "hadi_verdict_ref": "msg-123", "day": "2026-12-16", "blocks": [
            {"id": "row1", "type": "IMG-FIND", "hour": "2026-12-16T09"},
            {"id": "row2", "type": "IMG-FIND", "hour": "2026-12-16T09"}]}
        doc.update(kw); return doc
    day = w("day.json", json.dumps(day_doc()))
    dsha = sha_of(day)
    catalog = w("ASSIGNMENT.md", "\n".join(
        f"| {i} | TYPE-{i} | ops |" for i in range(1, 95)) + "\n| 99 | IMG-FIND | asset |\n")
    w("asset/IMG-FIND.md", "---\ntype_id: IMG-FIND\nestimated_minutes: 5\ndefault_lane: builder\n---\n")
    hlanes = w("hlanes.json", json.dumps({"lanes": {
        "builder": {"capacity_min": 60, "review_reserve_min": 10}}}))
    manifest = w("manifest.txt", "A-1\nB-1\nD-1\n")
    hbase = {"day-plan": day, "day-plan-sha": dsha, "hadi-verdict-ref": "msg-123",
             "catalog": catalog, "lanes": hlanes, "capacity-sha": sha_of(hlanes),
             "instances-dir": os.path.join(d, "inst"),
             "queue-manifest": manifest, "queue-manifest-sha": sha_of(manifest),
             "hour": "2026-12-16T09"}
    good_h = {"hour": "2026-12-16T09", "day_plan_sha": dsha, "instances": [
        {"id": "h1", "type": "IMG-FIND", "lane": "builder", "estimate_min": 5,
         "depends_on": [], "day_plan_row": "row1"},
        {"id": "h2", "type": "IMG-FIND", "lane": "builder", "estimate_min": 5,
         "depends_on": ["h1"], "day_plan_row": "row2"}]}
    t(run(cmd_plan_hour, dict(hbase, record=w("h.json", json.dumps(good_h)))) == 0, "plan-hour good")
    bad_h = {"hour": "2026-12-16T09", "day_plan_sha": "x", "instances": [
        {"id": f"h{i}", "type": "NOT-A-TYPE", "lane": "banana", "estimate_min": 10}
        for i in range(100)]}
    t(run(cmd_plan_hour, dict(hbase, record=w("h2.json", json.dumps(bad_h)))) != 0,
      "plan-hour planted 100 fake instances refused")
    cyc = json.loads(json.dumps(good_h)); cyc["instances"][0]["depends_on"] = ["h2"]
    t(run(cmd_plan_hour, dict(hbase, record=w("h3.json", json.dumps(cyc)))) != 0,
      "plan-hour dependency cycle refused")
    # Noema r2 plants, one per refusal
    def hbad(label, hour_doc=None, base_over=None, day_over=None, lanes_doc=None):
        over = dict(base_over or {})
        if day_over is not None:
            dp = w(f"day-{label}.json", json.dumps(day_over))
            over.update({"day-plan": dp, "day-plan-sha": sha_of(dp)})
            hour_doc = json.loads(json.dumps(hour_doc or good_h)); hour_doc["day_plan_sha"] = sha_of(dp)
        if lanes_doc is not None:
            lp = w(f"lanes-{label}.json", json.dumps(lanes_doc))
            over.update({"lanes": lp, "capacity-sha": sha_of(lp)})
        rec = w(f"h-{label}.json", json.dumps(hour_doc or good_h))
        t(run(cmd_plan_hour, dict(hbase, record=rec, **over)) != 0, f"plan-hour r2 {label} refused")
    hbad("unapproved", day_over=day_doc(approved=False))
    hbad("verdict", day_over=day_doc(hadi_verdict_ref="msg-other"))
    hbad("prefix-sha", base_over={"day-plan-sha": dsha[:4]})
    notype = day_doc(); notype["blocks"][0] = {"id": "row1", "hour": "2026-12-16T09"}
    hbad("row-no-type", day_over=notype)
    wronghour = day_doc(); wronghour["blocks"][0]["hour"] = "2026-12-16T99"
    hbad("row-wrong-hour", day_over=wronghour)
    dup = json.loads(json.dumps(good_h)); dup["instances"][1]["day_plan_row"] = "row1"
    hbad("dup-row", hour_doc=dup)
    queued = json.loads(json.dumps(good_h)); queued["instances"][0]["id"] = "A-1"
    queued["instances"][1]["depends_on"] = []
    hbad("already-queued", hour_doc=queued)
    wrongest = json.loads(json.dumps(good_h)); wrongest["instances"][0]["estimate_min"] = 1
    hbad("estimate-not-catalog", hour_doc=wrongest)
    extra = json.loads(json.dumps(good_h)); extra["surprise"] = 1
    hbad("extra-top-key", hour_doc=extra)
    hbad("missing-reserve", lanes_doc={"lanes": {"builder": {"capacity_min": 60}}})
    hbad("negative-reserve", lanes_doc={"lanes": {"builder": {"capacity_min": 60, "review_reserve_min": -1000}}})
    hbad("negative-capacity", lanes_doc={"lanes": {"builder": {"capacity_min": -5, "review_reserve_min": 0}}})
    # Noema r4/r3 plants
    banana = json.loads(json.dumps(good_h)); banana["hour"] = "banana"
    bday = day_doc(); bday["blocks"] = [dict(r, hour="banana") for r in bday["blocks"]]
    hbad("banana-hour", hour_doc=banana, base_over={"hour": "banana"}, day_over=bday)
    dupday = day_doc(); dupday["blocks"].append({"id": "row1", "type": "IMG-FIND", "hour": "2026-12-16T10"})
    hbad("dup-day-row", day_over=dupday)
    wronglane = json.loads(json.dumps(good_h)); wronglane["instances"][0]["lane"] = "reviewer"
    hbad("lane-not-default", hour_doc=wronglane,
         lanes_doc={"lanes": {"builder": {"capacity_min": 60, "review_reserve_min": 10},
                              "reviewer": {"capacity_min": 60, "review_reserve_min": 10}}})
    reversed_deps = json.loads(json.dumps(good_h)); reversed_deps["instances"].reverse()
    hbad("dep-listed-after", hour_doc=reversed_deps)
    under = day_doc(); under["blocks"].append({"id": "row3", "type": "IMG-FIND", "hour": "2026-12-16T09"})
    hbad("underfill", day_over=under)
    hp = w("hour-plan.json", json.dumps(good_h))
    note_base = {"instance": "OPS-X-1", "hour-plan": hp, "day-plan": day,
                 "catalog": catalog, "lanes": hlanes,
                 "instances-dir": os.path.join(d, "inst")}
    good_note_h = (f"instance=OPS-X-1\nhour=2026-12-16T09\nday_plan_sha={dsha}\n"
                   "lane_totals=builder:10\nblockers=none\n")
    t(run(cmd_note, dict(note_base, record=w("n10.md", good_note_h))) == 0,
      "note lane_totals bound to hour plan accepted")
    t(run(cmd_note, dict(note_base, record=w("n11.md",
          good_note_h.replace("builder:10", "banana:999")))) != 0,
      "note lane_totals banana:999 refused")
    # OPS-PLAN-HOUR r5 plants
    depdrop = day_doc(); depdrop["blocks"][0]["depends_on"] = ["GHOST-9"]
    hbad("row-dep-dropped", day_over=depdrop)
    for label, pid in (("evil-id", "../../evil"), ("numeric-id", 123)):
        doc = json.loads(json.dumps(good_h)); doc["instances"][0]["id"] = pid
        doc["instances"][1]["depends_on"] = []
        hbad(label, hour_doc=doc)
    dupdep = json.loads(json.dumps(good_h)); dupdep["instances"][1]["depends_on"] = ["h1", "h1"]
    hbad("dup-depends", hour_doc=dupdep)
    hbad("manifest-unpinned", base_over={"queue-manifest-sha": ""})
    ghost_manifest = w("manifest-ghost.txt", "A-1\nB-1\nD-1\nGHOST-9\n")
    hbad("manifest-sha-mismatch", base_over={"queue-manifest": ghost_manifest})
    spring = json.loads(json.dumps(good_h)); spring["hour"] = "2026-03-08T02"
    sday = day_doc(); sday["blocks"] = [dict(r, hour="2026-03-08T02") for r in sday["blocks"]]
    hbad("nonexistent-ny-hour", hour_doc=spring, base_over={"hour": "2026-03-08T02"}, day_over=sday)
    def hraw(label, hour_text=None, day_text=None, lanes_text=None):
        over = {}
        if day_text is not None:
            dp = w(f"dayraw-{label}.json", day_text)
            over.update({"day-plan": dp, "day-plan-sha": sha_of(dp)})
            if hour_text is None:
                doc = json.loads(json.dumps(good_h)); doc["day_plan_sha"] = sha_of(dp)
                hour_text = json.dumps(doc)
        if lanes_text is not None:
            lp = w(f"lanesraw-{label}.json", lanes_text)
            over.update({"lanes": lp, "capacity-sha": sha_of(lp)})
        rec = w(f"hraw-{label}.json", hour_text or json.dumps(good_h))
        t(run(cmd_plan_hour, dict(hbase, record=rec, **over)) != 0,
          f"plan-hour r5 dup-json {label} refused")
    day_text = json.dumps(day_doc()).replace('"approved": true', '"approved": false, "approved": true')
    hraw("day-approved", day_text=day_text)
    hraw("capacity", lanes_text='{"lanes": {"builder": {"capacity_min": 0, "capacity_min": 60,'
         ' "review_reserve_min": 10}}}')
    hraw("hour", hour_text=json.dumps(good_h).replace(
        '"hour": "2026-12-16T09"', '"hour": "banana", "hour": "2026-12-16T09"'))
    # note r5: duplicate contradictory key lines, duplicate lane, blockers accounting
    t(run(cmd_note, dict(note_base, record=w("n12.md",
          good_note_h + "hour=banana\nday_plan_sha=" + "0" * 64 + "\n"))) != 0,
      "note duplicate hour/day_plan_sha lines refused")
    t(run(cmd_note, dict(note_base, record=w("n13.md",
          good_note_h.replace("builder:10", "lead:999,builder:10")))) != 0,
      "note lane_totals extra lane refused")
    t(run(cmd_note, dict(note_base, record=w("n13b.md",
          good_note_h.replace("builder:10", "builder:999,builder:10")))) != 0,
      "note lane_totals duplicate lane refused")
    t(run(cmd_note, dict(note_base, record=w("n14.md",
          good_note_h.replace("blockers=none", "blockers=banana purple elephant")))) != 0,
      "note blockers gibberish refused")
    w("ops/TYPE-1.md", "---\ntype_id: TYPE-1\nestimated_minutes: 14\ndefault_lane: builder\n---\n")
    w("ops/TYPE-2.md", "---\ntype_id: TYPE-2\nestimated_minutes: 5\ndefault_lane: reviewer\n---\n")
    unplannable = day_doc(); unplannable["blocks"] += [
        {"id": "row-big", "type": "TYPE-1", "hour": "2026-12-16T09"},
        {"id": "row-nolane", "type": "TYPE-2", "hour": "2026-12-16T09"},
        {"id": "row-banana", "type": "BANANA-TYPE", "hour": "2026-12-16T09"},
        {"id": "row-notype", "hour": "2026-12-16T09"},
        {"id": "row-dep", "type": "IMG-FIND", "hour": "2026-12-16T09", "depends_on": ["GHOST-9"]}]
    uday = w("day-unplannable.json", json.dumps(unplannable))
    t(run(cmd_note, dict(note_base, record=w("n15.md", good_note_h),
                         **{"day-plan": uday})) != 0,
      "note unplannable rows unnamed in blockers refused")
    t(run(cmd_note, dict(note_base, record=w("n16.md", good_note_h.replace(
          "blockers=none", "blockers=row-banana,row-notype,row-dep,row-big,row-nolane")),
          **{"day-plan": uday})) == 0,
      "note unplannable rows named in blockers accepted")
    dup_hour_plan = w("hour-plan-dup.json", json.dumps(good_h).replace(
        '"hour": "2026-12-16T09"', '"hour": "banana", "hour": "2026-12-16T09"'))
    t(run(cmd_note, dict(note_base, record=w("n17.md", good_note_h),
                         **{"hour-plan": dup_hour_plan})) != 0,
      "note hour-plan duplicate JSON key refused")
    # OPS-PLAN-HOUR r6 plants: total instances scan, row shape accounting,
    # blockers-only hour, exact note key lines
    def inst_copy(dirn):
        inst_file(dirn, "A-1", default_lane="builder")
        inst_file(dirn, "B-1", depends_on_instances=["D-1"],
                  default_lane="builder")
        inst_file(dirn, "D-1", lifecycle="DONE")
        return os.path.join(d, dirn)
    for label, rel in (("MD", "GHOST-9.MD"), ("subdir", "sub/GHOST-9.md"),
                       ("txt", "ghost-9.txt")):
        idir = inst_copy(f"inst-r6-{label}")
        w(f"inst-r6-{label}/{rel}",
          "---\ninstance_id: GHOST-9\nlifecycle: CLAIMABLE\n---\nbody\n")
        t(run(cmd_plan_hour, dict(hbase, record=w(
              f"h-r6-{label}.json", json.dumps(good_h)),
              **{"instances-dir": idir})) != 0,
          f"plan-hour r6 minted {rel} refused (total scan)")
    def hbad6(label, mutate):
        doc = day_doc(); mutate(doc); hbad(f"r6-{label}", day_over=doc)
    hbad6("row-no-id", lambda doc: doc["blocks"].append(
        {"type": "IMG-FIND", "hour": "2026-12-16T09"}))
    hbad6("row-capital-ID", lambda doc: doc["blocks"].append(
        {"ID": "rowX", "type": "IMG-FIND", "hour": "2026-12-16T09"}))
    hbad6("unknown-container", lambda doc: doc.update(surprise_rows=[
        {"id": "rowX", "type": "IMG-FIND", "hour": "2026-12-16T09"}]))
    hbad6("row-dup-depends", lambda doc: doc["blocks"].append(
        {"id": "rowX", "type": "IMG-FIND", "hour": "2026-12-16T09",
         "depends_on": ["D-1", "D-1"]}))
    hbad6("row-start-09banana", lambda doc: doc["blocks"].append(
        {"id": "rowX", "type": "IMG-FIND", "start": "09banana"}))
    # all-unplannable hour seals blockers-only; plannable row + empty refuses
    big_day = day_doc(); big_day["blocks"] = [
        {"id": "row-big", "type": "TYPE-1", "hour": "2026-12-16T09"}]
    big_dp = w("day-r6-big.json", json.dumps(big_day))
    empty_h = {"hour": "2026-12-16T09", "day_plan_sha": sha_of(big_dp),
               "instances": []}
    empty_hp = w("hour-r6-empty.json", json.dumps(empty_h))
    t(run(cmd_plan_hour, dict(hbase, record=empty_hp,
          **{"day-plan": big_dp, "day-plan-sha": sha_of(big_dp)})) == 0,
      "plan-hour r6 all-unplannable empty instances accepted (blockers-only)")
    empty_note = (f"instance=OPS-X-1\nhour=2026-12-16T09\n"
                  f"day_plan_sha={sha_of(big_dp)}\nlane_totals=none\n"
                  "blockers=row-big\n")
    t(run(cmd_note, dict(note_base, record=w("n-r6-empty.md", empty_note),
                         **{"hour-plan": empty_hp, "day-plan": big_dp})) == 0,
      "note r6 blockers-only hour accepted (blockers name every row)")
    t(run(cmd_note, dict(note_base, record=w(
          "n-r6-empty-none.md", empty_note.replace("blockers=row-big",
                                                   "blockers=none")),
          **{"hour-plan": empty_hp, "day-plan": big_dp})) != 0,
      "note r6 blockers-only with blockers=none refused")
    plannable_empty = {"hour": "2026-12-16T09", "day_plan_sha": dsha,
                       "instances": []}
    t(run(cmd_plan_hour, dict(hbase, record=w(
          "h-r6-plannable-empty.json", json.dumps(plannable_empty)))) != 0,
      "plan-hour r6 empty instances with plannable rows refused")
    for label, extra in (("capital-Hour", "Hour=banana\n"),
                         ("capital-Day_plan_sha", "Day_plan_sha=" + "0" * 64 + "\n"),
                         ("capital-Blockers", "Blockers=banana\n"),
                         ("capital-Lane_totals", "Lane_totals=banana:999\n"),
                         ("result-FAILED", "result: FAILED\n"),
                         ("gibberish", "banana purple elephant\n")):
        t(run(cmd_note, dict(note_base, record=w(
              f"n-r6-{label}.md", good_note_h + extra))) != 0,
          f"note r6 {label} line refused")
    t(run(cmd_note, dict(note_base, record=w(
          "n-r6-negated.md",
          "not OPS-X-1, nothing planned\n" +
          good_note_h.split("\n", 1)[1]))) != 0,
      "note r6 instance only in negated prose refused")
    noid_day = day_doc(); noid_day["blocks"].append(
        {"type": "BANANA-TYPE", "hour": "2026-12-16T09"})
    t(run(cmd_note, dict(note_base, record=w("n-r6-noid.md", good_note_h),
          **{"day-plan": w("day-r6-noid.json", json.dumps(noid_day))})) != 0,
      "note r6 unplannable no-id row with blockers=none refused")
    # OPS-PLAN-HOUR r7 plants: exact key sets, fall-back hour, remaining-
    # capacity blockers, nested duplicate YAML keys
    def hbad7(label, mutate):
        doc = day_doc(); mutate(doc); hbad(f"r7-{label}", day_over=doc)
    hbad7("scalar-container", lambda doc: doc.update(
        surprise_rows="rowX IMG-FIND 2026-12-16T09"))
    hbad7("watermarks-nested-rows", lambda doc: doc.update(watermarks={
        "rows": [{"id": "rowX", "type": "IMG-FIND",
                  "hour": "2026-12-16T09"}]}))
    hbad7("day-result", lambda doc: doc.update(result="FAILED"))
    hbad7("second-verdict-ref", lambda doc: doc.update(hadi_ref="msg-other"))
    hbad7("day-date-mismatch", lambda doc: doc.update(day="2026-12-17"))
    for label, extra in (("row-lane", {"lane": "builder"}),
                         ("row-estimate-min", {"estimate_min": 999}),
                         ("row-result", {"result": "FAILED"}),
                         ("row-banana", {"banana": 1}),
                         ("row-depends-on", {"depends-on": ["D-1"]}),
                         ("row-type-id-hyphen", {"type-id": "TYPE-1"})):
        hbad7(label, lambda doc, e=extra: doc["blocks"][0].update(e))
    hbad7("row-end-before-start", lambda doc: doc["blocks"][0].update(
        start="09:30", end="09:00"))
    for label, ldoc in (
            ("capacity-result", {"lanes": {"builder": {
                "capacity_min": 60, "review_reserve_min": 10}},
             "result": "FAILED"}),
            ("lane-result", {"lanes": {"builder": {
                "capacity_min": 60, "review_reserve_min": 10,
                "result": "FAILED"}}}),
            ("capacity-capital-key", {"lanes": {"builder": {
                "capacity_min": 60, "Capacity_min": 999,
                "review_reserve_min": 10}}}),
            ("capacity-hyphen-key", {"lanes": {"builder": {
                "capacity_min": 60, "capacity-min": 999,
                "review_reserve_min": 10}}}),
            ("capital-duplicate-lane", {"lanes": {
                "builder": {"capacity_min": 60, "review_reserve_min": 10},
                "Builder": {"capacity_min": 999,
                            "review_reserve_min": 0}}})):
        hbad(f"r7-{label}", lanes_doc=ldoc)
    # fall-back repeated hour seals per occurrence with its offset suffix
    for suffix in ("-04", "-05"):
        fb_day = {"approved": True, "hadi_verdict_ref": "msg-123",
                  "day": "2026-11-01", "blocks": [
                      {"id": "row1", "type": "IMG-FIND",
                       "hour": f"2026-11-01T01{suffix}"},
                      {"id": "row2", "type": "IMG-FIND",
                       "hour": f"2026-11-01T01{suffix}"}]}
        fb_dp = w(f"day-r7-fb{suffix}.json", json.dumps(fb_day))
        fb_h = {"hour": f"2026-11-01T01{suffix}",
                "day_plan_sha": sha_of(fb_dp),
                "instances": json.loads(json.dumps(good_h["instances"]))}
        fb_hp = w(f"h-r7-fb{suffix}.json", json.dumps(fb_h))
        t(run(cmd_plan_hour, dict(hbase, record=fb_hp,
              **{"day-plan": fb_dp, "day-plan-sha": sha_of(fb_dp),
                 "hour": f"2026-11-01T01{suffix}"})) == 0,
          f"plan-hour r7 fall-back hour 2026-11-01T01{suffix} accepted")
        fb_note = (f"instance=OPS-X-1\nhour=2026-11-01T01{suffix}\n"
                   f"day_plan_sha={sha_of(fb_dp)}\n"
                   "lane_totals=builder:10\nblockers=none\n")
        t(run(cmd_note, dict(note_base,
              record=w(f"n-r7-fb{suffix}.md", fb_note),
              **{"hour-plan": fb_hp, "day-plan": fb_dp})) == 0,
          f"note r7 fall-back hour 2026-11-01T01{suffix} accepted")
    fb_bare = day_doc(day="2026-11-01")
    fb_bare["blocks"] = [dict(r, hour="2026-11-01T01")
                         for r in fb_bare["blocks"]]
    hbad("r7-fallback-bare", day_over=fb_bare,
         base_over={"hour": "2026-11-01T01"},
         hour_doc=dict(good_h, hour="2026-11-01T01"))
    fb_wrong = day_doc(day="2026-11-01")
    fb_wrong["blocks"] = [dict(r, hour="2026-11-01T01-06")
                          for r in fb_wrong["blocks"]]
    hbad("r7-fallback-wrong-offset", day_over=fb_wrong,
         base_over={"hour": "2026-11-01T01-06"},
         hour_doc=dict(good_h, hour="2026-11-01T01-06"))
    # capacity-excluded approved row: planned in neither, must be named
    cap_day = day_doc(); cap_day["blocks"].append(
        {"id": "row3", "type": "IMG-FIND", "hour": "2026-12-16T09"})
    cap_dp = w("day-r7-cap.json", json.dumps(cap_day))
    cap_lanes = w("lanes-r7-cap.json", json.dumps({"lanes": {
        "builder": {"capacity_min": 20, "review_reserve_min": 10}}}))
    cap_h = json.loads(json.dumps(good_h)); cap_h["day_plan_sha"] = sha_of(cap_dp)
    cap_hp = w("h-r7-cap.json", json.dumps(cap_h))
    t(run(cmd_plan_hour, dict(hbase, record=cap_hp,
          **{"day-plan": cap_dp, "day-plan-sha": sha_of(cap_dp),
             "lanes": cap_lanes, "capacity-sha": sha_of(cap_lanes)})) == 0,
      "plan-hour r7 capacity-excluded row does not underfill")
    cap_note = (f"instance=OPS-X-1\nhour=2026-12-16T09\n"
                f"day_plan_sha={sha_of(cap_dp)}\n"
                "lane_totals=builder:10\nblockers=none\n")
    t(run(cmd_note, dict(note_base, record=w("n-r7-cap-none.md", cap_note),
          **{"hour-plan": cap_hp, "day-plan": cap_dp,
             "lanes": cap_lanes})) != 0,
      "note r7 capacity-excluded row with blockers=none refused")
    t(run(cmd_note, dict(note_base, record=w(
          "n-r7-cap-named.md",
          cap_note.replace("blockers=none", "blockers=row3")),
          **{"hour-plan": cap_hp, "day-plan": cap_dp,
             "lanes": cap_lanes})) == 0,
      "note r7 capacity-excluded row named in blockers accepted")
    # scalar/nested hidden rows refuse in the note accounting too
    for label, mutate in (
            ("scalar", lambda doc: doc.update(surprise_rows="rowX")),
            ("watermarks", lambda doc: doc.update(watermarks={
                "rows": [{"id": "rowX"}]}))):
        hdoc = day_doc(); mutate(hdoc)
        t(run(cmd_note, dict(note_base,
              record=w(f"n-r7-hidden-{label}.md", good_note_h),
              **{"day-plan": w(f"day-r7-hidden-{label}.json",
                               json.dumps(hdoc))})) != 0,
          f"note r7 hidden rows ({label}) with blockers=none refused")
    # nested duplicate YAML keys in a queued instance refuse the total scan
    nest_dir = inst_copy("inst-r7-nested-dup")
    w("inst-r7-nested-dup/A-1.md",
      "---\ninstance_id: A-1\nlifecycle: CLAIMABLE\n"
      "scope:\n  unit: U1\n  unit: U2\n---\nbody\n")
    t(run(cmd_plan_hour, dict(hbase, record=w(
          "h-r7-nested-dup.json", json.dumps(good_h)),
          **{"instances-dir": nest_dir})) != 0,
      "plan-hour r7 nested duplicate YAML keys in queued instance refused")
    t(run(cmd_note, dict(note_base,
          record=w("n-r7-nested-dup.md", good_note_h),
          **{"instances-dir": nest_dir})) != 0,
      "note r7 nested duplicate YAML keys in queued instance refused")
    # OPS-PLAN-HOUR r8 plants: second front-matter block in a queued
    # instance (GHOST-9 and the planned id h1) and fractional minutes
    for label, hidden in (("ghost", "GHOST-9"), ("planned-h1", "h1")):
        idir = inst_copy(f"inst-r8-{label}")
        w(f"inst-r8-{label}/A-1.md",
          "---\ninstance_id: A-1\nlifecycle: CLAIMABLE\n---\nbody\n"
          f"---\ninstance_id: {hidden}\n---\n")
        t(run(cmd_plan_hour, dict(hbase, record=w(
              f"h-r8-{label}.json", json.dumps(good_h)),
              **{"instances-dir": idir})) != 0,
          f"plan-hour r8 second front-matter block ({hidden}) refused")
        t(run(cmd_note, dict(note_base,
              record=w(f"n-r8-{label}.md", good_note_h),
              **{"instances-dir": idir})) != 0,
          f"note r8 second front-matter block ({hidden}) refused")
    hbad("r8-float-capacity-reserve", lanes_doc={"lanes": {"builder": {
        "capacity_min": 60.5, "review_reserve_min": 10.5}}})
    hbad("r8-float-capacity", lanes_doc={"lanes": {"builder": {
        "capacity_min": 60.5, "review_reserve_min": 10}}})
    hbad("r8-float-reserve", lanes_doc={"lanes": {"builder": {
        "capacity_min": 60, "review_reserve_min": 10.5}}})
    float_est = json.loads(json.dumps(good_h))
    float_est["instances"][0]["estimate_min"] = 5.0
    hbad("r8-float-estimate", hour_doc=float_est)
    float_lanes = w("lanes-r8-float.json", json.dumps({"lanes": {
        "builder": {"capacity_min": 60.5, "review_reserve_min": 10.5}}}))
    t(run(cmd_note, dict(note_base,
          record=w("n-r8-float-lanes.md", good_note_h),
          **{"lanes": float_lanes})) != 0,
      "note r8 fractional capacity/reserve refused")
    t(run(cmd_note, dict(note_base,
          record=w("n-r8-float-estimate.md", good_note_h),
          **{"hour-plan": w("hour-r8-float-est.json",
                            json.dumps(float_est))})) != 0,
      "note r8 estimate_min 5.0 refused")
    # comms: review planted ok / whitespace
    w("plans/hq/other/n-101.md", "question\n"); w("plans/hq/other/n-102.md", "question2\n")
    w("plans/hq/x.md", "evidence\n"); w("plans/job_instances/B-1.md", "job\n")
    # r7: pinned now must be fresh (older than cadence refuses), so the
    # honest fixtures pin now/last-proof relative to the real clock.
    _cnow = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    cbase = {"own-inbox": os.path.join(d, "plans/hq/own"),
             "other-inbox": os.path.join(d, "plans/hq/other"),
             "last-answered": "n-100", "genesis-id": "n-100", "proof-due": "no",
             "proof-cadence": "hourly",
             "last-proof": (_cnow - dt.timedelta(minutes=30)).isoformat(),
             "now": _cnow.isoformat(), "repo-root": d}
    due = {"proof-due": "yes",
           "last-proof": (_cnow - dt.timedelta(hours=2)).isoformat()}
    os.makedirs(os.path.join(d, "plans/hq/own"), exist_ok=True)
    good_ans = ("n-101 fixed in plans/hq/x.md\nn-102 queued in plans/job_instances/B-1.md\n"
                "last_answered: n-102\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/a.md", good_ans))) == 0,
      "comms good")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/b.md", "ok\n"))) != 0, "comms planted ok refused")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/c.md", "  \n"))) != 0, "comms whitespace refused")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/d.md",
        "held_on: n-101 may the hour plan mint before the day plan stamp\n"
        "held_on: n-102 may the hour plan mint before the day plan stamp\nlast_answered: n-100\n"))) == 0,
      "comms Hadi-ruling hold accepted (per-id held_on lines, watermark stops before held)")
    # Noema OPS-COMMS r2 plants
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/e.md",
        "n-101 fixed in plans/hq/other/n-999.md ffffffffff\n"
        "n-102 done deadbeef\nlast_answered: n-102\n"))) != 0,
      "comms invented path/commit citations refused")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/f.md", good_ans), **due)) != 0,
      "comms channel proof omitted when due refused")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/g.md", good_ans +
        "channel-proof: landed plans/hq/x.md\n"), **due)) == 0,
      "comms channel proof present when due accepted")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/h.md",
        "held_on: n-101 may the hour plan mint before the day plan stamp\nlast_answered: n-100\n"))) != 0,
      "comms one held_on does not hold the other id")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/i.md",
        "n-101 n-102 fixed in plans/hq/x.md\nlast_answered: n-102\n"))) != 0,
      "comms shared answer line refused")
    # Noema OPS-COMMS r4 plants
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/j.md", good_ans),
        **{"last-answered": "n-9999", "genesis-id": "n-100"})) != 0,
      "fix2: last-answered ahead of inbox refused (OPS-COMMS r4)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/k.md", good_ans),
        **{"last-answered": "r-100", "genesis-id": "r-100"})) != 0,
      "fix2: last-answered prefix mismatch refused (OPS-COMMS r4)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/l.md", good_ans),
        **{"proof-due": ""})) != 0,
      "fix2: empty proof-due refused (OPS-COMMS r4)")
    w("secret.md", "outside plans\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/m.md",
        "n-101 fixed plans/../secret.md\nn-102 queued in plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix2: traversal citation plans/../secret.md refused (OPS-COMMS r4)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/n.md", good_ans +
        "channel-proof: landed plans/hq/own/n.md\n"), **due)) != 0,
      "fix2: channel-proof citing own_inbox self-proof refused (OPS-COMMS r4)")
    w("plans/hq/other/N-103.md", "uppercase note\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/o.md", good_ans))) != 0,
      "fix2: uppercase N-103.md in other_inbox refused, not invisible (OPS-COMMS r4)")
    os.remove(os.path.join(d, "plans/hq/other/N-103.md"))
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/p.md",
        "n-101 fixed in plans/hq/x.md\nn-102 queued in plans/job_instances/B-1.md\n"))) != 0,
      "fix2: answer without new last_answered watermark refused (OPS-COMMS r4)")
    # Noema OPS-COMMS r5 plants
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/q.md", "last_answered: n-9999\n"),
        **{"last-answered": "n-9999", "genesis-id": "n-9999"})) != 0,
      "fix3: genesis-ahead n-9999 skipping unanswered refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r.md",
        "n-101 banana plans/hq/other/n-101.md\nn-102 banana plans/hq/other/n-102.md\n"
        "last_answered: n-102\nchannel-proof: plans/hq/other/n-101.md\n"), **due)) != 0,
      "fix3: gibberish self-citing answer + proof citing answered note refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/s.md",
        "n-101 fixed plans/hq\nn-102 queued in plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix3: directory citation refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/t.md", good_ans +
        "n-101 contradictory other answer plans/hq/x.md\n"))) != 0,
      "fix3: duplicate contradictory answer line refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/u.md", good_ans +
        "channel-proof: landed plans/hq/x.md\nchannel-proof: landed plans/job_instances/B-1.md\n"),
        **due)) != 0,
      "fix3: duplicate channel-proof lines refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/v.md", good_ans),
        **{"repo-root": os.path.join(d, "fabricated")})) != 0,
      "fix3: fabricated repo_root refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/w.md", good_ans +
        "channel-proof: landed plans/hq/x.md\n"),
        **dict(due, **{"proof-cadence": "banana", "last-proof": "banana"}))) != 0,
      "fix3: banana proof-cadence/last-proof refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/banana.md", good_ans),
        instance="OPS-C-1")) != 0,
      "fix3: answer filename banana.md unbound to instance refused (OPS-COMMS r5)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/OPS-C-1-answer.md", good_ans),
        instance="OPS-C-1")) == 0,
      "fix3: instance-bound answer filename accepted (OPS-COMMS r5)")
    for anomaly in (".n-103.md", "n-0101.md", "n-101banana.md", "n-101-again.md"):
        w(f"plans/hq/other/{anomaly}", "hidden or duplicate\n")
        t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/x.md", good_ans))) != 0,
          f"fix3: other_inbox anomaly {anomaly} refused (OPS-COMMS r5)")
        os.remove(os.path.join(d, "plans/hq/other", anomaly))
    os.makedirs(os.path.join(d, "plans/hq/other/notes"), exist_ok=True)
    w("plans/hq/other/notes/n-103.md", "hidden in subdir\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/y.md", good_ans))) != 0,
      "fix3: notes/ subdirectory in other_inbox refused (OPS-COMMS r5)")
    import shutil as _sh; _sh.rmtree(os.path.join(d, "plans/hq/other/notes"))
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/z.md", good_ans +
        "n-999 invented answer plans/hq/x.md\n"))) != 0,
      "fix3: invented n-999 answer line refused (OPS-COMMS r5)")
    # submit note binding (OPS-COMMS r5)
    submit = "instance=OPS-C-1\nanswer=plans/hq/own/OPS-C-1-answer.md\nlast_answered=n-102\n"
    nbase = {"instance": "OPS-C-1", "in-dir": os.path.join(d, "plans/hq/own"),
             "key-lines-only": "yes", "note-name": "OPS-C-1-submit.md",
             "exact-keys": "instance,answer,last_answered",
             "contains": "instance=OPS-C-1,answer=plans/hq/own/OPS-C-1-answer.md,last_answered=n-102"}
    t(run(cmd_note, dict(nbase, record=w("plans/hq/own/OPS-C-1-submit.md", submit))) == 0,
      "fix3: comms submit note good (OPS-COMMS r5)")
    t(run(cmd_note, dict(nbase, record=w("plans/hq/own/dup.md",
        submit + "answer=banana\nlast_answered=n-999\n"))) != 0,
      "fix3: submit duplicate contradictory key lines refused (OPS-COMMS r5)")
    t(run(cmd_note, dict(nbase, record=w("plans/hq/other/OPS-C-1-submit.md", submit))) != 0,
      "fix3: submit note in other_inbox refused (OPS-COMMS r5)")
    _cn = dict(nbase); _cn.pop("in-dir")
    t(run(cmd_note, dict(_cn, record=w("plans/job_instances/OPS-C-1.files/submit.md", submit))) == 0,
      "MINTGATE: note-name accepts contract path <id>.files/submit.md")
    t(run(cmd_note, dict(_cn, record=w("plans/job_instances/OPS-C-2.files/submit.md", submit))) != 0,
      "MINTGATE: another instance's .files/submit.md refused by note-name")
    os.remove(os.path.join(d, "plans/hq/other/OPS-C-1-submit.md"))
    t(run(cmd_note, dict(nbase, record=w("plans/hq/own/gib.md",
        "gibberish around tokens\n" + submit))) != 0,
      "fix3: submit gibberish around tokens refused (OPS-COMMS r5)")
    # Noema OPS-COMMS r6 plants
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6a.md",
        "n-101 fixed and verified plans/hq/x.md\n"
        "held_on: n-102 may the hour plan mint before the stamp\n"
        "n-102 answered anyway plans/hq/x.md\nlast_answered: n-101\n"))) != 0,
      "fix3: held id also answered refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6b.md",
        "n-101 fixed and verified plans/hq/x.md\n"
        "held_on: n-102 may the hour plan mint before the stamp\n"
        "last_answered: n-102\n"))) != 0,
      "fix3: watermark advancing past held newest refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6c.md",
        "n-101 fixed and verified plans/hq/x.md\n"
        "held_on: n-102 may the hour plan mint before the stamp\n"
        "last_answered: n-101\n"))) == 0,
      "fix3: held newest with watermark before it accepted (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6d.md", good_ans),
        **{"proof-cadence": "30m", "last-proof": "2020-01-01T00:00:00"})) != 0,
      "fix3: proof_due no but computed due (30m, 2020 last_proof) refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6e.md", good_ans),
        **{"proof-cadence": "0m"})) != 0,
      "fix3: cadence 0m refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6f.md", good_ans),
        **{"last-proof": "n-101"})) != 0,
      "fix3: last_proof naming answered note refused (OPS-COMMS r6)")
    for anomaly in ("x-999.md", "banana.txt", "banana.md"):
        w(f"plans/hq/other/{anomaly}", "ignored before\n")
        t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6g.md", good_ans))) != 0,
          f"fix3: other_inbox {anomaly} refused, not ignored (OPS-COMMS r6)")
        os.remove(os.path.join(d, "plans/hq/other", anomaly))
    w("plans/hq/other/n-102.md", "")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6h.md", good_ans))) != 0,
      "fix3: empty unanswered note answered unread refused (OPS-COMMS r6)")
    w("plans/hq/other/n-102.md", "question2\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6i.md",
        "n-101 banana banana banana plans/hq/x.md\n"
        "n-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix3: banana banana banana answer content refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6j.md",
        "n-101 fixed and verified plans/hq/x.md\n"
        "held_on: n-102 banana banana banana banana\nlast_answered: n-101\n"))) != 0,
      "fix3: four-banana held_on question refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6k.md",
        good_ans + "both ids are rejected outright\n"))) != 0,
      "fix3: contradictory rejection prose refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6l.md",
        good_ans + "channel-proof: landed plans/hq/x.md\n"
        "Channel-proof: landed plans/job_instances/B-1.md\n"), **due)) != 0,
      "fix3: capital Channel-proof second proof line refused (OPS-COMMS r6)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6m.md",
        "n-101 fixed and verified https://example.com/plans/hq/x.md\n"
        "n-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix3: citation inside a URL refused (OPS-COMMS r6)")
    w("plans/hq/own/OPS-C-1-submit.md", submit)
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r6n.md",
        "n-101 fixed and verified plans/hq/own/OPS-C-1-submit.md\n"
        "n-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix3: answer citing own submit note refused (OPS-COMMS r6)")
    for label, body in (("status FAILED extra key", submit + "status=FAILED\n"),
                        ("banana extra key", submit + "banana=orange\n"),
                        ("indented duplicate last_answered", submit + "  last_answered=n-999\n")):
        t(run(cmd_note, dict(nbase, record=w("plans/hq/own/OPS-C-1-submit.md", body))) != 0,
          f"fix3: submit {label} refused (OPS-COMMS r6)")
    t(run(cmd_note, dict(nbase, record=w("plans/hq/own/banana.md", submit))) != 0,
      "fix3: submit banana.md filename unbound to instance refused (OPS-COMMS r6)")
    # Noema OPS-COMMS r7 plants
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r7a.md", good_ans),
        **{"proof-cadence": "daily", "now": "2020-01-01T00:00:00",
           "last-proof": "2019-12-31T12:00:00"})) != 0,
      "fix4: stale pinned now 2020 with daily cadence proof_due no refused (OPS-COMMS r7)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r7b.md", good_ans),
        **{"proof-cadence": "36500d", "last-proof": "2020-01-01T00:00:00"})) != 0,
      "fix4: cadence 36500d beyond daily mint forms refused (OPS-COMMS r7)")
    w("plans/empty.md", "")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r7c.md",
        "n-101 fixed and verified plans/empty.md\n"
        "n-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"))) != 0,
      "fix4: answer citing zero-byte plans/empty.md refused (OPS-COMMS r7)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r7d.md",
        good_ans + "channel-proof: landed plans/empty.md\n"), **due)) != 0,
      "fix4: channel-proof citing zero-byte file refused (OPS-COMMS r7)")
    for label, body in (("colon-form", submit.replace("=", ": ")),
                        ("spaced-form", submit.replace("=", " = "))):
        t(run(cmd_note, dict(nbase, record=w("plans/hq/own/OPS-C-1-submit.md", body))) != 0,
          f"fix4: submit {label} key lines refused, equals only (OPS-COMMS r7)")
    # Noema OPS-COMMS r8 plants
    _zw = "\u200b\u200c\ufeff"
    _old = (_cnow - dt.timedelta(hours=1)).timestamp()
    for _lp in ("plans/hq/other/n-101.md", "plans/hq/own/OPS-C-1-answer.md",
                "plans/hq/own/OPS-C-1-submit.md", "plans/empty.md"):
        _f = os.path.join(d, _lp)
        os.makedirs(os.path.dirname(_f), exist_ok=True)
        if not os.path.exists(_f): w(_lp, "proof bytes\n")
        os.utime(_f, (_old, _old))
        t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/OPS-C-1-answer.md", good_ans),
            instance="OPS-C-1", **{"last-proof": _lp})) != 0,
          f"fix5: last_proof path form {_lp} refused (OPS-COMMS r8)")
    w("plans/zw.md", _zw + "\n"); os.utime(os.path.join(d, "plans/zw.md"), (_old, _old))
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8a.md", good_ans),
        **{"last-proof": "plans/zw.md"})) != 0,
      "fix5: last_proof zero-width-only file refused (OPS-COMMS r8)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8b.md", good_ans),
        **{"now": (_cnow + dt.timedelta(minutes=50)).isoformat(),
           "last-proof": (_cnow + dt.timedelta(minutes=40)).isoformat()})) != 0,
      "fix5: future pinned now + future last_proof refused (OPS-COMMS r8)")
    for _label, _body in (
            ("hyphen-suffix answer id",
             "n-101-extra fixed and verified plans/hq/x.md\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("hyphen-suffix held_on id",
             "n-101 fixed and verified plans/hq/x.md\nheld_on: n-102-extra may the hour plan mint before the stamp\nlast_answered: n-101\n"),
            ("embedded watermark+result FAILED",
             "n-101 fixed plans/hq/x.md last_answered: n-100 result: FAILED\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("FAILED not fixed never landed content",
             "n-101 FAILED not fixed never landed plans/hq/x.md\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("zero-width-only answer content",
             f"n-101 {_zw} {_zw} plans/hq/x.md\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("zero-width-only held_on question",
             f"n-101 fixed and verified plans/hq/x.md\nheld_on: n-102 {_zw} {_zw} {_zw} {_zw}\nlast_answered: n-101\n"),
            ("link citation",
             "n-101 fixed and verified [evidence](plans/hq/x.md)\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("code-span citation",
             "n-101 fixed and verified `plans/hq/x.md`\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("line-suffixed citation",
             "n-101 fixed and verified plans/hq/x.md:999\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("double-slash citation",
             "n-101 fixed and verified plans//hq/x.md\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            ("zero-width-only cited file",
             "n-101 fixed and verified plans/zw.md\nn-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n")):
        t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8c.md", _body))) != 0,
          f"fix5: {_label} refused (OPS-COMMS r8)")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8d.md",
        good_ans + "channel-proof: FAILED not landed plans/hq/x.md channel-proof: FAILED\n"),
        **due)) != 0,
      "fix5: channel-proof FAILED + embedded second proof refused (OPS-COMMS r8)")
    w("plans/hq/other/n-102.md", _zw + "\n")
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8e.md", good_ans))) != 0,
      "fix5: zero-width-only unanswered note refused (OPS-COMMS r8)")
    w("plans/hq/other/n-102.md", "question2\n")
    for _label, _src in (("answered note", "plans/hq/other/n-101.md"),
                         ("submit note", "plans/hq/own/OPS-C-1-submit.md")):
        _alias = os.path.join(d, "plans/hq/alias.md")
        if os.path.exists(_alias): os.remove(_alias)
        os.link(os.path.join(d, _src), _alias)
        t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8f.md",
            "n-101 fixed and verified plans/hq/alias.md\n"
            "n-102 queued and verified plans/job_instances/B-1.md\nlast_answered: n-102\n"),
            instance="OPS-C-1")) != 0,
          f"fix5: hardlink alias to {_label} cited as evidence refused (OPS-COMMS r8)")
        os.remove(_alias)
    t(run(cmd_comms, dict(cbase, record=w("plans/hq/own/r8g.md", good_ans))) == 0,
      "fix5: honest comms still accepted after r8 gates (OPS-COMMS r8)")
    # condense: review planted minutes: some / lesson: be careful
    inst_file("cinst", "C-1", lifecycle="DONE", own_minutes=7, estimated_minutes=5,
              done_at="2026-01-02T00:00:00")
    inst_file("cinst", "C-2", lifecycle="DONE", own_minutes=3, estimated_minutes=5,
              done_at="2026-01-02T01:00:00")
    inst_file("cinst", "FIX-1", type_id="REV-GATE-BUILD", lifecycle="CLAIMABLE", owner="reviewer",
              parent_instance="COND-1", type_version=2,
              objective="build gate for recurring lesson class",
              source=["plans/hq/plan/COND-1-condense.md"],
              target_files=["plans/job_instances/FIX-1.md"])
    cond0 = inst_file("cinst", "COND-0", type_id="OPS-CONDENSE", lifecycle="DONE",
                      own_minutes=5, estimated_minutes=10, done_at="2026-01-01T00:00:00")
    inst_file("cinst", "C-3", lifecycle="CONDENSED", own_minutes=1, estimated_minutes=5,
              done_at="2026-01-02T00:00:00")
    inst_file("cinst", "FIX-2", type_id="IMG-FIND", lifecycle="CLAIMABLE", owner="builder",
              parent_instance="COND-1", type_version=3,
              objective="fix image find lesson class",
              source=["plans/hq/plan/COND-1-condense.md"],
              target_files=["plans/job_instances/FIX-2.md"])
    wm_sha = sha_of(cond0)
    board = w("LESSONS.md", "| L-101 | check the board row exists | Applied-by: IMG-FIND |\n")
    std = w("STANDARDS.json",
            '{"structure":[{"id":"S9","text":"estimates cap every estimate at ten minutes"}]}')
    catalog = w("ASSIGNMENT.md", "| 1 | IMG-FIND | asset |\n| 2 | REV-GATE-BUILD | review |\n")
    w("asset/IMG-FIND.md", "version: 3\n"); w("review/REV-GATE-BUILD.md", "version: 2\n")
    rulings = w("RULINGS.md", "ruling: estimates cap every estimate at ten minutes\n")
    self_inst = inst_file("cself", "COND-1", type_id="OPS-CONDENSE", lifecycle="CLAIMED",
                          target_files=["plans/job_instances/FIX-1.md",
                                        "plans/job_instances/FIX-2.md", board, std])
    kbase = {"instances-dir": os.path.join(d, "cinst"), "done-ids": "C-1,C-2",
             "lessons-board": board, "standards": std, "catalog": catalog,
             "rulings": rulings, "instance-file": self_inst,
             "instance": "COND-1",
             "watermark": f"COND-0@{wm_sha}"}
    good_k = (f"watermark: COND-0@{wm_sha}\nminutes: IMG-FIND own=10 estimate=10 count=2\n"
              "lesson: L-101 from C-1 check the board row exists\n"
              "ruling: estimates carried-by: S9\n"
              "gate-build: REV-GATE-BUILD instance=FIX-1 owner=reviewer\n")
    t(run(cmd_condense, dict(kbase, record=w("k.md", good_k))) == 0, "condense good")
    # objquest12 genesis bootstrap plants: genesis in a dir WITH a prior DONE
    # condense refuses (one-shot); genesis with unbound sha refuses; genesis
    # in a dir with no prior condense passes (first condense unblocked).
    gen_sha = sha_of(catalog)
    gen_k = good_k.replace(f"COND-0@{wm_sha}", f"genesis@{gen_sha}")
    t(run(cmd_condense, dict(kbase, record=w("kg1.md", gen_k),
                             watermark=f"genesis@{gen_sha}")) != 0,
      "objquest12: genesis reuse after prior DONE condense refused")
    for _gid in ("C-1", "C-2", "FIX-1", "FIX-2"):
        w(f"ginst/{_gid}.md", read(os.path.join(d, f"cinst/{_gid}.md")))
    gbase = dict(kbase, **{"instances-dir": os.path.join(d, "ginst")})
    t(run(cmd_condense, dict(gbase, record=w("kg2.md", gen_k),
                             watermark=f"genesis@{gen_sha}")) == 0,
      "objquest12: genesis first condense accepted (bootstrap)")
    t(run(cmd_condense, dict(gbase, record=w("kg3.md", gen_k.replace(gen_sha, "0" * 64)),
                             watermark="genesis@" + "0" * 64)) != 0,
      "objquest12: genesis format-only sha refused")

    # objquest13 condense-inputs mint preflight plants: honest inputs pass;
    # DESIGN_LOG-shaped rulings, draft standards, duplicate board rows and
    # genesis-after-DONE refuse at mint instead of after the window's work.
    ci = {"record": rulings, "standards": std, "lessons-board": board,
          "catalog": catalog, "watermark": f"genesis@{gen_sha}",
          "instances-dir": os.path.join(d, "ginst")}
    t(run(cmd_condense_inputs, dict(ci)) == 0,
      "objquest13: condense-inputs honest genesis inputs accepted")
    t(run(cmd_condense_inputs, dict(ci, record=w("DESIGN_LOG.md",
        "| D1 | ruling | estimates cap at ten minutes |\n"))) != 0,
      "objquest13: table-row rulings source refused at mint")
    t(run(cmd_condense_inputs, dict(ci, standards=w("STANDARDS.draft.json",
        '{"structure":[{"id":"S9","text":"estimates cap every estimate"}]}'))) != 0,
      "objquest13: draft standards refused at mint")
    t(run(cmd_condense_inputs, dict(ci, **{"lessons-board": w("LESSONS3.md",
        "| L-101 | check the board row exists | Applied-by: IMG-FIND |\n"
        "| L-101 | contradictory duplicate row here | Applied-by: builder |\n")})) != 0,
      "objquest13: duplicate board row refused at mint")
    t(run(cmd_condense_inputs, dict(ci, **{"instances-dir": os.path.join(d, "cinst")})) != 0,
      "objquest13: genesis after DONE condense refused at mint")
    t(run(cmd_condense, dict(kbase, record=w("k2.md",
        "minutes: some\nlesson: be careful\n"))) != 0, "condense planted vague record refused")
    t(run(cmd_condense, dict(kbase, record=w("k3.md",
        good_k.replace("own=10", "own=99")))) != 0, "condense invented minutes refused")
    # Noema OPS-CONDENSE r2 plants
    t(run(cmd_condense, dict(kbase, record=w("k4.md", good_k),
                             **{"done-ids": "C-1,C-1"})) != 0,
      "condense duplicate done-ids refused")
    t(run(cmd_condense, dict(kbase, record=w("k5.md",
        good_k.replace("carried-by: S9", "carried-by: S")))) != 0,
      "condense substring carried-by refused")
    t(run(cmd_condense, dict(kbase, record=w("k6.md",
        good_k.replace("lesson: L-101 from C-1 check the board row exists",
                       "lesson: L-101 banana banana banana")))) != 0,
      "condense lesson citing no DONE instance/ruling refused")
    # Noema OPS-CONDENSE r4 plants
    t(run(cmd_condense, dict(kbase, record=w("k7.md", good_k.replace(f"COND-0@{wm_sha}", "banana")),
                             watermark="banana")) != 0, "condense banana watermark refused")
    t(run(cmd_condense, dict(kbase, record=w("k8.md", good_k), **{"done-ids": "C-1,C-3"})) != 0,
      "condense CONDENSED instance recounted refused")
    board2 = w("LESSONS2.md", "| L-101 | Applied-by: |\n")
    t(run(cmd_condense, dict(kbase, record=w("k9.md", good_k), **{"lessons-board": board2})) != 0,
      "condense empty Applied-by refused")
    t(run(cmd_condense, dict(kbase, record=w("k10.md", good_k + "lesson: L-101 from C-2 contradictory other lesson\n"))) != 0,
      "condense duplicate lesson id refused")
    t(run(cmd_condense, dict(kbase, record=w("k11.md", good_k + "type-fix: REV-GATE-BUILD instance=FIX-1 owner=builder\n"))) != 0,
      "condense fix instance reused refused")
    std2 = w("STANDARDS2.json", '{"meta":{"id":"banana"},"standards":[]}')
    t(run(cmd_condense, dict(kbase, record=w("k12.md", good_k.replace("carried-by: S9", "carried-by: banana")),
                             standards=std2)) != 0, "condense metadata-id carried-by refused")
    owed = (f"watermark: COND-0@{wm_sha}\nminutes: IMG-FIND own=10 estimate=10 count=2\n"
            "ruling: estimates owed\n")
    t(run(cmd_condense, dict(kbase, record=w("k13.md", owed))) != 0, "condense owed-only refused")
    # Noema OPS-CONDENSE r5 plants
    t(run(cmd_condense, dict(kbase, record=w("k14.md", good_k.replace(wm_sha, "deadbeef")),
                             watermark="COND-0@deadbeef")) != 0,
      "fix3: watermark sha deadbeef unbound to prior file refused (OPS-CONDENSE r5)")
    inst_file("cinst", "C-4", lifecycle="LANDED", own_minutes=1, estimated_minutes=5,
              done_at="2026-01-02T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("k15.md", good_k), **{"done-ids": "C-1,C-4"})) != 0,
      "fix3: LANDED instance counted refused, DONE exactly (OPS-CONDENSE r5)")
    inst_file("cinst", "C-5", lifecycle="DONE", own_minutes=-5, estimated_minutes=5,
              done_at="2026-01-02T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("k16.md", good_k), **{"done-ids": "C-1,C-5"})) != 0,
      "fix3: negative own_minutes inside positive sum refused (OPS-CONDENSE r5)")
    inst_file("cinst", "C-6", lifecycle="DONE", own_minutes=1, estimated_minutes=5,
              done_at="2025-12-31T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("k17.md", good_k), **{"done-ids": "C-1,C-6"})) != 0,
      "fix3: done-id dated before watermark refused (OPS-CONDENSE r5)")
    t(run(cmd_condense, dict(kbase, record=w("k18.md", good_k +
        "minutes: IMG-FIND own=10 estimate=10 count=2\n"))) != 0,
      "fix3: duplicate minutes line refused (OPS-CONDENSE r5)")
    board3 = w("LESSONS3.md", "not L-1010 Applied-by: IMG-FIND\n")
    t(run(cmd_condense, dict(kbase, record=w("k19.md", good_k), **{"lessons-board": board3})) != 0,
      "fix3: L-1010 substring board prose does not satisfy L-101 (OPS-CONDENSE r5)")
    board4 = w("LESSONS4.md", "| L-101 | Applied-by: x |\n")
    t(run(cmd_condense, dict(kbase, record=w("k20.md", good_k), **{"lessons-board": board4})) != 0,
      "fix3: Applied-by x names nobody real refused (OPS-CONDENSE r5)")
    t(run(cmd_condense, dict(kbase, record=w("k21.md", good_k.replace(
        "lesson: L-101 from C-1 check the board row exists",
        "lesson: L-101 ruling:banana gibberish lesson text")))) != 0,
      "fix3: lesson citing invented ruling:banana refused (OPS-CONDENSE r5)")
    t(run(cmd_condense, dict(kbase, record=w("k22.md", good_k +
        "ruling: estimates other carried-by: S9\n"))) != 0,
      "fix3: duplicate contradictory ruling line refused (OPS-CONDENSE r5)")
    for label, std_text in (("invented-group", '{"banana":[{"id":"S9"}]}'),
                            ("flat-numeric", '{"structure": 9}'),
                            ("heading", '# S9\n'),
                            ("dup-json-key", '{"structure":[{"id":"S9"}],"structure":[{"id":"S8"}]}')):
        stdx = w(f"STD-{label}.json", std_text)
        t(run(cmd_condense, dict(kbase, record=w(f"k-{label}.md", good_k), standards=stdx)) != 0,
          f"fix3: standards {label} refused (OPS-CONDENSE r5)")
    t(run(cmd_condense, dict(kbase, record=w("k23.md", good_k +
        "type-fix: BANANA-TYPE instance=FIX-2 owner=builder\n"))) != 0,
      "fix3: invented BANANA-TYPE fix refused (OPS-CONDENSE r5)")
    inst_file("cinst", "FIX-3", type_id="IMG-FIND", lifecycle="CANCELLED", owner="builder")
    inst_file("cinst", "FIX-4", type_id="IMG-FIND", lifecycle="DONE", owner="builder",
              done_at="2026-01-02T00:00:00")
    for fid in ("FIX-3", "FIX-4", "C-1"):
        t(run(cmd_condense, dict(kbase, record=w(f"k-{fid}.md", good_k +
            f"type-fix: IMG-FIND instance={fid} owner=builder\n"))) != 0,
          f"fix3: fix instance {fid} not freshly minted refused (OPS-CONDENSE r5)")
    t(run(cmd_condense, dict(kbase, record=w("k24.md", good_k.replace(
        "owner=reviewer", "owner=lead")))) != 0,
      "fix3: owner=lead unbound to minted instance refused (OPS-CONDENSE r5)")
    inst_file("cinst", "FIX-5", type_id="IMG-FIND", lifecycle="CLAIMABLE", owner="builder",
              parent_instance="COND-1", type_version=3,
              objective="fix image find lesson class",
              source=["plans/hq/plan/COND-1-condense.md"],
              target_files=["plans/job_instances/FIX-5.md"])
    t(run(cmd_condense, dict(kbase, record=w("k25.md", good_k +
        "type-fix: IMG-FIND instance=FIX-5 owner=builder\n"))) != 0,
      "fix3: minted fix file outside target_files refused (OPS-CONDENSE r5)")
    w("cinst/C-1-copy.md", read(os.path.join(d, "cinst/C-1.md")).replace("DONE", "CONDENSED"))
    t(run(cmd_condense, dict(kbase, record=w("k26.md", good_k))) != 0,
      "fix3: duplicate instance_id file shadowing refused (OPS-CONDENSE r5)")
    os.remove(os.path.join(d, "cinst/C-1-copy.md"))
    w("cinst/C-7.md", "---\ninstance_id: C-7\ntype_id: IMG-FIND\nlifecycle: CONDENSED\n"
      "lifecycle: DONE\nown_minutes: 1\nestimated_minutes: 5\n"
      "done_at: '2026-01-02T00:00:00'\n---\nbody\n")
    t(run(cmd_condense, dict(kbase, record=w("k27.md", good_k), **{"done-ids": "C-1,C-7"})) != 0,
      "fix3: duplicate YAML lifecycle key refused (OPS-CONDENSE r5)")
    os.remove(os.path.join(d, "cinst/C-7.md"))
    # condense submit note counts (OPS-CONDENSE r5)
    krec = w("krec.md", good_k)
    ksubmit = (f"instance=COND-1\nwatermark=COND-0@{wm_sha}\n"
               "lessons=1\nrulings=1\nfixes=1\n")
    knbase = {"instance": "COND-1", "key-lines-only": "yes", "condense-record": krec,
              "instance-file": self_inst,
              "note-name": "COND-1-submit.md",
              "exact-keys": "instance,watermark,lessons,rulings,fixes",
              "differs-from": krec, "contains": "instance=COND-1"}
    t(run(cmd_note, dict(knbase, record=w("COND-1-submit.md", ksubmit))) == 0,
      "fix3: condense submit note with record-bound counts accepted (OPS-CONDENSE r5)")
    t(run(cmd_note, dict(knbase, record=w("COND-1-submit.md",
        f"COND-1 COND-0@{wm_sha} gibberish token only\n"))) != 0,
      "fix3: gibberish token-only condense submit refused (OPS-CONDENSE r5)")
    # Noema OPS-CONDENSE r6 plants
    t(run(cmd_condense, dict(kbase, record=w("kr6a.md", good_k.replace(
        "ruling: estimates carried-by: S9", "ruling: approved carried-by: S9")))) != 0,
      "fix3: ruling approved common word refused (OPS-CONDENSE r6)")
    empty_rulings = w("RULINGS-EMPTY.md", "")
    t(run(cmd_condense, dict(kbase, record=w("kr6b.md", good_k.replace(
        "ruling: estimates carried-by: S9", "ruling: banana carried-by: S9")),
        rulings=empty_rulings)) != 0,
      "fix3: invented ruling with empty source refused (OPS-CONDENSE r6)")
    std_unrel = w("STD-UNREL.json",
                  '{"structure":[{"id":"S9","text":"unrelated pre-existing rule text"}]}')
    t(run(cmd_condense, dict(kbase, record=w("kr6c.md", good_k), standards=std_unrel)) != 0,
      "fix3: carried-by standard text unrelated to ruling refused (OPS-CONDENSE r6)")
    t(run(cmd_condense, dict(kbase, record=w("kr6d.md", good_k.replace(
        "carried-by: S9", "carried-by: S9 owed")))) != 0,
      "fix3: ruling carried-by plus owed refused (OPS-CONDENSE r6)")
    for label, extra in (("prose NOT condensed", "NOT condensed at all\n"),
                         ("unknown banana key", "banana: grape\n"),
                         ("capital Watermark key", "Watermark: banana\n")):
        t(run(cmd_condense, dict(kbase, record=w("kr6e.md", good_k + extra))) != 0,
          f"fix3: record {label} refused (OPS-CONDENSE r6)")
    for label, body in (("result FAILED plus banana key", ksubmit + "result=FAILED\nbanana=grape\n"),
                        ("leading-space duplicate instance", ksubmit + " instance=COND-999\n")):
        t(run(cmd_note, dict(knbase, record=w("COND-1-submit.md", body))) != 0,
          f"fix3: condense submit {label} refused (OPS-CONDENSE r6)")
    inst_file("cinst", "FIX-OLD", type_id="IMG-FIND", lifecycle="PLANNED", owner="builder")
    t(run(cmd_condense, dict(kbase, record=w("kr6f.md", good_k +
        "type-fix: IMG-FIND instance=FIX-OLD owner=builder\n"))) != 0,
      "fix3: old empty PLANNED fix reused refused (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/FIX-OLD.md"))
    inst_file("cinst", "FIX-STALE", type_id="IMG-FIND", lifecycle="CLAIMABLE", owner="builder",
              parent_instance="COND-1", type_version=1,
              objective="fix image find lesson class",
              source=["plans/hq/plan/COND-1-condense.md"],
              target_files=["plans/job_instances/FIX-STALE.md"])
    t(run(cmd_condense, dict(kbase, record=w("kr6g.md", good_k +
        "type-fix: IMG-FIND instance=FIX-STALE owner=builder\n"))) != 0,
      "fix3: stale type_version fix refused (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/FIX-STALE.md"))
    inst_file("cinst", "FIX-COND", type_id="IMG-FIND", lifecycle="CLAIMABLE", owner="builder",
              parent_instance="COND-1", type_version=3,
              objective="fix image find lesson class",
              source=["plans/hq/plan/COND-1-condense.md"],
              target_files=["plans/job_instances/FIX-COND.md"])
    self_cond = inst_file("cself2", "COND-1", type_id="OPS-CONDENSE", lifecycle="CLAIMED",
                          target_files=[board, std],
                          conditional_targets=["plans/job_instances/FIX-*.md"])
    t(run(cmd_condense, dict(kbase, record=w("kr6h.md", good_k +
        "type-fix: IMG-FIND instance=FIX-COND owner=builder\n"),
        **{"instance-file": self_cond})) == 0,
      "fix3: conditional_targets honest minted fix accepted (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/FIX-COND.md"))
    for label, fname, content in ((".MD hiding", "C-HIDE.MD", "x\n"),
                                  ("no-instance_id hiding", "C-NOID.md",
                                   "---\ntype_id: IMG-FIND\n---\nbody\n"),
                                  ("nested duplicate YAML keys", "C-NEST.md",
                                   "---\ninstance_id: C-NEST\nscope:\n  unit: a\n  unit: b\n---\nbody\n")):
        w(f"cinst/{fname}", content)
        t(run(cmd_condense, dict(kbase, record=w("kr6i.md", good_k))) != 0,
          f"fix3: instances join {label} refused (OPS-CONDENSE r6)")
        os.remove(os.path.join(d, "cinst", fname))
    os.makedirs(os.path.join(d, "cinst/subdir"), exist_ok=True)
    t(run(cmd_condense, dict(kbase, record=w("kr6j.md", good_k))) != 0,
      "fix3: instances subdirectory hiding refused (OPS-CONDENSE r6)")
    import shutil as _sh2; _sh2.rmtree(os.path.join(d, "cinst/subdir"))
    # objquest17: bound artifact subdirs are the real shape, hidden instance refuses
    os.makedirs(os.path.join(d, "cinst/C-1/briefs"), exist_ok=True)
    w("cinst/C-1/submit.md", "# submit, no front matter\n")
    w("cinst/C-1/briefs/P1.txt", "brief\n")
    os.makedirs(os.path.join(d, "cinst/C-1.files"), exist_ok=True)
    w("cinst/C-1.files/submit.md", "# legacy files submit\n")
    t(run(cmd_condense, dict(kbase, record=w("kr6j2.md", good_k))) == 0,
      "objquest17: bound artifact subdirs <id>/ and <id>.files/ accepted")
    w("cinst/C-1/hidden.md", "---\ninstance_id: C-HIDDEN\ntype_id: IMG-FIND\n---\nbody\n")
    t(run(cmd_condense, dict(kbase, record=w("kr6j3.md", good_k))) != 0,
      "objquest17: hidden instance_id in artifact subdir refused")
    os.remove(os.path.join(d, "cinst/C-1/hidden.md"))
    _sh2.rmtree(os.path.join(d, "cinst/C-1")); _sh2.rmtree(os.path.join(d, "cinst/C-1.files"))
    board_dup = w("LESSONS-DUP.md",
                  "| L-101 | check the board row exists | Applied-by: banana |\n"
                  "| L-101 | check the board row exists | Applied-by: lead |\n")
    t(run(cmd_condense, dict(kbase, record=w("kr6k.md", good_k),
                             **{"lessons-board": board_dup})) != 0,
      "fix3: duplicate board rows last-wins refused (OPS-CONDENSE r6)")
    std_dup = w("STD-DUP.json", '{"structure":[{"id":"S9","text":"estimates cap"},'
                                '{"id":"S9","text":"estimates cap"}]}')
    t(run(cmd_condense, dict(kbase, record=w("kr6l.md", good_k), standards=std_dup)) != 0,
      "fix3: duplicate standard id rows refused (OPS-CONDENSE r6)")
    std_extra = w("STD-EXTRA.json",
                  '{"standards":{"structure":[{"id":"S9","text":"estimates cap"}]},'
                  '"banana":[{"id":"S8"}]}')
    t(run(cmd_condense, dict(kbase, record=w("kr6m.md", good_k), standards=std_extra)) != 0,
      "fix3: extra top-level group beside standards{} refused (OPS-CONDENSE r6)")
    empty_catalog = w("ASSIGNMENT-EMPTY.md", "# empty\n")
    t(run(cmd_condense, dict(kbase, record=w("kr6n.md", good_k +
        "type-fix: BANANA-TYPE instance=FIX-2 owner=builder\n"),
        catalog=empty_catalog)) != 0,
      "fix3: empty catalog BANANA-TYPE fix refused (OPS-CONDENSE r6)")
    inst_file("cinst", "C-BANANA", type_id="BANANA-TYPE", lifecycle="DONE",
              own_minutes=1, estimated_minutes=5, done_at="2026-01-02T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("kr6o.md", good_k),
                             **{"done-ids": "C-1,C-BANANA"})) != 0,
      "fix3: DONE BANANA-TYPE minutes refused (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/C-BANANA.md"))
    inst_file("cinst", "C-FUTURE", lifecycle="DONE", own_minutes=1, estimated_minutes=5,
              done_at="2999-01-01T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("kr6p.md", good_k),
                             **{"done-ids": "C-1,C-FUTURE"})) != 0,
      "fix3: future done_at refused (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/C-FUTURE.md"))
    inst_file("cinst", "C-ZERO", lifecycle="DONE", own_minutes=0, estimated_minutes=5,
              done_at="2026-01-02T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("kr6q.md", good_k),
                             **{"done-ids": "C-1,C-ZERO"})) != 0,
      "fix3: zero own_minutes refused (OPS-CONDENSE r6)")
    os.remove(os.path.join(d, "cinst/C-ZERO.md"))
    self_notarget = inst_file("cself3", "COND-1", type_id="OPS-CONDENSE",
                              lifecycle="CLAIMED",
                              target_files=["plans/job_instances/FIX-1.md"])
    t(run(cmd_condense, dict(kbase, record=w("kr6r.md", good_k),
                             **{"instance-file": self_notarget})) != 0,
      "fix3: board/standards absent from target_files refused (OPS-CONDENSE r6)")
    t(run(cmd_condense, dict(kbase, record=w("kr6s.md", good_k.replace(
        "lesson: L-101 from C-1 check the board row exists",
        "lesson: L-101 from C-1 gibberish words entirely unrelated")))) != 0,
      "fix3: gibberish lesson board text mismatch refused (OPS-CONDENSE r6)")
    # Noema OPS-CONDENSE r7 plants
    for label, ruling_line in (
            ("duplicate carried-by", "ruling: estimates carried-by: S9 carried-by: S9"),
            ("not-owed", "ruling: estimates not-owed"),
            ("owed-banana", "ruling: estimates owed-banana"),
            ("extra words", "ruling: estimates cap carried-by: S9")):
        t(run(cmd_condense, dict(kbase, record=w("kr7a.md", good_k.replace(
            "ruling: estimates carried-by: S9", ruling_line)))) != 0,
          f"fix4: ruling {label} refused, exact grammar (OPS-CONDENSE r7)")
    std_neg = w("STD-NEG.json",
                '{"structure":[{"id":"S9","text":"never apply estimates rejected"}]}')
    t(run(cmd_condense, dict(kbase, record=w("kr7b.md", good_k),
                             standards=std_neg)) != 0,
      "fix4: carried-by standard negating the ruling refused (OPS-CONDENSE r7)")
    std_embed = w("STD-EMBED.json",
                  '{"structure":[{"id":"S9","text":"xcap every estimate at ten minutesx"}]}')
    t(run(cmd_condense, dict(kbase, record=w("kr7c.md", good_k),
                             standards=std_embed)) != 0,
      "fix4: ruling text embedded inside longer words refused (OPS-CONDENSE r7)")
    t(run(cmd_condense, dict(kbase, record=w("kr7d.md", good_k.replace(
        "from C-1 check", "from C-1-extra check")))) != 0,
      "fix4: lesson citing C-1-extra does not cite DONE C-1 (OPS-CONDENSE r7)")
    t(run(cmd_condense, dict(kbase, record=w("kr7e.md", good_k +
        "lesson: L-0101 from C-1 check the board row exists\n"))) != 0,
      "fix4: leading-zero lesson L-0101 refused (OPS-CONDENSE r7)")
    board_2applied = w("LESSONS-2APPLIED.md",
                       "| L-101 | check the board row exists | Applied-by: banana | Applied-by: lead |\n")
    t(run(cmd_condense, dict(kbase, record=w("kr7f.md", good_k),
                             **{"lessons-board": board_2applied})) != 0,
      "fix4: board row with two Applied-by cells refused (OPS-CONDENSE r7)")
    for label, extra in (("heading", "# L-101 contradictory heading row\n"),
                         ("bold", "**L-101** contradictory bold row\n")):
        board_hb = w(f"LESSONS-{label}.md",
                     "| L-101 | check the board row exists | Applied-by: IMG-FIND |\n" + extra)
        t(run(cmd_condense, dict(kbase, record=w("kr7g.md", good_k),
                                 **{"lessons-board": board_hb})) != 0,
          f"fix4: {label} duplicate board row refused (OPS-CONDENSE r7)")
    self_wrong = inst_file("cself9", "COND-999", type_id="OPS-CONDENSE",
                           lifecycle="CLAIMED",
                           target_files=["plans/job_instances/FIX-1.md", board, std])
    t(run(cmd_condense, dict(kbase, record=w("kr7h.md", good_k),
                             **{"instance-file": self_wrong})) != 0,
      "fix4: instance-file COND-999 against instance COND-1 refused (OPS-CONDENSE r7)")
    t(run(cmd_note, dict(knbase, record=w("COND-1-submit.md", ksubmit),
                         **{"instance-file": self_wrong})) != 0,
      "fix4: submit COND-1 beside instance-file COND-999 refused (OPS-CONDENSE r7)")
    self_bare = inst_file("cself10", "COND-1", type_id="OPS-CONDENSE",
                          lifecycle="CLAIMED",
                          target_files=["LESSONS.md", "STANDARDS.json",
                                        "plans/job_instances/FIX-1.md"])
    t(run(cmd_condense, dict(kbase, record=w("kr7i.md", good_k),
                             **{"instance-file": self_bare})) != 0,
      "fix4: bare lessons.md/standards.json target suffix refused (OPS-CONDENSE r7)")
    w("cinst/ZZZ.md", "---\n" + yaml.safe_dump(
        {"instance_id": "FIX-ZZZ", "type_id": "IMG-FIND", "lifecycle": "CLAIMABLE",
         "owner": "builder", "parent_instance": "COND-1", "type_version": 3,
         "objective": "fix image find lesson class",
         "source": ["plans/hq/plan/COND-1-condense.md"],
         "target_files": ["plans/job_instances/FIX-ZZZ.md"]}) + "---\nbody\n")
    t(run(cmd_condense, dict(kbase, record=w("kr7j.md", good_k +
        "type-fix: IMG-FIND instance=FIX-ZZZ owner=builder\n"))) != 0,
      "fix4: fix instance file ZZZ.md unbound to id refused (OPS-CONDENSE r7)")
    os.remove(os.path.join(d, "cinst/ZZZ.md"))
    inst_file("cinst", "FIX-BANANA", type_id="IMG-FIND", lifecycle="CLAIMABLE",
              owner="builder", parent_instance="COND-1", type_version=3,
              objective="alpha beta gamma", source=["banana"],
              target_files=["banana"], claimed_at="2020-01-01T00:00:00")
    t(run(cmd_condense, dict(kbase, record=w("kr7k.md", good_k +
        "type-fix: IMG-FIND instance=FIX-BANANA owner=builder\n"))) != 0,
      "fix4: fix banana source/target claimed_at 2020 refused (OPS-CONDENSE r7)")
    os.remove(os.path.join(d, "cinst/FIX-BANANA.md"))
    for label, body in (("colon-form", ksubmit.replace("=", ": ")),
                        ("spaced-form", ksubmit.replace("=", " = "))):
        t(run(cmd_note, dict(knbase, record=w("COND-1-submit.md", body))) != 0,
          f"fix4: condense submit {label} refused, equals only (OPS-CONDENSE r7)")
    # note
    t(run(cmd_note, {"record": w("n.md", "OPS-X-1 done builder 10\n"),
                     "instance": "OPS-X-1", "contains": "builder"}) == 0, "note good")
    t(run(cmd_note, {"record": w("n2.md", " \n"), "instance": "OPS-X-1"}) != 0,
      "note whitespace refused")
    t(run(cmd_note, {"record": w("n6.md", "OPS-X-1 answered r-1000\n"),
                     "instance": "OPS-X-1", "contains": "r-100"}) != 0,
      "note contains r-100 does not match inside r-1000")
    t(run(cmd_note, {"record": w("n7.md", "OPS-D-1\nplan_sha=abc\nlane_totals=builder:10\nblockers=none\n"),
                     "instance": "OPS-D-1",
                     "contains": "plan_sha=abc,lane_totals=,blockers="}) == 0,
      "note contains key= key lines accepted (OPS-PLAN-HOUR r2: not substrings)")
    recp = w("repair-note.md", good)
    t(run(cmd_note, {"record": w("n4.md", "OPS-X-1 X-1\n"), "instance": "OPS-X-1",
                     "contains": "X-1", "repair-record": recp}) != 0,
      "note without record cause/state-after refused")
    t(run(cmd_note, {"record": w("n5.md",
        "OPS-X-1 X-1\ncause: worker died mid render\nstate-after: CLAIMABLE\n"), "instance": "OPS-X-1",
        "contains": "X-1", "repair-record": recp}) == 0,
      "note carrying cause and state-after accepted")
    # Noema OPS-PLAN-HOUR r2: lane_totals/blockers are key lines, not substrings
    t(run(cmd_note, {"record": w("n8.md", "OPS-X-1\nhour=2026-12-16T09\nday_plan_sha=abc\nlane_totals=builder:10\nblockers=none\n"),
                     "instance": "OPS-X-1",
                     "contains": "hour=2026-12-16T09,day_plan_sha=abc,lane_totals=,blockers="}) == 0,
      "note key lines accepted")
    t(run(cmd_note, {"record": w("n9.md", "OPS-X-1 hour=2026-12-16T09 day_plan_sha=abc lane_totals= blockers=\n"),
                     "instance": "OPS-X-1",
                     "contains": "hour=2026-12-16T09,day_plan_sha=abc,lane_totals=,blockers="}) != 0,
      "note substring key tokens refused")
    # manifesto (Noema OPS-MANIFESTO r2 plants)
    mstamps = w("active.jsonl", "\n".join(json.dumps(x) for x in [
        {"run": "tldr", "start": "2026-12-14T09:00:00"},
        {"run": "tldr", "end": "2026-12-14T09:20:00", "items": 3},
        {"run": "w2", "start": "2026-12-14T09:10:00"},
        {"run": "w2", "end": "2026-12-14T09:30:00", "items": 2}]) + "\n")
    mhist = w("history.jsonl", "\n".join(json.dumps(x) for x in [
        {"at": "2026-12-14T09:05:00", "job": "sz-tldr-5min", "tier": "STANDARD", "output_count": 3},
        {"at": "2026-12-14T09:25:00", "job": "sz-tldr-5min", "tier": "STANDARD", "output_count": 2},
        {"at": "2026-12-14T10:05:00", "job": "sz-tldr-5min", "tier": "STANDARD", "output_count": 9}]) + "\n")
    mstd = w("mstd.json", json.dumps({"standards": {"structure": [
        {"key": "report_tier_minimal_max_lines", "value": 12},
        {"key": "report_tier_standard_max_lines", "value": 30},
        {"key": "report_tier_full_max_lines", "value": 60},
        {"key": "chart_columns", "value": 2},
        {"key": "chart_phone_width_px", "value": 390},
        {"key": "chart_min_width_px", "value": 800},
        {"key": "chart_min_height_px", "value": 400}],
        "audio": [{"key": "voice_note_dir", "value": "voice"}]}}))
    # union 09:00-09:30 = 30 active (not 20+20), runs 2, reports 2, items 5, idle 09:30-10:00
    good_m = ("[MANIFESTO · STANDARD]\n"
              "[Scene JSON](https://example.com/s.json) · [Player](https://example.com/p.js) · [Live video](https://example.com/)\n"
              "hour: 2026-12-14T09\nactive_minutes: 30\nruns: 2\nreports: 2\nitems: 5\n"
              "## Account\nThe lead spent the first half hour fixing types and answering reviews.\n"
              "idle: 09:30-10:00 cause=waiting on reviewer verdicts source=blocker\n")
    mbase = {"hour": "2026-12-14T09", "stamps": mstamps, "history": mhist,
             "standards": mstd, "instance": "OPS-MANIFESTO-1"}
    t(run(cmd_manifesto_report, dict(mbase, record=w("m.md", good_m))) == 0,
      "manifesto good (union active, recomputed counts)")
    t(run(cmd_manifesto_report, dict(mbase, record=w("m2.md", good_m.replace("active_minutes: 30", "active_minutes: 9999")))) != 0,
      "manifesto planted active_minutes 9999 refused")
    t(run(cmd_manifesto_report, dict(mbase, record=w("m3.md", good_m.replace("hour: 2026-12-14T09", "hour: 2026-12-14T09EVIL")))) != 0,
      "manifesto planted hour EVIL suffix refused")
    t(run(cmd_manifesto_report, dict(mbase, record=w("m4.md", good_m.replace("[MANIFESTO · STANDARD]", "[MANIFESTO · MINIMAL]")))) != 0,
      "manifesto MINIMAL with active minutes refused")
    nolinks = good_m.splitlines(); nolinks[1] = "junk with no links"
    t(run(cmd_manifesto_report, dict(mbase, record=w("m5.md", "\n".join(nolinks) + "\n"))) != 0,
      "manifesto missing links line refused")
    t(run(cmd_manifesto_report, dict(mbase, record=w("m6.md", good_m.replace("idle: 09:30-10:00", "idle: 09:40-10:00")))) != 0,
      "manifesto invented idle gap refused")
    mh = w("mh.jsonl", json.dumps({"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1",
           "tier": "STANDARD", "active_minutes": 30, "items": 5,
           "at": "2026-12-14T10:01:00-05:00"}) + "\n")
    mhbase = {"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1",
              "manifesto": os.path.join(d, "m.md")}
    t(run(cmd_manifesto_history, dict(mhbase, record=mh)) == 0,
      "manifesto-history exactly once, bound to manifesto, accepted")
    mh2 = w("mh2.jsonl", read(mh) + read(mh))
    t(run(cmd_manifesto_history, dict(mhbase, record=mh2)) != 0,
      "manifesto-history duplicate append refused")
    # OPS-MANIFESTO r4 plants
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh3.jsonl",
        json.dumps({"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1"}) + "\n"))) != 0,
      "manifesto-history bare hour+instance line refused (r4)")
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh4.jsonl", json.dumps(
        {"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1", "tier": "banana",
         "active_minutes": 9999, "items": -5, "at": "banana"}) + "\n"))) != 0,
      "manifesto-history banana tier/active/items/at refused (r4)")
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh5.jsonl", read(mh) + json.dumps(
        {"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-2", "tier": "STANDARD",
         "active_minutes": 30, "items": 5, "at": "2026-12-14T10:02:00-05:00"}) + "\n"))) != 0,
      "manifesto-history second same-hour manifesto, other instance, refused (r4)")
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh6.jsonl",
        '{"hour": "2026-12-14T08", "hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1",'
        ' "tier": "STANDARD", "active_minutes": 30, "items": 5,'
        ' "at": "2026-12-14T10:01:00-05:00"}\n'))) != 0,
      "manifesto-history duplicate JSON hour keys refused (r4)")
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh7.jsonl",
        "garbage line\n" + read(mh)))) != 0,
      "manifesto-history garbage line around append refused (r4)")
    t(run(cmd_manifesto_history, dict(mhbase, record=w("mh8.jsonl", json.dumps(
        {"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-1", "tier": "FULL",
         "active_minutes": 30, "items": 5, "at": "2026-12-14T10:01:00-05:00"}) + "\n"))) != 0,
      "manifesto-history tier not bound to manifesto refused (r4)")
    # r4 timezone: offset-aware NY stamps inside their NY hour; honest seals,
    # zero-activity MINIMAL over the worked hour refuses
    ostamps = w("ostamps.jsonl", "\n".join(json.dumps(x) for x in [
        {"run": "tldr", "start": "2026-12-14T09:00:00-05:00"},
        {"run": "tldr", "end": "2026-12-14T09:30:00-05:00", "items": 3}]) + "\n")
    ohist = w("ohist.jsonl", json.dumps(
        {"at": "2026-12-14T09:05:00-05:00", "job": "sz-tldr-5min",
         "tier": "STANDARD", "output_count": 3}) + "\n")
    obase = {"hour": "2026-12-14T09", "stamps": ostamps, "history": ohist,
             "standards": mstd, "instance": "OPS-MANIFESTO-1"}
    good_o = good_m.replace("runs: 2", "runs: 1").replace("reports: 2", "reports: 1") \
                   .replace("items: 5", "items: 3")
    t(run(cmd_manifesto_report, dict(obase, record=w("mo.md", good_o))) == 0,
      "manifesto offset-aware NY stamps honest active 30 accepted (r4)")
    zero_m = ("[MANIFESTO · MINIMAL]\n" + good_m.splitlines()[1] + "\n"
              "hour: 2026-12-14T09\nactive_minutes: 0\nruns: 0\nreports: 0\nitems: 0\n"
              "## Account\nNothing at all happened during this quiet hour today.\n"
              "idle: 09:00-10:00 cause=waiting on reviewer verdicts source=blocker\n")
    t(run(cmd_manifesto_report, dict(obase, record=w("mz.md", zero_m))) != 0,
      "manifesto zero-activity MINIMAL over worked NY hour refused (r4)")
    # r4 strict stamps/history
    for label, stamps, hist in [
        ("negative output_count", ostamps, w("hneg.jsonl", json.dumps(
            {"at": "2026-12-14T09:05:00-05:00", "output_count": -5}) + "\n")),
        ("float output_count 2.9", ostamps, w("hfloat.jsonl", json.dumps(
            {"at": "2026-12-14T09:05:00-05:00", "output_count": 2.9}) + "\n")),
        ("duplicate output_count keys", ostamps, w("hdup.jsonl",
            '{"at": "2026-12-14T09:05:00-05:00", "output_count": 999, "output_count": 3}\n')),
        ("garbage history line", ostamps, w("hgarb.jsonl", "garbage\n" + read(ohist))),
        ("duplicated stamps", w("sdup.jsonl", read(ostamps) + read(ostamps)), ohist),
        ("unclosed run", w("sopen.jsonl", json.dumps(
            {"run": "tldr", "start": "2026-12-14T09:00:00-05:00"}) + "\n"), ohist),
        ("garbage stamp line", w("sgarb.jsonl", "garbage\n" + read(ostamps)), ohist)]:
        t(run(cmd_manifesto_report, dict(obase, stamps=stamps, history=hist,
              record=os.path.join(d, "mo.md"))) != 0,
          f"manifesto strict parse: {label} refused (r4)")
    t(run(cmd_manifesto_report, dict(obase, standards=w("mstd2.json", json.dumps(
        {"standards": {"structure": [
            {"key": "report_tier_minimal_max_lines", "value": 12},
            {"key": "report_tier_standard_max_lines", "value": 30},
            {"key": "report_tier_full_max_lines", "value": 60}]}})),
        record=os.path.join(d, "mo.md"))) != 0,
      "manifesto standards missing chart/audio keys refused (r4)")
    t(run(cmd_manifesto_history, {"record": mh, "hour": "2026-12-14T09", "instance": "X", "absent": "yes"}) != 0,
      "manifesto-history already-sealed refused")
    t(run(cmd_manifesto_history, {"record": mh, "hour": "2026-12-14T10", "instance": "X", "absent": "yes"}) == 0,
      "manifesto-history absent hour accepted")
    mnote = lambda **kw: w("mnote.md", "".join(f"{k}: {v}\n" for k, v in
        {"instance": "OPS-MANIFESTO-1", "hour": "2026-12-14T09", "tier": "STANDARD",
         "active_minutes": "30", **kw}.items()))
    mnbase = {"instance": "OPS-MANIFESTO-1", "hour": "2026-12-14T09",
              "manifesto": os.path.join(d, "m.md")}
    t(run(cmd_manifesto_note, dict(mnbase, record=mnote())) == 0,
      "manifesto-note bound tier/active accepted (r3)")
    t(run(cmd_manifesto_note, dict(mnbase, record=mnote(tier="FULL", active_minutes="9999"))) != 0,
      "manifesto-note tier FULL + active_minutes 9999 refused (r3 plant)")
    t(run(cmd_manifesto_note, dict(mnbase, record=mnote(active_minutes="31"))) != 0,
      "manifesto-note active off by one refused (r3)")
    # OPS-MANIFESTO r5 plants: contradictory extras, semantic duplicates,
    # count-escaping history lines, fall-back ambiguous hour
    for label, doc in [
        ("capitalised Active_minutes", good_m + "Active_minutes: 9999\n"),
        ("second idle line same gap", good_m + "idle: 09:30-10:00 cause=banana banana banana source=blocker\n"),
        ("result FAILED", good_m + "result: FAILED\n")]:
        t(run(cmd_manifesto_report, dict(mbase, record=w("mr5.md", doc))) != 0,
          f"manifesto {label} refused (r5)")
    t(run(cmd_manifesto_report, dict(obase, stamps=w("ssem.jsonl", read(ostamps) +
        '{"extra": 1, "end": "2026-12-14T09:30:00-05:00", "run": "tldr", "items": 3}\n'),
        record=os.path.join(d, "mo.md"))) != 0,
      "manifesto semantic duplicate stamp reordered+extra key refused (r5)")
    for label, hist in [
        ("semantic duplicate history", read(ohist) +
            '{"output_count": 3, "extra": 1, "job": "sz-tldr-5min", "at": "2026-12-14T09:05:00-05:00"}\n'),
        ("history line no at", read(ohist) + json.dumps(
            {"job": "sz-tldr-5min", "output_count": 99}) + "\n"),
        ("hour-keyed output_count line", read(ohist) + json.dumps(
            {"hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-9", "tier": "STANDARD",
             "active_minutes": 30, "items": 3, "output_count": 99,
             "at": "2026-12-14T09:40:00-05:00"}) + "\n")]:
        t(run(cmd_manifesto_report, dict(obase, history=w("hr5.jsonl", hist),
              record=os.path.join(d, "mo.md"))) != 0,
          f"manifesto {label} refused (r5)")
    mhgood = json.loads(read(mh))
    for label, hist in [
        ("extra result FAILED + output_count keys", json.dumps(
            dict(mhgood, result="FAILED", output_count=99)) + "\n"),
        ("at in 2020 before hour ends", json.dumps(
            dict(mhgood, at="2020-01-01T00:00:00-05:00")) + "\n"),
        ("capitalised Hour second line", read(mh) + json.dumps(
            {"Hour": "2026-12-14T09", "instance": "OPS-MANIFESTO-2", "tier": "FULL",
             "active_minutes": 60, "items": 99, "at": "2026-12-14T10:02:00-05:00"}) + "\n"),
        ("hour-keyed output_count inside hour", json.dumps(
            dict(mhgood, output_count=99, at="2026-12-14T09:40:00-05:00")) + "\n"),
        ("history line no at", json.dumps(
            {"job": "sz-tldr-5min", "output_count": 99}) + "\n" + read(mh))]:
        t(run(cmd_manifesto_history, dict(mhbase, record=w("mhr5.jsonl", hist))) != 0,
          f"manifesto-history {label} refused (r5)")
    t(run(cmd_manifesto_note, dict(mnbase, record=mnote() )) == 0,
      "manifesto-note still accepted (r5 control)")
    t(run(cmd_manifesto_note, dict(mnbase, record=w("mnote2.md",
        read(os.path.join(d, "mnote.md")) + "Active_minutes: 9999\n"))) != 0,
      "manifesto-note capitalised Active_minutes refused (r5)")
    t(run(cmd_manifesto_note, dict(mnbase, record=mnote(result="DONE but nothing was written"))) != 0,
      "manifesto-note result not exactly a sealed value refused (r5)")
    # fall-back 2026-11-01: first 01:00 EDT (-04), second 01:00 EST (-05)
    def fb(off, idle):
        stamps = w(f"fb{off}.jsonl", "\n".join(json.dumps(x) for x in [
            {"run": "tldr", "start": f"2026-11-01T01:00:00{off}"},
            {"run": "tldr", "end": f"2026-11-01T01:30:00{off}", "items": 3}]) + "\n")
        hist = w(f"fbh{off}.jsonl", json.dumps(
            {"at": f"2026-11-01T01:05:00{off}", "job": "sz-tldr-5min",
             "tier": "STANDARD", "output_count": 3}) + "\n")
        doc = ("[MANIFESTO \u00b7 STANDARD]\n" + good_m.splitlines()[1] + "\n"
               f"hour: 2026-11-01T01{off}\nactive_minutes: 30\nruns: 1\nreports: 1\nitems: 3\n"
               "## Account\nThe lead spent the first half hour fixing types and answering reviews.\n"
               f"idle: {idle} cause=waiting on reviewer verdicts source=blocker\n")
        return stamps, hist, w(f"fb{off}.md", doc)
    for off, idle in [("-04", "01:30-01:00"), ("-05", "01:30-02:00")]:
        fstamps, fhist, fdoc = fb(off, idle)
        t(run(cmd_manifesto_report, {"hour": f"2026-11-01T01{off}", "stamps": fstamps,
              "history": fhist, "standards": mstd, "instance": "OPS-MANIFESTO-1",
              "record": fdoc}) == 0,
          f"manifesto fall-back occurrence {off} honest active 30 seals (r5)")
    fstamps, fhist, fdoc = fb("-05", "01:30-02:00")
    t(run(cmd_manifesto_report, {"hour": "2026-11-01T01", "stamps": fstamps,
          "history": fhist, "standards": mstd, "instance": "OPS-MANIFESTO-1",
          "record": fdoc}) != 0,
      "manifesto bare ambiguous fall-back slice refused (r5)")
    fbh = w("fbhist.jsonl", json.dumps(
        {"hour": "2026-11-01T01-04", "instance": "OPS-MANIFESTO-1", "tier": "STANDARD",
         "active_minutes": 30, "items": 3, "at": "2026-11-01T01:01:00-05:00"}) + "\n")
    t(run(cmd_manifesto_history, {"record": fbh, "hour": "2026-11-01T01-05",
          "instance": "X", "absent": "yes"}) == 0,
      "manifesto-history absent gate: second occurrence still open after first seals (r5)")
    t(run(cmd_manifesto_history, {"record": fbh, "hour": "2026-11-01T01-04",
          "instance": "X", "absent": "yes"}) != 0,
      "manifesto-history absent gate: first occurrence already sealed (r5)")
    t(run(cmd_manifesto_history, {"record": fbh, "hour": "2026-11-01T01",
          "instance": "X", "absent": "yes"}) != 0,
      "manifesto-history bare ambiguous slice refused (r5)")
    fbh2 = w("fbhist2.jsonl", read(fbh) + json.dumps(
        {"hour": "2026-11-01T01-05", "instance": "OPS-MANIFESTO-2", "tier": "STANDARD",
         "active_minutes": 30, "items": 3, "at": "2026-11-01T02:01:00-05:00"}) + "\n")
    t(run(cmd_manifesto_history, {"record": fbh2, "hour": "2026-11-01T01-05",
          "instance": "OPS-MANIFESTO-2", "manifesto": fdoc}) == 0,
      "manifesto-history second fall-back occurrence append bound and seals (r5)")
    zero_fb = ("[MANIFESTO \u00b7 MINIMAL]\n" + good_m.splitlines()[1] + "\n"
               "hour: 2026-11-01T01-05\nactive_minutes: 0\nruns: 0\nreports: 0\nitems: 0\n"
               "## Account\nNothing at all happened during this quiet hour today.\n"
               "idle: 01:00-02:00 cause=waiting on reviewer verdicts source=blocker\n")
    t(run(cmd_manifesto_report, {"hour": "2026-11-01T01-05", "stamps": w("fbempty.jsonl", ""),
          "history": w("fbemptyh.jsonl", ""), "standards": mstd,
          "instance": "OPS-MANIFESTO-1", "record": w("fbzero.md", zero_fb)}) == 0,
      "manifesto zero MINIMAL second fall-back occurrence seals (r5)")
    # chart: two content columns + white gutter vs solid black
    def ppm(name, fn):
        W, H = 800, 400
        raw = bytearray()
        for y in range(H):
            for x in range(W):
                v = fn(x, y); raw += bytes((v, v, v))
        path = os.path.join(d, name); open(path, "wb").write(b"P6\n800 400\n255\n" + bytes(raw)); return path
    chart = ppm("chart.ppm", lambda x, y: 255 if 384 <= x < 416 else (0 if (x // 40 + y // 40) % 2 else 200))
    t(run(cmd_chart_columns, {"record": chart, "columns": "2", "phone-width": "390"}) == 0,
      "chart two columns accepted")
    black = ppm("black.ppm", lambda x, y: 0)
    t(run(cmd_chart_columns, {"record": black, "columns": "2", "phone-width": "390"}) != 0,
      "chart solid black refused")
    # OPS-MANIFESTO r4: chart tokens bound to standards, positive
    cbase = {"record": chart, "columns": "2", "phone-width": "390",
             "standards": mstd, "min-w": "800", "min-h": "400"}
    t(run(cmd_chart_columns, cbase) == 0,
      "chart tokens equal to standards accepted (r4)")
    for label, over in [("columns 0", {"columns": "0"}),
                        ("phone-width 0", {"phone-width": "0"}),
                        ("min tokens 0/0", {"min-w": "0", "min-h": "0"}),
                        ("columns token != standards", {"columns": "3"}),
                        ("phone token != standards", {"phone-width": "100"}),
                        ("min-w token != standards", {"min-w": "80"})]:
        t(run(cmd_chart_columns, dict(cbase, **over)) != 0,
          f"chart {label} refused (r4)")
    # voice + spoken script
    import subprocess as _sp
    voice = os.path.join(d, "voice.mp3")
    _sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", voice], check=True)
    t(run(cmd_spoken_script, {"record": w("script.txt", "the hour went well today\n"),
                              "voice": voice}) == 0,
      "spoken script accepted")
    t(run(cmd_spoken_script, {"record": w("script2.txt", "see https://example.com/plans for the full hour account today\n"),
                              "voice": voice}) != 0,
      "spoken script URL refused")
    t(run(cmd_spoken_script, {"record": w("script3.txt", "note r-814 fixed OPS-PLAN-HOUR in the plans folder today\n"),
                              "voice": voice}) != 0,
      "spoken script ids refused")

    for label, script in [
        ("lowercase type id + digit string", "the ops-plan-hour job fixed 9999 things in the hour today\n"),
        ("backslash path", "see plans\\hq\\note for the full hour account today please\n"),
        ("digit string alone", "the lead fixed ninety nine types and 12 reviews today\n")]:
        t(run(cmd_spoken_script, {"record": w("scriptr5.txt", script),
                                  "voice": voice}) != 0,
          f"spoken script {label} refused (r5)")
    # OPS-MANIFESTO r6 plants
    for label, extra in [
        ("heading active", "## active_minutes: 9999\n"), ("bullet active", "- active_minutes: 9999\n"),
        ("checkbox active", "- [ ] active_minutes: 9999\n"), ("bold active", "**active_minutes:** 9999\n"),
        ("table active", "| active_minutes | 9999 |\n"), ("blockquote active", "> active_minutes: 9999\n"),
        ("equals active", "active_minutes = 9999\n"), ("hyphenated active", "active-minutes: 9999\n"),
        ("checkbox result FAILED", "- [ ] result: FAILED\n"), ("heading result FAILED", "## result: FAILED\n"),
        ("bold result FAILED", "**result:** FAILED\n"), ("equals result FAILED", "result = FAILED\n"),
        ("status FAILED", "status: FAILED\n"), ("verdict FAILED", "verdict: FAILED\n"),
        ("lifecycle FAILED", "lifecycle: FAILED\n"), ("tier MINIMAL line", "tier: MINIMAL\n"),
        ("instance OTHER-9 line", "instance: OTHER-9\n"), ("winner key", "winner: banana\n"),
        ("second FULL header", "[MANIFESTO \u00b7 FULL]\n")]:
        t(run(cmd_manifesto_report, dict(mbase, record=w("mr6.md", good_m + extra))) != 0,
          f"manifesto {label} refused (r6)")
    t(run(cmd_manifesto_report, dict(mbase, record=w("mr6b.md",
        good_m.replace("[MANIFESTO \u00b7 STANDARD]", "[MANIFESTO \u00b7 STANDARD] FAILED")))) != 0,
      "manifesto FAILED trailing tier header refused (r6)")
    t(run(cmd_manifesto_report, dict(mbase, record=w("mr6c.md", good_m))) == 0,
      "manifesto honest still seals (r6 control)")
    for label, extra in [
        ("heading active", "## active_minutes: 9999\n"), ("table active", "| active_minutes | 9999 |\n"),
        ("hyphenated active", "active-minutes: 9999\n"), ("bullet tier FULL", "- tier: FULL\n"),
        ("bold result FAILED", "**result:** FAILED\n"), ("equals result FAILED", "result = FAILED\n"),
        ("status FAILED", "status: FAILED\n"), ("winner key", "winner: banana\n"),
        ("blockquote hour banana", "> hour: banana\n")]:
        t(run(cmd_manifesto_note, dict(mnbase, record=w("mnoter6.md",
            read(os.path.join(d, "mnote.md")) + extra))) != 0,
          f"manifesto-note {label} refused (r6)")
    for label, hist in [
        ("offset-spelled second same-hour line", read(mh) + json.dumps(
            {"hour": "2026-12-14T09-05", "instance": "OPS-MANIFESTO-2", "tier": "FULL",
             "active_minutes": 60, "items": 99, "at": "2026-12-14T10:02:00-05:00"}) + "\n"),
        ("at in 2999", json.dumps(dict(mhgood, at="2999-01-01T00:00:00-05:00")) + "\n"),
        ("at bare next-day date", json.dumps(dict(mhgood, at="2026-12-15")) + "\n")]:
        t(run(cmd_manifesto_history, dict(mhbase, record=w("mhr6.jsonl", hist))) != 0,
          f"manifesto-history {label} refused (r6)")
    t(run(cmd_manifesto_history, {"record": w("mhabs.jsonl", json.dumps(
            {"hour": "2026-12-14T09-05", "instance": "OPS-MANIFESTO-2", "tier": "FULL",
             "active_minutes": 60, "items": 99, "at": "2026-12-14T10:02:00-05:00"}) + "\n"),
          "hour": "2026-12-14T09", "instance": "X", "absent": "yes"}) != 0,
      "manifesto-history absent gate offset-spelled sealed hour refused (r6)")
    t(run(cmd_manifesto_report, dict(obase, stamps=w("spair.jsonl", read(ostamps) + json.dumps(
            {"run": "tldr", "start": "2026-12-14T09:00:00-05:00",
             "end": "2026-12-14T09:30:00-05:00"}) + "\n"),
          record=os.path.join(d, "mo.md"))) != 0,
      "manifesto paired+single same run interval refused (r6)")
    t(run(cmd_manifesto_report, dict(obase, stamps=w("sextra.jsonl",
            json.dumps({"run": "tldr", "start": "2026-12-14T09:00:00-05:00",
                        "result": "FAILED", "output_count": 99}) + "\n" + read(ostamps)),
          record=os.path.join(d, "mo.md"))) != 0,
      "manifesto stamp extra result/output_count refused (r6)")
    for label, hist in [
        ("history extra status/tier/active", read(ohist) + json.dumps(
            {"at": "2026-12-14T09:10:00-05:00", "job": "x", "output_count": 1,
             "status": "FAILED", "tier": "FULL", "active_minutes": 9999}) + "\n"),
        ("history hyphenated output-count", read(ohist) + json.dumps(
            {"at": "2026-12-14T09:10:00-05:00", "job": "x", "output_count": 1,
             "output-count": 99}) + "\n"),
        ("own-instance in-hour output_count 99", read(ohist) + json.dumps(
            {"at": "2026-12-14T09:10:00-05:00", "instance": "OPS-MANIFESTO-1",
             "output_count": 99}) + "\n")]:
        t(run(cmd_manifesto_report, dict(obase, history=w("hr6.jsonl", hist),
              record=os.path.join(d, "mo.md"))) != 0,
          f"manifesto {label} refused (r6)")
    for label, script in [
        ("ab-build", "the ab-build job went well in the hour today\n"),
        ("rev-row", "the rev-row job went well in the hour today\n"),
        ("tx-amend", "the tx-amend job went well in the hour today\n"),
        ("img-find", "the img-find job went well in the hour today\n"),
        ("sys-lens", "the sys-lens job went well in the hour today\n"),
        ("ops_plan_hour", "the ops_plan_hour job went well in the hour today\n"),
        ("OpsPlanHour", "the OpsPlanHour job went well in the hour today\n")]:
        t(run(cmd_spoken_script, {"record": w("scriptr6.txt", script), "voice": voice}) != 0,
          f"spoken script {label} refused (r6)")

    # lane-pair D16: session inequality + log binding
    lp_t = w("lp/20260101-0100.md", "[LANE TLDR] Execute 0100\nworker_session: worker-sess-1\n")
    lp_wlog = w("lp/20260101-0100.session.log", "session_id: worker-sess-1\nRUN x exit 0\n")
    lp_rlog = w("lp/20260101-0100-resp.session.log", "session_id: agent-sess-2\nRUN y exit 0\n")
    lp_good = w("lp/20260101-0100-resp.md",
                "[LANE RESPONSE] Execute 0100\nagent_session: agent-sess-2\nsession_log: " + lp_wlog + "\n")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": lp_good}) == 0, "lane-pair good pair")
    # sprint0027 planted (n-2775/n-2776): two sides answering the SAME
    # report with side-disjoint resp files each bind their OWN log; the
    # shared <stamp>-resp.session.log (agent-sess-2) is neither side's.
    lp_side_logs = []
    for side, agid in (("ravi", "ravi-agent-12"), ("noema", "noema-agent-12")):
        lp_side_logs.append(w(f"lp/TEST-OPS-LANE-RESPOND-{side}-R12-resp.session.log",
                              f"session_id: {agid}\nRUN {side} exit 0\n"))
        lp_side_resp = w(f"lp/TEST-OPS-LANE-RESPOND-{side}-R12-resp.md",
                         f"[LANE RESPONSE] Execute 0100\nagent_session: {agid}\nsession_log: " + lp_wlog + "\n")
        t(run(cmd_lane_pair, {"record": lp_t, "resp": lp_side_resp}) == 0,
          f"lane-pair side-disjoint {side} resp log passes on shared report")
    t(lp_side_logs[0] != lp_side_logs[1], "lane-pair ravi/noema resp logs are disjoint paths")
    # ...and no fallback to the shared log: a side resp whose own log is
    # absent refuses even though <stamp>-resp.session.log exists.
    lp_orphan = w("lp/TEST-OPS-LANE-RESPOND-noema-R99-resp.md",
                  "[LANE RESPONSE] Execute 0100\nagent_session: agent-sess-2\nsession_log: " + lp_wlog + "\n")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": lp_orphan}) != 0,
      "lane-pair side resp without own log refused (no shared-log fallback)")
    w("lp/20260101-0100.session.log", "RUN x exit 0\nsession_id: worker-sess-1\n")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": lp_good}) == 1, "lane-pair buried worker session_id refused (first line only)")
    w("lp/20260101-0100.session.log", "session_id: worker-sess-1\nRUN x exit 0\n")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": w("lp/same.md",
        "agent_session: worker-sess-1\nsession_log: " + lp_wlog + "\n")}) != 0,
      "lane-pair same session refused (D16)")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": w("lp/nolog.md",
        "agent_session: agent-sess-2\nsession_log: lp/elsewhere.session.log\n")}) != 0,
      "lane-pair wrong session_log path refused")
    t(run(cmd_lane_pair, {"record": w("lp/20260101-0200.md", "worker_session: worker-sess-9\n"),
        "resp": w("lp/20260101-0200-resp.md",
        "agent_session: agent-sess-8\nsession_log: " + os.path.join(d, "lp/20260101-0200.session.log") + "\n")}) != 0,
      "lane-pair missing worker log refused")
    w("lp/20260101-0100-resp.session.log", "session_id: somebody-else\n")
    t(run(cmd_lane_pair, {"record": lp_t, "resp": lp_good}) != 0,
      "lane-pair resp log id mismatch refused")
    w("lp/20260101-0100-resp.session.log", "session_id: agent-sess-2\n")
    t(run(cmd_lane_pair, {"record": w("lp/dup.md",
        "worker_session: worker-sess-1\nworker_session: worker-sess-2\n"), "resp": lp_good}) != 0,
      "lane-pair duplicate worker_session refused")
    # C406/A-1206 stamp-vs-seal plants (R15 shape): mismatch refuses,
    # matching stamps pass, through cmd_lane_pair itself.
    w("lp/hq/lane_wakeup/Context/20261219-0330.session.log", "session_id: worker-sess-1\nRUN x\n")
    w("lp/hq/lane_wakeup/Context/20261219-0330-resp.session.log", "session_id: agent-sess-2\nRUN y\n")
    w("lp/job_instances/OPS-LANE-WAKEUP-ravi-R99.md", "---\nclaimed_at: '2026-12-19T08:31:34+00:00'\ndone_at: '2026-12-19T08:33:12+00:00'\nown_minutes: 1.6\n---\n")
    lp_resp2 = w("lp/hq/lane_wakeup/Context/20261219-0330-resp.md",
                 "[WAKEUP] agent_session: agent-sess-2\nsession_log: " + os.path.join(d, "lp/hq/lane_wakeup/Context/20261219-0330.session.log") + "\n")
    # session_log must equal derived wlog exactly; rebuild resp with it
    lp_t2 = w("lp/hq/lane_wakeup/Context/20261219-0330.md",
              "[WAKEUP \u00b7 Context \u00b7 STANDARD] 0330\npicked: OPS-LANE-WAKEUP-ravi-R99 (OPS-LANE-WAKEUP@v15)\nstamps: handoff-free; claimed 03:31 \u00b7 submitted 03:35 \u00b7 own 5 min \u00b7 wall 5 min\nworker_session: worker-sess-1\n")
    lp_resp2 = w("lp/hq/lane_wakeup/Context/20261219-0330-resp.md",
                 "agent_session: agent-sess-2\nsession_log: " + lp_t2[:-3] + ".session.log\n")
    t(run(cmd_lane_pair, {"record": lp_t2, "resp": lp_resp2}) != 0,
      "lane-pair R15 stamp-vs-seal mismatch refused (C406)")
    w("lp/hq/lane_wakeup/Context/20261219-0330.md",
      "[WAKEUP \u00b7 Context \u00b7 STANDARD] 0330\npicked: OPS-LANE-WAKEUP-ravi-R99 (OPS-LANE-WAKEUP@v15)\nstamps: handoff-free; claimed 03:31 \u00b7 submitted 03:33 \u00b7 own 1.6 min \u00b7 wall 5 min\nworker_session: worker-sess-1\n")
    t(run(cmd_lane_pair, {"record": lp_t2, "resp": lp_resp2}) == 0,
      "lane-pair matching stamps pass (C406)")
    print(f"ops_checks selftest {ok[0]}/{ok[1]}")
    return 0 if ok[0] == ok[1] else 1

if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(selftest())
    if len(sys.argv) < 3 or sys.argv[1] not in CMDS:
        print(__doc__); sys.exit(2)
    try:
        sys.exit(CMDS[sys.argv[1]](parse(sys.argv[1:])))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"UNREADABLE: {e}"); sys.exit(2)
