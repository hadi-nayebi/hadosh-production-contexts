#!/usr/bin/env python3
"""instance_checks — generic, video-agnostic reads over job instance files (plans/job_instances/*.md)
for composite closes and claim-time refusals. Written for Noema's r1 reviews of UNIT-JSON and UNIT-SCORE
(2026-12-15): `jobs.py children --all-done` passed with one child, or one CANCELLED child; claim refusals
were prose. jobs.py is left unchanged; this script adds the stricter reads.

Usage (exit 0 ok · 1 finding · 2 usage):
  close   PARENT --expect-types T1,T2,... [--terminal TYPE]
          [--pdf FINAL_PDF --unit UNIT_JSON --scene-types T,... --beat-types T,...]
          With --pdf/--unit the counts are recomputed by the checker, never trusted from resolve or
          --counts arguments the minter filled: scene ids are the final PDF text layer's `scene: <id>`
          lines (one per scene; none or a duplicate refuses), beat ids are unit.beats[].id; each
          scene/beat type must have exactly one child group per id, scope.scene/scope.beat equal to it,
          and every beat child's scope.scene must be in that recomputed PDF scene list.
          children = instances with parent_instance == PARENT. Every child's scope.video/scope.unit must
          equal the parent's where the parent sets them (a video-level parent leaves unit to its children);
          with --pdf/--unit the parent must set both. Every child type is in the expected list and
          every expected type has a child. Children group by (type, scope); each group needs exactly one
          finished member (DONE/LANDED/CONDENSED) — a CANCELLED/INVALIDATED/REJECTED member never counts as
          done, an open member refuses, two finished members of one group are duplicates. Every finished
          child carries a review by a worker other than its maker (review.by != claimed_by). With
          --terminal, that type is exactly one group and its done_at is the latest of all finished children.
          --optional T,...: types that may have zero children (e.g. minted only from feedback).
  sha-match INSTANCE --sha SHA   the instance is finished and one of its source entries carries SHA
  missing PARENT --expect-types T1,... [--pdf FINAL_PDF --unit UNIT_JSON --scene-types T,... --beat-types T,...]
          expected types with no live child yet; with --pdf/--unit (mint time) also recomputes the
          per-scene/per-beat fan-out: exactly one live child per PDF scene id / unit beat id for each
          scene/beat type, singleton types carry empty scope.scene/scope.beat, scene types empty
          scope.beat, beat scope.scene in the PDF list — type-presence alone never passes a mint.
          Close likewise refuses non-empty singleton scope.scene/scope.beat, and ignores a
          CANCELLED/INVALIDATED/REJECTED-only group superseded by a finished group of the same
          type+scope on a new source (invalidate-and-remint can close; the dead group alone cannot).
  approval UNIT_FILE --parent PARENT [--terminal UNIT-FINAL100]
          /unit/approval: stage == 100 (int), locked is true, hadi_ref non-empty, sha non-empty and equal to the
          sha the terminal child was minted to approve (its resolved `/unit/approval/sha <sha>` check), and the
          terminal child is finished. approval_sha is defined as that /unit/approval/sha: the pre-stamp live
          COMMIT sha UNIT-FINAL100 approved (never a content hash, never a resolve value filled at mint).
  approval-content UNIT_FILE --parent PARENT [--terminal UNIT-FINAL100]
          approval fields as above, plus live content equality: the unit file at commit approval_sha
          (git show) equals the live unit file with /unit/approval removed from both (the stamp commit
          writes approval, so approval itself is the one allowed difference). A beat/scene changed after
          approval, or an approval_sha that is not a commit holding this file, refuses.
  one-open INSTANCE --key scope.unit[,source,...]
          claim refusal: no other instance of the same type_id with equal key values that is live or finished
          (anything but CANCELLED/INVALIDATED/REJECTED/KILLED/ESCALATED).
  not-maker WORKER --unit U [--json-only]
          claim refusal: WORKER never claimed an instance scoped to unit U (with --json-only: one whose
          target_files include a .json file).
  selftest
Config: env JOBS_INST_DIR (default plans/job_instances).
"""
import datetime, glob, json, os, re, shlex, subprocess, sys, tempfile, shutil
import yaml

FINISHED = {'DONE', 'LANDED', 'CONDENSED'}
DEAD = {'CANCELLED', 'INVALIDATED', 'REJECTED'}
NOT_LIVE = DEAD | {'KILLED', 'ESCALATED'}


def inst_dir(): return os.environ.get('JOBS_INST_DIR', 'plans/job_instances')


def read(p):
    t = open(p, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n?', t, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def all_inst():
    return [read(p) for p in sorted(glob.glob(os.path.join(inst_dir(), '*.md')))]


def get(fm, key):
    cur = fm
    for k in key.split('.'):
        cur = cur.get(k) if isinstance(cur, dict) else None
    return cur


def kids_of(parent):
    return [fm for fm in all_inst() if fm.get('parent_instance') == parent]


def skey(fm):
    """group = type + scope + source: a re-run on a new source sha (re-score, re-check) is a new group,
    the same type on the same scope and source twice is a duplicate."""
    return (fm.get('type_id'), json.dumps({'scope': fm.get('scope') or {}, 'source': fm.get('source') or []}, sort_keys=True, default=str))


def pdf_scene_ids(pdf):
    r = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True)
    if r.returncode: return [], [f'final PDF {pdf} unreadable by pdftotext: {r.stderr.strip()[:120]}']
    ids = re.findall(r'^\s*scene:\s*(\S+)\s*$', r.stdout, re.M)
    if not ids: return [], [f'final PDF {pdf} text layer has no `scene: <id>` scene-list lines; counts cannot be recomputed, refusing to trust resolve']
    if len(set(ids)) != len(ids): return ids, [f'final PDF scene list has duplicate ids: {ids}']
    return ids, []


def unit_beat_scenes(unit):
    beats = (json.load(open(unit)).get('unit') or {}).get('beats') or []
    return {b.get('id'): b.get('scene_id') for b in beats if isinstance(b, dict)}


def unit_beat_ids(unit, unit_sha=None):
    if unit_sha:  # beat ids from the pinned sha, never the working file (UNIT-AUDIO-PASS r3)
        d = os.path.dirname(os.path.abspath(unit))
        root = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
        if root.returncode: return [], [f'{unit} is not in a git repo; pinned unit sha {unit_sha} unreadable']
        rel = os.path.relpath(os.path.abspath(unit), root.stdout.strip())
        r = subprocess.run(['git', '-C', root.stdout.strip(), 'show', f'{unit_sha}:{rel}'],
                           capture_output=True, text=True)
        if r.returncode: return [], [f'unit file at pinned sha {unit_sha} unreadable: git show {unit_sha}:{rel} failed']
        try: doc = json.loads(r.stdout)
        except ValueError: return [], [f'unit file at pinned sha {unit_sha} is not JSON']
    else:
        doc = json.load(open(unit))
    beats = (doc.get('unit') or {}).get('beats') or []
    ids = [b.get('id') for b in beats if isinstance(b, dict)]
    if not ids or any(not i for i in ids) or len(set(ids)) != len(ids):
        return ids, [f'unit beats[] ids {ids} are empty, missing or duplicated; counts cannot be recomputed']
    return ids, []


def scope_key(fm):
    return (fm.get('type_id'), json.dumps(fm.get('scope') or {}, sort_keys=True, default=str))


def superseded_ids(kids):
    """Members of a dead-only group (all CANCELLED/INVALIDATED/REJECTED) that a finished group of
    the same type+scope on a different source supersedes: invalidate-and-remint must be able to
    close (Noema UNIT-JSON r5). A dead group with no finished replacement stays and refuses."""
    groups = {}
    for k in kids: groups.setdefault(skey(k), []).append(k)
    finished_scopes = {scope_key(m) for ms in groups.values() for m in ms if m.get('lifecycle') in FINISHED}
    out = set()
    for ms in groups.values():
        if all(m.get('lifecycle') in DEAD for m in ms) and scope_key(ms[0]) in finished_scopes:
            out.update(id(m) for m in ms)
    return out


def close(parent, expect, terminal=None, optional=(), counts=None, pdf=None, unit=None, scene_types=(), beat_types=(), unit_sha=None):
    all_kids, errs = kids_of(parent), []
    if not all_kids: return [f'{parent}: no children']
    dead = superseded_ids(all_kids)
    kids = [k for k in all_kids if id(k) not in dead]
    # child scope.video/scope.unit must equal the parent's (Noema UNIT-JSON r4: wrong-scope children closed clean)
    parents = [fm for fm in all_inst() if fm.get('instance_id') == parent]
    if len(parents) != 1:
        errs.append(f'{parent}: {len(parents)} parent instance files, child scope.video/scope.unit cannot be verified')
        pscope = {}
    else:
        pscope = parents[0].get('scope') or {}
        for key in ('video', 'unit'):
            want = pscope.get(key)
            if want:
                for k in kids:
                    got = (k.get('scope') or {}).get(key)
                    if got != want:
                        errs.append(f"{k['instance_id']}: scope.{key} {got!r} != parent {parent} scope.{key} {want!r}")
    types = {k.get('type_id') for k in kids}
    for t in sorted(types - set(expect) - set(optional)): errs.append(f'child type {t} not in the expected list')
    for t in expect:
        if t not in types: errs.append(f'expected child type {t} never minted')
    groups = {}
    for k in kids: groups.setdefault(skey(k), []).append(k)
    for (t, sc), members in sorted(groups.items()):
        fin = [m for m in members if m.get('lifecycle') in FINISHED]
        open_ = [m['instance_id'] for m in members if m.get('lifecycle') not in FINISHED | DEAD]
        if open_: errs.append(f'{t} {sc}: open children {open_}')
        if not fin: errs.append(f'{t} {sc}: no finished child (cancelled/invalidated/rejected never count)')
        if len(fin) > 1: errs.append(f'{t} {sc}: duplicate finished children {[m["instance_id"] for m in fin]}')
        for m in fin:
            r = m.get('review') or {}
            # UNIT-JSON r7: review.by == maker_run and empty claimed_by both
            # closed clean; r6: DONE beside review verdict reject closed.
            if not str(m.get('claimed_by') or '').strip() or not str(m.get('maker_run') or '').strip():
                errs.append(f'{m["instance_id"]}: finished child with empty claimed_by/maker_run '
                            f'({m.get("claimed_by")!r}/{m.get("maker_run")!r}); non-maker review unprovable')
            by = str(r.get('by') or '').strip().casefold()
            if not by or by in {str(m.get('claimed_by') or '').strip().casefold(),
                                str(m.get('maker_run') or '').strip().casefold()}:
                errs.append(f'{m["instance_id"]}: no review by a non-maker (review.by={r.get("by")!r}, '
                            f'claimed_by={m.get("claimed_by")!r}, maker_run={m.get("maker_run")!r})')
            if str(r.get('verdict') or '').strip().casefold() not in ('accept', 'accepted'):
                errs.append(f'{m["instance_id"]}: finished child review verdict {r.get("verdict")!r} is not accept')
            if r.get('run') and m.get('maker_run') and str(r.get('run')).strip().casefold() == str(m.get('maker_run')).strip().casefold():
                errs.append(f'{m["instance_id"]}: review run {r.get("run")!r} is the maker run')
    if terminal:
        tg = [g for g in groups if g[0] == terminal]
        if len(tg) != 1: errs.append(f'terminal {terminal}: {len(tg)} groups, want exactly 1')
        fin = [k for k in kids if k.get('lifecycle') in FINISHED]
        term = [k for k in fin if k.get('type_id') == terminal]
        others = [k for k in fin if k.get('type_id') != terminal]
        if term:
            # r6: terminal-last compared done_at lexically; timezone offsets
            # inverted the order. Compare instants; missing/banana refuse.
            def instant(v):
                if isinstance(v, datetime.datetime):
                    dt = v
                elif isinstance(v, str) and v.strip():
                    try:
                        dt = datetime.datetime.fromisoformat(v.strip().replace('Z', '+00:00'))
                    except ValueError:
                        return None
                else:
                    return None
                return dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)
            fin_all = [k for k in kids if k.get('lifecycle') in FINISHED]
            bad_at = [k['instance_id'] for k in fin_all if instant(k.get('done_at')) is None]
            if bad_at:
                errs.append(f'finished children with missing/unparseable done_at {bad_at}')
            elif others:
                tdone = instant(term[0].get('done_at'))
                late = [k['instance_id'] for k in others if instant(k.get('done_at')) >= tdone]
                if late: errs.append(f'terminal {terminal} not strictly after {late} (done_at instants)')
    for t, n in (counts or {}).items():
        got = len({sc for (tt, sc) in groups if tt == t})
        if got != n: errs.append(f'{t}: {got} child groups, want {n} (one per scene/beat in the pinned source)')
    if unit and beat_types and not pdf and not scene_types:
        bids, e2 = unit_beat_ids(unit, unit_sha); errs += e2
        for key in ('video', 'unit'):
            if not pscope.get(key):
                errs.append(f'{parent}: parent scope.{key} empty, child scope.{key} cannot be verified against it')
        for k in kids:
            sc = k.get('scope') or {}
            if k.get('type_id') not in beat_types and (sc.get('scene') or sc.get('beat')):
                errs.append(f"{k['instance_id']}: singleton {k.get('type_id')} scope.scene/beat must be empty")
        for t in beat_types:
            got = sorted(str((json.loads(sc).get('scope') or {}).get('beat') or '') for (tt, sc) in groups if tt == t)
            if got != sorted(bids):
                errs.append(f'{t}: child scope.beat ids {got} != unit beats[] at pinned sha {sorted(bids)}')
    elif pdf or unit or scene_types or beat_types:
        if not (pdf and unit and scene_types and beat_types):
            errs.append('recomputed counts need --pdf, --unit, --scene-types and --beat-types together')
        else:
            sids, e1 = pdf_scene_ids(pdf); bids, e2 = unit_beat_ids(unit, unit_sha); errs += e1 + e2
            for key in ('video', 'unit'):
                if not pscope.get(key):
                    errs.append(f'{parent}: parent scope.{key} empty, child scope.{key} cannot be verified against it')
            for k in kids:  # Noema r5: singleton terminal scope.scene s999/scope.beat b999 closed clean
                sc = k.get('scope') or {}
                if k.get('type_id') in scene_types and sc.get('beat'):
                    errs.append(f"{k['instance_id']}: scene child scope.beat {sc.get('beat')!r} must be empty")
                if k.get('type_id') not in scene_types and k.get('type_id') not in beat_types:
                    for key in ('scene', 'beat'):
                        if sc.get(key):
                            errs.append(f"{k['instance_id']}: singleton {k.get('type_id')} scope.{key} {sc.get(key)!r} must be empty")
            if sids:
                for k in kids:
                    if k.get('type_id') in beat_types:
                        sc = (k.get('scope') or {}).get('scene')
                        if sc not in sids:
                            errs.append(f"{k['instance_id']}: beat scope.scene {sc!r} not in pinned PDF scene list {sorted(sids)}")
                        want_scene = unit_beat_scenes(unit).get((k.get('scope') or {}).get('beat'))
                        if want_scene is not None and sc != want_scene:
                            errs.append(f"{k['instance_id']}: beat scope.scene {sc!r} != beat scene_id {want_scene!r} in unit beats[]")
            for types, want, key, src in ((scene_types, sids, 'scene', 'pinned PDF scene list'),
                                          (beat_types, bids, 'beat', 'unit beats[]')):
                for t in types:
                    got = sorted(str((json.loads(sc).get('scope') or {}).get(key) or '') for (tt, sc) in groups if tt == t)
                    if got != sorted(want):
                        errs.append(f'{t}: child scope.{key} ids {got} != {src} {sorted(want)} (counts recomputed by checker, not resolve)')
    return errs


def missing(parent, expect, pdf=None, unit=None, scene_types=(), beat_types=(), unit_sha=None):
    kids = [k for k in kids_of(parent) if k.get('lifecycle') not in DEAD]
    live = {k.get('type_id') for k in kids}
    errs = [f'expected child type {t} has no live child' for t in expect if t not in live]
    if pdf or unit or scene_types or beat_types:  # Noema r5: mint fan-out missing a scene child passed
        if not (pdf and unit and scene_types and beat_types):
            return errs + ['recomputed mint fan-out needs --pdf, --unit, --scene-types and --beat-types together']
        sids, e1 = pdf_scene_ids(pdf); bids, e2 = unit_beat_ids(unit, unit_sha); errs += e1 + e2
        parents = [fm for fm in all_inst() if fm.get('instance_id') == parent]
        pscope = (parents[0].get('scope') or {}) if len(parents) == 1 else {}
        if len(parents) != 1:
            errs.append(f'{parent}: {len(parents)} parent instance files, child scope cannot be verified at mint')
        for k in kids:
            sc = k.get('scope') or {}
            for key in ('video', 'unit'):
                if pscope.get(key) and sc.get(key) != pscope.get(key):
                    errs.append(f"{k['instance_id']}: scope.{key} {sc.get(key)!r} != parent scope.{key} {pscope.get(key)!r}")
            if k.get('type_id') in scene_types and sc.get('beat'):
                errs.append(f"{k['instance_id']}: scene child scope.beat {sc.get('beat')!r} must be empty")
            if k.get('type_id') not in scene_types and k.get('type_id') not in beat_types:
                for key in ('scene', 'beat'):
                    if sc.get(key):
                        errs.append(f"{k['instance_id']}: singleton {k.get('type_id')} scope.{key} {sc.get(key)!r} must be empty")
            if k.get('type_id') in beat_types and sids and sc.get('scene') not in sids:
                errs.append(f"{k['instance_id']}: beat scope.scene {sc.get('scene')!r} not in pinned PDF scene list {sorted(sids)}")
            if k.get('type_id') in beat_types:
                want_scene = unit_beat_scenes(unit).get(sc.get('beat'))
                if want_scene is not None and sc.get('scene') != want_scene:
                    errs.append(f"{k['instance_id']}: beat scope.scene {sc.get('scene')!r} != beat scene_id {want_scene!r} in unit beats[]")
        for types, want, key, src in ((scene_types, sids, 'scene', 'pinned PDF scene list'),
                                      (beat_types, bids, 'beat', 'unit beats[]')):
            for t in types:
                got = sorted(str((k.get('scope') or {}).get(key) or '') for k in kids if k.get('type_id') == t)
                if got != sorted(want):
                    errs.append(f'{t}: live child scope.{key} ids {got} != {src} {sorted(want)} (mint fan-out incomplete or duplicated)')
    return errs


def approval(unit_file, parent, terminal='UNIT-FINAL100'):
    errs = []
    a = (json.load(open(unit_file)).get('unit') or {}).get('approval')
    if not isinstance(a, dict): return ['/unit/approval missing']
    if a.get('stage') != 100 or isinstance(a.get('stage'), bool): errs.append(f'stage {a.get("stage")!r} != 100')
    if a.get('locked') is not True: errs.append(f'locked {a.get("locked")!r} != true')
    if not a.get('hadi_ref'): errs.append('hadi_ref missing')
    term = [k for k in kids_of(parent) if k.get('type_id') == terminal and k.get('lifecycle') in FINISHED]
    if len(term) != 1: return errs + [f'{len(term)} finished {terminal} children, want 1']
    want = None
    for d in term[0].get('deliverables') or []:
        c = d.get('check', '') if isinstance(d, dict) else ''
        if '/unit/approval/sha' in c: want = shlex.split(c)[-1]
    if not want or '<' in want: errs.append(f'{terminal} child carries no resolved approval sha')
    elif a.get('sha') != want: errs.append(f'approval sha {a.get("sha")!r} != sha {terminal} approved {want!r}')
    return errs


def approval_content(unit_file, parent, terminal='UNIT-FINAL100'):
    errs = approval(unit_file, parent, terminal)
    if errs: return errs
    live = json.load(open(unit_file)); sha = live['unit']['approval']['sha']
    d = os.path.dirname(os.path.abspath(unit_file))
    root = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    if root.returncode: return [f'{unit_file} is not in a git repo; approval_sha {sha} cannot be checked as a commit']
    rel = os.path.relpath(os.path.abspath(unit_file), root.stdout.strip())
    r = subprocess.run(['git', '-C', root.stdout.strip(), 'show', f'{sha}:{rel}'], capture_output=True, text=True)
    if r.returncode: return [f'approval_sha {sha!r} is not a commit holding {rel} (defined as the pre-stamp live commit sha UNIT-FINAL100 approved)']
    try: approved = json.loads(r.stdout)
    except ValueError: return [f'unit file at approval_sha {sha} is not JSON']
    for doc in (live, approved):
        if isinstance(doc.get('unit'), dict): doc['unit'].pop('approval', None)
    if live != approved:
        keys = sorted(set(live.get('unit') or {}) ^ set(approved.get('unit') or {})) or \
               sorted(k for k in (live.get('unit') or {}) if (live['unit'].get(k)) != (approved.get('unit') or {}).get(k))
        return [f'live unit content differs from approval_sha {sha} outside /unit/approval (unit keys: {keys}); changed after approval']
    return []


def one_open(iid, keys):
    me = [fm for fm in all_inst() if fm.get('instance_id') == iid]
    if len(me) != 1: return [f'{iid}: {len(me)} instance files']
    me = me[0]; want = [json.dumps(get(me, k), sort_keys=True) for k in keys]
    clash = [fm['instance_id'] for fm in all_inst() if fm.get('instance_id') != iid and fm.get('type_id') == me.get('type_id')
             and fm.get('lifecycle') not in NOT_LIVE and [json.dumps(get(fm, k), sort_keys=True) for k in keys] == want]
    return [f'{me.get("type_id")} already live or finished for {keys}: {clash}'] if clash else []


def sha_match(iid, sha):
    me = [fm for fm in all_inst() if fm.get('instance_id') == iid]
    if len(me) != 1: return [f'{iid}: {len(me)} instance files']
    me = me[0]; errs = []
    if me.get('lifecycle') not in FINISHED: errs.append(f'{iid} is {me.get("lifecycle")}, not finished')
    shas = [str(x.get('sha')) for x in me.get('source') or [] if isinstance(x, dict) and x.get('sha')]
    if sha not in shas: errs.append(f'{iid} ran on {shas}, not {sha}')
    return errs


def not_maker(worker, unit, json_only=False):
    hits = [fm['instance_id'] for fm in all_inst() if fm.get('claimed_by') == worker and get(fm, 'scope.unit') == unit
            and (not json_only or any(str(f).endswith('.json') for f in fm.get('target_files') or []))]
    return [f'{worker} is a maker on unit {unit}: {hits}'] if hits else []



def note(note_path, instance, unit_file):
    """UNIT-JSON r6: note approval_sha banana passed; bind it to the unit
    approval sha the parent just read, exactly once each."""
    errs = []
    try:
        approval_sha = ((json.load(open(unit_file)).get('unit') or {}).get('approval') or {}).get('sha')
    except (OSError, ValueError) as e:
        return [f'unit file unreadable: {e}']
    if not approval_sha:
        return ['unit /unit/approval/sha missing; note cannot bind']
    text = open(note_path, encoding='utf-8').read()
    vals = {}
    for k in ('instance', 'approval_sha', 'result'):
        hits = re.findall(rf'^{k}:[ \t]*(\S.*?)\s*$', text, re.M)
        if len(hits) != 1:
            errs.append(f'note `{k}:` present {len(hits)} times, want exactly 1')
        else:
            vals[k] = hits[0]
    if vals.get('instance') != instance:
        errs.append(f"note instance {vals.get('instance')!r} != {instance!r}")
    if vals.get('approval_sha') != approval_sha:
        errs.append(f"note approval_sha {vals.get('approval_sha')!r} != unit approval sha {approval_sha!r}")
    if vals.get('result') and len(set(re.findall(r"[A-Za-z][A-Za-z']+", vals['result'].lower()))) < 3:
        errs.append('note result under 3 distinct words')
    return errs

def selftest():
    d = tempfile.mkdtemp(); os.environ['JOBS_INST_DIR'] = d; ok = 0
    def W(iid, **kw):
        fm = dict(instance_id=iid, **kw); fm.setdefault('maker_run', 'run-' + iid)
        open(os.path.join(d, iid + '.md'), 'w').write('---\n' + yaml.safe_dump(fm) + '---\n')
    def bad(fn, *a):
        assert fn(*a), f'{fn.__name__} should refuse'; return 1
    def good(fn, *a):
        e = fn(*a); assert not e, e; return 1
    R = lambda: {'by': 'rev', 'verdict': 'accept'}
    exp = ['A', 'B', 'FIN']
    W('P', type_id='UNIT-JSON', scope={'unit': 'u1'}, lifecycle='HELD')
    # UNIT-JSON r1 plant: exactly one DONE terminal child, the others never minted
    W('c3', type_id='FIN', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w3', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'P', exp, 'FIN')
    W('c3', type_id='FIN', parent_instance='P', scope={'unit': 'u1'}, lifecycle='CANCELLED', claimed_by='w3', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'P', exp, 'FIN')                                                         # single CANCELLED child
    W('c1', type_id='A', parent_instance='P', scope={'unit': 'u1', 'beat': 'b1'}, lifecycle='DONE', claimed_by='w1', review=R(), done_at='2026-01-01T01:00:00')
    W('c2', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w2', review=R(), done_at='2026-01-01T02:00:00')
    W('c3', type_id='FIN', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w3', review=R(), done_at='2026-01-01T03:00:00',
      deliverables=[{'check': 'python3 plans/core/jobs/json_checks.py eq u.json /unit/approval/sha abc123'}])
    ok += good(close, 'P', exp, 'FIN')
    W('c2b', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w4', review=R(), done_at='2026-01-01T02:30:00')
    ok += bad(close, 'P', exp, 'FIN'); os.remove(os.path.join(d, 'c2b.md'))                  # duplicate per type+scope
    W('c2', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w2', review=R(), done_at='2026-01-01T04:00:00')
    ok += bad(close, 'P', exp, 'FIN')                                                         # terminal finished before a sibling
    W('c2', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w2', review={'by': 'w2'}, done_at='2026-01-01T02:00:00')
    ok += bad(close, 'P', exp, 'FIN')                                                         # maker reviewed own child
    W('c2', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='REJECTED', claimed_by='w2', review=R(), done_at='2026-01-01T02:00:00')
    W('c2-R', type_id='B', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w5', review=R(), done_at='2026-01-01T02:10:00', redo_of='c2')
    ok += good(close, 'P', exp, 'FIN')                                                        # rejected + redo DONE closes
    W('c9', type_id='ZZZ', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w9', review=R(), done_at='2026-01-01T01:00:00')
    ok += bad(close, 'P', exp, 'FIN')                                                         # unexpected child type
    W('c9', type_id='ZZZ', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w9', review=R(), done_at='2026-01-01T01:00:00')
    ok += good(close, 'P', exp, 'FIN', ['ZZZ']); os.remove(os.path.join(d, 'c9.md'))         # optional type allowed
    W('c1b', type_id='A', parent_instance='P', scope={'unit': 'u1', 'beat': 'b1'}, source=[{'path': 'u', 'sha': 'new'}], lifecycle='DONE', claimed_by='w1', review=R(), done_at='2026-01-01T01:30:00')
    ok += good(close, 'P', exp, 'FIN'); os.remove(os.path.join(d, 'c1b.md'))                 # re-run on a new sha is not a duplicate
    W('JC', type_id='JSON-CHECK', source=[{'path': 'u.json', 'sha': 's1'}], lifecycle='DONE')
    ok += good(sha_match, 'JC', 's1'); ok += bad(sha_match, 'JC', 's2')
    ok += good(missing, 'P', exp); ok += bad(missing, 'P', exp + ['C'])
    # approval (UNIT-JSON deliverable 2 plants)
    u = os.path.join(d, 'u.json')
    json.dump({'unit': {'approval': {'stage': 100, 'locked': True, 'hadi_ref': 'm1', 'sha': 'abc123'}}}, open(u, 'w'))
    ok += good(approval, u, 'P', 'FIN')
    json.dump({'unit': {'approval': {'stage': 100, 'locked': False}}}, open(u, 'w'))
    ok += bad(approval, u, 'P', 'FIN')                                                        # stage 100, locked false, no hadi_ref/sha
    json.dump({'unit': {'approval': {'stage': '100', 'locked': True, 'hadi_ref': 'm1', 'sha': 'abc123'}}}, open(u, 'w'))
    ok += bad(approval, u, 'P', 'FIN')                                                        # string stage
    json.dump({'unit': {'approval': {'stage': 100, 'locked': True, 'hadi_ref': 'm1', 'sha': 'zzz'}}}, open(u, 'w'))
    ok += bad(approval, u, 'P', 'FIN')                                                        # sha not the approved one
    # one-open / not-maker
    W('P2', type_id='UNIT-JSON', scope={'unit': 'u1'}, lifecycle='CLAIMABLE')
    ok += bad(one_open, 'P2', ['scope.unit'])
    W('P', type_id='UNIT-JSON', scope={'unit': 'u1'}, lifecycle='CANCELLED')
    ok += good(one_open, 'P2', ['scope.unit'])
    W('S1', type_id='UNIT-SCORE', scope={'unit': 'u1'}, source=[{'path': 'u.json', 'sha': 's1'}], lifecycle='DONE')
    W('S2', type_id='UNIT-SCORE', scope={'unit': 'u1'}, source=[{'path': 'u.json', 'sha': 's1'}], lifecycle='CLAIMABLE')
    W('S3', type_id='UNIT-SCORE', scope={'unit': 'u1'}, source=[{'path': 'u.json', 'sha': 's2'}], lifecycle='CLAIMABLE')
    ok += bad(one_open, 'S2', ['scope.unit', 'source']); ok += good(one_open, 'S3', ['scope.unit', 'source'])
    W('J1', type_id='BEAT-TEXT-FILL', scope={'unit': 'u1'}, claimed_by='scorer', target_files=['u.json'], lifecycle='DONE')
    ok += bad(not_maker, 'scorer', 'u1', True); ok += good(not_maker, 'other', 'u1', True); ok += good(not_maker, 'scorer', 'u2', True)
    # UNIT-JSON r2 plants: counts, terminal tie, review maker_run
    ok += bad(close, 'P', ['A', 'B', 'FIN'], 'FIN', (), {'A': 2})  # one A group, want 2 (per scene/beat)
    ok += good(close, 'P', ['A', 'B', 'FIN'], 'FIN', (), {'A': 1, 'B': 1})
    W('c3', type_id='FIN', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w3', review=R(), done_at='2026-01-01T02:00:00')
    ok += bad(close, 'P', ['A', 'B', 'FIN'], 'FIN')  # terminal tied with B
    W('c3', type_id='FIN', parent_instance='P', scope={'unit': 'u1'}, lifecycle='DONE', claimed_by='w3', maker_run='run9', review={'by': 'rev', 'run': 'run9'}, done_at='2026-01-01T03:00:00')
    ok += bad(close, 'P', ['A', 'B', 'FIN'], 'FIN')  # review by maker run, different name
    # Noema r3: counts recomputed from pinned PDF + beats[], never resolve/--counts
    def mkpdf(path, lines):
        txt = 'BT /F1 12 Tf 72 720 Td ' + ' '.join(f'({l}) Tj 0 -14 Td' for l in lines) + ' ET'
        objs = [b'<< /Type /Catalog /Pages 2 0 R >>', b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
                b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
                b'<< /Length %d >>\nstream\n%s\nendstream' % (len(txt), txt.encode()),
                b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
        out, offs = b'%PDF-1.4\n', []
        for i, o in enumerate(objs, 1): offs.append(len(out)); out += b'%d 0 obj\n' % i + o + b'\nendobj\n'
        x = len(out); out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)
        for o in offs: out += b'%010d 00000 n \n' % o
        open(path, 'wb').write(out + b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, x))
    pdf = os.path.join(d, 'final.pdf'); mkpdf(pdf, [f'scene: s{i}' for i in range(1, 6)])
    uf = os.path.join(d, 'unit.json'); json.dump({'unit': {'beats': [{'id': f'b{i}'} for i in range(1, 41)]}}, open(uf, 'w'))
    W('Q', type_id='UNIT-JSON', scope={'video': 'v', 'unit': 'u1'}, lifecycle='HELD')
    W('q-s1', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    W('q-b1', type_id='BT', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1', 'beat': 'b1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # r3 fake: 1+1 children, PDF 5 scenes, beats 40
    for i in range(2, 6):
        W(f'q-s{i}', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': f's{i}'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    for i in range(2, 41):
        W(f'q-b{i}', type_id='BT', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1', 'beat': f'b{i}'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    ok += good(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])  # one group per PDF scene / beat id
    # Noema r4 plant: wrong-scope children must refuse (scene child video, terminal unit, beat scene not in PDF list)
    W('q-s1', type_id='SC', parent_instance='Q', scope={'video': 'WRONG', 'unit': 'u1', 'scene': 's1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # child scope.video != parent
    W('q-s1', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'WRONG'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # child scope.unit != parent
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    W('q-b1', type_id='BT', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's999', 'beat': 'b1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # beat scope.scene not in PDF scene list
    W('q-b1', type_id='BT', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1', 'beat': 'b1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    W('q-s5', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 'sX'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # right count, wrong scene id
    W('q-s5', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's5'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    # Noema r5 plants: singleton scope, invalidate-and-remint, mint fan-out completeness
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's999', 'beat': 'b999'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # singleton terminal s999/b999
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    W('q-s1', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, source=[{'path': 'pdf', 'sha': 'new'}], lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    W('q-s1-old', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, source=[{'path': 'pdf', 'sha': 'old'}], lifecycle='INVALIDATED', claimed_by='w', review=R(), done_at='2026-01-01T00:30:00')
    ok += good(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])  # invalidated old source + finished replacement closes
    os.remove(os.path.join(d, 'q-s1-old.md'))
    W('q-s1-old', type_id='SC', parent_instance='Q', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, source=[{'path': 'pdf', 'sha': 'old'}], lifecycle='CANCELLED', claimed_by='w', review=R(), done_at='2026-01-01T00:30:00')
    ok += good(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])  # cancelled superseded group likewise
    os.remove(os.path.join(d, 'q-s1-old.md'))
    pdf2 = os.path.join(d, 'final2.pdf'); mkpdf(pdf2, ['scene: s1', 'scene: s2'])
    uf2 = os.path.join(d, 'unit2.json'); json.dump({'unit': {'beats': [{'id': 'b1'}]}}, open(uf2, 'w'))
    W('M', type_id='UNIT-JSON', scope={'video': 'v', 'unit': 'u1'}, lifecycle='HELD')
    W('m-s1', type_id='SC', parent_instance='M', scope={'video': 'v', 'unit': 'u1', 'scene': 's1'}, lifecycle='PENDING')
    W('m-b1', type_id='BT', parent_instance='M', scope={'video': 'v', 'unit': 'u1', 'scene': 's1', 'beat': 'b1'}, lifecycle='PENDING')
    W('m-fin', type_id='FIN', parent_instance='M', scope={'video': 'v', 'unit': 'u1'}, lifecycle='PENDING')
    ok += bad(missing, 'M', ['SC', 'BT', 'FIN'], pdf2, uf2, ['SC'], ['BT'])                # mint missing s2 scene child
    W('m-s2', type_id='SC', parent_instance='M', scope={'video': 'v', 'unit': 'u1', 'scene': 's2'}, lifecycle='PENDING')
    ok += good(missing, 'M', ['SC', 'BT', 'FIN'], pdf2, uf2, ['SC'], ['BT'])               # complete fan-out at mint
    W('m-fin', type_id='FIN', parent_instance='M', scope={'video': 'v', 'unit': 'u1', 'scene': 's999'}, lifecycle='PENDING')
    ok += bad(missing, 'M', ['SC', 'BT', 'FIN'], pdf2, uf2, ['SC'], ['BT'])                # singleton scope refused at mint too
    mkpdf(pdf, ['no scene list here'])
    ok += bad(close, 'Q', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf, uf, ['SC'], ['BT'])   # PDF without scene list: fail closed
    # Noema r3: approval_sha = pre-stamp live commit; live content compared against it
    repo = os.path.join(d, 'repo'); os.makedirs(repo)
    g = lambda *a: subprocess.run(['git', '-C', repo, '-c', 'user.email=t@t', '-c', 'user.name=t'] + list(a), capture_output=True, text=True)
    g('init', '-q'); ru = os.path.join(repo, 'u.json')
    json.dump({'unit': {'beats': [{'id': 'b1', 'text': 'approved words'}]}}, open(ru, 'w')); g('add', '.'); g('commit', '-qm', 'live')
    csha = g('rev-parse', 'HEAD').stdout.strip()
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00',
      deliverables=[{'check': f'python3 plans/core/jobs/json_checks.py eq u.json /unit/approval/sha {csha}'}])
    doc = json.load(open(ru)); doc['unit']['approval'] = {'stage': 100, 'locked': True, 'hadi_ref': 'm1', 'sha': csha}; json.dump(doc, open(ru, 'w'))
    ok += good(approval_content, ru, 'Q', 'FIN')                                          # only approval added by stamp commit
    doc['unit']['beats'][0]['text'] = 'changed after approval'; json.dump(doc, open(ru, 'w'))
    ok += bad(approval_content, ru, 'Q', 'FIN')                                           # r3 fake: beat changed, approval sha unchanged
    doc['unit']['beats'][0]['text'] = 'approved words'; doc['unit']['approval']['sha'] = 'deadbeefdeadbeef'; json.dump(doc, open(ru, 'w'))
    W('q-fin', type_id='FIN', parent_instance='Q', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00',
      deliverables=[{'check': 'python3 plans/core/jobs/json_checks.py eq u.json /unit/approval/sha deadbeefdeadbeef'}])
    ok += bad(approval_content, ru, 'Q', 'FIN')                                           # content-hash / non-commit approval_sha
    repo2 = os.path.join(d, 'repo2'); os.makedirs(repo2)
    g2 = lambda *a: subprocess.run(['git', '-C', repo2, '-c', 'user.email=t@t', '-c', 'user.name=t'] + list(a), capture_output=True, text=True)
    g2('init', '-q'); au = os.path.join(repo2, 'unit.json')
    json.dump({'unit': {'beats': [{'id': 'b1'}, {'id': 'b2'}]}}, open(au, 'w')); g2('add', '.'); g2('commit', '-qm', 'unit')
    usha = g2('rev-parse', 'HEAD').stdout.strip()
    W('AP', type_id='UNIT-AUDIO-PASS', scope={'video': 'v', 'unit': 'u1'}, lifecycle='HELD')
    W('ap-b1', type_id='BT', parent_instance='AP', scope={'video': 'v', 'unit': 'u1', 'beat': 'b1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    W('ap-fin', type_id='FIN', parent_instance='AP', scope={'video': 'v', 'unit': 'u1'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    json.dump({'unit': {'beats': [{'id': 'b1'}]}}, open(au, 'w'))
    ok += bad(close, 'AP', ['BT', 'FIN'], None, (), None, None, au, (), ['BT'], usha)
    W('ap-b2', type_id='BT', parent_instance='AP', scope={'video': 'v', 'unit': 'u1', 'beat': 'b2'}, lifecycle='PLANNED', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    with open(os.path.join(d, 'ap-b2.md'), 'a') as fh: fh.write('quoted in body:\nlifecycle: DONE\n')
    ok += bad(close, 'AP', ['BT', 'FIN'], None, (), None, None, au, (), ['BT'], usha)
    W('ap-b2', type_id='BT', parent_instance='AP', scope={'video': 'v', 'unit': 'u1', 'beat': 'b2'}, lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    ok += good(close, 'AP', ['BT', 'FIN'], None, (), None, None, au, (), ['BT'], usha)
    # UNIT-JSON r6/r7 plants: review identity, verdict, beat scene, tz, note sha
    W('Z', type_id='UNIT-JSON', scope={'video': 'v', 'unit': 'u1'}, lifecycle='HELD')
    def zc(iid, typ, **kw):
        base = dict(type_id=typ, parent_instance='Z', scope={'video': 'v', 'unit': 'u1'},
                    lifecycle='DONE', claimed_by='w-' + iid, maker_run='run-' + iid,
                    review=R(), done_at='2026-01-01T01:00:00')
        base.update(kw); W(iid, **base)
    zc('z-a', 'A'); zc('z-b', 'B', done_at='2026-01-01T02:00:00')
    zc('z-fin', 'FIN', done_at='2026-01-01T03:00:00')
    ok += good(close, 'Z', exp, 'FIN')
    zc('z-b', 'B', done_at='2026-01-01T02:00:00', review={'by': 'run-z-b', 'verdict': 'accept'})
    ok += bad(close, 'Z', exp, 'FIN')   # review.by == maker_run
    zc('z-b', 'B', done_at='2026-01-01T02:00:00', claimed_by='')
    ok += bad(close, 'Z', exp, 'FIN')   # empty claimed_by
    zc('z-b', 'B', done_at='2026-01-01T02:00:00', maker_run='')
    ok += bad(close, 'Z', exp, 'FIN')   # empty maker_run
    zc('z-b', 'B', done_at='2026-01-01T02:00:00', review={'by': 'rev', 'verdict': 'reject'})
    ok += bad(close, 'Z', exp, 'FIN')   # DONE beside review verdict reject
    zc('z-b', 'B', done_at='2026-01-01T04:30:00+02:00')  # = 02:30Z, before terminal 03:00Z
    ok += good(close, 'Z', exp, 'FIN')  # tz instant, lexical would refuse
    zc('z-b', 'B', done_at='2026-01-01T02:30:00-02:00')  # = 04:30Z, after terminal
    ok += bad(close, 'Z', exp, 'FIN')   # tz instant after terminal
    zc('z-b', 'B', done_at='banana')
    ok += bad(close, 'Z', exp, 'FIN')   # unparseable done_at
    zc('z-b', 'B', done_at='2026-01-01T02:00:00')
    # swapped beat scenes: b1->s2, b2->s1 in unit, children claim the opposite
    pdf3 = os.path.join(d, 'final3.pdf'); mkpdf(pdf3, ['scene: s1', 'scene: s2'])
    uf3 = os.path.join(d, 'unit3.json')
    json.dump({'unit': {'beats': [{'id': 'b1', 'scene_id': 's2'}, {'id': 'b2', 'scene_id': 's1'}],
                        'approval': {'stage': 100, 'locked': True, 'hadi_ref': 'm', 'sha': 'abc123'}}},
              open(uf3, 'w'))
    W('Y', type_id='UNIT-JSON', scope={'video': 'v', 'unit': 'u1'}, lifecycle='HELD')
    for i, sc in ((1, 's1'), (2, 's2')):
        W(f'y-s{i}', type_id='SC', parent_instance='Y', scope={'video': 'v', 'unit': 'u1', 'scene': sc},
          lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T01:00:00')
    for i, sc in ((1, 's1'), (2, 's2')):  # swapped vs beats[] scene_id
        W(f'y-b{i}', type_id='BT', parent_instance='Y', scope={'video': 'v', 'unit': 'u1', 'scene': sc, 'beat': f'b{i}'},
          lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    W('y-fin', type_id='FIN', parent_instance='Y', scope={'video': 'v', 'unit': 'u1'},
      lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T03:00:00')
    ok += bad(close, 'Y', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf3, uf3, ['SC'], ['BT'])
    for i, sc in ((1, 's2'), (2, 's1')):  # correct beat scene_id
        W(f'y-b{i}', type_id='BT', parent_instance='Y', scope={'video': 'v', 'unit': 'u1', 'scene': sc, 'beat': f'b{i}'},
          lifecycle='DONE', claimed_by='w', review=R(), done_at='2026-01-01T02:00:00')
    ok += good(close, 'Y', ['SC', 'BT', 'FIN'], 'FIN', (), None, pdf3, uf3, ['SC'], ['BT'])
    znote = os.path.join(d, 'znote.md')
    open(znote, 'w').write('instance: Y\napproval_sha: abc123\nresult: unit json complete now\n')
    ok += good(note, znote, 'Y', uf3)
    open(znote, 'w').write('instance: Y\napproval_sha: banana\nresult: unit json complete now\n')
    ok += bad(note, znote, 'Y', uf3)    # note approval_sha banana
    shutil.rmtree(d); print(f'instance_checks selftest PASS {ok}/{ok}')


def arg(a, n, dflt=None): return a[a.index(n) + 1] if n in a else dflt


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 2
    c = a[0]
    try:
        if c == 'selftest': selftest(); return 0
        lst = lambda n: [x for x in (arg(a, n, '') or '').split(',') if x]
        if c == 'close': e = close(a[1], lst('--expect-types'), arg(a, '--terminal'), lst('--optional'), {k: int(v) for k, v in (x.split(':') for x in lst('--counts'))}, arg(a, '--pdf'), arg(a, '--unit'), lst('--scene-types'), lst('--beat-types'), arg(a, '--unit-sha'))
        elif c == 'missing': e = missing(a[1], lst('--expect-types'), arg(a, '--pdf'), arg(a, '--unit'), lst('--scene-types'), lst('--beat-types'), arg(a, '--unit-sha'))
        elif c == 'approval': e = approval(a[1], arg(a, '--parent'), arg(a, '--terminal', 'UNIT-FINAL100'))
        elif c == 'approval-content': e = approval_content(a[1], arg(a, '--parent'), arg(a, '--terminal', 'UNIT-FINAL100'))
        elif c == 'note': e = note(a[1], arg(a, '--instance'), arg(a, '--unit'))
        elif c == 'one-open': e = one_open(a[1], lst('--key'))
        elif c == 'sha-match': e = sha_match(a[1], arg(a, '--sha'))
        elif c == 'not-maker': e = not_maker(a[1], arg(a, '--unit'), '--json-only' in a)
        else: print(__doc__); return 2
    except (OSError, ValueError, IndexError) as ex:
        print(f'{c}: {type(ex).__name__}: {ex}'); return 2
    for x in e: print('FINDING', x)
    print(f'{c}: {"PASS" if not e else str(len(e)) + " finding(s)"}')
    return 1 if e else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
