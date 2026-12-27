"""Report-only (never a Blender/draft gate). Reads ops/review-archive.jsonl and
ops/review-escapes.jsonl. cwd = ops.

Prints: archive items missing a valid disposition; disposition targets that are dead;
repeat_keys seen >= 3 times (skill gap to fix at source); escape count.

Dead target lifecycle (SYS-ARCHIVE-GAP-DEAD-TARGETS, Dec 26 2026): a 'job' disposition
names the owner job that will handle the item. Owner open (scheduled/held/running/
waiting_blender_admission) or code-done (awaiting review) = live. Owner done = the item
is resolved ONLY when the row carries a verified resolution record
  "resolved": {"by": "<target job id>", "t": "<ISO>", "evidence": "<what proved it>"}
with by == target and non-empty evidence; done without that record is dead, because
nobody has checked the owner actually handled this item (it lists until re-dispositioned
to lesson/dropped-with-reason/a live job, or resolved with evidence). Owner superseded
or missing from jobs.json = dead. A 'lesson' target whose path does not exist = dead.

repeat_key variants count once: keys are counted by canonical form (lowercase, every
run of non-alphanumerics one space), so 'worker_build: fail closed by name' and
'worker_build fail-closed by name' are one gap; the report names the spellings merged.

Gap baselines (SYS-ARCHIVE-GAP-SOURCE-DEC26, Dec 26 2026): an all-time repeat count
only rises, so a key whose source fix already landed re-orders the same job every
window (named-limit 18 -> 27 and fail-closed 17 -> 20 in two hours, every row already
dispositioned dropped-with-evidence or to a live owner). review-method/gap-baselines.json
records, per canonical key, the source fix that landed: {"t", "count_at_fix",
"fix_job", "evidence"}. The gap signal is then rows AFTER that fix (3 or more re-fires
the gap, total and disposition split still printed, below-threshold baselined keys print
one GAP BASELINE line so nothing goes silent). A baseline is validated, never trusted:
count_at_fix must equal the census of that key at t (rows with no t count as before),
fix_job must exist in the register, evidence non-empty; a malformed baseline is named
and --check fails. Keys with no baseline keep the all-time >= 3 signal.

Default run prints the report and exits 0 always (report tier). `--check` prints the
same report and exits 1 when any item lacks a valid disposition or any target is dead,
0 when clean: run it right after appending an archive row, so a dead target fails at
write time instead of listing forever. Unknown arguments refuse rc 2."""
import json, collections, datetime, os, re, sys

# Live field shapes (census Dec 26, 2026): canonical target/reason, plus job_id /
# lesson_path written by some reviewers, plus dropped rows carrying the reason in target.
TARGET_FIELDS = {'job': ('target', 'job_id'), 'lesson': ('target', 'lesson_path'),
                 'dropped': ('reason', 'target')}
# Register status vocabulary is closed at the write edge (jobsdb.STATUSES).
OPEN = {'scheduled', 'held', 'running', 'waiting_blender_admission', 'code-done'}


def rows(p):
    out = []
    try:
        lines = open(p).read().splitlines()
    except OSError as e:
        print(f"TARGET CHECK: cannot read {p}: {e}")
        return out
    for i, line in enumerate(lines, 1):
        if line.strip():
            try:
                out.append((i, json.loads(line)))
            except ValueError:
                out.append((i, None))
    return out


def target_of(r):
    disp = r.get('disposition')
    for f in TARGET_FIELDS.get(disp, ()) if isinstance(disp, str) else ():
        v = r.get(f)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None


def job_statuses():
    """id -> set of statuses, or None if jobs.json cannot be read (named, never silent)."""
    try:
        d = json.load(open('jobs.json'))
        jobs = d['jobs']
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"TARGET CHECK UNAVAILABLE: cannot read jobs.json: {e!r}")
        return None
    if not isinstance(jobs, list):
        print(f"TARGET CHECK UNAVAILABLE: jobs.json jobs is {type(jobs).__name__}, not a list")
        return None
    out = collections.defaultdict(set)
    for j in jobs:
        if isinstance(j, dict) and isinstance(j.get('id'), str):
            st = j.get('status')
            # Non-str status (list/dict/...) is unhashable; name its shape so
            # dead_targets reports it as an unknown status instead of crashing.
            out[j['id']].add(st if isinstance(st, str) else f"!non-str:{type(st).__name__}")
    return out


def lesson_path(target):
    """Path part of a lesson target: '~/.../SKILL.md#L141 text', '~/.../SKILL.md (note)',
    '~/.../SKILL.md#anchor'. None when the target carries no path-like token."""
    tok = re.split(r'[\s(]', target, maxsplit=1)[0].split('#')[0].rstrip('.,;:)>')
    return tok if '/' in tok else None


def resolution_problem(r, tgt):
    """None when row r carries a valid resolution record for target tgt, else the
    named problem. A done owner resolves an item only with this record."""
    res = r.get('resolved')
    if res is None:
        return 'no resolution record'
    if not isinstance(res, dict):
        return f"resolved is {type(res).__name__}, not an object"
    if res.get('by') != tgt:
        return f"resolved.by {res.get('by')!r} != target {tgt}"
    ev = res.get('evidence')
    if not (isinstance(ev, str) and ev.strip()):
        return 'resolved.evidence missing or empty'
    return None


def dead_targets(arch, statuses):
    dead = []
    for i, r in arch:
        if not isinstance(r, dict):
            continue
        disp, tgt = r.get('disposition'), target_of(r)
        if tgt is None:
            continue  # already counted as without valid disposition
        if disp == 'job':
            if statuses is None:
                dead.append(f"line {i}: job target {tgt} unverifiable (jobs.json unreadable)")
            elif tgt not in statuses:
                dead.append(f"line {i}: job target {tgt} not in register (missing)")
            elif len(statuses[tgt]) > 1:
                dead.append(f"line {i}: job target {tgt} has duplicate register entries "
                            f"{sorted(map(str, statuses[tgt]))}")
            else:
                st = next(iter(statuses[tgt]))
                if st in OPEN:
                    pass  # live owner (code-done = awaiting its review)
                elif st == 'done':
                    prob = resolution_problem(r, tgt)
                    if prob:
                        dead.append(f"line {i}: job target {tgt} is done but {prob} "
                                    f"(unverified: nobody checked it handled this item)")
                elif st == 'superseded':
                    dead.append(f"line {i}: job target {tgt} is superseded "
                                f"(closed; nobody will do it)")
                else:
                    dead.append(f"line {i}: job target {tgt} has unknown status {st!r}")
        elif disp == 'lesson':
            p = lesson_path(tgt)
            if p is None:
                dead.append(f"line {i}: lesson target {tgt!r} carries no path")
            elif not os.path.isfile(os.path.expanduser(p)):
                dead.append(f"line {i}: lesson target path {p} does not exist")
    return dead


def canon_key(k):
    """Canonical repeat_key: lowercase, non-alphanumeric runs collapse to one space.
    Punctuation/case spelling variants of one gap count once."""
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', k.lower()).split())



BASELINES = os.path.join('review-method', 'gap-baselines.json')


def parse_t(v):
    """Aware datetime for an ISO t, else None (missing/garbage/naive-with-no-offset
    reads as before any baseline, never as a new row)."""
    if not isinstance(v, str) or not v or v != v.strip():
        return None
    try:
        dt = datetime.datetime.fromisoformat(v.replace('Z', '+00:00'))
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else None


def validate_baselines(d):
    """({canonical_key: entry}, [problems]) for a parsed gap-baselines object.
    Pure, so the known-bad catalogue can probe it; load_baselines is the file edge."""
    if not isinstance(d, dict):
        return {}, [f"gap baselines container is {type(d).__name__}, not an object"]
    out, problems = {}, []
    for key, e in d.items():
        if not isinstance(key, str) or canon_key(key) != key:
            problems.append(f"gap baseline key {key!r} is not canonical")
            continue
        if not isinstance(e, dict):
            problems.append(f"gap baseline {key}: entry is {type(e).__name__}, not an object")
            continue
        if parse_t(e.get('t')) is None:
            problems.append(f"gap baseline {key}: t {e.get('t')!r} is not an ISO time with offset")
            continue
        n = e.get('count_at_fix')
        if isinstance(n, bool) or not isinstance(n, int) or n < 0:
            problems.append(f"gap baseline {key}: count_at_fix {n!r} is not a count")
            continue
        if not (isinstance(e.get('fix_job'), str) and e['fix_job'].strip()):
            problems.append(f"gap baseline {key}: fix_job missing or empty")
            continue
        if not (isinstance(e.get('evidence'), str) and e['evidence'].strip()):
            problems.append(f"gap baseline {key}: evidence missing or empty")
            continue
        out[key] = e
    return out, problems


def load_baselines(path=BASELINES):
    """({canonical_key: entry}, [problems]). Absent file = no baselines (old signal).
    A present-but-malformed file is named, never silently ignored."""
    if not os.path.exists(path):
        return {}, []
    try:
        d = json.load(open(path))
    except (OSError, ValueError) as e:
        return {}, [f"gap baselines unreadable: {e!r}"]
    return validate_baselines(d)


def baseline_problems(arch, baselines, statuses):
    """A baseline must match the archive it claims: count_at_fix is the census of
    that key at t, and fix_job exists in the register."""
    problems = []
    for key, e in sorted(baselines.items()):
        bt = parse_t(e['t'])
        census = sum(1 for _, r in arch if isinstance(r, dict)
                     and isinstance(r.get('repeat_key'), str)
                     and canon_key(r['repeat_key']) == key
                     and (parse_t(r.get('t')) is None or parse_t(r.get('t')) <= bt))
        if census != e['count_at_fix']:
            problems.append(f"gap baseline {key}: count_at_fix {e['count_at_fix']} "
                            f"!= census {census} at {e['t']}")
        if statuses is not None and e['fix_job'] not in statuses:
            problems.append(f"gap baseline {key}: fix_job {e['fix_job']} not in register")
    return problems


def repeat_gaps(arch, baselines=None):
    """[(since, total, label, spellings, dispositions, baseline_or_None)] for keys
    whose signal count is >= 3, most first. Signal = rows after the key's source-fix
    baseline when one is recorded, else all rows. Baselined keys below 3 are returned
    too (since < 3) so the report prints them instead of going silent."""
    baselines = baselines or {}
    groups = collections.defaultdict(list)
    for _, r in arch:
        if isinstance(r, dict) and isinstance(r.get('repeat_key'), str) \
                and r['repeat_key'].strip():
            groups[canon_key(r['repeat_key'])].append(r)
    out = []
    for key, rs in groups.items():
        spellings = collections.Counter(r['repeat_key'] for r in rs)
        base = baselines.get(key)
        if base is not None:
            bt = parse_t(base['t'])
            counted = [r for r in rs if parse_t(r.get('t')) is not None
                       and parse_t(r.get('t')) > bt]
        else:
            counted = rs
        if len(counted) >= 3 or base is not None:
            disp = collections.Counter(
                r.get('disposition') if isinstance(r.get('disposition'), str) else '?'
                for r in counted)
            out.append((len(counted), len(rs), spellings.most_common(1)[0][0],
                        sorted(spellings), disp, base))
    return sorted(out, key=lambda x: (-x[0], x[2]))


def main(argv):
    if argv not in ([], ['--check']):
        print(f"archive_report: unknown arguments {argv!r}; usage: archive_report.py [--check]",
              file=sys.stderr)
        return 2
    arch = rows('review-archive.jsonl')
    esc = rows('review-escapes.jsonl')
    bad = [i for i, r in arch if not isinstance(r, dict)
           or not isinstance(r.get('disposition'), str)
           or r['disposition'] not in TARGET_FIELDS or target_of(r) is None
           or not (isinstance(r.get('repeat_key'), str) and r['repeat_key'].strip())]
    resolved = sum(1 for _, r in arch if isinstance(r, dict)
                   and r.get('disposition') == 'job' and target_of(r)
                   and resolution_problem(r, target_of(r)) is None)
    print(f"archive items {len(arch)} · without valid disposition {len(bad)} {bad[:20]}"
          f" · resolved by done owner job {resolved}")
    statuses = job_statuses()
    dead = dead_targets(arch, statuses)
    baselines, bproblems = load_baselines()
    bproblems += baseline_problems(arch, baselines, statuses)
    print(f"dead disposition targets {len(dead)}")
    for d in dead:
        print(f"DEAD TARGET: {d} -> re-disposition (lesson/job/dropped with a live target, "
              f"or resolved record with evidence)")
    for prob in bproblems:
        print(f"BASELINE PROBLEM: {prob}")
    for since, total, label, spellings, disp, base in repeat_gaps(arch, baselines):
        merged = f" (spellings merged: {spellings})" if len(spellings) > 1 else ''
        split = '/'.join(f"{k} {disp[k]}" for k in sorted(disp)) or 'none'
        if base is not None and since < 3:
            print(f"GAP BASELINE: {label} total {total}, {since} since source fix "
                  f"{base['fix_job']} {base['t']} (gap re-fires at 3){merged}")
        elif base is not None:
            print(f"SKILL GAP: {label} seen {since} times since source fix "
                  f"{base['fix_job']} {base['t']} (total {total}, {split}){merged} "
                  f"-> fix at source (brief/skill/tool)")
        else:
            print(f"SKILL GAP: {label} seen {since} times ({split}){merged} "
                  f"-> fix at source (brief/skill/tool)")
    print(f"escapes {len(esc)}")
    if argv == ['--check'] and (bad or dead or bproblems):
        print(f"CHECK FAIL: {len(bad)} without valid disposition, {len(dead)} dead targets, "
              f"{len(bproblems)} baseline problems")
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
