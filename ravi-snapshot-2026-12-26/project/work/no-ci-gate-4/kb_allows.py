# Equivalent-mutant triage for kb_catalogue.py (KIT-BUILD-NO-CI-GATE-4). Each allow names one (shape, label) + reason.
# Labels are taken from kb.probe on the same base, kept only when they match a rule below; anything else must be killed.
def _labels(check, base):
    r = kb.probe(check, base)
    return [(sid, lab) for sid, v in r.items() if isinstance(v, dict) for lab in v.get('passed_wrong', [])]
UNJUDGED = ('writes', 'cwd', 'pycache_prefix', 'listings')
def _trace_reason(sid, lab):
    head = lab.split(' ')[0].split('.')[0]
    if head in UNJUDGED or lab.startswith(UNJUDGED):
        return 'trace field %s is diagnostic: writes/cwd/pycache_prefix/listings never feed the verdict (listings recorded, not judged - stated limit)' % head
    if lab.startswith('reads entry') and lab.endswith('dropped') and lab != 'reads entry 0 dropped':
        return 'a read dropped from the trace removes an influence; only extra reads can change a verdict (script read is required, entry 0 is killed)'
    if sid == 'wrong_container' and ("'reads' -> 'writes'" in lab or "'writes' -> 'reads'" in lab):
        return 'moving a judged read into the unjudged writes list removes it (same as dropping); a write moved into reads is the proof path, which is the compare\'s own output'
    return None
def _allows(check, base, rule):
    out = {}
    for sid, lab in _labels(check, base):
        why = rule(sid, lab)
        if why:
            out[(sid, lab)] = why
    return out
PROOF_KW = {'allow_surviving': {('set_equality_both_ways', '<root> extra entry invented'): 'a proof may carry extra fields (mapped counts, fails list, notes); only job/verdict/n_fails/frames/fails are judged'}}
_INPUT_WHY = 'fewer pinned inputs at this reader is not a hole: the traced run FAILS any project read missing from the pin (selftest: pin missing a file the compare reads)'
INPUTS_KW = {'allow_surviving': {('missing_vs_empty', 'inputs_sha256 set {}'): _INPUT_WHY}}
for _f in ('fades', 'intended-differences', 'layout', 'look', 'render'):
    INPUTS_KW['allow_surviving'][('missing_vs_empty', "inputs_sha256.'unit2-build/spec/%s.json' deleted" % _f)] = _INPUT_WHY
    INPUTS_KW['allow_surviving'][('set_equality_both_ways', "inputs_sha256.'unit2-build/spec/%s.json' container/entry deleted" % _f)] = _INPUT_WHY
TRACE_LATE = True   # trace allows need the live base: computed inside kb_catalogue via _allows(trace_ok, base_t, _trace_reason)
