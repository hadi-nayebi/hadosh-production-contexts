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
  plan-hour HOUR.json --day-plan FILE --day-plan-sha SHA --catalog ASSIGNMENT.md
            --lanes FILE --instances-dir DIR --queue-manifest FILE --hour H
  comms ANSWER --own-inbox DIR --other-inbox DIR --last-answered ID
  condense RECORD --instances-dir DIR --done-ids a,b --lessons-board FILE
           --standards FILE --watermark W
  note NOTE --instance ID [--contains a,b] [--differs-from FILE]
  --selftest   planted good/bad cases for every subcommand
"""
import datetime as dt, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jobs import OK_NEXT, BUCKETS  # single source: lifecycle + kill buckets
import yaml

LIFECYCLES = set(OK_NEXT) | {s for v in OK_NEXT.values() for s in v}
IDENTITY = ["type_id", "type_version", "version", "instance_id", "claimed_by",
            "objective", "source", "scope", "target_files", "target_paths",
            "may_create_paths", "deliverables", "depends_on_instances",
            "parent_instance", "redo_of"]
ROLES = {"builder", "reviewer", "condenser", "lead"}

def fail(msg): print(f"REFUSED: {msg}"); return 1
def read(p):
    with open(p) as f: return f.read()
def sha_of(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def front_matter(p):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", read(p), re.S)
    if not m: raise ValueError(f"{p}: no front matter")
    return yaml.safe_load(m.group(1)) or {}
def record_lines(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"^([a-z][a-z0-9_-]*):\s*(.*)$", line.strip())
        if m: out.setdefault(m.group(1), []).append(m.group(2).strip())
    return out
def instances_in(d):
    out = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".md"):
            try: fm = front_matter(os.path.join(d, f))
            except Exception: continue
            if fm.get("instance_id"): out[fm["instance_id"]] = fm
    return out
def is_num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def words(s): return len([w for w in re.split(r"\s+", s or "") if w.strip(" .,:;")])

# ---------------------------------------------------------------- queue-repair
def distinct_words(s):
    return {w.strip(" .,:;").lower() for w in re.split(r"\s+", s or "") if w.strip(" .,:;")}

def parse_time(v):
    if isinstance(v, dt.datetime): return v.replace(tzinfo=None)
    try: return dt.datetime.fromisoformat(str(v).strip().replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError: return None

def open_queue_log(rec):
    """Record queue-log: first token is the path (rest may cite a line). It must exist and
    name the instance — Noema r3: /nonexistent/queue.log passed, the log was never opened."""
    raw = rec["queue-log"][0].split()[0] if rec["queue-log"][0].split() else ""
    cands = [raw, raw[len("plans/"):] if raw.startswith("plans/") else raw]
    for c in cands:
        if c and os.path.isfile(c):
            text = read(c)
            return text if text.strip() else None
    return None

def verify_evidence(rec, before, a):
    """Return a refusal string or None. Evidence is re-derived, never trusted from the record."""
    kind, iid = rec["evidence-kind"][0], a["instance-id"]
    log = open_queue_log(rec)
    if log is None:
        return f"queue-log {rec['queue-log'][0]!r} does not exist or is empty (opened and checked)"
    if iid not in log:
        return f"queue log never names instance {iid}"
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
    elif kind == "refused-commit":
        if len(rec.get("evidence-ref", [])) != 1 or not rec["evidence-ref"][0].split():
            return "refused-commit needs exactly one evidence-ref: token"
        ref = rec["evidence-ref"][0].split()[0]
        if not any(ref in line and iid in line for line in log.splitlines()):
            return f"refused-commit ref {ref!r} not on any queue-log line naming {iid}"
    elif kind in ("dependency-cycle", "orphan"):
        if not a.get("instances-dir"):
            return f"{kind} needs --instances-dir to verify against the queue"
        inst = instances_in(a["instances-dir"])
        if kind == "orphan":
            parent = before.get("parent_instance")
            if not parent:
                return "orphan but before parent_instance is empty"
            if parent in inst:
                return f"orphan claimed but parent {parent} exists in instances dir"
            if not any(parent in line and iid in line for line in log.splitlines()):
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

def cmd_queue_repair(a):
    rec_text = read(a["record"]); rec = record_lines(rec_text)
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
    if re.search(r"rerun unchanged|no change|nothing changed", rec["change"][0], re.I):
        return fail("change is a rerun unchanged; never reactivate unchanged")
    state = rec["state-after"][0]
    if state not in LIFECYCLES:
        return fail(f"state-after {state!r} not in lifecycle (jobs.py OK_NEXT)")
    after, before = front_matter(a["instance"]), front_matter(a["before"])
    if after.get("instance_id") != a["instance-id"]:
        return fail("repaired instance file id does not match record")
    if after.get("lifecycle") != state:
        return fail(f"instance lifecycle {after.get('lifecycle')!r} != state-after {state!r} (re-read at head)")
    prev = before.get("lifecycle")
    err = verify_evidence(rec, before, a)
    if err: return fail(err)
    diff = [k for k in set(before) | set(after) if before.get(k) != after.get(k)]
    if not diff or (state == prev and set(diff) <= {"history"}):
        return fail(f"no-op repair: state-after {state} equals before lifecycle with no field diff "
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
    for k in IDENTITY:  # includes depends_on_instances: identity, re-pointed only by fan-out mint
        if k in before and before.get(k) != after.get(k):
            return fail(f"identity field {k} changed by repair (kill/reactivate or -R instead)")
    print(f"queue-repair OK: {a['instance-id']} {prev}->{state}")
    return 0

# ---------------------------------------------------------------- dispatch
def cmd_dispatch(a):
    rec = json.loads(read(a["record"])); lanes_doc = json.loads(read(a["lanes"]))
    lanes = lanes_doc.get("lanes", {})
    if not lanes: return fail("capacity file has no lanes")
    if rec.get("plan_sha") != a["plan-sha"]:
        return fail("record plan_sha != pinned plan sha")
    if not sha_of(a["plan"]).startswith(a["plan-sha"]):
        return fail("plan file sha does not match pinned plan sha")
    limit, age = lanes_doc.get("review_age_limit_min"), lanes_doc.get("oldest_unreviewed_age_min")
    if is_num(limit) and is_num(age) and age > limit:
        return fail(f"oldest unreviewed {age} > review-age limit {limit}: reviews first")
    inst = instances_in(a["instances-dir"])
    assigns = rec.get("assignments")
    if not isinstance(assigns, list) or not assigns:
        return fail("assignments is not a non-empty list")
    seen, scopes, per_lane = set(), {}, {}
    for asg in assigns:
        iid, lane, est = asg.get("instance"), asg.get("lane"), asg.get("estimate_min")
        if iid in seen: return fail(f"duplicate assignment {iid}")
        seen.add(iid)
        if lane not in lanes: return fail(f"lane {lane!r} not in pinned capacity file {sorted(lanes)}")
        fm = inst.get(iid)
        if fm is None: return fail(f"assigned instance {iid!r} does not exist in queue")
        if fm.get("lifecycle") != "CLAIMABLE":
            return fail(f"{iid} is {fm.get('lifecycle')}, not CLAIMABLE (FROZEN/claimed refused)")
        for dep in fm.get("depends_on_instances") or []:
            if (inst.get(dep) or {}).get("lifecycle") != "DONE":
                return fail(f"{iid} dependency {dep} is not DONE")
        if not is_num(est) or est != fm.get("estimated_minutes"):
            return fail(f"{iid} estimate {est!r} != instance estimate {fm.get('estimated_minutes')!r}")
        scope = json.dumps(fm.get("scope") or {}, sort_keys=True)
        if scope != "{}" and scope in scopes:
            return fail(f"scope collision: {iid} and {scopes[scope]} share scope {scope}")
        scopes[scope] = iid
        per_lane[lane] = per_lane.get(lane, 0) + est
    for iid, fm in inst.items():  # scope-disjoint from already-claimed work
        if fm.get("lifecycle") in ("CLAIMED", "RUNNING") and iid not in seen:
            scope = json.dumps(fm.get("scope") or {}, sort_keys=True)
            if scope != "{}" and scope in scopes:
                return fail(f"scope collision with claimed {iid}: {scope}")
    rec_lanes = rec.get("lanes")
    if not isinstance(rec_lanes, dict) or set(rec_lanes) != set(per_lane):
        return fail("record lanes must be exactly the lanes receiving assignments")
    for lane, total in per_lane.items():
        row, cap = rec_lanes[lane], lanes[lane]
        for k in ("before_min", "after_min"):
            if not is_num(row.get(k)): return fail(f"lane {lane} {k} not numeric")
        high, low = cap.get("high_water_min"), cap.get("low_water_min")
        if not (is_num(high) and is_num(low)):
            return fail(f"lane {lane} capacity file lacks high/low water marks")
        if row["before_min"] >= low:
            return fail(f"lane {lane} before {row['before_min']} not under low-water {low}: no refill")
        if row["before_min"] + total != row["after_min"]:
            return fail(f"lane {lane} before+assigned {row['before_min']+total} != after {row['after_min']}")
        if row["after_min"] > high:
            return fail(f"lane {lane} after {row['after_min']} past high-water {high}")
    print(f"dispatch OK: {len(assigns)} assignments, lanes {sorted(per_lane)}")
    return 0

# ---------------------------------------------------------------- plan-hour
def cmd_plan_hour(a):
    hour = json.loads(read(a["record"])); lanes = json.loads(read(a["lanes"])).get("lanes", {})
    if hour.get("day_plan_sha") != a["day-plan-sha"]:
        return fail("hour day_plan_sha != pinned source sha")
    if not sha_of(a["day-plan"]).startswith(a["day-plan-sha"]):
        return fail("day plan file sha does not match pinned sha")
    if str(hour.get("hour", "")) != a["hour"]:
        return fail(f"hour {hour.get('hour')!r} != pinned hour slice {a['hour']!r}")
    day = json.loads(read(a["day-plan"]))
    rows = {}
    for key in ("blocks", "instances", "rows", "plan"):
        for r in day.get(key) or []:
            if isinstance(r, dict) and r.get("id"): rows[r["id"]] = r
    if not rows: return fail("day plan has no id rows to be a subset of")
    catalog = set(re.findall(r"^\| \d+ \| ([A-Z0-9-]+) \|", read(a["catalog"]), re.M))
    if len(catalog) < 90: return fail("catalog (ASSIGNMENT.md) unreadable")
    inst = instances_in(a["instances-dir"]) if a.get("instances-dir") else {}
    planned = hour.get("instances")
    if not isinstance(planned, list) or not planned:
        return fail("instances is not a non-empty list")
    ids, per_lane = set(), {}
    for p in planned:
        pid = p.get("id")
        if not pid or pid in ids: return fail(f"plan id missing/duplicate: {pid!r}")
        ids.add(pid)
        if p.get("type") not in catalog:
            return fail(f"{pid} type {p.get('type')!r} not in catalog")
        if p.get("lane") not in lanes and p.get("lane") not in ROLES:
            return fail(f"{pid} lane {p.get('lane')!r} not in pinned lane map")
        if p.get("lane") not in lanes:
            return fail(f"{pid} lane {p.get('lane')!r} has no pinned capacity")
        est = p.get("estimate_min")
        if not is_num(est) or not (0 < est <= 10):
            return fail(f"{pid} estimate {est!r} not numeric in (0,10]")
        if not isinstance(p.get("depends_on"), list):
            return fail(f"{pid} depends_on missing (must be a list, possibly empty)")
        row = rows.get(p.get("day_plan_row"))
        if row is None:
            return fail(f"{pid} day_plan_row {p.get('day_plan_row')!r} not in approved day plan slice")
        if row.get("type") and row["type"] != p["type"]:
            return fail(f"{pid} type {p['type']} != day plan row type {row['type']}")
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
        cap = lanes[lane]; capacity, reserve = cap.get("capacity_min"), cap.get("review_reserve_min", 0)
        if not is_num(capacity): return fail(f"lane {lane} has no pinned capacity_min")
        if total > capacity - reserve:
            return fail(f"lane {lane} total {total} > capacity {capacity} - review reserve {reserve}")
    if a.get("queue-manifest"):  # nothing minted by this job
        before_ids = {l.strip() for l in read(a["queue-manifest"]).splitlines() if l.strip()}
        minted = set(inst) - before_ids
        if minted: return fail(f"hour plan minted instances {sorted(minted)}; planning mints nothing")
    print(f"plan-hour OK: {len(planned)} instances, lanes {per_lane}")
    return 0

# ---------------------------------------------------------------- comms
def note_ids(d):
    out = []
    for f in os.listdir(d):
        m = re.match(r"^([a-z])-(\d+).*\.md$", f)
        if m: out.append((m.group(1), int(m.group(2)), f"{m.group(1)}-{int(m.group(2))}"))
    return sorted(out)
def cmd_comms(a):
    own, other = os.path.realpath(a["own-inbox"]), os.path.realpath(a["other-inbox"])
    if own == other: return fail("own_inbox and other_inbox are the same directory")
    if os.path.dirname(os.path.realpath(a["record"])) != own:
        return fail("answer note is not in own_inbox (never write the other lead's create-only inbox)")
    text = read(a["record"])
    if not text.strip(): return fail("answer is whitespace only")
    m = re.match(r"^([a-z])-(\d+)$", a["last-answered"])
    if not m: return fail(f"last-answered {a['last-answered']!r} is not an inbox id")
    prefix, last = m.group(1), int(m.group(2))
    unanswered = [i for p, n, i in note_ids(other) if p == prefix and n > last]
    if not unanswered and "channel-proof:" not in text:
        return fail("nothing unanswered and no channel-proof: line (a silent pass is not a job)")
    rec = record_lines(text)
    held = rec.get("held_on", [])
    if held:  # Hadi-ruling hold: exact question instead of an invented answer
        if len(held) != 1 or words(held[0]) < 4:
            return fail("held_on must name the exact Hadi question (4+ words)")
        for i in unanswered:
            if not re.search(rf"\b{re.escape(i)}\b", text):
                return fail(f"hold does not name unanswered {i}")
        print(f"comms OK (held): {unanswered}"); return 0
    for i in unanswered:
        lines = [l for l in text.splitlines() if re.search(rf"\b{re.escape(i)}\b", l)]
        if not lines: return fail(f"unanswered {i} not answered by id")
        if not any(re.search(r"(plans/[\w./-]+|\b[0-9a-f]{7,40}\b)", l) for l in lines):
            return fail(f"answer to {i} carries no file/commit citation on its line")
    if "channel-proof:" in text:
        proof = rec.get("channel-proof", [""])[0]
        if not re.search(r"(plans/[\w./-]+|\b[0-9a-f]{7,40}\b)", proof):
            return fail("channel-proof needs a receiver-side landing citation (path or commit)")
    print(f"comms OK: answered {unanswered}")
    return 0

# ---------------------------------------------------------------- condense
def cmd_condense(a):
    text = read(a["record"]); rec = record_lines(text)
    if rec.get("watermark", []) != [a["watermark"]]:
        return fail(f"record watermark {rec.get('watermark')} != pinned {a['watermark']!r}")
    inst = instances_in(a["instances-dir"])
    done_ids = [x for x in a["done-ids"].split(",") if x]
    if not done_ids: return fail("no DONE instance ids pinned")
    per_type = {}
    for iid in done_ids:
        fm = inst.get(iid)
        if fm is None: return fail(f"DONE instance {iid} not in instances dir")
        if fm.get("lifecycle") not in ("DONE", "LANDED", "CONDENSED"):
            return fail(f"{iid} is {fm.get('lifecycle')}, not DONE")
        if not is_num(fm.get("own_minutes")) or not is_num(fm.get("estimated_minutes")):
            return fail(f"{iid} own/estimated minutes not numeric; cannot re-derive")
        t = per_type.setdefault(fm["type_id"], [0, 0, 0])
        t[0] += fm["own_minutes"]; t[1] += fm["estimated_minutes"]; t[2] += 1
    seen_types = set()
    for line in rec.get("minutes", []):
        m = re.match(r"^([A-Z0-9-]+) own=(\d+(?:\.\d+)?) estimate=(\d+(?:\.\d+)?) count=(\d+)$", line)
        if not m: return fail(f"minutes line malformed: {line!r} (want 'TYPE own=N estimate=N count=N')")
        t, own, est, cnt = m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4))
        if t not in per_type: return fail(f"minutes row for {t}: no such DONE type in window")
        if [own, est, cnt] != [float(per_type[t][0]), float(per_type[t][1]), per_type[t][2]]:
            return fail(f"minutes {t} own={own} estimate={est} count={cnt} != re-derived {per_type[t]}")
        seen_types.add(t)
    if seen_types != set(per_type):
        return fail(f"minutes rows {sorted(seen_types)} != DONE types {sorted(per_type)}")
    board = read(a["lessons-board"]); standards = read(a["standards"])
    for line in rec.get("lesson", []):
        m = re.match(r"^(L-\d+)\b", line)
        if not m or words(line) < 4: return fail(f"lesson line needs an L-id and real content: {line!r}")
        lid = m.group(1)
        if not any(lid in bl and re.search(r"[Aa]pplied[-_ ]by", bl) for bl in board.splitlines()):
            return fail(f"lesson {lid} has no Applied-by row in the lessons board table")
    for line in rec.get("ruling", []):
        m = re.search(r"carried-by:\s*([A-Za-z][\w.-]*)", line)
        if m:
            if m.group(1) not in standards:
                return fail(f"ruling carried-by {m.group(1)} not found in standards file")
        elif not re.search(r"\bowed\b", line):
            return fail(f"ruling neither carried by a named standard nor listed owed: {line!r}")
    for kind in ("type-fix", "gate-build"):
        for line in rec.get(kind, []):
            m = re.match(r"^([A-Z0-9-]+) instance=([\w-]+) owner=(\w+)", line)
            if not m: return fail(f"{kind} line malformed: {line!r} (want 'TYPE instance=ID owner=ROLE')")
            typ, iid, owner = m.groups()
            if kind == "gate-build" and typ != "REV-GATE-BUILD":
                return fail("gate-build must mint REV-GATE-BUILD")
            if owner not in ROLES: return fail(f"{kind} owner {owner!r} not a role {sorted(ROLES)}")
            fm = inst.get(iid)
            if fm is None or fm.get("type_id") != typ:
                return fail(f"{kind} instance {iid} not minted as {typ} in instances dir")
    if not (rec.get("lesson") or rec.get("ruling") or rec.get("type-fix") or rec.get("gate-build")):
        return fail("condense record carries no lesson, ruling, type-fix or gate-build")
    print(f"condense OK: types {sorted(per_type)}")
    return 0

# ---------------------------------------------------------------- note
def cmd_note(a):
    text = read(a["record"])
    if not text.strip(): return fail("note is whitespace only")
    if not re.search(rf"\b{re.escape(a['instance'])}\b", text):
        return fail(f"note does not name instance {a['instance']}")
    for tok in [t for t in (a.get("contains") or "").split(",") if t]:
        if tok not in text: return fail(f"note missing required token {tok!r}")
    if a.get("repair-record"):  # Noema r3: note with only ids sealed a repair it did not describe
        rec = record_lines(read(a["repair-record"]))
        for k in ("cause", "state-after"):
            if len(rec.get(k, [])) != 1:
                return fail(f"repair record needs exactly one '{k}:' line for the note check")
            if rec[k][0] not in text:
                return fail(f"note does not carry the record {k} {rec[k][0]!r} verbatim")
    if a.get("differs-from") and text.strip() == read(a["differs-from"]).strip():
        return fail("submit note is identical to the answer/record it submits")
    print("note OK"); return 0

CMDS = {"queue-repair": cmd_queue_repair, "dispatch": cmd_dispatch,
        "plan-hour": cmd_plan_hour, "comms": cmd_comms,
        "condense": cmd_condense, "note": cmd_note}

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
    qlog = w("q/queue.log", "X-1 claimed worker died\nX-1 refused commit abc1234 identity\n")
    after = w("q/X-1-after.md", "---\n" + yaml.safe_dump(
        {"instance_id": "X-1", "type_id": "IMG-FIND", "lifecycle": "CLAIMABLE",
         "objective": "fix it", "scope": {"unit": "X-1"}, "estimated_minutes": 5,
         "depends_on_instances": []}) + "---\n")
    good = ("instance: X-1\nevidence-kind: past-kill\nstuck-step: step 3 render wait\n"
            "cause: worker died mid render\nchange: smaller bucket and fresh worker\n"
            "state-after: CLAIMABLE\nqueue-log: " + qlog + " line 1\n"
            "evidence-at: 2026-01-01T00:30:00\n")
    base = {"instance": after, "before": before, "instance-id": "X-1"}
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
          "instance": done_after, "before": inrev, "instance-id": "X-1"}) == 0,
      "queue-repair legitimate DONE accepted (full lifecycle)")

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
          "before": fresh, "instance-id": "X-1"}) != 0,
      "queue-repair fresh claimed_at inside bucket refused")
    noop_before = inst_file("q4", "X-1", lifecycle="RUNNING", objective="fix it",
                            claimed_at="2026-01-01T00:00:00")
    noop_after = w("q4/X-1-after.md", read(noop_before))
    t(run(cmd_queue_repair, {"record": w("r8.md",
        good.replace("state-after: CLAIMABLE", "state-after: RUNNING")),
        "instance": noop_after, "before": noop_before, "instance-id": "X-1"}) != 0,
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
         "held_on": "cycle broken by lead", "objective": "fix it",
         "scope": {"unit": "X-1"}, "estimated_minutes": 5,
         "depends_on_instances": ["Y-1"]}) + "---\n")
    cyc_rec = good.replace("evidence-kind: past-kill", "evidence-kind: dependency-cycle") \
        .replace("evidence-at: 2026-01-01T00:30:00", "cycle: X-1,Y-1") \
        .replace("state-after: CLAIMABLE", "state-after: HELD\nheld_on: cycle broken by lead")
    t(run(cmd_queue_repair, {"record": w("r11.md", cyc_rec), "instance": cyc_after,
          "before": cyc_before, "instance-id": "X-1",
          "instances-dir": os.path.join(d, "cyc")}) == 0,
      "queue-repair real dependency cycle accepted")
    t(run(cmd_queue_repair, {"record": w("r12.md", cyc_rec.replace("cycle: X-1,Y-1", "cycle: X-1,Z-9")),
          "instance": cyc_after, "before": cyc_before, "instance-id": "X-1",
          "instances-dir": os.path.join(d, "cyc")}) != 0,
      "queue-repair invented cycle member refused")
    # dispatch: review planted FAKE-999 / banana / 9999
    inst_file("inst", "A-1"); inst_file("inst", "D-1", lifecycle="DONE")
    inst_file("inst", "B-1", depends_on_instances=["D-1"])
    plan = w("plan.json", "{}"); psha = sha_of(plan)[:12]
    lanes = w("lanes.json", json.dumps({"review_age_limit_min": 60,
        "oldest_unreviewed_age_min": 10,
        "lanes": {"builder": {"high_water_min": 30, "low_water_min": 20}}}))
    dbase = {"instances-dir": os.path.join(d, "inst"), "plan": plan,
             "plan-sha": psha, "lanes": lanes}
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
    # plan-hour: review planted 100 fake instances
    day = w("day.json", json.dumps({"blocks": [
        {"id": "row1", "type": "IMG-FIND"}, {"id": "row2", "type": "IMG-FIND"}]}))
    dsha = sha_of(day)[:12]
    catalog = w("ASSIGNMENT.md", "\n".join(
        f"| {i} | TYPE-{i} | ops |" for i in range(1, 95)) + "\n| 99 | IMG-FIND | asset |\n")
    hlanes = w("hlanes.json", json.dumps({"lanes": {
        "builder": {"capacity_min": 60, "review_reserve_min": 10}}}))
    manifest = w("manifest.txt", "A-1\nB-1\nD-1\n")
    hbase = {"day-plan": day, "day-plan-sha": dsha, "catalog": catalog,
             "lanes": hlanes, "instances-dir": os.path.join(d, "inst"),
             "queue-manifest": manifest, "hour": "2026-12-16T09"}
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
    # comms: review planted ok / whitespace
    w("other/n-101.md", "question\n"); w("other/n-102.md", "question2\n")
    cbase = {"own-inbox": os.path.join(d, "own"), "other-inbox": os.path.join(d, "other"),
             "last-answered": "n-100"}
    os.makedirs(os.path.join(d, "own"), exist_ok=True)
    t(run(cmd_comms, dict(cbase, record=w("own/a.md",
        "n-101 fixed in plans/hq/x.md abc1234\nn-102 queued plans/job_instances/B-1.md\n"))) == 0,
      "comms good")
    t(run(cmd_comms, dict(cbase, record=w("own/b.md", "ok\n"))) != 0, "comms planted ok refused")
    t(run(cmd_comms, dict(cbase, record=w("own/c.md", "  \n"))) != 0, "comms whitespace refused")
    t(run(cmd_comms, dict(cbase, record=w("own/d.md",
        "n-101 n-102\nheld_on: may the hour plan mint before the day plan stamp\n"))) == 0,
      "comms Hadi-ruling hold accepted")
    # condense: review planted minutes: some / lesson: be careful
    inst_file("cinst", "C-1", lifecycle="DONE", own_minutes=7, estimated_minutes=5)
    inst_file("cinst", "C-2", lifecycle="DONE", own_minutes=3, estimated_minutes=5)
    inst_file("cinst", "FIX-1", type_id="REV-GATE-BUILD", lifecycle="CLAIMABLE")
    board = w("LESSONS.md", "| L-101 | applied | Applied-by: IMG-FIND |\n")
    std = w("STANDARDS.json", '{"structure":[{"id":"S9"}]}')
    kbase = {"instances-dir": os.path.join(d, "cinst"), "done-ids": "C-1,C-2",
             "lessons-board": board, "standards": std, "watermark": "COND-0@abc123"}
    good_k = ("watermark: COND-0@abc123\nminutes: IMG-FIND own=10 estimate=10 count=2\n"
              "lesson: L-101 check the board row exists\n"
              "ruling: estimates cap carried-by: S9\n"
              "gate-build: REV-GATE-BUILD instance=FIX-1 owner=reviewer\n")
    t(run(cmd_condense, dict(kbase, record=w("k.md", good_k))) == 0, "condense good")
    t(run(cmd_condense, dict(kbase, record=w("k2.md",
        "minutes: some\nlesson: be careful\n"))) != 0, "condense planted vague record refused")
    t(run(cmd_condense, dict(kbase, record=w("k3.md",
        good_k.replace("own=10", "own=99")))) != 0, "condense invented minutes refused")
    # note
    t(run(cmd_note, {"record": w("n.md", "OPS-X-1 done builder 10\n"),
                     "instance": "OPS-X-1", "contains": "builder"}) == 0, "note good")
    t(run(cmd_note, {"record": w("n2.md", " \n"), "instance": "OPS-X-1"}) != 0,
      "note whitespace refused")
    recp = w("repair-note.md", good)
    t(run(cmd_note, {"record": w("n4.md", "OPS-X-1 X-1\n"), "instance": "OPS-X-1",
                     "contains": "X-1", "repair-record": recp}) != 0,
      "note without record cause/state-after refused")
    t(run(cmd_note, {"record": w("n5.md",
        "OPS-X-1 X-1 worker died mid render CLAIMABLE\n"), "instance": "OPS-X-1",
        "contains": "X-1", "repair-record": recp}) == 0,
      "note carrying cause and state-after accepted")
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
