PYTHONS = ('python3', 'python')
# ---- REQUIRED checks take NO caller-supplied command (KIT-BUILD-NO-CI-GATE-3, redesign after two rejected rounds).
# Root cause of rounds 1-2: delivery trusted a command line as evidence (`-- true`, then `--help`, `--root elsewhere`,
# `--selftest`, `--ref fix1 --gen fix1`, `compare_extras2.py` all recorded PASS without judging the chunk). Now
# film_gate itself builds each required check from data it owns:
#   draft-frames         `draft_core.py check` built from the chunk manifest (unit, chunk, step, percent, samples,
#                        blend) + the unit's chunk table length; delivery rebuilds it and requires the exact argv.
#   every-frame-compare  the per-unit pin draft/<unit>/compare.json (script + its SHA-256, dump folder, GEN/reference
#                        labels, reference header + file SHA-256s, args template). film_gate checks the dumps ITSELF
#                        (GEN header source SHA-256 == chunk manifest blend_sha256, reference == pin, both cover the
#                        chunk's frames, no dump file changes during the run), runs the pinned script with its own
#                        fresh --out path, and counts PASS only when rc 0 AND that proof says PASS for the chunk range.
PIN = 'compare.json'
PIN_KEYS = {'unit', 'script', 'script_sha256', 'dump_dir', 'gen_label', 'ref_label', 'ref_source_sha256',
            'ref_files_sha256', 'args', 'proof_job', 'note'}
PIN_OPTIONAL = {'note'}
PIN_FLAGS = ('--gen', '--ref', '--out')                 # the only literal options a pinned args template may hold
PIN_PLACEHOLDERS = ('{dump_dir}', '{gen}', '{ref}', '{out}')
LABEL_OK = NAME_OK | set('_')
COMPARE_PREFIX, COMPARE_SUFFIX = 'compare_gen_', '.py'  # a unit's GEN compare: unit<N>-build/compare_gen_*.py
PROOF = 'compare-proof.json'
MANIFEST_KEYS = {'unit', 'chunk', 'start', 'end', 'percent', 'step', 'samples', 'blend', 'blend_sha256', 'inputs'}


def _project_file(arg):
    """Real path of a script argument inside this project, or None (outside, missing, symlink, not a file)."""
    if not isinstance(arg, str) or not arg:
        return None
    p = arg if os.path.isabs(arg) else os.path.join(PROJECT, arg)
    if os.path.islink(p) or not os.path.isfile(p):
        return None
    r = os.path.realpath(p)
    return r if r.startswith(PROJECT + os.sep) else None


def _int(v):
    return type(v) is int


def chunk_manifest(unit, chunk):
    """(manifest, None) for draft/<unit>/<chunk>/manifest.json in draft_core's full shape naming this unit/chunk,
    else (None, reason)."""
    mp = os.path.join(chunk_folder(unit, chunk), MANIFEST)
    if not os.path.isfile(mp):
        return None, 'no %s in %s (chunk never drawn by render_chunk.sh)' % (MANIFEST, chunk_folder(unit, chunk))
    try:
        m = json.load(open(mp))
    except (OSError, ValueError) as e:
        return None, 'manifest unreadable (%s)' % e.__class__.__name__
    if not isinstance(m, dict) or set(m) != MANIFEST_KEYS:
        return None, 'manifest keys %r are not the draft_core manifest' % (sorted(m) if isinstance(m, dict) else m,)
    if m['unit'] != unit or m['chunk'] != chunk:
        return None, 'manifest names %r %r, not %s %s' % (m['unit'], m['chunk'], unit, chunk)
    if not all(_int(m[k]) for k in ('start', 'end', 'percent', 'step', 'samples')) or not 1 <= m['start'] <= m['end']:
        return None, 'manifest start/end/percent/step/samples are not integers with start <= end'
    if not (_is_sha(m['blend_sha256']) and isinstance(m['blend'], str) and os.path.isabs(m['blend'])):
        return None, 'manifest blend/blend_sha256 malformed (absolute path + 64-hex)'
    return m, None


def unit_frames(unit):
    """(frames, None) from draft/<unit>/chunks.json (the table draft_core validates), else (None, reason)."""
    p = os.path.join(DRAFT, unit, 'chunks.json')
    try:
        n = json.load(open(p))['frames']
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, 'chunk table %s unreadable (%s)' % (p, e.__class__.__name__)
    return (n, None) if _int(n) and n >= 2 else (None, 'chunk table %s frames %r not an int >= 2' % (p, n))


def draft_frames_argv(unit, chunk):
    """(argv without the interpreter, None) for draft-frames, built ONLY from the chunk manifest + table."""
    m, why = chunk_manifest(unit, chunk)
    if m is None:
        return None, why
    n, why = unit_frames(unit)
    if n is None:
        return None, why
    return [os.path.join(DRAFT, 'draft_core.py'), 'check', unit, chunk, '--frames', str(n), '--step', str(m['step']),
            '--percent', str(m['percent']), '--samples', str(m['samples']), '--blend', m['blend']], None


def read_pin(unit):
    """(pin, pin_sha256, None) for draft/<unit>/compare.json, validated; else (None, None, reason)."""
    p = os.path.join(DRAFT, unit, PIN)
    if not os.path.isfile(p) or os.path.islink(p):
        return None, None, 'no compare pin %s (whoever writes the unit GEN compare writes its pin)' % p
    try:
        pin = json.load(open(p))
    except (OSError, ValueError) as e:
        return None, None, 'compare pin %s unreadable (%s)' % (p, e.__class__.__name__)
    if not isinstance(pin, dict) or not (PIN_KEYS - PIN_OPTIONAL) <= set(pin) <= PIN_KEYS:
        return None, None, 'compare pin %s keys %r != %r' % (p, sorted(pin) if isinstance(pin, dict) else pin,
                                                            sorted(PIN_KEYS))
    if pin['unit'] != unit:
        return None, None, 'compare pin %s names unit %r' % (p, pin['unit'])
    m = unit[1:] if unit.startswith('u') else ''
    s = pin['script']
    want_dir = os.path.join(PROJECT, 'unit%s-build' % m)
    real = _project_file(s) if isinstance(s, str) and not os.path.isabs(s) else None
    if not (m.isdigit() and real and os.path.dirname(real) == want_dir and os.path.basename(real).startswith(
            COMPARE_PREFIX) and real.endswith(COMPARE_SUFFIX)):
        return None, None, 'compare pin script %r is not a regular unit%s-build/%s*%s file (the GEN compare)' % (
            s, m or '<N>', COMPARE_PREFIX, COMPARE_SUFFIX)
    if not (_is_sha(pin['script_sha256']) and _is_sha(pin['ref_source_sha256'])):
        return None, None, 'compare pin script_sha256/ref_source_sha256 not 64-hex'
    for k in ('gen_label', 'ref_label'):
        if not (isinstance(pin[k], str) and pin[k] and not set(pin[k]) - LABEL_OK):
            return None, None, 'compare pin %s %r unsafe' % (k, pin[k])
    if pin['gen_label'] == pin['ref_label']:
        return None, None, 'compare pin gen_label == ref_label %r: that judges the reference against itself' % pin['ref_label']
    dd = pin['dump_dir']
    if not (isinstance(dd, str) and not os.path.isabs(dd) and os.path.realpath(os.path.join(PROJECT, dd)).startswith(
            PROJECT + os.sep) and os.path.isdir(os.path.join(PROJECT, dd))):
        return None, None, 'compare pin dump_dir %r is not a folder inside the project' % (dd,)
    rf = pin['ref_files_sha256']
    if not (isinstance(rf, dict) and rf and all(isinstance(k, str) and k.startswith(pin['ref_label'] + '.') and _is_sha(v)
                                              for k, v in rf.items()) and (pin['ref_label'] + '.json') in rf):
        return None, None, 'compare pin ref_files_sha256 must map every %s.* reference dump file to its SHA-256' % pin['ref_label']
    a = pin['args']
    if not (isinstance(a, list) and a and all(isinstance(x, str) for x in a)):
        return None, None, 'compare pin args is not a list of text'
    for x in a:
        if x.startswith('-') and x not in PIN_FLAGS:
            return None, None, 'compare pin args option %r not allowed (only %s): no --selftest/--help' % (x, ', '.join(PIN_FLAGS))
        if '{' in x and x not in PIN_PLACEHOLDERS:
            return None, None, 'compare pin args placeholder %r unknown (only %s)' % (x, ', '.join(PIN_PLACEHOLDERS))
    if a.count('{out}') != 1 or '--out' not in a or a.index('{out}') != a.index('--out') + 1:
        return None, None, 'compare pin args must pass exactly one --out {out} (film_gate chooses the proof path)'
    if not (isinstance(pin['proof_job'], str) and pin['proof_job']):
        return None, None, 'compare pin proof_job missing'
    return pin, sha256(p), None


def dump_files(dd, label):
    """{basename: sha256} of every <label>.* file in the dump folder."""
    return {f: sha256(os.path.join(dd, f)) for f in sorted(os.listdir(dd)) if f.startswith(label + '.')
            and os.path.isfile(os.path.join(dd, f))}


def _header(dd, label):
    try:
        h = json.load(open(os.path.join(dd, label + '.json')))
        return (h, None) if isinstance(h, dict) else (None, 'dump header %s.json is not an object' % label)
    except (OSError, ValueError) as e:
        return None, 'dump header %s.json unreadable (%s)' % (label, e.__class__.__name__)


def _covers(fr, start, end):
    return (isinstance(fr, list) and len(fr) == 2 and all(_int(x) for x in fr) and fr[0] <= start and end <= fr[1])


def compare_inputs(unit, chunk, pin, m):
    """(facts, None): the dumps film_gate judged before running the pinned compare; else (None, reason)."""
    dd = os.path.join(PROJECT, pin['dump_dir'])
    g, why = _header(dd, pin['gen_label'])
    if g is None:
        return None, why
    r, why = _header(dd, pin['ref_label'])
    if r is None:
        return None, why
    gs = (g.get('sha256_before'), g.get('sha256_after'))
    if not (_is_sha(gs[0]) and gs[0] == gs[1]):
        return None, 'GEN dump header sha256_before/after %r missing or differ' % (gs,)
    if gs[0] == pin['ref_source_sha256']:
        return None, 'GEN dump is of the reference blend itself (%s): the compare would judge the reference against itself' % gs[0][:12]
    if gs[0] != m['blend_sha256']:
        return None, 'GEN dump is of blend %s, but chunk %s %s was drawn from %s (proof from another blend)' % (
            gs[0][:12], unit, chunk, m['blend_sha256'][:12])
    rs = (r.get('sha256_before'), r.get('sha256_after'))
    if rs[0] != pin['ref_source_sha256'] or rs[1] != pin['ref_source_sha256']:
        return None, 'reference dump is of blend %s, not the pinned reference %s' % (str(rs[0])[:12], pin['ref_source_sha256'][:12])
    for side, h in (('GEN', g), ('reference', r)):
        if not _covers(h.get('frames'), m['start'], m['end']):
            return None, '%s dump frames %r do not cover chunk frames %d-%d' % (side, h.get('frames'), m['start'], m['end'])
    rf = dump_files(dd, pin['ref_label'])
    if rf != pin['ref_files_sha256']:
        return None, 'reference dump files differ from the pin (%s)' % ', '.join(sorted(
            set(rf) ^ set(pin['ref_files_sha256']) | {k for k in rf if rf[k] != pin['ref_files_sha256'].get(k)}))
    return {'gen_source_sha256': gs[0], 'gen_files_sha256': dump_files(dd, pin['gen_label']),
            'ref_files_sha256': rf}, None


def compare_argv(pin, out):
    sub = {'{dump_dir}': os.path.join(PROJECT, pin['dump_dir']), '{gen}': pin['gen_label'], '{ref}': pin['ref_label'],
           '{out}': out}
    return [os.path.join(PROJECT, pin['script'])] + [sub.get(x, x) for x in pin['args']]


def proof_problem(proof_path, pin, m):
    """None when the compare's own proof says PASS for this chunk's frames, else the reason."""
    try:
        pr = json.load(open(proof_path))
    except (OSError, ValueError) as e:
        return 'compare wrote no readable proof at %s (%s)' % (proof_path, e.__class__.__name__)
    if not isinstance(pr, dict) or pr.get('job') != pin['proof_job']:
        return 'proof job %r != pinned %r' % (pr.get('job') if isinstance(pr, dict) else None, pin['proof_job'])
    if pr.get('verdict') != 'PASS' or pr.get('n_fails') not in (0, None) or pr.get('fails'):
        return 'proof verdict %r (n_fails %r)' % (pr.get('verdict'), pr.get('n_fails'))
    if not _covers(pr.get('frames'), m['start'], m['end']):
        return 'proof frames %r do not cover chunk frames %d-%d' % (pr.get('frames'), m['start'], m['end'])
    return None


def required_problem(name, c, unit, chunk):
    """At delivery: None when a recorded REQUIRED check is film_gate's own run on THIS chunk as it stands now."""
    m, why = chunk_manifest(unit, chunk)
    if m is None:
        return why
    if name == 'draft-frames':
        want, why = draft_frames_argv(unit, chunk)
        if want is None:
            return why
        got = c.get('cmd')
        if not (isinstance(got, list) and got[1:] == want):
            return 'recorded command is not the one film_gate builds from the manifest (got %r)' % (
                ' '.join(got[1:4]) if isinstance(got, list) else got,)
        return None
    pin, pin_sha, why = read_pin(unit)
    if pin is None:
        return why
    if c.get('pin_sha256') != pin_sha:
        return 'recorded under another compare pin (pin changed since): rerun'
    if sha256(os.path.join(PROJECT, pin['script'])) != pin['script_sha256']:
        return 'compare script %s edited after it was pinned' % pin['script']
    if c.get('script_sha256') != pin['script_sha256']:
        return 'recorded run used script %s.., pin says %s..' % (str(c.get('script_sha256'))[:12], pin['script_sha256'][:12])
    if c.get('gen_source_sha256') != m['blend_sha256']:
        return 'compare judged blend %s.., chunk drawn from %s..' % (str(c.get('gen_source_sha256'))[:12], m['blend_sha256'][:12])
    pp = os.path.join(chunk_folder(unit, chunk), PROOF)
    if not os.path.isfile(pp) or sha256(pp) != c.get('proof_sha256'):
        return 'compare proof %s missing or changed since it was recorded' % pp
    return proof_problem(pp, pin, m)
