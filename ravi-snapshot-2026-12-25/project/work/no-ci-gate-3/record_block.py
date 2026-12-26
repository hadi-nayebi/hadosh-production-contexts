def _refuse(unit, chunk, name, why):
    print('FILM CHECK RECORD REFUSED (%s %s %s): %s' % (unit, chunk, name, why), file=sys.stderr)
    log({'entry': 'record', 'unit': unit, 'chunk': chunk, 'check': name, 'verdict': 'REFUSED', 'reason': why})
    return REFUSED


def record(unit, chunk, name, cmd):
    """Required checks (draft-frames, every-frame-compare) take NO command: film_gate builds them. Extra film checks
    (unit-gate, screen-floors, ...) keep `-- CMD...` and count only as a recorded FAIL that refuses delivery."""
    if not name or set(name) - NAME_OK:
        print('film gate record: check name %r must be lowercase letters, digits, dashes' % name, file=sys.stderr)
        return REFUSED
    if not (safe_name(unit) and safe_name(chunk)):
        print('film gate record: unit/chunk %r %r must be lowercase letters, digits, dashes' % (unit, chunk), file=sys.stderr)
        return REFUSED
    if name in REQUIRED and cmd:
        return _refuse(unit, chunk, name, 'required check %s takes no command: film_gate builds it (draft-frames from '
                       'the chunk manifest, every-frame-compare from draft/%s/%s); got %r' % (name, unit, PIN, ' '.join(cmd[:4])))
    if name not in REQUIRED and not cmd:
        print('film gate record: no command after -- for extra check %s' % name, file=sys.stderr)
        return REFUSED
    folder = chunk_folder(unit, chunk)
    bind, why = manifest_binding(folder)
    if bind is None:
        return _refuse(unit, chunk, name, why)
    extra, pin, m, facts = {}, None, None, None
    if name == 'draft-frames':
        argv, why = draft_frames_argv(unit, chunk)
        if argv is None:
            return _refuse(unit, chunk, name, why)
        cmd = [sys.executable] + argv
    elif name == 'every-frame-compare':
        m, why = chunk_manifest(unit, chunk)
        pin, pin_sha, why2 = (None, None, why) if m is None else read_pin(unit)
        if pin is None:
            return _refuse(unit, chunk, name, why2)
        script = os.path.join(PROJECT, pin['script'])
        if sha256(script) != pin['script_sha256']:
            return _refuse(unit, chunk, name, 'compare script %s edited after it was pinned (sha256 %s.. != pin %s..)' % (
                pin['script'], sha256(script)[:12], pin['script_sha256'][:12]))
        facts, why = compare_inputs(unit, chunk, pin, m)
        if facts is None:
            return _refuse(unit, chunk, name, why)
        proof = os.path.join(folder, PROOF)
        if os.path.lexists(proof):
            os.unlink(proof)     # the proof judged is the one this run writes, never an older or foreign file
        cmd = [sys.executable] + compare_argv(pin, proof)
        extra = {'pin_sha256': pin_sha, 'script_sha256': pin['script_sha256'],
                 'gen_source_sha256': facts['gen_source_sha256'], 'gen_files_sha256': facts['gen_files_sha256'],
                 'ref_files_sha256': facts['ref_files_sha256']}
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=PROJECT, capture_output=True, text=True)
        rc, out = r.returncode, (r.stdout or '') + (r.stderr or '')
    except OSError as e:
        rc, out = 127, 'could not start: %s' % e
    sys.stdout.write(out)
    reason = None
    if name == 'every-frame-compare':
        dd = os.path.join(PROJECT, pin['dump_dir'])
        if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:
            reason = 'compare script changed during the run'
        elif dump_files(dd, pin['gen_label']) != facts['gen_files_sha256'] or dump_files(dd, pin['ref_label']) != facts['ref_files_sha256']:
            reason = 'a dump file changed during the compare run'
        else:
            reason = proof_problem(os.path.join(folder, PROOF), pin, m) if rc == 0 else None
        pp = os.path.join(folder, PROOF)
        extra['proof_sha256'] = sha256(pp) if os.path.isfile(pp) else None
        if reason and rc == 0:
            rc = 1
    verdict = 'PASS' if rc == 0 else 'FAIL'
    checks, _ = read_checks(folder)
    checks = checks if checks is not None else {}   # a corrupt record is replaced, never merged into
    tail = [l for l in out.splitlines() if l.strip()][-5:] + (['film gate: ' + reason] if reason else [])
    checks[name] = dict({'verdict': verdict, 'rc': rc, 'cmd': cmd, 'time': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                         'seconds': round(time.time() - t0, 1), 'blend_sha256': bind[0], 'manifest_sha256': bind[1],
                         'built_by': 'film_gate' if name in REQUIRED else 'caller', 'tail': tail}, **extra)
    tmp = os.path.join(folder, CHECKS_FILE + '.tmp')
    with open(tmp, 'w') as f:
        json.dump({'unit': unit, 'chunk': chunk, 'checks': checks}, f, indent=1)
    os.replace(tmp, os.path.join(folder, CHECKS_FILE))
    log(dict({'entry': 'record', 'unit': unit, 'chunk': chunk, 'check': name, 'verdict': verdict, 'rc': rc},
             **({'reason': reason} if reason else {})))
    print('FILM CHECK %s %s %s: %s (rc %d)%s' % (unit, chunk, name, verdict, rc, (' - ' + reason) if reason else ''))
    return rc
