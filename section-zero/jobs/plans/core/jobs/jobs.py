#!/usr/bin/env python3
"""jobs.py — generic, video-agnostic job engine for type files + instance copies.

Type files:     <types_dir>/<group>/<TYPE_ID>.md      (fixed; front matter + body)
Instance files: <inst_dir>/<instance_id>.md           (copy of the type, instance fields filled)

Subcommands (all local file operations; committing is left to the caller / pusher):
  mint      TYPE --fill fill.json [--same-input-reason TEXT]
                                             create a PENDING/HELD instance; refuses empty source/target/objective;
                                             C143: a test round repeating the previous round's input (unit/segment/page)
                                             refuses unless --same-input-reason names a deliberate rerun; the other
                                             side's same-round copy must carry the identical input
  readiness                                  PENDING/HELD -> CLAIMABLE when every depends_on instance is DONE/LANDED and sources exist
  list      [--lane L] [--state S] [--tag T] print instances as a table
  next      --lane L [--tags a,b]            pick the next CLAIMABLE instance for a lane; prints it with the type body (instruction injection)
  claim     INSTANCE --by WORKER             CLAIMABLE -> CLAIMED; stamps claimed_at, kill_at
  state     INSTANCE STATE [--note TEXT]     move lifecycle (RUNNING, BLOCKED, ...); validates the transition;
                                             ESCALATED -> HELD reholds (--note = exact held_on, chain_strikes reset),
                                             ESCALATED -> INVALIDATED kills with --note reason (BACKLOG-W2)
  check     INSTANCE --changed f1,f2 [--before-dir D --after-dir D]
                                             deterministic commit check: files == target_files, JSON diff inside target_paths
  seal      INSTANCE --output PATH [--by ACTOR]  CLAIMED/RUNNING -> SUBMITTED (actor must be claimed_by while fresh, A-556); stamps done_at, own_minutes
  step      INSTANCE LABEL                   stamp a worker step start on the instance (C410); seal validates stamps
  review    INSTANCE --by W --verdict yes|no --evidence TEXT
                                             SUBMITTED/SEALED -> DONE, or REJECTED + mints <id>-R; stamps reviewed_at, review_wait_minutes (D15).
                                             On a DONE test round, verdict no adjudicates a fallback stamp contradicted by
                                             rerun pinned checks -> REJECTED, prior stamp preserved, no redo minted (ADJUDICATE-0857)
  review-claim INSTANCE --by W               take the visible review claim (review_claim {by,at,expires+30m}, MAIN-2022l C110/C194)
                                             before reviewing a pool/production instance; second reviewer refused, stamp releases
  kill-scan [--now ISO] [--side ravi|noema]                      CLAIMED/RUNNING past kill_at -> KILLED (prints what to investigate)
  reactivate INSTANCE --change TEXT          KILLED/ESCALATED/BLOCKED -> CLAIMABLE as attempt+1; refuses without a stated change; clears held_on, refreshes source pins
  unkill     INSTANCE --note TEXT            false-killed sealed instance KILLED -> SUBMITTED; needs seal evidence in tree + reason; stamps kill_reverted (C193)
  selftest                                   planted cases for every rule above

Config: env JOBS_TYPES_DIR, JOBS_INST_DIR (defaults: plans/job_types, plans/job_instances).
Defaults resolve against the jobs root (ensure_root): run from plans/ and the picker
used to seal picked-none on a full queue (queueR112/R138 cwd trap); now main() chdirs
to the script's jobs root when the cwd-relative defaults are missing, or refuses exit 2.
"""
import time
import sys, os, re, json, glob, argparse, subprocess, shlex, hashlib, datetime as dt, tempfile, shutil, copy
import yaml

TYPES = os.environ.get("JOBS_TYPES_DIR", "plans/job_types")
INST = os.environ.get("JOBS_INST_DIR", "plans/job_instances")
BUCKETS = (5, 10, 20, 30, 60)

def ensure_root(candidate=None):
    """cwd trap (queueR112/R138): TYPES/INST defaults are jobs-root-relative,
    so running from plans/ silently saw an empty queue (NONE exit 3) while
    CLAIMABLE work existed. If the defaults are missing relative to cwd but
    exist under this script's jobs root, chdir there (rendered path strings
    stay jobs-root-relative, unchanged). Env overrides win untouched.
    Neither place has them -> refuse exit 2, never a silent empty queue."""
    if os.environ.get("JOBS_TYPES_DIR") or os.environ.get("JOBS_INST_DIR"): return None
    cand = candidate or os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))))  # plans/core/jobs/jobs.py -> jobs/
    if os.path.isdir(TYPES) and (os.path.isdir(INST) or os.path.abspath(cand) == os.getcwd()):
        return None
    if os.path.isdir(os.path.join(cand, TYPES)) and os.path.isdir(os.path.join(cand, INST)):
        os.chdir(cand); return cand
    print(f"jobs root not found from cwd {os.getcwd()}: {TYPES}/ and {INST}/ missing "
          f"here and under script root {cand}; run from the jobs root or set "
          f"JOBS_TYPES_DIR/JOBS_INST_DIR", file=sys.stderr); sys.exit(2)
OK_NEXT = {
    "PLANNED": {"PENDING", "HELD", "CANCELLED"},
    "PENDING": {"CLAIMABLE", "HELD", "FROZEN", "CANCELLED", "INVALIDATED"},
    # TLDR-1346b: HELD->HELD rehold renames a stale held_on (upstream dead
    # pins invalidated, gate changed) without faking a release; --note is
    # required (move gate below) and becomes the exact held_on.
    "HELD": {"CLAIMABLE", "PENDING", "CANCELLED", "INVALIDATED", "ESCALATED", "HELD"},
    "FROZEN": {"PENDING", "CANCELLED"},
    "CLAIMABLE": {"CLAIMED", "HELD", "FROZEN", "CANCELLED", "INVALIDATED"},
    "CLAIMED": {"RUNNING", "BLOCKED", "SUBMITTED", "KILLED", "CANCELLED", "INVALIDATED"},
    "RUNNING": {"BLOCKED", "SUBMITTED", "KILLED", "CANCELLED", "FAILED", "INVALIDATED"},
    "BLOCKED": {"HELD", "RUNNING", "INVALIDATED"},  # queueR289 r-1132: superseded BLOCKED row needs a close path; batch_gate already allowed it
    "SUBMITTED": {"SEALED", "IN_REVIEW", "RUNNING", "FAILED", "INVALIDATED"},
    "SEALED": {"IN_REVIEW"},
    "IN_REVIEW": {"DONE", "REJECTED", "INVALIDATED"},
    "DONE": {"LANDED", "CONDENSED", "INVALIDATED"},
    "LANDED": {"CONDENSED", "INVALIDATED"},
    "REJECTED": {"CONDENSED"},
    "KILLED": {"CLAIMABLE", "ESCALATED"},
    # BACKLOG-W2 (2026-12-17): ESCALATED had no exit except reactivate/CANCELLED, so a
    # legit story-order wait escalated by readiness (producer held twice) could neither
    # be re-held on its exact input nor invalidated as flawed. HELD (rehold, --note is
    # the exact held_on, chain_strikes reset in move) and INVALIDATED (kill with
    # reason, via state/invalidate) are the two exits; both already require a note.
    "ESCALATED": {"CLAIMABLE", "CANCELLED", "HELD", "INVALIDATED"},
    "FAILED": {"ESCALATED", "CLAIMABLE"},
    "INVALIDATED": {"CONDENSED"}, "CANCELLED": set(), "CONDENSED": set(),
}

def now(): return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
def iso(t): return t.isoformat()
def parse_t(s): return dt.datetime.fromisoformat(s)
def _iso_ok(_v):
    # n-3139/n-3142: tz-aware datetime only -- date-only
    # "2026-12-19" and naive "2026-12-19T13:00:00" parse via
    # fromisoformat but carry no instant, so ordering/wait math
    # on them is undefined. One helper for every instant field.
    if isinstance(_v, dt.datetime):
        return _v.tzinfo is not None and _v.utcoffset() is not None
    if not isinstance(_v, str): return False
    try:
        _d = dt.datetime.fromisoformat(_v.strip().replace("Z", "+00:00"))
    except ValueError:
        return False
    return _d.tzinfo is not None and _d.utcoffset() is not None

_READ_CACHE = {}  # wake0353 (r-974 picker cost): one lane_wake dry-run scans all_inst() ~7x
# (kill_scan, readiness x2, own-state, busy_scopes, next_for, submitted-scan), each scan
# re-parsing every instance front matter twice (yaml.compose + safe_load). Cache the parse
# keyed by (abspath, mtime_ns, size); write() invalidates. Callers get a deepcopy so a
# mutated fm never poisons the cache before write() lands it.
# ENGFIX-1507a (A-382 picker 3.5-5.5 min): the cold first scan is the cost -- 886 instances
# x (compose + safe_load) in pure Python measured ~100s of a 132s profiled dry run
# (kill_scan 115s cum). libyaml's CSafeLoader parses the same documents identically
# (0 diffs over all 886 instance front matters, 51.1s -> 7.8s safe_load, compose 5.6s);
# same node classes, so the duplicate-key walk is unchanged. Pure-Python fallback kept.
_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
def read(path):
    ap = os.path.abspath(path)
    try: st = os.stat(ap); key = (st.st_mtime_ns, st.st_size)
    except OSError: key = None
    hit = _READ_CACHE.get(ap)
    if hit and key and hit[0] == key:
        return copy.deepcopy(hit[1]), hit[2]
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m: raise SystemExit(f"{path}: no front matter")
    # SCENE-FILL r4 / UNIT-AUDIO-FEEL r6: duplicate YAML front-matter
    # keys (target_files/target_paths narrow-then-wide) sealed
    # last-wins. Refuse duplicates at any level, block/flow/quoted.
    dupes = []
    def walk(node):
        if isinstance(node, yaml.MappingNode):
            seen = set()
            for k, v in node.value:
                kv = getattr(k, "value", None)
                if kv in seen: dupes.append(kv)
                seen.add(kv); walk(k); walk(v)
        elif isinstance(node, yaml.SequenceNode):
            for v in node.value: walk(v)
    node = yaml.compose(m.group(1), Loader=_YAML_LOADER)
    if node is not None: walk(node)
    if dupes: raise SystemExit(f"{path}: duplicate front-matter keys {dupes}")
    fm, body = yaml.load(m.group(1), Loader=_YAML_LOADER) or {}, m.group(2)
    if key: _READ_CACHE[ap] = (key, copy.deepcopy(fm), body)
    return fm, body

def _strict_json(path):
    """Duplicate keys at any level and non-finite constants refuse
    (SCENE-FILL r4 / UNIT-AUDIO-FEEL r6 diff-scope last-wins)."""
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out: raise ValueError(f"duplicate JSON key {k!r} in {path}")
            out[k] = v
        return out
    def no_const(c): raise ValueError(f"non-finite JSON constant {c} in {path}")
    return json.load(open(path), object_pairs_hook=no_dup, parse_constant=no_const)

_ADOPTED_KIND_EXEMPT = None
def _adopted_kind_exempt(fm):
    """C102/A-1159: adopted legacy instances exempt from kind/children,
    recorded explicitly in adopted_kind_exemptions.json beside this file.
    Exempt only by listed instance_id AND run_kind adopted -- a listed id
    rewritten as test/production, or any unlisted absent-kind write, is
    refused. Missing/malformed list = no exemptions (fail closed)."""
    global _ADOPTED_KIND_EXEMPT
    if _ADOPTED_KIND_EXEMPT is None:
        try:
            _d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "adopted_kind_exemptions.json")))
            _ADOPTED_KIND_EXEMPT = frozenset(_d.get("exempt_instance_ids") or [])
        except Exception:
            _ADOPTED_KIND_EXEMPT = frozenset()
    return (str(fm.get("run_kind") or "").strip() == "adopted"
            and str(fm.get("instance_id") or "").strip() in _ADOPTED_KIND_EXEMPT)

def write(path, fm, body):
    # GAPS-0936 C110: an instance must carry its identity mark at
    # write(). Census 2026-12-18 09:36: 1104 instances, instance_id
    # and type_id present 1104/1104, id == filename 1104/1104 --
    # clean by convention only. Planted write() with neither, with
    # instance_id only, and with type_id only all landed: an
    # identity-less instance cannot be keyed by deps/star/review
    # (streams 4/5/6) and its hand-offs leave no mark anywhere.
    # Engine writers always set both (mint/redo/history fixtures);
    # repair = stamp instance_id + type_id, then write succeeds.
    if isinstance(fm, dict) and "lifecycle" in fm and (not str(fm.get("instance_id") or "").strip()
                                 or not str(fm.get("type_id") or "").strip()):  # lifecycle = instance; type files (type_id, no lifecycle) exempt
        raise SystemExit(f"{path}: instance with no {'instance_id' if not str(fm.get('instance_id') or '').strip() else 'type_id'} identity mark — deps, star and review key on instance_id/type_id; use mint so the identity lands on the instance")
    # GAPS-1036 C422/C110: the ownership mark (side + run_kind), when
    # present, must be readable at write(). Census 2026-12-18 10:36:
    # 1110 instances, side values ravi/noema/pool only, run_kind
    # test/production/adopted only, every non-legacy state carries
    # both; side missing 30 + run_kind missing 80 are legacy
    # DONE/INVALIDATED, and side-only / neither are real legacy mint
    # shapes (SIDED1 kill-scan fixture) -- those stay allowed, forcing
    # them would rewrite history and break mint callers. But planted
    # write() with side=mars, run_kind=banana, and run_kind=test with
    # no side all landed: a garbage side is pickable by neither team,
    # a garbage run_kind is uncountable by star/production lines
    # (streams 1/3/6), and run_kind-without-side bypasses mint's own
    # r-1025 refusal through the write() door. The 5 adopted DONE
    # (Hadi-approved U1-U5, no side) stay exempt on side.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _side = str(fm.get("side") or "").strip()
        _rk = str(fm.get("run_kind") or "").strip()
        if _rk and _rk not in ("test", "production", "adopted"):
            raise SystemExit(f"{fm.get('instance_id')}: run_kind {_rk!r} is not test|production|adopted — a job must name which mint line it belongs to; use mint so side+run_kind land on the instance")
        if _side and _side not in ("ravi", "noema", "pool"):
            raise SystemExit(f"{fm.get('instance_id')}: side {_side!r} is not ravi|noema|pool — a job on a garbage side is pickable by neither team; use mint so side+run_kind land on the instance")
        if _rk and _rk != "adopted" and not _side:
            raise SystemExit(f"{fm.get('instance_id')}: run_kind {_rk!r} with no side — a line job naming no team is pickable by neither side; use mint so side+run_kind land on the instance")
    # GAPS-1136 C228/C110: the priority mark, when present, must be
    # an integer at write(). Census 2026-12-18 11:36: 1114 instances,
    # priority on 1061, every value a plain integer -- clean by
    # convention only. Planted write() with priority=banana/1.5/True
    # all landed, and the picker sorts with int(priority)
    # (jobs.py next_for, lane_wake pick): one garbage priority on a
    # CLAIMABLE instance crashes pickup for the whole lane
    # (stream 3), not just that job. Absent/empty stays allowed
    # (picker default 50; legacy instances carry none). Repair =
    # set an integer priority (lower = first), then write succeeds.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _pr = fm.get("priority")
        if _pr is not None and _pr != "" and (isinstance(_pr, bool) or not isinstance(_pr, int)):
            raise SystemExit(f"{fm.get('instance_id')}: priority {_pr!r} is not an integer — the picker sorts int(priority) and one garbage value crashes pickup for the lane; set an integer priority (lower = first) so the order mark is readable")
    # GAPS-1236 C120/C110: the version-pin mark, when present, must
    # be a positive integer at write(). Census 2026-12-18 12:36:
    # 1121 instances, type_version on 1121 (1116 int, 5 adopted
    # digit-string "11") -- clean by convention only. Planted
    # write() with type_version=banana/1.5/True/0/-2 all landed:
    # picker/release compare str(pin) to the graduated version
    # (lane_wake:249, jobs release_graduated), so a garbage pin is
    # silently never pickable/releasable (streams 3/6) and
    # cal_verdict safe_version drops it from calibration. Absent
    # stays allowed (selftest/legacy fixtures); digit-string stays
    # allowed (adopted U1-U5). Repair = pin the integer version.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _tv = fm.get("type_version")
        if _tv is not None and _tv != "" and not ((isinstance(_tv, int) and not isinstance(_tv, bool) and _tv >= 1)
                or (isinstance(_tv, str) and _tv.strip().isdigit() and int(_tv) >= 1)):
            raise SystemExit(f"{fm.get('instance_id')}: type_version {_tv!r} is not a positive integer — the picker compares the pin to the graduated version and a garbage pin is silently unpickable; pin the integer type version so the mark is readable")
    # GAPS-1336b C109/C110: the size-estimate mark, when present, must
    # be a positive integer at write(). Census 2026-12-18 13:36: 1127
    # instances, estimated_minutes on 1122 (all positive int 4-14),
    # absent 5 adopted -- clean by convention only. Planted write()
    # with estimated_minutes=soon/1.5/True/0/-5 all landed: the picker
    # sorts the raw value in its candidate tuple (jobs next_for,
    # lane_wake pick x4), so one string estimate TypeErrors pickup
    # for the whole lane (stream 3) and 0/negative distorts order and
    # the kill bucket (C109). mint_critique C22 checks critique time
    # only; write() is the door every instance passes. Absent/empty
    # stays allowed (picker default 10; adopted carry none). Repair =
    # stamp the positive integer estimate from the type file.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _em = fm.get("estimated_minutes")
        if _em is not None and _em != "" and (isinstance(_em, bool) or not isinstance(_em, int) or _em < 1):
            raise SystemExit(f"{fm.get('instance_id')}: estimated_minutes {_em!r} is not a positive integer — the picker sorts the raw estimate and one garbage value crashes pickup for the lane; stamp the integer estimate from the type file so the size mark is readable")
    # GAPS-1436b C188/C110: the deadline mark, when present, must be
    # an ISO date/datetime string at write(). Census 2026-12-18
    # 14:36: 1139 instances, deadline '' on 1133, '2026-12-16' on 1,
    # absent on 5 -- clean by convention only. Planted write() with
    # deadline=soon/123/1.5/True/2026-13-99/12/18/2026 all landed:
    # the picker sorts the raw value (jobs next_for, lane_wake
    # pick), so an int deadline TypeErrors pickup for the whole
    # lane on a priority tie (stream 3) and a garbage string
    # silently reorders it. Absent/empty stays allowed (picker
    # default '9999'). Repair = stamp an ISO date or clear it.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _dl = fm.get("deadline")
        if _dl is not None and _dl != "":
            _ok_dl = False
            if isinstance(_dl, str):
                try:
                    import datetime as _dt
                    _dt.datetime.fromisoformat(_dl.strip().replace("Z", "+00:00")); _ok_dl = True
                except ValueError:
                    _ok_dl = False
            if not _ok_dl:
                raise SystemExit(f"{fm.get('instance_id')}: deadline {_dl!r} is not an ISO date — the picker sorts the raw deadline and one garbage value crashes or reorders pickup for the lane; stamp an ISO date (YYYY-MM-DD) or clear it so the order mark is readable")
    # GAPS-1536 C116/C193/C110: the timestamp marks, when present,
    # must be ISO datetimes at write(). Census 2026-12-18 15:36:
    # 1141 instances, claimed_at non-empty 868, kill_at 784,
    # done_at 827, held_since 324, all ISO (legacy done_at space
    # form parses) -- clean by convention only. Planted write()
    # with soon/123/True/2026-13-99T99:99 in each all landed:
    # parse_t() consumers then crash -- kill_scan on kill_at
    # (stream 3), seal own_minutes on claimed_at, review wait on
    # done_at (streams 4/5), held pause on held_since. Absent/
    # empty stays allowed (unclaimed/unheld shapes). Repair =
    # stamp the ISO instant from the engine or clear it.
    # n-3142 unit 3 (TLDR-0933): the same tz-aware _iso_ok the
    # review family binds now binds these four too. Census
    # 2026-12-19 09:33, 1224 instances: claimed_at tz-aware 934,
    # kill_at 855, held_since 328, reviewed_at 832 -- 0 naive/
    # date-only/space-form each, so binding breaks nothing landed.
    # done_at tz-aware 891 + 5 legacy naive-space (adopted U1-U5
    # PDF-FINAL100-*-ADOPT, e.g. '2026-12-12 18:26'): a naive/
    # date-only done_at lands only when identical to the value
    # already on disk at this path (landed legacy carried
    # through a rewrite; unchanged garbage still refuses); any
    # new or changed value must be
    # tz-aware, so new writes are bound without breaking the 5.
    # Noema planted naive claimed_at + date-only done_at LANDED
    # under the old any-ISO check.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _tk in ("claimed_at", "kill_at", "done_at", "held_since"):
            _tv2 = fm.get(_tk)
            if _tv2 is None or _tv2 == "":
                continue
            if _iso_ok(_tv2):
                continue
            if _tk == "done_at" and os.path.exists(path):
                try: _legacy_done = read(path)[0].get("done_at")
                except BaseException: _legacy_done = None
                _legacy_parses = isinstance(_legacy_done, (str, dt.datetime, dt.date))
                if _legacy_parses and isinstance(_legacy_done, str):
                    try: dt.datetime.fromisoformat(_legacy_done.strip().replace("Z", "+00:00"))
                    except ValueError: _legacy_parses = False
                if _legacy_parses and _legacy_done == _tv2:
                    continue  # landed legacy value, unchanged
            raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv2!r} is not a timezone-aware ISO instant — kill-scan, seal and review parse it with parse_t and a naive/date-only stamp carries no instant for that math; stamp the tz-aware ISO instant or clear it so the time mark is readable")
    # GAPS-1636 C179/C193/C110: the counter marks, when present,
    # must be non-negative integers at write(). Census 2026-12-18
    # 16:36: 1121 readable instances, held_count 288,
    # chain_strikes 104, killed_count 47, all non-negative int --
    # clean by convention only. Planted write() with
    # two/1.5/True/-1 in each all landed: move() HELD does
    # held_count+1, readiness chain_strikes+1 (>=2 escalates),
    # kill_scan killed_count+1 (>=2 escalates) -- a string
    # crashes those streams, a negative silently delays
    # escalation. Absent stays allowed (never held/killed).
    # Repair = stamp the integer count from the engine or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _ck in ("held_count", "chain_strikes", "killed_count"):
            _cv = fm.get(_ck)
            if _cv is None:
                continue
            if isinstance(_cv, bool) or not isinstance(_cv, int) or _cv < 0:
                raise SystemExit(f"{fm.get('instance_id')}: {_ck} {_cv!r} is not a non-negative integer — move/readiness/kill-scan increment it and compare it to the escalation threshold, so one garbage counter crashes or silently delays escalation; stamp the integer count or clear it so the counter mark is readable")
    # GAPS-1736 C112/C110: the attempt/duration marks, when present,
    # must be readable numbers at write(). Census 2026-12-18 17:36:
    # attempts on 1146 (all non-negative int), held_minutes 672 (all
    # 0), own_minutes 1138 (empty or non-negative number),
    # review_wait_minutes 664 (non-negative number) -- clean by
    # convention only. Planted write() attempts=two/1.5/True/-1 and
    # held/own/review_wait = soon/True/-1 each all landed:
    # reactivate does attempts+1 (batch_gate reads attempts as the
    # reactivate mark), commit_check float(held_minutes) for the
    # held-pause audit, mint_critique audits own_minutes as the round
    # clock -- a string crashes those streams, a negative fakes a
    # shorter round / earlier attempt. Absent/empty stays allowed
    # (fresh mint shapes). Repair = stamp the measured number or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _av = fm.get("attempts")
        if _av is not None and _av != "":
            if isinstance(_av, bool) or not isinstance(_av, int) or _av < 0:
                raise SystemExit(f"{fm.get('instance_id')}: attempts {_av!r} is not a non-negative integer — reactivate increments it and batch_gate reads it as the attempt mark, so one garbage value crashes or fakes the attempt count; stamp the integer count or clear it so the attempt mark is readable")
        for _dk in ("held_minutes", "own_minutes", "review_wait_minutes"):
            _dv = fm.get(_dk)
            if _dv is None or _dv == "":
                continue
            if isinstance(_dv, bool) or not isinstance(_dv, (int, float)) or _dv < 0:
                raise SystemExit(f"{fm.get('instance_id')}: {_dk} {_dv!r} is not a non-negative number — commit_check and mint_critique read it as a measured duration, so one garbage value crashes the audit or fakes a shorter round; stamp the measured minutes or clear it so the duration mark is readable")
    # GAPS-1836 C230/C191/C110: the list marks (history,
    # depends_on_instances), when present, must be lists of strings
    # at write(). Census 2026-12-18 18:36: 1146 instances, history on
    # 1141, depends_on_instances on 1146 (873 list + 273 []) -- clean
    # by convention only. Planted write() history=garbage/{}/[123] and
    # depends_on_instances=one-id/{}/[123]/[""] all landed: every
    # hand-off gate reads history only `if isinstance(..., list)`
    # else [], so a string history silently erases the hand-off
    # trail the gates check, and readiness/deps iterate
    # depends_on_instances raw -- a string iterates characters, so
    # no dep is ever DONE and the job waits forever (or a dict fakes
    # deps). Absent/None stays allowed (fresh/legacy shapes).
    # Repair = stamp the list of history lines / dep instance ids.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _hv = fm.get("history")
        if _hv is not None and (not isinstance(_hv, list)
                                or any(not isinstance(_e, str) for _e in _hv)):
            raise SystemExit(f"{fm.get('instance_id')}: history {_hv!r} is not a list of history lines — every hand-off gate reads a non-list history as empty, erasing the mark trail; stamp the list of '<iso> OLD->NEW note' lines so the hand-offs stay readable")
        _depv = fm.get("depends_on_instances")
        if _depv is not None and (not isinstance(_depv, list)
                                  or any(not isinstance(_e, str) or not _e.strip() for _e in _depv)):
            raise SystemExit(f"{fm.get('instance_id')}: depends_on_instances {_depv!r} is not a list of instance ids — readiness iterates it raw, so a string waits on its own characters forever; stamp the list of dep instance ids (or []) so dependencies decide holds")
    # GAPS-1936 C064/C110: the path marks (inputs, target_files,
    # target_paths, may_create_paths), when present, must be lists of
    # non-empty strings at write(). Census 2026-12-18 19:36: 1150
    # instances, inputs on 1145, target_files/target_paths/
    # may_create_paths on 1150 -- clean by convention only. Planted
    # write() inputs=one-input/[123], target_files=plans/x.md/{}/[""],
    # may_create_paths=/entries/*/[123], target_paths=plans/ all
    # landed: consumers iterate the raw value -- a string target_files
    # iterates characters (commit_check live_targets, jobs scope set),
    # `note not in target_files` becomes a substring test, and a dict
    # fakes the allowed-write set, so the scope hand-off mark (which
    # files this job may touch, stream 3) is unreadable or forged.
    # Absent/None stays allowed (legacy/adopted shapes). Repair =
    # stamp the list of input descriptions / paths (or []).
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _pk in ("inputs", "target_files", "target_paths", "may_create_paths"):
            _pv = fm.get(_pk)
            if _pv is not None and (not isinstance(_pv, list)
                                    or any(not isinstance(_e, str) or not _e.strip() for _e in _pv)):
                raise SystemExit(f"{fm.get('instance_id')}: {_pk} {_pv!r} is not a list of paths — scope/commit checks iterate it raw, so a string iterates characters and a dict fakes the allowed set; stamp the list of {_pk} (or []) so the scope mark is readable")
    # GAPS-2136 C430/C110: the critique mark (create->criticize->
    # update twice, stream 2 approve), when present, must be a list
    # of pass stamps {pass: positive int, by, verdict:
    # clean|flagged|fixed, note} at write(). Census 2026-12-18
    # 21:36: 1151 instances, critique on 526 (1070 stamps, verdict
    # clean768/flagged266/fixed36, pass int 1-6, side ravi/noema
    # + 4 legacy no-side) -- clean by convention only. Planted
    # write() critique=yes/123/{pass:1}/[123]/[clean] and stamps
    # with pass two/True/0, blank by/note, verdict banana, side
    # mars all landed: passes() drops non-dict entries silently
    # (approval trail erased, round unapprovable with no why) and
    # int(True)==1 lets a bool pose as pass 1 in critique_ok.
    # Absent/None/[] stays allowed (not yet critiqued). Repair =
    # record passes via jobs.py critique so stamps land readable.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _cq = fm.get("critique")
        if _cq is not None and (not isinstance(_cq, list) or any(
                not isinstance(_e, dict)
                or not isinstance(_e.get("pass"), int) or isinstance(_e.get("pass"), bool)
                or _e.get("pass") < 1
                or not str(_e.get("by") or "").strip()
                or _e.get("verdict") not in ("clean", "flagged", "fixed")
                or not str(_e.get("note") or "").strip()
                or (_e.get("side") is not None and _e.get("side") not in ("ravi", "noema"))
                for _e in _cq)):
            raise SystemExit(f"{fm.get('instance_id')}: critique {_cq!r} is not a list of pass stamps — approval reads it raw, non-dict entries vanish and a bool pass poses as pass 1; record passes via jobs.py critique so the approve mark is readable")
    # GAPS-2236 C120/C110: the source-pin mark (input sha pinned at
    # round start, streams 1/3/6), when present, must be a list of
    # non-empty strings (legacy adopted) or {path[, sha]} dicts at
    # write(). Census 2026-12-18 22:36: 1130 instances, 5659 source
    # entries (5156 path+sha, 194 path-only, 309 legacy strings) --
    # clean by convention only. Planted write() source=plans/x.md/
    # 123/{path:x}/[123]/[""]/[{sha:abc}]/[{path:""}]/[{path:123}]/
    # [{path:x,sha:""}]/[{path:x,sha:123}] all landed: consumers
    # filter isinstance(dict) (jobs readiness/review, lane_wake
    # STANDARDS pin, mint_critique same-input), so garbage entries
    # vanish silently and the pinned-input trail is erased while
    # star/readiness read the lifecycle. Absent/None/[] allowed.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _src = fm.get("source")
        if _src is not None and (not isinstance(_src, list) or any(
                not ((isinstance(_e, str) and _e.strip())
                     or (isinstance(_e, dict)
                         and isinstance(_e.get("path"), str) and _e.get("path").strip()
                         and ("sha" not in _e or (isinstance(_e.get("sha"), str) and _e.get("sha").strip()))))
                for _e in _src)):
            raise SystemExit(f"{fm.get('instance_id')}: source {_src!r} is not a list of pinned inputs — consumers drop non-dict entries silently, erasing the same-input pin; stamp source as [{{path, sha}}] so the pin mark is readable")
    # GAPS-2336 C099/C102/C110: the objective/scope mark (what this
    # instance is for and where it sits, streams 1/3/6), when
    # present, must be a non-empty objective string and a scope
    # dict of string values at write(). Census 2026-12-18 23:36:
    # 1155 instances DONE791 HELD40 INVALIDATED242, objective str
    # 1155/1155, scope dict 1155/1155 (video/unit/segment/scene/
    # beat, all string values) -- clean by convention only.
    # Planted write() objective=''/123/{}/[] and scope='unit-06'/
    # 123/[]/{unit:123}/{123:x} all landed: consumers call
    # (fm.get("scope") or {}).get("unit") raw (jobs readiness,
    # lane_wake pick, mint_critique same-input), so a string scope
    # AttributeErrors pickup lane-wide, an int unit silently never
    # matches its pair, and an empty/garbage objective erases why
    # the job exists (C099: one real objective) while duplicate/
    # same-input checks read it. Absent/None stays allowed
    # (fixtures/legacy). Repair = stamp the objective sentence and
    # scope {video,unit,segment,scene,beat} from mint.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _obj = fm.get("objective")
        if _obj is not None and not (isinstance(_obj, str) and _obj.strip()):
            raise SystemExit(f"{fm.get('instance_id')}: objective {_obj!r} is not a non-empty string — an instance must name the one real objective it was minted for; stamp the objective sentence so duplicate/same-input checks can read it")
        _scp = fm.get("scope")
        if _scp is not None and (not isinstance(_scp, dict) or any(
                not isinstance(_k, str) or not isinstance(_v, str)
                for _k, _v in _scp.items())):
            raise SystemExit(f"{fm.get('instance_id')}: scope {_scp!r} is not a dict of string values — consumers call scope.get(unit/segment) raw, so a garbage scope crashes pickup or never matches its pair; stamp scope as {{video,unit,segment,scene,beat}} strings so the mark is readable")
    # GAPS-0036d C207/C110: the lane-routing mark (default_lane +
    # side_chats, stream 3 pickup), when present, must be readable
    # lane names at write(). Census 2026-12-19 00:36: 1150 instances
    # default_lane builder834/reviewer262/lead54, side_chats
    # builder1007/reviewer945/lead54; type files add main/condenser
    # and fixtures use named lanes (context/execute/Reviews), so the
    # vocabulary is open -- but every value is one token. Planted
    # write() default_lane=123/"two words" and side_chats=builder/
    # [123]/[""]/123 all landed: picker fit is (side_chats |
    # {default_lane}) & lane names (lane_wake pick, jobs next_for),
    # so a non-string role matches no lane and a string side_chats
    # iterates characters -- silently unpickable. C207 was
    # IMPLEMENTED, contradicted -> PARTIAL. Absent/None/empty
    # default_lane stays allowed (legacy/adopted). Repair = stamp
    # the lane role/name from the type file.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _dl2 = fm.get("default_lane")
        if _dl2 is not None and _dl2 != "" and not (isinstance(_dl2, str)
                and _dl2.strip() and not any(_c.isspace() for _c in _dl2.strip())):
            raise SystemExit(f"{fm.get('instance_id')}: default_lane {_dl2!r} is not a lane name \u2014 picker lane-fit matches it against lane names, so a garbage value is pickable by no lane; stamp the lane role from the type file so the routing mark is readable")
        _sc = fm.get("side_chats")
        if _sc is not None and (not isinstance(_sc, list) or any(
                not isinstance(_e, str) or not _e.strip()
                or any(_c.isspace() for _c in _e.strip()) for _e in _sc)):
            raise SystemExit(f"{fm.get('instance_id')}: side_chats {_sc!r} is not a list of lane names \u2014 picker lane-fit unions it with default_lane, so a string iterates characters and a garbage entry matches no lane; stamp side_chats as a list of lane roles so the routing mark is readable")
    # GAPS-0136 C102/C103/C110: the kind/children mark (atomic vs
    # composite frame, streams 1/3/6), when present, must be
    # readable at write(). Census 2026-12-19 01:36: 1157 instances,
    # kind atomic1145/composite7/absent5(adopted), children list
    # of 12 strings on every composite, empty on atomic -- clean
    # by convention only. Planted write() kind=banana/123,
    # children="KID1"/[123]/[""], atomic with children all landed:
    # a garbage kind is neither atomic work nor a composite frame
    # (close proof keys on children/parent_instance), a string
    # children iterates characters, and atomic-with-children
    # claims a frame that never closes. Composite with empty
    # children stays allowed (frames open first, children mint
    # after). C102/A-1159 completion: absent kind or children is
    # REFUSED on non-adopted writes; only the adopted legacy ids in
    # adopted_kind_exemptions.json (run_kind adopted) may lack them.
    # Census 2026-12-19: 1340 instances, 1335 complete, 5 adopted
    # exempt, 0 other would fail; all 104 mintable types carry
    # kind+children, so mint/pickup are unbroken. Repair = stamp
    # kind atomic|composite and children as instance ids ([] atomic).
    if isinstance(fm, dict) and "lifecycle" in fm:
        _kind = fm.get("kind")
        if _kind is not None and _kind != "" and _kind not in ("atomic", "composite"):
            raise SystemExit(f"{fm.get('instance_id')}: kind {_kind!r} is not atomic|composite \u2014 a job is either atomic work or a composite frame; stamp the kind from the type file so the mark is readable")
        _kids = fm.get("children")
        if _kids is not None and (not isinstance(_kids, list) or any(
                not isinstance(_e, str) or not _e.strip() for _e in _kids)):
            raise SystemExit(f"{fm.get('instance_id')}: children {_kids!r} is not a list of child instance ids \u2014 composite close proof reads it raw, so a string iterates characters; stamp children as a list of instance ids so the frame mark is readable")
        if _kind == "atomic" and _kids:
            raise SystemExit(f"{fm.get('instance_id')}: kind atomic with children {_kids!r} \u2014 an atomic job has no frame to close; stamp kind composite or clear children so the mark is readable")
        if (_kind is None or _kind == "" or _kids is None) and not _adopted_kind_exempt(fm):
            raise SystemExit(f"{fm.get('instance_id')}: kind {_kind!r} / children {_kids!r} absent \u2014 a non-adopted job must name atomic|composite and its children list ([] for atomic) so the atomic-job mark is readable; stamp kind+children from the type file (adopted legacy exemptions: core/jobs/adopted_kind_exemptions.json)")
    # r-2427 row60 / n-3075 / wake0253: the list marks filter_tags and
    # skills_to_load, when present, must be lists of non-empty names at
    # write(). Census (r-2427): both lists on 1127 instances, clean by
    # convention only; planted write() string/[123]/[""]/123/blank for
    # either field all landed 10/10 at 6a74721b -- a string filter_tags
    # iterates characters in picker tag-fit (next_for), a garbage
    # skills_to_load loads nothing the worker was told to load, and
    # mint() fm.update(fill) stamps either onto a type that does not
    # carry the key (A-282 restore only covers keys the type carries).
    # batch_gate rule 33 already refuses these shapes at the landing
    # door (n-3075); this closes the engine door so mint/write refuse
    # before a manifest exists. Absent/None/empty stays allowed
    # (adopted/legacy, skills_to_load: [] is the common type stamp).
    # Repair = stamp both lists from the type file.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _lk in ("filter_tags", "skills_to_load"):
            _lv = fm.get(_lk)
            if _lv is not None and (not isinstance(_lv, list) or any(
                    not isinstance(_e, str) or not _e.strip() for _e in _lv)):
                raise SystemExit(f"{fm.get('instance_id')}: {_lk} {_lv!r} is not a list of non-empty names \u2014 picker tag-fit and skill loading read it raw, so a string iterates characters and a garbage entry matches/loads nothing; stamp {_lk} as a list of names from the type file so the mark is readable (r-2427 row60)")
    # GAPS-0336 C109/C193/C110: the size/kill marks (size_bucket,
    # kill_at_minutes), when present, must be a real bucket and its
    # double at write(). Census 2026-12-19 03:36: 1136 readable
    # instances, both marks on 1131 (bucket 5x216/10x873/20x42,
    # kill always 2x bucket), absent 5 adopted -- clean by
    # convention only. Planted write() size_bucket='10'/7/0/True/
    # 10.0, kill_at_minutes='20'/0/-20/True, and mismatched pairs
    # 10+15 / 10+60 all landed 11/11: claim() does
    # timedelta(minutes=kill_at_minutes) raw, so a string crashes
    # pickup (stream 3), 0/negative kills at claim, and a mismatched
    # pair silently unbinds the kill clock from the size bucket
    # (C109). types_lint/mint_critique C21 check type files and
    # test rounds only; write() is the door every instance passes.
    # Absent/None/empty stays allowed (adopted/legacy fixtures).
    # Repair = stamp size_bucket from BUCKETS and kill_at_minutes
    # as twice it, as mint() does.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _sb, _km = fm.get("size_bucket"), fm.get("kill_at_minutes")
        if _sb is not None and _sb != "" and (isinstance(_sb, bool)
                or not isinstance(_sb, int) or _sb not in BUCKETS):
            raise SystemExit(f"{fm.get('instance_id')}: size_bucket {_sb!r} is not a sizing bucket {BUCKETS} — the kill clock binds to the bucket, so a garbage bucket unbinds it; stamp the bucket for the estimate so the size mark is readable")
        if _km is not None and _km != "" and (isinstance(_km, bool)
                or not isinstance(_km, int) or _km not in tuple(2 * _b for _b in BUCKETS)
                or (isinstance(_sb, int) and not isinstance(_sb, bool)
                    and _sb in BUCKETS and _km != 2 * _sb)):
            raise SystemExit(f"{fm.get('instance_id')}: kill_at_minutes {_km!r} is not twice size_bucket {_sb!r} — claim() sets kill_at from it raw, so a garbage or mismatched value crashes pickup or kills at claim; stamp kill_at_minutes as 2x the size bucket so the kill mark is readable")
    # GAPS-0436 C108/C110: the contract marks (standards_groups,
    # instance_fill, deliverables), when present, must be readable
    # at write(). Census 2026-12-19 04:36: 1172 instances, all
    # three lists on 1167 (absent 5 adopted), standards/fill
    # entries all non-empty strings, 4866 deliverables all dicts
    # {check,kind,path[,input]} -- clean by convention only.
    # Planted write() standards_groups=visual/[123]/[""],
    # instance_fill=objective/[123]/[""], deliverables=x/
    # [banana]/[123]/[{kind:file}]/[{check:""}]/[{check:123}]/
    # [{check:..,kind:123}] all landed 13/13: a string list
    # iterates characters in standards injection / fill lookup,
    # and a deliverable with no readable check is a proof command
    # review/seal silently skip (C108), so DONE can land unproven.
    # types_lint/review_checks check type files / review time;
    # write() is the door every instance passes. Absent/None/
    # empty stays allowed (adopted/legacy). Repair = stamp the
    # lists and {kind,path,check} records from the type file.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _ck in ("standards_groups", "instance_fill"):
            _cv = fm.get(_ck)
            if _cv is not None and (not isinstance(_cv, list) or any(
                    not isinstance(_e, str) or not _e.strip() for _e in _cv)):
                raise SystemExit(f"{fm.get('instance_id')}: {_ck} {_cv!r} is not a list of non-empty names — standards injection and fill lookup read it raw, so a string iterates characters and a garbage entry injects/loads nothing; stamp {_ck} as a list of names from the type file so the contract mark is readable")
        _dv = fm.get("deliverables")
        if _dv is not None and (not isinstance(_dv, list) or any(
                not isinstance(_e, dict)
                or not isinstance(_e.get("check"), str) or not _e.get("check").strip()
                or any(_f in _e and (not isinstance(_e[_f], str) or not _e[_f].strip())
                       for _f in ("kind", "path"))
                or ("input" in _e and not isinstance(_e["input"], (bool, str)))
                for _e in _dv)):
            raise SystemExit(f"{fm.get('instance_id')}: deliverables {_dv!r} is not a list of {{kind,path,check}} records — seal/review run each check raw, so a garbage entry is silently skipped and DONE lands unproven; stamp deliverables as records with a non-empty check command from the type file so the proof mark is readable")
    # GAPS-0536 C178/C110: the boolean marks (hadi_verdict,
    # accept_output, step_stamps_missing, style_examples), when
    # present, must be real booleans at write(). Census 2026-12-19
    # 05:36: 1152 instances, hadi_verdict bool 678 (52 true),
    # accept_output bool 590 (47 true), step_stamps_missing bool
    # 235, style_examples bool 81 -- clean by convention only.
    # Planted write() hadi_verdict='false'/'no'/1/'yes' and
    # accept_output='false'/'no'/0/'banana' all landed 8/8:
    # commit_check reads hadi_verdict by truthiness, so the string
    # 'false' fakes a Hadi gate and demands a Hadi-Ref trailer
    # (stream 7), and a garbage accept_output is read three ways
    # (truthiness, mint_critique C14 string set, clone_mint bool
    # check) so test output can read accepted. clone_mint already
    # normalises its fill; write() is the door every instance
    # passes. Absent/None stays allowed (legacy/adopted).
    # Repair = stamp true/false, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _bk in ("hadi_verdict", "accept_output",
                    "step_stamps_missing", "style_examples"):
            _bv = fm.get(_bk)
            if _bv is not None and not isinstance(_bv, bool):
                raise SystemExit(f"{fm.get('instance_id')}: {_bk} {_bv!r} is not a boolean — readers test it by truthiness, so the string 'false' fakes the mark; stamp true or false so the verdict mark is readable")
    # GAPS-0636 C116/C114/C110: the identity-string marks
    # (claimed_by, held_on, seal_output, maker_run, claimed_head,
    # skill_path, skill_sha, style_sha) must be strings at write(),
    # and reviewed_at an ISO datetime. Census 2026-12-19 06:36:
    # 1194 instances, claimed_by str 904, held_on str 218,
    # seal_output str 844, maker_run str 232, reviewed_at str 800
    # -- clean by convention only. Planted write() CLAIMED
    # claimed_by=123/{by:x}, HELD held_on=123/[x], SUBMITTED
    # seal_output=123, IN_REVIEW maker_run=123, claimed_head/
    # skill_sha=123, style_sha=[], DONE reviewed_at=soon all
    # landed 10/10: state gates read str(value or "") so a dict
    # poses as a claim owner (streams 3/4/5 non-maker proof reads
    # maker_run/claimed_by raw) and a garbage reviewed_at breaks
    # review-wait ordering. Absent/None/empty stays allowed.
    # Repair = stamp the string mark from claim/seal/review, or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _sk in ("claimed_by", "held_on", "seal_output", "maker_run",
                    "claimed_head", "skill_path", "skill_sha", "style_sha"):
            _sv = fm.get(_sk)
            if _sv is not None and not isinstance(_sv, str):
                raise SystemExit(f"{fm.get('instance_id')}: {_sk} {_sv!r} is not a string mark — claim/seal/review gates read it by truthiness, so a dict or number poses as the owner/output; stamp the string from claim/seal so the identity mark is readable")
        _ra = fm.get("reviewed_at")
        if _ra is not None and _ra != "" and not _iso_ok(_ra):
            # n-3142 unit 3: tz-aware like review.at (census above:
            # 832 tz-aware, 0 legacy); naive reviewed_at LANDED
            # under the old any-ISO check.
            raise SystemExit(f"{fm.get('instance_id')}: reviewed_at {_ra!r} is not a timezone-aware ISO instant — review-wait ordering parses it raw and a naive/date-only stamp carries no instant; stamp the tz-aware ISO instant from review or clear it so the time mark is readable")
    # GAPS-0736b C110/C116: the review-record marks (review_claim,
    # side_reviews, step_stamps) must be readable records at write().
    # Census 2026-12-19 07:36: 1207 instances, review_claim 1 dict
    # {at,by,expires}, side_reviews 278 lists / 279 entries
    # {at,by,verdict=yes}, step_stamps 0 -- clean by convention only.
    # Planted write() review_claim="x"/{by:123}/{expires:garbage}/
    # {at only}, side_reviews="yes"/[123]/{by:123}/{verdict:maybe},
    # step_stamps="x"/[123]/{step:123}/{at:soon} all landed 12/12:
    # _live_review_claim reads a garbage claim as NO claim, so the
    # review lock silently voids and two reviewers collide (streams
    # 4/5); a garbage side_reviews verdict fakes the side-chat trail
    # graduation relies on; garbage step_stamps breaks the timeline
    # proof. Engine writers stamp records (review_claim(),
    # side_review stamp, step()); absent/None/empty stays allowed.
    # Repair = stamp the record via the engine, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        # _iso_ok is module-level (n-3139/n-3142): census 2026-12-19
        # 876 review + 297 side_review at, 297 side_reviews entries,
        # 1 review_claim -- 0 non-tz-aware, no landed instance breaks.
        _rcv = fm.get("review_claim")
        if _rcv is not None and (not isinstance(_rcv, dict)
                or not isinstance(_rcv.get("by"), str) or not _rcv.get("by").strip()
                or not _iso_ok(_rcv.get("at")) or not _iso_ok(_rcv.get("expires"))):
            raise SystemExit(f"{fm.get('instance_id')}: review_claim {_rcv!r} is not a {{by,at,expires}} record — a garbage claim reads as no claim, so the review lock silently voids; take it via review-claim so the lock mark is readable")
        _srv = fm.get("side_reviews")
        if _srv is not None and (not isinstance(_srv, list) or any(
                not isinstance(_e, dict)
                or not isinstance(_e.get("by"), str) or not _e.get("by").strip()
                or str(_e.get("verdict")).strip().lower() not in ("yes", "no", "true", "false")
                or not _iso_ok(_e.get("at"))  # n-3139: at required, tz-aware
                for _e in _srv)):
            raise SystemExit(f"{fm.get('instance_id')}: side_reviews {_srv!r} is not a list of {{by,verdict,at}} records — the side-chat trail proves graduation review is real, so a garbage entry fakes it; stamp via side_review so the trail mark is readable")
        _ssv = fm.get("step_stamps")
        if _ssv is not None and (not isinstance(_ssv, list) or any(
                not isinstance(_e, dict)
                or not isinstance(_e.get("step"), str) or not _e.get("step").strip()
                or not _iso_ok(_e.get("at"))
                for _e in _ssv)):
            raise SystemExit(f"{fm.get('instance_id')}: step_stamps {_ssv!r} is not a list of {{step,at}} records — the step timeline proves the run happened in order; stamp via step so the timeline mark is readable")
        # GAPS-0836 C278/C407/C110: the verdict stamps themselves
        # (review, side_review) must be readable records at write().
        # Census 2026-12-19 08:36: 1216 instances, review 869 dicts
        # {at,by,evidence,verdict} (+1 second_at/second_evidence),
        # side_review 290 same shape -- clean by convention only.
        # GAPS-0236/0336 check verdict value + str(by/evidence)
        # non-empty, so planted write() review by=123, evidence={},
        # at=soon/123, side_review by={}, evidence=123, at=garbage,
        # review second_at=soon all landed 8/8: a dict/number poses
        # as the reviewer (non-maker proof, streams 4/5, star
        # ledger stream 6 reads by raw) and a garbage at breaks
        # review-wait ordering. Engine writers stamp strings + ISO
        # at (review(), side_review stamp()); absent/None stamp
        # allowed, at required ISO (n-3136: all 869 review + 290
        # side_review stamps already carry it), second_at optional
        # but ISO when present.
        for _vk in ("review", "side_review"):
            _vv = fm.get(_vk)
            if _vv is not None and (not isinstance(_vv, dict)
                    or not isinstance(_vv.get("by"), str) or not _vv.get("by").strip()
                    or not isinstance(_vv.get("evidence"), str) or not _vv.get("evidence").strip()
                    or not _iso_ok(_vv.get("at"))
                    or (_vv.get("second_at") is not None and not _iso_ok(_vv.get("second_at")))
                    or (_vv.get("second_evidence") is not None and (not isinstance(_vv.get("second_evidence"), str) or not _vv.get("second_evidence").strip()))):
                raise SystemExit(f"{fm.get('instance_id')}: {_vk} {_vv!r} is not a {{by,verdict,evidence,at}} record — a garbage reviewer/evidence poses as the verdict and a garbage at breaks review ordering; stamp via {'side_review stamp' if _vk == 'side_review' else 'review'} so the verdict mark is readable")
    # GAPS-0936 C208/C278/C110: the maker-exclusion marks
    # (chain_makers, paired_makers, not_by) must be lists of
    # non-empty maker names at write(). Census 2026-12-19 09:36:
    # 1224 instances, chain_makers 290 lists/1481 string entries,
    # paired_makers 51/80, not_by 38/40 -- clean by convention
    # only. Planted write() each ="ravi-lane"/123/[123]/[""]/[{}]
    # all landed 15/15: consumers test membership raw (lane_wake
    # chain/paired fit, jobs redo not_by, paired_maker_refusal),
    # so a string iterates characters / substring-matches and a
    # garbage entry never equals the maker -- the maker reviews
    # its own work (streams 4/5, star proof 6). Absent/None/[]
    # stays allowed. Repair = stamp the maker list, or clear it.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _mk in ("chain_makers", "paired_makers", "not_by"):
            _mv = fm.get(_mk)
            if _mv is not None and (not isinstance(_mv, list) or any(
                    not isinstance(_e, str) or not _e.strip() for _e in _mv)):
                raise SystemExit(f"{fm.get('instance_id')}: {_mk} {_mv!r} is not a list of maker names — non-maker gates test membership raw, so a string or garbage entry lets the maker review its own work; stamp the maker names as a list so the exclusion mark is readable")
    # GAPS-1036 C424/C110: the deadline-bypass marks
    # (reassigned_from/to, reassign_reason, reassigned_at,
    # reviewed_by_fallback, run_by_other_side) must be readable
    # strings / a tz-aware ISO instant at write(). Census
    # 2026-12-19 10:36: 1228 instances, reassigned_* 125 each
    # (from noema/ravi-cross-review, to fallback-lane/check-review),
    # reviewed_by_fallback 64, run_by_other_side 51 -- clean by
    # convention only. Planted write() each =123/{}/[] and
    # reassigned_at=soon/123/date-only all landed 12/12: a truthy
    # garbage reassigned_from opens the fallback review path
    # (_review_gate), garbage reassigned_to never matches
    # FALLBACK_TARGETS/check-review so the bypass silently voids,
    # garbage reviewed_by_fallback poses as a deadline review and
    # garbage run_by_other_side breaks the other-side star
    # exclusion (streams 4/5, star proof 6). Absent/None/empty
    # stays allowed. Repair = stamp via review_deadline/claim
    # deadline, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _rk2 in ("reassigned_from", "reassigned_to",
                     "reassign_reason", "reviewed_by_fallback",
                     "run_by_other_side"):
            _rv = fm.get(_rk2)
            if _rv is not None and _rv != "" and not isinstance(_rv, str):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk2} {_rv!r} is not a string mark \u2014 deadline gates read it by truthiness/membership, so garbage opens or voids the bypass; stamp it via review-deadline/claim-deadline so the reassignment mark is readable")
        _rat = fm.get("reassigned_at")
        if _rat is not None and _rat != "" and not _iso_ok(_rat):
            raise SystemExit(f"{fm.get('instance_id')}: reassigned_at {_rat!r} is not a timezone-aware ISO instant \u2014 deadline ordering parses it raw and a naive/date-only stamp carries no instant; stamp the tz-aware ISO instant from review-deadline or clear it so the time mark is readable")
    # GAPS-1136b C121/C110: the graduated pair mark
    # (graduated_version + graduated_at) must be a whole readable
    # pair at write(). Census 2026-12-19 11:36: 1233 instances,
    # 329 carry the pair (285 test + 44 production), every
    # graduated_version a positive int <= version and every
    # graduated_at a tz-aware ISO string -- clean by convention
    # only (mint_critique C55 flags open test rounds at audit,
    # production and closed rounds exempt, write() never did).
    # Planted write() half pair, string/zero/bool/float/future
    # graduated_version and garbage/number/date-only
    # graduated_at all landed 10/10: a forged or half graduation
    # mark lets a round claim a graduated type/version the star
    # ledger never graduated (stream 6, production pin 3).
    # Absent/None pair stays allowed (ungraduated shape).
    # Repair = stamp the ledger pair, or drop both.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _gv, _ga = fm.get("graduated_version"), fm.get("graduated_at")
        if _gv is not None or _ga is not None:
            _ver = fm.get("version")
            if not isinstance(_gv, int) or isinstance(_gv, bool) or _gv < 1 \
                    or (isinstance(_ver, int) and not isinstance(_ver, bool)
                        and _gv > _ver) or not _iso_ok(_ga):
                raise SystemExit(f"{fm.get('instance_id')}: graduated_version {_gv!r} / graduated_at {_ga!r} is not a whole graduated pair \u2014 a half or garbage mark claims a graduation the star ledger never made; stamp graduated_version (last star version) + graduated_at (tz-aware ISO) together, or drop both, so the graduation mark is readable")
    # GAPS-1236 C059/C110: the pause/note count marks, when present,
    # must be readable numbers at write(). Census 2026-12-19 12:36:
    # 1241 instances, paused_minutes on 51 (all non-negative float,
    # max 2803.9), applied_notes on 16 (all int 0) -- clean by
    # convention only. Planted write() paused_minutes="5"/-1/True/[]
    # and applied_notes="3"/-1/True/1.5 all landed 8/8: move()
    # un-hold does paused_minutes + paused and shifts kill_at by it,
    # so a string crashes the un-hold (stream 3) and a negative
    # fakes a shorter pause / earlier kill; applied_notes is the
    # FINAL100 notes-applied count, garbage fakes cleanup progress.
    # C059 was IMPLEMENTED, contradicted. Absent/None/empty allowed.
    # Repair = stamp the measured pause / integer count, or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _pm = fm.get("paused_minutes")
        if _pm is not None and _pm != "":
            if isinstance(_pm, bool) or not isinstance(_pm, (int, float)) \
                    or _pm < 0 or _pm != _pm or _pm == float("inf"):
                raise SystemExit(f"{fm.get('instance_id')}: paused_minutes {_pm!r} is not a non-negative number \u2014 move() adds the un-hold pause to it and shifts kill_at by it, so one garbage value crashes the un-hold or fakes a shorter pause; stamp the measured minutes or clear it so the pause mark is readable")
        _an = fm.get("applied_notes")
        if _an is not None and _an != "":
            if isinstance(_an, bool) or not isinstance(_an, int) or _an < 0:
                raise SystemExit(f"{fm.get('instance_id')}: applied_notes {_an!r} is not a non-negative integer \u2014 it is the notes-applied count cleanup reads, so garbage fakes progress; stamp the integer count or clear it so the count mark is readable")
    # GAPS-1336 C112/C191/C110: the redo/attempt trail marks, when
    # present, must be readable at write(). Census 2026-12-19 13:36:
    # 1249 instances, attempt_history on 80 (82 dict entries
    # {id,by,at,verdict,cause} all strings, at tz-aware 82/82, by
    # empty on 16, + 3 string entries), changes on 57 (60 strings),
    # redo_of on 1244 (45 non-empty), parent_instance on 1244 (all
    # empty), reviewer_cause on 34 (all strings) -- clean by
    # convention only. Planted write() attempt_history string /
    # [123] / [{id:123}] / [{cause only}], changes string / [123] /
    # [""], redo_of 123 / {} / self, parent_instance [] / 123 /
    # self and reviewer_cause {} all landed 14/14: redo() does
    # list(attempt_history) (a string becomes one entry per
    # character) and reactivate() appends to it raw, so garbage
    # crashes or erases the trail history injection reads (stream
    # 3 pickup/run, 4 review); a self redo/parent loops the frame.
    # Absent/None/empty allowed. Repair = stamp the trail via
    # review/reactivate, or clear it so the mark is readable.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _ah = fm.get("attempt_history")
        if _ah is not None and _ah != "":
            _ah_ok = isinstance(_ah, list) and all(
                (isinstance(_e, str) and _e.strip()) or
                (isinstance(_e, dict)
                 and all(isinstance(_e.get(_k), str) and _e.get(_k).strip()
                         for _k in ("id", "verdict", "cause"))
                 and _iso_ok(_e.get("at"))
                 and (_e.get("by") is None or isinstance(_e.get("by"), str)))
                for _e in _ah)
            if not _ah_ok:
                raise SystemExit(f"{fm.get('instance_id')}: attempt_history {_ah!r} is not a list of {{id,by,at,verdict,cause}} records — redo/reactivate extend it raw and history injection reads it, so garbage crashes the redo or erases what earlier attempts found; stamp it via review/reactivate or clear it so the trail mark is readable")
        _chg = fm.get("changes")
        if _chg is not None and _chg != "":
            if not isinstance(_chg, list) or not all(
                    isinstance(_e, str) and _e.strip() for _e in _chg):
                raise SystemExit(f"{fm.get('instance_id')}: changes {_chg!r} is not a list of change lines — reactivate appends the change raw and history reads it, so garbage fakes or crashes the never-rerun-unchanged proof; stamp the change lines or clear it so the mark is readable")
        for _rk3 in ("redo_of", "parent_instance", "reviewer_cause"):
            _rv3 = fm.get(_rk3)
            if _rv3 is not None and not isinstance(_rv3, str):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk3} {_rv3!r} is not a string mark — redo/composite checks match it against instance ids raw, so garbage silently unlinks the redo/parent; stamp the instance id (or cause) or clear it so the trail mark is readable")
            if _rk3 != "reviewer_cause" and _rv3 and _rv3 == fm.get("instance_id"):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk3} {_rv3!r} is the instance itself — a self redo/parent loops the frame and composite close never settles; stamp the real predecessor/parent instance id or clear it so the trail mark is readable")
    # GAPS-1436 C098/C110: the type-contract marks copied onto the
    # instance, when present, must be readable at write(). Census
    # 2026-12-19 14:36: 1251 instances, title/group/subgroup/status/
    # owner/film_or_system on 1246, all strings, group pdf/asset/ops,
    # status draft-for-review, owner lane, film_or_system film/system
    # -- clean by convention only. mint_critique C30/C31 checks owner/
    # film_or_system/group/status on open test rounds only (production
    # and closed exempt). Planted write() title 123/blank, group []/
    # banana, subgroup {}, status banana/123, owner nobody/123,
    # film_or_system banana/[] all landed 11/11: allocation reads
    # owner, credit reads film_or_system, graduation shelving reads
    # group/status, so garbage makes the round claimable by nobody or
    # everybody and credits the wrong axis (stream 1 mint, 3 pickup,
    # 6 stars). C098 was IMPLEMENTED, contradicted. Absent/None/empty
    # allowed. Repair = restamp from the type, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _tk in ("title", "subgroup"):
            _tv = fm.get(_tk)
            if _tv is not None and _tv != "" and not (isinstance(_tv, str) and _tv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv!r} is not a readable type-contract mark \u2014 restamp it from the type or clear it so the instance names its job")
        for _tk, _vocab in (("group", ("transcript", "pdf", "json", "asset", "ab", "review", "delivery", "ops", "system")),
                            ("status", ("draft-for-review", "agreed", "retired")),
                            ("owner", ("lane", "main", "adhoc")),
                            ("film_or_system", ("film", "system"))):
            _tv = fm.get(_tk)
            if _tv is not None and _tv != "" and not (isinstance(_tv, str) and _tv.strip().lower() in _vocab):
                raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv!r} is not one of {'|'.join(_vocab)} \u2014 allocation, credit and graduation shelving read it raw, so garbage shelves or credits the round wrong; restamp it from the type or clear it so the mark is readable")
    # GAPS-1536 C124/C110: the routing-contract marks copied onto the
    # instance, when present, must be readable at write(). Census
    # 2026-12-19 15:36: 1255 instances, ready_when/pick_when/
    # do_not_pick_when/output/review_method/reviewer/info_flow/
    # compartment/written_by on 1250, all non-empty strings, info_flow
    # transcript->PDF/review/PDF->assets/ops, compartment segment/
    # unit/none, reviewer non-maker, written_by Ravi/Noema -- clean by
    # convention only; type files carry the wider vocab (info_flow
    # assets->JSON etc, compartment video/scene/beat). Planted write()
    # ready_when 123/blank, pick_when {}, do_not_pick_when [], output
    # 123, review_method {}, reviewer 123, info_flow banana/[],
    # compartment banana/123, written_by nobody/123 all landed 13/13:
    # picker/maker-exclusion read do_not_pick_when, review reads
    # reviewer/review_method, compartment depth reads compartment, so
    # garbage routes, reviews or shelves the round wrong (stream 3
    # pickup, 4 review, 5 xrev). C124 was IMPLEMENTED, contradicted.
    # Absent/None/empty allowed. Repair = restamp from type, or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _rk in ("ready_when", "pick_when", "do_not_pick_when", "output",
                    "review_method", "reviewer"):
            _rv = fm.get(_rk)
            if _rv is not None and _rv != "" and not (isinstance(_rv, str) and _rv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk} {_rv!r} is not a readable routing-contract mark \u2014 restamp it from the type or clear it so the instance names its route")
        for _rk, _vocab in (("info_flow", ("transcript", "transcript->PDF", "transcript->assets", "PDF->assets", "assets->JSON", "assets+PDF->JSON", "assets->assets", "JSON->live", "A/B", "review", "ops")),
                            ("compartment", ("video", "unit", "scene", "beat", "segment", "none")),
                            ("written_by", ("ravi", "noema"))):
            _rv = fm.get(_rk)
            if _rv is not None and _rv != "" and not (isinstance(_rv, str) and (_rv.strip() in _vocab or _rv.strip().lower() in _vocab)):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk} {_rv!r} is not one of {'|'.join(_vocab)} \u2014 routing, review and compartment depth read it raw, so garbage shelves the round wrong; restamp it from the type or clear it so the mark is readable")
    # GAPS-1636 C122/C266/C110: the allocation-contract marks copied
    # onto the instance, when present, must be readable at write().
    # Census 2026-12-19 16:36: 1259 instances DONE878 HELD40
    # SUBMITTED4 IN_REVIEW3, lead_inbox 1095 (inbox_ravi640
    # inbox_noema452 legacy ravi3), ab_role/ab_existing 1032
    # (none/variant-scoped; refuse/replace/record), role 956
    # (builder/reviewer/storyboard-pdf/approved-unit-pdf; types add
    # lead/condenser), writer 925 + reviewer_writer 672 (Ravi/Noema),
    # minted_by 612 (ravi/noema/ravi-mint0242) -- clean by convention
    # only. Planted write() lead_inbox path/banana/123, ab_role
    # banana/[], ab_existing banana/123, role banana/{}, writer
    # nobody/123, reviewer_writer nobody/[], minted_by nobody/123/
    # spaced-token all landed 16/16: lead_inbox is joined into a
    # submit path, minting_side reads minted_by/writer for pass-2
    # ownership, and role/A-B marks state who may pick and how an
    # existing variant is treated, so garbage misroutes the hand-off,
    # fakes the minting side, or shelves the round wrong (stream 1
    # mint, 2 approve, 3 pickup, 4 review). C122/C266 were
    # IMPLEMENTED, contradicted. Absent/None/empty allowed; legacy
    # bare lead names and physical-minter tokens stay readable.
    # Repair = restamp from the type/mint, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _ak, _vocab in (("lead_inbox", ("inbox_ravi", "inbox_noema", "ravi", "noema")),
                            ("ab_role", ("none", "initiator", "variant-scoped", "resolver")),
                            ("ab_existing", ("refuse", "replace", "record")),
                            ("role", ("builder", "reviewer", "lead", "condenser", "storyboard-pdf", "approved-unit-pdf")),
                            ("writer", ("ravi", "noema")),
                            ("reviewer_writer", ("ravi", "noema"))):
            _av = fm.get(_ak)
            if _av is not None and _av != "" and not (isinstance(_av, str) and _av.strip().lower() in _vocab):
                raise SystemExit(f"{fm.get('instance_id')}: {_ak} {_av!r} is not one of {'|'.join(_vocab)} \u2014 allocation, A/B handling and minting-side ownership read it raw, so garbage misroutes or miscredits the round; restamp it from the type or clear it so the mark is readable")
        _mb = fm.get("minted_by")
        if _mb is not None and _mb != "" and not (isinstance(_mb, str) and re.fullmatch(r"(ravi|noema)(-[a-z0-9][a-z0-9_-]*)?", _mb.strip().lower())):
            raise SystemExit(f"{fm.get('instance_id')}: minted_by {_mb!r} is not a readable physical-minter mark \u2014 pass-2 ownership reads it raw, so garbage fakes the minting side; restamp it at mint or clear it so the mark is readable")
    # GAPS-1736 C143/C120/C002/C110: the schema/input-pin marks
    # copied onto the instance, when present, must be readable at
    # write(). Census 2026-12-19 17:36: 1265 instances DONE887
    # HELD40 SUBMITTED2 IN_REVIEW1 CLAIMABLE1, version 1260 (all
    # positive int), git_schema 1260 (all {}), input_sha 819 (all
    # 40-hex sha1), transcript 414 / hadi_exception 744 /
    # input_space 522 / reviewed_by 594 (all strings) -- clean by
    # convention only. Planted write() version banana/0/True/1.5,
    # git_schema banana/[]/123, input_sha banana/123/abc123,
    # transcript/hadi_exception/input_space/reviewed_by non-string
    # all landed 18/18: mint_critique int(version) and same-input
    # input_sha compare, commit_check git_schema merge, and the
    # backlog-freeze hadi_exception bypass read them raw, so
    # garbage crashes critique, fakes a same/varied input, drops
    # the commit schema, or fakes a Hadi exception (stream 1
    # mint, 2 approve, 6 stars, 7 landing). C002 was IMPLEMENTED,
    # contradicted. Absent/None/empty allowed.
    # Repair = restamp from the type/mint, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _ver2 = fm.get("version")
        if _ver2 is not None and _ver2 != "" and not (isinstance(_ver2, int) and not isinstance(_ver2, bool) and _ver2 >= 1):
            raise SystemExit(f"{fm.get('instance_id')}: version {_ver2!r} is not a positive integer \u2014 critique and graduation read it raw, so garbage crashes or fakes the type version; restamp it from the type or clear it so the mark is readable")
        _gs = fm.get("git_schema")
        if _gs is not None and _gs != "" and not isinstance(_gs, dict):
            raise SystemExit(f"{fm.get('instance_id')}: git_schema {_gs!r} is not a mapping \u2014 commit_check merges it raw, so garbage drops the commit schema; restamp it from the type or clear it so the mark is readable")
        _ish = fm.get("input_sha")
        if _ish is not None and _ish != "" and not (isinstance(_ish, str) and re.fullmatch(r"[0-9a-f]{40}", _ish.strip())):
            raise SystemExit(f"{fm.get('instance_id')}: input_sha {_ish!r} is not a 40-hex input pin \u2014 same-input/vary checks compare it raw, so garbage fakes a varied or identical input; restamp it at mint or clear it so the mark is readable")
        for _sk2 in ("transcript", "hadi_exception", "input_space", "reviewed_by"):
            _sv = fm.get(_sk2)
            if _sv is not None and _sv != "" and not (isinstance(_sv, str) and _sv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_sk2} {_sv!r} is not a readable string mark \u2014 mint/critique read it raw, so garbage fakes the input, exception or reviewer it names; restamp it at mint or clear it so the mark is readable")
    # GAPS-1836 C163/C120/C110: the sha-pin marks copied onto the
    # instance, when present, must be readable at write(). Census
    # 2026-12-19 18:36: 1271 instances DONE895 HELD40 IN_REVIEW2,
    # 20 *_sha/*_sha256 fill fields (transcript_sha 396,
    # standards_sha 159, pdf_sha256 141, video_json_sha 128,
    # segments_sha 119, composition_ref_sha 103, panel_map_sha 85,
    # assemble_record_sha 85, pdf_sha 75, score_source_sha256 55,
    # registry_sha 42, +9 smaller) = 1677 marks, every one lower
    # hex of length 16/40/64 (*_sha256 always 64); skill_sha 831 +
    # style_sha 263 (64-hex) were string-checked only -- clean by
    # convention only. Planted write() transcript_sha
    # banana/123/abc123, standards_sha [], pdf_sha256 xyz/40-hex,
    # segments_sha {}, registry_sha not-hex, skill_sha/style_sha
    # banana, source_sha 123, video_json_sha g*40,
    # composition_ref_sha a*17 all landed 13/13: mint pin-form
    # gates and mint_critique audit only some fields on open test
    # rounds, while seal/review/asset checks compare the pins raw,
    # so garbage fakes the pinned transcript/standards/PDF/skill
    # or voids the comparison (stream 1 mint, 2 approve, 4
    # review, 6 stars). C163 was IMPLEMENTED, contradicted.
    # Absent/None/empty allowed. Repair = restamp from the mint
    # fill, or clear the mark.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _pk, _pv in fm.items():
            if not isinstance(_pk, str) or _pv is None or _pv == "":
                continue
            if _pk.endswith("_sha256"):
                _ok_pin = isinstance(_pv, str) and re.fullmatch(r"[0-9a-f]{64}", _pv.strip())
                _want = "a 64-hex sha256 pin"
            elif _pk.endswith("_sha"):
                _ok_pin = isinstance(_pv, str) and re.fullmatch(r"[0-9a-f]{16}|[0-9a-f]{40}|[0-9a-f]{64}", _pv.strip())
                _want = "a 16/40/64-hex sha pin"
            else:
                continue
            if not _ok_pin:
                raise SystemExit(f"{fm.get('instance_id')}: {_pk} {_pv!r} is not {_want} \u2014 seal/review compare it raw, so garbage fakes or voids the pinned input; restamp it at mint or clear it so the mark is readable")
    # GAPS-1936 C314/C110: dimension/count marks readable at write().
    # Census 2026-12-19 19:36: 1291 instances DONE897 HELD47
    # CLAIMABLE1 CLAIMED3; width/height/std_min on 214 (1920/1080/12),
    # expected_pages 196 (4-37), segment_index 147 (1-8), every value
    # a positive integer -- clean by convention only. Planted write()
    # width "1920"/0/[], height -1080/True, std_min "12"/0,
    # expected_pages "4"/1.5/-1, segment_index "2"/0 all landed 12/12:
    # panel/PDF checks compare the fill raw, so a string/zero/negative
    # dimension fakes or voids the size/page/segment proof (stream 3
    # pickup, 4 review). C314 already PARTIAL. Absent/None/empty
    # allowed. Repair = restamp from the mint fill, or clear it.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _dk in ("width", "height", "std_min", "expected_pages", "segment_index"):
            _dv = fm.get(_dk)
            if _dv is not None and _dv != "" and not (isinstance(_dv, int) and not isinstance(_dv, bool) and _dv > 0):
                raise SystemExit(f"{fm.get('instance_id')}: {_dk} {_dv!r} is not a positive integer \u2014 panel/PDF checks compare it raw, so garbage fakes or voids the dimension/page/segment proof; restamp it at mint or clear it so the mark is readable")
    # GAPS-2036 C064/C110: file-path marks readable at write().
    # Census 2026-12-19 20:36: 1281 instances; draft_file 372,
    # unit_dir 345, standards_file 314, pdf_file/record_file 235,
    # context_pack 226, image/provenance/prompt/brief_file 215 each,
    # +30 smaller path fields = ~4800 marks, every one a string
    # (image/provenance_files string-or-list) -- clean by convention
    # only. Planted write() draft_file 123/[], unit_dir {},
    # standards_file True, pdf_file 1.5, context_pack 42,
    # image_file [..], segments_file 0, checklist_file {},
    # panel_map_file 7, unit_pdf False, image_files 123/[123],
    # provenance_files {}, pages_files "x" all landed 15/15: checks
    # open the fill raw, so a non-string path crashes or voids the
    # input/output proof (stream 3 pickup, 4 review). C064 already
    # PARTIAL. Absent/None/empty allowed. Repair = restamp or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _fk in ("draft_file", "unit_dir", "standards_file", "pdf_file",
                    "record_file", "context_pack", "image_file",
                    "provenance_file", "prompt_file", "brief_file",
                    "segments_file", "checklist_file", "render_file",
                    "panel_map_file", "unit_pdf", "asset_registry",
                    "registry_file", "prev_unit_dir", "pdf_score_file",
                    "source_pdf", "new_pdf", "before_file", "pack_pdf",
                    "final_pdf", "status_file", "tldr_file",
                    "response_file", "report_file", "brief_dir",
                    "render_prefix", "panel_list", "overlay_spec_file",
                    "overlay_record_file", "legibility_checklist",
                    "legibility_note", "unit_transcript", "asset_plan",
                    "pdf_path", "asset_path", "evidence_path",
                    "build_entry", "verdict_ref", "source_consolidation",
                    "new_consolidation", "pages_file", "panel_map",
                    "assemble_record", "composition_ref",
                    "overlay_mask_file", "plate_file", "video_json"):
            _fv = fm.get(_fk)
            if _fv is not None and _fv != "" and not (isinstance(_fv, str) and _fv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_fk} {_fv!r} is not a path string \u2014 checks open the fill raw, so garbage crashes or voids the input/output proof; restamp it at mint or clear it so the path mark is readable")
        for _fk in ("image_files", "provenance_files"):
            _fv = fm.get(_fk)
            if _fv is not None and _fv != "" and not ((isinstance(_fv, str) and _fv.strip()) or (isinstance(_fv, list) and all(isinstance(_x, str) and _x.strip() for _x in _fv))):
                raise SystemExit(f"{fm.get('instance_id')}: {_fk} {_fv!r} is not a path list \u2014 checks open each fill raw, so garbage crashes or voids the input proof; restamp it at mint or clear it so the path mark is readable")
        _fv = fm.get("pages_files")
        if _fv is not None and _fv != "" and not (isinstance(_fv, list) and all(isinstance(_x, str) and _x.strip() for _x in _fv)):
            raise SystemExit(f"{fm.get('instance_id')}: pages_files {_fv!r} is not a path list \u2014 checks open each fill raw, so garbage crashes or voids the input proof; restamp it at mint or clear it so the path mark is readable")
    # GAPS-2136 C314/C110: threshold/count marks readable at write().
    # Census 2026-12-19 21:36: 1318 instances DONE901 HELD20
    # IN_REVIEW2; min_caption_px 139 (9/36), comp/halo/seam/inset
    # 116 each (0.5/0.15/0.45/0.75), panels_per_page 134,
    # max_balloons 68 (1 digit-string), unit_num digit-string 37, max_panels 68, panel_count
    # 61, pdf_pages 45, image_min_w/h/std 89, image_min_px 37
    # [1920,1080], allowed_pages 27 "all", panel_lettering_max_rows
    # 26 (0), unit_num 111 -- clean by convention only. Planted
    # write() garbage in each landed 19/19: cal_verdict compares
    # comp/halo/seam/inset raw, lettering/panel checks compare
    # min_caption_px/max_balloons/max_panels raw, so a string
    # crashes or a 0/negative/over-1 threshold fakes the proof
    # (stream 3 pickup, 4 review). C314 already PARTIAL.
    # Absent/None/empty allowed; max_balloons digit-string legacy
    # stays readable. Repair = restamp at mint or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _tk in ("min_caption_px", "panels_per_page", "max_panels",
                    "panel_count", "pdf_pages", "image_min_w",
                    "image_min_h", "image_min_std"):
            _tv = fm.get(_tk)
            if _tv is not None and _tv != "" and not (isinstance(_tv, int) and not isinstance(_tv, bool) and _tv > 0):
                raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv!r} is not a positive integer \u2014 panel/PDF checks compare it raw, so garbage fakes or voids the threshold/count proof; restamp it at mint or clear it so the mark is readable")
        for _tk in ("max_balloons", "unit_num"):
            _tv = fm.get(_tk)
            if _tv is not None and _tv != "" and not ((isinstance(_tv, int) and not isinstance(_tv, bool) and _tv > 0) or (isinstance(_tv, str) and _tv.strip().isdigit() and int(_tv) > 0)):
                raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv!r} is not a positive integer \u2014 checks compare it raw, so garbage fakes or voids the threshold proof; restamp it at mint or clear it so the mark is readable")
        _tv = fm.get("panel_lettering_max_rows")
        if _tv is not None and _tv != "" and not (isinstance(_tv, int) and not isinstance(_tv, bool) and _tv >= 0):
            raise SystemExit(f"{fm.get('instance_id')}: panel_lettering_max_rows {_tv!r} is not a non-negative integer \u2014 lettering checks compare it raw, so garbage fakes or voids the row proof; restamp it at mint or clear it so the mark is readable")
        for _tk in ("comp_min", "halo_max", "seam_max", "inset_max"):
            _tv = fm.get(_tk)
            if _tv is not None and _tv != "" and not (isinstance(_tv, (int, float)) and not isinstance(_tv, bool) and 0 <= _tv <= 1):
                raise SystemExit(f"{fm.get('instance_id')}: {_tk} {_tv!r} is not a fraction in [0,1] \u2014 cal_verdict compares it raw, so garbage fakes or voids the calibration proof; restamp it at mint or clear it so the mark is readable")
        _tv = fm.get("image_min_px")
        if _tv is not None and _tv != "" and not (isinstance(_tv, list) and len(_tv) == 2 and all(isinstance(_x, int) and not isinstance(_x, bool) and _x > 0 for _x in _tv)):
            raise SystemExit(f"{fm.get('instance_id')}: image_min_px {_tv!r} is not [width,height] positive integers \u2014 image checks compare it raw, so garbage fakes or voids the size proof; restamp it at mint or clear it so the mark is readable")
        _tv = fm.get("allowed_pages")
        if _tv is not None and _tv != "" and not (_tv == "all" or (isinstance(_tv, list) and all(isinstance(_x, int) and not isinstance(_x, bool) and _x > 0 for _x in _tv))):
            raise SystemExit(f"{fm.get('instance_id')}: allowed_pages {_tv!r} is not 'all' or a list of positive page numbers \u2014 page checks read it raw, so garbage fakes or voids the page proof; restamp it at mint or clear it so the mark is readable")
    # GAPS-2236b C314/C110: id-list / reference marks readable at
    # write(). Census 2026-12-19 22:36: 1330 instances;
    # standards_ids 175 string, prev_segment 158, rule_ids/
    # fix_type_ids/banned_fonts 147/147/139 string lists,
    # drafted_by 116, style_category 116 dict, prompt_strike 78,
    # silent_panel_ids 64, segment_ids 61, legibility_instance 57,
    # reassign_check_evidence 48, medium 43, neighbours 36,
    # conditional_targets 17 dict list, stamp_instance 16,
    # reverted_reviews 4 dict list -- clean by convention only,
    # none named in this file. Planted write() garbage in each
    # landed 21/21: legibility/cal checks iterate rule_ids/
    # banned_fonts/silent_panel_ids raw and compare standards_ids,
    # so a string iterates per-character and garbage entries fake
    # or void the proof (stream 3 pickup, 4 review). C314 already
    # PARTIAL. Absent/None/empty allowed. Repair = restamp at
    # mint or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _ik in ("rule_ids", "fix_type_ids", "banned_fonts",
                    "silent_panel_ids", "segment_ids", "prompt_strike",
                    "reassign_check_evidence"):
            _iv = fm.get(_ik)
            if _iv is not None and _iv != "" and not (isinstance(_iv, list) and all(isinstance(_x, str) and _x.strip() for _x in _iv)):
                raise SystemExit(f"{fm.get('instance_id')}: {_ik} {_iv!r} is not a list of non-empty id strings \u2014 checks iterate it raw, so a string iterates per-character and garbage fakes or voids the proof; restamp it at mint or clear it so the mark is readable")
        for _ik in ("standards_ids", "drafted_by", "medium",
                    "neighbours", "legibility_instance",
                    "stamp_instance", "prev_segment"):
            _iv = fm.get(_ik)
            if _iv is not None and _iv != "" and not (isinstance(_iv, str) and _iv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_ik} {_iv!r} is not a reference string \u2014 checks compare it raw, so garbage fakes or voids the reference proof; restamp it at mint or clear it so the mark is readable")
        _iv = fm.get("style_category")
        if _iv is not None and _iv != "" and not (isinstance(_iv, dict) and all(isinstance(_k, str) and _k.strip() and isinstance(_x, str) and _x.strip() for _k, _x in _iv.items())):
            raise SystemExit(f"{fm.get('instance_id')}: style_category {_iv!r} is not a unit->category string map \u2014 style checks read it raw, so garbage fakes or voids the style proof; restamp it at mint or clear it so the mark is readable")
        _iv = fm.get("conditional_targets")
        if _iv is not None and _iv != "" and not (isinstance(_iv, list) and all(isinstance(_x, dict) and all(isinstance(_x.get(_f), str) and _x.get(_f).strip() for _f in ("path", "evidence_file", "present_if_regex") if _f in _x) and "path" in _x for _x in _iv)):
            raise SystemExit(f"{fm.get('instance_id')}: conditional_targets {_iv!r} is not a list of {{path,evidence_file,present_if_regex}} records \u2014 final checks open each raw, so garbage fakes or voids the target proof; restamp it at mint or clear it so the mark is readable")
        _iv = fm.get("reverted_reviews")
        if _iv is not None and _iv != "" and not (isinstance(_iv, list) and all(isinstance(_x, dict) and all(isinstance(_x.get(_f), str) and _x.get(_f).strip() for _f in ("by", "verdict", "evidence", "at") if _f in _x) and "by" in _x for _x in _iv)):
            raise SystemExit(f"{fm.get('instance_id')}: reverted_reviews {_iv!r} is not a list of verdict-stamp records \u2014 review history reads it raw, so garbage fakes or voids the revert proof; restamp it or clear it so the mark is readable")
    # GAPS-2336b C110/C114: remaining reference marks readable at
    # write(). Census 2026-12-19 23:36: 1340 instances DONE911
    # HELD18 CLAIMABLE4 CLAIMED1 SUBMITTED1; calibration 40 (all
    # C173), pack_file_name 29, item_id 27, prev_arg 16, lesson
    # 12, hadi_ref 9, seal_review 7 (all pending), spec_file 4,
    # pointer 4, reverted_history 1 string list,
    # superseded_for_production 1 -- every one a string (list for
    # reverted_history), clean by convention only, none named in
    # this file; the *_sha family beside them is already gated
    # (GAPS-1836). Planted write() garbage in each landed 12/12:
    # calibration/lesson/seal_review/hadi_ref checks compare the
    # fill raw, so garbage fakes the calibration anchor, the
    # lesson exit, the seal-review state or the Hadi ruling it
    # names (stream 3 pickup, 4 review, 5 xrev). C110/C114
    # already PARTIAL. Absent/None/empty allowed. Repair =
    # restamp at mint/seal/review or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        for _rk in ("calibration", "pack_file_name", "item_id",
                    "prev_arg", "lesson", "hadi_ref", "seal_review",
                    "spec_file", "pointer",
                    "superseded_for_production"):
            _rv = fm.get(_rk)
            if _rv is not None and _rv != "" and not (isinstance(_rv, str) and _rv.strip()):
                raise SystemExit(f"{fm.get('instance_id')}: {_rk} {_rv!r} is not a reference string \u2014 checks compare it raw, so garbage fakes or voids the reference proof; restamp it at mint/seal/review or clear it so the mark is readable")
        _rv = fm.get("reverted_history")
        if _rv is not None and _rv != "" and not (isinstance(_rv, list) and all(isinstance(_x, str) and _x.strip() for _x in _rv)):
            raise SystemExit(f"{fm.get('instance_id')}: reverted_history {_rv!r} is not a list of history strings \u2014 history reads it raw, so garbage fakes or voids the revert proof; restamp it or clear it so the mark is readable")
    # GAPS-0036 C278/C407/C110: the independence/adjudication marks
    # (side_review.independent + maker_lane, adjudication record)
    # must be readable at write(). Census 2026-12-20 00:36: 1350
    # instances DONE915 HELD18 IN_REVIEW4 SUBMITTED3 CLAIMABLE3;
    # side_review independent 4 (all bool false, A-1591 maker-lane
    # label) + maker_lane 4 strings, adjudication 3 records
    # {prior_review,by,verdict,evidence,at[,prior_reviewed_at,
    # prior_ineligible,check_lines,landed_citations,
    # reviewed_by_fallback]} -- clean by convention only, none of
    # independent/maker_lane/adjudication named in this file's
    # write() gates (GAPS-0836 checks by/evidence/at only).
    # Planted write() independent="false"/0/"yes", maker_lane
    # 123/[], adjudication "yes"/{by:123}/verdict maybe/at soon/
    # check_lines string/landed_citations [123]/prior_review
    # string/prior_ineligible 5/evidence {} all landed 14/14:
    # batch_gate reads independent `is not False`, so the string
    # "false" never labels a maker-lane stamp non-independent and
    # it poses as independent review (streams 4/5, star proof 6);
    # a garbage adjudication fakes the overturn that flipped a
    # DONE/REJECTED verdict. Absent/None adjudication and absent
    # optional fields allowed; maker_lane "" allowed (writer
    # stamps "" when no maker token). Repair = restamp via
    # side_review/review adjudication or clear.
    if isinstance(fm, dict) and "lifecycle" in fm:
        _srv2 = fm.get("side_review")
        if isinstance(_srv2, dict):
            _ind = _srv2.get("independent")
            if _ind is not None and not isinstance(_ind, bool):
                raise SystemExit(f"{fm.get('instance_id')}: side_review.independent {_ind!r} is not a boolean \u2014 batch_gate reads it `is not False`, so a string/number never labels a maker-lane stamp non-independent and it poses as independent review; restamp via side_review so the independence mark is readable")
            _ml = _srv2.get("maker_lane")
            if _ml is not None and not isinstance(_ml, str):
                raise SystemExit(f"{fm.get('instance_id')}: side_review.maker_lane {_ml!r} is not a lane string \u2014 maker-exclusion reads it raw, so garbage voids the non-independent label; restamp via side_review so the maker mark is readable")
        _adj = fm.get("adjudication")
        if _adj is not None and (not isinstance(_adj, dict)
                or not isinstance(_adj.get("by"), str) or not _adj.get("by").strip()
                or str(_adj.get("verdict")).strip().lower() not in ("yes", "no")
                or not isinstance(_adj.get("evidence"), str) or not _adj.get("evidence").strip()
                or not _iso_ok(_adj.get("at"))
                or (_adj.get("prior_review") is not None and not isinstance(_adj.get("prior_review"), dict))
                or (_adj.get("prior_reviewed_at") is not None and not _iso_ok(_adj.get("prior_reviewed_at")))
                or (_adj.get("prior_ineligible") is not None and (not isinstance(_adj.get("prior_ineligible"), str) or not _adj.get("prior_ineligible").strip()))
                or (_adj.get("reviewed_by_fallback") is not None and not isinstance(_adj.get("reviewed_by_fallback"), str))
                or any(_adj.get(_lk) is not None and (not isinstance(_adj.get(_lk), list) or any(not isinstance(_x, str) or not _x.strip() for _x in _adj.get(_lk))) for _lk in ("check_lines", "landed_citations"))):
            raise SystemExit(f"{fm.get('instance_id')}: adjudication {_adj!r} is not a {{prior_review,by,verdict,evidence,at}} record \u2014 a garbage adjudication fakes the overturn that flipped a verdict; stamp via review adjudication so the overturn mark is readable")
    # GAPS-0036 C110: unknown lifecycle never lands through the engine.
    # Census 2026-12-18 00:36: 1021 instances, 1 PUSH80-BUILT
    # (PDF-ASSEMBLE-U11-ravi-PUSH80, hand-written) -- no OK_NEXT exit, so
    # move() refuses every transition, picker/review/deps never count it,
    # and all_inst yielded it silently: a built job invisible to every
    # stream. write() is the one engine door every instance passes;
    # refuse a lifecycle outside OK_NEXT so the mark must be a real
    # state (repair = set a valid lifecycle, then write succeeds).
    if isinstance(fm, dict) and "lifecycle" in fm and fm.get("lifecycle") not in OK_NEXT:
        raise SystemExit(f"{fm.get('instance_id')}: lifecycle {fm.get('lifecycle')!r} is not a known state {sorted(OK_NEXT)} — use a real lifecycle via mint/state/review so picker, review and deps can see this instance")
    # GAPS-0236 C110/C407: a verdict stamp must agree with the lifecycle
    # it sits on. Census 2026-12-18 02:36: 1043 instances, DONE review
    # yes 704 / true 1 / none 7, REJECTED review no 26/26, side_review
    # yes only -- agreement by convention only. Planted same-state
    # write() of DONE+review-no, DONE+side_review-no, DONE+verdict-maybe,
    # REJECTED+review-yes and IN_REVIEW+side_review-no all landed: the
    # instance then reads closed/waiting-cross-review while its own
    # stamp says the opposite, and star/deps read the lifecycle.
    # Engine writers never produce these (review() stamps then moves
    # DONE/REJECTED to match; side_review stamp() routes no to
    # review() and writes only yes into IN_REVIEW; REJECTED+side yes
    # is a real cross-review no and stays allowed; a stamp kept after
    # INVALIDATED stays allowed). Legacy verdict true counts as yes.
    if isinstance(fm, dict):
        for _key in ("review", "side_review"):
            _stamp = fm.get(_key)
            if not isinstance(_stamp, dict) or "verdict" not in _stamp:
                continue
            _v = str(_stamp.get("verdict")).strip().lower()
            if _v not in ("yes", "no", "true", "false"):
                raise SystemExit(f"{fm.get('instance_id')}: {_key} verdict {_stamp.get('verdict')!r} is not yes|no — a garbage verdict is not a stamp; use review/side_review stamp so the mark is readable")
            _lc = fm.get("lifecycle")
            if (_key == "review" and ((_lc == "DONE" and _v in ("no", "false")) or (_lc == "REJECTED" and _v in ("yes", "true")))) \
                    or (_key == "side_review" and _lc in ("DONE", "IN_REVIEW") and _v in ("no", "false")):
                raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_lc} contradicts {_key} verdict {_v} — the stamp and the state must agree; use review --verdict {'no' if _lc == 'DONE' else 'yes'} (or side_review stamp) so verdict, redo and lifecycle land together")
    # GAPS-0336 C110/C407: a verdict state must CARRY its complete
    # stamp, not merely agree with one if present (GAPS-0236).
    # Census 2026-12-18 03:36: 1054 instances, DONE 720 (review yes
    # 712 + true 1 + adopted-no-stamp 5 + test side-yes-only 2),
    # REJECTED 26/26 review no, IN_REVIEW 1/1 side_review yes; all
    # 903 review/side_review stamps complete {by,verdict,evidence}.
    # at joined the required set per n-3136 (census 2026-12-19:
    # all 869 review + 290 side_review stamps carry at; review-wait
    # ordering reads it, so a stamp without it is incomplete).
    # Planted write() of DONE/REJECTED/IN_REVIEW with no stamp, and
    # DONE with review{verdict:yes} but no by/evidence, all landed:
    # a closed/waiting job with no hand-off mark (Hadi 2026-12-16
    # 19:51), star/deps read the lifecycle. Engine writers stamp
    # complete before moving (review(), side_review stamp()); the
    # 5 run_kind=adopted DONE (Hadi-approved U1-U5) stay exempt.
    # The 2 test DONE with side-yes only refuse same-state writes
    # until a cross-review stamp lands or they leave DONE.
    if isinstance(fm, dict):
        for _key in ("review", "side_review"):
            if _key in fm and fm.get(_key) is not None:
                _s = fm.get(_key)
                if not isinstance(_s, dict) or not str(_s.get("by") or "").strip() \
                        or not str(_s.get("evidence") or "").strip() or "verdict" not in _s \
                        or _s.get("at") is None or not str(_s.get("at")).strip():
                    raise SystemExit(f"{fm.get('instance_id')}: {_key} stamp is incomplete — a stamp is {{by,verdict,evidence,at}}; use review/side_review stamp so who judged, on what evidence and when lands on the instance")
        _lc = fm.get("lifecycle")
        _need = {"DONE": ("review", ("yes", "true")), "REJECTED": ("review", ("no", "false")),
                 "IN_REVIEW": ("side_review", ("yes", "true"))}.get(_lc)
        if _need and not (_lc == "DONE" and fm.get("run_kind") == "adopted"):
            _s = fm.get(_need[0])
            if not isinstance(_s, dict) or str(_s.get("verdict")).strip().lower() not in _need[1]:
                raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_lc} with no {_need[0]} verdict {_need[1][0]} stamp — the hand-off mark must land with the state; use {'side_review stamp' if _lc == 'IN_REVIEW' else 'review --verdict ' + _need[1][0]} so by/evidence land on the instance")
    # GAPS-0436 C179/C116/C110: a waiting/claimed/ready state must
    # carry its mark at write(), not only via move(). Census
    # 2026-12-18 04:36: 1064 instances, HELD 64/64 held_on named,
    # CLAIMED 3/3 claimed_by named, CLAIMABLE 0 -- clean by
    # convention only. Planted write() of HELD/BLOCKED/ESCALATED
    # with no held_on, CLAIMED/RUNNING with no claimed_by, and
    # CLAIMABLE with stale claimed_by/held_on all landed: a held
    # job naming nothing is silently unreleasable, a claimed job
    # naming nobody has no owner/kill-scan target, and a ready job
    # with a stale mark is unpickable (pickable_state) with no
    # mark saying why. Engine writers stamp first (move() held_on
    # GAPS-2136, claim() claimed_by, move() CLAIMABLE clears both
    # GAPS-2336/line441); repair = set/clear the mark, then write.
    if isinstance(fm, dict):
        _lc = fm.get("lifecycle")
        if _lc in ("HELD", "BLOCKED", "ESCALATED", "FROZEN") and not str(fm.get("held_on") or "").strip():
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_lc} with no held_on — a waiting job must name the exact input/owner it waits on; use state --note/held_on so readiness can release it")
        if _lc in ("CLAIMED", "RUNNING") and not str(fm.get("claimed_by") or "").strip():
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_lc} with no claimed_by — a claimed job must name its owner; use claim so the claim lock and kill scan can see who holds it")
        if _lc == "CLAIMABLE" and (str(fm.get("claimed_by") or "").strip() or str(fm.get("claimed_at") or "").strip() or str(fm.get("kill_at") or "").strip() or str(fm.get("held_on") or "").strip()):
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle CLAIMABLE with stale claimed_by/claimed_at/kill_at/held_on mark — a ready job carrying a wait/claim mark is silently unpickable; release through readiness/reactivate so the marks clear with the state")
    # GAPS-0536 C114/C110: a SUBMITTED state must carry its seal mark
    # at write(), not only via seal(). Census 2026-12-18 05:36: 1073
    # instances, SUBMITTED 2/2 claimed_by+done_at+seal_output -- clean
    # by convention only. Planted write() of SUBMITTED with none, with
    # claimed_by only, and with claimed_by+done_at but no seal_output
    # all landed: review (stream 4) then judges a job naming no maker,
    # no seal time and no output -- the hand-off left no mark (Hadi
    # 2026-12-16 19:51). seal() stamps done_at+seal_output and keeps
    # claimed_by before write(); unkill KILLED->SUBMITTED keeps the
    # prior seal stamps it gated on. Repair = seal, or stamp all three.
    if isinstance(fm, dict) and fm.get("lifecycle") == "SUBMITTED":
        _missing = [k for k in ("claimed_by", "done_at", "seal_output")
                    if not str(fm.get(k) or "").strip()]
        if _missing:
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle SUBMITTED with no {'/'.join(_missing)} seal mark — a submitted job must name its maker, seal time and output; use seal so the hand-off to review leaves its mark on the instance")
    # REG13 (n-3007/n-3010): IN_REVIEW landed with maker_run '' (ravi copy,
    # claimed_by overwritten Context-1809, maker Execute-1816) — the
    # maker-as-reviewer check keys on maker_run, so an empty maker makes
    # non-maker proof void. seal() now stamps maker_run=claimed_by; refuse
    # IN_REVIEW without it at write(), the one engine door. Repair for a
    # legacy SUBMITTED: stamp maker_run from the seal/claim record, then
    # side_review stamp. REJECTED/DONE writes stay open (reject is safe).
    if isinstance(fm, dict) and fm.get("lifecycle") == "IN_REVIEW" and not str(fm.get("maker_run") or "").strip():
        raise SystemExit(f"{fm.get('instance_id')}: lifecycle IN_REVIEW with empty maker_run — cross-review cannot prove non-maker; stamp maker_run from the seal/claim record (seal stamps it) before side_review")
    # GAPS-0636 C110: a dead-end state must carry its reason mark at
    # write(), not only via move(). Census 2026-12-18 06:36: 1077
    # instances, INVALIDATED 202/202 + CANCELLED 24/24 history-reasoned,
    # KILLED 17/18 (PDF-LEGIBILITY-U12-noema-R16 no move line at all)
    # -- clean by convention only. Planted write() of INVALIDATED/
    # CANCELLED/KILLED/FAILED with no history all landed: a closed job
    # naming no why, dependents/audit read only the lifecycle. move()
    # appends "<iso> OLD->NEW <note>" and refuses reasonless dead ends
    # (GAPS-0736/1736/1836/1936); require that mark on the instance.
    # The 1 mark-less KILLED refuses same-state writes until its reason
    # lands. Repair = append the reasoned move line, then write.
    if isinstance(fm, dict) and fm.get("lifecycle") in ("INVALIDATED", "CANCELLED", "KILLED", "FAILED"):
        _lc = fm["lifecycle"]
        _hist = fm.get("history") if isinstance(fm.get("history"), list) else []
        if not any(re.search(rf"->{_lc}\s+\S", str(h)) for h in _hist):
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_lc} with no reason mark — a dead-end job must name why it closed; use invalidate/cancel/kill-scan --reason TEXT so the reason lands in history on the instance")
    # GAPS-0736 C110: a terminal state (SEALED/LANDED/CONDENSED) never
    # lands through write() — no evidence-stamping engine exists for
    # it (move() via_terminal is reserved, GAPS-1536 row 27). Census
    # 2026-12-18 07:36: 1085 instances, 0 SEALED/LANDED/CONDENSED ever,
    # yet LANDED/CONDENSED count as DONE in deps/composite/coverage.
    # Planted write() of all three with a forged history line landed:
    # a failed job reads done, a landed commit is faked, with no mark
    # naming the evidence (Hadi 2026-12-16 19:51). When a terminal
    # engine is built it stamps its evidence and this gate narrows to
    # require that stamp; until then the state itself is refused.
    if isinstance(fm, dict) and fm.get("lifecycle") in ("SEALED", "LANDED", "CONDENSED"):
        raise SystemExit(f"{fm.get('instance_id')}: lifecycle {fm['lifecycle']} has no evidence-stamping engine — a terminal mark must name its landed commit/condense evidence; keep the instance DONE/REJECTED until that engine exists")
    # GAPS-0836 C110: PLANNED/PENDING must carry the mint mark at
    # write(). Census 2026-12-18 08:36: 1094 instances, PLANNED 0,
    # PENDING 5/5 history PLANNED->PENDING minted + claimed_by/held_on
    # clear -- clean by convention only. PLANNED is a pre-mint in-memory
    # state (mint/redo set it, then move() to PENDING/HELD before any
    # write); planted write() of PLANNED landed an instance no picker,
    # readiness or review stream ever moves (stream 1/3). Planted
    # PENDING with no history, and PENDING with stale claimed_by/
    # held_on, also landed: a fake mint / silently unreleasable job.
    # Engine writers stamp first (mint/redo/release move via_pending
    # appends ->PENDING minted|redo|released and clears held_on;
    # redo pops claimed_by). Repair = mint through the engine, or
    # stamp the ->PENDING history line and clear stale marks.
    if isinstance(fm, dict) and fm.get("lifecycle") == "PLANNED":
        raise SystemExit(f"{fm.get('instance_id')}: lifecycle PLANNED is pre-mint only — a planned job on disk is invisible to picker/readiness; use mint so the PLANNED->PENDING minted mark lands on the instance")
    if isinstance(fm, dict) and fm.get("lifecycle") == "PENDING":
        _hist = fm.get("history") if isinstance(fm.get("history"), list) else []
        if not any(re.search(r"->PENDING\s+\S", str(h)) for h in _hist) \
                or str(fm.get("claimed_by") or "").strip() \
                or str(fm.get("claimed_at") or "").strip() \
                or str(fm.get("kill_at") or "").strip() \
                or str(fm.get("held_on") or "").strip():
            raise SystemExit(f"{fm.get('instance_id')}: lifecycle PENDING with no mint mark or stale claimed_by/claimed_at/kill_at/held_on — a pending job must carry its ->PENDING minted/redo/released history with claim/wait marks clear; use mint/readiness so the hand-off mark lands on the instance")
    # GAPS-0136 C110: a lifecycle CHANGE on an existing instance must
    # carry its move() history mark. Every move() gate (verdict, claim,
    # seal, readiness, kill, cascade, terminal) is bypassed by hand-
    # setting fm["lifecycle"] and calling write() directly -- census
    # 2026-12-18 01:36: 1027 instances, all gated states present by
    # convention only. move() appends "<iso> OLD->NEW note" to history;
    # require the appended history (beyond what is on disk) to start
    # with OLD-> and end at ->NEW (seal chains CLAIMED->RUNNING->
    # SUBMITTED in one write). New files (mint/redo), same-state
    # writes, and repair from an unknown/absent lifecycle stay allowed.
    if isinstance(fm, dict) and os.path.exists(path):
        try: _old_fm, _ = read(path)
        except BaseException: _old_fm = {}
        _old, _new = _old_fm.get("lifecycle"), fm.get("lifecycle")
        # TLDR-0652y (n-3114 REG26): a CLAIMED stamp may only land on a
        # CLAIMABLE copy. claim() already refuses lifecycle != CLAIMABLE
        # on the copy it reads, but a hand/forged-history write() flipped
        # PENDING->CLAIMED (claimed_at predating the mint stamp, pass1
        # only, no pass2 queue ever owned it) -- the history-mark check
        # below accepted the forged line. Refuse the transition itself
        # at write time; same-state CLAIMED rewrites stay allowed.
        if _new == "CLAIMED" and _old in OK_NEXT and _old not in ("CLAIMABLE", "CLAIMED"):
            raise SystemExit(f"{fm.get('instance_id')}: CLAIMED stamp on a {_old} copy refused — a claim may only land on CLAIMABLE (pass2/readiness first); use readiness then claim --by <Lane>-HHMM so critique gate and claim marks land in order")
        if _old in OK_NEXT and _new != _old:
            _oh = _old_fm.get("history") if isinstance(_old_fm.get("history"), list) else []
            _nh = fm.get("history") if isinstance(fm.get("history"), list) else []
            _added = [str(h) for h in _nh[len(_oh):]] if len(_nh) > len(_oh) else []
            if not (_added and f"{_old}->" in _added[0] and f"->{_new}" in _added[-1]):
                raise SystemExit(f"{fm.get('instance_id')}: lifecycle {_old}->{_new} via write() with no move() history mark — use the engine hand-off (state/claim/seal/review/readiness/invalidate/cancel) so its gate and mark land on the instance")
    _READ_CACHE.pop(os.path.abspath(path), None)  # wake0353: never serve a pre-write parse
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp{os.getpid()}"  # atomic replace: a concurrent reader never sees a half-written instance
    with open(tmp, "w") as f:
        f.write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=200) + "---\n" + body)
    os.replace(tmp, path)
    _READ_CACHE.pop(os.path.abspath(path), None)  # Hadi 03:57: drop again after replace (mtime_ns may tie)

def type_path(tid):
    hits = [h for h in glob.glob(os.path.join(TYPES, "*", tid + ".md"))
            if not os.path.basename(os.path.dirname(h)).startswith("_")]  # wake2003 job1: _later/ shadow refused mint
    if len(hits) != 1: raise SystemExit(f"type {tid}: found {len(hits)} files")
    return hits[0]

def inst_path(iid): return os.path.join(INST, iid + ".md")
_UNKNOWN_LIFECYCLE_WARNED = set()
def all_inst():
    for p in sorted(glob.glob(os.path.join(INST, "*.md"))):
        try:
            fm, body = read(p)
        except (Exception, SystemExit) as e:  # FR2-2038 + wake2348: read() raises SystemExit (duplicate keys), which Exception missed — one bad instance crashed the picker
            print(f"WARN unreadable instance {p}: {str(e).splitlines()[0] if str(e) else e}", file=sys.stderr); continue
        if fm.get("lifecycle") not in OK_NEXT and p not in _UNKNOWN_LIFECYCLE_WARNED:
            _UNKNOWN_LIFECYCLE_WARNED.add(p)  # GAPS-0036: loud once per process, never silent, never spam (picker scans ~7x)
            print(f"WARN unknown lifecycle {fm.get('lifecycle')!r} instance {p}: no OK_NEXT exit, invisible to picker/review/deps — repair to a real state", file=sys.stderr)
        yield p, fm, body

def bucket(m):
    for b in BUCKETS:
        if m <= b: return b
    raise SystemExit(f"estimate {m} min > 60: split the type first")

def move(fm, new, note="", via_reactivate=False, via_unkill=False, via_adjudication=False, via_review=False, via_claim=False, via_seal=False, via_readiness=False, via_in_review=False, via_terminal=False, via_pending=False, via_running=False, via_kill=False, via_failed=False, via_invalidate=False, via_cancel=False, via_escalate=False, via_frozen=False, held_on=None):
    old = fm.get("lifecycle") or "PLANNED"
    # queueR222: BLOCKED->CLAIMABLE only through reactivate --change, never plain state
    # GAPS-0336 C193: KILLED->SUBMITTED only through unkill (seal evidence gated), never plain state
    # ADJUDICATE-0857: DONE->REJECTED only through review() adjudication of a
    # fallback stamp contradicted by rerun checks, never plain state
    if (via_reactivate and old == "BLOCKED" and new == "CLAIMABLE") or (via_unkill and old == "KILLED" and new == "SUBMITTED") \
            or (via_adjudication and ((old == "DONE" and new == "REJECTED") or (old == "REJECTED" and new == "DONE"))):
        pass
    elif new not in OK_NEXT.get(old, set()):
        raise SystemExit(f"{fm.get('instance_id')}: {old} -> {new} not allowed")
    # GAPS-0736 C110: every dead-end hand-off leaves its reason on the
    # instance, not only KILLED. Census 2026-12-17: 102 INVALIDATED +
    # 11 CANCELLED all carry a reason by convention; the gate makes it
    # structural so a reasonless close can never land silently.
    # GAPS-0936 C179/C110: waiting hand-offs too. HELD/BLOCKED/ESCALATED/
    # FROZEN via plain `state` needed no note, so held_on stayed empty or
    # stale and nobody could tell from git what input/owner was waited on
    # (C179: a held job names its exact input or it is released). Census
    # 2026-12-17 09:36: 199 HELD + 64 BLOCKED + 26 ESCALATED history
    # moves all noted by convention; every internal caller already
    # passes a note. The state CLI copies the note into held_on.
    # GAPS-1036 C110/C112: DONE/REJECTED are review verdicts, never plain
    # state moves. IN_REVIEW->{DONE,REJECTED} via `state` needed no note,
    # stamped no review{by,verdict,evidence}, ran no maker/by-vocabulary
    # gate and minted no -R redo: the review hand-off left no mark (Hadi
    # 2026-12-16 19:51). Census 2026-12-17 10:36: 15/15 REJECTED carry a
    # review stamp by convention only. Only review() (via_review) and
    # fallback adjudication may land a verdict.
    # GAPS-1136 C116/C114: CLAIMED and SUBMITTED are claim/seal hand-offs,
    # never plain state moves. CLAIMABLE->CLAIMED via `state` stamped no
    # claimed_by/claimed_at/kill_at/skill_sha/claimed_head (picker-only
    # claimer bypassed); RUNNING->SUBMITTED via `state` stamped no
    # seal_output/done_at/own_minutes and ran no deliverable/step-stamp
    # gate. Census 2026-12-17 11:36: 746 instances, marks present by
    # convention only; planted plain moves both ALLOWED. Only claim()
    # (via_claim), seal()/kill-scan seal-evidence (via_seal) and unkill()
    # may land them.
    # watchdog1218 answering r-1848 (via_readiness, agreed n-2558/n-2563):
    # CLAIMABLE release is a readiness hand-off, never plain state -- a plain
    # PENDING/HELD/PLANNED->CLAIMABLE move skips critique_ok/deps/held_on
    # evaluation entirely (planted plain move ALLOWED on pristine code).
    # Only readiness() (via_readiness, stamps "inputs ready" history) and
    # reactivate() (via_reactivate, attempts-gated) may land CLAIMABLE.
    # GAPS-1436 C192/C110 (row 25 owed half, A-374): CLAIMABLE from
    # KILLED/ESCALATED/FAILED was still plain-state allowed noted, skipping
    # reactivate's stated change/attempt+1/source re-pin; HELD reactivate
    # was refused by the readiness gate. Only readiness()/reactivate() land it.
    # GAPS-1436 C110/C407 (row 26 re-land): GAPS-1336 IN_REVIEW gate was lost
    # in PUSHFIX-1429 conflicts (absent local+git) while side_review.py:101
    # already passes via_in_review -> stamp crashed. IN_REVIEW reads
    # own-side-reviewed; only side_review.stamp()/review() may land it.
    if new == "CLAIMABLE" and not (via_readiness or via_reactivate):
        raise SystemExit(f"{fm.get('instance_id')}: CLAIMABLE is a readiness/reactivate hand-off — run readiness (inputs) or reactivate --change TEXT (killed/escalated/failed) so the evaluation/change mark lands")
    if new == "IN_REVIEW" and not via_in_review:
        raise SystemExit(f"{fm.get('instance_id')}: IN_REVIEW is a side-review hand-off — use side_review stamp so side_review{{by,verdict,evidence}} lands on the instance")
    if new == "CLAIMED" and not via_claim:
        raise SystemExit(f"{fm.get('instance_id')}: CLAIMED is a claim hand-off — use claim --by <Lane>-HHMM so claimed_by/claimed_at/kill_at/skill pin land on the instance")
    if new == "SUBMITTED" and not (via_seal or via_unkill):
        raise SystemExit(f"{fm.get('instance_id')}: SUBMITTED is a seal hand-off — use seal <output> so seal_output/done_at and the deliverable/step-stamp gates land on the instance")
    # GAPS-1536 C110/C203: SEALED/LANDED/CONDENSED are terminal marks,
    # never plain state moves. Census 2026-12-17 15:36: 882 instances, 0 in
    # any of the three and 0 history moves to them, yet LANDED/CONDENSED
    # count as DONE in deps/composite/coverage/mint_followons -- plain
    # REJECTED/INVALIDATED->CONDENSED flipped a failed job to done-counted
    # reasonless (planted ALLOWED), DONE->LANDED faked a landed commit
    # (C203 queued is not landed), SUBMITTED->SEALED faked a seal mark.
    # No engine mover exists yet; via_terminal is reserved for the future
    # condense/land/seal engine that stamps its evidence on the instance.
    if new in ("SEALED", "LANDED", "CONDENSED") and not via_terminal:
        raise SystemExit(f"{fm.get('instance_id')}: {new} is a terminal mark with no engine mover yet — plain state would fake it (LANDED/CONDENSED count as DONE); it needs the condense/land/seal engine stamping its evidence")
    # GAPS-1636 C110/C116: PENDING and RUNNING are engine hand-offs, never
    # plain state moves. Census 2026-12-17 16:36: 880 instances, history
    # PLANNED->PENDING 773 (mint/redo), HELD->PENDING 11 (graduation
    # release), CLAIMED->RUNNING 572 (seal internal step), BLOCKED->RUNNING
    # 3 -- all engine-written by convention only. Plain HELD/FROZEN->PENDING
    # un-held a job skipping release_graduated's version check and left
    # held_on stale; plain SUBMITTED->RUNNING pulled a sealed run out of
    # review with no redo/reviewer_cause mark; plain CLAIMED->RUNNING let
    # anyone fake a worker start. Only mint()/release_graduated()/review()
    # redo (via_pending) and seal() (via_running) may land them.
    if new == "PENDING" and not via_pending:
        raise SystemExit(f"{fm.get('instance_id')}: PENDING is a mint/release/redo hand-off — plain state would un-hold or fake a mint; use mint, readiness (graduation release) or review --verdict no (redo) so the engine mark lands")
    if new == "RUNNING" and not via_running:
        raise SystemExit(f"{fm.get('instance_id')}: RUNNING is an engine hand-off — plain state would fake a worker start or pull a sealed run out of review; CLAIMED is the live mark, seal lands RUNNING->SUBMITTED")
    # GAPS-1736 C193/C110: KILLED is a kill-scan hand-off, never plain
    # state. Census 2026-12-17 17:36: 968 instances, KILLED 9, 24 history
    # moves to KILLED, killed_count on 22 (kill_scan stamps it; reactivate
    # escalates at >=2). Plain noted CLAIMED/RUNNING->KILLED was ALLOWED:
    # no kill_at-passed check, no seal_evidence check (a sealed-in-tree
    # run could be false-killed, the exact race kill_scan/unkill exist
    # for), no owner-side check, no killed_count increment (killed-twice
    # escalation silently never fires). Only kill_scan (via_kill) lands
    # it. FAILED has no engine mover at all (1 history move ever, 0
    # current, no caller): plain noted RUNNING/SUBMITTED->FAILED faked a
    # failure mark with no diagnosis stamp; via_failed is reserved for
    # a future failure engine, like via_terminal (GAPS-1536).
    if new == "KILLED" and not via_kill:
        raise SystemExit(f"{fm.get('instance_id')}: KILLED is a kill-scan hand-off — run kill-scan --side <side> so kill_at/seal-evidence/owner-side checks and killed_count land on the instance")
    if new == "FAILED" and not via_failed:
        raise SystemExit(f"{fm.get('instance_id')}: FAILED has no engine mover yet — plain state would fake a failure mark; use review --verdict no, reactivate --change, or invalidate --reason so a diagnosis mark lands")
    # GAPS-1836 C110: INVALIDATED is an invalidate() cascade hand-off,
    # never plain state. Census 2026-12-17 18:36: 989 instances, 104
    # INVALIDATED. invalidate() marks every transitive dependent
    # INVALIDATED ("upstream <id> invalidated") and re-runs readiness;
    # plain noted `state <id> INVALIDATED` was ALLOWED and left live
    # dependents pointing at a dead upstream with no cascade mark, so
    # they stayed pickable/reviewable on an input that no longer exists.
    # Only invalidate() (via_invalidate) lands it.
    if new == "INVALIDATED" and not via_invalidate:
        raise SystemExit(f"{fm.get('instance_id')}: INVALIDATED is an invalidate hand-off — use invalidate <id> --reason TEXT so transitive dependents cascade and readiness re-runs")
    # GAPS-1936 C110: CANCELLED is a cancel() cascade hand-off, never plain
    # state. Census 2026-12-17 19:36: 990 instances, 11 CANCELLED, no
    # engine mover or caller anywhere. Plain noted `state <id> CANCELLED`
    # was ALLOWED from all seven old states incl CLAIMED/RUNNING: live
    # work killed with no claimed_by check, transitive dependents stayed
    # live/pickable on a dead upstream (same flaw as GAPS-1836), and
    # CANCELLED has no exit at all (OK_NEXT empty) so the close is
    # irreversible. Only cancel() (via_cancel) lands it; dependents go
    # INVALIDATED "upstream <id> cancelled".
    if new == "CANCELLED" and not via_cancel:
        raise SystemExit(f"{fm.get('instance_id')}: CANCELLED is a cancel hand-off — use cancel <id> --reason TEXT so transitive dependents cascade and readiness re-runs")
    # GAPS-2036 C110/C179: ESCALATED is an engine escalation hand-off,
    # never plain state; FROZEN has no engine mover at all. Census
    # 2026-12-17 20:36: 995 instances ESCALATED 31 (53 history moves,
    # readiness producer-held-twice + reactivate killed-twice only),
    # FROZEN 0 ever, no mover/caller. Plain noted state HELD/KILLED/
    # FAILED->ESCALATED and PENDING/CLAIMABLE->FROZEN were ALLOWED
    # (planted): no chain_strikes/killed_count check, and the state CLI
    # copies --note into held_on only for HELD/BLOCKED, so held_on
    # stayed stale -- an escalated/frozen job naming no exact input or
    # owner (C179), silently unreleasable. Only readiness()/reactivate()
    # (via_escalate) land ESCALATED; via_frozen is reserved for a future
    # freeze engine stamping owner/thaw condition, like via_terminal.
    # Manual waits stay HELD/BLOCKED --note (held_on copied).
    if new == "ESCALATED" and not via_escalate:
        raise SystemExit(f"{fm.get('instance_id')}: ESCALATED is an engine escalation hand-off — plain state would fake producer-held-twice/killed-twice with stale held_on; use state HELD --note <exact input> for a manual wait, readiness/reactivate escalate on evidence")
    if new == "FROZEN" and not via_frozen:
        raise SystemExit(f"{fm.get('instance_id')}: FROZEN has no engine mover yet — plain state would park it with stale held_on and no thaw owner; use state HELD --note <exact input> so held_on names what is waited on")
    if new in ("DONE", "REJECTED") and not (via_review or via_adjudication):
        raise SystemExit(f"{fm.get('instance_id')}: {new} is a review verdict — use review --by <Lane>-agent --verdict {'yes' if new == 'DONE' else 'no'} --evidence TEXT so the stamp (and redo) lands on the instance")
    if new in ("KILLED", "INVALIDATED", "CANCELLED", "FAILED",
               "HELD", "BLOCKED", "ESCALATED", "FROZEN") and not (note or "").strip():
        raise SystemExit(f"{fm.get('instance_id')}: {new} needs a reason — pass --note TEXT naming why / the exact input or owner waited on")
    # GAPS-2136 C179/C110: HELD/BLOCKED stamp held_on in move() itself.
    # Census 2026-12-17 21:36: 1001 instances, HELD 92 / BLOCKED 8, all
    # held_on non-empty by convention only -- move() stamped held_since/
    # held_count but not held_on; only the state CLI copied --note after
    # the move, and internal callers each remembered (or not) to set it
    # before/after. Planted move PENDING/CLAIMABLE/BLOCKED->HELD and
    # CLAIMED->BLOCKED with a note left held_on stale ("stale old
    # input"), so readiness/release read the wrong input waited on
    # (C179: a held job names its exact input). Default: held_on = the
    # note. Callers whose history note differs from the exact held_on
    # (mint "minted", readiness waiting/non-input, held redo) pass
    # held_on= explicitly; the mark can no longer be forgotten.
    t = now()
    if new in ("HELD", "BLOCKED", "ESCALATED", "FROZEN"):  # GAPS-0436: escalation/freeze stamp held_on too (reactivate killed-twice wrote ESCALATED mark-less)
        fm["held_since"] = iso(t)
        fm["held_on"] = held_on if held_on is not None else (note or "").strip()
    if old in ("HELD", "BLOCKED") and fm.get("held_since") and fm.get("claimed_at"):
        paused = (t - parse_t(fm["held_since"])).total_seconds() / 60
        fm["paused_minutes"] = round(fm.get("paused_minutes", 0) + paused, 1)
        if fm.get("kill_at"): fm["kill_at"] = iso(parse_t(fm["kill_at"]) + dt.timedelta(minutes=paused))
    if new == "HELD": fm["held_count"] = fm.get("held_count", 0) + 1
    if old == "ESCALATED" and new == "HELD":
        fm["chain_strikes"] = 0  # BACKLOG-W2 rehold: strikes that escalated it must not re-escalate on the next readiness pass
        # BACKLOG-W2: a rehold is the lead's disposition of that escalation (legit
        # story-order wait, exact held_on). Readiness re-struck it within two lane
        # wakes because the producer is still HELD non-chain (its own dep missing/
        # escalated), bouncing STAMP80-U10/FINAL100-U9 pairs back to ESCALATED.
        # Ack the exact producers named in the escalation; a NEW stalled producer
        # still strikes. The producer's own state surfaces the stall, not the consumer.
        for _h in reversed(fm.get("history") or []):
            _m = re.search(r"producer held twice: (.+)$", str(_h))
            if _m:
                fm["rehold_ack"] = [x.strip() for x in _m.group(1).split(",") if x.strip()]; break
    if new == "CLAIMABLE": fm["claimed_by"] = fm["claimed_at"] = fm["kill_at"] = ""  # clear stale claim (2340 reactivation kept Context-2340)
    # GAPS-2336 C179/C110: release clears the wait mark in move() itself.
    # Census 2026-12-17 23:36: 1017 instances CLAIMABLE 4 (all held_on
    # clean) only because readiness/reactivate/release_graduated each
    # remember fm["held_on"]="" by hand before the move; planted
    # HELD/ESCALATED->CLAIMABLE and HELD->PENDING kept held_on="stale old
    # input" + held_since -- and pickable_state excludes CLAIMABLE with
    # held_on, so one forgotten clear makes a ready job silently
    # unpickable (stream 3). Mirror of GAPS-2136 (wait stamps held_on):
    # CLAIMABLE/PENDING clear held_on/held_since unless the caller passes
    # held_on= explicitly (mint PENDING passes "").
    if new in ("CLAIMABLE", "PENDING"):
        fm["held_on"] = held_on if held_on is not None else ""
        if not fm["held_on"]: fm["held_since"] = ""  # n-3023: C43 requires empty-or-ISO, absent fails audit
    fm["lifecycle"] = new
    fm.setdefault("history", []).append(f"{iso(t)} {old}->{new}" + (f" {note}" if note else ""))

# ---------- placeholders (n-1651 #5): every <token> in a deliverable/review command resolves at mint ----------
RUNTIME_VARS = ("$BEFORE_DIR", "$AFTER_DIR")   # set by the commit queue per entry, never by mint
# Quote-aware substitution (2026-12-15, Noema r2s of REV-SAMPLE/REV-CHECK-ALL/UNIT-APPLY/UNIT-SYNC-PDF/BEAT-TEXT-FILL:
# plain str() rendered lists as "['a', 'b']" and broke shell quoting on apostrophes, so CORRECT records exited 2).
#   value rendering : str/int/float as text; list/dict as compact JSON ('["/unit/beats/3"]'); bool/None as JSON.
#   in a check / review_method (shell commands), by the quote state at the token:
#     unquoted        -> shlex.quote(value)  (unchanged when the value is shell-safe, e.g. paths and ids)
#     inside '...'    -> each ' becomes '\''; if the token is itself wrapped in "..." there (a jq/JSON string
#                        literal), the value is JSON-string-escaped first
#     inside "..."    -> \ " $ ` are backslash-escaped
#     unquoted value with a newline or longer than LONG_TEXT chars -> written to a sidecar file
#                        <inst_dir>/<instance_id>.files/<token>.txt and substituted as "$(cat <path>)", so it
#                        stays the same value (a value ending in a newline falls back to shlex.quote)
#   <token>@file      -> the value is always written to the sidecar and the token becomes the sidecar PATH
#                        (for --rawfile / --slurpfile / cmp style checks)
#   deliverables[*].path is not shell: rendered text only (or the sidecar path for <token>@file).
# Lookup: fill.resolve first, then fill fields the type declares in instance_fill, then instance_id.
LONG_TEXT = 200
# token names start with a letter, then [A-Za-z0-9_ -] (spaced names like <video config> exist) (queueR86 job-3 mint: "<= $maxp ... >" in a jq check
# was swallowed as one placeholder by [^<>]+ and the mint refused a correct type)
TOKEN_RE = re.compile(r"<([A-Za-z][A-Za-z0-9_ .-]*)>(@file)?")  # dot: <scope.unit> (job-2 run, r-904: dot excluded -> placeholder survived mint silently)

def _render(v):
    if isinstance(v, (list, dict, bool)) or v is None:
        return json.dumps(v, separators=(",", ":"), ensure_ascii=False)
    return str(v)

def _sidecar(iid, name, text):
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "value"
    p = os.path.join(INST, f"{iid}.files", f"{slug}.txt")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: f.write(text)
    return p

def _quote_in(state, text, wrapped_json=False):
    if state == "'":
        if wrapped_json: text = json.dumps(text, ensure_ascii=False)[1:-1]
        return text.replace("'", "'\\''")
    if state == '"':
        return re.sub(r'([\\"$`])', r"\\\1", text)
    return shlex.quote(text)

def substitute(text, table, iid, shell, missing):
    """one pass over text, tracking shell quote state; unknown tokens are kept verbatim and listed in missing."""
    out, i, state, n = [], 0, None, len(text)
    while i < n:
        ch = text[i]
        if ch == "<":
            m = TOKEN_RE.match(text, i)
            if m:
                name, as_file = m.group(1), bool(m.group(2))
                if name not in table:
                    missing.append(name); out.append(m.group(0)); i = m.end(); continue
                val = _render(table[name])
                if as_file:
                    val = _sidecar(iid, name, val)
                    out.append(_quote_in(state, val) if shell else val)
                elif not shell:
                    out.append(val)
                elif state is None and ("\n" in val or len(val) > LONG_TEXT) and not val.endswith("\n"):
                    out.append('"$(cat ' + shlex.quote(_sidecar(iid, name, val)) + ')"')
                else:
                    wrapped = state == "'" and i > 0 and text[i - 1] == '"' and text[m.end():m.end() + 1] == '"' \
                              and isinstance(table[name], str)
                    out.append(_quote_in(state, val, wrapped))
                i = m.end(); continue
        if shell:
            if state is None:
                if ch == "\\" and i + 1 < n: out.append(text[i:i + 2]); i += 2; continue
                if ch in ("'", '"'): state = ch
            elif state == "'" and ch == "'": state = None
            elif state == '"':
                if ch == "\\" and i + 1 < n: out.append(text[i:i + 2]); i += 2; continue
                if ch == '"': state = None
        out.append(ch); i += 1
    return "".join(out)

def resolve_placeholders(tid, fm, resolve, fill=None):
    """substitute <token> in deliverables[*].path/check and review_method from fill['resolve'] + declared
    instance_fill fields + instance_id; refuse the mint if any <token> survives, so every check runs verbatim."""
    table = {}
    declared = fm.get("instance_fill") or []
    for k in declared_fill_keys(declared if isinstance(declared, list) else []):
        if fill and k in fill and k != "resolve": table[k] = fill[k]
    # scope.* tokens resolve from the mint scope itself (r-904: <scope.unit>/<scope.segment>
    # survived mint because TOKEN_RE excluded dot; CAPTURE-UNIT carries the same shape)
    sc = (fill or {}).get("scope") or fm.get("scope") or {}
    if isinstance(sc, dict):
        for k, v in sc.items():
            if v not in ("", None): table.setdefault(f"scope.{k}", v)
    table.update(resolve or {}); table.setdefault("instance_id", fm.get("instance_id", ""))
    iid = fm.get("instance_id", "") or "instance"
    left = []
    for d in fm.get("deliverables") or []:
        if isinstance(d, dict):
            for k in ("path", "check"):
                if isinstance(d.get(k), str):
                    d[k] = substitute(d[k], table, iid, k == "check", left)
    if isinstance(fm.get("review_method"), str):
        fm["review_method"] = substitute(fm["review_method"], table, iid, True, left)
    if left:
        raise SystemExit(f"mint {tid}: unresolved placeholders {sorted(set(left))} — add them to fill.resolve")
    # n-1654: the fill proves itself — every file a check READS as input (--config X, --equal LIST) exists at mint
    gone = []
    for d in fm.get("deliverables") or []:
        c = d.get("check", "") if isinstance(d, dict) else ""
        for flag in ("--config",):  # wake2003 job1: --equal is a key=value list (record-eq), not a file
            m = re.search(re.escape(flag) + r"\s+('[^']*'|\S+)", c)
            arg = m.group(1).strip("'") if m else ""
            if m and not arg.isdigit() and not os.path.exists(arg):
                gone.append(arg)
    if gone:
        raise SystemExit(f"mint {tid}: check input files do not exist {sorted(set(gone))} — fix fill.resolve")
    fm.pop("resolve", None)

# ---------- mint ----------
def declared_fill_keys(raw):
    """tldr1232 (D28 coverage run): type files annotate fills, e.g. "scope (scope.unit canonical unit-NN…)"
    and an unquoted annotation containing commas splits into prose fragments in flow YAML
    (PDF-SEG-CONTEXT: "mint refuses it queueR159; …", "lane sync provisions the cited repo)").
    The r-1025 gate then demanded those fragments as fields and refused EVERY CONTEXT mint.
    Field name = the leading identifier; a fragment with prose before any "(" is not a field."""
    out = []
    for k in raw:
        m = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)(\.[A-Za-z_][A-Za-z0-9_]*)?\s*(=.*|\(.*)?$", str(k))
        if m and m.group(1) not in out: out.append(m.group(1))
    return out


# C143 (Hadi 2025-12-15 23:28): every test round takes a new real input,
# never the same unit/segment twice in a row; both sides of one round run
# the same input. Identity is machine-readable from the fill: primary
# source (path, sha) pins + scope + unit + segment/page/panel identity
# fields. Volatile config pins are NOT round input — STANDARDS is pinned
# by ~every instance and churns between rounds, so counting it would let
# a standards re-pin disguise a repeated unit/segment; the asset registry
# is per-side state, not input. Side, instance_id, objective and targets
# are not input either.
_VOLATILE_SOURCE = re.compile(
    r"(^|/)(STANDARDS[^/]*\.json|registry(-test-(ravi|noema))?\.json|"
    r"compartments\.config\.json)$")
_IDENTITY_FIELDS = ("segment_id", "scene_id", "page", "page_id",
                    "panel_id", "panel_ids", "plan_row", "beat_ids",
                    "composition_ref")

def _norm_unit(rec):
    u = rec.get("unit") or (rec.get("scope") or {}).get("unit")
    if u: return str(u)
    n = rec.get("unit_num")
    return f"unit-{int(n):02d}" if isinstance(n, (int, float)) else None

def _norm_ids(v):
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: v = [x.strip() for x in v.split(",") if x.strip()]
    if isinstance(v, (list, tuple)): return sorted(str(x) for x in v)
    return v

def input_identity(rec):
    src = sorted((str(x.get("path")), str(x.get("sha") or ""))
                 for x in (rec.get("source") or []) if isinstance(x, dict)
                 and not _VOLATILE_SOURCE.search(str(x.get("path"))))
    scope = {k: v for k, v in (rec.get("scope") or {}).items()
             if v not in (None, "")}
    ident = {"source": src, "scope": scope, "unit": _norm_unit(rec)}
    resolve = rec.get("resolve") or {}
    for k in _IDENTITY_FIELDS:
        v = rec.get(k, resolve.get(k))
        if v not in (None, "", [], {}): ident[k] = _norm_ids(v)
    return ident

def input_sha_of(rec):
    import hashlib
    ident = json.dumps(input_identity(rec), sort_keys=True, default=str)
    return hashlib.sha1(ident.encode()).hexdigest()

def round_of(iid):
    m = re.search(r"-R(\d+)$", str(iid or ""), re.I)
    return int(m.group(1)) if m else None

def _side_stem(iid):
    """(stem, side, round) for …-<side>-R<n> ids; stem keeps the input
    slot (unit/panel tokens) so P3 and P4 of one round are not copies."""
    m = re.search(r"^(.*)-(ravi|noema)-R(\d+)$", str(iid or ""), re.I)
    if not m: return None, None, round_of(iid)
    return f"{m.group(1)}-<side>-R{m.group(3)}", m.group(2).lower(), int(m.group(3))

def check_same_round_input(tid, rec, existing):
    """C143: both sides of one round run the SAME input. The other side's
    copy (same stem, or same unit/segment/panel slot) must carry the
    identical input identity; a mismatch refuses at mint, not at star
    time. Source-list equality alone (watchdog1203) missed a copy minted
    on a different unit/panel with the same sources."""
    stem, side, rnd = _side_stem(rec.get("instance_id"))
    if rnd is None: return None
    mine = input_identity(rec)
    slot = (mine.get("unit"), (mine.get("scope") or {}).get("segment"),
            mine.get("panel_id"), json.dumps(mine.get("panel_ids"), default=str),
            mine.get("plan_row"), mine.get("segment_id"), mine.get("page"))
    for fm in existing:
        if fm.get("type_id") != tid or fm.get("instance_id") == rec.get("instance_id"):
            continue
        ostem, oside, ornd = _side_stem(fm.get("instance_id"))
        if ornd != rnd or (side and oside == side): continue
        theirs = input_identity(fm)
        oslot = (theirs.get("unit"), (theirs.get("scope") or {}).get("segment"),
                 theirs.get("panel_id"), json.dumps(theirs.get("panel_ids"), default=str),
                 theirs.get("plan_row"), theirs.get("segment_id"), theirs.get("page"))
        same_slot = slot[0] is not None and slot == oslot
        if not ((stem and stem == ostem) or same_slot): continue
        if theirs != mine:
            diff = sorted(k for k in set(mine) | set(theirs)
                          if mine.get(k) != theirs.get(k))
            raise SystemExit(
                f"mint {tid}: same-round R{rnd} input differs from "
                f"{fm.get('instance_id')} at {diff} — both sides of a round "
                f"run the same input (C143); copy the round input exactly")
    return input_sha_of(rec)

def check_vary_input(tid, rec, existing):
    """C143: refuse a test round whose input identity equals the previous
    round's (highest round < this one, same type). A deliberate rerun
    (type-fix retest on the failing input) names same_input_reason
    (fill field or mint --same-input-reason), stamped on the instance.
    Production mints are exempt: repeating an input is their job."""
    if rec.get("run_kind") == "production": return None
    rnd = round_of(rec.get("instance_id"))
    if rnd is None or rnd < 2: return None
    if str(rec.get("same_input_reason") or "").strip(): return None
    prior = [(round_of(fm.get("instance_id")), fm) for fm in existing
             if fm.get("type_id") == tid and round_of(fm.get("instance_id")) is not None
             and round_of(fm.get("instance_id")) < rnd
             and fm.get("instance_id") != rec.get("instance_id")
             and fm.get("lifecycle") not in ("INVALIDATED", "CANCELLED")]
    if not prior: return None
    top = max(r for r, _ in prior)
    mine = input_sha_of(rec)
    for r, fm in prior:
        # recompute, never trust a stored input_sha: identity definition
        # changes (MAIN-1852g) must not leave stale stamps deciding
        if r == top and input_sha_of(fm) == mine:
            raise SystemExit(
                f"mint {tid}: round R{rnd} input_sha {mine[:12]} repeats R{top} "
                f"({fm.get('instance_id')}) — vary the input between test rounds "
                f"(C143); mint a different unit/segment/page, or pass "
                f"--same-input-reason for a deliberate rerun")
    return mine

def _round_stem(iid):
    """Instance id minus side and round suffix: the slot a remint replaces.
    'PDF-SEG-X-U6S3-noema-R48' -> 'PDF-SEG-X-U6S3'; no -R<n> suffix -> None."""
    m = re.match(r"^(.*?)(?:-(?:ravi|noema))?-R\d+$", str(iid or ""), re.I)
    return m.group(1) if m else None

def _critique_flagged(fm):
    """Latest critique pass (by pass number) verdict is flagged."""
    cq = [e for e in (fm.get("critique") or []) if isinstance(e, dict)]
    if not cq: return False
    latest = max(cq, key=lambda e: e.get("pass") if isinstance(e.get("pass"), int) else 0)
    return str(latest.get("verdict") or "").strip().lower() == "flagged"

def superseded_flagged_pending(tid, iid, existing):
    """A-882: PENDING copies of the same slot at a lower round whose latest
    critique is flagged — a remint of the slot supersedes them, so mint()
    auto-invalidates them instead of leaving dead jobs collecting pass-3/4
    re-flags (R49 note claimed R48 pair + orphan deleted; all 3 still
    PENDING). Same type + same slot stem + lower round + PENDING + flagged
    only: a CLAIMABLE/HELD/clean copy, another slot, or a same/higher round
    is never touched."""
    rnd, stem = round_of(iid), _round_stem(iid)
    if rnd is None or stem is None: return []
    return sorted(fm["instance_id"] for fm in existing
                  if fm.get("type_id") == tid
                  and fm.get("instance_id") != iid
                  and _round_stem(fm.get("instance_id")) == stem
                  and round_of(fm.get("instance_id")) is not None
                  and round_of(fm.get("instance_id")) < rnd
                  and str(fm.get("lifecycle") or "").strip().upper() == "PENDING"
                  and _critique_flagged(fm))

def deletion_claim_refusals(fill, existing, superseding):
    """A-882 second half: a mint note claiming an instance deleted /
    invalidated must be true at landing — the named instance is absent,
    already INVALIDATED/CANCELLED, or in the superseded set this mint
    auto-invalidates. Anything else refuses the mint, so the note cannot
    claim a deletion that never happened."""
    text = " ".join(str(fill.get(k) or "") for k in
                    ("objective", "note", "mint_note", "notes"))
    if not re.search(r"\b(deleted|invalidated|removed)\b", text, re.I): return []
    by_id = {fm.get("instance_id"): fm for fm in existing}
    errs = []
    for named in sorted(set(re.findall(r"\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+){2,}\b", text))):
        fm = by_id.get(named)
        if fm is None or named in superseding: continue
        if str(fm.get("lifecycle") or "").strip().upper() in ("INVALIDATED", "CANCELLED"):
            continue
        errs.append(f"mint note claims {named} deleted/invalidated but it is "
                    f"{fm.get('lifecycle')} — invalidate it first (or let the "
                    f"remint supersede a flagged PENDING copy, A-882), never "
                    f"claim a deletion that did not happen")
    return errs

def check_objective_round_label(tid, fill):
    """A-275 (PDF-SEGMENT-U12-*-REG7 objective said 'REGRESSION round REG5',
    critique passes clean; 14 such mismatches in the pool incl REG8 pair):
    the FIRST 'round <REG|CAL|R><n>' label in the objective is the round's
    self-label and must equal the instance_id suffix. Later mentions of a
    prior round (remint-of) stay legal. No label / no round suffix = no
    claim to check. Objective text is immutable post-mint (no engine amend
    route), so this refuses at mint, never rewrites."""
    iid = str(fill.get("instance_id") or "")
    suf = re.search(r"-(REG|CAL|R)(\d+)$", iid, re.I)
    if not suf: return None
    lab = re.search(r"\bround\s+(REG|CAL|R)(\d+)\b", str(fill.get("objective") or ""), re.I)
    if not lab: return None
    want = suf.group(1).upper() + suf.group(2)
    got = lab.group(1).upper() + lab.group(2)
    if got != want:
        raise SystemExit(f"mint {tid}: objective round label {got} != instance_id {iid} round {want} — stale copy-mint objective; fix the label to {want} before minting (A-275)")
    return want

def chain_makers_required(fm):
    """C208 (n-3148/n-3149/n-3150, agreed two doors): a round whose type
    contract excludes its makers by name must carry chain_makers, or the
    exclusion excludes nobody and a maker can review its own chain.
    The contract is read from the type/instance fields, never the role
    alone: do_not_pick_when naming chain_makers (PDF-FRESH-CHECK,
    JSON-REVIEW, PDF-RAISE10), or a reviewer-role type declaring
    chain_makers in instance_fill (PDF-LEGIBILITY). Reviewer-role types
    with no chain contract (OPS-LANE-RESPOND, REV-*) name no makers to
    exclude and stay mintable/pickable without the mark; the approved-
    anchor calibration shape (maker_run approved-anchor, LEGIBILITY
    anchor mode) has no producer by design and chain_makers=[] there."""
    # n-3155/n-3161 + n-3168 narrowing (settles r-2502 conflict): the
    # approved-anchor exemption never overrides a do_not_pick_when chain
    # contract -- planted reviewer naming chain_makers there with
    # maker_run approved-anchor read required False, opening both doors
    # for a non-LEGIBILITY type. Exemption is only the declared-fill
    # anchor shape below (no do_not contract; LEGIBILITY calibration).
    if "chain_makers" in str(fm.get("do_not_pick_when") or ""): return True
    if str(fm.get("maker_run") or "") == "approved-anchor": return False
    return fm.get("default_lane") == "reviewer" and \
        "chain_makers" in declared_fill_keys(fm.get("instance_fill") or [])

def chain_makers_present(fm):
    _cm = fm.get("chain_makers")
    return isinstance(_cm, list) and bool(_cm) and all(
        isinstance(_e, str) and _e.strip() for _e in _cm)

def mint(tid, fill):
    tfm, body = read(type_path(tid))
    for k in ("objective", "source", "target_files"):
        if not fill.get(k): raise SystemExit(f"mint {tid}: '{k}' empty — no instance queues without source/target/objective")
    # r-2412/n-3070: kind/children are type-owned. fm.update(fill) below
    # lets a fill stamp either; the A-282 restore only overwrites keys the
    # type file itself carries, so children on an atomic type (no children
    # key to restore) and any kind on a kindless type survived mint —
    # atomic-with-children was mintable. Refuse the fill keys outright,
    # even identical to the type's: clone fills strip kind/children like
    # skill_sha, the instance inherits both from the type file alone.
    _type_owned = [k for k in ("kind", "children") if k in fill]
    if _type_owned:
        raise SystemExit(f"mint {tid}: fill stamps type-owned {_type_owned} — kind/children come from the type file, never the fill; remove {_type_owned} from the fill (atomic-with-children refuses at mint, r-2412/n-3070)")
    # r-2412/n-3070: parent_instance was never gated on parent kind, so a
    # child could hang under an atomic parent and the composite close
    # proof (children --all-done) read a frame that is not a frame. When
    # the parent instance is on this tree its kind must be composite
    # (absent kind = not proven composite, fail closed; repair = stamp
    # kind: composite on the parent type and remint the parent). A parent
    # not yet on the tree is not checkable here and stays mintable
    # (mint-ahead batches); self-parent and non-id shapes refuse always.
    _parent = fill.get("parent_instance")
    if _parent is not None and _parent != "":
        if not isinstance(_parent, str) or not _parent.strip() \
                or os.path.basename(_parent) != _parent:
            raise SystemExit(f"mint {tid}: parent_instance {_parent!r} is not an instance id — name the composite parent instance, or clear parent_instance (r-2412/n-3070)")
        if _parent == fill.get("instance_id"):
            raise SystemExit(f"mint {tid}: parent_instance {_parent} is the instance itself — a job is not its own composite parent; name the composite frame it belongs to (r-2412/n-3070)")
        _ppath = inst_path(_parent)
        if os.path.isfile(_ppath):
            _pkind = read(_ppath)[0].get("kind")
            if _pkind != "composite":
                raise SystemExit(f"mint {tid}: parent_instance {_parent} has kind {_pkind!r}, not 'composite' — children hang only under a composite frame; mint under the composite parent, or stamp kind: composite on the parent type and remint it (r-2412/n-3070)")
    check_objective_round_label(tid, fill)  # A-275 stale round label refuses at mint
    # r-1025 (queueR223): declared instance_fill fields missing/null in the
    # fill sealed CLAIMABLE (U9 SEG-IMAGE batch) and the lane worker cannot
    # seal — checks substitute resolve values, steps read the fills. Every
    # declared field must arrive top-level, non-null, non-empty-string
    # ([] stays legal: target_paths). run_kind mints must name side, else
    # picker fail-closed makes them pickable by neither team.
    declared = declared_fill_keys(tfm.get("instance_fill") or [])
    missing = [k for k in declared if k not in fill or fill[k] is None or (isinstance(fill[k], str) and not fill[k].strip())]
    if missing:
        raise SystemExit(f"mint {tid}: declared instance_fill missing/null/empty {missing} — refill from producer instances, never mint unsealable (r-1025)")
    if fill.get("run_kind") and not str(fill.get("side") or "").strip():
        raise SystemExit(f"mint {tid}: run_kind {fill.get('run_kind')!r} without side — side-less instance is pickable by neither team (r-1025)")
    # C208 mint bind (n-3148: mint is the primary door, makers are known
    # there): a reviewer-role round whose type contract names chain_makers
    # (chain_makers_required) refuses at birth with the mark missing/
    # empty/garbage — the declared-fill gate above lets [] through, and
    # an empty list excludes nobody at pick time (lane_wake read it as
    # `or []`), so a maker could be handed its own chain to judge.
    # Read the contract from the TYPE file, never the fill, so a fill
    # stamping default_lane/do_not_pick_when cannot evade it; only the
    # fill's maker_run may claim the approved-anchor shape.
    if chain_makers_required(dict(tfm, maker_run=fill.get("maker_run"))) \
            and not chain_makers_present(fill):
        raise SystemExit(f"mint {tid}: chain_makers missing/empty — this reviewer-role round's type contract excludes its makers by name (do_not_pick_when/instance_fill), so the mark must name every maker_run of the chain at mint; an empty chain_makers excludes nobody and a maker could judge its own work (C208)")
    # MAIN-1743a (r-1230/n-2251/n-2262, both leads agreed): ASSET-ADOPT
    # test rounds write a per-side registry copy so same-input rounds on
    # both sides do not collide on duplicate-adoption refusal. The copy
    # is test-only: a registry-test-<side>.json fill refuses in any
    # non-test mint, a test mint refuses the canonical registry.json
    # (test entries never merge into canonical), and the copy's side
    # must equal the mint side.
    _reg = os.path.basename(str(fill.get("registry_file") or ""))
    _regm = re.fullmatch(r"registry-test-(ravi|noema)\.json", _reg)
    if _regm and fill.get("run_kind") != "test":
        raise SystemExit(f"mint {tid}: registry_file {_reg} is a per-side TEST registry — refused in run_kind {fill.get('run_kind')!r} mint; production writes the canonical registry only (r-1230/n-2251)")
    if _regm and _regm.group(1) != str(fill.get("side") or ""):
        raise SystemExit(f"mint {tid}: registry_file {_reg} is side {_regm.group(1)} but mint side is {fill.get('side')!r} — each side writes only its own test copy (r-1230)")
    if fill.get("run_kind") == "test" and _reg == "registry.json":
        raise SystemExit(f"mint {tid}: test round naming canonical registry.json refused — test entries never merge into canonical; fill registry_file registry-test-<side>.json (r-1230/n-2251)")
    # C173 (Hadi 2026-12-16 12:53 + 13:54): a type under a production hold
    # (job_types/_plan_jobs/production_holds.json) mints no production
    # instance — PANEL-IMAGE/SEG-IMAGE production is minted ad hoc through
    # this path, not only by mint_followons. Test rounds and -CAL
    # calibration instances still mint (calibration lifts the hold).
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import production_holds as _ph
    _why = _ph.why_held(tid, fill.get("run_kind"), fill.get("instance_id"), _ph.load())
    if _why: raise SystemExit(f"mint {tid}: {_why}")
    # Hadi 2026-12-16 17:20 stars-before-backlog: no new copy-mint while
    # open copies of this type+side already reach the lane cap (default 2),
    # except the single copy completing a star pair or a named Hadi
    # exception. Minting ahead while stars stall created 16 claimable
    # copies across 3 types; the gate makes backlog refuse at birth.
    if fill.get("side") and fill.get("run_kind") and not (fill.get("completes_star_pair") or str(fill.get("hadi_exception") or "").strip()):
        _cap = int(os.environ.get("SZ_MINT_CAP", "2"))
        _open = []   # MAIN-2021p: SEALED/IN_REVIEW = not yet a star (C110), same in-flight set as pipeline depth
        if os.path.isdir(INST):
            for _p in glob.glob(os.path.join(INST, "*.md")):
                try: _fm, _ = read(_p)
                except Exception: continue
                if _fm.get("type_id") == tid and _fm.get("lifecycle") in ("PENDING","CLAIMABLE","CLAIMED","RUNNING","SUBMITTED","SEALED","IN_REVIEW") \
                        and str(_fm.get("side") or "") == str(fill.get("side") or "") \
                        and _fm.get("instance_id") != fill.get("instance_id"):
                    _open.append(_fm.get("instance_id"))
        if len(_open) >= _cap:
            raise SystemExit(f"mint {tid}: backlog freeze (Hadi 17:20) — {len(_open)} open copies side={fill.get('side')} >= cap {_cap}: {sorted(_open)}; drain to a star first, or fill completes_star_pair / hadi_exception with reason")
    # Hadi 2026-12-16 22:08 root-cause ruling: NO stamp-deadline mint-block
    # (queueR328 removed same day it landed). Blocking our minting while
    # waiting on the other side's review only adds waiting. Instead the
    # cross-review itself expires: core/jobs/review_deadline.py reassigns
    # it after 30m (review p90 28m, bottleneck audit) to check-review
    # (deterministic file-op, D59) or an independent fallback reviewer lane.
    # n-1951 (job-3 rerun): an empty sha pin and a full-path lead_inbox both
    # sealed at mint and only failed at seal; refuse both shapes here.
    for s in fill.get("source") or []:
        if isinstance(s, dict) and "sha" in s and not str(s.get("sha") or "").strip():
            raise SystemExit(f"mint {tid}: source {s.get('path')} has empty sha — pin it or drop the key")
    # TLDR-1337 (Context 1329 F2 + 1335 F1): a type declaring standards_groups
    # minted without a STANDARDS source pin (or video_json fill) seals
    # CLAIMABLE but the picker can never claim it — standards_for falls back
    # to a bare video.json that does not exist, lane starves silently.
    # LEGIBILITY CAL1/CAL2 were the only two such instances in the pool.
    if (tfm.get("standards_groups") or tfm.get("requires_standards")) and not fill.get("video_json") \
            and not any(isinstance(s, dict) and "STANDARDS" in str(s.get("path") or "") for s in fill.get("source") or []):
        raise SystemExit(f"mint {tid}: type declares standards_groups {tfm.get('standards_groups')} but fill pins no STANDARDS source and no video_json — picker would skip it forever (TLDR-1337); add the standards file to source with its blob sha")
    # queueR159 (Execute 0221): a minted check naming a minter-machine
    # absolute root (/home/.../repo) cannot run verbatim on the picking
    # lane. git_root fills must be lane-relative ('.') or env form; the
    # checker resolves SZ_GIT_ROOT / .git ancestors at run time.
    for src in (fill, fill.get("resolve") or {}):
        gr = src.get("git_root")
        if gr and str(gr) not in (".", "$SZ_GIT_ROOT", "${SZ_GIT_ROOT}"):
            raise SystemExit(f"mint {tid}: git_root '{gr}' refused — allowlist '.' (lane sync root) or $SZ_GIT_ROOT only, never a machine path (r11-3)")
        li = src.get("lead_inbox")
        if li and "/" in str(li):
            raise SystemExit(f"mint {tid}: lead_inbox '{li}' must be a bare inbox name, not a path")
    # r-984 F1 (queueR191): a fill naming a standards key must equal the
    # standards value — SEG-IMAGE R2 minted ppp=2 against V7 panels_per_page=4
    # on one side and 4 on the other, same round, two sources. Standards are
    # the one source; a differing fill refuses at mint, never seals.
    for cand in (os.environ.get("SZ_STANDARDS"), "plans/context/STANDARDS.draft.json"):
        if cand and os.path.exists(cand):
            try: std = json.load(open(cand))
            except Exception: break
            entries = std if isinstance(std, list) else [e for g in std.values() if isinstance(g, list) for e in g] if isinstance(std, dict) else []
            kv = {e["key"]: e["value"] for e in entries if isinstance(e, dict) and "key" in e and "value" in e}
            for src in (fill, fill.get("resolve") or {}):
                for k, v in src.items():
                    if k in kv and v != kv[k]:
                        raise SystemExit(f"mint {tid}: fill {k}={v!r} differs from standards {k}={kv[k]!r} — standards are the one source (r-984 F1)")
            break
    # FONT-0110 (A-138): the lettering font ASSEMBLE mints must never sit in
    # the default-sans set LEGIBILITY bans, or every assembled PDF fails by
    # construction (U10 R8 25/25). Checked at mint of either type when the
    # real standards + LEGIBILITY type are present (cwd = polish/).
    if tid in ("PDF-ASSEMBLE", "PDF-LEGIBILITY") and os.path.exists("plans/context/STANDARDS.draft.json") and os.path.exists("plans/job_types/pdf/PDF-LEGIBILITY.md"):
        _fp = subprocess.run([sys.executable, "plans/core/jobs/font_pin_check.py", "plans/context/STANDARDS.draft.json", "plans/job_types/pdf/PDF-LEGIBILITY.md"], capture_output=True, text=True)
        if _fp.returncode != 0:
            raise SystemExit(f"mint {tid}: font_pin_check refused — {_fp.stdout.strip()} (FONT-0110)")
    # queueR253 (U14S1/S2 BLOCKED): transcript_sha minted as plain sha1 of
    # the file bytes while the deliverable check compares `git hash-object`
    # (blob form) — seal impossible, found only after claim. A *_sha fill
    # whose sibling path fill names an existing file must be the blob form;
    # the plain-sha1 form refuses at mint naming both.
    import hashlib as _hl253
    for src in (fill, fill.get("resolve") or {}):
        for k, v in src.items():
            if k.endswith("_sha") and isinstance(v, str) and re.fullmatch(r"[0-9a-f]{40}", v):
                sib = src.get(k[:-4]) or fill.get(k[:-4])
                if isinstance(sib, str) and os.path.isfile(sib):
                    data = open(sib, "rb").read()
                    if v == _hl253.sha1(data).hexdigest():
                        blob = _hl253.sha1(b"blob %d\0" % len(data) + data).hexdigest()
                        raise SystemExit(f"mint {tid}: {k}={v} is plain sha1 of {sib} — checks compare git blob form {blob}; refill with the blob sha (queueR253)")
    # watchdog1203 pin-form gate (n-2182, third surface SEG-IMAGE U13
    # BLOCKED x4): a 64-hex sha256 in a source pin or a *_sha fill can
    # never match the git-blob form checks/ledger compare against.
    # Refuse at mint naming the conversion; *_sha256 fields are exempt
    # (score_source_sha256 is sha256 by design).
    for s in fill.get("source") or []:
        if isinstance(s, dict) and re.fullmatch(r"[0-9a-f]{64}", str(s.get("sha") or "")):
            raise SystemExit(f"mint {tid}: source {s.get('path')} sha is 64-hex sha256 form — source pins are git blob sha1 (40 hex, queueR229); convert with git hash-object (watchdog1203)")
    # MAIN-1219 (PDF-LEGIBILITY R1 mint, Hadi 12:13 slot fill): a *_sha fill
    # that the type's own deliverable check binds with `sha256sum` is sha256 by
    # design (LEGIBILITY pdf_sha = record pdf_sha = sha256sum of pdf_file);
    # refusing it made the type unmintable. Exempt only those keys.
    # SLOT3-1335: same edge at PDF-FRESH-CHECK v9 slot refill — its checks bind
    # transcript/video_json/segments shas through pdf_fresh_check.py, which
    # requires full sha256 (blind/report/status hash the files themselves).
    # A-307: same edge at PDF-RAISE10 R5 remint — source_sha/source_consolidation_sha
    # bind through pdf_raise10_check.py (sha256(pdf) == --source-sha, checklist
    # pdf_sha sha256); refusing them made the type unmintable.
    _s256 = s256_keys(tfm)   # ENGFIX2-1528: one rule shared with mint_critique.pin_hash_form (C54)
    for src in (fill, fill.get("resolve") or {}):
        for k, v in src.items():
            if k.endswith("_sha") and k not in _s256 and k != "skill_sha" and isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v):  # TLDR-2016b: skill_sha is sha256 of the injected skill body by design (C51)
                raise SystemExit(f"mint {tid}: {k} is 64-hex sha256 form — *_sha fills compare git blob sha1 (40 hex); convert with git hash-object, or name it {k}256 if sha256 is meant (watchdog1203)")
    # r12-1 (PDF-ASSEMBLE v11): score pin was lead procedure only — a mint
    # could carry an empty/mismatched pin, or the second round side could
    # pin a fresh ambient pdfscore and self-bind, returning R1-R3 page-1
    # divergence. Refuse at mint: sha must hash the JSON, JSON unit must
    # equal unit_num, and a same type+unit+round instance already minted
    # pins the round — a differing pin refuses, copy it exactly.
    for src in (fill, fill.get("resolve") or {}):
        _sj, _ss = src.get("score_source_json"), src.get("score_source_sha256")
        if _sj is None and _ss is None: continue
        if not str(_sj or "").strip() or not str(_ss or "").strip():
            raise SystemExit(f"mint {tid}: score_source pin empty (json/sha256) — pin the lead pdfscore JSON at mint (r12-1)")
        if "\n" in str(_sj):
            raise SystemExit(f"mint {tid}: score_source_json is multiline — deliverable 7 hashes the single record line 'score_source: <json>', so a pretty pin can never pass (ASSEMBLE U8 R5 BLOCKED both sides, tldr1214); compact it (json.dumps separators) and refill score_source_sha256 from the compact form")
        import hashlib as _hpin
        if _hpin.sha256(str(_sj).encode()).hexdigest() != str(_ss).strip():
            raise SystemExit(f"mint {tid}: score_source_sha256 does not hash score_source_json — refill both from the same pin (r12-1)")
        try: _pin = json.loads(str(_sj))
        except Exception: raise SystemExit(f"mint {tid}: score_source_json is not JSON (r12-1)")
        _un = src.get("unit_num", fill.get("unit_num"))
        if _un is not None and _pin.get("unit") != _un:
            raise SystemExit(f"mint {tid}: score_source_json unit {_pin.get('unit')!r} != unit_num {_un!r} — wrong-unit pin (r12-1)")
        _iid = str(fill.get("instance_id") or ""); _rm = re.search(r"-R(\d+)$", _iid)
        if _rm and _un is not None and os.path.isdir(INST):
            for _p, _fm, _b in all_inst():
                if _fm.get("instance_id") == _iid or _fm.get("type_id") != tid: continue
                if _fm.get("unit_num") != _un: continue
                _om = re.search(r"-R(\d+)$", str(_fm.get("instance_id") or ""))
                if _om and _om.group(1) == _rm.group(1) and _fm.get("score_source_sha256") and _fm["score_source_sha256"] != str(_ss).strip():
                    raise SystemExit(f"mint {tid}: score pin differs from same-round {_fm['instance_id']} pin — both sides copy the round pin exactly, never re-run pdfscore (r12-1)")
    # queueR279 (PDF-ASSEMBLE r13-1/r13-3): caption_font pin was lead
    # procedure only — same-round sides could mint Helvetica vs
    # DejaVuSans and both seal, the exact v12 divergence; and a pin in
    # non-pdffonts form (DejaVu Sans) can never match the check.
    for src in (fill, fill.get("resolve") or {}):
        _cf = src.get("caption_font")
        if _cf is None: continue
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", str(_cf)):
            raise SystemExit(f"mint {tid}: caption_font {_cf!r} is not canonical pdffonts name form (no spaces, e.g. DejaVuSans) — the deliverable check compares pdffonts names exactly (r13-3)")
        # S9 fix: REG<n> regression rounds were skipped by -R(\d+)$; the
        # round key is (kind, n) so REG3 pairs with REG3, never with R3.
        _iid3 = str(fill.get("instance_id") or ""); _rm3 = re.search(r"-(R|REG)(\d+)$", _iid3, re.I)
        _un3 = src.get("unit_num", fill.get("unit_num"))
        if _rm3 and _un3 is not None and os.path.isdir(INST):
            for _p, _fm, _b in all_inst():
                if _fm.get("instance_id") == _iid3 or _fm.get("type_id") != tid: continue
                if _fm.get("unit_num") != _un3: continue
                _om3 = re.search(r"-(R|REG)(\d+)$", str(_fm.get("instance_id") or ""), re.I)
                if _om3 and (_om3.group(1).upper(), _om3.group(2)) == (_rm3.group(1).upper(), _rm3.group(2)) and _fm.get("caption_font") and _fm["caption_font"] != str(_cf):
                    raise SystemExit(f"mint {tid}: caption_font {str(_cf)!r} differs from same-round {_fm['instance_id']} pin {_fm['caption_font']!r} — both sides copy the round pin exactly (r13-1)")
    # watchdog1203 (r-1051/n-2182): ASSEMBLE R3 earned no star not because
    # the noema side was killed-then-resealed, but because the two sides
    # pinned the SAME source bytes in different hash forms — ravi 64-hex
    # sha256, noema 40-hex git blob, all 6 sources verified both ways
    # against the tree. Canonical source pin is the git blob (queueR229).
    # Same-round test mints (…-(ravi|noema)-R<n>, same type + unit) must
    # carry the identical (path, sha) source set as the side already
    # minted, or the round reads failed before it runs.
    _iid2 = str(fill.get("instance_id") or "")
    _rm2 = re.search(r"-(ravi|noema)-R(\d+)$", _iid2)
    if _rm2 and os.path.isdir(INST):
        def _srckey(srcs):
            # queueR310: per-side test registries (registry-test-<side>.json,
            # r-1230) differ by design — path side and content sha are not
            # round input; normalise both or the mirror mint always refuses
            # (U5T R4 shape: ravi pinned his copy, noema hers).
            out = []
            for x in (srcs or []):
                if not isinstance(x, dict): continue
                path, sha = str(x.get("path")), str(x.get("sha") or "")
                if re.search(r"registry-test-(ravi|noema)\.json$", path):
                    path = re.sub(r"registry-test-(ravi|noema)\.json$", "registry-test-<side>.json", path)
                    sha = "<per-side>"
                out.append((path, sha))
            return sorted(out)
        _mine, _unit = _srckey(fill.get("source")), fill.get("unit_num")
        if _unit is None: _unit = (fill.get("scope") or {}).get("unit")
        for _p, _fm, _b in all_inst():
            if _fm.get("instance_id") == _iid2 or _fm.get("type_id") != tid: continue
            _om2 = re.search(r"-(ravi|noema)-R(\d+)$", str(_fm.get("instance_id") or ""))
            if not _om2 or _om2.group(2) != _rm2.group(2) or _om2.group(1) == _rm2.group(1): continue
            _ounit = _fm.get("unit_num")
            if _ounit is None: _ounit = (_fm.get("scope") or {}).get("unit")
            if _unit is not None and _ounit is not None and _ounit != _unit: continue
            _theirs = _srckey(_fm.get("source"))
            if _theirs and _mine != _theirs:
                _diff = sorted({a for a, _ in _mine} ^ {a for a, _ in _theirs} |
                               {a for a, b in _mine if (a, b) not in _theirs})
                raise SystemExit(f"mint {tid}: source differs from same-round {_fm['instance_id']} at {_diff} — both sides copy the round source list exactly, never re-pin fresh shas (watchdog1203, ASSEMBLE R3)")
    # C143 vary-the-input: consecutive test rounds of one type must not
    # carry the same input identity; both sides of one round must match.
    # Identity is read off the merged record (type defaults + fill), the
    # same record input_sha is stamped from below — fill alone can lack
    # the scope the instance will carry.
    if os.path.isdir(INST):
        _rec = dict(tfm); _rec.update(fill)
        _existing = [fm for _p, fm, _b in all_inst()]
        check_same_round_input(tid, _rec, _existing)
        check_vary_input(tid, _rec, _existing)
    # n-2212/n-2213 (ASSET-PLAN R8): beat_ids minted off-by-one (B021..
    # against a compartment starting B022) sealed CLAIMABLE and only
    # refused at seal, on both sides (copy-mint carried it). Every minted
    # beat_id must appear as a whole token in its transcript source, at
    # mint. Transcript named by unit_transcript/transcript fill (or
    # resolve); path resolved as-is, cwd-relative, or plans-root-relative
    # (plans/ prefix stripped). Unresolvable transcript refuses: mint on a
    # synced tree, never seal unverifiable beat_ids.
    for src in (fill, fill.get("resolve") or {}):
        _bids = src.get("beat_ids")
        if _bids is None: continue
        _bids = [b.strip() for b in str(_bids).split(",")] if isinstance(_bids, str) else [str(b).strip() for b in _bids]
        _bids = [b for b in _bids if b]
        if not _bids: continue
        _tpath = src.get("unit_transcript") or src.get("transcript") or fill.get("unit_transcript") or fill.get("transcript")
        if not _tpath:
            raise SystemExit(f"mint {tid}: beat_ids {_bids} with no unit_transcript/transcript fill — name the transcript source so beat_ids verify at mint (n-2212)")
        _plans = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _cands = [str(_tpath), os.path.join(_plans, re.sub(r"^plans/", "", str(_tpath))),
                  os.path.join(os.path.dirname(_plans), str(_tpath))]
        _tfile = next((c for c in _cands if os.path.isfile(c)), None)
        if not _tfile:
            raise SystemExit(f"mint {tid}: transcript {_tpath} not found (tried {_cands}) — beat_ids unverifiable, mint on a synced tree (n-2212)")
        _ttext = open(_tfile, encoding="utf-8", errors="replace").read()
        _bad = [b for b in _bids if not re.search(r"(?<![A-Za-z0-9.])" + re.escape(b) + r"(?![A-Za-z0-9.])", _ttext)]
        if _bad:
            raise SystemExit(f"mint {tid}: beat_ids {_bad} do not appear as whole tokens in {_tpath} — off-by-one mint refuses here, not at seal (n-2212, ASSET-PLAN R8)")
    # A-138 (ASSEMBLE U6 REG1, r-1478/n-2384): segments_file from one
    # PDF-SEGMENT plan paired with pages_files built on another plan
    # (S3=P6,P7 vs pages S3=[P6], P7 in S4) sealed CLAIMABLE and only
    # refused at panel-map. When a fill names both, every pages doc's
    # panel_ids must equal its segment's panel ids in segments_file,
    # in order, at mint. Unresolvable files refuse: mint on a synced
    # tree, never seal an unverifiable chain.
    for src in (fill, fill.get("resolve") or {}):
        _segf, _pages = src.get("segments_file"), src.get("pages_files")
        if _segf is None or _pages is None: continue
        if isinstance(_pages, str):
            try: _pages = json.loads(_pages)
            except Exception: _pages = [x.strip() for x in _pages.split(",") if x.strip()]
        # queueR380 (watchdog0123 holes, mint-all reservoir): an empty
        # pages_files list chained to a segments_file verified nothing
        # and sealed CLAIMABLE; naming the chain with no pages is a
        # broken fill, refuse at mint.
        if not _pages:
            raise SystemExit(f"mint {tid}: segments_file {_segf} named with empty pages_files — pages chain unverifiable, mint the pages or drop the chain (A-138, queueR380)")
        _plans138 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        def _res138(x):
            cands = [str(x), os.path.join(_plans138, re.sub(r"^plans/", "", str(x))),
                     os.path.join(os.path.dirname(_plans138), str(x))]
            return next((c for c in cands if os.path.isfile(c)), None)
        _sf = _res138(_segf)
        if not _sf:
            raise SystemExit(f"mint {tid}: segments_file {_segf} not found — pages chain unverifiable, mint on a synced tree (A-138)")
        try: _segdoc = json.load(open(_sf))
        except Exception as _e:
            raise SystemExit(f"mint {tid}: segments_file {_segf} is not JSON ({_e}) (A-138)")
        _want = {}
        for _sg in (_segdoc.get("segments") or []):
            # queueR380: duplicate segment ids silently overwrote the
            # first plan row, so pages could chain to either reading.
            if _sg.get("id") in _want:
                raise SystemExit(f"mint {tid}: segments_file {_segf} has duplicate segment id {_sg.get('id')} — ambiguous plan, fix the segments file (A-138, queueR380)")
            _want[_sg.get("id")] = _sg.get("panel_ids") or [q.get("id") for q in (_sg.get("panels") or [])]
        for _pf in _pages:
            _pp = _res138(_pf)
            if not _pp:
                raise SystemExit(f"mint {tid}: pages_file {_pf} not found — pages chain unverifiable, mint on a synced tree (A-138)")
            try: _pdoc = json.load(open(_pp))
            except Exception as _e:
                raise SystemExit(f"mint {tid}: pages_file {_pf} is not JSON ({_e}) (A-138)")
            _sid, _got = _pdoc.get("segment"), _pdoc.get("panel_ids")
            if _sid not in _want or _got != _want[_sid]:
                raise SystemExit(f"mint {tid}: pages_file {_pf} segment {_sid} panel_ids {_got} != segments_file {_segf} segment {_sid} panels {_want.get(_sid)} — pages chained to a different segment plan refuse at mint, not at panel-map (A-138, r-1478)")
    # MINTGATE (Hadi 2026-12-17 01:24 audit "did you take any shortcuts?"):
    # three first-block test rounds were minted on inputs that could never
    # pass -- RAISE10 U10/U12 with no HADI_FEEDBACK, FRESH-CHECK/LEGIBILITY U6
    # on a DejaVuSans PDF LEGIBILITY bans, ASSEMBLE U6 REG1 mixing two segment
    # plans. A test mint refuses when (a) an input is absent with no named
    # producer in depends_on (feedback types need non-empty unit feedback),
    # (b) two segment plans in its input chain disagree, (c) a pinned input
    # PDF already uses a LEGIBILITY-banned font. core/jobs/mint_input_gate.py.
    # A-439: errors() is called for every run_kind; inside, only the
    # segment-derivation gate (f) binds production, the rest stays test-only.
    import mint_input_gate as _mig
    _merr = _mig.errors(tid, fill, root=".")
    if _merr:
        raise SystemExit(f"mint {tid}: input gate refused (MINTGATE) — " + " | ".join(_merr))
    # A-52 (ASSET-ADOPT U7T R6 BLOCKED both sides, Context idle 6 wakes):
    # the type's step-2 evidence check (evidence cites asset_path verbatim,
    # evidence_sha recomputed, asset present, no duplicate registry entry)
    # ran only after claim. Dry-run it at mint for any fill naming
    # evidence_path + asset_path: bad evidence refuses here, never seals
    # CLAIMABLE to BLOCK on a lane. Paths resolve as-is, plans-root-relative
    # (plans/ prefix stripped), or polish-relative; unresolvable refuses —
    # mint on a synced tree, never seal unverifiable evidence.
    _ev, _asset = fill.get("evidence_path"), fill.get("asset_path")
    if _ev and _asset:
        _plans = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        def _resolve(p):
            for c in (str(p), os.path.join(_plans, re.sub(r"^plans/", "", str(p))),
                      os.path.join(os.path.dirname(_plans), str(p))):
                if os.path.isfile(c): return c
            return None
        _evf, _af = _resolve(_ev), _resolve(_asset)
        if not _evf:
            raise SystemExit(f"mint {tid}: evidence_path {_ev} not found on this tree — evidence unverifiable at mint (A-52); sync or fix the fill")
        if not _af:
            raise SystemExit(f"mint {tid}: asset_path {_asset} not found on this tree — asset must be live before adoption mints (A-52)")
        import hashlib as _hev
        _evsha = str(fill.get("evidence_sha") or "")
        if re.fullmatch(r"[0-9a-f]{64}", _evsha) and _hev.sha256(open(_evf, "rb").read()).hexdigest() != _evsha:
            raise SystemExit(f"mint {tid}: evidence_sha does not recompute from {_ev} — refill from the evidence bytes (A-52)")
        if str(_asset) not in open(_evf, encoding="utf-8", errors="replace").read():
            raise SystemExit(f"mint {tid}: evidence {_ev} does not cite asset_path {_asset} verbatim (basename only refuses) — fix the evidence file or pick another input (A-52, U7T R6 BLOCKED both sides)")
        _pdfsha = str(fill.get("pdf_sha") or "")
        if fill.get("pdf_path") == _asset and re.fullmatch(r"[0-9a-f]{64}", _pdfsha) \
                and _hev.sha256(open(_af, "rb").read()).hexdigest() != _pdfsha:
            raise SystemExit(f"mint {tid}: pdf_sha does not recompute from asset_path {_asset} — refill from the asset bytes (A-52)")
        _regf = _resolve(fill.get("registry_file")) if fill.get("registry_file") else None
        if _regf and fill.get("plan_row"):
            try: _entries = json.load(open(_regf)).get("entries") or []
            except Exception: _entries = []
            _dup = [e.get("id") for e in _entries if isinstance(e, dict)
                    and (e.get("id") == fill["plan_row"] or e.get("asset_path") == _asset)]
            if _dup:
                raise SystemExit(f"mint {tid}: registry {fill['registry_file']} already carries {_dup} for plan_row/asset_path — duplicate adoption refuses at mint (A-52)")
    if tfm.get("subgroup", "").startswith("containers") is False and tfm.get("kind") == "atomic" and not (fill.get("target_paths") or fill.get("may_create_paths")) and any(f.endswith(".json") for f in fill["target_files"]):
        raise SystemExit(f"mint {tid}: JSON target without target_paths/may_create_paths")
    # queueR302 (r-1208/r-1211): production mint of an ungraduated type
    # sealed CLAIMABLE-but-unpickable (ASSET-ADOPT U1-U5 both sides; picker
    # skips ungraduated production, lanes report picked-none). Mint it
    # HELD naming graduation instead of refusing: the board shows the gap,
    # readiness cannot flip it CLAIMABLE, and graduation + reactivate is
    # the named release. Ledger unreadable = fail closed (HELD).
    if fill.get("run_kind") == "production" and not fill.get("held_on"):
        # TLDR-0022a: graduated is a VERSION fact, not only a type fact.
        # PDF-ASSEMBLE graduated at v12, type bumped to v13, and this gate
        # (type-only) minted U6/U11 PROD CLAIMABLE at v13 while lane_wake
        # correctly refused them (pinned != graduated version): the same
        # CLAIMABLE-but-unpickable class queueR302 closed, one dimension on.
        _grad = graduated_versions()   # {type: graduated version or None}
        _gv = _grad.get(tid)
        if tid not in _grad or _gv is None or str(tfm.get("version", 1)) != _gv:
            # queueR303 (r-1213 item 5, Ravi proposal accepted): a visible
            # exception beats silent picker skips. production_exception must
            # name a DESIGN_LOG row AND both leads; anything else is not an
            # exception and the instance mints HELD naming why.
            _exc = str(fill.get("production_exception") or "")
            if re.search(r"\bD\d+\b", _exc) and re.search(r"\bravi\b", _exc, re.I) \
                    and re.search(r"\bnoema\b", _exc, re.I):
                pass  # exception in the object; picker may claim it
            elif _exc:
                fill = dict(fill, held_on=f"{tid} not graduated and production_exception "
                            f"{_exc!r} names no DESIGN_LOG row + both leads (r-1213) — held")
            elif tid in _grad:
                fill = dict(fill, held_on=f"{tid} not graduated at v{tfm.get('version', 1)} "
                            f"(star ledger graduated v{_gv}; post-graduation bump unproven) — production "
                            "instance held until that version is proven, then released by readiness (TLDR-0022a)")
            else:
                fill = dict(fill, held_on=f"{tid} not graduated (star ledger) — production "
                            "instance held until graduation, then released by readiness (r-1208, MAIN-1945p)")
            fill = dict(fill, release_when=f"graduated:{tid}")  # MAIN-1945p auto-release at graduation
    fm = dict(tfm)
    fm.update(fill)
    # A-282 (LEGIBILITY U2 CAL7 REJECTED 08:42Z; A-215/A-222/A-242 same
    # fault): a clone/copy fill carried the template's embedded type snapshot
    # (version 13, estimated_minutes 10) over the current type file, while
    # type_version pinned current (16) -- the instance ran v16 checks under a
    # v13 snapshot and cross-review rejected the skew after the run. Type-owned
    # keys always come from the CURRENT type file, never the fill; only
    # declared instance_fill, instance placeholders, and the resolved
    # deliverables/review_method may arrive in a fill.
    _inst_keys = {"instance_id", "type_version", "lifecycle", "held_on",
                  "may_create_paths", "depends_on_instances", "parent_instance",
                  "redo_of", "deadline", "claimed_by", "claimed_at", "done_at",
                  "own_minutes", "attempts", "deliverables", "review_method",
                  "objective", "source", "scope", "target_files", "target_paths"}
    for _k, _v in tfm.items():
        if _k not in declared and _k not in _inst_keys:
            fm[_k] = _v
    fm["type_version"] = tfm.get("version", 1)
    fm["input_sha"] = input_sha_of(fm)  # C143: round input identity, checked at next round mint
    # C446/A-483 right-first-time (Hadi 2026-12-17 16:56 + 14:52): stamp the
    # flaw condition that deleted this type's last flawed batch as named
    # flaw_checks (explicit none-recorded when none); readiness/reactivate
    # and batch_gate rule 42 refuse CLAIMABLE while right_first_time.errors
    # is non-empty (inputs exist+pin-pass, one owner/lane, critique >=2,
    # flaw check carried).
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import right_first_time as _rft
    _rft.stamp(fm)
    # TLDR-2016b (Noema pass2 FLAGGED x4 pairs, D19): skill pin landed only
    # at claim, so a PENDING pair carried no equal non-empty skill_sha and
    # pass 2 refused it; delete+remint reproduced the flaw (clone_mint
    # strips skill_sha, mint never re-pinned). Pin the convention skill at
    # mint, both copies identically; claim re-pins the same craft (D18).
    _skill = convention_skill(fm)
    if _skill: fm["skill_path"], fm["skill_sha"] = _skill
    else: fm.pop("skill_path", None); fm.pop("skill_sha", None)
    # MINTCRIT (Hadi 2026-12-17 01:30 "every minted job ... iterated twice ... create once, then
    # iterate"): a minted job carries critique passes; readiness keeps it off CLAIMABLE until
    # >=2 passes (right_first_time, production included since 18:10). Production stamps the
    # same critique/minted_by as test so lane_wake can offer its passes (Ravi 2026-12-19).
    if str(fm.get("run_kind") or "").strip() in ("test", "production"):
        fm.setdefault("critique", [])
        # n-3095 action 4 (Noema, agreed): minted_by = the PHYSICAL minter of
        # this copy, so pass2 ownership matches who actually minted (proof:
        # PDF-SEG-CONTEXT-U11S2-noema-REG19 minted_by ravi -> pass2 Noema's,
        # A-1223; side != minter). SZ_AUTHOR is who is running this mint and
        # wins over a fill's minted_by (a clone fill can carry the template
        # minter); an explicit fill minted_by is the declaration when no
        # SZ_AUTHOR is set (batch fills stamp the physical minter on both
        # copies); writer/side are legacy last resorts only.
        _phys = next((c for c in (str(os.environ.get("SZ_AUTHOR") or "").strip().lower(),
                                  str(fill.get("minted_by") or "").strip().lower(),
                                  str(fill.get("writer") or "").strip().lower(),
                                  str(fm.get("side") or "").strip().lower())
                      if c in ("ravi", "noema")), "")
        fm["minted_by"] = _phys
    fm.setdefault("attempts", 0)
    est = tfm.get("estimated_minutes", 10); b = bucket(est)
    fm["size_bucket"], fm["kill_at_minutes"] = b, 2 * b
    fm["lifecycle"] = "PLANNED"
    move(fm, "HELD" if fill.get("held_on") else "PENDING", "minted", via_pending=True, held_on=fill.get("held_on") or "")
    # C43/C38/C32 mint stamps (2026-12-18 reservoir diagnosis): audit requires
    # claimed_by/maker_run id strings, claimed_at/held_since/done_at ISO-or-empty,
    # own_minutes empty-or-number, held_minutes int, hadi_verdict bool on every
    # open test round, but mint stamped none of them and move() pops held_since
    # on PENDING -- a fresh mint from a clean fill (OPS-LANE-WAKEUP-ravi-R10,
    # OPS-LANE-RESPOND-ravi-R14) audited C43 p0, so pass 2 could never record
    # clean and the fill never became CLAIMABLE. Clone fills carrying the
    # template stamps masked it. Stamp the empty defaults at mint, after move.
    for _k, _v in (("claimed_by", ""), ("maker_run", ""), ("claimed_at", ""),
                   ("held_since", ""), ("done_at", ""), ("own_minutes", ""),
                   ("held_minutes", 0), ("hadi_verdict", False)):
        if not isinstance(fm.get(_k), type(_v)) or fm.get(_k) is None:
            fm[_k] = _v
    iid = fill.get("instance_id") or f"{tid}-{fill.get('scope',{}).get('unit','x')}-{now().strftime('%H%M%S')}"
    fm["instance_id"] = iid
    p = inst_path(iid)
    if os.path.exists(p): raise SystemExit(f"{iid} exists")      # before resolve: sidecars never overwrite a live instance's
    # wake2308 (orphan PDF-SEG-DRAFT-U6S1-noema-R2 SUBMITTED beside DONE
    # case-twin r2): an id differing from a live instance only by case is
    # the same job minted twice — refuse it; a real new round takes a new
    # round suffix, never a case flip.
    if os.path.isdir(INST):
        twins = [f[:-3] for f in os.listdir(INST)
                 if f.endswith(".md") and f[:-3] != iid and f[:-3].casefold() == iid.casefold()]
        if twins: raise SystemExit(f"mint {tid}: instance_id {iid} is a case-twin of existing {twins} — same job, use the existing instance or a new round suffix")
    try:
        resolve_placeholders(tid, fm, fill.get("resolve", {}), fill)
    except SystemExit:
        shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True); raise   # no orphan sidecars
    # MINTGATE layer (Hadi 2026-12-15 23:57 contract; 01:24 audit found
    # hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md): a worker-role
    # type's own submit note is rewritten to <iid>.files/submit.md in every
    # instance field, then any worker target left under plans/hq/inbox_*
    # refuses. Lead-role types keep their inbox notes.
    import mint_input_gate as _mig2
    _lane = str(tfm.get("default_lane") or "")
    _mig2.remap_submit(fm, _lane)
    _lerr = _mig2.inbox_target_errors(fm, _lane)
    if _lerr:
        shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
        raise SystemExit(f"mint {tid}: " + " | ".join(_lerr))
    # queueR207 (U9S2P5/P6 BLOCKED, r-1015): hq_note check named
    # plans/hq/ravi/<id>-submit.md while target_files named
    # plans/hq/inbox_ravi/... — seal impossible, found only after claim.
    # Every submit-note path a deliverable check reads must be a target.
    for d in fm.get("deliverables") or []:
        if isinstance(d, dict) and d.get("input"): continue   # MINTGATE: an input gate reads ANOTHER instance's note (RAISE10 legibility_note); it is never this worker's target
        for note in re.findall(r"plans/hq/[\w.-]+/[\w.-]+-submit\.md", str(d.get("check") or "")):
            if note not in (fm.get("target_files") or []):
                shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
                raise SystemExit(f"mint {tid}: deliverable check reads submit note {note} not in target_files {fm.get('target_files')} — check/target inbox mismatch seals never (queueR207)")
    # queueR273 (LEGIBILITY U10 noema R1 BLOCKED queueR272): a deliverable
    # check read plans/job_instances/<id>.files/panel_ids.txt, never minted
    # and not in target_files — seal impossible, found only after claim.
    # Every plans/... path a check names must be a target, a source, a
    # prefix of one (glob renders), or already on disk (checker scripts).
    _known = list(fm.get("target_files") or []) + [str(x.get("path")) for x in fm.get("source") or [] if isinstance(x, dict)] + [str(d.get("path")) for d in fm.get("deliverables") or []]
    # S1MINT-1555: a check may name a future file a depends_on producer
    # will write (PDF-APPLY verdict_ref = PDF-STAMP80's HADI_FEEDBACK
    # target, HELD until that stamp DONE) — named producer, not unminted.
    for _dep in fm.get("depends_on_instances") or []:
        _dp = os.path.join(INST, f"{_dep}.md")
        if os.path.isfile(_dp):
            try:
                _known += [str(x) for x in (read(_dp)[0].get("target_files") or [])]
                _known += [str(x) for x in (read(_dp)[0].get("may_create_paths") or [])]
            except Exception:
                pass
    for d in fm.get("deliverables") or []:
        for tok in re.findall(r"plans/[\w./-]+", str(d.get("check") or "")):
            tok = tok.rstrip(".")
            if tok in _known or any(k.startswith(tok) for k in _known): continue
            if os.path.exists(tok) or os.path.exists(os.path.join(os.path.dirname(os.path.dirname(INST)), tok)) or os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", tok)): continue
            shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
            raise SystemExit(f"mint {tid}: deliverable check reads {tok} — not in target_files, not a source, not on disk; mint the file or fix the check (queueR273, LEGIBILITY R1 panel_ids)")
    # C313/A-1237 mint-time shell-parse: every filled deliverable check
    # must parse under bash -n before the mint exists, any type/run_kind
    # (mint_audit_refusals binds only PDF test rounds and never carried
    # C70). REG11 check 2 apostrophe-in-panel-text sealed CLAIMABLE and
    # BLOCKED a finished draft at seal (exit 2, other checks exit 0).
    # Refuse here naming the exact command; batch_gate rule 45 +
    # right_first_time (readiness/reactivate, rule 42) bind hand/batch
    # mints and CLAIMABLE flips that bypass jobs.mint.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import right_first_time as _rft_sp
    _sperr = _rft_sp.deliverable_check_errors(fm)
    if _sperr:
        shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
        raise SystemExit(f"mint {tid}: shell-parse gate refused (C313/A-1237) -- " + " | ".join(_sperr))
    _aerr = mint_audit_refusals(iid, fm) + self_id_refusals(iid, fm)
    if _aerr:
        shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
        raise SystemExit(f"mint {tid}: audit gate refused (UNBLOCK-2210) — " + " | ".join(_aerr))
    # A-882: a remint supersedes flagged PENDING copies of the same slot at
    # lower rounds — auto-invalidate them in this mint (and its commit, via
    # mint_files) so dead jobs stop collecting pass-3/4 re-flags; a mint
    # note claiming a deletion must name a copy that is absent, already
    # invalidated, or in that superseded set.
    _existing = [f for _p, f, _b in all_inst()] if os.path.isdir(INST) else []
    _superseded = superseded_flagged_pending(tid, iid, _existing)
    _derr = deletion_claim_refusals(fill, _existing, set(_superseded))
    if _derr:
        shutil.rmtree(os.path.join(INST, f"{iid}.files"), ignore_errors=True)
        raise SystemExit(f"mint {tid}: " + " | ".join(_derr))
    if _superseded: fm["superseded_invalidated"] = _superseded
    write(p, fm, body)
    for _old in _superseded:
        _ofm, _obody = read(inst_path(_old))
        move(_ofm, "INVALIDATED", f"superseded by remint {iid} (A-882 flagged PENDING)",
             via_invalidate=True)
        write(inst_path(_old), _ofm, _obody)
    return iid


# UNBLOCK-2210 (Hadi 2026-12-17 22:08 "solve the blockers"): ~40 open test
# copies sat HELD/PENDING on record faults the critique audit already flags
# (C51 no skill pin, C9 stale type version, C46 unpinned source, C15 bad
# run_kind, C2/C5 dead or missing producer). Right first time: a PDF-chain
# test round with any of these faults is refused at mint, never minted to be
# repaired later.
# UNBLOCK-2210b (OPS-LANE-RESPOND-ravi-R11 / noema-R11 BLOCKED: deliverable
# named TEST-OPS-LANE-RESPOND-ravi-R8-resp.md): a deliverable/target/response
# path naming another instance of the SAME type is a cloned fill; refused.
def self_id_refusals(iid, fm):
    t = str(fm.get("type_id") or "")
    if not t: return []
    blob = json.dumps({k: fm.get(k) for k in ("deliverables", "target_files", "target_paths", "response_file", "may_create_paths")})
    bad = sorted({m for m in re.findall(re.escape(t) + r"-(?:[A-Z][A-Za-z0-9]*-)?(?:ravi|noema)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", blob)
                  if not (m == iid or m.startswith(iid + "-") and not re.match(r"-R\d", m[len(iid):]))})
    return [f"names other instance {b} (own id {iid})" for b in bad]

MINT_AUDIT_CODES = ("C51", "C9", "C46", "C15", "C2", "C5", "C17", "C74", "C75")
def mint_audit_refusals(iid, fm):
    try:
        import mint_critique as _mc
    except Exception:
        return []
    # C75 (A-1528/A-1535): a thirteen-arrow panel mint with counted []
    # (or phantom overlay targets) is refused at mint for production too,
    # not only test rounds; other codes keep the test-only scope.
    _prod75 = (str(fm.get("run_kind") or "").strip() != "test"
               and fm.get("type_id") == "PDF-PANEL-IMAGE")
    if fm.get("type_id") not in _mc.PDF_TYPES:
        return []
    if str(fm.get("run_kind") or "").strip() != "test" and not _prod75:
        return []
    _fm = dict(fm); _fm["instance_id"] = iid
    try:
        tv = {fm.get("type_id"): _mc.type_version(fm.get("type_id"))}
        found = _mc.audit(iid, _fm, {iid: _fm}, tv)
    except Exception as e:
        return [f"audit crashed: {e!r}"]
    codes = ("C75",) if _prod75 else MINT_AUDIT_CODES
    return [f"{c}:{t}" for c, t, *_ in found if c in codes]


# MINT-0005 (Hadi 2026-12-17 00:05, root cause): mint wrote the instance
# file locally and nothing committed it; a mint worker held ~28 instances
# for ~30 min (23:31 -> 00:02) so lanes saw none. The CLI mint now queues
# its own jobcommit (rowless, id MINT-<iid>) with the instance, its .files
# sidecars and the fill when it lives under plans/. Queue failure exits
# nonzero so the minter sees it. Gate: core/jobs/unlanded_mints.py.
def mint_files(iid, fill_path=None):
    files = [inst_path(iid)]
    # A-882: superseded flagged PENDING copies this mint auto-invalidated
    # ride the same commit, or the invalidation never lands.
    try:
        for _old in read(inst_path(iid))[0].get("superseded_invalidated") or []:
            if os.path.exists(inst_path(_old)): files.append(inst_path(_old))
    except (Exception, SystemExit):  # read() raises SystemExit on bad front matter
        pass
    sd = os.path.join(INST, f"{iid}.files")
    if os.path.isdir(sd):
        for r, _, fs in os.walk(sd):
            files += [os.path.join(r, f) for f in sorted(fs)]
    if fill_path:
        ap_ = os.path.abspath(fill_path); root = os.path.abspath("plans") + os.sep
        if ap_.startswith(root): files.append(os.path.relpath(ap_))
    return files

def mint_commit(iid, fill, fill_path=None):
    side = str(fill.get("side") or "ravi")
    side = side if side in ("ravi", "noema") else "ravi"
    jc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "context", "jobcommit.py")
    cmd = ["python3", os.path.normpath(jc), f"MINT-{iid}", f"mint {fill.get('type_id') or ''} {iid}".strip(),
           "--files", *mint_files(iid, fill_path), "--author", side]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(f"MINT-COMMIT {'QUEUED' if r.returncode == 0 else 'FAILED exit %d' % r.returncode} MINT-{iid} " + (out[-1] if out else ""))
    return 0 if r.returncode in (0, 4) else r.returncode   # 4 = duplicate id: already queued

# ENG-COMMIT (Hadi 2026-12-17 00:05-00:08, same root cause as MINT-0005): every
# CLI path that changes an instance's lifecycle (readiness PENDING->CLAIMABLE,
# claim, state, seal, review incl. the -R remint, review-claim, kill-scan,
# reactivate, invalidate) wrote the file locally and nothing committed it, so
# lanes on the other VM never saw the job claimable/claimed/done. The CLI now
# snapshots job_instances/*.md content before and after the command and queues
# ONE jobcommit (rowless, id ENG-<cmd>-<HHMMSS><pid>) with exactly the files whose
# content changed or appeared. Library callers (lane_wake claim/mint-on-claim,
# review_deadline, side_review) keep their own commits and are not touched, so
# nothing is double-committed. Opt out: --no-commit or SZ_MINT_NO_COMMIT=1.
ENG_COMMIT_CMDS = ("readiness", "claim", "state", "seal", "review", "review-claim",
                   "kill-scan", "reactivate", "unkill", "invalidate", "cancel", "critique", "step")

def inst_snapshot(inst_dir=None):
    import hashlib
    d = inst_dir or INST; out = {}
    try: names = os.listdir(d)
    except OSError: return out
    for n in names:
        if not n.endswith(".md"): continue
        fp = os.path.join(d, n)
        try:
            with open(fp, "rb") as fh: out[fp] = hashlib.sha1(fh.read()).hexdigest()
        except OSError: pass
    return out

def snapshot_changed(before, after):
    return sorted(p for p, h in after.items() if before.get(p) != h)

def eng_author(paths, env=None):
    env = os.environ if env is None else env
    a = env.get("SZ_AUTHOR", "")
    if a in ("ravi", "noema"): return a
    sides = set()
    for p in paths:
        try: sides.add(str((read(p)[0] or {}).get("side") or ""))
        except (Exception, SystemExit): sides.add("")
    return sides.pop() if len(sides) == 1 and sides <= {"ravi", "noema"} else "ravi"

def eng_commit(cmd, paths, runner=subprocess.run, stamp=None):
    if not paths: return 0
    jc = os.environ.get("SZ_JOBCOMMIT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "context", "jobcommit.py")
    stamp = stamp or (dt.datetime.now().strftime("%H%M%S") + "%02d" % (os.getpid() % 100))
    jid = f"ENG-{cmd}-{stamp}"
    ids = [os.path.basename(p)[:-3] for p in paths]
    what = f"engine {cmd}: {', '.join(ids[:6])}" + (f" +{len(ids)-6} more" if len(ids) > 6 else "")
    r = runner(["python3", os.path.normpath(jc), jid, what, "--files", *paths, "--author", eng_author(paths)],
               capture_output=True, text=True)
    out = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
    print(f"ENG-COMMIT {'QUEUED' if r.returncode in (0, 4) else 'FAILED exit %d' % r.returncode} {jid} "
          f"{len(paths)} file(s) " + (out[-1] if out else ""), file=sys.stderr)
    return 0 if r.returncode in (0, 4) else r.returncode

# ---------- readiness ----------
DEAD_OR_STUCK = {"ESCALATED", "REJECTED", "INVALIDATED", "CANCELLED", "KILLED", "FAILED", "CONDENSED"}

def _chain_wait(d, fms, st, root="."):
    """MAIN-0440 (pipe10 engine fix ENG-CHAINWAIT-0440): True when producer d is HELD only for an
    input reason that is still moving: every not-done dep of d exists and is live (not escalated/dead),
    and every missing source of d is a target file of one of d's deps (it will be produced). Such a
    producer is a normal chain wait, never a strike. A producer held on a manual/non-input reason, an
    empty held_on, a dead/escalated dep or a source nothing produces is a real stall and still strikes."""
    fm = fms.get(d)
    if not fm or fm.get("lifecycle") != "HELD": return False
    held_text = str(fm.get("held_on") or "")
    held = {x.strip() for x in held_text.split(",") if x.strip()}
    deps = fm.get("depends_on_instances") or []
    srcs = [x.get("path", "") for x in fm.get("source") or [] if isinstance(x, dict)]
    if not held: return False
    if not held <= (set(deps) | set(srcs)):
        # FINAL100U6-0444: a held_on naming a live not-done dep plus a re-pin
        # instruction ("PDF-STAMP80-U6-ravi-R4 DONE same side, then re-pin...")
        # is a chain wait, not a manual stall; the dep-liveness and
        # source-producer checks below still decide. A held_on naming no live
        # dep stays a manual hold and strikes.
        live = [x for x in deps if st.get(x) not in ("DONE", "LANDED", "CONDENSED")]
        if not any(re.search(r"(?<![A-Za-z0-9-])" + re.escape(x) + r"(?![A-Za-z0-9-])", held_text)
                   for x in live):
            return False          # manual / non-input hold
    produced = {t for x in deps for t in ((fms.get(x) or {}).get("target_files") or [])}
    for x in deps:
        if st.get(x) in ("DONE", "LANDED", "CONDENSED"): continue
        if x not in st or st.get(x) in DEAD_OR_STUCK: return False
    for sp in srcs:
        if not os.path.exists(os.path.join(root, sp)) and sp not in produced: return False
    return True

# MAIN-1945p (Hadi 2026-12-16 19:40: "start creating production level minting
# jobs so that as your graduations jobs are graduating, they can start to pick
# up on them"): production is pre-minted HELD while its type is in testing,
# carrying release_when: graduated:<TYPE>. The legacy r-1208 held_on
# "<TYPE> not graduated" form is read as the same condition, so both sides'
# older pre-mints release without editing the other side's files. Release
# runs at the top of readiness (every lane wake): graduated in the star
# ledger + no active production hold (C173) + instance pinned at the type's
# current version -> HELD->PENDING, then readiness's input check decides
# CLAIMABLE or HELD-on-inputs in the same pass. A stale pin stays HELD with a
# remint note (never runs an old version as production). Ledger or type
# unreadable = stay HELD (fail closed).
def graduated_versions():
    """{type: graduated version str or None} from the star ledger; the
    version the last star (confirmation) round ran, mirroring
    lane_wake._graduated_version (the picker refuses production pinned at
    any other version). Graduated with no derivable version = None, and
    callers fail closed. Unreadable ledger = {} (fail closed)."""
    for _cand in (os.environ.get("SZ_STAR_LEDGER"),
                  os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
                      os.path.abspath(__file__)))), "job_types", "_plan_jobs", "star_ledger.json"),
                  "plans/job_types/_plan_jobs/star_ledger.json"):
        if _cand and os.path.exists(_cand):
            try:
                out = {}
                for j in json.load(open(_cand)).get("jobs") or []:
                    if not j.get("graduated"):
                        continue
                    runs = {r.get("instance"): str(r.get("version")) for r in j.get("runs") or []}
                    v = None
                    mixed = False
                    for r in reversed([r for r in j.get("rounds") or [] if r.get("result") == "star"]):
                        vers = {runs[i] for i in (r.get("ravi"), r.get("noema")) if i in runs}
                        if len(vers) == 1:
                            v = vers.pop(); break
                        if vers:
                            mixed = True; break   # two versions proves neither: fail closed
                    if v is None and not mixed:
                        stars = j.get("stars") or []
                        v = str(stars[-1]["version_ravi"]) if stars and stars[-1].get("version_ravi") else None
                    out[j["type"]] = v
                return out
            except Exception:
                return {}
    return {}

def graduated_set():
    return set(graduated_versions())

def release_condition(fm):
    """The type a HELD production instance waits to graduate, or None."""
    rw = str(fm.get("release_when") or "").strip()
    m = re.fullmatch(r"graduated:([A-Z0-9][A-Z0-9-]*)", rw)
    if m: return m.group(1)
    if fm.get("run_kind") == "production" and fm.get("type_id") and \
            str(fm.get("held_on") or "").startswith(f"{fm['type_id']} not graduated"):
        return fm["type_id"]
    return None

LAST_RELEASED = []   # MAIN-1945p: ids the last release_graduated() flipped, for the caller's commit

def release_graduated(grad=None, holds=None, insts=None):
    global LAST_RELEASED
    # TLDR-0022a: grad is {type: graduated version} (a bare set from older
    # callers/plants means version unknown, legacy current-version check).
    if grad is None: grad = graduated_versions()
    if holds is None:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import production_holds; holds = production_holds.load()
        except Exception as e:
            holds = {"__broken__": str(e)}
    out = []
    for p, fm, body in (insts if insts is not None else list(all_inst())):
        if fm.get("lifecycle") != "HELD" or fm.get("run_kind") != "production": continue
        t = release_condition(fm)
        if not t or t not in grad or t in holds or "__broken__" in holds: continue
        try:
            cur = read(type_path(fm["type_id"]))[0].get("version")
        except (SystemExit, Exception):
            continue
        gv = grad.get(t) if isinstance(grad, dict) else None
        if isinstance(grad, dict) and (gv is None or str(fm.get("type_version")) != gv
                                       or str(cur) != gv):
            # TLDR-0022a: pin == current is not enough (ASSEMBLE pin v13 ==
            # current v13, graduated v12): releasing that mints the
            # CLAIMABLE-but-unpickable state lane_wake then skips. Release
            # only when pin, current and graduated version all agree.
            note = (f"{t} not graduated at the pinned/current version (pin v{fm.get('type_version')}, "
                    f"type current v{cur}, star ledger graduated v{gv}; post-graduation bump "
                    f"unproven) — held until the pinned version is proven or reminted at the "
                    f"graduated version (TLDR-0022a)")
            if fm.get("held_on") != note:
                fm["held_on"] = note; write(p, fm, body)
            continue
        if str(fm.get("type_version")) != str(cur):
            note = f"{t} graduated at v{cur}; instance pinned v{fm.get('type_version')} - remint at v{cur}, never run the old pin as production (MAIN-1945p)"
            if fm.get("held_on") != note:
                fm["held_on"] = note; write(p, fm, body)
            continue
        fm["held_on"] = ""; fm["release_when"] = ""
        move(fm, "PENDING", f"released: {t} graduated (MAIN-1945p)", via_pending=True); write(p, fm, body)
        out.append(fm["instance_id"])
    LAST_RELEASED = list(out)
    return out

_PROSE_HOLD_RE = None
def prose_hold_reason(fm):
    """A-1555 (Context 2101): R59 minted with the hold only in prose --
    objective 'HELD after critique: U9 PDF build paused...' and critique
    'HELD next on U9 sketch pause, not claimable', held_on empty -- so
    readiness released both copies CLAIMABLE 21:02:50, Context claimed
    21:03:22, hold landed 21:04:37, wake burned. A prose hold is a hold:
    readiness must not release it and the picker must not offer it.
    Scans objective + critique notes only (never the type body)."""
    global _PROSE_HOLD_RE
    if _PROSE_HOLD_RE is None:
        import re as _re
        _PROSE_HOLD_RE = _re.compile(r"HELD after critique|HELD next on|not claimable", _re.I)
    texts=[str(fm.get("objective") or "")]
    for c in fm.get("critique") or []:
        if isinstance(c, dict): texts.append(str(c.get("note") or ""))
    for x in texts:
        m=_PROSE_HOLD_RE.search(x)
        if m: return x[max(0,m.start()):m.start()+120].strip()
    return ""

def readiness(root="."):
    _all = list(all_inst())
    release_graduated(insts=_all)   # MAIN-1945p: one read pass; released fms are mutated in place, the loop below sees PENDING
    st = {fm["instance_id"]: fm.get("lifecycle") for _, fm, _ in _all}
    fms = {fm["instance_id"]: fm for _, fm, _ in _all}
    out = []
    for p, fm, body in _all:
        if fm.get("lifecycle") not in ("PENDING", "HELD"): continue
        deps = fm.get("depends_on_instances") or []
        missing = [d for d in deps if st.get(d) not in ("DONE", "LANDED", "CONDENSED")]
        srcs = [s for s in fm.get("source") or [] if isinstance(s, dict) and not os.path.exists(os.path.join(root, s.get("path", "")))]
        if missing or srcs:
            prod_held = [d for d in missing if st.get(d) == "HELD" and not _chain_wait(d, fms, st, root)
                         and d not in (fm.get("rehold_ack") or [])]  # BACKLOG-W2: reheld disposition, same producers never re-strike
            if prod_held and fm["lifecycle"] == "HELD":
                fm["chain_strikes"] = fm.get("chain_strikes", 0) + 1
                if fm["chain_strikes"] >= 2:
                    move(fm, "ESCALATED", "producer held twice: " + ",".join(prod_held), via_escalate=True); write(p, fm, body); continue
                write(p, fm, body)
            if fm["lifecycle"] == "PENDING":
                move(fm, "HELD", "waiting " + ",".join(missing + [s["path"] for s in srcs]),
                     held_on=",".join(missing + [s["path"] for s in srcs])); write(p, fm, body)
            continue
        # wake2323 (Context 2320 F2): a HELD whose held_on names something
        # other than its input deps/sources (unit-of-five cap, manual hold)
        # must NOT auto-unlock when inputs happen to be ready; only the
        # holder releases it. Readiness-set held_on is exactly the
        # comma-joined missing deps/source paths, so those still unlock.
        held = str(fm.get("held_on") or "").strip()
        input_names = set(deps) | {x["path"] for x in fm.get("source") or [] if isinstance(x, dict)}
        # queueR111 (wake2328 plants): comma parts are stripped (a
        # readiness-set "A, B" must still unlock); a PENDING minted with
        # a non-input held_on (cap) moves HELD, never CLAIMABLE; a HELD
        # with empty held_on is a manual hold of unknown reason and
        # stays HELD until its holder releases it.
        held_parts = {x.strip() for x in held.split(",") if x.strip()}
        if held and not held_parts <= input_names:
            if fm["lifecycle"] == "PENDING":
                move(fm, "HELD", "held_on non-input: " + held, held_on=held); write(p, fm, body)
            continue
        if fm["lifecycle"] == "HELD" and not held:
            continue
        _ph = prose_hold_reason(fm)
        if _ph:  # A-1555: prose hold, held_on empty -- never CLAIMABLE
            if fm["lifecycle"] == "PENDING":
                move(fm, "HELD", "prose hold: " + _ph, held_on=_ph); write(p, fm, body)
            continue
        if not critique_gate_ok(fm):
            # MINTCRIT gate (Hadi 01:30): inputs ready but <2 critique passes -> stays PENDING/HELD;
            # lane_wake offers it as a CRITIQUE job to an idle non-minting lane (Hadi 01:31).
            continue
        if "flaw_checks" not in fm:
            # Pre-gate mint: stamp deterministically from the registry, as
            # mint now does; the check below still binds every condition.
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import right_first_time as _rft
            _rft.stamp(fm)
        if right_first_time_errs(fm, root):
            # C446/A-483: inputs/one-owner/critique/flaw-check not all proven
            # -> stays PENDING/HELD, never CLAIMABLE garbage to fix later.
            continue
        if best_output_errs(fm):
            # C452/A-615: unit-PDF mint on a provably stale draft (older/
            # worse than _best_drafts.json best-so-far) stays PENDING/HELD;
            # remint on the best draft. Unprovable cases never block.
            continue
        fm["held_on"] = ""; move(fm, "CLAIMABLE", "inputs ready", via_readiness=True); write(p, fm, body); out.append(fm["instance_id"])
    return out

def critique_gate_ok(fm):
    """Critique pre-check for readiness/claim. Production True here is the
    already-CLAIMABLE grandfather (claim/pickable); the PENDING/HELD flip is
    gated strict by right_first_time_errs right after this in readiness,
    and critique owed is mint_critique.critique_needed (production strict)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mint_critique
    except Exception:
        # queueR389 answering r-1632: fail closed. The old len>=2 fallback
        # reopened the duplicate-pass hole C430 closed whenever the import
        # failed (LEGIBILITY-U3 duplicate pass 2 read ok by count alone).
        return str(fm.get("run_kind") or "").strip() != "test"
    return mint_critique.critique_ok(fm)

def right_first_time_errs(fm, root="."):
    """C446/A-483 gate errors for the CLAIMABLE flip ([] = may flip).

    Local-tree adapter for right_first_time.errors: source paths resolve
    under root (polish root, as readiness) or as-is; input bytes are read
    so a pinned input must hash to its pin."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import right_first_time
    except Exception:
        return [f"right-first-time: {fm.get('instance_id')} gate module "
                f"unavailable (fail closed)"]
    contents = {}
    for s in fm.get("source") or []:
        if isinstance(s, dict) and s.get("path"):
            for base in (root, "."):
                fp = os.path.join(base, s["path"])
                if os.path.isfile(fp):
                    try:
                        contents[s["path"]] = open(fp, "rb").read()
                    except OSError:
                        pass
                    break
    return right_first_time.errors(
        fm,
        lambda p: os.path.exists(os.path.join(root, p)) or os.path.exists(p),
        contents)

def best_output_errs(fm):
    """C452/A-615 gate errors for the CLAIMABLE flip ([] = may flip).

    Local-tree adapter for best_output.errors: a unit-PDF job whose
    draft input is provably older/worse than the recorded best-so-far
    (_best_drafts.json) is refused; anything unprovable passes so
    minting/approving/pickup never pause (C439). Fail open on a missing
    module only for non-PDF types -- a PDF type with no gate is the
    DESCRIBED-ONLY hole this closes, so it fails closed."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import best_output
    except Exception:
        if str(fm.get("type_id") or "").startswith(("PDF-", "UNIT-PDF")):
            return [f"best-output-carries-forward: {fm.get('instance_id')} "
                    f"gate module unavailable (fail closed)"]
        return []
    return best_output.errors(fm)

def best_output_record_pass(fm):
    """C452/A-615: passing round carries its best output forward --
    update _best_drafts.json when the DONE output is a unit draft PDF
    not provably worse than the recorded best. Best-effort: a registry
    write failure never un-passes a reviewed round (batch_gate rule 44
    still refuses stale mints against the landed pointer)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import best_output
        return best_output.record_pass(fm, at=iso(now()))
    except Exception:
        return None

def critique(iid, n, by, note, verdict="clean", fixes=None, side=""):
    """Append critique pass n to a round (jobs.py critique). Refusals come from mint_critique.may_record."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mint_critique
    return mint_critique.record(iid, n, by, note, verdict, fixes, path=inst_path(iid), by_side=side)

# ---------- next / claim ----------
def busy_scopes():
    s = set()
    for _, fm, _ in all_inst():
        if fm.get("lifecycle") in ("CLAIMED", "RUNNING"):
            sc = fm.get("scope") or {}; s.add((tuple(fm.get("target_files") or []), sc.get("beat") or sc.get("scene") or sc.get("segment") or sc.get("unit")))
    return s

def lane_names(lane):
    """A side chat matches an instance by its own name or by any role the lead's lanes map gives it
    (types name roles only; job_types/lanes/lanes.<lead>.yaml maps role -> side chats). 2026-12-15 23:00."""
    out = {lane}
    for f in glob.glob(os.path.join(TYPES, "lanes", "lanes.*.yaml")):
        roles = (yaml.safe_load(open(f)) or {}).get("roles") or {}
        out |= {r for r, chats in roles.items() if lane in (chats or [])}
    return out

def next_for(lane, tags=None, top=0, side=None):
    busy = busy_scopes(); cands = []
    for p, fm, body in all_inst():
        if fm.get("lifecycle") != "CLAIMABLE": continue
        if side and fm.get("side") != side: continue  # 2340 + wake2348: fail closed — a side-less instance is pickable by NEITHER side (was: both, recreating 2340); mint side+priority (r-913)
        names = set(fm.get("side_chats") or []) | {fm.get("default_lane")}
        if not (names & lane_names(lane)): continue
        if tags and not set(tags) <= set(fm.get("filter_tags") or []): continue
        sc = fm.get("scope") or {}
        if (tuple(fm.get("target_files") or []), sc.get("beat") or sc.get("scene") or sc.get("segment") or sc.get("unit")) in busy: continue
        # priority (lower = first; lead sets it at mint, default 50) decides before deadline/estimate (Hadi 2026-12-15 23:26)
        cands.append((int(fm.get("priority", 50)), fm.get("deadline") or "9999", fm.get("estimated_minutes", 10), fm["instance_id"], p, fm, body))
    if not cands: return [] if top else None
    cands.sort(key=lambda c: c[:4])
    if top: return [c[1:] for c in cands[:top]]
    return cands[0][1:]   # same tuple shape callers expect (deadline, est, id, path, fm, body)

def convention_skill(fm):
    """(relpath, sha256) of _skills/<TYPE>.skill.md if present, else None.
    Same body rule as lane_wake.skill_for: contested lines park out, sha of
    the injected body. Declared `skill:` front matter is lane_wake's STOP
    gate; this only covers the convention file so a direct jobs.py claim
    (recovery re-claim after a sync overwrite, Context-0320) pins the same
    craft instead of clearing the pin lane_wake set."""
    import hashlib
    rel = os.path.join("_skills", f"{fm.get('type_id')}.skill.md")
    path = os.path.join(TYPES, rel)
    if not os.path.exists(path): return None
    text = open(path).read()
    if not text.strip(): return None
    body = "\n".join(ln for ln in text.splitlines() if "[contested" not in ln.lower()).strip() + "\n"
    return (os.path.join("plans/job_types", rel), hashlib.sha256(body.encode()).hexdigest())

CLAIM_LOCK_STALE_S = 120  # Hadi 2026-12-16 03:57: three 3-min lanes may wake together; a lock older than 2 min is a dead claimer

class _ClaimLock:
    """O_EXCL lock file per instance around claim's read-check-write, so two
    lanes waking in the same second cannot both claim one instance."""
    def __init__(self, iid):
        self.path = inst_path(iid) + ".claimlock"
    def __enter__(self):
        for _ in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                os.write(fd, f"{os.getpid()} {iso(now())}\n".encode()); os.close(fd); return self
            except FileExistsError:
                try: age = time.time() - os.path.getmtime(self.path)
                except FileNotFoundError: continue
                if age > CLAIM_LOCK_STALE_S:
                    try: os.unlink(self.path)
                    except FileNotFoundError: pass
                    continue
                raise SystemExit(f"{os.path.basename(self.path)[:-10]} is being claimed by another lane (lock {int(age)}s old), not CLAIMABLE")
        raise SystemExit("claim lock could not be taken")
    def __exit__(self, *a):
        try: os.unlink(self.path)
        except FileNotFoundError: pass

# ENGFIX2-1528 (fix 6): the *_sha hash-form rule lives here once. jobs.py mint refused a 64-hex
# *_sha unless the type's check bound it through a sha256 tool, while mint_critique.pin_hash_form
# defaulted to sha256 (C54 demanded 64-hex) unless a check ran `git hash-object` -- so SEG-CONTEXT
# transcript_sha and PANEL-IMAGE standards_sha failed one gate or the other and neither type could
# mint. Both gates now call s256_keys(). asset_checks.py counted-bind reads standards_sha from the
# instance file (sha256 of the standards bytes) without naming <standards_sha> in the check string,
# so it is listed by the key it reads.
S256_CHECK_TOOLS = ("sha256sum", "pdf_fresh_check.py", "pdf_raise10_check.py")
S256_TOOL_KEYS = {"asset_checks.py counted-bind": ("standards_sha",),
                  # S1MINT-1555: pdf_checks apply-diff requires --before-sha
                  # full 64-hex sha256 (sha256(before-file) == before-sha);
                  # refusing it made PDF-APPLY unmintable.
                  "pdf_checks.py apply-diff": ("before_sha",),
                  # ASSET-PLAN R22/R23 (2026-12-19 mint stream): plan_check
                  # binds transcript_sha as a sha256 prefix of the transcript
                  # bytes (12-64 hex header), so the full 64-hex sha256 is
                  # the whole C54 resolve-pin; mint refusing it left only the
                  # 16-hex prefix, which C54 flags as a half pair.
                  "plan_check.py": ("transcript_sha",)}

def s256_keys(tfm):
    """*_sha keys the type's deliverable checks compare as full sha256 (64 hex); every other
    *_sha fill is a git blob sha1 (40 hex)."""
    out = set()
    for d in (tfm.get("deliverables") or []):
        if not isinstance(d, dict): continue
        c = str(d.get("check") or "")
        if any(t in c for t in S256_CHECK_TOOLS):
            out |= set(re.findall(r"<([A-Za-z0-9_]+_sha)>", c))
        for tool, keys in S256_TOOL_KEYS.items():
            if tool in c: out |= set(keys)
        # sprint1642 (n-2986 PANEL-IMAGE REG12): asset_checks record-sha-full
        # requires the named record key to be full 64-hex sha256 of its file
        # (composition_ref_sha vs brief), but the key is a bare argument, not
        # a <token>, so it was never exempt and the correct sha256 pin could
        # not mint -- minters fell back to git oids, which pass2 then flags.
        out |= set(re.findall(r"record-sha-full\s+\S+\s+([A-Za-z0-9_]+_sha)\b", c))
    return out

def killed_claimers(fm):
    """A-697 (dashboard 2026-12-18 02:01, CAL2 second kill): workers whose
    claim on THIS instance ended CLAIMED->KILLED with no seal
    (claim-without-execution). Parsed from history claim/kill marks;
    a claimer named on a kill line, or the last claimer before a kill
    line, counts. Reactivation must go to a different worker."""
    out, last = [], None
    for h in fm.get("history") or []:
        s = str(h)
        m = re.search(r"->CLAIMED by (\S+)", s)
        if m: last = m.group(1).strip("(),")
        if "CLAIMED->KILLED" in s:
            m2 = re.search(r"claimer (\S+)", s)
            w = m2.group(1).strip("(),") if m2 else last
            if w and w not in out: out.append(w)
            last = None
    return out

def claim(iid, by, skill=None, style=None):
    with _ClaimLock(iid):
        return _claim_locked(iid, by, skill, style)

def _claim_locked(iid, by, skill=None, style=None):
    p = inst_path(iid); fm, body = read(p)
    if fm.get("lifecycle") != "CLAIMABLE": raise SystemExit(f"{iid} is {fm.get('lifecycle')}, not CLAIMABLE")
    if fm.get("redo_of") and by in (fm.get("not_by") or []): raise SystemExit(f"{iid}: {by} may not redo this (maker/failed worker)")
    # A-697 claim-without-execution gate: a worker whose earlier claim on
    # this instance was killed with no seal may not reclaim it; the
    # reactivation goes to a different worker executing in the same wake
    # (CAL2: Forward-1809 then Forward-0045 both claimed, neither sealed).
    if by in killed_claimers(fm):
        raise SystemExit(f"{iid}: {by} claimed this before and it was killed with no seal (claim-without-execution, A-697) — different worker must execute it")
    # ENGFIX2-1528: the claim itself enforces the GATE4 critique gate (pickable_state's rule), so a
    # direct `jobs.py claim` can never take a self-passed test round; lane_wake.claim_first turns this
    # refusal into a logged skip to the next candidate (A-414/A-415), never a wake abort.
    if "critique" in fm and not critique_gate_ok(fm):
        raise SystemExit(f"{iid}: critique gate not met (needs a genuine non-minting pass >=2; GATE4 self-pass refused)")
    # D18: skill_sha pinned at claim (path, sha256) so both sides of a round
    # provably ran the same craft; no skill file -> no stale pin survives.
    if skill is None: skill = convention_skill(fm)
    if skill: fm["skill_path"], fm["skill_sha"] = skill
    else: fm.pop("skill_path", None); fm.pop("skill_sha", None)
    # D32/C164: style_sha pinned at claim (lane_wake style_for); False = no examples, clear stale pin.
    # None (direct claim, no picker) leaves any pin untouched rather than silently unpinning examples.
    if style: fm["style_sha"] = style
    elif style is False: fm.pop("style_sha", None)
    # queueR274: claimed_head must ride the claim commit (plan_check binds it
    # parent/grandparent of that commit); lane_wake never wrote it, so
    # ASSET-PLAN noema R1 sealed BLOCKED. Stamp from SZ_HEAD_SHA (lane sync
    # head) or git HEAD; absent both, pop — never a stale head.
    _head = os.environ.get("SZ_HEAD_SHA", "").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", _head):
        try:
            import subprocess as _sp
            _r = _sp.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
            _head = _r.stdout.strip() if _r.returncode == 0 else ""
        except Exception:
            _head = ""
    if re.fullmatch(r"[0-9a-f]{40}", _head): fm["claimed_head"] = _head
    else: fm.pop("claimed_head", None)
    try:  # ENGPIN: cache pinned source bytes so later reruns read the pin, not the moved working file
        import pinned_checks as _pc; _pc.cache_sources(fm)
    except Exception:
        pass
    t = now(); fm["claimed_by"], fm["claimed_at"] = by, iso(t)
    fm["kill_at"] = iso(t + dt.timedelta(minutes=fm["kill_at_minutes"]))
    move(fm, "CLAIMED", f"by {by}", via_claim=True); write(p, fm, body); return fm

# ---------- check ----------
def _ptrs(a, b, base=""):
    """yield (pointer, kind) for every difference between a and b; kind in add/remove/change"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            q = f"{base}/{k}"
            if k not in a: yield q, "add"
            elif k not in b: yield q, "remove"
            else: yield from _ptrs(a[k], b[k], q)
    elif isinstance(a, list) and isinstance(b, list):
        # sprint1751 [L:engine]: registry entries are dicts with a unique
        # string id and mints name may_create_paths /entries/<plan_row>;
        # an index pointer (/entries/1) can never match that, so both
        # ASSET-ADOPT test rounds BLOCKED on an honest append. Use the
        # id as the segment when it is unique in its list; duplicates
        # or id-less elements keep the index (ambiguous stays refused).
        def _ids(lst):
            out = [x.get("id") if isinstance(x, dict) else None for x in lst]
            return out if all(isinstance(x, str) and x for x in out) and len(set(out)) == len(out) else None
        ia, ib = _ids(a), _ids(b)
        if ia is not None and ib is not None:
            # pair by id, not index: a concurrent append shifts indexes
            # and index pairing reports every shifted entry as changed.
            for k in ia:
                if k not in ib: yield f"{base}/{k}", "remove"
                else: yield from _ptrs(a[ia.index(k)], b[ib.index(k)], f"{base}/{k}")
            for k in ib:
                if k not in ia: yield f"{base}/{k}", "add"
            return
        for i in range(max(len(a), len(b))):
            q = f"{base}/{i}"
            if i >= len(a): yield q, "add"
            elif i >= len(b): yield q, "remove"
            else: yield from _ptrs(a[i], b[i], q)
    elif a != b or isinstance(a, bool) != isinstance(b, bool):
        # UNIT-AUDIO-FEEL r6: before pause 1 -> after true was
        # invisible because bool equals 1.
        yield base or "/", "change"

def _inside(ptr, allowed):
    for a in allowed:
        rx = "^" + re.escape(a).replace(r"\*", "[^/]+").replace("<i>", "[^/]+") + "(/.*)?$"
        if a == "/" or re.match(rx, ptr): return True
    return False

def check(iid, changed, before_dir=None, after_dir=None):
    fm, _ = read(inst_path(iid)); errs = []
    want = set(fm.get("target_files") or []); got = set(changed)
    for f in want - got: errs.append(f"listed file not touched: {f}")
    for f in got - want: errs.append(f"unlisted file touched: {f}")
    allowed = list(fm.get("target_paths") or []); create = list(fm.get("may_create_paths") or [])
    if before_dir and after_dir:
        for f in want & got:
            if not f.endswith(".json"): continue
            bp, ap = os.path.join(before_dir, f), os.path.join(after_dir, f)
            try:
                a = _strict_json(bp) if os.path.exists(bp) else {}
                b = _strict_json(ap)
            except ValueError as e:
                errs.append(str(e)); continue
            for ptr, kind in _ptrs(a, b):
                if kind == "change" and not _inside(ptr, allowed + create): errs.append(f"{f}{ptr}: changed outside target_paths")
                if kind in ("add", "remove") and not _inside(ptr, create): errs.append(f"{f}{ptr}: key {kind} not allowed (FILL/LINK never add/remove keys)")
    return errs

# ---------- seal / review / kill ----------
def _is_submit_note(path):
    """MINTGATE: a submit record is the legacy lead-inbox <id>-submit.md or the
    layer-contract <id>.files/submit.md (mint remaps worker types to the latter)."""
    p = str(path or "")
    return p.endswith("-submit.md") or (p.endswith("/submit.md") and p.rsplit("/", 2)[-2].endswith(".files"))


def _deliverable_present(path):
    """tldr1247 F1 [L:engine]: a deliverable may be a directory (PDF-SEG-DRAFT
    brief_files = <brief_dir>); present = non-empty file, or directory holding
    at least one non-empty file anywhere under it. Empty dir still refuses."""
    if os.path.isfile(path): return os.path.getsize(path) > 0
    # tldr1313 [L:engine]: render_set deliverable path is a prefix
    # (.../render, files render-1..N.png); seal refused both LEGIBILITY
    # v11 ravi runs BLOCKED though every render landed. Present = any
    # non-empty <prefix>-* file; the deliverable check still binds count.
    for _f in glob.glob(glob.escape(path) + "-*"):
        if os.path.isfile(_f) and os.path.getsize(_f) > 0: return True
    if os.path.isdir(path):
        for _r, _ds, _fs in os.walk(path):
            for _f in _fs:
                try:
                    if os.path.getsize(os.path.join(_r, _f)) > 0: return True
                except OSError: pass
    return False

def jobs_rel(path, root=None):
    """TLDR-1751e: seal_output carried the sealing machine's cwd
    (/home/hatch/workspace/forward-…/repo/section-zero/jobs/plans/…, or
    …/polish/asset_plan.json): main() abspaths --output to survive the
    ensure_root chdir, and seal stored that. Store it jobs-root-relative
    (plans/job_instances/<iid>/…) like deliverables[].path, so the stamp
    means the same file on every side. Paths
    already relative, or outside the root, are kept as given. Root = cwd:
    after ensure_root() cwd IS the jobs root, and deliverable paths are
    already resolved against cwd by _deliverable_present (one root, not two)."""
    if not path: return path
    if not os.path.isabs(path):
        # GAPS-0336 C114: a relative plans/plans/... seal output (P1-ravi-R1 history)
        # was stored verbatim in seal_output + history; collapse the doubled prefix.
        rel = path.replace(os.sep, "/")
        while rel.startswith("plans/plans/"): rel = rel[len("plans/"):]
        return rel
    root = os.path.realpath(root or os.getcwd())
    ap = os.path.realpath(path)
    try:
        rel = os.path.relpath(ap, root)
    except ValueError:
        return path
    if rel == ".." or rel.startswith(".." + os.sep): return path
    rel = rel.replace(os.sep, "/")
    while rel.startswith("plans/plans/"): rel = rel[len("plans/"):]
    return rel

def step_stamp_errs(fm, at=None):
    """GAPS-0836 C410: worker step stamps are the timeline a diagnosis reads
    from git. Hand-edited stamps must not fake it: each entry needs a label
    and a parseable time, times non-decreasing, none before claimed_at and
    none after the seal time (5m clock skew). Absence is not an error here;
    seal stamps step_stamps_missing so the absence itself is visible."""
    stamps = fm.get("step_stamps")
    if stamps is None: return []
    if not isinstance(stamps, list) or not stamps:
        return ["step_stamps must be a non-empty list of {step, at}"]
    errs, prev = [], None
    claimed = None
    try: claimed = parse_t(fm["claimed_at"]) if fm.get("claimed_at") else None
    except Exception: claimed = None
    for i, e in enumerate(stamps):
        if not isinstance(e, dict) or not str(e.get("step") or "").strip():
            errs.append(f"step_stamps[{i}] needs a step label"); continue
        try: t = parse_t(str(e.get("at") or ""))
        except Exception:
            errs.append(f"step_stamps[{i}] at {e.get('at')!r} unparseable"); continue
        if t.tzinfo is None: t = t.replace(tzinfo=dt.timezone.utc)
        if prev and t < prev: errs.append(f"step_stamps[{i}] goes backwards")
        if claimed and t < claimed - dt.timedelta(minutes=5):
            errs.append(f"step_stamps[{i}] before claimed_at")
        if at and t > at + dt.timedelta(minutes=5):
            errs.append(f"step_stamps[{i}] after seal time (future stamp)")
        prev = t
    return errs

def stamp_step(iid, label):
    label = str(label or "").strip()
    if not label: raise SystemExit(f"step {iid} refused: empty step label")
    p = inst_path(iid); fm, body = read(p)
    if fm.get("lifecycle") not in ("CLAIMED", "RUNNING"):
        raise SystemExit(f"step {iid} refused: lifecycle {fm.get('lifecycle')} — steps stamp while CLAIMED/RUNNING")
    stamps = fm.get("step_stamps") or []
    if not isinstance(stamps, list):
        raise SystemExit(f"step {iid} refused: existing step_stamps malformed {step_stamp_errs(fm)}")
    stamps.append({"step": label, "at": iso(now())})
    fm["step_stamps"] = stamps; fm.pop("step_stamps_missing", None)
    write(p, fm, body)
    return stamps[-1]

def _record_kv(path):
    """key: value record (provenance/submit note) -> (first-wins vals, dup keys).
    Column-0 keys only, mirroring asset_checks.provenance/note parsing."""
    vals, dup = {}, []
    try: lines = open(path, encoding="utf-8-sig", errors="replace").readlines()
    except OSError: return vals, dup
    for line in lines:
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*?)\s*$", line)
        if not m: continue
        if m.group(1) in vals and m.group(1) not in dup: dup.append(m.group(1))
        vals.setdefault(m.group(1), m.group(2).strip().strip("\"'"))
    return vals, dup

def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def seal_content_errs(fm, output):
    """n-3011 / Learning 1847 seal-gate audit: REG13-ravi sealed SUBMITTED
    with zero-byte plate/image (empty blob e69de29), provenance plate_sha/
    image_sha matching neither file, and duplicate provenance/submit keys;
    seal refused none of the three (deliverable presence alone was checked,
    and a dir/prefix deliverable or a post-seal emptying slips past it).
    Refuse at seal: (a) any named deliverable/output/own *_file that exists
    as a zero-byte file, (b) a provenance *_sha that is not the sha256 of
    the file it names (record-sha-full triples minted in deliverable
    checks, plus *_sha -> fm <x>_file/<x>), (c) duplicate keys in the
    provenance/submit records (instance front-matter duplicates already
    refuse in read()). Absent deliverables stay the _missing check's job;
    a submit note not yet written is exempt (hq_note is written from the
    seal stamp)."""
    errs = []
    dels = [d for d in fm.get("deliverables") or [] if isinstance(d, dict) and d.get("path")]
    own = f"plans/job_instances/{fm.get('instance_id')}/"
    named = [str(d["path"]) for d in dels if not _is_submit_note(d["path"])]
    if output: named.append(str(output))
    named += [v for k, v in fm.items() if k.endswith("_file") and isinstance(v, str)
              and (v.startswith(own) or v in named)]
    for path in dict.fromkeys(named):
        if os.path.isfile(path) and os.path.getsize(path) == 0:
            errs.append(f"zero-byte deliverable {path}")
    records = [str(d["path"]) for d in dels
               if d.get("kind") == "provenance" or str(d["path"]).endswith(".provenance.txt")
               or _is_submit_note(d["path"])]
    if isinstance(fm.get("provenance_file"), str): records.append(fm["provenance_file"])
    kv = {}
    for p in dict.fromkeys(records):
        if not os.path.isfile(p): continue
        kv[p], dup = _record_kv(p)
        if dup: errs.append(f"duplicate keys {dup} in {p}")
    def bind(rec, key, target):
        if rec not in kv:
            if not os.path.isfile(rec):
                errs.append(f"provenance record absent {rec} ({key})"); return
            kv[rec], dup = _record_kv(rec)
            if dup: errs.append(f"duplicate keys {dup} in {rec}")
        claimed = (kv[rec].get(key) or "").strip().lower()
        if not re.fullmatch(r"[0-9a-f]{64}", claimed):
            errs.append(f"{rec} {key} {claimed!r} is not a full sha256"); return
        if not os.path.isfile(target):
            errs.append(f"{rec} {key} target absent {target}"); return
        actual = _sha256_file(target)
        if claimed != actual:
            errs.append(f"{rec} {key} {claimed[:12]} != sha256({target}) {actual[:12]}")
    bound = set()
    for d in dels:
        # Only unconditional triples bind at seal: a `test ... || record-sha-full`
        # segment is a conditional branch (e.g. overlay_record_sha when
        # counted_overlays is empty, prompt_sha for approved_panel) whose
        # guard seal cannot evaluate; the *_sha fallback below still binds
        # any such key actually present in the record against fm fields.
        for seg in str(d.get("check") or "").split("&&"):
            if "||" in seg: continue
            for rec, key, target in re.findall(
                    r"record-sha-full\s+([^\s'\"]+)\s+([A-Za-z_][\w-]*)\s+([^\s'\")]+)", seg):
                if (rec, key) in bound: continue
                bound.add((rec, key)); bind(rec, key, target)
    for rec, vals in list(kv.items()):
        if _is_submit_note(rec): continue
        for key in vals:
            if not key.endswith("_sha") or (rec, key) in bound: continue
            target = fm.get(key[:-4] + "_file") or fm.get(key[:-4])
            if isinstance(target, str) and target: bind(rec, key, target)
    return errs

def seal(iid, output, by=None):
    output = jobs_rel(output)
    p = inst_path(iid); fm, body = read(p)
    # A-556 (Context 2025, PDF-SEG-DRAFT-U13S8-noema-REG10): seal took no
    # actor, so a second executor (noema-pipeline-next2145, 01:26:23Z)
    # sealed over the lane's fresh claim (01:26:09Z) and the worker's own
    # seal then refused SUBMITTED->SUBMITTED. The sealing actor (--by, or
    # SZ_WORKER/SZ_ACTOR) must be the claimer while the claim is fresh
    # (kill_at not passed; unknown kill_at = fresh, fail closed), and
    # always once RUNNING (past CLAIMED by another actor). No actor named
    # keeps legacy lane seals working; batch_gate enforces the same
    # claimed_by identity at landing for actor-less copies.
    _actor = by or os.environ.get("SZ_WORKER") or os.environ.get("SZ_ACTOR") or ""
    if fm.get("lifecycle") not in ("CLAIMED", "RUNNING"):
        raise SystemExit(f"seal {iid} refused: lifecycle {fm.get('lifecycle')} claimed_by "
                         f"{fm.get('claimed_by')!r} — only the claimer's CLAIMED/RUNNING run seals (A-556)")
    if _actor and fm.get("claimed_by") and _actor != fm["claimed_by"]:
        _fresh = True
        try:
            _ka = parse_t(fm["kill_at"]) if fm.get("kill_at") else None
            if _ka is not None:
                if _ka.tzinfo is None: _ka = _ka.replace(tzinfo=dt.timezone.utc)
                _fresh = now() <= _ka
        except Exception:
            _fresh = True
        if fm.get("lifecycle") == "RUNNING" or _fresh:
            raise SystemExit(f"seal {iid} refused: sealing actor {_actor!r} != claimed_by "
                             f"{fm['claimed_by']!r} with a fresh claim (claimed_at {fm.get('claimed_at')}, "
                             f"kill_at {fm.get('kill_at')}) — another executor owns this run (A-556)")
    # watchdog1153 (r-1050 shared seal-evidence): lifecycle must never say
    # SUBMITTED while a non-note deliverable is absent from the tree — the
    # U10 ravi R4 seal landed with no pdf/record. hq_note is exempt: the
    # lane writes it from the stamp this function prints.
    _missing = [d["path"] for d in fm.get("deliverables") or []
                if isinstance(d, dict) and d.get("path") and not _is_submit_note(d["path"])
                and not _deliverable_present(d["path"])]
    if _missing: raise SystemExit(f"seal {iid} refused: deliverable(s) absent from tree {_missing} — land outputs before sealing")
    _cerrs = seal_content_errs(fm, output)  # n-3011: zero-byte / provenance-sha / duplicate-key gate
    if _cerrs: raise SystemExit(f"seal {iid} refused: {_cerrs} — fix the deliverable/provenance before sealing (n-3011)")
    _serrs = step_stamp_errs(fm, at=now())
    if _serrs: raise SystemExit(f"seal {iid} refused: step stamps invalid {_serrs} — C410 timeline must be real")
    if not fm.get("step_stamps"): fm["step_stamps_missing"] = True  # GAPS-0836: absence leaves a mark too
    if fm.get("lifecycle") == "CLAIMED": move(fm, "RUNNING", via_running=True)
    t = now(); fm["done_at"] = iso(t)
    fm["own_minutes"] = round((t - parse_t(fm["claimed_at"])).total_seconds() / 60, 1)
    fm["maker_run"] = fm.get("claimed_by") or _actor  # REG13-ravi: maker_run was never engine-stamped, so maker-as-reviewer checks keyed on an empty field; seal is the maker hand-off, stamp it here
    move(fm, "SUBMITTED", f"output {output}", via_seal=True); fm["seal_output"] = output; write(p, fm, body)
    return (f"{iid} {fm.get('objective','')}\n\nJob-Type: {fm['type_id']}@v{fm.get('type_version',1)}\nLifecycle: SUBMITTED\n"
            f"Film-Delta: <none|what>\nSystem-Delta: <none|what>\nSeal-Output: {output}\nSeal-Review: pending\n"
            f"Own-Minutes: {fm['own_minutes']}\nSchema-Version: 1")

def cli_seal(iid, output, by=None, runner=subprocess.run):
    """ENGPIN (XREV-0651: PDF-LEGIBILITY-U8-noema-R6 sealed SUBMITTED with its five
    page renders only on the maker VM; the seal auto-commit carried the instance
    .md alone). The CLI seal now queues ONE commit holding the instance AND every
    output file the seal owns (pinned_checks.seal_manifest: deliverables under
    job_instances/<iid>/ and <iid>.files/, render prefixes expanded, binaries
    ride the BINARY-ROUTE with their instance). An owned deliverable with no file,
    or a queue refusal, restores the pre-seal instance bytes: lifecycle never says
    SUBMITTED for outputs that are not queued for git."""
    import pinned_checks as _pc
    p = inst_path(iid); before = open(p, "rb").read()
    out = seal(iid, output, by=by)
    files, missing = _pc.seal_manifest(read(p)[0], os.getcwd())
    def _restore(why):
        with open(p, "wb") as fh: fh.write(before)
        raise SystemExit(f"seal {iid} refused: {why} — instance restored to its pre-seal state (ENGPIN)")
    if missing: _restore(f"owned deliverable(s) with no file {missing}")
    rel = os.path.relpath(p) if os.path.isabs(p) else p
    rc = eng_commit("seal", [p] + [f for f in files if f not in (p, rel)], runner=runner)
    if rc: _restore(f"seal commit with its {len(files)} output file(s) not queued (jobcommit exit {rc})")
    return out

_LANE_WORKER_RX = re.compile(r"^(?:(?:ravi|noema)-)?(?:Context|Execute|Forward|Learning|Production|Reviews|TestB)-\d{3,4}[a-z]?$", re.I)

# REVFALLBACK-0034 (Hadi 2026-12-17 00:33 "If it is objectively correct you do it";
# 00:13 idle ruling): a deadline-reassigned test run's review is open to ANY lane
# that neither made it nor produced its inputs, either side. Both targets accepted:
# 'fallback-lane' (22:08, Ravi-side judgment fallback) and 'any-non-maker' (00:33).
FALLBACK_TARGETS = ("fallback-lane", "any-non-maker")

def _lane_tok(x):
    """Lane token of a claim id / reviewer id: Context-0011, ravi-Context-agent,
    noema-reviews-agent -> 'context' / 'reviews'. Side prefix dropped, lowercased."""
    t = [p for p in str(x or "").lower().split("-") if p]
    if len(t) > 1 and t[0] in ("ravi", "noema"): t = t[1:]
    return t[0] if t else ""

# REG53 (2026-12-19 18:32-18:34): lanes unique to one side prove that side
# bare (Context/TestB/Production = Ravi, Execute/Forward = Noema; mirror of
# side_review.LANE_SIDE A-1428). The cross-review gate recognised only a
# ravi-/noema- prefix, so a bare TestB-agent/Context-agent stamp -- a valid
# identity everywhere else -- was refused "other-side rule" on both REG53
# copies (ravi copy run by Production, noema-named copy run by Context).
# Reviews/Learning exist on both sides: bare stays unattributable, stamp
# as ravi-Reviews-agent. Contradictory prefix+lane attributes to neither.
LANE_SIDE = {"context": "ravi", "testb": "ravi", "teamwork": "ravi",
             "production": "ravi", "execute": "noema", "forward": "noema"}

def reviewer_side(by):
    """Side a reviewer id provably belongs to, or '' (mirror side_review.by_side)."""
    toks = [p for p in str(by or "").lower().split("-") if p]
    if not toks: return ""
    if toks[0] in ("ravi", "noema"):
        lane_side = LANE_SIDE.get(toks[1], "") if len(toks) > 1 else ""
        return toks[0] if lane_side in ("", toks[0]) else ""
    return LANE_SIDE.get(toks[0], "")

def input_producer_lanes(fm, reader=None):
    """Lane tokens that produced this instance's inputs (depends_on_instances claimed_by).
    Unreadable dependency = unknown producer, skipped (never invents a lane)."""
    out = set()
    deps = fm.get("depends_on_instances") or []
    if isinstance(deps, str): deps = [deps]
    for d in deps:
        try:
            dfm = reader(d) if reader else read(inst_path(str(d)))[0]
        except Exception:
            continue
        t = _lane_tok((dfm or {}).get("claimed_by"))
        if t: out.add(t)
    return out

def fallback_refusal(fm, by, reader=None):
    """None if `by` may stamp the reassigned review; else the reason. Refuses the maker
    (same claim id or same lane token) and any lane that produced the run's inputs."""
    if by == fm.get("claimed_by"): return "reviewer is the maker"
    bt, mt = _lane_tok(by), _lane_tok(fm.get("claimed_by"))
    if bt and mt and bt == mt: return f"reviewer lane {bt} is the maker lane"
    if bt and bt in input_producer_lanes(fm, reader):
        return f"reviewer lane {bt} produced this run's inputs"
    return None

# GAPS-0036 (C137, A-76): reviewer identity vocabulary. A stamp whose `by`
# names no side and no side-chat agent (bare main/Context/queueR311/tldr1222/
# watchdog0643 in the census) can never be attributed or counted, so the
# hand-off leaves an unreadable mark. Valid: side-prefixed (ravi-..., noema,
# Noema-wake0145), a lane agent (<Lane>-agent), or check-review after a
# recorded deadline reassignment.
_REVIEW_BY_RX = re.compile(
    r"^(?:(?:ravi|noema)(?:-.+)?|(?:Context|Execute|Forward|Learning|Production|Reviews|TestB)-agent)$", re.I)

def _review_by_ok(fm, by):
    if by == "check-review":
        return bool(fm.get("reassigned_from"))
    return bool(_REVIEW_BY_RX.match(by or ""))

def paired_maker_refusal(fm, by):
    """GAPS-0536 (C278, D64 claim deadline): a run taken by the other side
    after the claim deadline records run_by_other_side + paired_makers, and
    no lane that ran either copy of the round may review it. lane_wake
    pick_all only stops OFFERING it; the stamp itself had no gate, so
    10 of the first 11 DONE other-side runs were closed by the maker lane
    (ravi-Production-agent on Production-claimed noema copies). Refuse at
    the stamp/claim layer too. check-review is not a lane and stays open."""
    if not str(fm.get("run_by_other_side") or "").strip(): return None
    bt = _lane_tok(by)
    if not bt or by == "check-review": return None
    makers = {_lane_tok(m) for m in (fm.get("paired_makers") or [])}
    makers.add(_lane_tok(fm.get("claimed_by")))
    if bt in makers - {""}:
        return (f"reviewer lane {bt} ran a copy of this claim-deadline round "
                f"(paired_makers {fm.get('paired_makers')}); its review must come "
                f"from a lane that ran neither copy (D64)")
    return None

def sample5_evidence_refusal(fm, evidence):
    """n-3153: a sample-5 type's review stamp must be checkable against its
    review_method (sample 5 claims, pass only if <=1/5 wrong, resolve cites).
    REG36-noema cross DONE evidence was the single sentence "Sampled context
    pack correct" -- no sampled claims, no wrong-count, no cite/blob -- and
    the gate only checked evidence non-empty, unlike the n-3151 detailed
    stamp (sampled claims, cites at pinned blobs, 0/5 wrong). n-3161
    planted the first cut OR-weak: "cites resolved", "0/5" or "sha checked"
    alone passed, and the REG38-noema cross stamp wore exactly those tokens
    with no sampled claim named. Refuse a yes stamp unless ALL THREE hold:
    a wrong-count (0/5 or 1/5, incl. the "1 of 5" wording some types use)
    AND a cite/blob reference as an actual 7-40 char hex sha/blob token
    with a digit and a letter (the bare words cite/blob/sha never count,
    dates and plain numbers never count) AND an enumerated sampled-claim
    list (>=3 numbered "(n)" markers, or >=3 comma/semicolon claim-list
    separators). Method is read from
    the instance front matter (mint copies it from the type); a legacy
    instance without it falls back to the type file's review_method line.
    evidence=None (legacy gate-only callers/plants) does not trigger:
    review() and side_review.stamp() always pass it. Returns the refusal
    reason or None; callers scope it (test yes stamps, A-1301 precedent)."""
    if evidence is None: return None
    method = fm.get("review_method")
    if not isinstance(method, str) or not method.strip():
        method = ""
        tid = str(fm.get("type_id") or "").strip()
        if tid:
            try:
                with open(type_path(tid)) as _f:
                    _marks = 0
                    for _line in _f:
                        if _line.strip() == "---":
                            _marks += 1
                            if _marks >= 2: break
                            continue
                        if _marks == 1 and _line.startswith("review_method:"):
                            method = _line.split(":", 1)[1]; break
            except (Exception, SystemExit):  # type_path raises SystemExit on 0/2+ hits
                method = ""
    if not re.search(r"\bsampl\w*[\s-]+5\b", method, re.I): return None
    ev = str(evidence)
    # n-3161: conjunction, not disjunction. The OR form passed on any
    # single token ("cites resolved", "0/5", "sha checked") with zero
    # sampled claims named, and the REG38-noema cross stamp wore exactly
    # those tokens in one sentence. All three legs are now required:
    # wrong-count AND cite/blob/sha reference AND a sampled-claim
    # enumeration marker (numbered (1)..(3)+ list, a "sampled 5 ...:"
    # clause list, or >=3 semicolon clauses -- the n-3159/n-3160 shape).
    # Merged 2026-12-19 (TLDR-1703b conflict): hex leg is remote's stricter
    # form (bare cite/blob/sha words never count, matching batch rule 34);
    # enumeration shapes are local's. All three legs required.
    missing = []
    if not re.search(r"\b[01]\s*(?:/\s*5|of\s+5)\b", ev):
        missing.append("wrong-count (0/5 or 1/5)")
    if not re.search(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", ev, re.I):
        missing.append("cite/blob hex token (bare cite/blob/sha words do not count)")
    _num = len(re.findall(r"\([1-5]\)", ev))
    _m = re.search(r"\bsampled\s+5\b[^:;]{0,240}[:;](.*)", ev, re.I | re.S)
    _enum = _num >= 3 or ev.count(";") >= 3 or bool(
        _m and len(re.findall(r"[,;]", _m.group(1))) >= 2)
    if not _enum:
        missing.append("enumerated sampled claims ((1)..(5) list or 'sampled 5 ...:' clause list)")
    if not missing: return None
    return (f"sample-5 type {fm.get('type_id')} ({fm.get('instance_id')}) review evidence "
            f"missing {' + '.join(missing)} — a sample-5 yes stamp needs all three: "
            f"enumerated sampled claims, wrong-count and cites/blobs resolved (n-3153/n-3161)")

def _review_gate(fm, by, verdict, evidence=None, reader=None):
    """MAIN-1950r (Hadi 2026-12-16 19:47: review is the side chat's responsibility).
    `review` is the instance's single closing stamp. Two rules:
    (1) a lane WORKER claim id (Context-1828, ravi-TestB-1919) never stamps a review:
        the worker does the job, the side-chat agent (<Lane>-agent) reviews it.
    (2) on a TEST instance, verdict yes closes DONE only for the OTHER side's
        cross-review (reviewer's first token = the other side, star_ledger.review_ok);
        an own-side yes would take the cross-review slot with no star path
        (ASSET-ADOPT-U6T-ravi-R5, u4p2-P1-ravi-R1 by Context-agent). The side chat's own
        review is `side_review.py stamp` (stays SUBMITTED). verdict no stays open to
        the own side: the RESPOND FAIL path rejects + mints -R."""
    if _LANE_WORKER_RX.match(by or ""):
        raise SystemExit(f"review refused: {by} is a lane worker claim id — workers never review; "
                         f"the side-chat agent stamps (--by <Lane>-agent / <side>-<Lane>-agent)")
    # A-732 C278: a TEST run closes DONE only after BOTH reviews — own
    # side-chat side_review yes, then other-side cross-review (Hadi
    # 2026-12-16 20:19 two mint lines; graduation proves the side-chat
    # review is real). Evidence PDF-RAISE10-U10-noema-R13: SUBMITTED with
    # no side_review, review() fabricated SUBMITTED->IN_REVIEW
    # (via_in_review) and stamped DONE by ravi-Production-agent, star 49
    # counted on one review. Census 2026-12-18: DONE test side_yes 157,
    # side absent 293 (legacy, not retroactively un-DONE), production
    # 266 + adopted 5 exempt (production seals by review only). Gate is
    # on the DONE transition, before every fallback return: deadline
    # fallback/check-review drains a late CROSS-review, it never
    # substitutes for the missing own-side review. Verdict no stays
    # open (rejection is the safe direction, redo minted).
    if verdict == "yes" and str(fm.get("run_kind") or "test").strip().lower() not in ("production", "adopted"):
        _sr = fm.get("side_review")
        if not (isinstance(_sr, dict) and str(_sr.get("by") or "").strip()
                and str(_sr.get("evidence") or "").strip()
                and str(_sr.get("verdict")).strip().lower() in ("yes", "true")):
            raise SystemExit(f"review refused: test run {fm.get('instance_id')} has no side_review yes stamp — "
                             f"DONE needs both reviews; own side stamps first: python3 plans/core/jobs/side_review.py stamp "
                             f"{fm.get('instance_id')} --by <Lane>-agent --verdict yes --evidence ... (A-732)")
    # A-1301 (r-2476/n-3125/n-3128/n-3129): cross-review yes on an image
    # type must carry the forbidden-trait evidence line, same set and
    # wording as the side-review gate (side_review.py n-3120): PDF-PANEL-
    # IMAGE / PDF-SEG-IMAGE. Evidence REG15-R DONE cross evidence only
    # "output sampled vs input", no trait line; U13S7P15 side trait line
    # was present but wrong, so the cross stamp is the second trait look
    # and cannot be evidence-free. Scoped to test instances (the cross-
    # review closing stamp, incl. deadline fallback/check-review and
    # premature-rejection adjudication, all through review()); verdict
    # no stays open, production seal unchanged. evidence=None (legacy
    # gate-only callers/plants) does not trigger: review() always passes it.
    if (verdict == "yes" and evidence is not None
            and str(fm.get("run_kind") or "test").strip().lower() not in ("production", "adopted")
            and re.search(r"(PANEL|SEG)-IMAGE", str(fm.get("type_id") or ""))
            and "forbidden" not in str(evidence).lower()):
        raise SystemExit(f"review refused: cross-review yes on image type {fm.get('type_id')} "
                         f"({fm.get('instance_id')}) evidence must name the brief forbidden traits checked "
                         f"(forbidden: <trait> absent/present) (A-1301)")
    # n-3153: cross-review yes on a sample-5 type must carry checkable
    # sample evidence (enumerated claims + wrong-count + cite/blob); the
    # REG36-noema thin stamp "Sampled context pack correct" had neither.
    # Same scope as A-1301: test instances, verdict yes, before every
    # fallback return (deadline fallback/check-review and premature-
    # rejection adjudication all pass through review()); verdict no stays
    # open, production seal unchanged. Side stamp gated in side_review.py.
    if (verdict == "yes" and evidence is not None
            and str(fm.get("run_kind") or "test").strip().lower() not in ("production", "adopted")):
        _s5 = sample5_evidence_refusal(fm, evidence)
        if _s5: raise SystemExit(f"review refused: {_s5}")
    # A-747: DONE flip requires every binding target_file present locally;
    # evidence ASSEMBLE-U11-PUSH80 DONE with .files/submit.md absent, seal
    # unlandable. A-474/A-977 conditional targets bind only when their
    # condition applies (mirrors pusher._seal_conditional_drops): PDF-PANEL-
    # IMAGE overlay-spec/record are produced only for a non-empty
    # counted_overlays, and the overlay mask only for ref_kind approved_panel
    # (draft_brief image is the plate, or plate + counted overlay, no mask).
    # Minted unconditionally into target_files, they held REG11-R
    # (counted_overlays [], draft_brief) IN_REVIEW through five Context
    # offers. Fail-closed: unproven condition (counted_overlays not exactly
    # [], ref_kind not exactly draft_brief) keeps the target binding.
    if verdict == "yes":
        _drops = set()
        if fm.get("counted_overlays") == []:
            _drops |= {str(fm.get(k)) for k in ("overlay_spec_file", "overlay_record_file") if fm.get(k)}
        if str(fm.get("ref_kind") or "") == "draft_brief" and fm.get("overlay_mask_file"):
            _drops.add(str(fm["overlay_mask_file"]))
        def _conditional(f):
            b = os.path.basename(str(f))
            return (str(f) in _drops
                    or (fm.get("counted_overlays") == [] and b in ("overlay-spec.json", "overlay-record.json"))
                    or (str(fm.get("ref_kind") or "") == "draft_brief" and b.endswith("-mask.png")))
        _missing = [f for f in (fm.get("target_files") or [])
                    if not os.path.exists(str(f)) and not _conditional(f)]
        if _missing:
            raise SystemExit(f"review refused: {fm.get('instance_id')} target_files missing locally: "
                             f"{', '.join(_missing)} - seal the full set before DONE (A-747)")
    _pm = paired_maker_refusal(fm, by)   # GAPS-0536: before every fallback return below
    if _pm: raise SystemExit(f"review refused: {fm.get('instance_id')} {_pm}")
    # GAPS-0036 (C137/A-76): verdict-no and production stamps had no identity
    # vocabulary at all (test-yes is already side-checked below), so bare
    # main/Context/queue ids sealed and rejected runs unattributably.
    if (verdict == "no" or (fm.get("run_kind") or "test") != "test") and not _review_by_ok(fm, by):
        raise SystemExit(f"review refused: {by!r} names no side or side-chat agent — stamp as "
                         f"--by ravi-.../noema-... or <Lane>-agent (check-review only after a "
                         f"recorded deadline reassignment)")
    # Hadi 22:08 review-deadline reassignment: with reassignment recorded on
    # the instance, check-review (deterministic, checks rerun green) or an
    # independent fallback reviewer agent (never the maker) may close DONE.
    if verdict == "yes" and fm.get("reassigned_from") and by != fm.get("claimed_by") \
            and by == "check-review":
        return
    if verdict == "yes" and fm.get("reassigned_from") and fm.get("reassigned_to") in FALLBACK_TARGETS:
        _why = fallback_refusal(fm, by, reader) or (None if _review_by_ok(fm, by) else f"{by!r} names no side or side-chat agent")
        if _why: raise SystemExit(f"review refused: {fm.get('instance_id')} deadline fallback — {_why} (REVFALLBACK-0034)")
        return
    if verdict == "yes" and (fm.get("run_kind") or "test") == "test":
        s = (fm.get("side") or "").lower()
        if s not in ("ravi", "noema"):
            _m = re.search(r"-(ravi|noema)(-|$)", fm.get("instance_id", "")); s = _m.group(1) if _m else ""
        t = reviewer_side(by)
        _bt, _mt = _lane_tok(by), _lane_tok(fm.get("claimed_by"))
        _srt = _lane_tok((fm.get("side_review") or {}).get("by")) if isinstance(fm.get("side_review"), dict) else ""
        # SINGLE-LEAD CROSS-REVIEW (Hadi 2026-12-19 16:42: Noema stopped,
        # Ravi runs everything including reviews; sprint rewrite 16:49):
        # a Ravi-run test copy -- ravi-labelled, or the noema-named second
        # copy a Ravi lane ran (REG53: Context-1828) -- closes by ANY
        # independent Ravi lane/worker stream (ravi-<stream>, or a bare
        # Ravi-unique <Lane>-agent: Context/TestB/Production, REG53 fix)
        # that is neither the maker lane, nor the side-review lane, nor
        # an input-producer lane (fallback_refusal). Unproven maker (no
        # claimed_by) stays refused: independence must be provable.
        if t == "ravi" and (s == "ravi" or LANE_SIDE.get(_mt) == "ravi"):
            if _bt and _bt not in ("ravi", "noema") and _mt and _bt not in (_mt, _srt) and not fallback_refusal(fm, by, reader):
                return
            _why = fallback_refusal(fm, by, reader) or (
                f"reviewer lane {_bt} is the side-review lane" if _bt and _bt == _srt
                else "bare lead id names no distinct stream" if _bt in ("ravi", "noema")
                else "maker lane unproven (no claimed_by), independence unprovable")
            raise SystemExit(f"review refused: {fm.get('instance_id')} cross-review by {by} — {_why}; "
                             f"any other non-maker, non-input-producer Ravi lane/worker may stamp "
                             f"(--by ravi-<Lane>-agent / <Context|TestB|Production>-agent / ravi-<stream>)")
        # Classic other-side cross-review, same attribution: a bare
        # Execute-agent proves noema just as noema-... does. Maker/input-
        # producer lanes refuse here too (paired_maker_refusal above only
        # fires on claim-deadline rounds).
        if s in ("ravi", "noema") and t == ("noema" if s == "ravi" else "ravi"):
            _why = fallback_refusal(fm, by, reader)
            if _why:
                raise SystemExit(f"review refused: {fm.get('instance_id')} cross-review by {by} — {_why}")
            return
        if s in ("ravi", "noema"):
            raise SystemExit(f"review refused: test run {fm.get('instance_id')} ({s} side) closes DONE only by an "
                             f"independent cross-review (other side, or a non-maker Ravi lane/worker: "
                             f"--by ravi-<Lane>-agent / <Context|TestB|Production>-agent / ravi-<stream>); "
                             f"the side chat's own review is: python3 plans/core/jobs/side_review.py stamp "
                             f"{fm.get('instance_id')} --by <Lane>-agent --verdict yes --evidence ...")

# A-87 sourced (r-1349): 30m = the agreed claim/expiry TTL (n-2318
# expiry agreement, same bound as workclaim locks) -- one reviewer
# wake cadence to stamp, then takeover is visible, never silent.
REVIEW_CLAIM_TTL_MIN = 30  # source: agreed claim/expiry TTL n-2318 (r-1349), same bound as workclaim locks

def _live_review_claim(fm, at=None):
    """MAIN-2022l: the live review_claim dict, or None (absent/expired/bad)."""
    rc = fm.get("review_claim")
    if not isinstance(rc, dict) or not rc.get("by") or not rc.get("expires"): return None
    try: exp = parse_t(str(rc["expires"]))
    except Exception: return None
    if exp.tzinfo is None: exp = exp.replace(tzinfo=dt.timezone.utc)
    return rc if exp > (at or now()) else None

def review_claim(iid, by, ttl_min=REVIEW_CLAIM_TTL_MIN):
    """MAIN-2022l double-review lock (Noema n-2318, C110/C194): 60 pool/production
    instances were reviewed DONE by BOTH sides (pusher stuck files) because the
    single review slot had no visible claim -- each side ran its checks blind.
    Before reviewing, the reviewer takes this claim: review_claim {by, at, expires}
    in the instance front matter, committed so the other side sees the named holder.
    A second reviewer while the claim is live is refused (here and at review()
    stamp time); the same reviewer re-entering refreshes it; an expired claim is
    taken over with the previous holder named in history; the stamp releases it."""
    p = inst_path(iid); fm, body = read(p)
    if fm.get("lifecycle") not in ("SUBMITTED", "SEALED", "IN_REVIEW"):
        raise SystemExit(f"review-claim {iid} refused: lifecycle {fm.get('lifecycle')} (only SUBMITTED/SEALED/IN_REVIEW runs are reviewed)")
    if by == fm.get("claimed_by"): raise SystemExit("reviewer is the maker")
    if _LANE_WORKER_RX.match(by or ""):
        raise SystemExit(f"review-claim refused: {by} is a lane worker claim id — workers never review; "
                         f"the side-chat agent claims (--by <Lane>-agent / <side>-<Lane>-agent)")
    if not _review_by_ok(fm, by):  # GAPS-0036: the claim mark must name its holder's side/agent too
        raise SystemExit(f"review-claim refused: {by!r} names no side or side-chat agent — claim as "
                         f"--by ravi-.../noema-... or <Lane>-agent")
    _pm = paired_maker_refusal(fm, by)   # GAPS-0536: paired maker may not even hold the claim
    if _pm: raise SystemExit(f"review-claim refused: {iid} {_pm}")
    live = _live_review_claim(fm)
    if live and live.get("by") != by:
        raise SystemExit(f"review-claim refused: {iid} already review-claimed by {live.get('by')} "
                         f"until {live.get('expires')} (MAIN-2022l, C110/C194) — one reviewer at a time")
    t = now(); exp = t + dt.timedelta(minutes=ttl_min)
    prev = (fm.get("review_claim") or {}).get("by")
    fm["review_claim"] = {"by": by, "at": iso(t), "expires": iso(exp)}
    note = f"review-claim by {by} expires {iso(exp)}"
    if prev and prev != by: note += f" (takeover from expired claim by {prev})"
    fm.setdefault("history", []).append(f"{iso(t)} {note}")
    write(p, fm, body)
    return f"{iid} review-claimed by {by} until {iso(exp)} — commit the instance so the other side sees the claim"

def _adjudicate_fallback_done(iid, p, fm, body, by, evidence):
    """ADJUDICATE-0857 (OPS-LANE-WAKEUP-ravi-R1, Noema n-2418): a TEST round
    fallback-stamped DONE/yes (reviewed_by_fallback recorded, D59 judgment
    fallback) whose own deliverable checks fail on rerun had no engine move
    back -- review() hit DONE->REJECTED not allowed, so the honest verdict
    could only be hand-edited or left standing. Adjudication is that move,
    gated like unkill: DONE + verdict no only (caller), test rounds only
    (a production DONE still owes work, so its redo is a design decision,
    never silently dropped here), prior stamp must be a fallback yes, the
    adjudicator is neither maker / maker lane / input producer
    (fallback_refusal), nor the prior stamper or their lane, nor the
    deterministic check-review identity; and the ENGINE reruns the pinned
    deliverable checks -- at least one check must actually exit non-zero
    (green checks, no checks, skipped checks, or an unresolved pin alone
    never flip a DONE). The prior stamp is preserved verbatim under
    `adjudication`, reviewed_at/review_wait_minutes keep the original
    stamp's values, history records DONE->REJECTED, and no -R redo is
    minted: a rejected test round's next round is a lead mint decision
    (superseding rounds may already exist), not an automatic copy of a
    superseded version. Star ledger: REJECTED earns no star, and a
    fallback judgment stamp earned none either (D59), so no star moves."""
    if (fm.get("run_kind") or "test") != "test":
        raise SystemExit(f"review {iid} refused: DONE adjudication is test rounds only "
                         f"(run_kind {fm.get('run_kind')!r}); a production DONE owes a redo design, not a silent restamp")
    prior = fm.get("review") if isinstance(fm.get("review"), dict) else {}
    if not fm.get("reviewed_by_fallback") or prior.get("verdict") != "yes":
        raise SystemExit(f"review {iid} refused: DONE stamp is not a fallback yes "
                         f"(reviewed_by_fallback {fm.get('reviewed_by_fallback')!r}, prior verdict {prior.get('verdict')!r}) — "
                         f"only a fallback stamp contradicted by its checks is adjudicable")
    if by == "check-review":
        raise SystemExit("review refused: check-review is the deterministic stamp identity; adjudication is a named reviewer")
    _why = fallback_refusal(fm, by)
    if _why: raise SystemExit(f"review refused: adjudicator {by} — {_why}")
    if by == prior.get("by") or (_lane_tok(by) and _lane_tok(by) == _lane_tok(prior.get("by"))):
        raise SystemExit(f"review refused: adjudicator {by} is the prior fallback stamper {prior.get('by')!r} or their lane — "
                         f"adjudication is independent of the stamp it overturns")
    if not evidence or len(evidence.strip()) < 8:
        raise SystemExit("review adjudication needs the evidence (--evidence TEXT, >=8 chars)")
    import pinned_checks as _pc
    _green, _lines = _pc.run_checks(fm, os.getcwd())
    _failed = [l for l in _lines if re.match(r"^check .+ exit [1-9]\d*$", l)]
    if not _failed:
        raise SystemExit(f"review {iid} refused: pinned deliverable checks do not contradict the DONE stamp "
                         f"({'; '.join(l for l in _lines if l.startswith(('check ', 'UNRESOLVED', 'skip '))) or 'no checks ran'}) — "
                         f"adjudication needs a check exit non-zero on rerun")
    t = now()
    fm["adjudication"] = {"prior_review": prior, "prior_reviewed_at": fm.get("reviewed_at"),
                          "reviewed_by_fallback": fm.get("reviewed_by_fallback"),
                          "check_lines": [l for l in _lines if l.startswith("check ")],
                          "by": by, "verdict": "no", "evidence": evidence, "at": iso(t)}
    fm["review"] = {"by": by, "verdict": "no", "evidence": evidence, "at": iso(t)}
    move(fm, "REJECTED", f"adjudication of fallback stamp by {prior.get('by')}: {evidence}", via_adjudication=True)
    write(p, fm, body)
    return (f"REJECTED {iid} adjudicated fallback DONE->REJECTED ({'; '.join(_failed)}); "
            f"no redo minted — remint/next round is a lead decision")

_QUEUED_CITE_RX = re.compile(r"(queued|not landed|no ledger|nonexistent|no job_id)[^.]*?\b([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+)\b|\b([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+)\b[^.]*?(queued|not landed|no ledger|nonexistent|no job_id)", re.I)
def _plans_root():
    return os.path.dirname(os.path.abspath(INST))
def _jobid_state(jobid):
    """QUEUEDCIT-0305 (OPS-LANE-RESPOND-noema-R14-R2, A-717): a citation's
    landing state from this tree: 'landed' (ledger entry), 'queued'
    (pusher queue/inflight), or None (unknown here)."""
    root = _plans_root()
    for f in glob.glob(os.path.join(root, "jobs", "ledger", "*.json")):
        try:
            if jobid in open(f).read(): return "landed"
        except OSError: pass
    for name in ("QUEUE.jsonl", "INFLIGHT.jsonl"):
        f = os.path.join(root, "context", "gitq", name)
        try:
            if os.path.isfile(f) and jobid in open(f).read(): return "queued"
        except OSError: pass
    return None
def _queued_citations(evidence):
    out = []
    for m in _QUEUED_CITE_RX.finditer(evidence or ""):
        jid = m.group(2) or m.group(3)
        if jid and jid not in out: out.append(jid)
    return out
def _queued_citation_refusal(evidence):
    """QUEUEDCIT-0305: cross-review may not reject solely on a citation
    that is queued-not-landed (wait for landing / recheck at head) or
    already landed (stale evidence). An independent defect must be
    stated without the queued citation."""
    for jid in _queued_citations(evidence):
        st = _jobid_state(jid)
        if st == "queued":
            return (f"review refused: evidence cites {jid} as queued/not landed, but {jid} is in the "
                    f"pusher queue — queued is not a defect; wait for landing or recheck at head "
                    f"before stamping no (QUEUEDCIT-0305)")
        if st == "landed":
            return (f"review refused: evidence cites {jid} as queued/nonexistent, but {jid} has a "
                    f"ledger entry (landed) — stale evidence; recheck at head before stamping no "
                    f"(QUEUEDCIT-0305)")
    return None

def _adjudicate_premature_rejection(iid, p, fm, body, by, evidence):
    """QUEUEDCIT-0305 symmetric adjudication: a REJECTED stamp whose sole
    cited defect was a queued-not-landed citation, now landed, with pinned
    deliverable checks rerun green, flips REJECTED->DONE through review()
    verdict yes. Prior stamp preserved under adjudication; adjudicator is
    neither maker/maker lane nor prior stamper/lane; other-side gate in
    _review_gate still applies. Any other REJECTED stands."""
    prior = fm.get("review") if isinstance(fm.get("review"), dict) else {}
    if prior.get("verdict") != "no":
        raise SystemExit(f"review {iid} refused: REJECTED stamp verdict {prior.get('verdict')!r} is not a rejection to adjudicate")
    cited = _queued_citations(prior.get("evidence") or "")
    landed = [j for j in cited if _jobid_state(j) == "landed"]
    if not landed:
        raise SystemExit(f"review {iid} refused: prior rejection cites no queued citation now landed "
                         f"(cited {cited or 'none'}) — only a premature queued-citation rejection is adjudicable (QUEUEDCIT-0305)")
    if by == "check-review" or by == prior.get("by") or (_lane_tok(by) and _lane_tok(by) == _lane_tok(prior.get("by"))):
        raise SystemExit(f"review refused: adjudicator {by} is the prior stamper {prior.get('by')!r}, their lane, or check-review")
    if not evidence or len(evidence.strip()) < 8:
        raise SystemExit("review adjudication needs the evidence (--evidence TEXT, >=8 chars)")
    import pinned_checks as _pc
    _green, _lines = _pc.run_checks(fm, os.getcwd())
    _checks = [l for l in _lines if l.startswith("check ")]
    if not _checks or any(not re.match(r"^check .+ exit 0$", l) for l in _checks):
        raise SystemExit(f"review {iid} refused: pinned deliverable checks not green on rerun "
                         f"({'; '.join(_checks) or 'no checks ran'}) — premature-rejection adjudication needs green checks")
    t = now()
    fm["adjudication"] = {"prior_review": prior, "prior_reviewed_at": fm.get("reviewed_at"),
                          "landed_citations": landed, "check_lines": _checks,
                          "by": by, "verdict": "yes", "evidence": evidence, "at": iso(t)}
    fm["review"] = {"by": by, "verdict": "yes", "evidence": evidence, "at": iso(t)}
    fm["reviewed_at"] = iso(t)
    move(fm, "DONE", f"adjudication of premature queued-citation rejection by {prior.get('by')}: {evidence}", via_adjudication=True)
    write(p, fm, body)
    return f"DONE {iid} adjudicated premature REJECTED->DONE (landed {', '.join(landed)}; checks green)"


def _redo_retarget(new, iid, rid):
    """A-1288 (REG15-R): a redo is its own instance, so own-instance output
    paths copied from the rejected original must name the -R copy, never
    the rejected files (critique C17/C65). Retarget only iid as a whole
    path segment / file stem (iid/, iid.md, iid.files/) in the output
    fields; foreign-instance paths (inputs, producers) and longer ids
    sharing the prefix stay untouched. Source/depends fields never move."""
    rx = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(iid) +
                    r"(?=(?:\.files/|\.md(?:\b|$)|/|\s|'|\"|;|:|\)|\]|$))")
    def rt(v):
        if isinstance(v, str):
            return rx.sub(rid, v)
        if isinstance(v, list):
            return [rt(x) for x in v]
        if isinstance(v, dict):
            return {k: rt(x) for k, x in v.items()}
        return v
    for k in ("target_files", "may_create_paths"):
        if k in new:
            new[k] = rt(new[k])
    if isinstance(new.get("deliverables"), list):
        new["deliverables"] = [
            ({kk: (rt(vv) if kk in ("path", "check") else vv) for kk, vv in d.items()}
             if isinstance(d, dict) else d)
            for d in new["deliverables"]]
    for k in list(new):
        if any(tok in k.lower() for tok in
               ("plate", "image", "provenance", "mask", "overlay", "submit")):
            new[k] = rt(new[k])
    return new


def review(iid, by, verdict, evidence, hold=""):
    if hold and verdict != "no": raise SystemExit("review --hold only with verdict no (C113 held redo)")
    p = inst_path(iid); fm, body = read(p)
    if by == fm.get("claimed_by"): raise SystemExit("reviewer is the maker")
    if fm.get("lifecycle") == "DONE":
        # ADJUDICATE-0857: the only review move on DONE is verdict-no
        # adjudication of a fallback stamp (see _adjudicate_fallback_done);
        # a second yes / restamp stays refused, now named instead of a bare
        # transition error after in-memory mutation.
        if verdict != "no":
            raise SystemExit(f"review {iid} refused: lifecycle DONE (only verdict no adjudication of a fallback stamp restamps a DONE)")
        if hold:
            raise SystemExit(f"review {iid} refused: adjudication mints no redo, --hold has nothing to hold")
        _review_gate(fm, by, verdict, evidence)
        _rc = _live_review_claim(fm)
        if _rc and _rc.get("by") != by:
            raise SystemExit(f"review refused: {iid} review-claimed by {_rc.get('by')} until {_rc.get('expires')} "
                             f"(MAIN-2022l double-review lock, C110/C194) — one reviewer at a time")
        return _adjudicate_fallback_done(iid, p, fm, body, by, evidence)
    if fm.get("lifecycle") == "REJECTED":
        if verdict != "yes":
            raise SystemExit(f"review {iid} refused: lifecycle REJECTED (only verdict yes adjudication of a premature queued-citation rejection restamps it)")
        if hold:
            raise SystemExit(f"review {iid} refused: adjudication mints no redo, --hold has nothing to hold")
        _review_gate(fm, by, verdict, evidence)
        return _adjudicate_premature_rejection(iid, p, fm, body, by, evidence)
    if fm.get("lifecycle") not in ("SUBMITTED", "SEALED", "IN_REVIEW"):
        raise SystemExit(f"review {iid} refused: lifecycle {fm.get('lifecycle')} "
                         f"(only SUBMITTED/SEALED/IN_REVIEW runs are reviewed; DONE only via fallback adjudication)")
    if verdict == "no":
        _qr = _queued_citation_refusal(evidence)
        if _qr: raise SystemExit(_qr)
    _review_gate(fm, by, verdict, evidence)
    _rc = _live_review_claim(fm)
    if _rc and _rc.get("by") != by:
        raise SystemExit(f"review refused: {iid} review-claimed by {_rc.get('by')} until {_rc.get('expires')} "
                         f"(MAIN-2022l double-review lock, C110/C194) — one reviewer at a time; "
                         f"take the claim first: side_review.py claim {iid} --by <Lane>-agent")
    fm.pop("review_claim", None)  # stamp releases the claim (MAIN-2022l)
    if fm.get("lifecycle") in ("SUBMITTED", "SEALED"): move(fm, "IN_REVIEW", f"by {by}", via_in_review=True)
    t = now(); fm["reviewed_at"] = iso(t)  # D15: top-level stamp, wait decomposition
    if fm.get("reassigned_from") and fm.get("reassigned_to") in FALLBACK_TARGETS and by != "check-review":
        # REVFALLBACK-0034: visible record for star_ledger (D59: judgment fallback drains, no star
        # unless the stamp is the other side's own cross-review).
        _age = fm.get("review_wait_minutes")
        fm["reviewed_by_fallback"] = f"{_lane_tok(by) or by} after {round(_age) if _age is not None else '?'}m deadline"
    if fm.get("done_at"):
        fm["review_wait_minutes"] = round((t - parse_t(fm["done_at"])).total_seconds() / 60, 1)
    fm["review"] = {"by": by, "verdict": verdict, "evidence": evidence, "at": fm["reviewed_at"]}
    if verdict == "yes":
        move(fm, "DONE", via_review=True); write(p, fm, body)
        best_output_record_pass(fm)  # C452/A-615 carry best output forward
        return None
    move(fm, "REJECTED", evidence, via_review=True); write(p, fm, body)
    if iid.endswith("-R"):
        return f"ESCALATE {iid}: second failure — diagnose type vs input, no third blind retry"
    new = dict(fm); rid = iid + "-R"
    # A-987 (REG11-R): critique + side_review(s) + maker_run are earned by THIS
    # copy's mint/run, never inherited -- copying them let the redo open
    # CLAIMABLE on the rejected original's pass1/pass2 (audit C65 shape).
    for k in ("review", "reviewed_at", "review_wait_minutes", "history", "seal_output", "style_sha", "review_claim", "step_stamps", "step_stamps_missing", "critique", "side_review", "side_reviews", "claimed_head"): new.pop(k, None)  # GAPS-0836 redo starts a fresh timeline; claimed_head is the rejected claim's head
    # A-1288 (REG15-R): identity/clock stamps are stamped '' (critique C43
    # reads absent as None, not empty), and the skill pin pair is KEPT --
    # it pins the type's injected skill for this copy too (C51/C65);
    # popping it left the redo unpinned. Own-instance output paths
    # retarget to the -R copy (C17/C65), never the rejected original.
    for k in ("claimed_by", "claimed_at", "done_at", "own_minutes", "kill_at", "maker_run"):
        new[k] = ""
    _redo_retarget(new, iid, rid)
    trail = list(fm.get("attempt_history") or []) + [{"id": iid, "by": fm.get("claimed_by"), "at": fm["review"]["at"], "verdict": verdict, "cause": evidence}]
    new.update(instance_id=rid, redo_of=iid, not_by=[fm.get("claimed_by")], reviewer_cause=evidence, attempt_history=trail, lifecycle="PLANNED")
    move(new, "PENDING", f"redo of {iid}", via_pending=True)
    if hold:  # C113: redo meant to be held must never pass through CLAIMABLE
        move(new, "HELD", "held redo: " + hold, held_on="manual hold: " + hold)
    write(inst_path(rid), new, body); return rid

def seal_evidence(fm):
    """watchdog1153 (r-1049 seal-race): a CLAIMED/RUNNING instance past kill_at
    whose seal already landed in this tree must not flip KILLED. Evidence =
    submit note in an hq inbox AND every non-note deliverable path present
    (or done_at+seal_output already stamped). Note alone or outputs alone
    (pre-created at mint) prove nothing. Returns the evidence string or None."""
    claimed = parse_t(fm["claimed_at"]) if fm.get("claimed_at") else None
    if fm.get("done_at") and fm.get("seal_output"):
        # watchdog1158: a prior attempt's stamps survive reactivate; only a
        # done_at inside THIS claim is evidence, stale stamps prove nothing.
        if claimed and parse_t(fm["done_at"]) < claimed: return None
        return f"done_at {fm['done_at']} seal_output {fm['seal_output']}"
    iid = fm.get("instance_id", "")
    hq = os.path.join(os.path.dirname(INST), "hq")
    notes = sorted(glob.glob(os.path.join(hq, "inbox_*", iid + "-submit.md"))
                   + glob.glob(os.path.join(INST, iid + ".files", "submit.md")))   # MINTGATE contract path
    # watchdog1158: a submit note older than this claim is a prior attempt's
    # note (reactivate keeps it); it must not spare a stalled re-claim forever.
    if claimed:
        notes = [n for n in notes if dt.datetime.fromtimestamp(os.path.getmtime(n), dt.timezone.utc) >= claimed]
    if not notes: return None
    outs = [d["path"] for d in fm.get("deliverables") or []
            if isinstance(d, dict) and d.get("path") and not _is_submit_note(d["path"])]
    if not outs or not all(_deliverable_present(o) for o in outs): return None
    return f"submit note {notes[0]} + {len(outs)} deliverable(s) present"

def kill_scan(at=None, side=None):
    """watchdog1913 (r-1294): owner side kills its own. A sided instance past
    kill_at with no in-tree seal evidence is UNDECIDED for any scanner whose
    --side does not match fm side (incl. no --side): the owning side may have
    sealed it with the push still lagging (u4p2-P1-ravi-R1 was killed twice
    cross-side that way). Seal-evidence flip to SUBMITTED stays cross-side:
    it only records what is already in tree. Side-less legacy instances keep
    the old behaviour so manual scans still clear them."""
    t = parse_t(at) if at else now(); out = []
    for p, fm, body in all_inst():
        if fm.get("lifecycle") in ("CLAIMED", "RUNNING") and fm.get("kill_at") and parse_t(fm["kill_at"]) <= t:
            ev = seal_evidence(fm)
            if ev:  # sealed in tree, lifecycle flip just has not landed: flip, never KILLED
                # watchdog1158: sparing alone deadlocks the instance CLAIMED past
                # kill_at forever (picker skips it, review() needs SUBMITTED).
                # Flip to SUBMITTED so the reviewer can stamp it (n-2180 shape).
                if not fm.get("done_at"):
                    fm["done_at"] = iso(t)
                    if fm.get("claimed_at"):
                        fm["own_minutes"] = round((t - parse_t(fm["claimed_at"])).total_seconds() / 60, 1)
                if not fm.get("seal_output"):
                    _outs = [d["path"] for d in fm.get("deliverables") or []
                             if isinstance(d, dict) and d.get("path") and not _is_submit_note(d["path"])]
                    fm["seal_output"] = _outs[0] if _outs else ev  # GAPS-0536: SUBMITTED write() needs the seal mark even on submit-note-only evidence
                move(fm, "SUBMITTED", f"kill-scan seal evidence ({ev}) past kill_at {fm['kill_at']}", via_seal=True)
                write(p, fm, body)
                print(f"kill-scan flipped {fm['instance_id']} -> SUBMITTED: seal evidence ({ev}); past kill_at {fm['kill_at']}")
                continue
            if fm.get("side") and fm["side"] != side:
                print(f"kill-scan undecided {fm['instance_id']}: side={fm['side']} scanner side={side or 'none'} past kill_at {fm['kill_at']} — owner side kills its own (r-1294)")
                continue
            move(fm, "KILLED", f"passed kill_at {fm['kill_at']} ({fm['kill_at_minutes']} min)", via_kill=True)
            fm["killed_count"] = fm.get("killed_count", 0) + 1; write(p, fm, body); out.append(fm["instance_id"])
    return out

def unkill(iid, note):
    """GAPS-0336 C193 (LIFECYCLE_GAPS row 14): a race/false kill of an instance
    whose seal already landed had no engine move back — P1 false kills were
    hand-edited into reverted_history/kill_reverted, a mark no gate checked.
    KILLED -> SUBMITTED only with seal evidence in tree (seal_evidence, the
    same test kill-scan uses) and a stated reason; stamps kill_reverted
    {at,note,evidence} on the instance. Plain state KILLED->SUBMITTED and
    evidence-free unkill both refuse; a genuinely stalled kill reactivates."""
    if not note or len(note.strip()) < 8: raise SystemExit("unkill needs the false-kill reason (--note TEXT, >=8 chars)")
    p = inst_path(iid); fm, body = read(p)
    if fm.get("lifecycle") != "KILLED":
        raise SystemExit(f"unkill {iid}: lifecycle {fm.get('lifecycle')} is not KILLED")
    ev = seal_evidence(fm)
    if not ev:
        raise SystemExit(f"unkill {iid} refused: no seal evidence in tree (done_at+seal_output, or submit note + deliverables present) — reactivate instead")
    fm["kill_reverted"] = {"at": iso(now()), "note": note.strip(), "evidence": ev}
    if not fm.get("done_at"): fm["done_at"] = iso(now())  # GAPS-0536: SUBMITTED carries its seal mark
    if not fm.get("seal_output"): fm["seal_output"] = ev
    move(fm, "SUBMITTED", f"kill reverted: {note.strip()} (seal evidence: {ev})", via_unkill=True)
    write(p, fm, body)
    return ev

def reactivate(iid, change):
    if not change or len(change) < 8: raise SystemExit("reactivate needs the change made (split/input/steps/estimate) — never re-run unchanged")
    p = inst_path(iid); fm, body = read(p)
    if fm.get("lifecycle") not in ("KILLED", "ESCALATED", "BLOCKED", "FAILED", "HELD"):
        raise SystemExit(f"reactivate {iid}: lifecycle {fm.get('lifecycle')} is not KILLED/ESCALATED/BLOCKED/FAILED/HELD — plain state moves stay refused")
    if fm.get("killed_count", 0) >= 2 and fm.get("lifecycle") == "KILLED":
        move(fm, "ESCALATED", "killed twice", via_escalate=True); write(p, fm, body); raise SystemExit(f"{iid} killed twice -> ESCALATED: diagnose type vs input")
    fm.setdefault("attempt_history", []).append({"id": iid, "by": fm.get("claimed_by"), "at": iso(now()), "verdict": "killed/reactivated", "cause": change})
    for k in ("claimed_by", "claimed_at", "claimed_head", "kill_at", "skill_path", "skill_sha", "style_sha", "step_stamps", "step_stamps_missing"): fm.pop(k, None)  # GAPS-0836 fresh timeline per attempt  # TLDR-1232: stale claimed_head would duplicate/refuse next claim
    fm["attempts"] = fm.get("attempts", 0) + 1; fm.setdefault("changes", []).append(change)
    move(fm, "CLAIMABLE", f"attempt {fm['attempts']}: {change}", via_reactivate=True)
    # MAIN-0440: a reactivated job whose inputs are not ready goes back to HELD on them (readiness
    # format), never CLAIMABLE on a missing producer; its chain strikes restart.
    st = {f["instance_id"]: f.get("lifecycle") for _, f, _ in all_inst()}
    miss = [d for d in fm.get("depends_on_instances") or [] if st.get(d) not in ("DONE", "LANDED", "CONDENSED")]
    srcs = [x["path"] for x in fm.get("source") or [] if isinstance(x, dict) and x.get("path") and not os.path.exists(x["path"])]
    fm["chain_strikes"] = 0
    # queueR222/n-2119: the upstream fix that unblocks a job changes its source
    # files, so reactivate re-pins source shas to the files as they now are and
    # clears the stale held_on text; a pin naming pre-fix blobs is theatre.
    import hashlib as _hl
    for s in fm.get("source") or []:
        if isinstance(s, dict) and s.get("path") and os.path.exists(s["path"]):
            _data = open(s["path"], "rb").read()
            # queueR229: source pins are git blob sha1 (40 hex) tree-wide;
            # a sha256 re-pin can never match the tree blob it names.
            s["sha"] = _hl.sha1(b"blob %d\0" % len(_data) + _data).hexdigest()
    if "flaw_checks" not in fm:  # pre-gate mint: stamp as mint now does
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import right_first_time as _rft_mod
        _rft_mod.stamp(fm)
    _rft = [] if (miss or srcs) else right_first_time_errs(fm) + best_output_errs(fm)
    if miss or srcs:
        move(fm, "HELD", "waiting " + ",".join(miss + srcs), held_on=",".join(miss + srcs))
    elif _rft:
        # C446/A-483: a reactivated job re-enters CLAIMABLE only right
        # first time (inputs pin-pass, one owner/lane, critique >=2,
        # flaw check carried); otherwise HELD on the named fault.
        move(fm, "HELD", "right-first-time: " + "; ".join(_rft),
             held_on="right-first-time/best-output")
    else:
        fm["held_on"] = ""
    write(p, fm, body)

def invalidate(iid, reason):
    """mark iid and every transitive dependent INVALIDATED; returns ids; caller re-mints / runs readiness"""
    deps = {}
    for _, fm, _ in all_inst():
        for d in fm.get("depends_on_instances") or []: deps.setdefault(d, []).append(fm["instance_id"])
    out, todo = [], [iid]
    while todo:
        x = todo.pop(); p = inst_path(x); fm, body = read(p)
        if fm.get("lifecycle") in ("INVALIDATED", "CANCELLED", "CONDENSED"): continue
        move(fm, "INVALIDATED", reason if x == iid else f"upstream {iid} invalidated", via_invalidate=True); write(p, fm, body); out.append(x)
        todo += deps.get(x, [])
    readiness(); return out

def cancel(iid, reason):
    """mark iid CANCELLED and every transitive dependent INVALIDATED; returns ids (GAPS-1936)"""
    if not (reason or "").strip(): raise SystemExit(f"{iid}: cancel needs --reason TEXT")
    deps = {}
    for _, fm, _ in all_inst():
        for d in fm.get("depends_on_instances") or []: deps.setdefault(d, []).append(fm["instance_id"])
    out, todo = [], [iid]
    while todo:
        x = todo.pop(); p = inst_path(x); fm, body = read(p)
        if fm.get("lifecycle") in ("INVALIDATED", "CANCELLED", "CONDENSED"): continue
        if x == iid: move(fm, "CANCELLED", reason, via_cancel=True)
        else: move(fm, "INVALIDATED", f"upstream {iid} cancelled", via_invalidate=True)
        write(p, fm, body); out.append(x)
        todo += deps.get(x, [])
    readiness(); return out

# ---------- selftest ----------
def selftest():
    global TYPES, INST
    _types0, _inst0 = TYPES, INST
    d = tempfile.mkdtemp(); TYPES = os.path.join(d, "types"); INST = os.path.join(d, "inst")
    os.environ["SZ_MINT_CAP"] = "999"  # backlog-freeze plants set cap 2 locally (Hadi 17:20)
    # manifesto 17:00 cwd pollution: planted deliverable paths are
    # jobs-root-relative (plans/job_instances/<id>/out.txt) and seal /
    # kill_scan resolve them against cwd, so a run from polish/ wrote
    # SEALED1/STALE1/SEALGATE/SEALDIR/OUTONLY into the real tree — and the
    # next run then found SEALGATE's output already present and failed its
    # absent-deliverable refusal case. Run inside the temp dir instead;
    # snapshot the caller's planted-id paths and plant-check at the end
    # that they are untouched (names only: lanes mint real instances
    # concurrently, so a whole-tree snapshot would false-fail).
    _cwd0 = os.getcwd()
    def _planted_snapshot():
        snap = {}
        for _x in ("SEALED1", "NOTEONLY", "OUTONLY", "STALE1", "SEALGATE", "SEALDIR"):
            _p = os.path.join(_cwd0, "plans", "job_instances", _x)
            for _r, _ds, _fs in os.walk(_p):
                for _f in _fs:
                    _fp = os.path.join(_r, _f); _st = os.stat(_fp)
                    snap[_fp] = (_st.st_mtime_ns, _st.st_size)
            if os.path.isdir(_p): snap[_p + "/"] = None
        return snap
    _before = _planted_snapshot()
    # RFT-FIXTURE (C446/A-483 gate landed f62becd5, tightened 2c94fc95,
    # after these plants were written): a real type carries owner and a
    # real round -- redo rounds included -- carries two independent
    # critique passes before readiness may flip it CLAIMABLE. The planted
    # fixtures predate that gate, so readiness() refused every plant
    # (selftest AssertionError [] at "B held on A"). Give each planted
    # round what a real one carries -- owner from the type vocab, passes
    # 1+2 by two distinct critics in record()'s entry shape, judged by the
    # real critique_ok/right_first_time path -- so the
    # dependency/lifecycle plants test what they name. The gate is
    # untouched; CRIT*/PAIR* plants (they record their own passes to test
    # the critique gate / physical-minter rule) and rounds already
    # carrying passes stay as minted.
    def _fixture_crit(_iid):
        if not isinstance(_iid, str) or not os.path.exists(inst_path(_iid)):
            return
        try:
            _fm, _bd = read(inst_path(_iid))
        except Exception:
            return
        if not _fm.get("owner"):
            _fm["owner"] = "lane"; write(inst_path(_iid), _fm, _bd)
        if _iid.startswith(("CRIT", "PAIR")) or (_fm.get("critique") or []):
            return
        import mint_critique as _mc
        # pass entries in the exact record() shape; pass 1 at the round's
        # own creation for redos (A-987 own_passes) else two minutes ago,
        # pass 2 61 s later (GATE4 <60s rule); critique_ok judges them.
        _t1 = _mc.redo_created_at(_fm) or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=2))
        _t2 = _t1 + dt.timedelta(seconds=61)
        _fm["critique"] = [
            {"pass": 1, "by": "selftest-critic-a", "at": _t1.isoformat(timespec="seconds"),
             "verdict": "clean", "note": "selftest fixture pass 1"},
            {"pass": 2, "by": "selftest-critic-b", "at": _t2.isoformat(timespec="seconds"),
             "verdict": "clean", "note": "selftest fixture pass 2"}]
        write(inst_path(_iid), _fm, _bd)
    _mint_raw, _readiness_raw = globals()["mint"], globals()["readiness"]
    def mint(tid, fill):
        _iid = _mint_raw(tid, fill); _fixture_crit(_iid); return _iid
    def readiness(*a, **k):
        # engine-made redo rounds (review no -> <id>-R) start with no
        # passes (A-987); a real redo is critiqued before it is offered,
        # so the fixture critiques open redos just before readiness reads.
        for _p in glob.glob(os.path.join(INST, "*-R*.md")):
            _fixture_crit(os.path.basename(_p)[:-3])
        return _readiness_raw(*a, **k)
    os.chdir(d)
    os.makedirs(os.path.join(TYPES, "json"))
    write(os.path.join(TYPES, "json", "T-FILL.md"), {"type_id": "T-FILL", "version": 1, "kind": "atomic", "children": [], "subgroup": "audio-line",
          "default_lane": "context", "side_chats": ["context"], "filter_tags": ["json", "beat"], "estimated_minutes": 8}, "# body\n")
    os.makedirs(os.path.join(d, "src")); open(os.path.join(d, "src", "t.md"), "w").write("x")
    ok = 0
    def expect_fail(fn, *a):
        try: fn(*a)
        except SystemExit: return 1
        raise AssertionError(f"{fn.__name__} should fail")
    ok += expect_fail(mint, "T-FILL", {"objective": "x", "source": [], "target_files": ["u.json"]})       # empty source refused
    ok += expect_fail(mint, "T-FILL", {"instance_id": "LBL-ravi-REG7", "objective": "REGRESSION round REG5 re-test", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]})  # A-275 stale REG5 label on REG7 id refused
    assert mint("T-FILL", {"instance_id": "LBL-ravi-REG7", "objective": "REGRESSION round REG7 re-test", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]}) == "LBL-ravi-REG7"; ok += 1  # A-275 matching label mints
    assert mint("T-FILL", {"instance_id": "LBL-ravi-R8", "objective": "test round R8 remint of round R6", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]}) == "LBL-ravi-R8"; ok += 1  # A-275 prior-round mention after correct self-label mints
    # A-882 plants: remint auto-invalidates superseded flagged PENDING copies
    def _sup_fixture(iid, lifecycle="PENDING", verdict="flagged"):
        _fm = {"instance_id": iid, "type_id": "T-FILL", "lifecycle": lifecycle, "kind": "atomic", "children": [],
               "run_kind": "test", "side": "noema" if "-noema-" in iid else "ravi",
               "critique": [{"pass": 1, "by": "ravi-mint", "verdict": "clean", "note": "x"},
                            {"pass": 2, "by": "noema-pass2", "verdict": verdict, "note": "flaw"}],
               "history": ["x PLANNED->PENDING minted"]}
        try: write(inst_path(iid), _fm, "# body\n")
        except SystemExit: open(inst_path(iid), "w").write("---\n" + yaml.safe_dump(_fm, sort_keys=False) + "---\n# body\n")
    _sup_fixture("SUPX-ravi-R1"); _sup_fixture("SUPX-noema-R1")
    _sup_fixture("SUPX-ravi-R2", lifecycle="CLAIMABLE")     # not PENDING: untouched
    _sup_fixture("SUPX-noema-R0", verdict="fixed")          # latest critique fixed: untouched
    _sup_fixture("SUPY-ravi-R1")                            # other slot: untouched
    assert mint("T-FILL", {"instance_id": "SUPX-ravi-R3",
                           "objective": "test round R3 remint; SUPX-ravi-R1 and SUPX-noema-R1 deleted",
                           "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]}) == "SUPX-ravi-R3"; ok += 1
    assert read(inst_path("SUPX-ravi-R1"))[0]["lifecycle"] == "INVALIDATED" \
        and read(inst_path("SUPX-noema-R1"))[0]["lifecycle"] == "INVALIDATED"; ok += 1  # flagged PENDING pair auto-invalidated
    assert read(inst_path("SUPX-ravi-R3"))[0]["superseded_invalidated"] == ["SUPX-noema-R1", "SUPX-ravi-R1"]; ok += 1  # mark on the remint
    assert read(inst_path("SUPX-ravi-R2"))[0]["lifecycle"] == "CLAIMABLE" \
        and read(inst_path("SUPX-noema-R0"))[0]["lifecycle"] == "PENDING" \
        and read(inst_path("SUPY-ravi-R1"))[0]["lifecycle"] == "PENDING"; ok += 1  # CLAIMABLE / fixed / other slot untouched
    assert inst_path("SUPX-ravi-R1") in mint_files("SUPX-ravi-R3"); ok += 1  # invalidation rides the mint commit
    ok += expect_fail(mint, "T-FILL", {"instance_id": "SUPZ-ravi-R3",
                                       "objective": "test round R3 remint; SUPY-ravi-R1 deleted",
                                       "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]})  # false deletion claim refused
    assert read(inst_path("SUPY-ravi-R1"))[0]["lifecycle"] == "PENDING" \
        and not os.path.exists(inst_path("SUPZ-ravi-R3")); ok += 1  # refusal mutates nothing
    mint("T-FILL", {"instance_id": "SKEW1", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "version": 99, "estimated_minutes": 99, "default_lane": "other"})
    _sk = read(inst_path("SKEW1"))[0]
    assert _sk["version"] == 1 and _sk["type_version"] == 1 and _sk["estimated_minutes"] == 8 and _sk["default_lane"] == "context"; ok += 1  # A-282 stale embedded snapshot in fill never overwrites current type file
    assert _sk["source"] == [{"path": "src/t.md", "sha": "abc"}] and _sk["objective"] == "x"; ok += 1  # A-282 instance keys survive the type-owned restore (FRESH-CHECK source undeclared)
    # r-2412/n-3070: kind/children are type-owned; a fill stamping either
    # refuses at mint (children survived fm.update(fill) on an atomic type,
    # kind survived on a kindless type), and parent_instance must name a
    # composite parent when the parent is on the tree.
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADKIND1", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "kind": "composite", "children": ["A", "B"]})  # r-2412 fill kind+children refused
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADKIND2", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "children": ["A"]})  # r-2412 atomic-with-children refused
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADKIND3", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "kind": "atomic"})  # r-2412 identical kind still refused (clone fills strip it)
    assert mint("T-FILL", {"instance_id": "KINDOK", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]}) == "KINDOK"; ok += 1  # r-2412 legitimate mint passes, kind inherited
    assert read(inst_path("KINDOK"))[0]["kind"] == "atomic" and read(inst_path("KINDOK"))[0]["children"] == []; ok += 1  # r-2412 kind+children from type file alone (C102 complete mark)
    ok += expect_fail(mint, "T-FILL", {"instance_id": "CHILDATOMIC", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "parent_instance": "KINDOK"})  # r-2412 atomic parent refused
    write(inst_path("COMP1"), {"instance_id": "COMP1", "type_id": "T-FILL", "kind": "composite", "children": [], "lifecycle": "HELD", "held_on": "manual hold: composite fixture (r-2412)"}, "# body\n")
    assert mint("T-FILL", {"instance_id": "CHILDCOMP", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "parent_instance": "COMP1"}) == "CHILDCOMP"; ok += 1  # r-2412 composite parent mints
    ok += expect_fail(mint, "T-FILL", {"instance_id": "CHILDSELF", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "parent_instance": "CHILDSELF"})  # r-2412 self-parent refused
    assert mint("T-FILL", {"instance_id": "CHILDFUTURE", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "parent_instance": "FUTURE-PARENT"}) == "CHILDFUTURE"; ok += 1  # r-2412 parent not on tree yet: not checkable, mint-ahead stays legal
    ok += expect_fail(mint, "T-FILL", {"objective": "x", "source": [{"path": "src/t.md"}], "target_files": ["u.json"]})  # json w/o paths
    ok += expect_fail(mint, "T-FILL", {"objective": "x", "source": [{"path": "src/t.md", "sha": ""}], "target_files": ["u.md"]})  # n-1951 empty sha refused
    ok += expect_fail(mint, "T-FILL", {"objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "lead_inbox": "plans/hq/inbox_ravi"})  # n-1951 path lead_inbox refused
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADNOTE", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["plans/hq/inbox_ravi/BADNOTE-submit.md"], "deliverables": [{"kind": "hq_note", "path": "plans/hq/inbox_ravi/BADNOTE-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/ravi/BADNOTE-submit.md --instance BADNOTE --keys result"}]})  # queueR207 check/target inbox mismatch refused
    _gn = mint("T-FILL", {"instance_id": "GOODNOTE", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["plans/hq/inbox_ravi/GOODNOTE-submit.md"], "deliverables": [{"kind": "hq_note", "path": "plans/hq/inbox_ravi/GOODNOTE-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/GOODNOTE-submit.md --instance GOODNOTE --keys result"}]}); assert _gn == "GOODNOTE"; ok += 1  # queueR207 matching note path mints
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADSHELL", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "deliverables": [{"kind": "balloons_effects_briefs", "path": "u.md", "check": "python3 -c 'import sys; sys.exit(0 if \"panel's purpose\" else 1)' u.md"}]})  # C313/A-1237 apostrophe-in-text check refused at mint
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BADPATH", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "deliverables": [{"kind": "checklist", "path": "u.md", "check": "jq -e . plans/job_instances/BADPATH.files/panel_ids.txt"}]})  # queueR273 check reads unminted .files path refused
    _gp = mint("T-FILL", {"instance_id": "GOODPATH", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["plans/job_instances/GOODPATH/render-1.png", "u.md"], "deliverables": [{"kind": "render_set", "path": "plans/job_instances/GOODPATH/render", "check": "python3 -c \"import glob; assert glob.glob('plans/job_instances/GOODPATH/render-*.png')\""}]}); assert _gp == "GOODPATH"; ok += 1  # queueR273 glob prefix of a target mints
    write(inst_path("PRODUCER1"), {"instance_id": "PRODUCER1", "type_id": "T-FILL", "lifecycle": "HELD", "kind": "atomic", "children": [], "held_on": "manual hold: producer fixture (GAPS-0436)",
          "target_files": ["plans/context/units/unit-11/HADI_FEEDBACK_PRODUCER1.md"]}, "# body\n")
    _pp = mint("T-FILL", {"instance_id": "HELDPATH", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "depends_on_instances": ["PRODUCER1"], "deliverables": [{"kind": "hq_note", "path": "u.md", "check": "grep -q . plans/context/units/unit-11/HADI_FEEDBACK_PRODUCER1.md"}]}); assert _pp == "HELDPATH"; ok += 1  # S1MINT-1555 check naming depends_on producer target mints
    ok += expect_fail(mint, "T-FILL", {"instance_id": "ORPHANPATH", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "deliverables": [{"kind": "hq_note", "path": "u.md", "check": "grep -q . plans/context/units/unit-11/HADI_FEEDBACK_PRODUCER1.md"}]})  # S1MINT-1555 same path without the producer dep still refused
    _rs = os.path.join(d, "render"); open(_rs + "-1.png", "wb").write(b"x"); assert _deliverable_present(_rs); ok += 1  # tldr1313 render_set prefix present
    assert not _deliverable_present(os.path.join(d, "absent")); ok += 1  # tldr1313 absent prefix still refused
    _tp = os.path.join(d, "src", "t.md"); _tb = open(_tp, "rb").read()
    import hashlib as _h253
    ok += expect_fail(mint, "T-FILL", {"instance_id": "PLAINSHA", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "transcript": _tp, "transcript_sha": _h253.sha1(_tb).hexdigest()})  # queueR253 plain-sha1 *_sha refused
    assert mint("T-FILL", {"instance_id": "BLOBSHA", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "transcript": _tp, "transcript_sha": _h253.sha1(b"blob %d\0" % len(_tb) + _tb).hexdigest()}) == "BLOBSHA"; ok += 1  # blob form mints
    write(os.path.join(TYPES, "json", "T-DECL.md"), {"type_id": "T-DECL", "version": 1, "kind": "atomic", "children": [], "subgroup": "audio-line",
          "default_lane": "context", "side_chats": ["context"], "estimated_minutes": 8,
          "instance_fill": ["objective", "source", "target_files", "panel_ids", "lead_inbox"]}, "# body\n")
    _decl = {"objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]}
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLMISS"))  # r-1025 declared fills missing refused
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLNULL", panel_ids=None, lead_inbox="inbox_noema"))  # null refused
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLEMPTY", panel_ids='["P1"]', lead_inbox=""))  # empty refused
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLNOSIDE", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production"))  # run_kind w/o side refused
    assert declared_fill_keys(["objective", "scope (scope.unit canonical unit-NN, e.g. unit-06)", "git_root (fill '.' NEVER absolute", "mint refuses it queueR159; x", "lane sync provisions the cited repo)", "lead_inbox"]) == ["objective", "scope", "git_root", "lead_inbox"]; ok += 1  # tldr1232 annotated/split fills normalised
    assert declared_fill_keys(["panel_ids", "panel_ids (dup)"]) == ["panel_ids"]; ok += 1
    assert mint("T-DECL", dict(_decl, instance_id="DECLOK", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema")) == "DECLOK"; ok += 1  # complete fill mints
    _dfm, _ = read(inst_path("DECLOK"))
    assert _dfm["lifecycle"] == "HELD" and "not graduated" in str(_dfm.get("held_on")); ok += 1  # queueR302 ungraduated production mints HELD, never CLAIMABLE-but-unpickable
    assert mint("T-DECL", dict(_decl, instance_id="DECLTEST", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="test", side="noema")) == "DECLTEST"; ok += 1
    _tfm, _ = read(inst_path("DECLTEST"))
    assert _tfm["lifecycle"] == "PENDING"; ok += 1  # test rounds of ungraduated types mint normally
    assert _tfm["claimed_by"] == "" and _tfm["maker_run"] == "" and _tfm["claimed_at"] == "" \
        and _tfm["held_since"] == "" and _tfm["done_at"] == "" and _tfm["own_minutes"] == "" \
        and _tfm["held_minutes"] == 0 and _tfm["hadi_verdict"] is False; ok += 1  # C43/C38/C32 mint stamps: fresh test mint carries audit-clean empty clocks, never None
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLREGPROD", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema", registry_file="plans/context/assets/registry-test-noema.json"))  # MAIN-1743a test registry refused in production mint
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLREGCANON", panel_ids='["P1"]', lead_inbox="inbox_ravi", run_kind="test", side="ravi", registry_file="plans/context/assets/registry.json"))  # MAIN-1743a test round refused canonical registry
    ok += expect_fail(mint, "T-DECL", dict(_decl, instance_id="DECLREGSIDE", panel_ids='["P1"]', lead_inbox="inbox_ravi", run_kind="test", side="ravi", registry_file="plans/context/assets/registry-test-noema.json"))  # MAIN-1743a wrong-side test copy refused
    assert mint("T-DECL", dict(_decl, instance_id="DECLREGOK", panel_ids='["P1"]', lead_inbox="inbox_ravi", run_kind="test", side="ravi", registry_file="plans/context/assets/registry-test-ravi.json")) == "DECLREGOK"; ok += 1  # MAIN-1743a per-side test registry mints
    # MINTGATE (Hadi 01:24 audit): engine wiring of mint_input_gate -- with the
    # real-tree marker present a test mint on an absent input refuses at mint,
    # an existing input mints; production mints are not gated.
    os.makedirs("plans/job_types", exist_ok=True); open("plans/job_types/check_types.py", "w").write("# marker")
    os.makedirs("plans/context/units/unit-06", exist_ok=True); open("plans/context/units/unit-06/in.md", "w").write("x")
    _mg = dict(_decl, panel_ids='["P1"]', lead_inbox="inbox_ravi", run_kind="test", side="ravi", completes_star_pair=True)
    ok += expect_fail(mint, "T-DECL", dict(_mg, instance_id="MGABSENT", source=[{"path": "plans/context/units/unit-10/HADI_FEEDBACK_x.md", "sha": "abc"}]))  # MINTGATE a: absent input refused
    assert mint("T-DECL", dict(_mg, instance_id="MGPRESENT", source=[{"path": "plans/context/units/unit-06/in.md", "sha": "abc"}])) == "MGPRESENT"; ok += 1  # MINTGATE: existing input mints
    write(os.path.join(TYPES, "json", "T-WRK.md"), {"type_id": "T-WRK", "version": 1, "kind": "atomic", "children": [], "subgroup": "audio-line",
          "default_lane": "builder", "side_chats": ["context"], "filter_tags": ["md"], "estimated_minutes": 8}, "# body\n")
    _wk = {"objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md", "plans/hq/inbox_ravi/WRKSUB-submit.md"],
           "deliverables": [{"kind": "hq_note", "path": "plans/hq/inbox_ravi/WRKSUB-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/WRKSUB-submit.md --instance WRKSUB --keys result"}]}
    assert mint("T-WRK", dict(_wk, instance_id="WRKSUB")) == "WRKSUB"; ok += 1
    _wfm, _ = read(inst_path("WRKSUB")); assert "plans/job_instances/WRKSUB.files/submit.md" in _wfm["target_files"] and not any("inbox_" in x for x in _wfm["target_files"]) and "inbox_" not in json.dumps(_wfm["deliverables"]); ok += 1  # MINTGATE: worker submit remapped to <iid>.files/submit.md (target, deliverable path, check)
    assert mint("T-WRK", {"instance_id": "WRKIN", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"],
                          "deliverables": [{"kind": "gate", "input": True, "path": "plans/hq/inbox_ravi/LEG-1-submit.md", "check": "grep -q pass plans/hq/inbox_ravi/LEG-1-submit.md"}]}) == "WRKIN"; ok += 1  # MINTGATE: input-gate read of another instance's inbox note needs no target (RAISE10 legibility_note)
    ok += expect_fail(mint, "T-WRK", {"instance_id": "WRKIN2", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md", "plans/hq/inbox_ravi/LEG-1-submit.md"],
                          "deliverables": [{"kind": "gate", "input": True, "path": "plans/hq/inbox_ravi/LEG-1-submit.md", "check": "true"}]})  # MINTGATE: worker may not target another instance's inbox note
    ok += expect_fail(mint, "T-WRK", {"instance_id": "WRKBAD", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md", "plans/hq/inbox_noema/n-1.md"]})  # MINTGATE: worker target under hq/inbox_* refused
    assert mint("T-DECL", dict(_mg, instance_id="MGPROD", run_kind="production", source=[{"path": "plans/context/units/unit-10/HADI_FEEDBACK_x.md", "sha": "abc"}])) == "MGPROD"; ok += 1  # MINTGATE: production not gated
    assert subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mint_input_gate.py"), "--selftest"], capture_output=True).returncode == 0; ok += 1  # MINTGATE a/b/c planted cases
    os.remove("plans/job_types/check_types.py")
    assert mint("T-DECL", dict(_decl, instance_id="DECLEXC", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema", production_exception="D44 ravi+noema")) == "DECLEXC"; ok += 1  # queueR303 valid exception mints live
    _efm, _ = read(inst_path("DECLEXC")); assert _efm["lifecycle"] == "PENDING"; ok += 1
    assert mint("T-DECL", dict(_decl, instance_id="DECLBADEXC", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema", production_exception="ravi said ok")) == "DECLBADEXC"; ok += 1  # queueR303 vague exception mints HELD
    _bfm, _ = read(inst_path("DECLBADEXC")); assert _bfm["lifecycle"] == "HELD" and "production_exception" in str(_bfm.get("held_on")); ok += 1
    # TLDR-0022a plants (ASSEMBLE v13 shape): type graduated at an older
    # version than current -> production mints HELD naming the unproven
    # bump, never CLAIMABLE-but-unpickable; graduated at current -> live.
    _led22 = os.path.join(d, "ledger22.json"); _env22 = os.environ.get("SZ_STAR_LEDGER")
    def _led_at(v):
        json.dump({"jobs": [{"type": "T-DECL", "graduated": True,
                             "runs": [{"instance": "T-DECL-ravi-R1", "version": v},
                                      {"instance": "T-DECL-noema-R1", "version": v}],
                             "rounds": [{"ravi": "T-DECL-ravi-R1", "noema": "T-DECL-noema-R1",
                                         "result": "star"}]}]}, open(_led22, "w"))
        os.environ["SZ_STAR_LEDGER"] = _led22
    try:
        _led_at("0")   # T-DECL current v1, graduated v0: bump unproven
        assert graduated_versions() == {"T-DECL": "0"}; ok += 1
        assert mint("T-DECL", dict(_decl, instance_id="DECLBUMP", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema")) == "DECLBUMP"; ok += 1
        _ufm, _ = read(inst_path("DECLBUMP"))
        assert _ufm["lifecycle"] == "HELD" and "not graduated at v1" in str(_ufm.get("held_on")) \
            and "graduated v0" in str(_ufm.get("held_on")); ok += 1  # TLDR-0022a unproven bump HELD
        _led_at("1")   # graduated at current version: production mints live
        assert mint("T-DECL", dict(_decl, instance_id="DECLGRAD", panel_ids='["P1"]', lead_inbox="inbox_noema", run_kind="production", side="noema")) == "DECLGRAD"; ok += 1
        assert read(inst_path("DECLGRAD"))[0]["lifecycle"] == "PENDING"; ok += 1
    finally:
        if _env22 is None: os.environ.pop("SZ_STAR_LEDGER", None)
        else: os.environ["SZ_STAR_LEDGER"] = _env22
    import hashlib as _hpin2
    _pinj = '{"unit": 10, "score": 75.8}'; _pins = _hpin2.sha256(_pinj.encode()).hexdigest()
    _pinbase = dict(_decl, panel_ids='["P1"]', lead_inbox="inbox_noema", unit_num=10)
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINEMPTY-R4", score_source_json="", score_source_sha256=_pins))  # r12-1 empty pin refused
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINBADHASH-R4", score_source_json=_pinj, score_source_sha256="0"*64))  # r12-1 sha-not-hashing refused
    _prettyj = '{\n "unit": 10,\n "score": 75.8\n}'
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINPRETTY-R4", score_source_json=_prettyj, score_source_sha256=_hpin2.sha256(_prettyj.encode()).hexdigest()))  # tldr1214 multiline pin refused (ASSEMBLE U8 R5 shape)
    _wrongj = '{"unit": 11, "score": 75.8}'
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINWRONGUNIT-R4", score_source_json=_wrongj, score_source_sha256=_hpin2.sha256(_wrongj.encode()).hexdigest()))  # r12-1 wrong-unit refused
    assert mint("T-DECL", dict(_pinbase, instance_id="PINOK-ravi-R4", score_source_json=_pinj, score_source_sha256=_pins)) == "PINOK-ravi-R4"; ok += 1  # honest pin mints
    _ambj = '{"unit": 10, "score": 99.0}'
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINOK-noema-R4", score_source_json=_ambj, score_source_sha256=_hpin2.sha256(_ambj.encode()).hexdigest()))  # r12-1 same-round ambient pin refused
    assert mint("T-DECL", dict(_pinbase, instance_id="PINOK-noema-R5", source=[{"path": "src/t.md", "sha": "def"}], score_source_json=_ambj, score_source_sha256=_hpin2.sha256(_ambj.encode()).hexdigest())) == "PINOK-noema-R5"; ok += 1  # new round may re-pin on a varied input (C143)
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINOK-noema-R4", source=[{"path": "src/t.md", "sha": "xyz"}], score_source_json=_pinj, score_source_sha256=_pins))  # watchdog1203 same-round differing source sha refused (R3 shape)
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="PINOK-noema-R4", source=[{"path": "src/other.md", "sha": "abc"}], score_source_json=_pinj, score_source_sha256=_pins))  # watchdog1203 same-round differing source path refused
    assert mint("T-DECL", dict(_pinbase, instance_id="PINOK-noema-R4", score_source_json=_pinj, score_source_sha256=_pins)) == "PINOK-noema-R4"; ok += 1  # watchdog1203 exact source+pin copy mints
    assert mint("T-DECL", dict(_pinbase, instance_id="FONTOK-ravi-R4", caption_font="DejaVuSans")) == "FONTOK-ravi-R4"; ok += 1  # r13-1 honest font pin mints
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="FONTOK-noema-R4", caption_font="Helvetica"))  # r13-1 same-round differing caption_font refused
    assert mint("T-DECL", dict(_pinbase, instance_id="FONTOK-noema-R4", caption_font="DejaVuSans")) == "FONTOK-noema-R4"; ok += 1  # r13-1 exact font pin copy mints
    assert mint("T-DECL", dict(_pinbase, instance_id="REGOK-ravi-R6", source=[{"path": "src/t.md", "sha": "abc"}, {"path": "plans/context/assets/registry-test-ravi.json", "sha": "aaa"}])) == "REGOK-ravi-R6"; ok += 1  # queueR310 per-side registry source mints
    assert mint("T-DECL", dict(_pinbase, instance_id="REGOK-noema-R6", source=[{"path": "src/t.md", "sha": "abc"}, {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}])) == "REGOK-noema-R6"; ok += 1  # queueR310 mirror with own registry copy+sha mints (U5T R4 shape)
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="REGOK-noema-R6", source=[{"path": "src/t.md", "sha": "xyz"}, {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}]))  # queueR310 non-registry source diff still refused
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="FONTBAD-ravi-R5", caption_font="DejaVu Sans"))  # r13-3 non-canonical pin form refused
    assert mint("T-DECL", dict(_pinbase, instance_id="FONTREG-ravi-REG3", caption_font="PatrickHand-Regular")) == "FONTREG-ravi-REG3"; ok += 1  # S9: REG round font pin mints
    ok += expect_fail(mint, "T-DECL", dict(_pinbase, instance_id="FONTREG-noema-REG3", caption_font="DejaVuSans"))  # S9 planted: same-REG-round differing caption_font refused (was skipped by -R(\d+)$)
    assert mint("T-DECL", dict(_pinbase, instance_id="FONTREG-noema-REG3", caption_font="PatrickHand-Regular")) == "FONTREG-noema-REG3"; ok += 1  # S9: exact REG pin copy mints
    # C143 vary-the-input: R2 repeating R1 input_sha refused; varied
    # input mints; same-round other side sharing input mints; deliberate
    # rerun with same_input_reason mints; input_sha stamped on instance.
    _vary = dict(_decl, panel_ids='["P1"]', lead_inbox="inbox_ravi", run_kind="test", side="ravi")
    assert mint("T-DECL", dict(_vary, instance_id="VARY-ravi-R1")) == "VARY-ravi-R1"; ok += 1
    assert read(inst_path("VARY-ravi-R1"))[0].get("input_sha") == input_sha_of(_vary); ok += 1  # C143 input_sha stamped
    assert mint("T-DECL", dict(_vary, instance_id="VARY-noema-R1", side="noema", lead_inbox="inbox_noema")) == "VARY-noema-R1"; ok += 1  # same round, same input: required
    ok += expect_fail(mint, "T-DECL", dict(_vary, instance_id="VARY-ravi-R2"))  # C143 consecutive same-input round refused
    assert mint("T-DECL", dict(_vary, instance_id="VARY-ravi-R2", source=[{"path": "src/other.md", "sha": "abc"}])) == "VARY-ravi-R2"; ok += 1  # C143 varied input passes
    ok += expect_fail(mint, "T-DECL", dict(_vary, instance_id="VARY-ravi-R3", source=[{"path": "src/other.md", "sha": "abc"}]))  # C143 R3 repeating R2 refused
    assert mint("T-DECL", dict(_vary, instance_id="VARY-ravi-R3", source=[{"path": "src/other.md", "sha": "abc"}], same_input_reason="type-fix retest on failing input")) == "VARY-ravi-R3"; ok += 1  # C143 named rerun mints
    # C143 MAIN-1852g: identity = unit/segment/page/panel, not config pins.
    # Standards re-pin must not disguise a repeated input; per-side registry
    # must not split one round; panel identity distinguishes inputs sharing
    # sources+scope (PANEL-IMAGE u4p2 P1-P4 shape); same-round copy on a
    # different unit/panel refuses even with identical sources.
    write(os.path.join(TYPES, "json", "T-VARY.md"), {"type_id": "T-VARY", "version": 1, "kind": "atomic", "children": [], "subgroup": "audio-line",
          "default_lane": "context", "side_chats": ["context"], "estimated_minutes": 8,
          "instance_fill": ["objective", "source", "target_files", "panel_ids", "lead_inbox"]}, "# body\n")
    _tv = {"objective": "x", "target_files": ["u.md"], "panel_ids": '["P1"]', "panel_id": "P1",
           "lead_inbox": "inbox_ravi", "run_kind": "test", "side": "ravi",
           "scope": {"unit": "unit-04", "segment": "p2"},
           "source": [{"path": "src/t.md", "sha": "abc"},
                      {"path": "plans/context/STANDARDS.draft.json", "sha": "s1"},
                      {"path": "plans/context/assets/registry-test-ravi.json", "sha": "aaa"}]}
    assert input_sha_of(_tv) != input_sha_of(dict(_tv, panel_id="P2", panel_ids='["P2"]')); ok += 1  # C143 panel identity counts
    assert input_sha_of(_tv) == input_sha_of(dict(_tv, source=[{"path": "src/t.md", "sha": "abc"},
        {"path": "plans/context/STANDARDS.draft.json", "sha": "s2"},
        {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}])); ok += 1  # C143 standards/registry pins are not input
    assert mint("T-VARY", dict(_tv, instance_id="TV-ravi-R1")) == "TV-ravi-R1"; ok += 1
    assert mint("T-VARY", dict(_tv, instance_id="TV-noema-R1", side="noema", lead_inbox="inbox_noema",
        source=[{"path": "src/t.md", "sha": "abc"},
                {"path": "plans/context/STANDARDS.draft.json", "sha": "s1"},
                {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}])) == "TV-noema-R1"; ok += 1  # C143 same round, own registry copy, same input mints
    ok += expect_fail(mint, "T-VARY", dict(_tv, instance_id="TV-ravi-R2",
        source=[{"path": "src/t.md", "sha": "abc"},
                {"path": "plans/context/STANDARDS.draft.json", "sha": "s2"},
                {"path": "plans/context/assets/registry-test-ravi.json", "sha": "aaa"}]))  # C143 standards re-pin does not vary the input
    assert mint("T-VARY", dict(_tv, instance_id="TV-ravi-R2", panel_id="P2", panel_ids='["P2"]')) == "TV-ravi-R2"; ok += 1  # C143 next panel is a varied input
    assert mint("T-VARY", dict(_tv, instance_id="TV2-ravi-R1", scope={"unit": "unit-09", "segment": "p2"})) == "TV2-ravi-R1"; ok += 1
    ok += expect_fail(mint, "T-VARY", dict(_tv, instance_id="TV2-noema-R1", side="noema", lead_inbox="inbox_noema",
        scope={"unit": "unit-10", "segment": "p2"},
        source=[{"path": "src/t.md", "sha": "abc"},
                {"path": "plans/context/STANDARDS.draft.json", "sha": "s1"},
                {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}]))  # C143 same-round copy on another unit refused
    assert mint("T-VARY", dict(_tv, instance_id="TV3-ravi-R1", scope={"unit": "unit-11", "segment": "p2"})) == "TV3-ravi-R1"; ok += 1
    ok += expect_fail(mint, "T-VARY", dict(_tv, instance_id="TV3-noema-R1", side="noema", lead_inbox="inbox_noema",
        scope={"unit": "unit-11", "segment": "p2"}, panel_id="P2", panel_ids='["P2"]',
        source=[{"path": "src/t.md", "sha": "abc"},
                {"path": "plans/context/STANDARDS.draft.json", "sha": "s1"},
                {"path": "plans/context/assets/registry-test-noema.json", "sha": "bbb"}]))  # C143 same-round copy on another panel refused
    assert mint("T-VARY", dict(_tv, instance_id="TV-ravi-R3", run_kind="production",
        panel_id="P2", panel_ids='["P2"]')) == "TV-ravi-R3"; ok += 1  # C143 production repeat exempt
    assert mint("T-VARY", dict(_tv, instance_id="TV4-ravi-R1", scope={"unit": "unit-12", "segment": "p2"})) == "TV4-ravi-R1"; ok += 1
    _iv, _ivb = read(inst_path("TV4-ravi-R1")); _iv.setdefault("history", []).append("t " + str(_iv.get("lifecycle")) + "->INVALIDATED fixture"); _iv["lifecycle"] = "INVALIDATED"; write(inst_path("TV4-ravi-R1"), _iv, _ivb)
    assert mint("T-VARY", dict(_tv, instance_id="TV4-ravi-R2", scope={"unit": "unit-12", "segment": "p2"})) == "TV4-ravi-R2"; ok += 1  # C143 invalidated prior round does not block
    _tx = os.path.join(d, "src", "tx.json"); open(_tx, "w").write('{"beats": ["B022", "B035.1", "B036"]}')
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BEATBAD", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "unit_transcript": _tx, "beat_ids": "B021,B022"})  # n-2212 off-by-one beat_id refused at mint (R8 shape)
    ok += expect_fail(mint, "T-FILL", {"instance_id": "BEATNOTX", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "beat_ids": ["B022"]})  # n-2212 beat_ids without transcript refused
    assert mint("T-FILL", {"instance_id": "BEATOK", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "unit_transcript": _tx, "beat_ids": "B022,B035.1,B036"}) == "BEATOK"; ok += 1  # n-2212 whole-token beat_ids mint (B035.1 not matched by B035)
    # A-52 evidence dry-run at mint: basename-only evidence, wrong
    # evidence_sha, missing asset, duplicate registry entry all refuse;
    # full-path citation with recomputing shas mints (U7T R6 shape).
    import hashlib as _hev2
    _assetp = os.path.join(d, "src", "asset.pdf"); open(_assetp, "wb").write(b"%PDF-plant")
    _evbad = os.path.join(d, "src", "REF-bad.md"); open(_evbad, "w").write("names asset.pdf only\n")
    _evgood = os.path.join(d, "src", "REF-good.md"); open(_evgood, "w").write(f"cites {_assetp} in full\n")
    _seg138 = os.path.join(d, "segments138.json"); _pg138 = os.path.join(d, "pages138.json"); _pg138b = os.path.join(d, "pages138b.json")
    json.dump({"segments": [{"id": "S3", "panels": [{"id": "P6"}, {"id": "P7"}]}, {"id": "S4", "panels": [{"id": "P8"}]}]}, open(_seg138, "w"))
    json.dump({"segment": "S3", "panel_ids": ["P6"]}, open(_pg138, "w"))
    json.dump({"segment": "S3", "panel_ids": ["P6", "P7"]}, open(_pg138b, "w"))
    ok += expect_fail(mint, "T-FILL", {"instance_id": "SEGBAD138", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "segments_file": _seg138, "pages_files": [_pg138]})  # A-138 pages chained to other plan refused at mint (U6 REG1 shape)
    assert mint("T-FILL", {"instance_id": "SEGOK138", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "segments_file": _seg138, "pages_files": [_pg138b]}) == "SEGOK138"; ok += 1  # A-138 matching chain mints
    ok += expect_fail(mint, "T-FILL", {"instance_id": "SEGEMPTY138", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "segments_file": _seg138, "pages_files": []})  # queueR380 empty pages_files refused
    _segdup138 = os.path.join(d, "segmentsdup138.json")
    json.dump({"segments": [{"id": "S3", "panels": [{"id": "P6"}]}, {"id": "S3", "panels": [{"id": "P6"}, {"id": "P7"}]}]}, open(_segdup138, "w"))
    ok += expect_fail(mint, "T-FILL", {"instance_id": "SEGDUP138", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "segments_file": _segdup138, "pages_files": [_pg138b]})  # queueR380 duplicate segment id refused
    _evbase = {"objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"],
               "asset_path": _assetp, "plan_row": "ADOPT-PLANT",
               "resolve": {"asset_path": _assetp, "evidence_path": _evgood,
                           "evidence_sha": _hev2.sha256(open(_evgood, "rb").read()).hexdigest(),
                           "pdf_sha": _hev2.sha256(b"%PDF-plant").hexdigest()}}
    write(os.path.join(TYPES, "json", "T-EV.md"), {"type_id": "T-EV", "version": 1, "kind": "atomic", "children": [], "subgroup": "audio-line",
          "default_lane": "context", "side_chats": ["context"], "estimated_minutes": 8,
          "deliverables": [{"kind": "registry_entry", "path": "u.md",
                            "check": "test \"$(sha256sum <asset_path>)\" = \"<pdf_sha>\" && test \"$(sha256sum <evidence_path>)\" = \"<evidence_sha>\""}]}, "# body\n")
    ok += expect_fail(mint, "T-EV", dict(_evbase, instance_id="EVBAD", evidence_path=_evbad,
                      evidence_sha=_hev2.sha256(open(_evbad, "rb").read()).hexdigest()))  # A-52 basename-only evidence refused
    ok += expect_fail(mint, "T-EV", dict(_evbase, instance_id="EVSHA", evidence_path=_evgood,
                      evidence_sha="0" * 64))  # A-52 evidence_sha not recomputing refused
    ok += expect_fail(mint, "T-EV", dict(_evbase, instance_id="EVMISS", evidence_path=_evgood,
                      evidence_sha=_hev2.sha256(open(_evgood, "rb").read()).hexdigest(),
                      asset_path=os.path.join(d, "src", "gone.pdf")))  # A-52 missing asset refused
    _regp = os.path.join(d, "src", "registry-plant.json")
    json.dump({"entries": [{"id": "ADOPT-PLANT", "asset_path": _assetp}]}, open(_regp, "w"))
    ok += expect_fail(mint, "T-EV", dict(_evbase, instance_id="EVDUP", evidence_path=_evgood,
                      evidence_sha=_hev2.sha256(open(_evgood, "rb").read()).hexdigest(),
                      registry_file=_regp))  # A-52 duplicate registry entry refused
    json.dump({"entries": []}, open(_regp, "w"))
    ok += expect_fail(mint, "T-EV", dict(_evbase, instance_id="EVPDF", evidence_path=_evgood,
                      evidence_sha=_hev2.sha256(open(_evgood, "rb").read()).hexdigest(),
                      pdf_path=_assetp, pdf_sha="0" * 64))  # A-52 pdf_sha not recomputing refused
    assert mint("T-EV", dict(_evbase, instance_id="EVOK", evidence_path=_evgood,
                evidence_sha=_hev2.sha256(open(_evgood, "rb").read()).hexdigest(),
                pdf_path=_assetp, pdf_sha=_hev2.sha256(b"%PDF-plant").hexdigest(),
                registry_file=_regp)) == "EVOK"; ok += 1  # A-52 full-path evidence mints
    ok += expect_fail(mint, "T-FILL", {"instance_id": "SRC64", "objective": "x", "source": [{"path": "src/t.md", "sha": "a" * 64}], "target_files": ["u.md"]})  # watchdog1203 sha256-form source pin refused
    ok += expect_fail(mint, "T-FILL", {"instance_id": "TSHA64", "objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"], "transcript_sha": "b" * 64})  # watchdog1203 sha256-form *_sha refused (SEG-IMAGE U13 shape)
    a = mint("T-FILL", {"instance_id": "A", "objective": "fill", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["u.json"], "target_paths": ["/beats/*/text"], "scope": {"unit": "u1", "beat": "B1"}})
    b = mint("T-FILL", {"instance_id": "B", "objective": "fill", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["u.json"], "target_paths": ["/beats/*/text"], "depends_on_instances": ["A"], "scope": {"unit": "u1", "beat": "B2"}})
    r = readiness("/"); assert r == ["A"], r; ok += 1                                        # B held on A
    assert read(inst_path("A"))[0]["kill_at_minutes"] == 20; ok += 1                          # 8 min -> bucket 10 -> kill 20
    n = next_for("context"); assert n and n[2] == "A"; ok += 1
    assert next_for("reviews") is None; ok += 1                                              # wrong lane sees nothing
    claim("A", "w1"); ok += expect_fail(claim, "A", "w2")                                    # double claim refused
    bd, ad = os.path.join(d, "before"), os.path.join(d, "after"); os.makedirs(bd); os.makedirs(ad)
    json.dump({"beats": [{"text": "a", "audio": 1}]}, open(os.path.join(bd, "u.json"), "w"))
    json.dump({"beats": [{"text": "b", "audio": 1}]}, open(os.path.join(ad, "u.json"), "w"))
    assert check("A", ["u.json"], bd, ad) == []; ok += 1                                      # inside paths
    json.dump({"beats": [{"text": "b", "audio": 2}]}, open(os.path.join(ad, "u.json"), "w"))
    assert any("outside" in e for e in check("A", ["u.json"], bd, ad)); ok += 1              # outside paths refused
    json.dump({"beats": [{"text": "b", "audio": 1, "new": 1}]}, open(os.path.join(ad, "u.json"), "w"))
    assert any("not allowed" in e for e in check("A", ["u.json"], bd, ad)); ok += 1          # key add refused
    assert list(_ptrs({"entries": [{"id": "E1"}]}, {"entries": [{"id": "E1"}, {"id": "E2"}]})) == [("/entries/E2", "add")]; ok += 1  # sprint1751 registry append named by id
    assert list(_ptrs({"entries": [{"id": "E1", "x": 1}]}, {"entries": [{"id": "E1", "x": 2}]})) == [("/entries/E1/x", "change")]; ok += 1  # sprint1751 change inside id entry
    assert list(_ptrs({"entries": [{"id": "E1"}, {"id": "E1"}]}, {"entries": [{"id": "E1"}, {"id": "E1"}, {"id": "E1"}]})) == [("/entries/2", "add")]; ok += 1  # sprint1751 duplicate id keeps index
    assert list(_ptrs({"entries": [{"id": "E2", "x": 1}]}, {"entries": [{"id": "E1"}, {"id": "E2", "x": 1}]})) == [("/entries/E1", "add")]; ok += 1  # sprint1751 concurrent prepend shifts index, id pairing stays clean
    assert _inside("/entries/E2", ["/entries/E2"]) and not _inside("/entries/E3", ["/entries/E2"]); ok += 1  # sprint1751 may_create binds one entry only
    assert any("unlisted" in e for e in check("A", ["u.json", "x.md"])); ok += 1             # extra file refused
    _a987, _a987b = read(inst_path("A"))  # A-987 plant: stamps the redo must not inherit
    _a987.update(critique=[{"pass": 1, "by": "ravi-mint", "at": "2026-12-18T19:07:38+00:00", "verdict": "clean", "note": "p1", "side": "ravi"},
                           {"pass": 2, "by": "noema-pipe", "at": "2026-12-18T19:12:40+00:00", "verdict": "clean", "note": "p2", "side": "noema"}],
                 side_review={"by": "Context-agent", "verdict": "yes", "evidence": "viewed", "at": "2026-12-18T19:19:45+00:00"}, side_reviews=[{"by": "Context-agent", "verdict": "yes", "at": "2026-12-18T19:19:45+00:00"}],
                 maker_run="w1-run",
                 # A-1288 plant (REG15-R shape): own-instance output paths,
                 # a foreign producer path, a longer id sharing the prefix,
                 # and the skill pin the redo must keep / retarget.
                 target_files=["u.json", "plans/job_instances/A.md",
                               "plans/job_instances/A/P3-plate.png",
                               "plans/job_instances/A.files/submit.md",
                               "plans/job_instances/OTHER-ravi-X/P3.png",
                               "plans/job_instances/A-EXTRA/P3.png"],
                 may_create_paths=["plans/job_instances/A/overlay-spec.json"],
                 plate_file="plans/job_instances/A/P3-plate.png",
                 image_file="plans/job_instances/A/P3.png",
                 provenance_file="plans/job_instances/A/P3.provenance.txt",
                 overlay_mask_file="plans/job_instances/A/P3-mask.png",
                 overlay_spec_file="plans/job_instances/A/overlay-spec.json",
                 submit_file="plans/job_instances/A.files/submit.md",
                 skill_path="plans/job_types/_skills/T-FILL.skill.md", skill_sha="e" * 64)
    write(inst_path("A"), _a987, _a987b)
    stamp = seal("A", "u.json"); assert "Job-Type: T-FILL@v1" in stamp; ok += 1
    _a1288, _a1288b = read(inst_path("A"))  # deliverable planted post-seal (seal refuses absent deliverable files)
    _a1288["deliverables"] = [{"kind": "image", "path": "plans/job_instances/A/P3.png",
                               "check": "check plans/job_instances/A/P3.png plans/job_instances/A.files/submit.md"}]
    write(inst_path("A"), _a1288, _a1288b)
    ok += expect_fail(review, "A", "w1", "yes", "self")                                      # maker can't review
    rid = review("A", "Reviews-agent", "no", "wrong text"); assert rid == "A-R"; ok += 1                 # redo minted
    _af = read(inst_path("A"))[0]; assert _af["reviewed_at"] == _af["review"]["at"] and _af["review_wait_minutes"] >= 0; ok += 1  # D15 stamp+wait
    assert "reviewed_at" not in read(inst_path("A-R"))[0]; ok += 1                            # D15 redo clears stamp
    fm = read(inst_path("A-R"))[0]; assert fm["not_by"] == ["w1"] and fm["redo_of"] == "A"; ok += 1
    assert not any(k in fm for k in ("critique", "side_review", "side_reviews")); ok += 1  # A-987 redo inherits no critique/review stamps
    # A-1288: identity/clock stamps '' (not absent), skill pin kept,
    # own-instance outputs retargeted to A-R, foreign/prefix ids untouched.
    assert all(fm[k] == "" for k in ("claimed_by", "claimed_at", "done_at", "own_minutes", "kill_at", "maker_run")); ok += 1
    assert fm["skill_path"] == "plans/job_types/_skills/T-FILL.skill.md" and fm["skill_sha"] == "e" * 64; ok += 1
    assert fm["target_files"] == ["u.json", "plans/job_instances/A-R.md",
                                  "plans/job_instances/A-R/P3-plate.png",
                                  "plans/job_instances/A-R.files/submit.md",
                                  "plans/job_instances/OTHER-ravi-X/P3.png",
                                  "plans/job_instances/A-EXTRA/P3.png"]; ok += 1
    assert fm["may_create_paths"] == ["plans/job_instances/A-R/overlay-spec.json"]; ok += 1
    assert fm["deliverables"][0]["path"] == "plans/job_instances/A-R/P3.png" and \
        fm["deliverables"][0]["check"] == "check plans/job_instances/A-R/P3.png plans/job_instances/A-R.files/submit.md"; ok += 1
    assert fm["plate_file"] == "plans/job_instances/A-R/P3-plate.png" and \
        fm["image_file"] == "plans/job_instances/A-R/P3.png" and \
        fm["provenance_file"] == "plans/job_instances/A-R/P3.provenance.txt" and \
        fm["overlay_mask_file"] == "plans/job_instances/A-R/P3-mask.png" and \
        fm["overlay_spec_file"] == "plans/job_instances/A-R/overlay-spec.json" and \
        fm["submit_file"] == "plans/job_instances/A-R.files/submit.md"; ok += 1
    _a1288r, _a1288rb = read(inst_path("A-R")); _a1288r["deliverables"] = []
    write(inst_path("A-R"), _a1288r, _a1288rb)  # planted deliverable file does not exist for the seal below
    readiness("/"); ok += expect_fail(claim, "A-R", "w1")                                    # failed worker can't redo
    claim("A-R", "w3"); seal("A-R", "u.json")
    assert review("A-R", "Reviews-agent", "no", "still wrong").startswith("ESCALATE"); ok += 1          # 2nd failure escalates
    mint("T-FILL", {"instance_id": "H", "objective": "h", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["h.json"], "target_paths": ["/x"], "scope": {"unit": "u9"}})
    readiness("/"); claim("H", "w1"); seal("H", "h.json")
    ok += expect_fail(review, "H", "Reviews-agent", "yes", "ok", "wait")                               # C113 hold with yes refused
    assert review("H", "Reviews-agent", "no", "bad", "owner fix first") == "H-R"; ok += 1               # C113 held redo minted
    _hf = read(inst_path("H-R"))[0]; assert _hf["lifecycle"] == "HELD" and "owner fix first" in _hf["held_on"]; ok += 1  # C113 redo born HELD
    readiness("/"); assert read(inst_path("H-R"))[0]["lifecycle"] == "HELD"; ok += 1         # C113 readiness never unlocks manual hold
    ok += expect_fail(claim, "H-R", "w3")                                                    # C113 held redo unclaimable
    # B now: A rejected so B stays held
    assert read(inst_path("B"))[0]["lifecycle"] == "HELD"; ok += 1
    c = mint("T-FILL", {"instance_id": "C", "objective": "k", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["v.json"], "target_paths": ["/x"], "scope": {"unit": "u2"}})
    readiness("/"); claim("C", "w1")
    assert kill_scan(iso(now() + dt.timedelta(minutes=21))) == ["C"]; ok += 1                # killed at 2x bucket
    # A-697 planted: CAL2-shaped history names both killed claimers;
    # same worker reclaim refused, different worker claims.
    _cal = {"history": ["t CLAIMABLE->CLAIMED by Forward-1809 (wake)", "t CLAIMED->KILLED kill-scan past kill_at, no seal",
                        "t CLAIMABLE->CLAIMED by Forward-0045 (manual pick)", "t CLAIMED->KILLED kill-scan claimer Forward-0045 no seal"]}
    assert killed_claimers(_cal) == ["Forward-1809", "Forward-0045"]; ok += 1
    assert killed_claimers({"history": ["t CLAIMABLE->CLAIMED by w9", "t CLAIMED->SUBMITTED by w9"]}) == []; ok += 1
    mint("T-FILL", {"instance_id": "K697", "objective": "k697", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["k.json"], "target_paths": ["/x"], "scope": {"unit": "u7"}})
    readiness("/"); claim("K697", "w1"); kill_scan(iso(now() + dt.timedelta(minutes=21)))
    reactivate("K697", "different worker executes same wake"); ok += expect_fail(claim, "K697", "w1")  # killed claimer refused
    claim("K697", "w7"); ok += 1                                                                     # different worker ok
    _kr = {"type_id": "T-FIXTURE", "instance_id": "KILLREASON", "lifecycle": "RUNNING", "kind": "atomic", "children": [], "history": []}
    ok += expect_fail(move, _kr, "KILLED")                                                   # reasonless KILLED refused
    ok += expect_fail(move, _kr, "KILLED", "   ")                                            # whitespace-only reason refused
    assert _kr["lifecycle"] == "RUNNING" and _kr["history"] == []; ok += 1                   # refusal mutates nothing
    ok += expect_fail(move, _kr, "KILLED", "worker stalled, no submit")                      # GAPS-1736 noted plain KILLED refused: no kill-scan checks/killed_count
    assert _kr["lifecycle"] == "RUNNING" and _kr["history"] == []; ok += 1                   # refusal mutates nothing
    move(_kr, "KILLED", "worker stalled, no submit", via_kill=True); assert _kr["lifecycle"] == "KILLED" and "worker stalled" in _kr["history"][-1]; ok += 1  # kill-scan path succeeds
    # GAPS-0736 C110: INVALIDATED/CANCELLED/FAILED need a reason like KILLED
    for _new, _old in (("INVALIDATED", "DONE"), ("CANCELLED", "CLAIMABLE"), ("FAILED", "RUNNING")):
        _dr = {"type_id": "T-FIXTURE", "instance_id": "DEADREASON", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _dr, _new)                                               # reasonless dead-end refused
        ok += expect_fail(move, _dr, _new, "   ")                                        # whitespace-only refused
        assert _dr["lifecycle"] == _old and _dr["history"] == []; ok += 1               # refusal mutates nothing
        if _new == "FAILED":
            ok += expect_fail(move, _dr, _new, "worker crashed")                             # GAPS-1736 noted plain FAILED refused: no failure engine/diagnosis stamp
            assert _dr["lifecycle"] == _old and _dr["history"] == []; ok += 1
            move(_dr, _new, "superseded by remint", via_failed=True)
        elif _new == "INVALIDATED":
            ok += expect_fail(move, _dr, _new, "superseded by remint")                        # GAPS-1836 noted plain INVALIDATED refused: no dependent cascade
            assert _dr["lifecycle"] == _old and _dr["history"] == []; ok += 1
            move(_dr, _new, "superseded by remint", via_invalidate=True)
        else:
            ok += expect_fail(move, _dr, _new, "superseded by remint")                        # GAPS-1936 noted plain CANCELLED refused: no dependent cascade
            assert _dr["lifecycle"] == _old and _dr["history"] == []; ok += 1
            move(_dr, _new, "superseded by remint", via_cancel=True)
        assert _dr["lifecycle"] == _new and "superseded" in _dr["history"][-1]; ok += 1  # noted succeeds
    # GAPS-0936 C179/C110: waiting hand-offs need a note naming the input/owner
    for _new, _old in (("HELD", "PENDING"), ("BLOCKED", "RUNNING"), ("ESCALATED", "HELD"), ("FROZEN", "PENDING")):
        _wr = {"type_id": "T-FIXTURE", "instance_id": "WAITREASON", "lifecycle": _old, "history": [], "held_on": ""}
        ok += expect_fail(move, _wr, _new)                                               # reasonless wait refused
        ok += expect_fail(move, _wr, _new, "   ")                                        # whitespace-only refused
        assert _wr["lifecycle"] == _old and _wr["history"] == []; ok += 1               # refusal mutates nothing
        _wkw = {"ESCALATED": {"via_escalate": True}, "FROZEN": {"via_frozen": True}}.get(_new, {})
        move(_wr, _new, "waiting PDF-ASSEMBLE-U6-ravi-PROD", **_wkw); assert _wr["lifecycle"] == _new and "waiting PDF-ASSEMBLE" in _wr["history"][-1]; ok += 1  # noted succeeds (engine flag for ESCALATED/FROZEN, GAPS-2036)
    # GAPS-2136 C179/C110: HELD/BLOCKED stamp held_on in move() itself;
    # a stale/empty held_on can no longer survive a noted wait move, and
    # an explicit held_on (mint/readiness/redo) is preserved exactly.
    for _old, _new in (("PENDING", "HELD"), ("CLAIMABLE", "HELD"), ("BLOCKED", "HELD"), ("CLAIMED", "BLOCKED")):
        _hm = {"type_id": "T-FIXTURE", "instance_id": "HELDMARK", "lifecycle": _old, "history": [], "held_on": "stale old input"}
        move(_hm, _new, "waiting NEW-INPUT-U6")
        assert _hm["lifecycle"] == _new and _hm["held_on"] == "waiting NEW-INPUT-U6" and _hm.get("held_since"); ok += 1
    _hm = {"type_id": "T-FIXTURE", "instance_id": "HELDMARK", "lifecycle": "PLANNED", "kind": "atomic", "children": [], "history": [], "held_on": ""}
    move(_hm, "HELD", "minted", via_pending=True, held_on="manual hold: owner review")
    assert _hm["held_on"] == "manual hold: owner review"; ok += 1  # explicit held_on preserved, note stays history
    # GAPS-2336 C179/C110: release (CLAIMABLE/PENDING) clears held_on +
    # held_since in move(); a stale wait mark can no longer make a ready
    # job silently unpickable, explicit held_on= still wins.
    for _old, _new, _kw in (("HELD", "CLAIMABLE", {"via_readiness": True}),
                            ("ESCALATED", "CLAIMABLE", {"via_reactivate": True}),
                            ("HELD", "PENDING", {"via_pending": True})):
        _rm = {"type_id": "T-FIXTURE", "instance_id": "RELEASEMARK", "lifecycle": _old, "history": [],
               "held_on": "stale old input", "held_since": "2026-12-17T00:00:00+00:00"}
        move(_rm, _new, "inputs ready", **_kw)
        assert _rm["lifecycle"] == _new and _rm["held_on"] == "" and _rm.get("held_since") == ""; ok += 1  # n-3023: empty-or-ISO, absent fails audit
    _rm = {"type_id": "T-FIXTURE", "instance_id": "RELEASEMARK", "lifecycle": "PLANNED", "kind": "atomic", "children": [], "history": [], "held_on": "stale"}
    move(_rm, "PENDING", "minted", via_pending=True, held_on="")
    assert _rm["held_on"] == ""; ok += 1  # mint explicit clear still exact
    # GAPS-0036 C110: unknown lifecycle refused at write(), known/absent ok
    import tempfile as _tf
    _wp = os.path.join(_tf.mkdtemp(), "UNKNOWNMARK.md")
    ok += expect_fail(write, _wp, {"type_id": "T-FIXTURE", "instance_id": "UNKNOWNMARK", "lifecycle": "PUSH80-BUILT"}, "body")
    assert not os.path.exists(_wp); ok += 1  # refusal writes nothing
    write(_wp, {"type_id": "T-FIXTURE", "instance_id": "UNKNOWNMARK", "lifecycle": "SUBMITTED", "kind": "atomic", "children": [], "claimed_by": "Forward-0001", "done_at": "2026-12-18T05:00:00Z", "seal_output": "x"}, "body")  # GAPS-0536 fixture completed: SUBMITTED now needs its seal mark
    assert read(_wp)[0]["lifecycle"] == "SUBMITTED"; ok += 1  # repair to a real state lands
    # GAPS-0136 C110: lifecycle change via write() needs the move() mark
    _wm = {"type_id": "T-FIXTURE", "instance_id": "WRITEMARK", "lifecycle": "IN_REVIEW", "kind": "atomic", "children": [], "maker_run": "Context-0001", "history": ["t SUBMITTED->IN_REVIEW"], "side_review": {"by": "Context-agent", "verdict": "yes", "evidence": "ok", "at": "2026-12-19T08:00:00+00:00"}}
    write(_wp, _wm, "body"); ok += 1  # same-state rewrite lands
    ok += expect_fail(write, _wp, dict(_wm, lifecycle="DONE"), "body")  # hand-set verdict refused
    ok += expect_fail(write, _wp, dict(_wm, lifecycle="DONE", history=_wm["history"] + ["t SUBMITTED->DONE"]), "body")  # wrong-origin mark refused
    assert read(_wp)[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # refusals wrote nothing
    _wm2 = dict(_wm, history=list(_wm["history"]), review={"by": "TestB-agent", "verdict": "yes", "evidence": "ok", "at": "2026-12-19T08:00:00+00:00"}); move(_wm2, "DONE", "evidence", via_review=True)
    write(_wp, _wm2, "body"); assert read(_wp)[0]["lifecycle"] == "DONE"; ok += 1  # engine move + write lands
    ok += expect_fail(write, _wp, {"type_id": "T-FIXTURE", "instance_id": "WRITEMARK", "history": _wm2["history"]}, "body")  # dropping lifecycle refused
    # GAPS-0236 C110/C407: verdict stamp must agree with lifecycle at write()
    _vm = {"type_id": "T-FIXTURE", "instance_id": "VERDICTSTAMP", "lifecycle": "DONE", "kind": "atomic", "children": [], "history": ["t IN_REVIEW->DONE"],
           "review": {"by": "TestB-agent", "verdict": "yes", "evidence": "ok", "at": "2026-12-19T08:00:00+00:00"}}
    write(_wp, _vm, "body"); ok += 1  # DONE + review yes lands
    ok += expect_fail(write, _wp, dict(_vm, review=dict(_vm["review"], verdict="no")), "body")  # DONE + review no refused
    ok += expect_fail(write, _wp, dict(_vm, review=dict(_vm["review"], verdict="maybe")), "body")  # garbage verdict refused
    ok += expect_fail(write, _wp, dict(_vm, side_review={"by": "Context-agent", "verdict": "no", "evidence": "bad", "at": "2026-12-19T08:00:00+00:00"}), "body")  # DONE + side no refused
    assert read(_wp)[0]["review"]["verdict"] == "yes"; ok += 1  # refusals wrote nothing
    write(_wp, dict(_vm, lifecycle="REJECTED", history=_vm["history"] + ["t DONE->REJECTED"],
                    review=dict(_vm["review"], verdict="no"),
                    side_review={"by": "Context-agent", "verdict": "yes", "evidence": "ok", "at": "2026-12-19T08:00:00+00:00"}), "body"); ok += 1  # REJECTED + review no + side yes (cross no) lands
    ok += expect_fail(write, _wp, dict(_vm, lifecycle="REJECTED", history=_vm["history"] + ["t DONE->REJECTED"]), "body")  # REJECTED + review yes refused
    _vm2 = {"type_id": "T-FIXTURE", "instance_id": "VERDICTSTAMP", "lifecycle": "IN_REVIEW", "kind": "atomic", "children": [], "maker_run": "Context-0001", "history": ["t SUBMITTED->IN_REVIEW"],
            "side_review": {"by": "Context-agent", "verdict": "yes", "evidence": "ok", "at": "2026-12-19T08:00:00+00:00"}}
    _wp2 = os.path.join(_tf.mkdtemp(), "VERDICTSTAMP2.md")
    write(_wp2, _vm2, "body"); ok += 1  # IN_REVIEW + side yes lands
    ok += expect_fail(write, _wp2, dict(_vm2, maker_run=""), "body")  # REG13: IN_REVIEW + empty maker_run refused
    ok += expect_fail(write, _wp2, dict(_vm2, side_review=dict(_vm2["side_review"], verdict="no")), "body")  # IN_REVIEW + side no refused (same-state stamp flip)
    # GAPS-0336 C110/C407: verdict state must carry its complete stamp
    _wp3 = os.path.join(_tf.mkdtemp(), "STAMPMARK.md")
    ok += expect_fail(write, _wp3, {"type_id": "T-FIXTURE", "instance_id": "STAMPMARK", "lifecycle": "DONE", "kind": "atomic", "children": [], "history": ["t IN_REVIEW->DONE"]}, "body")  # DONE no stamp refused
    ok += expect_fail(write, _wp3, {"type_id": "T-FIXTURE", "instance_id": "STAMPMARK", "lifecycle": "REJECTED", "kind": "atomic", "children": [], "history": ["t IN_REVIEW->REJECTED"]}, "body")  # REJECTED no stamp refused
    ok += expect_fail(write, _wp3, {"type_id": "T-FIXTURE", "instance_id": "STAMPMARK", "lifecycle": "IN_REVIEW", "kind": "atomic", "children": [], "history": ["t SUBMITTED->IN_REVIEW"]}, "body")  # IN_REVIEW no side stamp refused
    ok += expect_fail(write, _wp3, dict(_vm, review={"verdict": "yes"}), "body")  # stamp without by/evidence refused
    ok += expect_fail(write, _wp3, dict(_vm, review={k: v for k, v in _vm["review"].items() if k != "at"}), "body")  # n-3136: review stamp missing at refused
    ok += expect_fail(write, _wp3, dict(_vm2, side_review={k: v for k, v in _vm2["side_review"].items() if k != "at"}), "body")  # n-3136: side_review stamp missing at refused
    ok += expect_fail(write, _wp3, dict(_vm, review="yes"), "body")  # string stamp refused
    assert not os.path.exists(_wp3); ok += 1  # refusals wrote nothing
    write(_wp3, {"type_id": "T-FIXTURE", "instance_id": "STAMPMARK", "lifecycle": "DONE", "kind": "atomic", "children": [], "run_kind": "adopted", "history": ["t ADOPT"]}, "body")
    assert read(_wp3)[0]["lifecycle"] == "DONE"; ok += 1  # adopted DONE exempt
    write(_wp3, dict(_vm, history=_vm["history"] + ["t DONE->DONE"]), "body"); ok += 1  # repair: complete stamp {by,verdict,evidence,at} lands (n-3136)
    # GAPS-0436 C179/C116/C110: waiting/claimed/ready state carries its mark
    _wp4 = os.path.join(_tf.mkdtemp(), "STATEMARK.md")
    for _fm in ({"instance_id": "STATEMARK", "lifecycle": "HELD", "history": []},
                {"instance_id": "STATEMARK", "lifecycle": "BLOCKED", "history": [], "held_on": "  "},
                {"instance_id": "STATEMARK", "lifecycle": "ESCALATED", "history": []},
                {"instance_id": "STATEMARK", "lifecycle": "CLAIMED", "history": []},
                {"instance_id": "STATEMARK", "lifecycle": "RUNNING", "history": [], "claimed_by": ""},
                {"instance_id": "STATEMARK", "lifecycle": "CLAIMABLE", "history": [], "claimed_by": "Forward-0001"},
                {"instance_id": "STATEMARK", "lifecycle": "CLAIMABLE", "history": [], "held_on": "stale input"}):
        ok += expect_fail(write, _wp4, _fm, "body")  # mark-less/stale-mark state refused
    assert not os.path.exists(_wp4); ok += 1  # refusals wrote nothing
    write(_wp4, {"type_id": "T-FIXTURE", "instance_id": "STATEMARK", "lifecycle": "HELD", "kind": "atomic", "children": [], "history": [], "held_on": "PDF-ASSEMBLE-U6 DONE"}, "body"); ok += 1  # held_on named lands
    write(_wp4, {"type_id": "T-FIXTURE", "instance_id": "STATEMARK", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [], "history": ["t HELD->CLAIMABLE"], "held_on": "", "claimed_by": ""}, "body"); ok += 1  # clean release lands
    write(_wp4, {"type_id": "T-FIXTURE", "instance_id": "STATEMARK", "lifecycle": "CLAIMED", "kind": "atomic", "children": [], "history": ["t HELD->CLAIMABLE", "t CLAIMABLE->CLAIMED"], "claimed_by": "Forward-0001"}, "body"); ok += 1  # claimed_by named lands
    # GAPS-0536 C114/C110: SUBMITTED carries its seal mark
    _wp5 = os.path.join(_tf.mkdtemp(), "SEALMARK.md")
    for _fm in ({"instance_id": "SEALMARK", "lifecycle": "SUBMITTED", "history": []},
                {"instance_id": "SEALMARK", "lifecycle": "SUBMITTED", "history": [], "claimed_by": "Forward-0001"},
                {"instance_id": "SEALMARK", "lifecycle": "SUBMITTED", "history": [], "claimed_by": "Forward-0001", "done_at": "2026-12-18T05:00:00Z"},
                {"instance_id": "SEALMARK", "lifecycle": "SUBMITTED", "history": [], "claimed_by": "Forward-0001", "done_at": "2026-12-18T05:00:00Z", "seal_output": "  "}):
        ok += expect_fail(write, _wp5, _fm, "body")  # seal-mark-less SUBMITTED refused
    assert not os.path.exists(_wp5); ok += 1  # refusals wrote nothing
    write(_wp5, {"type_id": "T-FIXTURE", "instance_id": "SEALMARK", "lifecycle": "SUBMITTED", "kind": "atomic", "children": [], "history": ["t RUNNING->SUBMITTED output x"], "claimed_by": "Forward-0001", "done_at": "2026-12-18T05:00:00Z", "seal_output": "plans/job_instances/SEALMARK.files/submit.md"}, "body"); ok += 1  # complete seal mark lands
    # GAPS-0636 C110: dead-end state carries its reason mark
    _wp6 = os.path.join(_tf.mkdtemp(), "DEADMARK.md")
    for _lc in ("INVALIDATED", "CANCELLED", "KILLED", "FAILED"):
        ok += expect_fail(write, _wp6, {"type_id": "T-FIXTURE", "instance_id": "DEADMARK", "lifecycle": _lc, "history": []}, "body")  # reason-less dead end refused
        ok += expect_fail(write, _wp6, {"type_id": "T-FIXTURE", "instance_id": "DEADMARK", "lifecycle": _lc, "history": [f"t CLAIMABLE->{_lc}"]}, "body")  # move line without reason refused
    assert not os.path.exists(_wp6); ok += 1  # refusals wrote nothing
    write(_wp6, {"type_id": "T-FIXTURE", "instance_id": "DEADMARK", "lifecycle": "INVALIDATED", "kind": "atomic", "children": [], "history": ["t CLAIMABLE->INVALIDATED upstream PDF-U6 invalidated"]}, "body"); ok += 1  # reasoned dead end lands
    # GAPS-0736 C110: terminal state never lands through write()
    _wp7 = os.path.join(_tf.mkdtemp(), "TERMMARK.md")
    for _lc in ("SEALED", "LANDED", "CONDENSED"):
        ok += expect_fail(write, _wp7, {"type_id": "T-FIXTURE", "instance_id": "TERMMARK", "lifecycle": _lc, "history": []}, "body")  # mark-less terminal refused
        ok += expect_fail(write, _wp7, {"type_id": "T-FIXTURE", "instance_id": "TERMMARK", "lifecycle": _lc, "history": [f"t DONE->{_lc} forged"]}, "body")  # forged history still refused: no evidence engine
    assert not os.path.exists(_wp7); ok += 1  # refusals wrote nothing
    # GAPS-0836 C110: PLANNED/PENDING carry the mint mark at write()
    _wp8 = os.path.join(_tf.mkdtemp(), "MINTMARK.md")
    ok += expect_fail(write, _wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PLANNED", "kind": "atomic", "children": [], "history": []}, "body")  # pre-mint state on disk refused
    ok += expect_fail(write, _wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": []}, "body")  # mark-less PENDING refused
    ok += expect_fail(write, _wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING"]}, "body")  # move line without mint note refused
    ok += expect_fail(write, _wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"], "claimed_by": "w1"}, "body")  # stale claim refused
    ok += expect_fail(write, _wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"], "held_on": "stale input"}, "body")  # stale wait refused
    assert not os.path.exists(_wp8); ok += 1  # refusals wrote nothing
    write(_wp8, {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"], "claimed_by": "", "held_on": ""}, "body"); ok += 1  # minted PENDING lands
    # TLDR-0652y (n-3114 REG26): CLAIMED stamp on a PENDING copy refused at
    # write time, even with a forged history line; claim-time marks alone
    # on PENDING/CLAIMABLE refused too. CLAIMABLE->CLAIMED still lands.
    _pend = {"type_id": "T-FIXTURE", "instance_id": "MINTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"], "claimed_by": "", "held_on": ""}
    ok += expect_fail(write, _wp8, dict(_pend, claimed_at="2026-12-19T11:22:05+00:00", kill_at="2026-12-19T11:42:05+00:00"), "body")  # claim marks on PENDING refused
    ok += expect_fail(write, _wp8, dict(_pend, lifecycle="CLAIMED", claimed_by="Forward-0621", claimed_at="2026-12-19T11:22:05+00:00", kill_at="2026-12-19T11:42:05+00:00", history=_pend["history"] + ["t PENDING->CLAIMED by Forward-0621"]), "body")  # CLAIMED stamp on PENDING copy refused
    assert read(_wp8)[0]["lifecycle"] == "PENDING"; ok += 1  # refusals left PENDING intact
    write(_wp8, dict(_pend, lifecycle="CLAIMABLE", history=_pend["history"] + ["t PENDING->CLAIMABLE inputs ready"]), "body"); ok += 1  # readiness release lands
    ok += expect_fail(write, _wp8, dict(_pend, lifecycle="CLAIMABLE", claimed_at="2026-12-19T11:22:05+00:00", history=_pend["history"] + ["t PENDING->CLAIMABLE inputs ready"]), "body")  # stale claimed_at on CLAIMABLE refused
    write(_wp8, dict(_pend, lifecycle="CLAIMED", claimed_by="Forward-0621", claimed_at="2026-12-19T11:44:00+00:00", kill_at="2026-12-19T12:04:00+00:00", history=_pend["history"] + ["t PENDING->CLAIMABLE inputs ready", "t CLAIMABLE->CLAIMED by Forward-0621"]), "body"); ok += 1  # claim on CLAIMABLE lands
    # GAPS-0936 C110: identity mark at write() — instance_id + type_id
    _wp9 = os.path.join(_tf.mkdtemp(), "IDENTMARK.md")
    ok += expect_fail(write, _wp9, {"lifecycle": "PENDING", "history": ["t PLANNED->PENDING minted"]}, "body")  # no identity refused
    ok += expect_fail(write, _wp9, {"instance_id": "IDENTMARK", "lifecycle": "PENDING", "history": ["t PLANNED->PENDING minted"]}, "body")  # no type_id refused
    ok += expect_fail(write, _wp9, {"type_id": "T-FIXTURE", "lifecycle": "PENDING", "history": ["t PLANNED->PENDING minted"]}, "body")  # no instance_id refused
    ok += expect_fail(write, _wp9, {"type_id": " ", "instance_id": "IDENTMARK", "lifecycle": "PENDING", "history": ["t PLANNED->PENDING minted"]}, "body")  # blank type_id refused
    assert not os.path.exists(_wp9); ok += 1  # refusals wrote nothing
    write(_wp9, {"type_id": "T-FIXTURE", "instance_id": "IDENTMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"]}, "body"); ok += 1  # identified instance lands
    # GAPS-1036 C422/C110: ownership mark readable at write()
    _wp10 = os.path.join(_tf.mkdtemp(), "OWNMARK.md")
    _own = {"type_id": "T-FIXTURE", "instance_id": "OWNMARK", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t PLANNED->PENDING minted"]}
    ok += expect_fail(write, _wp10, dict(_own, side="mars", run_kind="test"), "body")  # garbage side refused
    ok += expect_fail(write, _wp10, dict(_own, side="ravi", run_kind="banana"), "body")  # garbage run_kind refused
    ok += expect_fail(write, _wp10, dict(_own, run_kind="test"), "body")  # run_kind without side refused
    ok += expect_fail(write, _wp10, dict(_own, run_kind="production"), "body")  # production without side refused
    assert not os.path.exists(_wp10); ok += 1  # refusals wrote nothing
    write(_wp10, dict(_own, side="pool", run_kind="production"), "body"); ok += 1  # complete ownership mark lands
    write(_wp10, dict(_own, side="ravi"), "body"); ok += 1  # side-only legacy shape lands
    write(_wp10, dict(_own, run_kind="adopted"), "body"); ok += 1  # adopted no-side lands
    # GAPS-1136 C228/C110: priority mark readable at write()
    _wp11 = os.path.join(_tf.mkdtemp(), "PRIMARK.md")
    ok += expect_fail(write, _wp11, dict(_own, side="ravi", run_kind="test", priority="banana"), "body")  # garbage priority refused
    ok += expect_fail(write, _wp11, dict(_own, side="ravi", run_kind="test", priority=1.5), "body")  # float priority refused
    ok += expect_fail(write, _wp11, dict(_own, side="ravi", run_kind="test", priority=True), "body")  # bool priority refused
    assert not os.path.exists(_wp11); ok += 1  # refusals wrote nothing
    write(_wp11, dict(_own, side="ravi", run_kind="test", priority=1), "body"); ok += 1  # integer priority lands
    write(_wp11, dict(_own, side="ravi", run_kind="test"), "body"); ok += 1  # absent priority (default 50) lands
    # GAPS-1236 C120/C110: version-pin mark readable at write()
    _wp12 = os.path.join(_tf.mkdtemp(), "VERMARK.md")
    for _bad in ("banana", 1.5, True, 0, -2):
        ok += expect_fail(write, _wp12, dict(_own, side="ravi", run_kind="test", type_version=_bad), "body")  # garbage pin refused
    assert not os.path.exists(_wp12); ok += 1  # refusals wrote nothing
    write(_wp12, dict(_own, side="ravi", run_kind="test", type_version=11), "body"); ok += 1  # integer pin lands
    write(_wp12, dict(_own, run_kind="adopted", type_version="11"), "body"); ok += 1  # adopted digit-string pin lands
    # GAPS-1336b C109/C110: size-estimate mark readable at write()
    _wp13 = os.path.join(_tf.mkdtemp(), "ESTMARK.md")
    for _bad in ("soon", 1.5, True, 0, -5):
        ok += expect_fail(write, _wp13, dict(_own, side="ravi", run_kind="test", estimated_minutes=_bad), "body")  # garbage estimate refused
    assert not os.path.exists(_wp13); ok += 1  # refusals wrote nothing
    write(_wp13, dict(_own, side="ravi", run_kind="test", estimated_minutes=8), "body"); ok += 1  # integer estimate lands
    write(_wp13, dict(_own, run_kind="adopted"), "body"); ok += 1  # absent estimate (adopted/default) lands
    # GAPS-1436b C188/C110: deadline mark readable at write()
    _wp14 = os.path.join(_tf.mkdtemp(), "DLMARK.md")
    for _bad in ("soon", 123, 1.5, True, "2026-13-99", "12/18/2026"):
        ok += expect_fail(write, _wp14, dict(_own, side="ravi", run_kind="test", deadline=_bad), "body")  # garbage deadline refused
    assert not os.path.exists(_wp14); ok += 1  # refusals wrote nothing
    write(_wp14, dict(_own, side="ravi", run_kind="test", deadline="2026-12-16"), "body"); ok += 1  # ISO date lands
    write(_wp14, dict(_own, side="ravi", run_kind="test", deadline=""), "body"); ok += 1  # empty deadline (default 9999) lands
    write(_wp14, dict(_own, side="ravi", run_kind="test"), "body"); ok += 1  # absent deadline lands
    # GAPS-1536 C116/C193/C110: timestamp marks readable at write()
    _wp15 = os.path.join(_tf.mkdtemp(), "TSMARK.md")
    for _tk in ("claimed_at", "kill_at", "done_at", "held_since"):
        for _bad in ("soon", 123, True, "2026-13-99T99:99"):
            ok += expect_fail(write, _wp15, dict(_own, side="ravi", run_kind="test", **{_tk: _bad}), "body")  # garbage timestamp refused
    assert not os.path.exists(_wp15); ok += 1  # refusals wrote nothing
    write(_wp15, dict(_own, side="ravi", run_kind="test", lifecycle="CLAIMED", claimed_by="Forward-0001", claimed_at="2026-12-18T15:36:00+00:00", kill_at="2026-12-18T15:56:00+00:00", done_at="2026-12-18T15:50:00+00:00", held_since=""), "body"); ok += 1  # tz-aware ISO + empty land (CLAIMED: TLDR-0652y refuses claim marks on PENDING)
    # n-3142 unit 3 (TLDR-0933): tz-aware binding on the five
    # instant fields -- naive and date-only refused per field,
    # tz-aware lands per field; done_at legacy naive-space lands
    # only unchanged from disk (adopted U1-U5), never as a new write.
    for _tk in ("claimed_at", "kill_at", "done_at", "held_since", "reviewed_at"):
        _base15 = dict(_own, side="ravi", run_kind="test")
        if _tk in ("claimed_at", "kill_at"):
            _base15.update(lifecycle="CLAIMED", claimed_by="Forward-0001")
        _wp15f = os.path.join(_tf.mkdtemp(), "TZMARK.md")
        for _bad in ("2026-12-19T13:00:00", "2026-12-19", "2026-12-12 18:26"):
            ok += expect_fail(write, _wp15f, dict(_base15, **{_tk: _bad}), "body")  # naive/date-only/space refused
        assert not os.path.exists(_wp15f); ok += 1  # refusals wrote nothing
        write(_wp15f, dict(_base15, **{_tk: "2026-12-19T13:00:00+00:00"}), "body"); ok += 1  # tz-aware lands
    _wp15b = os.path.join(_tf.mkdtemp(), "LEGACYDONE.md")
    with open(_wp15b, "w") as _lf:
        _lf.write("---\ntype_id: T-FIXTURE\ninstance_id: OWNMARK\nlifecycle: PENDING\nside: ravi\nrun_kind: test\ndone_at: '2026-12-12 18:26'\nhistory: ['t PLANNED->PENDING minted']\n---\nbody")
    write(_wp15b, dict(_own, side="ravi", run_kind="test", done_at="2026-12-12 18:26"), "body"); ok += 1  # landed legacy done_at unchanged carries through rewrite
    ok += expect_fail(write, _wp15b, dict(_own, side="ravi", run_kind="test", done_at="2026-12-13 10:00"), "body")  # changed naive done_at refused
    ok += expect_fail(write, _wp15b, dict(_own, side="ravi", run_kind="test", done_at="2026-12-13"), "body")  # changed date-only done_at refused
    # GAPS-1636 C179/C193/C110: counter marks readable at write()
    _wp16 = os.path.join(_tf.mkdtemp(), "CNTMARK.md")
    for _ck in ("held_count", "chain_strikes", "killed_count"):
        for _bad in ("two", 1.5, True, -1):
            ok += expect_fail(write, _wp16, dict(_own, side="ravi", run_kind="test", **{_ck: _bad}), "body")  # garbage counter refused
    assert not os.path.exists(_wp16); ok += 1  # refusals wrote nothing
    write(_wp16, dict(_own, side="ravi", run_kind="test", held_count=0, chain_strikes=2, killed_count=1), "body"); ok += 1  # integer counters land
    write(_wp16, dict(_own, side="ravi", run_kind="test"), "body"); ok += 1  # absent counters land
    # GAPS-1736 C112/C110: attempt/duration marks readable at write()
    _wp17 = os.path.join(_tf.mkdtemp(), "DURMARK.md")
    for _bad in ("two", 1.5, True, -1):
        ok += expect_fail(write, _wp17, dict(_own, side="ravi", run_kind="test", attempts=_bad), "body")  # garbage attempts refused
    for _dk in ("held_minutes", "own_minutes", "review_wait_minutes"):
        for _bad in ("soon", True, -1):
            ok += expect_fail(write, _wp17, dict(_own, side="ravi", run_kind="test", **{_dk: _bad}), "body")  # garbage duration refused
    assert not os.path.exists(_wp17); ok += 1  # refusals wrote nothing
    write(_wp17, dict(_own, side="ravi", run_kind="test", attempts=1, held_minutes=0, own_minutes=1.4, review_wait_minutes=""), "body"); ok += 1  # measured marks land
    write(_wp17, dict(_own, side="ravi", run_kind="test"), "body"); ok += 1  # absent marks land
    # GAPS-1836 C230/C191/C110: list marks readable at write()
    _wp18 = os.path.join(_tf.mkdtemp(), "LISTMARK.md")
    for _bad in ("garbage", {"a": 1}, [123]):
        ok += expect_fail(write, _wp18, dict(_own, side="ravi", run_kind="test", history=_bad), "body")  # garbage history refused
    for _bad in ("PDF-X-ravi-R1", {"a": 1}, [123], [""]):
        ok += expect_fail(write, _wp18, dict(_own, side="ravi", run_kind="test", depends_on_instances=_bad), "body")  # garbage deps refused
    assert not os.path.exists(_wp18); ok += 1  # refusals wrote nothing
    write(_wp18, dict(_own, side="ravi", run_kind="test", depends_on_instances=["PDF-X-ravi-R1"]), "body"); ok += 1  # list marks land
    write(_wp18, dict(_own, side="ravi", run_kind="test", depends_on_instances=None), "body"); ok += 1  # None deps land (history=None on PENDING still refused by mint-mark gate above)
    # GAPS-1936 C064/C110: path marks readable at write()
    _wp19 = os.path.join(_tf.mkdtemp(), "PATHMARK.md")
    for _pk in ("inputs", "target_files", "target_paths", "may_create_paths"):
        for _bad in ("plans/x.md", {"a": 1}, [123], [""]):
            ok += expect_fail(write, _wp19, dict(_own, side="ravi", run_kind="test", **{_pk: _bad}), "body")  # garbage path mark refused
    assert not os.path.exists(_wp19); ok += 1  # refusals wrote nothing
    write(_wp19, dict(_own, side="ravi", run_kind="test", inputs=["unit file"], target_files=["plans/x.md"], target_paths=[], may_create_paths=["/entries/*"]), "body"); ok += 1  # path marks land
    write(_wp19, dict(_own, side="ravi", run_kind="test", inputs=None, target_files=None), "body"); ok += 1  # absent/None path marks land
    # GAPS-2136 C430/C110: critique mark readable at write()
    _wp20 = os.path.join(_tf.mkdtemp(), "CRITMARK.md")
    for _bad in ("yes", 123, {"pass": 1}, [123], ["clean"],
                 [{"pass": "two", "by": "X", "verdict": "clean", "note": "n"}],
                 [{"pass": True, "by": "X", "verdict": "clean", "note": "n"}],
                 [{"pass": 0, "by": "X", "verdict": "clean", "note": "n"}],
                 [{"pass": 1, "by": "", "verdict": "clean", "note": "n"}],
                 [{"pass": 1, "by": "X", "verdict": "banana", "note": "n"}],
                 [{"pass": 1, "by": "X", "verdict": "clean", "note": ""}],
                 [{"pass": 1, "by": "X", "verdict": "clean", "note": "n", "side": "mars"}]):
        ok += expect_fail(write, _wp20, dict(_own, side="ravi", run_kind="test", critique=_bad), "body")  # garbage critique refused
    assert not os.path.exists(_wp20); ok += 1  # refusals wrote nothing
    write(_wp20, dict(_own, side="ravi", run_kind="test", critique=[{"pass": 1, "by": "X", "verdict": "flagged", "note": "n", "side": "ravi"}, {"pass": 2, "by": "Y", "verdict": "clean", "note": "n2"}]), "body"); ok += 1  # critique stamps land (legacy no-side ok)
    write(_wp20, dict(_own, side="ravi", run_kind="test", critique=None), "body"); ok += 1  # absent/None critique lands
    # GAPS-2236 C120/C110: source-pin mark readable at write()
    _wp21 = os.path.join(_tf.mkdtemp(), "SRCMARK.md")
    for _bad in ("plans/x.md", 123, {"path": "x"}, [123], [""],
                 [{"sha": "abc"}], [{"path": ""}], [{"path": 123}],
                 [{"path": "x", "sha": ""}], [{"path": "x", "sha": 123}]):
        ok += expect_fail(write, _wp21, dict(_own, side="ravi", run_kind="test", source=_bad), "body")  # garbage source refused
    assert not os.path.exists(_wp21); ok += 1  # refusals wrote nothing
    write(_wp21, dict(_own, side="ravi", run_kind="test", source=[{"path": "x", "sha": "abc"}, {"path": "y"}, "plans/z.md @abc"]), "body"); ok += 1  # pinned + legacy source lands
    write(_wp21, dict(_own, side="ravi", run_kind="test", source=None), "body"); ok += 1  # absent/None source lands
    # GAPS-2336 C099/C102/C110: objective/scope mark readable at write()
    _wp22 = os.path.join(_tf.mkdtemp(), "OBJMARK.md")
    for _bad in ({"objective": ""}, {"objective": 123}, {"objective": {}}, {"objective": []},
                 {"scope": "unit-06"}, {"scope": 123}, {"scope": []},
                 {"scope": {"unit": 123}}, {"scope": {123: "x"}}):
        ok += expect_fail(write, _wp22, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage objective/scope refused
    assert not os.path.exists(_wp22); ok += 1  # refusals wrote nothing
    write(_wp22, dict(_own, side="ravi", run_kind="test", objective="round R1: check unit-06 panels", scope={"video": "section-zero", "unit": "unit-06", "segment": "", "scene": "", "beat": ""}), "body"); ok += 1  # objective+scope lands
    write(_wp22, dict(_own, side="ravi", run_kind="test", objective=None, scope=None), "body"); ok += 1  # absent/None lands
    # GAPS-0036d C207/C110: lane-routing mark readable at write()
    _wp23 = os.path.join(_tf.mkdtemp(), "LANEMARK.md")
    for _bad in ({"default_lane": 123}, {"default_lane": "two words"},
                 {"side_chats": "builder"}, {"side_chats": [123]},
                 {"side_chats": [""]}, {"side_chats": 123}):
        ok += expect_fail(write, _wp23, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage lane role refused
    assert not os.path.exists(_wp23); ok += 1  # refusals wrote nothing
    write(_wp23, dict(_own, side="ravi", run_kind="test", default_lane="builder", side_chats=["builder", "reviewer"]), "body"); ok += 1  # lane roles land
    write(_wp23, dict(_own, side="ravi", run_kind="test", default_lane=None, side_chats=None), "body"); ok += 1  # absent/None lands
    # GAPS-0136 C102/C103/C110: kind/children mark readable at write()
    _wp24 = os.path.join(_tf.mkdtemp(), "KINDMARK.md")
    for _bad in ({"kind": "banana"}, {"kind": 123},
                 {"kind": "atomic", "children": "KID1"},
                 {"kind": "composite", "children": [123]},
                 {"kind": "composite", "children": [""]},
                 {"kind": "atomic", "children": ["KID1"]}):
        ok += expect_fail(write, _wp24, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage kind/children refused
    assert not os.path.exists(_wp24); ok += 1  # refusals wrote nothing
    write(_wp24, dict(_own, side="ravi", run_kind="test", kind="composite", children=["KID1", "KID2"]), "body"); ok += 1  # composite frame lands
    write(_wp24, dict(_own, side="ravi", run_kind="test", kind="composite", children=[]), "body"); ok += 1  # frame opens before children mint
    write(_wp24, dict(_own, side="ravi", run_kind="test", kind="atomic", children=[]), "body"); ok += 1  # atomic lands (complete)
    # C102/A-1159: absent kind/children refused on non-adopted writes
    for _abs in ({"kind": None, "children": None}, {"kind": "atomic"}, {"children": []}, {}):
        _d = dict(_own, side="ravi", run_kind="test"); _d.pop("kind", None); _d.pop("children", None); _d.update(_abs)
        ok += expect_fail(write, _wp24, _d, "body")  # absent kind/children refused
    _ex = dict(_own, run_kind="adopted", instance_id="PDF-FINAL100-U01-ravi-ADOPT")
    _ex.pop("kind", None); _ex.pop("children", None)
    write(_wp24, _ex, "body"); ok += 1  # listed adopted exemption passes absent
    ok += expect_fail(write, _wp24, dict(_ex, run_kind="test", side="ravi"), "body")  # listed id as test refused
    ok += expect_fail(write, _wp24, dict(_ex, instance_id="UNLISTED-ADOPT"), "body")  # unlisted adopted refused
    # r-2427 row60 / wake0253: list marks readable at write()
    _wp25 = os.path.join(_tf.mkdtemp(), "LISTMARK.md")
    for _bad in ({"filter_tags": "pdf"}, {"filter_tags": [123]},
                 {"filter_tags": [""]}, {"filter_tags": 123},
                 {"filter_tags": ["  "]},
                 {"skills_to_load": "pdf"}, {"skills_to_load": [123]},
                 {"skills_to_load": [""]}, {"skills_to_load": 123},
                 {"skills_to_load": ["  "]}):
        ok += expect_fail(write, _wp25, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage list mark refused
    assert not os.path.exists(_wp25); ok += 1  # refusals wrote nothing
    write(_wp25, dict(_own, side="ravi", run_kind="test", filter_tags=["pdf", "forward"], skills_to_load=[]), "body"); ok += 1  # list marks land
    write(_wp25, dict(_own, side="ravi", run_kind="test", filter_tags=None, skills_to_load=None), "body"); ok += 1  # absent/None lands
    # GAPS-0336 C109/C193/C110: size/kill marks readable at write()
    _wp26 = os.path.join(_tf.mkdtemp(), "SIZEMARK.md")
    for _bad in ({"size_bucket": "10"}, {"size_bucket": 7},
                 {"size_bucket": 0}, {"size_bucket": True},
                 {"size_bucket": 10.0},
                 {"kill_at_minutes": "20"}, {"kill_at_minutes": 0},
                 {"kill_at_minutes": -20}, {"kill_at_minutes": True},
                 {"size_bucket": 10, "kill_at_minutes": 15},
                 {"size_bucket": 10, "kill_at_minutes": 60}):
        ok += expect_fail(write, _wp26, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage size/kill mark refused
    assert not os.path.exists(_wp26); ok += 1  # refusals wrote nothing
    write(_wp26, dict(_own, side="ravi", run_kind="test", size_bucket=10, kill_at_minutes=20), "body"); ok += 1  # bucket pair lands
    write(_wp26, dict(_own, side="ravi", run_kind="test", kill_at_minutes=20), "body"); ok += 1  # kill-only legacy lands
    write(_wp26, dict(_own, side="ravi", run_kind="test", size_bucket=None, kill_at_minutes=None), "body"); ok += 1  # absent/None lands (adopted)
    # GAPS-0436 C108/C110: contract marks readable at write()
    _wp27 = os.path.join(_tf.mkdtemp(), "CONTRACTMARK.md")
    for _bad in ({"standards_groups": "visual"}, {"standards_groups": [123]},
                 {"standards_groups": [""]}, {"instance_fill": "objective"},
                 {"instance_fill": [123]}, {"instance_fill": [""]},
                 {"deliverables": "x"}, {"deliverables": ["banana"]},
                 {"deliverables": [123]}, {"deliverables": [{"kind": "file"}]},
                 {"deliverables": [{"check": ""}]}, {"deliverables": [{"check": 123}]},
                 {"deliverables": [{"check": "true", "kind": 123}]}):
        ok += expect_fail(write, _wp27, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage contract mark refused
    assert not os.path.exists(_wp27); ok += 1  # refusals wrote nothing
    write(_wp27, dict(_own, side="ravi", run_kind="test", standards_groups=["visual"], instance_fill=["objective"], deliverables=[{"kind": "file", "path": "x.md", "check": "true"}, {"kind": "gate", "input": True, "path": "y.md", "check": "true"}]), "body"); ok += 1  # contract marks land
    write(_wp27, dict(_own, side="ravi", run_kind="test", standards_groups=None, instance_fill=[], deliverables=[]), "body"); ok += 1  # absent/None/empty lands (adopted)
    # GAPS-0636 C116/C114/C110: identity-string marks readable at write()
    _wp28 = os.path.join(_tf.mkdtemp(), "IDMARK.md")
    for _bad in ({"seal_output": 123}, {"maker_run": 123},
                 {"claimed_head": 123}, {"skill_path": 123},
                 {"skill_sha": 123}, {"style_sha": []},
                 {"reviewed_at": "soon"}, {"reviewed_at": 123},
                 {"lifecycle": "CLAIMED", "claimed_by": 123},
                 {"lifecycle": "CLAIMED", "claimed_by": {"by": "x"}},
                 {"lifecycle": "HELD", "held_on": ["x"]}):
        ok += expect_fail(write, _wp28, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage identity mark refused
    assert not os.path.exists(_wp28); ok += 1  # refusals wrote nothing
    write(_wp28, dict(_own, side="ravi", run_kind="test", seal_output="x.md", maker_run="ravi-a", reviewed_at="2026-12-19T06:00:00+00:00"), "body"); ok += 1  # identity marks land
    write(_wp28, dict(_own, side="ravi", run_kind="test", seal_output=None, maker_run="", reviewed_at=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-0736b C110/C116: review-record marks readable at write()
    _wp29 = os.path.join(_tf.mkdtemp(), "RECMARK.md")
    for _bad in ({"review_claim": "x"},
                 {"review_claim": {"by": 123, "at": "2026-12-19T07:00:00+00:00", "expires": "2026-12-19T07:30:00+00:00"}},
                 {"review_claim": {"by": "a", "at": "2026-12-19T07:00:00+00:00", "expires": "garbage"}},
                 {"review_claim": {"at": "2026-12-19T07:00:00+00:00"}},
                 {"side_reviews": "yes"}, {"side_reviews": [123]},
                 {"side_reviews": [{"by": 123, "verdict": "yes", "at": "2026-12-19T07:00:00+00:00"}]},
                 {"side_reviews": [{"by": "a", "verdict": "maybe", "at": "2026-12-19T07:00:00+00:00"}]},
                 {"side_reviews": [{"by": "a", "verdict": "yes"}]},  # n-3139 missing at
                 {"side_reviews": [{"by": "a", "verdict": "yes", "at": "2026-12-19"}]},  # n-3139 date-only
                 {"side_reviews": [{"by": "a", "verdict": "yes", "at": "2026-12-19T13:00:00"}]},  # n-3139 naive
                 {"step_stamps": "x"}, {"step_stamps": [123]},
                 {"step_stamps": [{"step": 123, "at": "2026-12-19T07:00:00+00:00"}]},
                 {"step_stamps": [{"step": "read", "at": "soon"}]}):
        ok += expect_fail(write, _wp29, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage review record refused
    assert not os.path.exists(_wp29); ok += 1  # refusals wrote nothing
    write(_wp29, dict(_own, side="ravi", run_kind="test", review_claim={"by": "a", "at": "2026-12-19T07:00:00+00:00", "expires": "2026-12-19T07:30:00+00:00"}, side_reviews=[{"by": "a", "verdict": "yes", "at": "2026-12-19T07:00:00+00:00"}], step_stamps=[{"step": "read", "at": "2026-12-19T07:00:00+00:00"}]), "body"); ok += 1  # review records land
    write(_wp29, dict(_own, side="ravi", run_kind="test", review_claim=None, side_reviews=[], step_stamps=[]), "body"); ok += 1  # absent/None/empty lands
    # GAPS-0836 C278/C407/C110: verdict stamps readable at write()
    _wp30 = os.path.join(_tf.mkdtemp(), "VERDICTREC.md")
    _good_stamp = {"by": "noema", "verdict": "yes", "evidence": "reran checks exit 0", "at": "2026-12-19T08:00:00+00:00"}
    for _bad in ({"review": dict(_good_stamp, by=123)},
                 {"review": dict(_good_stamp, evidence={"x": 1})},
                 {"review": dict(_good_stamp, at="soon")},
                 {"review": dict(_good_stamp, at=123)},
                 {"side_review": dict(_good_stamp, by={"x": 1})},
                 {"side_review": dict(_good_stamp, evidence=123)},
                 {"side_review": dict(_good_stamp, at="garbage")},
                 {"review": dict(_good_stamp, at="2026-12-19")},  # n-3139 date-only
                 {"review": dict(_good_stamp, at="2026-12-19T13:00:00")},  # n-3139 naive
                 {"side_review": dict(_good_stamp, at="2026-12-19")},  # n-3139 date-only
                 {"side_review": dict(_good_stamp, at="2026-12-19T13:00:00")},  # n-3139 naive
                 {"review": dict(_good_stamp, second_at="soon", second_evidence="y")}):
        ok += expect_fail(write, _wp30, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage verdict stamp refused
    assert not os.path.exists(_wp30); ok += 1  # refusals wrote nothing
    write(_wp30, dict(_own, side="ravi", run_kind="test", review=_good_stamp, side_review=dict(_good_stamp, by="Context-agent")), "body"); ok += 1  # verdict stamps land
    write(_wp30, dict(_own, side="ravi", run_kind="test", review=None, side_review=None), "body"); ok += 1  # absent/None lands
    # GAPS-0936 C208/C278/C110: maker-exclusion marks readable at write()
    _wp31 = os.path.join(_tf.mkdtemp(), "MAKERMARK.md")
    for _bad in ({"chain_makers": "Context-1132"}, {"chain_makers": 123},
                 {"chain_makers": [123]}, {"chain_makers": [""]},
                 {"chain_makers": [{}]}, {"paired_makers": "Production"},
                 {"paired_makers": 123}, {"paired_makers": [123]},
                 {"paired_makers": [""]}, {"paired_makers": [{}]},
                 {"not_by": "Context-0330"}, {"not_by": 123},
                 {"not_by": [123]}, {"not_by": [""]}, {"not_by": [{}]}):
        ok += expect_fail(write, _wp31, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage maker mark refused
    assert not os.path.exists(_wp31); ok += 1  # refusals wrote nothing
    write(_wp31, dict(_own, side="ravi", run_kind="test", chain_makers=["Context-1132"], paired_makers=["Production"], not_by=["Context-0330"]), "body"); ok += 1  # maker marks land
    write(_wp31, dict(_own, side="ravi", run_kind="test", chain_makers=None, paired_makers=[], not_by=[]), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1036 C424/C110: deadline-bypass marks readable at write()
    _wp32 = os.path.join(_tf.mkdtemp(), "REASSIGNMARK.md")
    for _bad in ({"reassigned_from": 123}, {"reassigned_from": {}},
                 {"reassigned_to": 123}, {"reassigned_to": ["fallback-lane"]},
                 {"reassign_reason": 123}, {"reassigned_at": "soon"},
                 {"reassigned_at": 123}, {"reassigned_at": "2026-12-19"},
                 {"reviewed_by_fallback": 123}, {"reviewed_by_fallback": {}},
                 {"run_by_other_side": 123}, {"run_by_other_side": []}):
        ok += expect_fail(write, _wp32, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage bypass mark refused
    assert not os.path.exists(_wp32); ok += 1  # refusals wrote nothing
    write(_wp32, dict(_own, side="ravi", run_kind="test", reassigned_from="noema-cross-review", reassigned_to="fallback-lane", reassign_reason="review deadline 30m exceeded", reassigned_at="2026-12-19T10:36:00+00:00", reviewed_by_fallback="testb after 31m deadline", run_by_other_side="ravi-Production after 31m claim deadline"), "body"); ok += 1  # bypass marks land
    write(_wp32, dict(_own, side="ravi", run_kind="test", reassigned_from="", reassigned_to=None, reassigned_at=""), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1136b C121/C110: graduated pair mark readable at write()
    _wp33 = os.path.join(_tf.mkdtemp(), "GRADMARK.md")
    _ga = "2026-12-16T18:57:33+00:00"
    for _bad in ({"graduated_version": 12}, {"graduated_at": _ga},
                 {"graduated_version": "12", "graduated_at": _ga},
                 {"graduated_version": 0, "graduated_at": _ga},
                 {"graduated_version": True, "graduated_at": _ga},
                 {"graduated_version": 12.0, "graduated_at": _ga},
                 {"graduated_version": 99, "graduated_at": _ga},
                 {"graduated_version": 12, "graduated_at": "yesterday"},
                 {"graduated_version": 12, "graduated_at": 123},
                 {"graduated_version": 12, "graduated_at": "2026-12-16"}):
        ok += expect_fail(write, _wp33, dict(_own, side="ravi", run_kind="test", version=14, **_bad), "body")  # garbage graduated pair refused
    assert not os.path.exists(_wp33); ok += 1  # refusals wrote nothing
    write(_wp33, dict(_own, side="ravi", run_kind="test", version=14, graduated_version=12, graduated_at=_ga), "body"); ok += 1  # graduated pair lands
    write(_wp33, dict(_own, side="ravi", run_kind="test", graduated_version=None, graduated_at=None), "body"); ok += 1  # absent/None pair lands
    # GAPS-1236 C059/C110: pause/note count marks readable at write()
    _wp34 = os.path.join(_tf.mkdtemp(), "PAUSEMARK.md")
    for _bad in ({"paused_minutes": "5"}, {"paused_minutes": -1},
                 {"paused_minutes": True}, {"paused_minutes": []},
                 {"paused_minutes": float("nan")},
                 {"applied_notes": "3"}, {"applied_notes": -1},
                 {"applied_notes": True}, {"applied_notes": 1.5}):
        ok += expect_fail(write, _wp34, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage pause/count mark refused
    assert not os.path.exists(_wp34); ok += 1  # refusals wrote nothing
    write(_wp34, dict(_own, side="ravi", run_kind="test", paused_minutes=5.2, applied_notes=0), "body"); ok += 1  # pause/count marks land
    write(_wp34, dict(_own, side="ravi", run_kind="test", paused_minutes=None, applied_notes=""), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1336 C112/C191/C110: redo/attempt trail marks readable at write()
    _wp35 = os.path.join(_tf.mkdtemp(), "TRAILMARK.md")
    for _bad in ({"attempt_history": "w9 failed"},
                 {"attempt_history": [123]},
                 {"attempt_history": [{"id": 123}]},
                 {"attempt_history": [{"cause": "x"}]},
                 {"attempt_history": [{"id": "A-1", "by": "w1", "at": "soon", "verdict": "no", "cause": "x"}]},
                 {"changes": "fixed it"}, {"changes": [123]},
                 {"changes": [""]},
                 {"redo_of": 123}, {"redo_of": {}},
                 {"parent_instance": []}, {"parent_instance": 123},
                 {"redo_of": "OWNMARK"}, {"parent_instance": "OWNMARK"},
                 {"reviewer_cause": {}}):
        ok += expect_fail(write, _wp35, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage trail mark refused
    assert not os.path.exists(_wp35); ok += 1  # refusals wrote nothing
    write(_wp35, dict(_own, side="ravi", run_kind="test", attempt_history=[{"id": "OWNMARK-0", "by": "", "at": "2026-12-19T13:36:00+00:00", "verdict": "no", "cause": "bad input"}, "w9 failed once"], changes=["split the input"], redo_of="OWNMARK-0", parent_instance="", reviewer_cause="bad input"), "body"); ok += 1  # trail marks land
    write(_wp35, dict(_own, side="ravi", run_kind="test", attempt_history=None, changes="", redo_of=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1436 C098/C110: type-contract marks readable at write()
    _wp36 = os.path.join(_tf.mkdtemp(), "TYPEMARK.md")
    for _bad in ({"title": 123}, {"title": "  "}, {"group": []},
                 {"group": "banana"}, {"subgroup": {}},
                 {"status": "banana"}, {"status": 123},
                 {"owner": "nobody"}, {"owner": 123},
                 {"film_or_system": "banana"}, {"film_or_system": []}):
        ok += expect_fail(write, _wp36, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage type mark refused
    assert not os.path.exists(_wp36); ok += 1  # refusals wrote nothing
    write(_wp36, dict(_own, side="ravi", run_kind="test", title="One panel", group="pdf", subgroup="production", status="draft-for-review", owner="lane", film_or_system="film"), "body"); ok += 1  # type marks land
    write(_wp36, dict(_own, side="ravi", run_kind="test", title=None, group="", owner=None, film_or_system=""), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1536 C124/C110: routing-contract marks readable at write()
    _wp37 = os.path.join(_tf.mkdtemp(), "ROUTEMARK.md")
    for _bad in ({"ready_when": 123}, {"ready_when": "  "},
                 {"pick_when": {}}, {"do_not_pick_when": []},
                 {"output": 123}, {"review_method": {}},
                 {"reviewer": 123}, {"info_flow": "banana"},
                 {"info_flow": []}, {"compartment": "banana"},
                 {"compartment": 123}, {"written_by": "nobody"},
                 {"written_by": 123}):
        ok += expect_fail(write, _wp37, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage routing mark refused
    assert not os.path.exists(_wp37); ok += 1  # refusals wrote nothing
    write(_wp37, dict(_own, side="ravi", run_kind="test", ready_when="depends DONE", pick_when="CLAIMABLE", do_not_pick_when="maker own work", output="panel image", review_method="sample 5", reviewer="non-maker", info_flow="transcript->PDF", compartment="segment", written_by="Ravi"), "body"); ok += 1  # routing marks land
    write(_wp37, dict(_own, side="ravi", run_kind="test", ready_when=None, info_flow="", compartment=None, written_by=""), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1636 C122/C266/C110: allocation-contract marks readable at write()
    _wp38 = os.path.join(_tf.mkdtemp(), "ALLOCMARK.md")
    for _bad in ({"lead_inbox": "plans/hq/inbox_ravi"}, {"lead_inbox": "banana"},
                 {"lead_inbox": 123}, {"ab_role": "banana"},
                 {"ab_role": []}, {"ab_existing": "banana"},
                 {"ab_existing": 123}, {"role": "banana"},
                 {"role": {}}, {"writer": "nobody"},
                 {"writer": 123}, {"reviewer_writer": "nobody"},
                 {"reviewer_writer": []}, {"minted_by": "nobody"},
                 {"minted_by": 123}, {"minted_by": "ravi-mint0242-x y"}):
        ok += expect_fail(write, _wp38, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage allocation mark refused
    assert not os.path.exists(_wp38); ok += 1  # refusals wrote nothing
    write(_wp38, dict(_own, side="ravi", run_kind="test", lead_inbox="inbox_ravi", ab_role="variant-scoped", ab_existing="record", role="builder", writer="Ravi", reviewer_writer="Noema", minted_by="ravi-mint0242"), "body"); ok += 1  # allocation marks land
    write(_wp38, dict(_own, side="ravi", run_kind="test", lead_inbox="ravi", ab_role=None, role="", writer=None, minted_by=""), "body"); ok += 1  # legacy/absent/None/empty lands
    # GAPS-1736 C143/C120/C002/C110: schema/input-pin marks readable at write()
    _wp39 = os.path.join(_tf.mkdtemp(), "SCHEMAMARK.md")
    for _bad in ({"version": "banana"}, {"version": 0}, {"version": True},
                 {"version": 1.5}, {"git_schema": "banana"}, {"git_schema": []},
                 {"git_schema": 123}, {"input_sha": "banana"}, {"input_sha": 123},
                 {"input_sha": "abc123"}, {"transcript": 123}, {"transcript": []},
                 {"hadi_exception": 123}, {"hadi_exception": {}},
                 {"input_space": 123}, {"input_space": []},
                 {"reviewed_by": 123}, {"reviewed_by": {}}):
        ok += expect_fail(write, _wp39, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage schema/input mark refused
    assert not os.path.exists(_wp39); ok += 1  # refusals wrote nothing
    write(_wp39, dict(_own, side="ravi", run_kind="test", version=12, git_schema={}, input_sha="a"*40, transcript="plans/context/units/unit-06/TRANSCRIPT_LOCKED.md", hadi_exception="Hadi 2026-12-17 mint-all", input_space="unit-06 whole-unit PDF", reviewed_by=""), "body"); ok += 1  # schema/input marks land
    write(_wp39, dict(_own, side="ravi", run_kind="test", version=None, git_schema=None, input_sha="", transcript=None, hadi_exception="", input_space=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1836 C163/C120/C110: sha-pin marks readable at write()
    _wp40 = os.path.join(_tf.mkdtemp(), "SHAMARK.md")
    for _bad in ({"transcript_sha": "banana"}, {"transcript_sha": 123},
                 {"transcript_sha": "abc123"}, {"standards_sha": []},
                 {"pdf_sha256": "xyz"}, {"pdf_sha256": "a"*40},
                 {"segments_sha": {}}, {"registry_sha": "not-hex!"},
                 {"skill_sha": "banana"}, {"style_sha": "banana"},
                 {"source_sha": 123}, {"video_json_sha": "g"*40},
                 {"composition_ref_sha": "a"*17}):
        ok += expect_fail(write, _wp40, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage sha pin refused
    assert not os.path.exists(_wp40); ok += 1  # refusals wrote nothing
    write(_wp40, dict(_own, side="ravi", run_kind="test", transcript_sha="a"*40, standards_sha="b"*64, pdf_sha256="c"*64, registry_sha="d"*16, skill_sha="e"*64), "body"); ok += 1  # sha pins land
    write(_wp40, dict(_own, side="ravi", run_kind="test", transcript_sha=None, pdf_sha256="", skill_sha=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-1936 C314/C110: dimension/count marks readable at write()
    _wp41 = os.path.join(_tf.mkdtemp(), "DIMMARK.md")
    for _bad in ({"width": "1920"}, {"width": 0}, {"width": []},
                 {"height": -1080}, {"height": True}, {"std_min": "12"},
                 {"std_min": 0}, {"expected_pages": "4"},
                 {"expected_pages": 1.5}, {"expected_pages": -1},
                 {"segment_index": "2"}, {"segment_index": 0}):
        ok += expect_fail(write, _wp41, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage dimension refused
    assert not os.path.exists(_wp41); ok += 1  # refusals wrote nothing
    write(_wp41, dict(_own, side="ravi", run_kind="test", width=1920, height=1080, std_min=12, expected_pages=4, segment_index=2), "body"); ok += 1  # dimension marks land
    write(_wp41, dict(_own, side="ravi", run_kind="test", width=None, expected_pages="", segment_index=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-2036 C064/C110: file-path marks readable at write()
    _wp42 = os.path.join(_tf.mkdtemp(), "PATHMARK.md")
    for _bad in ({"draft_file": 123}, {"draft_file": []}, {"unit_dir": {}},
                 {"standards_file": True}, {"pdf_file": 1.5},
                 {"context_pack": 42}, {"image_file": ["a.png"]},
                 {"segments_file": 0}, {"checklist_file": {}},
                 {"panel_map_file": 7}, {"unit_pdf": False},
                 {"image_files": 123}, {"image_files": [123]},
                 {"provenance_files": {}}, {"pages_files": "pages.json"}):
        ok += expect_fail(write, _wp42, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage path refused
    assert not os.path.exists(_wp42); ok += 1  # refusals wrote nothing
    write(_wp42, dict(_own, side="ravi", run_kind="test", draft_file="plans/x/draft.json", unit_dir="plans/context/units/unit-09", image_files='["a.png"]', pages_files=[], provenance_files=["a.provenance.json"]), "body"); ok += 1  # path marks land
    write(_wp42, dict(_own, side="ravi", run_kind="test", draft_file=None, unit_dir="", image_files=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-2136 C314/C110: threshold/count marks readable at write()
    _wp43 = os.path.join(_tf.mkdtemp(), "THRESHMARK.md")
    for _bad in ({"min_caption_px": "9"}, {"min_caption_px": 0},
                 {"comp_min": "0.5"}, {"comp_min": 2}, {"halo_max": -1},
                 {"seam_max": True}, {"inset_max": []},
                 {"panels_per_page": "4"}, {"max_balloons": 0},
                 {"max_panels": 1.5}, {"panel_count": "10"},
                 {"pdf_pages": -3}, {"image_min_w": "1920"},
                 {"image_min_px": "1920x1080"}, {"image_min_px": [1920]},
                 {"allowed_pages": 123}, {"allowed_pages": "some"},
                 {"panel_lettering_max_rows": -1}, {"unit_num": "x"}):
        ok += expect_fail(write, _wp43, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage threshold refused
    assert not os.path.exists(_wp43); ok += 1  # refusals wrote nothing
    write(_wp43, dict(_own, side="ravi", run_kind="test", min_caption_px=9, comp_min=0.5, halo_max=0.15, seam_max=0.45, inset_max=0.75, panels_per_page=4, max_balloons="2", max_panels=3, panel_count=10, pdf_pages=16, image_min_w=1920, image_min_h=1080, image_min_std=12, image_min_px=[1920, 1080], allowed_pages="all", panel_lettering_max_rows=0, unit_num="9"), "body"); ok += 1  # threshold marks land (incl legacy digit-string)
    write(_wp43, dict(_own, side="ravi", run_kind="test", min_caption_px=None, comp_min="", allowed_pages=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-2236b C314/C110: id-list/reference marks readable at write()
    _wp44 = os.path.join(_tf.mkdtemp(), "IDLISTMARK.md")
    for _bad in ({"rule_ids": "V5"}, {"rule_ids": [123]},
                 {"fix_type_ids": {}}, {"banned_fonts": [None]},
                 {"silent_panel_ids": "S1:P1"}, {"segment_ids": [1]},
                 {"prompt_strike": "x"}, {"reassign_check_evidence": [{}]},
                 {"standards_ids": ["T1"]}, {"drafted_by": 123},
                 {"medium": []}, {"neighbours": {}},
                 {"legibility_instance": 5}, {"stamp_instance": True},
                 {"prev_segment": 9}, {"style_category": []},
                 {"style_category": {"unit-01": 5}},
                 {"conditional_targets": "x"},
                 {"conditional_targets": [{"path": 5}]},
                 {"reverted_reviews": "yes"},
                 {"reverted_reviews": [{"by": 5}]}):
        ok += expect_fail(write, _wp44, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage id-list refused
    assert not os.path.exists(_wp44); ok += 1  # refusals wrote nothing
    write(_wp44, dict(_own, side="ravi", run_kind="test", rule_ids=["V5"], fix_type_ids=["PDF-PANEL-IMAGE"], banned_fonts=["Helvetica"], silent_panel_ids=["S1:P1"], segment_ids=["S1"], prompt_strike=[], reassign_check_evidence=["check x exit 0"], standards_ids="T1 V5", drafted_by="Noema v11", medium="pdf", neighbours="unit-09=x.pdf@abc", legibility_instance="PDF-LEGIBILITY-U1-ravi-R1", stamp_instance="PDF-FINAL100-U1-ravi-R1", prev_segment="none", style_category={"unit-01": "WORKSHOP"}, conditional_targets=[{"path": "plans/shared/approved_units/unit-10.pdf", "evidence_file": "plans/context/units/unit-10/STAMPS.md", "present_if_regex": "FINAL"}], reverted_reviews=[{"by": "Context-agent", "verdict": "yes", "evidence": "rerun exit 0", "at": "2026-12-19T00:00:00+00:00"}]), "body"); ok += 1  # id-list marks land
    write(_wp44, dict(_own, side="ravi", run_kind="test", rule_ids=None, standards_ids="", style_category=None), "body"); ok += 1  # absent/None/empty lands
    # GAPS-2336b C110/C114: remaining reference marks readable at write()
    _wp45 = os.path.join(_tf.mkdtemp(), "REFMARK.md")
    for _bad in ({"calibration": 123}, {"pack_file_name": []},
                 {"item_id": {}}, {"prev_arg": 5},
                 {"lesson": True}, {"hadi_ref": 123},
                 {"seal_review": []}, {"spec_file": 7},
                 {"pointer": 0}, {"superseded_for_production": {}},
                 {"reverted_history": "x"},
                 {"reverted_history": [123]}):
        ok += expect_fail(write, _wp45, dict(_own, side="ravi", run_kind="test", **_bad), "body")  # garbage reference refused
    assert not os.path.exists(_wp45); ok += 1  # refusals wrote nothing
    write(_wp45, dict(_own, side="ravi", run_kind="test", calibration="C173", pack_file_name="unit-10.pdf", item_id="U10-item-1", prev_arg="--prev-stamps plans/x/STAMPS.md", lesson="none \u2014 clean pass", hadi_ref="HADI-U1U2-95-ABTEST-20261219-2111", seal_review="pending", spec_file="plans/job_instances/X.files/ab_spec.json", pointer="/unit/beats/0", superseded_for_production="canonical plan is X", reverted_history=["2026-12-16T23:49:55+00:00 CLAIMED->KILLED"]), "body"); ok += 1  # reference marks land
    write(_wp45, dict(_own, side="ravi", run_kind="test", calibration=None, lesson="", reverted_history=[]), "body"); ok += 1  # absent/None/empty lands
    # GAPS-0036 C278/C407/C110: independence/adjudication marks at write()
    _wp46 = os.path.join(_tf.mkdtemp(), "ADJMARK.md")
    _sr46 = {"by": "Context-agent", "verdict": "yes", "evidence": "rerun exit 0", "at": "2026-12-20T00:00:00+00:00"}
    _adj46 = {"prior_review": dict(_sr46, verdict="no"), "prior_reviewed_at": "2026-12-20T00:00:00+00:00", "check_lines": ["check x exit 1"], "landed_citations": ["TLDR-Q1"], "by": "ravi-adjudication", "verdict": "yes", "evidence": "rerun contradicts stamp", "at": "2026-12-20T00:01:00+00:00"}
    for _bad in ({"side_review": dict(_sr46, independent="false")},
                 {"side_review": dict(_sr46, independent=0)},
                 {"side_review": dict(_sr46, independent="yes")},
                 {"side_review": dict(_sr46, maker_lane=123)},
                 {"side_review": dict(_sr46, maker_lane=[])},
                 {"adjudication": "yes"}, {"adjudication": {"by": 123}},
                 {"adjudication": dict(_adj46, verdict="maybe")},
                 {"adjudication": dict(_adj46, at="soon")},
                 {"adjudication": dict(_adj46, check_lines="check x")},
                 {"adjudication": dict(_adj46, landed_citations=[123])},
                 {"adjudication": dict(_adj46, prior_review="Context-agent")},
                 {"adjudication": dict(_adj46, prior_ineligible=5)},
                 {"adjudication": dict(_adj46, evidence={})}):
        ok += expect_fail(write, _wp46, dict(_own, side="ravi", run_kind="test", kind="atomic", children=[], **_bad), "body")  # garbage independence/adjudication refused
    assert not os.path.exists(_wp46); ok += 1  # refusals wrote nothing
    write(_wp46, dict(_own, side="ravi", run_kind="test", kind="atomic", children=[], side_review=dict(_sr46, independent=False, maker_lane="production"), adjudication=_adj46), "body"); ok += 1  # independence/adjudication marks land
    write(_wp46, dict(_own, side="ravi", run_kind="test", kind="atomic", children=[], side_review=dict(_sr46, independent=True, maker_lane=""), adjudication=None), "body"); ok += 1  # absent/None/empty lands
    # C208 mint bind plants: reviewer-role round naming chain_makers in
    # do_not_pick_when refuses empty/absent at mint, passes with makers;
    # reviewer type declaring it in instance_fill (LEGIBILITY shape)
    # refuses empty unless approved-anchor; reviewer type with no chain
    # contract (RESPOND shape) mints without the mark.
    write(os.path.join(TYPES, "json", "T-CHAINREV.md"), {"type_id": "T-CHAINREV", "version": 1, "kind": "atomic", "children": [],
          "default_lane": "reviewer", "side_chats": ["reviewer"], "estimated_minutes": 8,
          "do_not_pick_when": "the worker is in chain_makers",
          "instance_fill": ["objective", "source", "target_files", "chain_makers"]}, "# body\n")
    _cr = {"objective": "x", "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"],
           "run_kind": "test", "side": "ravi"}
    ok += expect_fail(mint, "T-CHAINREV", dict(_cr, instance_id="CHAINEMPTY", chain_makers=[]))  # C208 empty refuses at birth
    ok += expect_fail(mint, "T-CHAINREV", dict(_cr, instance_id="CHAINABSENT"))  # C208 absent refuses
    ok += expect_fail(mint, "T-CHAINREV", dict(_cr, instance_id="CHAINGARBAGE", chain_makers="Context-0001"))  # C208 garbage refuses
    assert mint("T-CHAINREV", dict(_cr, instance_id="CHAINOK", chain_makers=["Context-0001"])) == "CHAINOK"; ok += 1  # C208 makers named mints
    write(os.path.join(TYPES, "json", "T-CHAINLEG.md"), {"type_id": "T-CHAINLEG", "version": 1, "kind": "atomic", "children": [],
          "default_lane": "reviewer", "side_chats": ["builder", "reviewer"], "estimated_minutes": 8,
          "do_not_pick_when": "maker would review own work",
          "instance_fill": ["objective", "source", "target_files", "maker_run", "chain_makers"]}, "# body\n")
    ok += expect_fail(mint, "T-CHAINLEG", dict(_cr, instance_id="LEGEMPTY", maker_run="TestB-0001", chain_makers=[]))  # C208 declared-fill reviewer empty refuses
    assert mint("T-CHAINLEG", dict(_cr, instance_id="LEGANCHOR", maker_run="approved-anchor", chain_makers=[])) == "LEGANCHOR"; ok += 1  # C208 anchor calibration: no producer by design
    ok += expect_fail(mint, "T-CHAINREV", dict(_cr, instance_id="ANCHORDONOT", maker_run="approved-anchor", chain_makers=[]))  # n-3155/n-3161 anchor never overrides do_not chain contract
    assert chain_makers_required({"maker_run": "approved-anchor", "do_not_pick_when": "worker in chain_makers"}) is True; ok += 1
    assert chain_makers_required({"maker_run": "approved-anchor", "do_not_pick_when": "maker own work", "default_lane": "reviewer", "instance_fill": ["maker_run", "chain_makers"]}) is False; ok += 1  # LEG anchor shape still exempt
    write(os.path.join(TYPES, "json", "T-REVPLAIN.md"), {"type_id": "T-REVPLAIN", "version": 1, "kind": "atomic", "children": [],
          "default_lane": "reviewer", "side_chats": ["reviewer"], "estimated_minutes": 8}, "# body\n")
    assert mint("T-REVPLAIN", dict(_cr, instance_id="REVPLAINOK")) == "REVPLAINOK"; ok += 1  # C208 no chain contract: no mark owed
    # BACKLOG-W2: ESCALATED exits — rehold to HELD (exact held_on note, strikes reset)
    # and kill to INVALIDATED with reason; reasonless both refused, nothing mutated.
    _er = {"type_id": "T-FIXTURE", "instance_id": "ESCREHOLD", "lifecycle": "ESCALATED", "kind": "atomic", "children": [], "history": [], "held_on": "PDF-STAMP80-U6-ravi-R10 DONE (Hadi U6 stamp, story order)", "chain_strikes": 2}
    ok += expect_fail(move, _er, "HELD")                                                 # reasonless rehold refused
    ok += expect_fail(move, _er, "INVALIDATED")                                          # reasonless kill refused
    assert _er["lifecycle"] == "ESCALATED" and _er["chain_strikes"] == 2 and _er["history"] == []; ok += 1
    move(_er, "HELD", _er["held_on"]); assert _er["lifecycle"] == "HELD" and _er["chain_strikes"] == 0 and "ESCALATED->HELD" in _er["history"][-1]; ok += 1  # rehold succeeds, strikes reset
    # TLDR-1346b: HELD->HELD rehold renames stale held_on; reasonless refused.
    ok += expect_fail(move, _er, "HELD")
    move(_er, "HELD", "fresh>=80 sha then Hadi stamp (story order)"); assert _er["lifecycle"] == "HELD" and _er["held_on"].startswith("fresh>=80") and "HELD->HELD" in _er["history"][-1]; ok += 1
    _ek = {"type_id": "T-FIXTURE", "instance_id": "ESCKILL", "lifecycle": "ESCALATED", "kind": "atomic", "children": [], "history": [], "held_on": "x"}
    move(_ek, "INVALIDATED", "flawed mint: no minted_by, lead-only lane; deleted batch, remint clean", via_invalidate=True)
    assert _ek["lifecycle"] == "INVALIDATED" and "flawed mint" in _ek["history"][-1]; ok += 1  # kill with reason succeeds
    # GAPS-1036 C110/C112: verdicts only through review(), never plain state
    for _new in ("DONE", "REJECTED"):
        _vr = {"type_id": "T-FIXTURE", "instance_id": "VERDICTMARK", "lifecycle": "IN_REVIEW", "kind": "atomic", "children": [], "history": []}
        ok += expect_fail(move, _vr, _new)                                               # reasonless verdict refused
        ok += expect_fail(move, _vr, _new, "looks fine")                                 # noted plain verdict still refused: no stamp/redo
        assert _vr["lifecycle"] == "IN_REVIEW" and _vr["history"] == [] and "review" not in _vr; ok += 1  # refusal mutates nothing
        move(_vr, _new, "evidence", via_review=True); assert _vr["lifecycle"] == _new; ok += 1  # review() path succeeds
    # GAPS-1136 C116/C114: claim/seal only through claim()/seal(), never plain state
    for _new, _old, _kw in (("CLAIMED", "CLAIMABLE", {"via_claim": True}), ("SUBMITTED", "RUNNING", {"via_seal": True})):
        _cr = {"type_id": "T-FIXTURE", "instance_id": "CLAIMSEALMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _cr, _new)                                               # reasonless plain hand-off refused
        ok += expect_fail(move, _cr, _new, "by w1 / output x")                           # noted plain hand-off still refused: no stamps/gates
        assert _cr["lifecycle"] == _old and _cr["history"] == []; ok += 1               # refusal mutates nothing
        move(_cr, _new, "engine", **_kw); assert _cr["lifecycle"] == _new; ok += 1       # engine path succeeds
    # watchdog1218 via_readiness: plain CLAIMABLE release refused, engine ok
    for _old in ("PENDING", "HELD"):
        _rr = {"type_id": "T-FIXTURE", "instance_id": "READYMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _rr, "CLAIMABLE")                                       # plain release refused
        ok += expect_fail(move, _rr, "CLAIMABLE", "inputs ready")                       # noted plain still refused: no evaluation ran
        assert _rr["lifecycle"] == _old and _rr["history"] == []; ok += 1               # refusal mutates nothing
        move(_rr, "CLAIMABLE", "inputs ready", via_readiness=True); assert _rr["lifecycle"] == "CLAIMABLE"; ok += 1
    # GAPS-1436: IN_REVIEW only via side_review/review; CLAIMABLE only via readiness/reactivate (all olds)
    for _old in ("SUBMITTED", "SEALED"):
        _ir = {"type_id": "T-FIXTURE", "instance_id": "INREVIEWMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _ir, "IN_REVIEW")
        ok += expect_fail(move, _ir, "IN_REVIEW", "side-review yes by Context-agent")
        assert _ir["lifecycle"] == _old and _ir["history"] == []; ok += 1
        move(_ir, "IN_REVIEW", "side-review yes", via_in_review=True); assert _ir["lifecycle"] == "IN_REVIEW"; ok += 1
    for _old in ("KILLED", "ESCALATED", "FAILED"):
        _rc = {"type_id": "T-FIXTURE", "instance_id": "REACTMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _rc, "CLAIMABLE")
        ok += expect_fail(move, _rc, "CLAIMABLE", "attempt 2: changed input")
        assert _rc["lifecycle"] == _old and _rc["history"] == []; ok += 1
        move(_rc, "CLAIMABLE", "attempt 2: changed", via_reactivate=True); assert _rc["lifecycle"] == "CLAIMABLE"; ok += 1
    # GAPS-1536: SEALED/LANDED/CONDENSED only via terminal engine, never plain
    for _old, _new in (("SUBMITTED", "SEALED"), ("DONE", "LANDED"), ("DONE", "CONDENSED"),
                       ("REJECTED", "CONDENSED"), ("INVALIDATED", "CONDENSED"), ("LANDED", "CONDENSED")):
        _tm = {"type_id": "T-FIXTURE", "instance_id": "TERMINALMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _tm, _new)
        ok += expect_fail(move, _tm, _new, "landed abc1234 / condensed")
        assert _tm["lifecycle"] == _old and _tm["history"] == []; ok += 1
        move(_tm, _new, "engine evidence", via_terminal=True); assert _tm["lifecycle"] == _new; ok += 1
    # GAPS-1636: PENDING/RUNNING only via mint/release/redo/seal, never plain
    for _old, _new, _kw in (("PLANNED", "PENDING", {"via_pending": True}),
                            ("HELD", "PENDING", {"via_pending": True}),
                            ("FROZEN", "PENDING", {"via_pending": True}),
                            ("CLAIMED", "RUNNING", {"via_running": True}),
                            ("BLOCKED", "RUNNING", {"via_running": True}),
                            ("SUBMITTED", "RUNNING", {"via_running": True})):
        _pm = {"type_id": "T-FIXTURE", "instance_id": "PENDRUNMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _pm, _new)
        ok += expect_fail(move, _pm, _new, "plain state note")
        assert _pm["lifecycle"] == _old and _pm["history"] == []; ok += 1
        move(_pm, _new, "engine hand-off", **_kw); assert _pm["lifecycle"] == _new; ok += 1
    # GAPS-1736: KILLED only via kill_scan; FAILED only via future failure engine
    for _old, _new, _kw in (("CLAIMED", "KILLED", {"via_kill": True}),
                            ("RUNNING", "FAILED", {"via_failed": True}),
                            ("SUBMITTED", "FAILED", {"via_failed": True})):
        _km = {"type_id": "T-FIXTURE", "instance_id": "KILLFAILMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _km, _new)
        ok += expect_fail(move, _km, _new, "stalled / crashed, plain note")
        assert _km["lifecycle"] == _old and _km["history"] == []; ok += 1
        move(_km, _new, "engine hand-off", **_kw); assert _km["lifecycle"] == _new; ok += 1
    # GAPS-1836: INVALIDATED only via invalidate() cascade, never plain
    for _old in ("PENDING", "CLAIMABLE", "DONE", "ESCALATED"):
        _im = {"type_id": "T-FIXTURE", "instance_id": "INVALMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _im, "INVALIDATED")
        ok += expect_fail(move, _im, "INVALIDATED", "flawed batch, remint clean")
        assert _im["lifecycle"] == _old and _im["history"] == []; ok += 1
        move(_im, "INVALIDATED", "flawed batch, remint clean", via_invalidate=True); assert _im["lifecycle"] == "INVALIDATED"; ok += 1
    # GAPS-1936: CANCELLED only via cancel() cascade, never plain state
    for _old in ("PLANNED", "PENDING", "HELD", "CLAIMABLE", "CLAIMED", "RUNNING", "ESCALATED"):
        _cm = {"type_id": "T-FIXTURE", "instance_id": "CANCELMARK", "lifecycle": _old, "history": []}
        ok += expect_fail(move, _cm, "CANCELLED")
        ok += expect_fail(move, _cm, "CANCELLED", "story order: superseded")
        assert _cm["lifecycle"] == _old and _cm["history"] == []; ok += 1
        move(_cm, "CANCELLED", "story order: superseded", via_cancel=True); assert _cm["lifecycle"] == "CANCELLED"; ok += 1
    # GAPS-2036 C110/C179: ESCALATED only via readiness/reactivate; FROZEN reserved
    for _old, _new, _kw in (("HELD", "ESCALATED", {"via_escalate": True}),
                            ("KILLED", "ESCALATED", {"via_escalate": True}),
                            ("FAILED", "ESCALATED", {"via_escalate": True}),
                            ("PENDING", "FROZEN", {"via_frozen": True}),
                            ("CLAIMABLE", "FROZEN", {"via_frozen": True})):
        _em = {"type_id": "T-FIXTURE", "instance_id": "ESCFROZMARK", "lifecycle": _old, "history": [], "held_on": "stale"}
        ok += expect_fail(move, _em, _new)
        ok += expect_fail(move, _em, _new, "plain note: escalate/freeze it")
        assert _em["lifecycle"] == _old and _em["history"] == [] and _em["held_on"] == "stale"; ok += 1
        move(_em, _new, "engine hand-off", **_kw); assert _em["lifecycle"] == _new; ok += 1
    _hr = {"type_id": "T-FIXTURE", "instance_id": "HELDREACT", "lifecycle": "HELD", "kind": "atomic", "children": [], "history": []}
    move(_hr, "CLAIMABLE", "attempt 2: changed", via_reactivate=True); assert _hr["lifecycle"] == "CLAIMABLE"; ok += 1  # HELD reactivate not blocked by readiness gate
    ok += expect_fail(reactivate, "C", "")                                                   # no unchanged re-run
    reactivate("C", "split into two beats"); claim("C", "w8"); kill_scan(iso(now() + dt.timedelta(minutes=21)))  # A-697: w1 killed-claimer refused, different worker w8
    ok += expect_fail(reactivate, "C", "estimate raised")                                     # killed twice -> escalated
    assert read(inst_path("C"))[0]["lifecycle"] == "ESCALATED"; ok += 1
    # watchdog1153 seal-race: note+deliverables in tree spares past-kill CLAIMED;
    # note alone and outputs alone still kill.
    for _iid, _note, _out in (("SEALED1", True, True), ("NOTEONLY", True, False), ("OUTONLY", False, True)):
        mint("T-FILL", {"instance_id": _iid, "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": [f"plans/job_instances/{_iid}/out.txt", f"plans/hq/inbox_noema/{_iid}-submit.md"],
                        "deliverables": [{"kind": "file", "path": f"plans/job_instances/{_iid}/out.txt", "check": "true"},
                                         {"kind": "hq_note", "path": f"plans/hq/inbox_noema/{_iid}-submit.md", "check": "true"}],
                        "scope": {"unit": _iid}})
        readiness("/"); claim(_iid, "w1")
        if _note:
            _nd = os.path.join(os.path.dirname(INST), "hq", "inbox_noema"); os.makedirs(_nd, exist_ok=True)
            open(os.path.join(_nd, _iid + "-submit.md"), "w").write("sealed\n")
        if _out:
            os.makedirs(f"plans/job_instances/{_iid}", exist_ok=True)
            open(f"plans/job_instances/{_iid}/out.txt", "w").write("done\n")
    # watchdog1158 stale-evidence plant: prior attempt's note+output, both
    # older than this claim, must not spare a stalled re-claim.
    mint("T-FILL", {"instance_id": "STALE1", "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["plans/job_instances/STALE1/out.txt", "plans/hq/inbox_noema/STALE1-submit.md"],
                    "deliverables": [{"kind": "file", "path": "plans/job_instances/STALE1/out.txt", "check": "true"},
                                     {"kind": "hq_note", "path": "plans/hq/inbox_noema/STALE1-submit.md", "check": "true"}],
                    "scope": {"unit": "STALE1"}})
    readiness("/"); claim("STALE1", "w1")
    _nd = os.path.join(os.path.dirname(INST), "hq", "inbox_noema"); os.makedirs(_nd, exist_ok=True)
    open(os.path.join(_nd, "STALE1-submit.md"), "w").write("sealed attempt 1\n")
    os.makedirs("plans/job_instances/STALE1", exist_ok=True)
    open("plans/job_instances/STALE1/out.txt", "w").write("done attempt 1\n")
    _old = (now() - dt.timedelta(hours=2)).timestamp()
    os.utime(os.path.join(_nd, "STALE1-submit.md"), (_old, _old))
    # MINTGATE: contract-path submit (<iid>.files/submit.md) is seal evidence too
    mint("T-FILL", {"instance_id": "SEALED2", "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["plans/job_instances/SEALED2/out.txt", "plans/job_instances/SEALED2.files/submit.md"],
                    "deliverables": [{"kind": "file", "path": "plans/job_instances/SEALED2/out.txt", "check": "true"},
                                     {"kind": "hq_note", "path": "plans/job_instances/SEALED2.files/submit.md", "check": "true"}],
                    "scope": {"unit": "SEALED2"}})
    readiness("/"); claim("SEALED2", "w1")
    os.makedirs("plans/job_instances/SEALED2", exist_ok=True); open("plans/job_instances/SEALED2/out.txt", "w").write("done\n")
    os.makedirs(os.path.join(INST, "SEALED2.files"), exist_ok=True); open(os.path.join(INST, "SEALED2.files", "submit.md"), "w").write("sealed\n")
    _killed = kill_scan(iso(now() + dt.timedelta(minutes=21)))
    assert "SEALED2" not in _killed and read(inst_path("SEALED2"))[0]["lifecycle"] == "SUBMITTED" and read(inst_path("SEALED2"))[0].get("seal_output") == "plans/job_instances/SEALED2/out.txt"; ok += 1  # MINTGATE contract submit = seal evidence, never the seal_output
    assert "SEALED1" not in _killed and read(inst_path("SEALED1"))[0]["lifecycle"] == "SUBMITTED"; ok += 1  # seal evidence flips, never deadlocks CLAIMED
    assert read(inst_path("SEALED1"))[0].get("done_at") and read(inst_path("SEALED1"))[0].get("seal_output"); ok += 1  # flip stamps seal fields
    assert sorted(_killed) == ["NOTEONLY", "OUTONLY", "STALE1"]; ok += 1  # half/stale evidence still kills
    # watchdog1913 (r-1294): sided instance past kill_at is undecided for a
    # no-side and a wrong-side scanner, killed only by its owner side.
    mint("T-FILL", {"instance_id": "SIDED1", "objective": "s", "side": "ravi",
                    "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["sided.txt"], "target_paths": ["/x"], "scope": {"unit": "sided1"}})
    readiness("/"); claim("SIDED1", "w1")
    _later = iso(now() + dt.timedelta(minutes=21))
    assert "SIDED1" not in kill_scan(_later) and read(inst_path("SIDED1"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # no-side scanner: undecided
    assert "SIDED1" not in kill_scan(_later, "noema") and read(inst_path("SIDED1"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # wrong side: undecided
    assert kill_scan(_later, "ravi") == ["SIDED1"] and read(inst_path("SIDED1"))[0]["lifecycle"] == "KILLED"; ok += 1  # owner side kills
    # r-1050: seal refuses absent deliverable, seals when present
    mint("T-FILL", {"instance_id": "SEALGATE", "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["plans/job_instances/SEALGATE/out.txt"],
                    "deliverables": [{"kind": "file", "path": "plans/job_instances/SEALGATE/out.txt", "check": "true"}],
                    "scope": {"unit": "sealgate"}})
    readiness("/"); os.environ["SZ_HEAD_SHA"] = "b" * 40; claim("SEALGATE", "w1")
    assert read(inst_path("SEALGATE"))[0].get("claimed_head") == "b" * 40; ok += 1  # queueR274 claim stamps claimed_head
    del os.environ["SZ_HEAD_SHA"]
    ok += expect_fail(seal, "SEALGATE", "plans/job_instances/SEALGATE/out.txt")  # absent deliverable refused
    assert read(inst_path("SEALGATE"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # refused seal leaves CLAIMED
    os.makedirs("plans/job_instances/SEALGATE", exist_ok=True)
    open("plans/job_instances/SEALGATE/out.txt", "w").close()
    ok += expect_fail(seal, "SEALGATE", "plans/job_instances/SEALGATE/out.txt")  # empty deliverable refused
    open("plans/job_instances/SEALGATE/out.txt", "w").write("done\n")
    # TLDR-1751e: --output abspath'd from two different cwds lands as the same jobs-root-relative stamp
    _R = os.path.realpath(os.getcwd()); _here = os.getcwd()
    os.chdir(_R); _a1 = os.path.abspath("plans/job_instances/SEALGATE/out.txt")
    os.chdir(os.path.join(_R, "plans")); _a2 = os.path.abspath("job_instances/SEALGATE/out.txt")
    os.chdir(_here)
    assert _a1 == _a2 and jobs_rel(_a1) == jobs_rel(_a2) == "plans/job_instances/SEALGATE/out.txt"; ok += 1  # two cwds, one stamp
    assert jobs_rel("plans/x.json") == "plans/x.json" and jobs_rel("/elsewhere/x.json") == "/elsewhere/x.json"; ok += 1  # relative/outside kept
    assert jobs_rel("plans/plans/job_instances/A/submit.md") == "plans/job_instances/A/submit.md"; ok += 1  # GAPS-0336 C114 doubled prefix collapsed
    assert jobs_rel("plans/plans/plans/x.md") == "plans/x.md" and jobs_rel("job_instances/A/x.md") == "job_instances/A/x.md"; ok += 1  # triple collapses, non-plans relative kept
    assert jobs_rel("/w/forward-1/repo/section-zero/jobs/plans/job_instances/A/a.json", "/w/forward-1/repo/section-zero/jobs") == "plans/job_instances/A/a.json"; ok += 1  # lane tree prefix stripped
    ok += expect_fail(seal, "SEALGATE", _a2, "noema-pipeline-next2145")  # A-556: other actor, fresh claim refused
    assert read(inst_path("SEALGATE"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # refused other-actor seal leaves claim intact
    seal("SEALGATE", _a2, by="w1")
    assert read(inst_path("SEALGATE"))[0]["lifecycle"] == "SUBMITTED"; ok += 1  # present deliverable seals (claimer)
    ok += expect_fail(seal, "SEALGATE", _a2, "w1")  # A-556: reseal past CLAIMED refused, named lifecycle
    assert read(inst_path("SEALGATE"))[0]["seal_output"] == "plans/job_instances/SEALGATE/out.txt"; ok += 1  # no cwd prefix stored
    # GAPS-0336 C193: false-killed sealed instance returns only via unkill+evidence+reason
    _fm, _b = read(inst_path("SEALGATE")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->KILLED fixture"); _fm["lifecycle"] = "KILLED"; write(inst_path("SEALGATE"), _fm, _b)
    _fm, _b = read(inst_path("SEALGATE")); ok += expect_fail(move, _fm, "SUBMITTED")  # plain KILLED->SUBMITTED refused
    ok += expect_fail(unkill, "SEALGATE", "oops")  # reason too short refused
    unkill("SEALGATE", "cross-side kill-scan raced the landed seal")
    _fm = read(inst_path("SEALGATE"))[0]
    assert _fm["lifecycle"] == "SUBMITTED" and _fm["kill_reverted"]["note"].startswith("cross-side") and "seal_output" in _fm["kill_reverted"]["evidence"]; ok += 1  # mark on instance
    ok += expect_fail(unkill, "SEALGATE", "again with a long reason")  # not KILLED refused
    mint("T-FILL", {"instance_id": "UNKILL1", "objective": "u", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["plans/job_instances/UNKILL1/out.txt"],
                    "deliverables": [{"kind": "note", "path": "plans/job_instances/UNKILL1/out.txt", "check": "true"}],
                    "scope": {"unit": "unkill"}})
    readiness("/"); claim("UNKILL1", "w1")
    _fm, _b = read(inst_path("UNKILL1")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->KILLED fixture"); _fm["lifecycle"] = "KILLED"; write(inst_path("UNKILL1"), _fm, _b)
    ok += expect_fail(unkill, "UNKILL1", "no seal ever landed here")  # evidence-free unkill refused
    # tldr1247 F1: directory deliverable (briefs/) seals when non-empty, refuses when empty
    mint("T-FILL", {"instance_id": "SEALDIR", "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["plans/job_instances/SEALDIR/briefs"],
                    "deliverables": [{"kind": "brief_files", "path": "plans/job_instances/SEALDIR/briefs", "check": "true"}],
                    "scope": {"unit": "sealdir"}})
    readiness("/"); claim("SEALDIR", "w1")
    os.makedirs("plans/job_instances/SEALDIR/briefs", exist_ok=True)
    ok += expect_fail(seal, "SEALDIR", "plans/job_instances/SEALDIR/briefs")  # empty dir refused
    open("plans/job_instances/SEALDIR/briefs/P3.txt", "w").write("brief\n")
    seal("SEALDIR", "plans/job_instances/SEALDIR/briefs")
    assert read(inst_path("SEALDIR"))[0]["lifecycle"] == "SUBMITTED"; ok += 1  # non-empty dir seals
    # n-3011 seal-content gate: zero-byte named deliverable, provenance-sha
    # mismatch and duplicate provenance/submit keys each refuse seal (REG13
    # sealed all three); the clean fixture seals.
    _sd = "plans/job_instances/SEALCT"; os.makedirs(_sd, exist_ok=True); os.makedirs(_sd + ".files", exist_ok=True)
    mint("T-FILL", {"instance_id": "SEALCT", "objective": "s", "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": [_sd + "/P1-plate.png", _sd + "/overlay-record.txt"],
                    "deliverables": [
                        {"kind": "image", "path": _sd + "/P1-plate.png", "check": "true"},
                        {"kind": "provenance", "path": _sd + "/P1.provenance.txt",
                         "check": f"python3 plans/core/jobs/asset_checks.py record-sha-full {_sd}/P1.provenance.txt plate_sha {_sd}/P1-plate.png && ( test [] = [] || python3 plans/core/jobs/asset_checks.py record-sha-full {_sd}/P1.provenance.txt overlay_record_sha {_sd}/overlay-record.txt )"},
                        {"kind": "hq_note", "path": _sd + ".files/submit.md", "check": "true"}],
                    "scope": {"unit": "sealct"}})
    readiness("/"); claim("SEALCT", "w1")
    _fm, _b = read(inst_path("SEALCT"))
    _fm["plate_file"] = _sd + "/P1-plate.png"; _fm["provenance_file"] = _sd + "/P1.provenance.txt"
    write(inst_path("SEALCT"), _fm, _b)
    open(_sd + ".files/submit.md", "w").write("instance: SEALCT\nresult: done\n")
    open(_sd + "/P1-plate.png", "wb").close()  # zero-byte plate, sha of empty recorded honestly
    open(_sd + "/P1.provenance.txt", "w").write("prompt: p\nplate_sha: " + hashlib.sha256(b"").hexdigest() + "\n")
    assert any("zero-byte" in e for e in seal_content_errs(read(inst_path("SEALCT"))[0], _sd + "/P1-plate.png")); ok += 1  # (a) zero-byte named
    ok += expect_fail(seal, "SEALCT", _sd + "/P1-plate.png")  # (a) seal refuses zero-byte
    open(_sd + "/P1-plate.png", "wb").write(b"plate-bytes")
    open(_sd + "/P1.provenance.txt", "w").write("prompt: p\nplate_sha: " + "0" * 64 + "\n")
    assert any("!= sha256" in e for e in seal_content_errs(read(inst_path("SEALCT"))[0], _sd + "/P1-plate.png")); ok += 1  # (b) sha mismatch named
    ok += expect_fail(seal, "SEALCT", _sd + "/P1-plate.png")  # (b) seal refuses provenance-sha mismatch
    _good_sha = hashlib.sha256(b"plate-bytes").hexdigest()
    open(_sd + "/P1.provenance.txt", "w").write(f"prompt: p\nprompt: p2\nplate_sha: {_good_sha}\n")
    assert any("duplicate keys" in e for e in seal_content_errs(read(inst_path("SEALCT"))[0], _sd + "/P1-plate.png")); ok += 1  # (c) dup provenance key named
    ok += expect_fail(seal, "SEALCT", _sd + "/P1-plate.png")  # (c) seal refuses duplicate provenance keys
    open(_sd + "/P1.provenance.txt", "w").write(f"prompt: p\nplate_sha: {_good_sha}\n")
    open(_sd + ".files/submit.md", "w").write("instance: SEALCT\nresult: done\nresult: done again\n")
    ok += expect_fail(seal, "SEALCT", _sd + "/P1-plate.png")  # (c) seal refuses duplicate submit keys
    assert read(inst_path("SEALCT"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # refused seals leave CLAIMED
    open(_sd + ".files/submit.md", "w").write("instance: SEALCT\nresult: done\n")
    assert seal_content_errs(read(inst_path("SEALCT"))[0], _sd + "/P1-plate.png") == []; ok += 1  # clean fixture passes gate
    seal("SEALCT", _sd + "/P1-plate.png", by="w1")
    assert read(inst_path("SEALCT"))[0]["lifecycle"] == "SUBMITTED"; ok += 1  # clean fixture seals
    open(_sd + "/dup.md", "w").write("---\ninstance_id: DUP\nlifecycle: CLAIMED\nlifecycle: RUNNING\n---\n")
    ok += expect_fail(read, _sd + "/dup.md")  # (c) instance front-matter duplicates already refuse in read()
    # queueR222: BLOCKED -> CLAIMABLE only via reactivate with a named change;
    # held_on cleared and source pins refreshed to the fixed upstream files.
    mint("T-FILL", {"instance_id": "BLK1", "objective": "b", "source": [{"path": os.path.join(d, "src", "t.md"), "sha": "stale-pin"}],
                    "target_files": ["blk.json"], "target_paths": ["/x"], "scope": {"unit": "ublk"}})
    _p, _fm, _b = inst_path("BLK1"), *read(inst_path("BLK1"))
    _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->BLOCKED fixture"); _fm["lifecycle"] = "BLOCKED"; _fm["held_on"] = "prompt fix landed upstream, awaiting reactivate"; _fm["claimed_head"] = "a" * 40; write(_p, _fm, _b)
    ok += expect_fail(reactivate, "BLK1", "")                                                # empty change refused
    reactivate("BLK1", "upstream prompt fixed single-frame")
    _blk = read(inst_path("BLK1"))[0]
    import hashlib as _h2
    assert _blk["lifecycle"] == "CLAIMABLE" and _blk["held_on"] == "" and "claimed_head" not in _blk and \
        _blk["source"][0]["sha"] == _h2.sha1(b"blob 1\0x").hexdigest() and len(_blk["source"][0]["sha"]) == 40; ok += 1  # queueR229 git-blob pin
    ok += expect_fail(reactivate, "BLK1", "again with a change")                             # CLAIMABLE not reactivatable
    e1 = mint("T-FILL", {"instance_id": "E1", "objective": "e", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["w.json"], "target_paths": ["/x"], "scope": {"unit": "u3"}})
    e2 = mint("T-FILL", {"instance_id": "E2", "objective": "e", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["w.json"], "target_paths": ["/y"], "depends_on_instances": ["E1"], "scope": {"unit": "u4"}})
    e3 = mint("T-FILL", {"instance_id": "E3", "objective": "e", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["w.json"], "target_paths": ["/z"], "depends_on_instances": ["E2"], "scope": {"unit": "u5"}})
    assert sorted(invalidate("E1", "transcript amended")) == ["E1", "E2", "E3"]; ok += 1           # transitive invalidation
    _p, _fm, _b = inst_path("BLK1"), *read(inst_path("BLK1")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->BLOCKED fixture"); _fm["lifecycle"] = "BLOCKED"; _fm["held_on"] = "upstream prompt (GAPS-0436 fixture)"; write(_p, _fm, _b)
    assert invalidate("BLK1", "superseded by remint") == ["BLK1"] and read(inst_path("BLK1"))[0]["lifecycle"] == "INVALIDATED"; ok += 1  # queueR289 BLOCKED close path
    # GAPS-1936: cancel() cascades dependents to INVALIDATED, target CANCELLED
    mint("T-FILL", {"instance_id": "CX1", "objective": "c", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["cx.json"], "target_paths": ["/cx"], "scope": {"unit": "ucx1"}})
    mint("T-FILL", {"instance_id": "CX2", "objective": "c", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["cx.json"], "target_paths": ["/cy"], "depends_on_instances": ["CX1"], "scope": {"unit": "ucx2"}})
    ok += expect_fail(cancel, "CX1", "   ")                                                 # reasonless cancel refused
    assert sorted(cancel("CX1", "story order: not doing this")) == ["CX1", "CX2"]; ok += 1
    assert read(inst_path("CX1"))[0]["lifecycle"] == "CANCELLED" and read(inst_path("CX2"))[0]["lifecycle"] == "INVALIDATED" and "upstream CX1 cancelled" in read(inst_path("CX2"))[0]["history"][-1]; ok += 1
    h1 = mint("T-FILL", {"instance_id": "H1", "objective": "h", "source": [{"path": "/nope/missing"}], "target_files": ["q.json"], "target_paths": ["/a"], "scope": {"unit": "u6"}})
    h2 = mint("T-FILL", {"instance_id": "H2", "objective": "h", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["q.json"], "target_paths": ["/b"], "depends_on_instances": ["H1"], "scope": {"unit": "u7"}})
    readiness("/"); readiness("/"); readiness("/")
    assert read(inst_path("H2"))[0]["lifecycle"] == "ESCALATED"; ok += 1                          # silent hold chain escalates
    assert read(inst_path("H1"))[0].get("held_since"); ok += 1                                     # held_since stamped
    cap = mint("T-FILL", {"instance_id": "CAP1", "objective": "cap", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["cap.json"], "target_paths": ["/x"], "scope": {"unit": "u8"},
                        "held_on": "unit-of-five cap: waits for graduation"})
    assert "CAP1" not in readiness("/") and read(inst_path("CAP1"))[0]["lifecycle"] == "HELD"; ok += 1  # wake2323 cap hold not auto-unlocked
    cap2 = mint("T-FILL", {"instance_id": "CAP2", "objective": "cap", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["cap2.json"], "target_paths": ["/x"], "scope": {"unit": "u9"},
                        "held_on": "unit-of-five cap: waits"})
    _p, _fm, _b = inst_path("CAP2"), *read(inst_path("CAP2")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->PENDING fixture"); _fm["lifecycle"] = "PENDING"; open(_p, "w").write("---\n" + yaml.safe_dump(_fm, sort_keys=False) + "---\n" + _b)  # GAPS-0836 messy legacy fixture: write() now refuses PENDING+stale held_on, readiness must still re-HELD it
    assert "CAP2" not in readiness("/") and read(inst_path("CAP2"))[0]["lifecycle"] == "HELD"; ok += 1  # queueR111 PENDING cap-hold -> HELD
    cap3 = mint("T-FILL", {"instance_id": "CAP3", "objective": "cap", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["cap3.json"], "target_paths": ["/x"], "scope": {"unit": "u10"}})
    _p, _fm, _b = inst_path("CAP3"), *read(inst_path("CAP3")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->HELD fixture"); _fm["lifecycle"] = "HELD"; _fm["held_on"] = ""; open(_p, "w").write("---\n" + yaml.safe_dump(_fm, sort_keys=False) + "---\n" + _b)  # GAPS-0436 messy legacy fixture: write() now refuses mark-less HELD, readiness must still not release it
    assert "CAP3" not in readiness("/") and read(inst_path("CAP3"))[0]["lifecycle"] == "HELD"; ok += 1  # queueR111 HELD empty held_on stays
    cap4 = mint("T-FILL", {"instance_id": "CAP4", "objective": "cap", "source": [{"path": os.path.join(d, "src", "t.md")}],
                        "target_files": ["cap4.json"], "target_paths": ["/x"], "scope": {"unit": "u11"},
                        "depends_on_instances": ["CAP1"]})
    _p, _fm, _b = inst_path("CAP4"), *read(inst_path("CAP4")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->HELD fixture"); _fm["lifecycle"] = "HELD"; _fm["held_on"] = "CAP1, " + os.path.join(d, "src", "t.md"); write(_p, _fm, _b)
    _p, _fm, _b = inst_path("CAP1"), *read(inst_path("CAP1")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->DONE fixture"); _fm["lifecycle"] = "DONE"; _fm["held_on"] = ""; _fm["review"] = {"by": "TestB-agent", "verdict": "yes", "evidence": "fixture", "at": "2026-12-19T08:00:00+00:00"}; write(_p, _fm, _b)
    assert "CAP4" in readiness("/") and read(inst_path("CAP4"))[0]["lifecycle"] == "CLAIMABLE"; ok += 1  # queueR111 spaced comma parts unlock
    write(os.path.join(TYPES, "json", "T-PH.md"), {"type_id": "T-PH", "kind": "atomic", "children": [], "version": 1, "estimated_minutes": 5,
          "deliverables": [{"kind": "json_path", "path": "<unit file>#/x", "check": "python3 c.py --config <video config> --i <instance_id> $BEFORE_DIR"}],
          "review_method": "python3 c.py --config <video config>"}, "# body\n")
    base = {"objective": "p", "source": [{"path": os.path.join(d, "src", "t.md")}], "target_files": ["p.json"], "target_paths": ["/x"]}
    ok += expect_fail(mint, "T-PH", dict(base, instance_id="P1"))                                       # unresolved refused
    ok += expect_fail(mint, "T-PH", dict(base, instance_id="P2", resolve={"unit file": "u.json"}))         # partial refused
    ok += expect_fail(mint, "T-PH", dict(base, instance_id="P4", resolve={"unit file": "u.json", "video config": "/nope/v.json"}))  # n-1654: config absent at mint refused
    open(os.path.join(d, "v.json"), "w").write("{}")
    mint("T-PH", dict(base, instance_id="P3", resolve={"unit file": "u.json", "video config": os.path.join(d, "v.json")}))
    pf = read(inst_path("P3"))[0]; c = pf["deliverables"][0]["check"]
    assert "<" not in c and "--i P3" in c and "$BEFORE_DIR" in c and "resolve" not in pf; ok += 1     # resolved verbatim
    ok += expect_fail(mint, "T-PH", dict(base, instance_id="p3", resolve={"unit file": "u.json", "video config": os.path.join(d, "v.json")}))  # wake2308 case-twin of P3 refused
    mint("T-PH", dict(base, instance_id="P3-R2", resolve={"unit file": "u.json", "video config": os.path.join(d, "v.json")}))
    assert os.path.exists(inst_path("P3-R2")); ok += 1                                                       # real new round suffix still mints
    # cwd trap (queueR139): from plans/ the defaults vanish; ensure_root chdirs
    # to the script jobs root, and refuses exit 2 when no root exists anywhere.
    fake = os.path.join(d, "fakeroot")
    os.makedirs(os.path.join(fake, "plans", "job_types")); os.makedirs(os.path.join(fake, "plans", "job_instances"))
    _t, _i, _cwd = TYPES, INST, os.getcwd()
    TYPES, INST = "plans/job_types", "plans/job_instances"
    os.chdir(os.path.join(fake, "plans"))
    assert ensure_root(candidate=fake) == fake and os.getcwd() == fake; ok += 1
    os.chdir(os.path.join(fake, "plans"))
    try: ensure_root(candidate=os.path.join(d, "nope")); raise AssertionError("no root must refuse")
    except SystemExit as e: assert e.code == 2; ok += 1
    os.chdir(_cwd); TYPES, INST = _t, _i
    # r11-3: git_root allowlist — ~/ and ../../ fills refuse, '.' mints
    for bad in ("~/repo", "../../other", "/home/x/repo"):
        ok += expect_fail(mint, "T-PH", dict(base, instance_id="GR-BAD", resolve={"git_root": bad}))
    mint("T-PH", dict(base, instance_id="GR-OK", resolve={"git_root": ".", "unit file": "u.json", "video config": os.path.join(d, "v.json")})); ok += 1
    # r-984 F1: standards-key fill must equal standards value
    os.makedirs(os.path.join(d, "plans", "context"), exist_ok=True)
    json.dump([{"id": "V7", "key": "panels_per_page", "value": 4}], open(os.path.join(d, "plans", "context", "STANDARDS.draft.json"), "w"))
    _cwd2 = os.getcwd(); os.chdir(d)
    try:
        ok += expect_fail(mint, "T-PH", dict(base, instance_id="PPP-BAD", resolve={"panels_per_page": 2, "unit file": "u.json", "video config": os.path.join(d, "v.json")}))
        mint("T-PH", dict(base, instance_id="PPP-OK", resolve={"panels_per_page": 4, "unit file": "u.json", "video config": os.path.join(d, "v.json")})); ok += 1
        # FONT-0110 (A-138): ASSEMBLE caption_font is the standards V44
        # key caption_font (approved U1 hand-lettering font); the unsourced
        # DejaVuSans default that LEGIBILITY bans now refuses at mint.
        json.dump({"visual": [{"id": "V7", "key": "panels_per_page", "value": 4}, {"id": "V44", "key": "caption_font", "value": "PatrickHand-Regular"}]}, open(os.path.join(d, "plans", "context", "STANDARDS.draft.json"), "w"))
        ok += expect_fail(mint, "T-PH", dict(base, instance_id="FONTSTD-BAD", caption_font="DejaVuSans", resolve={"unit file": "u.json", "video config": os.path.join(d, "v.json")}))
        mint("T-PH", dict(base, instance_id="FONTSTD-OK", caption_font="PatrickHand-Regular", resolve={"unit file": "u.json", "video config": os.path.join(d, "v.json")})); ok += 1
        json.dump([{"id": "V7", "key": "panels_per_page", "value": 4}], open(os.path.join(d, "plans", "context", "STANDARDS.draft.json"), "w"))
    finally: os.chdir(_cwd2)
    # TLDR-1337: standards_groups type minted without STANDARDS pin refused;
    # the same mint with the pin in source mints (LEGIBILITY CAL1/CAL2 shape)
    write(os.path.join(TYPES, "json", "T-STD.md"), {"type_id": "T-STD", "version": 1, "kind": "atomic", "children": [],
          "default_lane": "context", "estimated_minutes": 5, "standards_groups": ["visual"]}, "# body\n")
    ok += expect_fail(mint, "T-STD", {"instance_id": "STD-NOPIN", "objective": "x",
                       "source": [{"path": "src/t.md", "sha": "abc"}], "target_files": ["u.md"]})
    assert mint("T-STD", {"instance_id": "STD-PIN", "objective": "x",
                "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": "abc"}], "target_files": ["u.md"]}) == "STD-PIN"; ok += 1
    # Hadi 17:20 backlog freeze: cap 2 open copies type+side; third refuses,
    # star-pair completion bypasses, other side unaffected
    os.environ["SZ_MINT_CAP"] = "2"
    _bf = {"objective": "x", "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": "abc"}],
           "target_files": ["u.md"], "side": "noema", "run_kind": "test"}
    assert mint("T-STD", dict(_bf, instance_id="BF-1")) == "BF-1"; ok += 1
    assert mint("T-STD", dict(_bf, instance_id="BF-2")) == "BF-2"; ok += 1
    ok += expect_fail(mint, "T-STD", dict(_bf, instance_id="BF-3"))
    assert mint("T-STD", dict(_bf, instance_id="BF-3", completes_star_pair=True)) == "BF-3"; ok += 1
    assert mint("T-STD", dict(_bf, instance_id="BF-R1", side="ravi")) == "BF-R1"; ok += 1
    # MAIN-2021p: an IN_REVIEW copy (own side chat reviewed, cross-review owed) is not a star yet:
    # it still counts toward the freeze, same in-flight set as pipeline depth (C110/C147)
    _fm, _b = read(inst_path("BF-R1")); _fm.setdefault("history", []).append("t " + str(_fm.get("lifecycle")) + "->IN_REVIEW fixture"); _fm["lifecycle"] = "IN_REVIEW"; _fm["side_review"] = {"by": "Context-agent", "verdict": "yes", "evidence": "fixture", "at": "2026-12-19T08:00:00+00:00"}; _fm["maker_run"] = _fm.get("maker_run") or "Context-0001"; write(inst_path("BF-R1"), _fm, _b)
    assert mint("T-STD", dict(_bf, instance_id="BF-IRA", side="ravi")) == "BF-IRA"; ok += 1
    ok += expect_fail(mint, "T-STD", dict(_bf, instance_id="BF-IRB", side="ravi"))
    os.environ["SZ_MINT_CAP"] = "999"
    # Hadi 22:08: stale SUBMITTED copy never blocks minting (mint-block
    # removed; review_deadline.py reassigns the review instead).
    _old31 = iso(now() - dt.timedelta(minutes=31))
    _fm, _b = read(inst_path("BF-1")); _fm["lifecycle"] = "SUBMITTED"; _fm.update(claimed_by="Forward-0001", done_at=_old31, seal_output="x")  # GAPS-0536 fixture seal mark
    _fm["history"] = list(_fm.get("history") or []) + ["t PENDING->SUBMITTED fixture", f"{_old31} RUNNING->SUBMITTED"]; write(inst_path("BF-1"), _fm, _b)
    assert mint("T-STD", dict(_bf, instance_id="SD-1")) == "SD-1"; ok += 1  # stale SUBMITTED does not block mint
    assert mint("T-STD", dict(_bf, instance_id="SD-2", side="ravi")) == "SD-2"; ok += 1  # either side
    _fm, _b = read(inst_path("BF-1")); _fm["history"] = [f"{iso(now())} RUNNING->SUBMITTED"]; write(inst_path("BF-1"), _fm, _b)
    assert mint("T-STD", dict(_bf, instance_id="SD-3")) == "SD-3"; ok += 1  # fresh SUBMITTED mints
    _fm, _b = read(inst_path("BF-1")); _fm["history"] = ["no-stamp RUNNING->SUBMITTED"]; _fm.pop("done_at", None); open(inst_path("BF-1"), "w").write("---\n" + yaml.safe_dump(_fm, sort_keys=False) + "---\n" + _b)  # GAPS-0536 messy legacy: write() refuses seal-mark-less SUBMITTED, mint must still not guess age
    assert mint("T-STD", dict(_bf, instance_id="SD-4")) == "SD-4"; ok += 1  # age unproven, never guessed
    ok += quoting_selftest(d, base)
    # SCENE-FILL r4 / UNIT-AUDIO-FEEL r6: duplicate JSON/YAML, bool diff
    json.dump({"beats": [{"text": "b", "audio": 1}]}, open(os.path.join(bd, "u.json"), "w"))
    open(os.path.join(ad, "u.json"), "w").write(
        '{"beats": [{"text": "x", "text": "b", "audio": 1}]}')
    assert any("duplicate JSON key" in e for e in check("A", ["u.json"], bd, ad)); ok += 1
    json.dump({"beats": [{"text": "b", "audio": 1}]}, open(os.path.join(bd, "u.json"), "w"))
    json.dump({"beats": [{"text": "b", "audio": True}]}, open(os.path.join(ad, "u.json"), "w"))
    assert any("outside" in e for e in check("A", ["u.json"], bd, ad)); ok += 1
    dup_inst = os.path.join(INST, "DUP.md")
    open(dup_inst, "w").write("---\ninstance_id: DUP\ntarget_paths: [/x]\n"
                              "target_paths: [/]\n---\n")
    ok += expect_fail(read, dup_inst)
    # wake2348: side filter fail-closed — side-less CLAIMABLE picked by neither side, own side only
    for iid, sd in (("S-NOSIDE", None), ("S-RAVI", "ravi"), ("S-NOEMA", "noema")):
        fm = {"instance_id": iid, "type_id": "T", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [], "default_lane": "builder", "priority": 1}
        if sd: fm["side"] = sd
        write(inst_path(iid), fm, "# b\n")
    assert [c[2] for c in next_for("builder", top=9, side="ravi") if c[2].startswith("S-")] == ["S-RAVI"]; ok += 1
    assert [c[2] for c in next_for("builder", top=9, side="noema") if c[2].startswith("S-")] == ["S-NOEMA"]; ok += 1
    assert "S-NOSIDE" in [c[2] for c in next_for("builder", top=9)]; ok += 1   # no --side: legacy/manual pick unchanged
    # D18: claim pins skill_path/skill_sha; claim without skill clears a stale pin
    # stale pin in valid sha form (GAPS-1836 write gate refuses non-hex pins)
    write(inst_path("S-SKILL"), {"instance_id": "S-SKILL", "type_id": "T", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [],
          "kill_at_minutes": 20, "skill_path": "old", "skill_sha": "0" * 64}, "# b\n")
    fm = claim("S-SKILL", "w9", skill=("plans/job_types/_skills/T.skill.md", "1" * 64))
    assert fm["skill_path"].endswith("T.skill.md") and fm["skill_sha"] == "1" * 64; ok += 1
    write(inst_path("S-NOSKILL"), {"instance_id": "S-NOSKILL", "type_id": "T", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [],
          "kill_at_minutes": 20, "skill_path": "old", "skill_sha": "0" * 64}, "# b\n")
    fm = claim("S-NOSKILL", "w9"); assert "skill_sha" not in fm and "skill_path" not in fm; ok += 1
    # TLDR-0335: direct claim (no skill arg) pins the convention skill itself —
    # recovery re-claim after sync overwrite must not clear lane_wake's pin
    import hashlib as _h
    _types = globals()["TYPES"]; _sk = os.path.join(d, "_skills"); os.makedirs(_sk, exist_ok=True)
    open(os.path.join(_sk, "T2.skill.md"), "w").write("craft line\ndisputed [contested by noema]\n")
    globals()["TYPES"] = d
    try:
        write(inst_path("S-CONV"), {"instance_id": "S-CONV", "type_id": "T2", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [],
              "kill_at_minutes": 20}, "# b\n")
        fm = claim("S-CONV", "w9")
        assert fm["skill_sha"] == _h.sha256(b"craft line\n").hexdigest() and fm["skill_path"].endswith("T2.skill.md"); ok += 1
        # TLDR-2016b planted: mint itself pins the convention skill (pass2
        # D19 refused 4 PENDING pairs with absent pin; remint reproduced it)
        os.makedirs(os.path.join(d, "json"), exist_ok=True)
        write(os.path.join(d, "json", "T2.md"), {"type_id": "T2", "kind": "atomic", "children": [], "version": 1,
              "estimated_minutes": 5, "deliverables": []}, "# body\n")
        mint("T2", {"instance_id": "S-MINTSKILL", "objective": "p",
                    "source": [{"path": os.path.join(d, "src", "t.md")}],
                    "target_files": ["p.json"], "target_paths": ["/x"]})
        _mf = read(inst_path("S-MINTSKILL"))[0]
        assert _mf["skill_sha"] == _h.sha256(b"craft line\n").hexdigest() and _mf["skill_path"].endswith("T2.skill.md"); ok += 1
    finally: globals()["TYPES"] = _types
    # MAIN-1945p release plants: graduated releases, not-graduated stays HELD,
    # other type untouched, stale pin stays HELD with remint note, active
    # production hold blocks, legacy r-1208 held_on form releases too.
    os.makedirs(os.path.join(TYPES, "rel"), exist_ok=True)
    for _t, _v in (("RT-A", 3), ("RT-B", 1)):
        write(os.path.join(TYPES, "rel", _t + ".md"), {"type_id": _t, "version": _v}, "# t\n")
    def _held(iid, t, v, **kw):
        # RFT fixture: a real HELD production mint carries owner/lane, a real
        # source, flaw_checks and (since critique is owed on production too)
        # two critique passes before readiness may flip it CLAIMABLE; this
        # plant writes the instance directly, so give it the mint shape.
        # The release/readiness assertions below are unchanged.
        f = {"instance_id": iid, "type_id": t, "type_version": v, "lifecycle": "HELD", "run_kind": "production", "side": "pool", "kind": "atomic", "children": [],  # GAPS-1036 fixture ownership mark
             "owner": "lane", "default_lane": "builder",
             "held_on": f"{t} not graduated (star ledger)", "release_when": f"graduated:{t}",
             "source": [{"path": os.path.join(d, "src", "t.md")}],
             "flaw_checks": [], "flaw_condition": "none-recorded",
             "critique": [{"pass": 1, "by": "selftest-critic-a", "at": "2026-12-19T00:00:00+00:00",
                           "verdict": "clean", "note": "selftest fixture pass 1"},
                          {"pass": 2, "by": "selftest-critic-b", "at": "2026-12-19T00:01:01+00:00",
                           "verdict": "clean", "note": "selftest fixture pass 2"}]}
        f.update(kw); write(inst_path(iid), f, "# b\n")
    _held("REL-A", "RT-A", 3); _held("REL-B", "RT-B", 1); _held("REL-STALE", "RT-A", 2)
    _held("REL-LEG", "RT-A", 3, release_when="")
    _held("REL-TEST", "RT-A", 3, run_kind="test")
    assert release_graduated(grad=set(), holds={}) == [] and read(inst_path("REL-A"))[0]["lifecycle"] == "HELD"; ok += 1  # not graduated stays HELD
    _r = release_graduated(grad={"RT-A"}, holds={"RT-A": {}}); assert _r == [], _r; ok += 1                          # active C173 hold blocks release
    assert release_graduated(grad={"RT-A"}, holds={"__broken__": "x"}) == []; ok += 1                                # broken hold file fails closed
    _r = sorted(release_graduated(grad={"RT-A"}, holds={})); assert _r == ["REL-A", "REL-LEG"], _r; ok += 1          # graduated releases (+legacy held_on form)
    assert read(inst_path("REL-B"))[0]["lifecycle"] == "HELD"; ok += 1                                               # other type untouched
    _sf = read(inst_path("REL-STALE"))[0]; assert _sf["lifecycle"] == "HELD" and "remint at v3" in _sf["held_on"]; ok += 1  # stale pin never runs
    assert read(inst_path("REL-TEST"))[0]["lifecycle"] == "HELD"; ok += 1                                            # only production auto-releases
    assert read(inst_path("REL-A"))[0]["lifecycle"] == "PENDING" and not read(inst_path("REL-A"))[0]["held_on"]; ok += 1
    readiness("/"); assert read(inst_path("REL-A"))[0]["lifecycle"] == "CLAIMABLE"; ok += 1                          # readiness carries it to CLAIMABLE same pass
    assert release_condition({"type_id": "X", "run_kind": "production", "held_on": "manual hold"}) is None; ok += 1  # manual holds never auto-release
    # TLDR-0022a release plant (ASSEMBLE shape): pin v3 == current v3 but
    # graduated v2 -> stays HELD naming all three; graduated v3 -> releases.
    _held("REL-BUMP", "RT-A", 3)
    assert release_graduated(grad={"RT-A": "2"}, holds={}) == []; ok += 1
    _rfm = read(inst_path("REL-BUMP"))[0]
    assert _rfm["lifecycle"] == "HELD" and "graduated v2" in str(_rfm.get("held_on")); ok += 1
    assert release_graduated(grad={"RT-A": "3"}, holds={}) == ["REL-BUMP"]; ok += 1
    assert read(inst_path("REL-BUMP"))[0]["lifecycle"] == "PENDING"; ok += 1
    _held("REL-SP", "RT-B", 1); _lg = os.path.join(d, "ledger.json")
    json.dump({"jobs": [{"type": "RT-B", "graduated": True,
                         "runs": [{"instance": "RT-B-ravi-R1", "version": "1"},
                                  {"instance": "RT-B-noema-R1", "version": "1"}],
                         "rounds": [{"ravi": "RT-B-ravi-R1", "noema": "RT-B-noema-R1",
                                     "result": "star"}]}]}, open(_lg, "w"))
    _env0 = os.environ.get("SZ_STAR_LEDGER"); _h0 = os.environ.get("SZ_PRODUCTION_HOLDS")
    os.environ["SZ_STAR_LEDGER"] = _lg; _nh = os.path.join(d, "noholds.json"); json.dump({"holds": []}, open(_nh, "w")); os.environ["SZ_PRODUCTION_HOLDS"] = _nh  # GAPS-1436 re-land: missing env holds file fails closed, plant writes empty holds
    try:
        _u = readiness("/"); assert "REL-SP" in _u and read(inst_path("REL-SP"))[0]["lifecycle"] == "CLAIMABLE", _u; ok += 1  # readiness alone: graduation -> CLAIMABLE in one pass
    finally:
        if _env0 is None: os.environ.pop("SZ_STAR_LEDGER", None)
        else: os.environ["SZ_STAR_LEDGER"] = _env0
        if _h0 is None: os.environ.pop("SZ_PRODUCTION_HOLDS", None)
        else: os.environ["SZ_PRODUCTION_HOLDS"] = _h0
    for _i in ("REL-A", "REL-B", "REL-STALE", "REL-LEG", "REL-TEST", "REL-SP", "REL-BUMP"): os.remove(inst_path(_i))
    # wake0353 read cache: mutation of a returned fm must not poison later reads,
    # an external rewrite (new size) must be seen, write() must invalidate.
    _cp = os.path.join(INST, "CACHE.md"); write(_cp, {"type_id": "T-FIXTURE", "instance_id": "CACHE", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": []}, "# b\n")
    _f1, _ = read(_cp); _f1["lifecycle"] = "DONE"
    assert read(_cp)[0]["lifecycle"] == "CLAIMABLE"; ok += 1
    open(_cp, "w").write("---\ninstance_id: CACHE\nlifecycle: HELD\nextra: padding-padding\n---\n# b\n")
    assert read(_cp)[0]["lifecycle"] == "HELD"; ok += 1
    write(_cp, {"type_id": "T-FIXTURE", "instance_id": "CACHE", "lifecycle": "PENDING", "kind": "atomic", "children": [], "history": ["t HELD->PENDING fixture"]}, "# b\n")
    assert read(_cp)[0]["lifecycle"] == "PENDING"; ok += 1
    # Hadi 03:57 lane race: two concurrent claims on one instance -> exactly one wins
    import multiprocessing as _mp
    write(inst_path("RACE"), {"instance_id": "RACE", "type_id": "T", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [], "kill_at_minutes": 20}, "# b\n")
    q = _mp.Queue(); barrier = _mp.Barrier(4)
    def _racer(who):
        barrier.wait()
        try: claim("RACE", who); q.put(("won", who))
        except SystemExit as e: q.put(("lost", str(e)))
    ps = [_mp.Process(target=_racer, args=(f"lane{i}",)) for i in range(4)]
    [p.start() for p in ps]; [p.join() for p in ps]
    res = [q.get() for _ in ps]; wins = [r for r in res if r[0] == "won"]
    assert len(wins) == 1, res; assert read(inst_path("RACE"))[0]["claimed_by"] == wins[0][1]; ok += 1
    assert not os.path.exists(inst_path("RACE") + ".claimlock"); ok += 1          # lock released
    # stale lock (dead claimer) is broken; fresh lock refuses
    write(inst_path("STALE"), {"instance_id": "STALE", "type_id": "T", "lifecycle": "CLAIMABLE", "kind": "atomic", "children": [], "kill_at_minutes": 20}, "# b\n")
    lk = inst_path("STALE") + ".claimlock"; open(lk, "w").write("dead\n")
    ok += expect_fail(claim, "STALE", "w1")                                         # fresh foreign lock refuses
    old = time.time() - CLAIM_LOCK_STALE_S - 5; os.utime(lk, (old, old))
    claim("STALE", "w1"); assert read(inst_path("STALE"))[0]["lifecycle"] == "CLAIMED"; ok += 1
    # MAIN-0440 ENG-CHAINWAIT: a 3-link chain held on live producers never escalates (U9 08:26->08:32 UTC)
    srcp = os.path.join(d, "src", "t.md")
    mint("T-FILL", {"instance_id": "K0", "objective": "k", "source": [{"path": srcp}], "target_files": ["k0.json", os.path.join(d, "k0.out")], "target_paths": ["/x"], "scope": {"unit": "k0"}})
    mint("T-FILL", {"instance_id": "K1", "objective": "k", "source": [{"path": srcp}], "target_files": ["k1.json"], "target_paths": ["/x"], "depends_on_instances": ["K0"], "scope": {"unit": "k1"}})
    mint("T-FILL", {"instance_id": "K2", "objective": "k", "source": [{"path": srcp}], "target_files": ["k2.json"], "target_paths": ["/x"], "depends_on_instances": ["K1"], "scope": {"unit": "k2"}})
    mint("T-FILL", {"instance_id": "K3", "objective": "k", "source": [{"path": srcp}, {"path": os.path.join(d, "k0.out")}], "target_files": ["k3.json"], "target_paths": ["/x"], "depends_on_instances": ["K2"], "scope": {"unit": "k3"}})
    for _ in range(4): readiness("/")
    assert [read(inst_path(x))[0]["lifecycle"] for x in ("K0", "K1", "K2", "K3")] == ["CLAIMABLE", "HELD", "HELD", "HELD"]; ok += 1  # input-held chain stays HELD
    # producer on a manual (non-input) hold is a real stall: dependent still escalates
    mint("T-FILL", {"instance_id": "M1", "objective": "m", "source": [{"path": srcp}], "target_files": ["m1.json"], "target_paths": ["/x"], "scope": {"unit": "m1"}, "held_on": "manual hold: owner review"})
    mint("T-FILL", {"instance_id": "M2", "objective": "m", "source": [{"path": srcp}], "target_files": ["m2.json"], "target_paths": ["/x"], "depends_on_instances": ["M1"], "scope": {"unit": "m2"}})
    for _ in range(3): readiness("/")
    assert read(inst_path("M2"))[0]["lifecycle"] == "ESCALATED"; ok += 1           # real second failure still escalates
    # reactivate an escalated job whose producer is not ready -> HELD on it, not CLAIMABLE
    reactivate("M2", "ENG-CHAINWAIT engine fix")
    _m2 = read(inst_path("M2"))[0]; assert _m2["lifecycle"] == "HELD" and _m2["held_on"] == "M1" and _m2["chain_strikes"] == 0; ok += 1
    # FINAL100U6-0444: producer held_on naming its live dep + re-pin instruction is a chain
    # wait (STAMP80-U6-R4 shape); its dependent never escalates. Manual hold above still does.
    mint("T-FILL", {"instance_id": "N0", "objective": "n", "source": [{"path": srcp}], "target_files": ["n0.json"], "target_paths": ["/x"], "scope": {"unit": "n0"}})
    mint("T-FILL", {"instance_id": "N1", "objective": "n", "source": [{"path": srcp}], "target_files": ["n1.json"], "target_paths": ["/x"], "depends_on_instances": ["N0"], "scope": {"unit": "n1"},
                    "held_on": "N0 DONE same side, then re-pin/remint to the new sha (ready_when cannot pass as pinned)"})
    mint("T-FILL", {"instance_id": "N2", "objective": "n", "source": [{"path": srcp}], "target_files": ["n2.json"], "target_paths": ["/x"], "depends_on_instances": ["N1"], "scope": {"unit": "n2"}})
    for _ in range(4): readiness("/")
    assert [read(inst_path(x))[0]["lifecycle"] for x in ("N1", "N2")] == ["HELD", "HELD"]; ok += 1  # named-live-dep hold: chain wait, no escalation
    # BACKLOG-W2 rehold ack: escalated consumer reheld on exact held_on stays HELD
    # while the same producer remains held (story-order disposition, no bounce-back)
    mint("T-FILL", {"instance_id": "P1", "objective": "p", "source": [{"path": srcp}], "target_files": ["p1.json"], "target_paths": ["/x"], "scope": {"unit": "p1"}, "held_on": "manual hold: Hadi stamp story order"})
    mint("T-FILL", {"instance_id": "P2", "objective": "p", "source": [{"path": srcp}], "target_files": ["p2.json"], "target_paths": ["/x"], "depends_on_instances": ["P1"], "scope": {"unit": "p2"}})
    for _ in range(3): readiness("/")
    assert read(inst_path("P2"))[0]["lifecycle"] == "ESCALATED"; ok += 1
    _pf, _pb = read(inst_path("P2")); move(_pf, "HELD", "P1 DONE (Hadi stamp, story order)"); _pf["held_on"] = "P1 DONE (Hadi stamp, story order)"; write(inst_path("P2"), _pf, _pb)
    assert _pf.get("rehold_ack") == ["P1"] and _pf["chain_strikes"] == 0; ok += 1
    for _ in range(4): readiness("/")
    assert read(inst_path("P2"))[0]["lifecycle"] == "HELD"; ok += 1  # acked producer never re-strikes
    # MINTCRIT gate plants (Hadi 2026-12-17 01:30 create -> criticize -> update, at least twice)
    _src = os.path.join(d, "src", "t.md"); assert INST.startswith(d)  # never plant into the real tree
    if os.path.exists(inst_path("DUP")): os.remove(inst_path("DUP"))  # duplicate-key plant (temp tree) would refuse every later mint scan
    _ct = mint("T-FILL", {"instance_id": "CRIT-ravi-R1", "objective": "c", "source": [{"path": _src}], "target_files": ["c.json"],
                          "target_paths": ["/c"], "scope": {"unit": "u91"}, "run_kind": "test", "side": "ravi", "writer": "Ravi"})
    _cf = read(inst_path(_ct))[0]
    assert _cf.get("critique") == [] and _cf.get("minted_by") == "ravi"; ok += 1            # mint writes critique: [] + minted_by on test rounds
    _cp = mint("T-FILL", {"instance_id": "CRIT-PROD", "objective": "c", "source": [{"path": _src}], "target_files": ["c2.json"],
                          "target_paths": ["/c2"], "scope": {"unit": "u92"}, "run_kind": "production", "side": "ravi"})
    _cpf = read(inst_path(_cp))[0]
    assert _cpf.get("critique") == [] and _cpf.get("minted_by") == "ravi"; ok += 1            # production mints stamp critique: [] + minted_by like test (critique owed, Ravi 2026-12-19)
    # n-3095 plant: paired copies minted by different physical minters carry
    # different minted_by even when each fill carries the OTHER side's stale
    # template stamp; pass2 by the other side records clean, pass2 by the
    # physical minter refuses (both copies).
    _env0 = os.environ.get("SZ_AUTHOR")
    try:
        os.environ["SZ_AUTHOR"] = "ravi"
        _pr = mint("T-FILL", {"instance_id": "PAIR-ravi-R1", "objective": "c", "source": [{"path": _src}], "target_files": ["pr.json"],
                              "target_paths": ["/pr"], "scope": {"unit": "u93"}, "run_kind": "test", "side": "ravi", "minted_by": "noema"})
        os.environ["SZ_AUTHOR"] = "noema"
        _pn = mint("T-FILL", {"instance_id": "PAIR-noema-R1", "objective": "c", "source": [{"path": _src}], "target_files": ["pn.json"],
                              "target_paths": ["/pn"], "scope": {"unit": "u93"}, "run_kind": "test", "side": "noema", "minted_by": "ravi"})
        os.environ.pop("SZ_AUTHOR", None)  # pass2 recording-lead label check is not this plant
        assert read(inst_path(_pr))[0].get("minted_by") == "ravi" and read(inst_path(_pn))[0].get("minted_by") == "noema"; ok += 1  # physical minter per copy, copies differ
        for _iid, _minter, _other in ((_pr, "ravi", "noema"), (_pn, "noema", "ravi")):
            critique(_iid, 1, f"pair-{_minter}-p1", "pass1 clean", side=_minter)
            _bf, _bb = read(inst_path(_iid)); _bf["critique"][0]["at"] = iso(now() - dt.timedelta(seconds=180)); write(inst_path(_iid), _bf, _bb)
            ok += expect_fail(critique, _iid, 2, f"pair-{_minter}-p2", "physical minter pass2", "clean", None, _minter)
            critique(_iid, 2, f"pair-{_other}-p2", "pass2 clean by non-minter", side=_other)
            assert [x["pass"] for x in read(inst_path(_iid))[0]["critique"]] == [1, 2]; ok += 1
    finally:
        if _env0 is None: os.environ.pop("SZ_AUTHOR", None)
        else: os.environ["SZ_AUTHOR"] = _env0
    _un = readiness("/")
    assert "CRIT-ravi-R1" not in _un and read(inst_path(_ct))[0]["lifecycle"] in ("PENDING", "HELD"); ok += 1  # 0 passes: inputs ready, refused CLAIMABLE
    assert critique_gate_ok(read(inst_path(_cp))[0]) and not critique_gate_ok(read(inst_path(_ct))[0]); ok += 1  # claim grandfather: CLAIMABLE production claimable; test gate binds (flip gated strict by right_first_time)
    critique(_ct, 1, "MINTCRIT", "pass1 clean", side="ravi")
    _bf, _bb = read(inst_path(_ct)); _bf["critique"][0]["at"] = iso(now() - dt.timedelta(seconds=180)); write(inst_path(_ct), _bf, _bb)  # GAPS-1436: GATE4-1415 refuses pass>=2 <60s after pass1; plant backdates pass1 (a real second look)
    assert "CRIT-ravi-R1" not in readiness("/"); ok += 1                                        # 1 pass still refused
    # Single-lead (Hadi 2026-12-19 16:42, mint_critique): side label alone
    # never refuses pass 2 — a distinct stream on the minting side records
    # it. What still refuses: the bare minting lead (distinctness from the
    # minter stream unprovable) and the pass-1 critic itself.
    ok += expect_fail(critique, _ct, 2, "ravi", "bare minting lead", "clean", None, "ravi")  # bare lead is not a distinct stream
    ok += expect_fail(critique, _ct, 2, "MINTCRIT", "same critic", "clean", None, "noema")     # pass-1 critic cannot be pass-2 critic
    critique(_ct, 2, "Execute-0150", "pass2 flagged objective", "flagged", None, "ravi")       # distinct stream, minting side: records (single-lead)
    assert "CRIT-ravi-R1" not in readiness("/"); ok += 1                                        # newest pass flagged: still refused
    critique(_ct, 3, "TestB-0151", "pass3 fixed", "fixed", ["reminted objective"], "noema")
    assert "CRIT-ravi-R1" in readiness("/") and read(inst_path(_ct))[0]["lifecycle"] == "CLAIMABLE"; ok += 1  # >=2 passes, newest clean/fixed -> CLAIMABLE
    assert [x["pass"] for x in read(inst_path(_ct))[0]["critique"]] == [1, 2, 3]; ok += 1
    os.chdir(_cwd0); TYPES, INST = _types0, _inst0
    assert os.getcwd() == _cwd0; ok += 1                          # manifesto 17:00 cwd restored
    assert _planted_snapshot() == _before, \
        "selftest polluted the caller tree (plans/job_instances planted ids changed)"; ok += 1
    # MAIN-1950r review gate plants (Hadi 19:47: review is the side chat's; cross-review closes)
    def _rg(fm, by, v, reader=None):
        try: _review_gate(fm, by, v, reader=reader); return True
        except SystemExit: return False
    _sr_yes = {"by": "Context-agent", "verdict": "yes", "evidence": "checks rerun ok", "at": "2026-12-19T08:00:00+00:00"}
    _tr = {"type_id": "T-FIXTURE", "instance_id": "X-ravi-R1", "run_kind": "test", "side_review": _sr_yes}; _tn = {"instance_id": "X-noema-R1", "run_kind": "test", "side_review": _sr_yes}
    # A-732 plants: cross-review DONE without side_review yes refused every route
    assert not _rg({"instance_id": "X-noema-R13", "run_kind": "test", "side": "noema"}, "ravi-Production-agent", "yes"); ok += 1  # evidence shape: SUBMITTED, no side stamp
    assert not _rg(dict(_tn, side_review={"by": "Forward-agent", "verdict": "no", "evidence": "bad"}), "ravi-Context-agent", "yes"); ok += 1  # side no is not a pass
    assert not _rg(dict(_tn, side_review={"verdict": "yes"}), "ravi-Context-agent", "yes"); ok += 1  # incomplete stamp refused
    assert not _rg(dict(_tn, side_review=None, reassigned_from="ravi-cross-review", reassigned_to="fallback-lane"), "ravi-Reviews-agent", "yes"); ok += 1  # deadline fallback never substitutes
    assert not _rg(dict(_tn, side_review=None, reassigned_from="ravi-cross-review"), "check-review", "yes"); ok += 1  # check-review never substitutes
    assert _rg({"instance_id": "X-noema-R13", "run_kind": "test", "side": "noema"}, "ravi-Production-agent", "no"); ok += 1  # rejection without side stamp stays open
    assert _rg({"instance_id": "P-pool-PROD", "run_kind": "production"}, "Production-agent", "yes"); ok += 1  # production exempt (seals by review only)
    assert not _rg(dict(_tn, target_files=["plans/job_instances/NOPE-A747/submit.md"]), "ravi-Context-agent", "yes"); ok += 1  # A-747 missing target refuses DONE
    assert _rg(dict(_tn, target_files=[__file__]), "ravi-Context-agent", "yes"); ok += 1  # A-747 present targets pass
    assert _rg(dict(_tn, target_files=["plans/job_instances/NOPE-A747/submit.md"]), "ravi-Context-agent", "no"); ok += 1  # A-747 rejection stays open
    # A-1301 plants: cross-yes on image types needs the forbidden-trait line (REG15-R shape)
    def _rge(fm, by, v, ev):
        try: _review_gate(fm, by, v, ev); return True
        except SystemExit: return False
    _img = dict(_tn, type_id="PDF-SEG-IMAGE")
    assert not _rge(_img, "ravi-Context-agent", "yes", "output sampled vs input"); ok += 1  # REG15-R evidence refused
    assert not _rge(dict(_tn, type_id="PDF-PANEL-IMAGE"), "ravi-Context-agent", "yes", "checks rerun, composition kept"); ok += 1
    assert _rge(_img, "ravi-Context-agent", "yes", "sampled 5 claims vs brief blob 18763a19, 0/5 wrong: (1) P3 plate; (2) P4 plate; (3) dials plain; (4) axes labelled; (5) balloons absent; forbidden: readable-icon tiles absent, plain dials kept"); ok += 1  # trait line + sample-5 conjunction (image types are sample-5 too, n-3161)
    assert _rge(_tn, "ravi-Context-agent", "yes", "output sampled vs input"); ok += 1  # non-image yes unaffected
    assert _rge(_img, "ravi-Context-agent", "no", "readable icons present on plate"); ok += 1  # rejection stays open
    assert not _rge(dict(_img, reassigned_from="ravi-cross-review", reassigned_to="any-non-maker"), "ravi-Reviews-agent", "yes", "checks rerun ok"); ok += 1  # fallback cross-yes gated too
    assert _rge(dict(_img, run_kind="production"), "Production-agent", "yes", "output sampled vs input"); ok += 1  # production seal out of A-1301 scope
    # n-3153/n-3161 plants: sample-5 cross-yes needs wrong-count AND cite/blob hex AND enumerated claims
    _s5fm = dict(_tn, type_id="PDF-SEG-CONTEXT",
                 review_method="sample 5 claims from the pack, resolve each cite at its sha; pass only if <=1/5 wrong, with evidence")
    assert not _rge(_s5fm, "ravi-Production-agent", "yes", "Sampled context pack correct"); ok += 1  # REG36-noema thin stamp refused
    assert _rge(_s5fm, "ravi-Production-agent", "yes",
                "sampled 5 claims vs TRANSCRIPT_LOCKED blob 42c28f33 at cited sha 63373b98: P19-P22 balloons verbatim, S6 excluded, standards blob 02ed877b; 0/5 wrong"); ok += 1  # n-3151 detailed stamp passes
    # n-3161 conjunction plants: every single-token / two-leg shape refuses
    for _thin in ("cites resolved", "0/5", "sha checked",
                  "sampled 5 claims, 1/5 wrong",
                  "sampled claims vs segments.json blob 18763a19",
                  "sample-5 claims checked against cited transcript/visual standards, wrong-count 0/5, cites resolved in context_pack.md",
                  "sampled 5 claims vs blob 18763a19, 0/5 wrong"):
        assert not _rge(_s5fm, "ravi-Production-agent", "yes", _thin), _thin; ok += 1
    assert _rge(_s5fm, "ravi-Production-agent", "yes",
                "cross sampled 5 claims from pack vs pinned transcript 42c28f33 segments 18763a19 standards 02ed877b, wrong-count 0/5: (1) Purpose = B088.6/B088.7; (2) S6 index 6 of 6 P23-P25 one beat each; (3) P23 balloon verbatim; (4) P25 hold, no Unit 11 beyond handoff; (5) whole-group claims present"); ok += 1  # n-3160 enumerated shape passes
    assert _rge(_s5fm, "ravi-Production-agent", "yes",
                "Sampled 5 of 10 pack claims vs pinned transcript 42c28f33 / segments 18763a19 / standards 02ed877b: Purpose = B088.6/B088.7/B094.1; S6 index 6 of 6 P23-P25; P23/P24/P25 balloons verbatim; no S5 repeat. Wrong 0/5"); ok += 1  # n-3159 semicolon enumeration passes
    assert not _rge(_s5fm, "ravi-Production-agent", "yes", "checked 20261219, pack correct"); ok += 1  # bare date/number is no cite
    assert _rge(_s5fm, "ravi-Production-agent", "no", "pack wrong"); ok += 1  # rejection stays open
    assert _rge(dict(_s5fm, run_kind="production"), "Production-agent", "yes", "Sampled context pack correct"); ok += 1  # production seal out of scope (A-1301 precedent)
    assert _rge(dict(_tn, type_id="T-FIXTURE", review_method="rerun every deliverable check"), "ravi-Context-agent", "yes", "checks rerun ok"); ok += 1  # non-sample-5 type unaffected
    assert sample5_evidence_refusal(_s5fm, None) is None; ok += 1  # legacy gate-only caller, no evidence arg
    # A-474/A-977 conditional overlay targets: bind only when condition applies
    _spec, _rec, _mask = ("plans/job_instances/NOPE-A977/overlay-spec.json",
                          "plans/job_instances/NOPE-A977/overlay-record.json",
                          "plans/job_instances/NOPE-A977/P1-mask.png")
    _co = dict(_tn, counted_overlays=[], ref_kind="draft_brief", overlay_spec_file=_spec,
               overlay_record_file=_rec, overlay_mask_file=_mask,
               target_files=[__file__, _spec, _rec, _mask])
    assert _rg(_co, "ravi-Context-agent", "yes"); ok += 1  # counted [] + draft_brief: spec/record/mask never produced, DONE passes (REG11-R)
    assert not _rg(dict(_co, counted_overlays=[{"element": "arrow", "count_key": "rig_arrow_count"}]), "ravi-Context-agent", "yes"); ok += 1  # counted non-empty: spec/record bind, missing refuses
    assert not _rg(dict(_co, ref_kind="approved_panel"), "ravi-Context-agent", "yes"); ok += 1  # approved_panel: mask binds even with counted []
    assert _rg(dict(_co, counted_overlays=[{"element": "arrow", "count_key": "rig_arrow_count"}],
                    target_files=[__file__, _mask]), "ravi-Context-agent", "yes"); ok += 1  # draft_brief mask never binds, counted or not
    assert not _rg(dict(_co, counted_overlays=None), "ravi-Context-agent", "yes"); ok += 1  # unproven counted condition fails closed
    assert not _rg(_tr, "Context-agent", "yes"); ok += 1            # own-side lane agent cannot close a test run
    assert not _rg(_tr, "ravi-tldr1900", "yes"); ok += 1            # own lead cannot close its own test run
    assert _rg(_tr, "noema-Reviews-agent", "yes"); ok += 1          # other side's cross-review closes
    # SINGLE-LEAD plants (Hadi 2026-12-19 16:42): independent Ravi stream closes a ravi run
    _sl = dict(_tr, side="ravi", claimed_by="TestB-1655",
               side_review={"by": "TestB-agent", "verdict": "yes", "evidence": "checks 5/5", "at": "2026-12-19T22:01:35+00:00"})
    assert _rg(_sl, "ravi-sprint1703-cross", "yes"); ok += 1        # distinct stream, non-maker: closes
    assert not _rg(_sl, "ravi-TestB-agent", "yes"); ok += 1         # maker lane never closes own run
    assert not _rg(_sl, "TestB-agent", "yes"); ok += 1              # side-review lane is not the cross-review
    assert not _rg(dict(_sl, claimed_by=""), "ravi-sprint1703-cross", "yes"); ok += 1  # unproven maker: independence unprovable
    assert _rg(_tn, "ravi-Context-agent", "yes"); ok += 1           # ravi lane agent cross-reviews noema run
    # REG53 plants (2026-12-19 18:32): bare Ravi-unique lane-agent identities
    # cross-review; maker / side-review / input-producer lanes still refused.
    # Hermetic: the input-producer plant must not read the live instance
    # tree (REG32 claimed_by via cwd-relative INST made this assert pass
    # only from the polish root and fail from plans/). Fake dep id exists
    # nowhere on disk; the reader is the sole source of its maker lane.
    _r53deps = {"REG53-INPUT": {"claimed_by": "TestB-0850"}}.get
    _r53a = dict(_sl, instance_id="PDF-SEG-DRAFT-U9S2-ravi-REG53", claimed_by="Production-1826",
                 side_review={"by": "Production-agent", "verdict": "yes", "evidence": "checks 5/5", "at": "2026-12-19T23:34:04+00:00"},
                 depends_on_instances=["REG53-INPUT"])  # input claimed TestB-0850 (reader above)
    assert _rg(_r53a, "Context-agent", "yes", _r53deps); ok += 1               # bare non-maker Ravi lane: allowed (was other-side refusal)
    assert _rg(_r53a, "ravi-independent-reviewer", "yes", _r53deps); ok += 1   # independent worker stream: allowed
    assert not _rg(_r53a, "Production-agent", "yes", _r53deps); ok += 1        # maker + side-review lane: refused
    assert not _rg(_r53a, "ravi-Production-agent", "yes", _r53deps); ok += 1   # maker lane prefixed: refused
    assert not _rg(_r53a, "TestB-agent", "yes", _r53deps); ok += 1             # input-producer lane (TestB-0850): refused, any cwd
    assert not _rg(_r53a, "ravi-TestB-agent", "yes", _r53deps); ok += 1        # input-producer prefixed: refused
    _r53b = dict(_r53a, instance_id="PDF-SEG-DRAFT-U9S2-noema-REG53", side="noema", claimed_by="Context-1828",
                 side_review={"by": "Context-agent", "verdict": "yes", "evidence": "checks 5/5", "at": "2026-12-19T23:37:17+00:00"},
                 run_by_other_side="ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 1m",
                 paired_makers=["Context", "Production"], depends_on_instances=[])
    assert _rg(_r53b, "TestB-agent", "yes"); ok += 1                 # noema-named Ravi-run copy, bare lane that ran neither: allowed
    assert not _rg(_r53b, "Context-agent", "yes"); ok += 1           # maker/paired lane: refused
    assert not _rg(_r53b, "Production-agent", "yes"); ok += 1        # paired-copy lane: refused
    assert reviewer_side("TestB-agent") == "ravi" and reviewer_side("Execute-agent") == "noema" \
        and reviewer_side("Reviews-agent") == "" and reviewer_side("ravi-Execute-agent") == ""; ok += 1  # attribution table
    assert _rg(_tr, "Context-agent", "no"); ok += 1                 # own-side FAIL path stays open (reject + -R)
    assert not _rg(_tn, "ravi-Context-1942", "yes"); ok += 1        # worker claim id never reviews
    assert not _rg({"instance_id": "P-pool-PROD", "run_kind": "production"}, "Production-1913", "yes"); ok += 1  # worker never seals production
    assert _rg({"instance_id": "P-pool-PROD", "run_kind": "production"}, "Production-agent", "yes"); ok += 1    # side chat seals production
    # GAPS-0036 by-vocabulary plants (C137/A-76): bare ids refused on no/production, real vocab passes
    _pp = {"type_id": "T-FIXTURE", "instance_id": "P-pool-PROD", "run_kind": "production"}
    for _bad in ("main", "main-1805s", "Context", "queueR311", "tldr1222", "watchdog0643", ""):
        assert not _rg(_pp, _bad, "yes") and not _rg(_tr, _bad, "no"); ok += 1  # unattributable stamp refused
    assert not _rg(_pp, "check-review", "yes"); ok += 1                     # check-review needs a recorded reassignment
    assert _rg(dict(_pp, reassigned_from="noema-cross-review"), "check-review", "yes"); ok += 1
    for _good in ("ravi", "noema-queueR199", "ravi-tldr2156", "Noema-wake0145", "Reviews-agent"):
        assert _rg(_pp, _good, "yes"); ok += 1                              # census vocabulary still seals
    assert _rg(_tr, "noema-xreview-queueR177", "no"); ok += 1               # cross-side FAIL stamp passes
    # GAPS-0536 paired-maker plants (C278/D64): claim-deadline round, maker/paired lanes refused at stamp
    _os = {"type_id": "T-FIXTURE", "instance_id": "X-noema-R1", "run_kind": "test", "side": "noema", "claimed_by": "Production-0116",
           "side_review": dict(_sr_yes, by="TestB-agent"),  # not Context: Context reviewer must test paired_makers, not the side-review-lane bar
           "run_by_other_side": "ravi-Production after 54m claim deadline", "paired_makers": ["Production", "Context"]}
    assert not _rg(_os, "ravi-Production-agent", "yes"); ok += 1            # maker lane cannot close its other-side run
    assert not _rg(_os, "ravi-Context-agent", "yes"); ok += 1               # lane that ran the paired copy cannot either
    assert not _rg(_os, "ravi-Production-agent", "no"); ok += 1             # nor reject it: no independent verdict from a maker
    assert _rg(_os, "ravi-Reviews-agent", "yes"); ok += 1                   # lane that ran neither copy reviews normally
    assert _rg(dict(_os, paired_makers=[]), "ravi-Context-agent", "yes"); ok += 1  # no paired list: only maker lane barred
    assert not _rg(dict(_os, paired_makers=[]), "ravi-Production-agent", "yes"); ok += 1  # claimed_by lane barred even unlisted
    assert _rg({k: v for k, v in _os.items() if k not in ("run_by_other_side", "paired_makers")}, "ravi-Context-agent", "yes"); ok += 1  # normal cross-review untouched (non-maker lane; maker lane barred always)
    assert paired_maker_refusal(_os, "check-review") is None; ok += 1      # deterministic check identity is not a maker lane
    # MAIN-2022l review-claim plants (C110/C194): live/expired/bad claims
    _t0 = dt.datetime(2026, 12, 16, 20, 0, tzinfo=dt.timezone.utc)
    assert REVIEW_CLAIM_TTL_MIN == 30; ok += 1  # A-87 plant: sourced TTL (n-2318/r-1349), change needs a new source
    _rc = {"review_claim": {"by": "Production-agent", "at": iso(_t0), "expires": iso(_t0 + dt.timedelta(minutes=REVIEW_CLAIM_TTL_MIN))}}
    assert _live_review_claim(_rc, at=_t0 + dt.timedelta(minutes=REVIEW_CLAIM_TTL_MIN - 1))["by"] == "Production-agent"; ok += 1  # live inside TTL
    assert _live_review_claim(_rc, at=_t0 + dt.timedelta(minutes=REVIEW_CLAIM_TTL_MIN + 1)) is None; ok += 1                      # expired -> takeover allowed
    assert _live_review_claim({"review_claim": {"by": "x", "expires": "garbage"}}, at=_t0) is None; ok += 1  # bad claim never blocks
    assert _live_review_claim({}, at=_t0) is None; ok += 1                                                  # no claim, no block
    # MINT-0005 planted: mint auto-commit file set = instance + every sidecar + fill under plans/; fill outside plans/ excluded;
    # CLI --no-commit flag exists; mint() itself never commits (selftest mints above queued nothing)
    _t5, _i5, _c5 = TYPES, INST, os.getcwd(); _d5 = tempfile.mkdtemp(); os.chdir(_d5)
    TYPES, INST = "plans/job_types", "plans/job_instances"
    os.makedirs("plans/job_instances/X-1.files/sub"); open("plans/job_instances/X-1.md", "w").write("---\n---\n")
    open("plans/job_instances/X-1.files/a.txt", "w").write("a"); open("plans/job_instances/X-1.files/sub/b.txt", "w").write("b")
    os.makedirs("plans/fills"); open("plans/fills/X-1.json", "w").write("{}"); open("outside.json", "w").write("{}")
    _mf = mint_files("X-1", "plans/fills/X-1.json")
    assert _mf == ["plans/job_instances/X-1.md", "plans/job_instances/X-1.files/a.txt", "plans/job_instances/X-1.files/sub/b.txt", "plans/fills/X-1.json"], _mf; ok += 1
    assert mint_files("X-1", os.path.abspath("outside.json")) == _mf[:3]; ok += 1
    assert mint_files("X-1") == _mf[:3]; ok += 1
    os.chdir(_c5); TYPES, INST = _t5, _i5; shutil.rmtree(_d5)
    assert "--no-commit" in open(os.path.abspath(__file__)).read() and "mint_commit(" not in mint.__code__.co_names; ok += 1
    # ENG-COMMIT planted: lifecycle-changing CLI commands queue one commit with exactly the changed/new instance files
    _d6 = tempfile.mkdtemp(); _sa = {_os_p(_d6, "A.md"): "1", _os_p(_d6, "B.md"): "2"}
    for _p6, _v6 in _sa.items(): open(_p6, "w").write(_v6)
    _b6 = inst_snapshot(_d6)
    open(_os_p(_d6, "B.md"), "w").write("2-claimable"); open(_os_p(_d6, "C.md"), "w").write("new -R")
    open(_os_p(_d6, "A.md"), "w").write("1")                                   # rewritten, same content
    open(_os_p(_d6, "notes.txt"), "w").write("x")                              # not an instance
    # REVFALLBACK-0034 planted (Hadi 00:33): deadline-reassigned test run open to any non-maker lane
    _deps = {"UP-1": {"claimed_by": "Execute-2300"}}
    _rf = {"type_id": "T-FIXTURE", "instance_id": "RF-ravi-R1", "claimed_by": "TestB-2346", "depends_on_instances": ["UP-1"],
           "run_kind": "test", "side": "ravi", "side_review": _sr_yes, "reassigned_from": "noema-cross-review", "reassigned_to": "any-non-maker"}
    assert fallback_refusal(_rf, "TestB-agent", reader=_deps.get) == "reviewer lane testb is the maker lane"; ok += 1     # maker refused
    assert "produced this run's inputs" in fallback_refusal(_rf, "ravi-Execute-agent", reader=_deps.get); ok += 1        # input producer refused
    assert fallback_refusal(_rf, "Context-agent", reader=_deps.get) is None; ok += 1                                      # own-side non-maker allowed
    assert _lane_tok("noema-reviews-agent") == "reviews" and _lane_tok("Context-0011") == "context"; ok += 1
    _g = dict(_rf); _g["depends_on_instances"] = []
    _review_gate(_g, "Context-agent", "yes"); ok += 1                                                                    # after deadline+reassignment: allowed
    _pre = {k: v for k, v in _g.items() if not k.startswith("reassigned")}
    try:
        _review_gate(_pre, "Context-agent", "yes"); raise AssertionError("own-side stamped before deadline")
    except SystemExit: ok += 1                                                                                            # before deadline: refused
    try:
        _review_gate(dict(_g, claimed_by="Context-2350"), "Context-agent", "yes"); raise AssertionError("maker lane stamped")
    except SystemExit: ok += 1                                                                                            # gate refuses maker lane too
    _old = dict(_g, reassigned_to="fallback-lane"); _review_gate(_old, "Reviews-agent", "yes"); ok += 1                   # 22:08 target still honoured
    assert snapshot_changed(_b6, inst_snapshot(_d6)) == [_os_p(_d6, "B.md"), _os_p(_d6, "C.md")]; ok += 1
    _calls = []
    class _R:  # fake jobcommit runner
        def __init__(s_, rc): s_.returncode, s_.stdout, s_.stderr = rc, "queued", ""
    assert eng_commit("readiness", [], runner=lambda *a_, **k_: _calls.append(a_) or _R(0)) == 0 and not _calls; ok += 1  # nothing changed -> no commit
    assert eng_commit("readiness", [_os_p(_d6, "B.md")], runner=lambda c, **k_: _calls.append(c) or _R(0), stamp="000500") == 0; ok += 1
    assert _calls[-1][2] == "ENG-readiness-000500" and _calls[-1][4:6] == ["--files", _os_p(_d6, "B.md")]; ok += 1
    assert eng_commit("review", ["x.md"], runner=lambda c, **k_: _R(4), stamp="1") == 0; ok += 1        # duplicate id = already queued
    assert eng_commit("review", ["x.md"], runner=lambda c, **k_: _R(33), stamp="2") == 33; ok += 1      # queue failure surfaces
    assert eng_author([], env={"SZ_AUTHOR": "noema"}) == "noema" and eng_author([], env={"SZ_AUTHOR": "bob"}) == "ravi"; ok += 1
    # GAPS-0836 C410 step stamps: engine stamp, seal validates, absence marked
    _ss = {"claimed_at": "2026-12-17T10:00:00+00:00",
           "step_stamps": [{"step": "read", "at": "2026-12-17T10:01:00+00:00"},
                           {"step": "build", "at": "2026-12-17T10:03:00+00:00"}]}
    assert step_stamp_errs(_ss, at=parse_t("2026-12-17T10:05:00+00:00")) == []; ok += 1
    for _bad in ({"step_stamps": []},
                 {"step_stamps": [{"at": "2026-12-17T10:01:00+00:00"}]},
                 {"step_stamps": [{"step": "x", "at": "soon"}]},
                 {"claimed_at": "2026-12-17T10:00:00+00:00",
                  "step_stamps": [{"step": "x", "at": "2026-12-17T09:00:00+00:00"}]},
                 {"step_stamps": [{"step": "a", "at": "2026-12-17T10:03:00+00:00"},
                                  {"step": "b", "at": "2026-12-17T10:01:00+00:00"}]},
                 {"step_stamps": [{"step": "x", "at": "2026-12-18T10:01:00+00:00"}]}):
        assert step_stamp_errs(_bad, at=parse_t("2026-12-17T10:05:00+00:00")); ok += 1
    assert "step" in ENG_COMMIT_CMDS; ok += 1
    assert set(ENG_COMMIT_CMDS) >= {"readiness", "claim", "state", "seal", "review", "reactivate", "unkill", "kill-scan", "invalidate"}; ok += 1
    shutil.rmtree(_d6)
    # ENGPIN planted: seal commit carries outputs; queue refusal / missing render restores pre-seal state
    import pinned_checks as _pc
    assert _pc.selftest(); ok += 1
    # own temp root: the main block restored cwd/INST to the caller's tree above
    _ecwd, _einst = os.getcwd(), INST
    _ed = tempfile.mkdtemp(); os.chdir(_ed); INST = os.path.join(_ed, "plans", "job_instances")
    _od = os.path.join("plans", "job_instances", "ENGPIN1"); os.makedirs(_od, exist_ok=True)
    open(os.path.join(_od, "checklist.json"), "w").write("{}")
    for _i in (1, 2): open(os.path.join(_od, f"render-{_i}.png"), "wb").write(b"\x89PNG" + bytes(20))
    _efm = {"instance_id": "ENGPIN1", "type_id": "T-FILL", "lifecycle": "CLAIMED", "claimed_by": "TestB-0001", "kind": "atomic", "children": [],
            "claimed_at": iso(now()), "deliverables": [
                {"kind": "checklist", "path": "plans/job_instances/ENGPIN1/checklist.json", "check": "true"},
                {"kind": "render_set", "path": "plans/job_instances/ENGPIN1/render", "check": "true"}]}
    write(inst_path("ENGPIN1"), dict(_efm), "# body\n"); _eb = open(inst_path("ENGPIN1"), "rb").read()
    _seen = []
    try:
        cli_seal("ENGPIN1", "plans/job_instances/ENGPIN1/checklist.json", runner=lambda c, **k_: _seen.append(c) or _R(33))
        raise AssertionError("seal survived a queue refusal")
    except SystemExit: ok += 1                                                                            # queue refused -> refused
    assert open(inst_path("ENGPIN1"), "rb").read() == _eb and read(inst_path("ENGPIN1"))[0]["lifecycle"] == "CLAIMED"; ok += 1  # restored
    assert "plans/job_instances/ENGPIN1/render-2.png" in _seen[-1]; ok += 1                                # renders were in the manifest
    _seen.clear(); cli_seal("ENGPIN1", "plans/job_instances/ENGPIN1/checklist.json", runner=lambda c, **k_: _seen.append(c) or _R(0))
    assert read(inst_path("ENGPIN1"))[0]["lifecycle"] == "SUBMITTED" and "plans/job_instances/ENGPIN1/render-1.png" in _seen[-1] \
        and "plans/job_instances/ENGPIN1/checklist.json" in _seen[-1]; ok += 1                             # sealed with outputs queued
    write(inst_path("ENGPIN2"), dict(_efm, instance_id="ENGPIN2", deliverables=[
        {"kind": "render_set", "path": "plans/job_instances/ENGPIN2/render", "check": "true"}]), "# body\n")
    try:
        cli_seal("ENGPIN2", "x", runner=lambda c, **k_: _R(0)); raise AssertionError("sealed with no renders")
    except SystemExit: ok += 1                                                                            # the LEGIBILITY-U8 fault refused
    assert read(inst_path("ENGPIN2"))[0]["lifecycle"] == "CLAIMED"; ok += 1
    # ADJUDICATE-0857 planted: fallback DONE contradicted by rerun checks -> REJECTED, gated every way
    def _adj_fm(iid, check, **kw):
        fm = {"instance_id": iid, "type_id": "T-FILL", "lifecycle": "DONE", "run_kind": "test", "side": "ravi", "kind": "atomic", "children": [],
              "claimed_by": "Context-0021", "done_at": iso(now()), "reviewed_at": iso(now()), "review_wait_minutes": 181.2,
              "reviewed_by_fallback": "testb after 181m deadline", "reassigned_from": "noema-cross-review",
              "reassigned_to": "fallback-lane", "source": [], "history": ["x IN_REVIEW->DONE"],
              "review": {"by": "TestB-agent", "verdict": "yes", "evidence": "fallback yes", "at": iso(now())},
              "deliverables": [{"kind": "tldr", "path": "x.md", "check": check}]}
        fm.update(kw)
        try: write(inst_path(iid), fm, "# body\n")
        except SystemExit: open(inst_path(iid), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n# body\n")  # messy fixture review() must read+refuse (GAPS-0336)
        return fm
    _adj_fm("ADJ1", "false")
    ok += expect_fail(move, dict(read(inst_path("ADJ1"))[0]), "REJECTED")                     # plain state DONE->REJECTED refused
    ok += expect_fail(review, "ADJ1", "ravi-adjudication", "yes", "second yes stamp")        # DONE yes restamp refused
    ok += expect_fail(review, "ADJ1", "Context-0021", "no", "maker adjudicates own run")     # maker refused
    ok += expect_fail(review, "ADJ1", "Context-agent", "no", "maker lane adjudicates")       # maker lane refused
    ok += expect_fail(review, "ADJ1", "TestB-agent", "no", "prior stamper flips own stamp")  # prior stamper refused
    ok += expect_fail(review, "ADJ1", "ravi-TestB-agent", "no", "prior stamper lane flips")  # prior stamper lane refused
    ok += expect_fail(review, "ADJ1", "check-review", "no", "deterministic identity adjudicates")
    assert read(inst_path("ADJ1"))[0]["lifecycle"] == "DONE"; ok += 1                        # refusals mutate nothing
    _adj_out = review("ADJ1", "ravi-adjudication", "no", "checks rerun 0/1 exit 1, fallback yes contradicted")
    _adj = read(inst_path("ADJ1"))[0]
    assert _adj["lifecycle"] == "REJECTED" and _adj["review"]["verdict"] == "no" and "no redo minted" in _adj_out; ok += 1
    assert _adj["adjudication"]["prior_review"]["by"] == "TestB-agent" and _adj["adjudication"]["check_lines"] == ["check tldr exit 1"]; ok += 1  # prior stamp + rerun evidence preserved
    assert _adj["review_wait_minutes"] == 181.2 and any("DONE->REJECTED" in h for h in _adj["history"]); ok += 1  # original wait kept, history named
    assert not os.path.exists(inst_path("ADJ1-R")); ok += 1                                   # no obsolete redo minted
    _adj_fm("ADJ2", "true")
    ok += expect_fail(review, "ADJ2", "ravi-adjudication", "no", "green checks, opinion only")  # checks green: DONE stands
    assert read(inst_path("ADJ2"))[0]["lifecycle"] == "DONE"; ok += 1
    _adj_fm("ADJ3", "false", reviewed_by_fallback="")
    ok += expect_fail(review, "ADJ3", "ravi-adjudication", "no", "non-fallback DONE, checks fail")  # cross-review DONE not adjudicable here
    _adj_fm("ADJ4", "true", source=[{"path": "plans/nope.md", "sha": "a" * 40}])
    ok += expect_fail(review, "ADJ4", "ravi-adjudication", "no", "unresolved pin only, check green")  # unresolved pin alone never flips
    _adj_fm("ADJ5", "false", run_kind="production")
    ok += expect_fail(review, "ADJ5", "ravi-adjudication", "no", "production DONE owes redo design")  # production scope refused
    # QUEUEDCIT-0305 planted: no-rejection on queued citation refused; premature rejection adjudicated once landed+green
    _qroot = os.path.dirname(os.path.abspath(INST))
    os.makedirs(os.path.join(_qroot, "context", "gitq"), exist_ok=True)
    os.makedirs(os.path.join(_qroot, "jobs", "ledger"), exist_ok=True)
    open(os.path.join(_qroot, "context", "gitq", "QUEUE.jsonl"), "w").write('{"job_id": "TLDR-Q1"}\n')
    _adj_fm("ADJ6", "true", lifecycle="IN_REVIEW", side="noema", claimed_by="Learning-0001",
            reviewed_by_fallback="", reassigned_from="", reassigned_to="",
            review={})
    ok += expect_fail(review, "ADJ6", "ravi-Context-agent", "no", "resp_bind --landed exit1 cite nonexistent TLDR-Q1")  # queued citation: wait/recheck
    assert read(inst_path("ADJ6"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # refusal mutates nothing
    _adj_fm("ADJ7", "true", lifecycle="REJECTED", side="noema", claimed_by="Learning-0001",
            side_review={"by": "Forward-agent", "verdict": "yes", "evidence": "own checks ok", "at": iso(now())},
            reviewed_by_fallback="", reassigned_from="", reassigned_to="",
            review={"by": "ravi-Context-agent", "verdict": "no", "evidence": "resp_bind --landed exit1 cite nonexistent TLDR-Q1", "at": iso(now())})
    ok += expect_fail(review, "ADJ7", "ravi-adjudication", "yes", "still queued, not landed")  # queued != landed: REJECTED stands
    open(os.path.join(_qroot, "jobs", "ledger", "20261218-030047.json"), "w").write('{"job_id": "TLDR-Q1"}\n')
    ok += expect_fail(review, "ADJ7", "ravi-Context-agent", "yes", "prior stamper flips own rejection")  # independent adjudicator
    _adj7 = review("ADJ7", "ravi-adjudication", "yes", "TLDR-Q1 landed ledger, resp_bind --landed exit0, checks green")
    _a7 = read(inst_path("ADJ7"))[0]
    assert _a7["lifecycle"] == "DONE" and _a7["adjudication"]["landed_citations"] == ["TLDR-Q1"] and "REJECTED->DONE" in _adj7; ok += 1  # premature rejection overturned, prior preserved
    os.chdir(_ecwd); INST = _einst; shutil.rmtree(_ed)
    # ENGFIX2-1528 fix 6: one *_sha hash-form rule (mint + C54); counted-bind binds standards_sha as sha256
    assert s256_keys({"deliverables": [{"check": "python3 plans/core/jobs/asset_checks.py counted-bind plans/job_instances/<instance_id>.md <provenance_file> --standards <standards_file>"}]}) == {"standards_sha"}; ok += 1
    assert s256_keys({"deliverables": [{"check": "python3 plans/core/jobs/pdf_checks.py context <context_pack> --unit <scope.unit>"}]}) == set(); ok += 1
    assert s256_keys({"deliverables": [{"check": "test \"$(sha256sum < <pdf_file> | cut -c1-64)\" = <pdf_sha>"}]}) == {"pdf_sha"}; ok += 1
    assert s256_keys({"deliverables": [{"check": "python3 plans/core/jobs/plan_check.py <asset_plan> --expect-transcript-sha <transcript_sha>"}]}) == {"transcript_sha"}; ok += 1  # ASSET-PLAN R23 C54 whole pair
    # UNBLOCK-2210: mint audit gate + self-id gate planted cases
    assert self_id_refusals("OPS-LANE-RESPOND-ravi-R11", {"type_id": "OPS-LANE-RESPOND", "deliverables": [{"path": "plans/hq/lane_wakeup/Forward/TEST-OPS-LANE-RESPOND-ravi-R8-resp.md"}]}); ok += 1
    assert not self_id_refusals("OPS-LANE-RESPOND-ravi-R11", {"type_id": "OPS-LANE-RESPOND", "deliverables": [{"path": "plans/hq/lane_wakeup/Forward/TEST-OPS-LANE-RESPOND-ravi-R11-resp.md", "check": "test -f plans/hq/lane_wakeup/Forward/OPS-LANE-WAKEUP-ravi-R9.md"}]}); ok += 1
    assert self_id_refusals("PDF-LEGIBILITY-U12-ravi-R31", {"type_id": "PDF-LEGIBILITY", "target_files": ["plans/job_instances/PDF-LEGIBILITY-U12-ravi-R25/verdict.json"]}); ok += 1
    import mint_critique as _mcu
    _ut = _mcu.PDF_TYPES[0]
    _ue = mint_audit_refusals("X-ravi-R1", {"type_id": _ut, "run_kind": "test", "side": "ravi", "lifecycle": "HELD", "held_on": "", "source": [{"path": "a.md"}], "depends_on_instances": ["NO-SUCH-INSTANCE-ZZ"]})
    assert any(e.startswith("C46") for e in _ue) and any(e.startswith("C2") for e in _ue), _ue; ok += 1
    assert mint_audit_refusals("X-ravi-R1", {"type_id": _ut, "run_kind": "production"}) == []; ok += 1
    shutil.rmtree(d); print(f"selftest PASS {ok}/{ok}")

def _os_p(*a): return os.path.join(*a)

def quoting_selftest(d, base):
    """planted cases for quote-aware substitution: each minted check is RUN with bash; correct records exit 0,
    planted bad records exit non-zero, and no value can break out of its quotes."""
    import subprocess
    ok = 0
    def run(c): return subprocess.run(["bash", "-c", c], cwd=d, capture_output=True, text=True).returncode
    def mint_q(iid, checks, resolve, declared=None, fill_extra=None):
        fm = {"type_id": "T-Q" + iid, "kind": "atomic", "children": [], "version": 1, "estimated_minutes": 5,
              "deliverables": [{"kind": "file", "path": "r.json", "check": c} for c in checks]}
        if declared: fm["instance_fill"] = declared
        write(os.path.join(TYPES, "json", f"T-Q{iid}.md"), fm, "# body\n")
        mint(f"T-Q{iid}", dict(base, instance_id=iid, resolve=resolve, **(fill_extra or {})))
        return [x["check"] for x in read(inst_path(iid))[0]["deliverables"]]
    def rec(name, obj):
        with open(os.path.join(d, name), "w") as f: json.dump(obj, f)
    have_jq = shutil.which("jq") is not None
    # 1 list token in jq --argjson (REV-SAMPLE shape): compact JSON, shell-quoted
    rec("s_ok.json", {"samples": [{"id": "B059.1"}, {"id": "B057"}], "agree": 2}); rec("s_bad.json", {"samples": [{"id": "B057"}], "agree": 2})
    c = mint_q("Q1", ["jq -e --argjson ids <sample_ids> '([.samples[].id]|sort)==($ids|sort)' <sample_record>"],
               {"sample_ids": ["B057", "B059.1"], "sample_record": "s_ok.json"})[0]
    assert """'["B057","B059.1"]'""" in c, c; ok += 1
    if have_jq:
        assert run(c) == 0 and run(c.replace("s_ok.json", "s_bad.json")) != 0; ok += 1
    # 2 apostrophe text, unquoted token (BEAT-TEXT-FILL shape)
    line = "So let's choose a different three."
    rec("t_ok.json", {"t": line}); rec("t_bad.json", {"t": "So let us choose a different three."})
    c = mint_q("Q2", ["jq -e --arg text <transcript_text> '.t==$text' <rec>"], {"transcript_text": line, "rec": "t_ok.json"})[0]
    assert shlex.split(c) == ["jq", "-e", "--arg", "text", line, ".t==$text", "t_ok.json"], c; ok += 1   # one shell word, exact
    if have_jq:
        assert run(c) == 0 and run(c.replace("t_ok.json", "t_bad.json")) != 0; ok += 1
    # 3 JSON array inside a single-quoted jq program
    rec("a_ok.json", {"ids": ["/unit/beats/3", "/unit/beats/4"]}); rec("a_bad.json", {"ids": ["/unit/beats/3"]})
    c = mint_q("Q3", ["jq -e '.ids==<paths>' <rec>"], {"paths": ["/unit/beats/3", "/unit/beats/4"], "rec": "a_ok.json"})[0]
    assert """'.ids==["/unit/beats/3","/unit/beats/4"]'""" in c, c; ok += 1
    if have_jq:
        assert run(c) == 0 and run(c.replace("a_ok.json", "a_bad.json")) != 0; ok += 1
    # 4 newline text, unquoted: sidecar + "$(cat path)" keeps the exact value
    two = "line one\nline two"
    with open(os.path.join(d, "n_ok.txt"), "w") as f: f.write(two)
    with open(os.path.join(d, "n_bad.txt"), "w") as f: f.write("line one")
    c = mint_q("Q4", ["printf %s <body> | cmp -s - <rec>"], {"body": two, "rec": "n_ok.txt"})[0]
    side = os.path.join(INST, "Q4.files", "body.txt")
    assert '"$(cat ' in c and os.path.exists(side) and open(side).read() == two; ok += 1
    assert run(c.replace(INST, os.path.abspath(INST))) == 0 and run(c.replace(INST, os.path.abspath(INST)).replace("n_ok.txt", "n_bad.txt")) != 0; ok += 1
    # 5 tokens already in quotes: "..." context and a jq string literal inside '...'
    tricky = 'it\'s "x" $HOME `id` \\ end'
    with open(os.path.join(d, "q_ok.txt"), "w") as f: f.write(tricky)
    rec("j_ok.json", {"name": tricky}); rec("j_bad.json", {"name": "it's"})
    c1, c2 = mint_q("Q5", ['printf %s "<label>" | cmp -s - <rec>', "jq -e '.name==\"<label>\"' <jrec>"],
                    {"label": tricky, "rec": "q_ok.txt", "jrec": "j_ok.json"})
    assert run(c1) == 0 and run(c1.replace("q_ok.txt", "n_bad.txt")) != 0; ok += 1
    if have_jq:
        assert run(c2) == 0 and run(c2.replace("j_ok.json", "j_bad.json")) != 0; ok += 1
    # 6 <token>@file -> sidecar path
    c = mint_q("Q6", ["cmp -s <body>@file <rec>"], {"body": tricky, "rec": "q_ok.txt"})[0]
    assert "Q6.files/body.txt" in c and run(c.replace(INST, os.path.abspath(INST))) == 0; ok += 1
    # 7 long single-line text (> LONG_TEXT) unquoted -> sidecar, same value
    long = "word " * 60
    with open(os.path.join(d, "l_ok.txt"), "w") as f: f.write(long)
    c = mint_q("Q7", ["printf %s <t> | cmp -s - <rec>"], {"t": long, "rec": "l_ok.txt"})[0]
    assert '"$(cat ' in c and run(c.replace(INST, os.path.abspath(INST))) == 0; ok += 1
    # 8 injection: a value can never run as a command
    pw = os.path.join(d, "pwned")
    c = mint_q("Q8", ["test -n <v>", "test -n \"<v>\"", "jq -n '\"<v>\"|length>0'"], {"v": f"x; touch {pw}; '$(touch {pw})' \"`touch {pw}`\""})
    for x in c: run(x)
    assert not os.path.exists(pw); ok += 1
    # 9 declared instance_fill fields resolve without duplication into fill.resolve
    c = mint_q("Q9", ["jq -e --argjson ids <sample_ids> '([.samples[].id]|sort)==($ids|sort)' <sample_record>"],
               {"sample_record": "s_ok.json"}, declared=["sample_ids"], fill_extra={"sample_ids": ["B057", "B059.1"]})[0]
    assert """'["B057","B059.1"]'""" in c; ok += 1
    # 10 failed mint leaves no sidecar
    try: mint_q("Q10", ["printf %s <body> | cmp -s - <missing_token>"], {"body": two})
    except SystemExit: ok += 1
    assert not os.path.exists(os.path.join(INST, "Q10.files")); ok += 1
    # 11 jq comparison operators are not placeholders (PDF-SEG-DRAFT job-3 mint, queueR86)
    rec("c_ok.json", {"panels": [{"balloons": [1]}]})
    c = mint_q("Q11", ["jq -e --argjson maxp <max_panels> '(.panels|length)<=$maxp and ([.panels[]|select((.balloons|length)>2)]|length)==0' <rec>"],
               {"max_panels": 2, "rec": "c_ok.json"})[0]
    assert "<=$maxp" in c and run(c) == 0; ok += 1
    # 12 <scope.unit>/<scope.segment> resolve from mint scope (PDF-SEG-CONTEXT job-2, r-904)
    c = mint_q("Q12", ["test <scope.unit> = unit-06 && test <scope.segment> = S1"], {},
               fill_extra={"scope": {"unit": "unit-06", "segment": "S1"}})[0]
    assert "<scope" not in c and run(c) == 0; ok += 1
    # 13 unresolved dotted token refuses mint instead of surviving verbatim
    try: mint_q("Q13", ["test -n <scope.beat>"], {}, fill_extra={"scope": {"unit": "unit-06"}})
    except SystemExit: ok += 1
    # 14 MAIN-1219: 64-hex *_sha bound by a sha256sum check mints; unbound 64-hex still refuses (watchdog1203 kept)
    h64 = "a" * 64
    c = mint_q("Q14", ["test \"$(sha256sum <f> | cut -d' ' -f1)\" = \"<pdf_sha>\""], {"f": "s_ok.json", "pdf_sha": h64})[0]
    assert h64 in c; ok += 1
    try: mint_q("Q15", ["test <pdf_sha> = x"], {"pdf_sha": h64}); raise AssertionError("Q15 minted")
    except SystemExit: ok += 1
    # 16 SLOT3-1335: 64-hex *_sha bound through pdf_fresh_check.py mints (FRESH-CHECK v9)
    c = mint_q("Q16", ["python3 plans/core/jobs/pdf_fresh_check.py blind x.md --transcript-sha <transcript_sha>"],
               {"transcript_sha": h64})[0]
    assert h64 in c; ok += 1
    # 17 A-307: 64-hex *_sha bound through pdf_raise10_check.py mints (RAISE10 R5)
    c = mint_q("Q17", ["python3 plans/core/jobs/pdf_raise10_check.py score --source-sha <source_sha>"],
               {"source_sha": h64})[0]
    assert h64 in c; ok += 1
    # 18 S1MINT-1555: 64-hex before_sha bound through pdf_checks apply-diff mints (PDF-APPLY)
    c = mint_q("Q18", ["python3 plans/core/jobs/pdf_checks.py apply-diff <f> --before-sha <before_sha> --item X"],
               {"f": "s_ok.json", "before_sha": h64})[0]
    assert h64 in c; ok += 1
    try: mint_q("Q19", ["python3 plans/core/jobs/pdf_checks.py scene-lines <f> --before-sha <before_sha>"],
                {"f": "s_ok.json", "before_sha": h64}); raise AssertionError("Q19 minted")
    except SystemExit: ok += 1
    # 19 sprint1642: 64-hex *_sha named as record-sha-full key mints (PANEL-IMAGE
    # composition_ref_sha, n-2986); a different unbound 64-hex *_sha still refuses
    mint_q("Q20", ["python3 plans/core/jobs/asset_checks.py record-sha-full <rec> composition_ref_sha <f>"],
           {"rec": "s_ok.json", "f": "s_ok.json"}, fill_extra={"composition_ref_sha": h64})
    assert read(inst_path("Q20"))[0]["composition_ref_sha"] == h64; ok += 1
    try: mint_q("Q21", ["python3 plans/core/jobs/asset_checks.py record-sha-full <rec> plate_sha <f>"],
                {"rec": "s_ok.json", "f": "s_ok.json", "composition_ref_sha": h64}); raise AssertionError("Q21 minted")
    except SystemExit: ok += 1
    return ok

def main():
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("mint"); x.add_argument("type"); x.add_argument("--fill", required=True)
    x.add_argument("--no-commit", action="store_true", help="MINT-0005: skip the auto-queued jobcommit (selftests only)")
    x.add_argument("--same-input-reason", default="",
                   help="C143: deliberate rerun of the previous round's input; reason is stamped on the instance")
    s.add_parser("readiness")
    x = s.add_parser("list"); x.add_argument("--lane"); x.add_argument("--state"); x.add_argument("--tag")
    x = s.add_parser("next"); x.add_argument("--lane", required=True); x.add_argument("--tags")
    x = s.add_parser("claim"); x.add_argument("instance"); x.add_argument("--by", required=True)
    x = s.add_parser("state"); x.add_argument("instance"); x.add_argument("new"); x.add_argument("--note", default="")
    x = s.add_parser("check"); x.add_argument("instance"); x.add_argument("--changed", required=True); x.add_argument("--before-dir"); x.add_argument("--after-dir")
    x = s.add_parser("seal"); x.add_argument("instance"); x.add_argument("--output", required=True); x.add_argument("--by", default=None, help="sealing actor; must equal claimed_by while the claim is fresh (A-556)")
    x = s.add_parser("step"); x.add_argument("instance"); x.add_argument("label")
    x = s.add_parser("run-checks", help="ENGPIN: rerun deliverable checks against the PINNED sources")
    x.add_argument("instance"); x.add_argument("--live", action="store_true", help="read the working tree instead of the pins (named in output)")
    x = s.add_parser("review"); x.add_argument("instance"); x.add_argument("--by", required=True); x.add_argument("--verdict", choices=["yes", "no"], required=True); x.add_argument("--evidence", required=True); x.add_argument("--hold", default="")
    x = s.add_parser("review-claim"); x.add_argument("instance"); x.add_argument("--by", required=True)
    x = s.add_parser("kill-scan"); x.add_argument("--now"); x.add_argument("--side", choices=["ravi", "noema"])
    x = s.add_parser("reactivate"); x.add_argument("instance"); x.add_argument("--change", required=True)
    x = s.add_parser("unkill"); x.add_argument("instance"); x.add_argument("--note", required=True)
    x = s.add_parser("invalidate"); x.add_argument("instance"); x.add_argument("--reason", required=True)
    x = s.add_parser("cancel"); x.add_argument("instance"); x.add_argument("--reason", required=True)
    x = s.add_parser("critique"); x.add_argument("instance"); x.add_argument("--pass", dest="n", type=int, required=True)
    x.add_argument("--by", required=True); x.add_argument("--note", required=True); x.add_argument("--side", default="", choices=["", "ravi", "noema"])
    x.add_argument("--verdict", default="clean", choices=["clean", "fixed", "flagged"]); x.add_argument("--fix", action="append")
    x = s.add_parser("children"); x.add_argument("instance"); x.add_argument("--all-done", action="store_true")
    x.add_argument("--expect-types", default="",
                   help="comma list: each type must have a DONE/LANDED/CONDENSED child (Noema UNIT-PDF r1)")
    s.add_parser("selftest")
    for _c in ENG_COMMIT_CMDS:   # ENG-COMMIT opt-out, selftests only
        s.choices[_c].add_argument("--no-commit", action="store_true", help="ENG-COMMIT: skip the auto-queued jobcommit (selftests only)")
    a = ap.parse_args()
    if a.cmd != "selftest":
        for _k in ("fill", "output", "before_dir", "after_dir"):  # keep caller-relative paths valid across the chdir
            if getattr(a, _k, None): setattr(a, _k, os.path.abspath(getattr(a, _k)))
    if a.cmd == "seal" and not a.no_commit and not os.environ.get("SZ_MINT_NO_COMMIT"):
        ensure_root(); print(cli_seal(a.instance, a.output, by=a.by)); return   # ENGPIN: outputs ride the seal commit
    if a.cmd in ENG_COMMIT_CMDS and not a.no_commit and not os.environ.get("SZ_MINT_NO_COMMIT"):
        ensure_root(); _before = inst_snapshot(); _rc = 0
        try:
            _run(a)
        finally:
            _changed = snapshot_changed(_before, inst_snapshot())
            _rc = eng_commit(a.cmd, _changed)
        if _rc: sys.exit(_rc)
        return
    _run(a)

def _run(a):
    if a.cmd != "selftest":
        for _k in ("fill", "output", "before_dir", "after_dir"):  # keep caller-relative paths valid across the chdir
            if getattr(a, _k, None): setattr(a, _k, os.path.abspath(getattr(a, _k)))
        ensure_root()
    if a.cmd == "mint":
        _fill = json.load(open(a.fill))
        if a.same_input_reason: _fill["same_input_reason"] = a.same_input_reason
        _iid = mint(a.type, _fill); print(_iid)
        if not a.no_commit and not os.environ.get("SZ_MINT_NO_COMMIT"):
            sys.exit(mint_commit(_iid, _fill, a.fill))
    elif a.cmd == "readiness": print("\n".join(readiness()) or "none unlocked")
    elif a.cmd == "list":
        for _, fm, _ in all_inst():
            if a.lane and fm.get("default_lane") != a.lane and a.lane not in (fm.get("side_chats") or []): continue
            if a.state and fm.get("lifecycle") != a.state: continue
            if a.tag and a.tag not in (fm.get("filter_tags") or []): continue
            print(f"{fm['instance_id']:<34} {fm.get('lifecycle',''):<11} {fm.get('type_id',''):<20} {fm.get('estimated_minutes','')}m  {fm.get('objective','')[:60]}")
    elif a.cmd == "next":
        n = next_for(a.lane, a.tags.split(",") if a.tags else None)
        if not n: print("NONE"); sys.exit(3)
        _, _, iid, p, fm, body = n
        print(f"NEXT {iid}\n# objective: {fm.get('objective')}\n# targets: {fm.get('target_files')} {fm.get('target_paths')}\n# kill after {fm['kill_at_minutes']} min\n{body}")
    elif a.cmd == "claim": fm = claim(a.instance, a.by); print(f"CLAIMED {a.instance} kill_at {fm['kill_at']}")
    elif a.cmd == "state":
        p = inst_path(a.instance); fm, body = read(p); move(fm, a.new, a.note)
        if a.new in ("BLOCKED", "HELD") and a.note: fm["held_on"] = a.note
        write(p, fm, body); print(a.new)
    elif a.cmd == "check":
        e = check(a.instance, a.changed.split(","), a.before_dir, a.after_dir)
        print("\n".join(e) or "CHECK PASS"); sys.exit(1 if e else 0)
    elif a.cmd == "seal": print(seal(a.instance, a.output, by=a.by))
    elif a.cmd == "step":
        _e = stamp_step(a.instance, a.label); print(f"STEP {a.instance} {_e['step']} {_e['at']}")
    elif a.cmd == "run-checks":
        import pinned_checks as _pc
        _g, _ls = _pc.run_checks(read(inst_path(a.instance))[0], os.getcwd(), live=a.live)
        print("\n".join(_ls)); print("CHECKS GREEN" if _g else "CHECKS FAIL"); sys.exit(0 if _g else 1)
    elif a.cmd == "review": print(review(a.instance, a.by, a.verdict, a.evidence, a.hold) or "DONE")
    elif a.cmd == "review-claim": print(review_claim(a.instance, a.by))
    elif a.cmd == "kill-scan": print("\n".join(kill_scan(a.now, a.side)) or "none")
    elif a.cmd == "reactivate": reactivate(a.instance, a.change); print(read(inst_path(a.instance))[0].get("lifecycle"))
    elif a.cmd == "unkill": print(f"SUBMITTED {a.instance} seal evidence: {unkill(a.instance, a.note)}")
    elif a.cmd == "invalidate": print("\n".join(invalidate(a.instance, a.reason)))
    elif a.cmd == "cancel": print("\n".join(cancel(a.instance, a.reason)))
    elif a.cmd == "critique":
        e = critique(a.instance, a.n, a.by, a.note, a.verdict, a.fix, a.side)
        print(f"CRITIQUE {a.instance} pass {e['pass']} {e['verdict']} by {e['by']}")
    elif a.cmd == "children":   # composite close proof: every child with parent_instance == instance is finished
        kids = [(fm["instance_id"], fm.get("lifecycle", ""), fm.get("type_id", ""))
                for _, fm, _ in all_inst() if fm.get("parent_instance") == a.instance]
        open_ = [k for k in kids if k[1] not in ("DONE", "LANDED", "CONDENSED", "CANCELLED", "INVALIDATED")]
        for k in kids: print(f"{k[0]:<34} {k[1]}")
        if a.all_done and (not kids or open_):
            print(f"CHILDREN OPEN {len(open_)}/{len(kids)}" if kids else "NO CHILDREN"); sys.exit(1)
        if a.expect_types:
            done_types = {k[2] for k in kids if k[1] in ("DONE", "LANDED", "CONDENSED")}
            missing = [t for t in a.expect_types.split(",") if t and t not in done_types]
            if missing:
                print(f"CHILDREN MISSING TYPES {','.join(missing)}"); sys.exit(1)
        print(f"CHILDREN DONE {len(kids)-len(open_)}/{len(kids)}")
    elif a.cmd == "selftest": selftest()

if __name__ == "__main__": main()
