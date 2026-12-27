def _record_tree(tmp):
    """tmp/ws/projects/sz/draft with a copy of film_gate.py; returns (proj, gate path)."""
    ws = tempfile.mkdtemp(prefix='deliver-', dir=tmp)
    proj = os.path.join(ws, 'projects', 'sz')
    os.makedirs(os.path.join(proj, 'draft'))
    os.makedirs(os.path.join(proj, 'kit'))
    shutil.copy(os.path.join(HERE, 'film_gate.py'), os.path.join(proj, 'draft', 'film_gate.py'))
    return proj, os.path.join(proj, 'draft', 'film_gate.py')


def _chunk(proj, unit, cid, sha='b' * 64):
    d = os.path.join(proj, 'draft', unit, cid)
    os.makedirs(d, exist_ok=True)
    json.dump({'blend_sha256': sha, 'unit': unit, 'chunk': cid}, open(os.path.join(d, 'manifest.json'), 'w'))
    return d


def _gate(g, *args):
    return subprocess.run([sys.executable, g] + list(args), capture_output=True, text=True, timeout=120)


def _rec(g, unit, cid, name, passes):
    return _gate(g, 'record', unit, cid, name, '--', sys.executable, '-c', 'raise SystemExit(%d)' % (0 if passes else 3))


def _report(proj, name, rep):
    out = os.path.join(proj, 'out', name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(b'fake mp4 ' + name.encode())
    json.dump(dict(rep, out=out), open(out + '.report.json', 'w'))
    return out


def test_film_gate(tmp):
    import importlib.util
    spec = importlib.util.spec_from_file_location('film_gate_t', os.path.join(HERE, 'film_gate.py'))
    G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    src = open(os.path.join(HERE, 'film_gate.py')).read()
    ok('gate: no bypass flag or environment override', 'os.environ' not in src and 'getenv' not in src and '--force' not in src
       and '--skip' not in src and '--bypass' not in src)
    ok('gate: draft/still never run kit/ci.py (Blender never waits on code tests)', "'--require'" not in src and 'subprocess.run([sys.executable, CI' not in src)
    ok('gate: required film checks are draft-frames + every-frame-compare', G.REQUIRED == ('draft-frames', 'every-frame-compare'), G.REQUIRED)
    ok('gate: ci_info on a missing ci-last.json is information, never a verdict',
       'information only' in G.ci_info(os.path.join(tmp, 'nope.json')))
    # every code-test state (film FAIL, crash, missing, signal...) -> render_chunk proceeds: Blender + prep + frame check
    for mode in ('film_fail', 'report_fail_only', 'ok', 'crash', 'exit0_no_verdict', 'exit0_refused_line', 'exit2',
                 'signal', 'missing'):
        proj, marker, blend = _gate_tree(tmp, mode)
        r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                           capture_output=True, text=True, timeout=120)
        calls = open(os.path.join(proj, 'draft', 'draft_core.py.calls')).read() if os.path.exists(
            os.path.join(proj, 'draft', 'draft_core.py.calls')) else ''
        logp = os.path.join(proj, 'draft', 'film-gate-log.jsonl')
        recs = [json.loads(l) for l in open(logp).read().splitlines()] if os.path.exists(logp) else []
        fc = os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')
        chk = json.load(open(fc))['checks'] if os.path.exists(fc) else {}
        ok('render_chunk, code tests %s: Blender ran, prep + frame check ran, exit 0' % mode,
           os.path.exists(marker) and 'prep u9 c01' in calls and 'check u9 c01' in calls and r.returncode == 0,
           (r.returncode, calls, r.stdout[-300:], r.stderr[-300:]))
        ok('render_chunk, code tests %s: gate logged ADMIT (information only), draft-frames PASS recorded beside the draft' % mode,
           any(x.get('entry') == 'draft' and x.get('verdict') == 'ADMIT' and 'information only' in x.get('reason', '') for x in recs)
           and chk.get('draft-frames', {}).get('verdict') == 'PASS' and chk['draft-frames'].get('blend_sha256') == 'a' * 64,
           (recs, chk))
    # the frame check failing is recorded FAIL and render_chunk exits non-zero
    proj, marker, blend = _gate_tree(tmp, 'ok'); open(os.path.join(proj, 'draft', 'CHECK-FAILS'), 'w').close()
    r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    chk = json.load(open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')))['checks']
    ok('render_chunk, frame check fails: recorded FAIL beside the draft, exit non-zero',
       r.returncode != 0 and chk['draft-frames']['verdict'] == 'FAIL', (r.returncode, chk))
    # film_gate.py itself missing -> render_chunk refuses (python3 exit 2 -> 4), no Blender
    proj, marker, blend = _gate_tree(tmp, 'ok'); os.remove(os.path.join(proj, 'draft', 'film_gate.py'))
    r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    ok('render_chunk with film_gate.py deleted: exit 4, no Blender', r.returncode == 4 and not os.path.exists(marker), (r.returncode, r.stderr[-200:]))
    # busy slot still answers SLOT BUSY (3) before the gate
    proj, marker, blend = _gate_tree(tmp, 'film_fail')
    lk = os.path.join(proj, 'render-slot', 'blender.lock')
    r = subprocess.run(['flock', lk, 'bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u9', 'c01', blend, '12'],
                       capture_output=True, text=True, timeout=120)
    ok('render_chunk with slot held: SLOT BUSY exit 3 before the gate', r.returncode == 3 and 'SLOT BUSY' in r.stdout
       and not os.path.exists(os.path.join(proj, 'draft', 'film-gate-log.jsonl')), (r.returncode, r.stdout[-200:]))
    # Unit 2 draft path dry run with REAL draft_core + CHUNKS.json, fake Blender: whatever the code tests say,
    # Blender gets exactly the real u2 c01 frame args.
    for mode in ('ok', 'film_fail'):
        proj, marker, blend = _gate_tree(tmp, mode, real_core=True)
        real_args = subprocess.run([sys.executable, os.path.join(proj, 'draft', 'draft_core.py'), 'blender-args', 'u2',
                                    'c01', '--frames', '2748', '--step', '3'], cwd=proj, capture_output=True, text=True).stdout.strip()
        r = subprocess.run(['bash', os.path.join(proj, 'draft', 'render_chunk.sh'), 'u2', 'c01', blend, '2748'],
                           capture_output=True, text=True, timeout=300)
        got = open(marker).read() if os.path.exists(marker) else ''
        ok('Unit 2 dry run (real draft_core, u2 c01), code tests %s: Blender called with the real frame args + draft params' % mode,
           real_args != '' and real_args in got and '--step 3 --percent 40 --samples 1' in got and '-P draft/draft_preset.py' in got,
           (real_args[:80], got[:300], r.stdout[-300:], r.stderr[-300:]))
    # chunk stills: the printed command still starts with film_gate still, which now admits whatever CI says
    import chunk_stills as CS
    still, cmd = CS.render_command(9, 'U9-C1', 7, 'x.blend')
    ok('chunk_stills command starts with film_gate still u9 U9-C1 && before mkdir/flock/Blender',
       cmd.startswith('python3 %s still u9 U9-C1 && mkdir -p ' % os.path.join(CS.PROJECT, 'draft', 'film_gate.py'))
       and cmd.index('film_gate.py') < cmd.index('flock -n') < cmd.index(CS.BLENDER + ' -b'), cmd[:200])
    proj, marker, blend = _gate_tree(tmp, 'film_fail')
    gcmd = cmd.split(' && ')[0].replace(os.path.join(CS.PROJECT, 'draft', 'film_gate.py'), os.path.join(proj, 'draft', 'film_gate.py'))
    r = subprocess.run(['bash', '-c', gcmd + ' && touch ' + marker], capture_output=True, text=True, timeout=120)
    ok('chunk_stills gate part, code tests failing: chain continues (exit 0), next step runs',
       r.returncode == 0 and os.path.exists(marker), (r.returncode, r.stderr[-200:]))

    # ---- record + deliver: the one refusal, at delivery
    proj, g = _record_tree(tmp)
    r = _rec(g, 'u9', 'c01', 'draft-frames', True)
    ok('record with no manifest (chunk never drawn): refused 4 by name', r.returncode == 4 and 'never drawn' in r.stderr, (r.returncode, r.stderr))
    _chunk(proj, 'u9', 'c01')
    r = _gate(g, 'record', 'u9', 'c01', 'Bad Name', '--', 'true')
    ok('record with a malformed check name: refused 4', r.returncode == 4, r.stderr)
    r = _gate(g, 'record', 'u9', 'c01', 'draft-frames', '--')
    ok('record with no command: refused 4', r.returncode == 4, r.stderr)
    r = _rec(g, 'u9', 'c01', 'every-frame-compare', False)
    ok('record of a failing check: exit = check rc (3), verdict FAIL written', r.returncode == 3 and
       json.load(open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json')))['checks']['every-frame-compare']['verdict'] == 'FAIL', r)
    _rec(g, 'u9', 'c01', 'draft-frames', True)
    out = _report(proj, 'u9-c01.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'b' * 64})
    dest = os.path.join(proj, 'delivered', 'u9-c01.mp4')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, every-frame-compare FAIL: refused 4 naming the check, nothing copied',
       r.returncode == 4 and 'film check every-frame-compare FAIL' in r.stderr and not os.path.exists(dest), (r.returncode, r.stderr))
    os.remove(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json'))
    _rec(g, 'u9', 'c01', 'draft-frames', True)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, every-frame-compare never recorded: refused naming the missing required check',
       r.returncode == 4 and 'required film check every-frame-compare not recorded' in r.stderr and not os.path.exists(dest), r.stderr)
    _rec(g, 'u9', 'c01', 'every-frame-compare', True)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, both required PASS on the current manifest: admitted, file copied byte-identical',
       r.returncode == 0 and os.path.exists(dest) and open(dest, 'rb').read() == open(out, 'rb').read(), (r.returncode, r.stderr))
    last = json.loads(open(os.path.join(proj, 'draft', 'film-gate-log.jsonl')).read().splitlines()[-1])
    ok('deliver admission logged with the delivered SHA-256', last.get('entry') == 'deliver' and last.get('verdict') == 'ADMIT'
       and len(last.get('sha256', '')) == 64, last)
    os.remove(dest)
    _rec(g, 'u9', 'c01', 'unit-gate', False)
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, an extra recorded film check FAILED (required ones PASS): refused naming it',
       r.returncode == 4 and 'film check unit-gate FAIL' in r.stderr and not os.path.exists(dest), r.stderr)
    _rec(g, 'u9', 'c01', 'unit-gate', True)
    _chunk(proj, 'u9', 'c01', sha='b' * 64)   # re-written manifest (new draft) with same blend: content identical
    m = os.path.join(proj, 'draft', 'u9', 'c01', 'manifest.json')
    json.dump({'blend_sha256': 'b' * 64, 'unit': 'u9', 'chunk': 'c01', 'redrawn': 1}, open(m, 'w'))
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, chunk re-drawn after its checks passed (manifest changed): refused, PASS belongs to an older draft',
       r.returncode == 4 and 'older draft' in r.stderr and not os.path.exists(dest), r.stderr)
    for n in ('draft-frames', 'every-frame-compare', 'unit-gate'):
        _rec(g, 'u9', 'c01', n, True)
    out2 = _report(proj, 'u9-c01-otherblend.mp4', {'kind': 'chunk', 'unit': 'u9', 'chunk': 'c01', 'blend_sha256': 'c' * 64})
    r = _gate(g, 'deliver', out2 + '.report.json', dest)
    ok('deliver, report assembled from a different blend than the frames: refused', r.returncode == 4 and 'assembled from blend' in r.stderr, r.stderr)
    open(os.path.join(proj, 'draft', 'u9', 'c01', 'film-checks.json'), 'w').write('{not json')
    r = _gate(g, 'deliver', out + '.report.json', dest)
    ok('deliver, corrupt film-checks.json: refused', r.returncode == 4 and 'unreadable' in r.stderr, r.stderr)
    for n in ('draft-frames', 'every-frame-compare'):
        _rec(g, 'u9', 'c01', n, True)
    # unit report: c01 passes, c02 drawn but compare failed
    _chunk(proj, 'u9', 'c02')
    _rec(g, 'u9', 'c02', 'draft-frames', True); _rec(g, 'u9', 'c02', 'every-frame-compare', False)
    uout = _report(proj, 'u9-unit.mp4', {'kind': 'unit', 'unit': 'u9', 'chunks': ['c01', 'c02'], 'blend_sha256': 'b' * 64,
                                         'chunk_blend_sha256': {'c01': 'b' * 64, 'c02': 'b' * 64}})
    r = _gate(g, 'deliver', uout + '.report.json', dest)
    ok('deliver unit, one chunk (c02) failed its compare: refused naming u9 c02 only',
       r.returncode == 4 and 'u9 c02: film check every-frame-compare FAIL' in r.stderr and 'u9 c01:' not in r.stderr, r.stderr)
    # joined: earlier locked part (no draft report) + this unit's draft
    locked = os.path.join(proj, 'locked', 'Units-01-02.mp4'); os.makedirs(os.path.dirname(locked)); open(locked, 'wb').write(b'locked')
    jout = _report(proj, 'joined.mp4', {'kind': 'joined', 'parts': [locked, uout], 'audio': 'a.wav'})
    r = _gate(g, 'deliver', jout + '.report.json', dest)
    ok('deliver joined, its draft part has a failed chunk: refused', r.returncode == 4 and 'u9 c02' in r.stderr, r.stderr)
    _rec(g, 'u9', 'c02', 'every-frame-compare', True)
    r = _gate(g, 'deliver', jout + '.report.json', dest)
    ok('deliver joined, all draft chunks PASS: admitted; the locked part listed as not judged',
       r.returncode == 0 and os.path.exists(dest) and 'not judged' in r.stdout and 'Units-01-02.mp4' in r.stdout, (r.returncode, r.stdout, r.stderr))
    os.remove(dest)
    j2 = _report(proj, 'joined-locked-only.mp4', {'kind': 'joined', 'parts': [locked], 'audio': 'a.wav'})
    r = _gate(g, 'deliver', j2 + '.report.json', dest)
    ok('deliver joined with no draft part at all: refused (nothing to judge)', r.returncode == 4 and 'nothing to judge' in r.stderr, r.stderr)
    r = _gate(g, 'deliver', uout, dest)
    ok('deliver given the mp4 instead of its .report.json: refused 4', r.returncode == 4, r.stderr)
    r = _gate(g, 'bogus', 'x')
    ok('unknown entry: usage, exit 4', r.returncode == 4 and 'usage' in r.stderr, r.stderr)
