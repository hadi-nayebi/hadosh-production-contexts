"""REV-SYS-CI-GREEN-U3-3: NEW permissive mutants of drift_check gate/render
classification, not in rev-ci-green-u3/probe_full.py or rev-ci-green-u3-2/probe.py.
Each mutant is also checked for equivalence over a value set (so an equivalent
mutant is reported as such, not as a hole)."""
import os, sys, re
OPS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, OPS); os.chdir(OPS)
import drift_check as D, test_drift as T
KEYS = ('_is_review_job', '_KNOWN_TYPES', '_type_tokens', '_marker', '_GATE_ID', '_RENDER_ID',
        '_is_render_job', '_is_gate_job', '_admission_role')
orig = {k: getattr(D, k) for k in KEYS}
O = orig

class SearchRe:            # .fullmatch -> .match (prefix-anchored only)
    def __init__(s, r): s.r = r
    def fullmatch(s, x): return s.r.match(x)
class SearchAny:           # .fullmatch -> .search (substring)
    def __init__(s, r): s.r = r
    def fullmatch(s, x): return s.r.search(x)

def gate_with(pred_marker=None, toks_ok=None, idfn=None):
    def g(j):
        i = (idfn or (lambda j: str(j.get('id', '')).strip().upper()))(j)
        m = pred_marker(j) if pred_marker else D._marker(j) == 'film_gate'
        if not (O['_GATE_ID'].fullmatch(i) or m): return False
        t = O['_type_tokens'](j)
        ok = toks_ok(t) if toks_ok else (bool(t) and t <= O['_KNOWN_TYPES'])
        return ok and not O['_is_review_job'](j)
    return g

def render_with(marker=None, kind=None):
    def r(j):
        if not isinstance(j, dict): return False
        i = str(j.get('id', '')).strip().upper()
        m = marker(j) if marker else O['_marker'](j) == 'render'
        k = kind(j) if kind else 'render_kind' in j
        return bool(O['_RENDER_ID'].fullmatch(i)) or m or k
    return r

muts = {
 # id grammar widened / anchoring loosened
 "render_id_prefix_match":   ('_RENDER_ID', SearchRe(O['_RENDER_ID'])),
 "gate_id_prefix_match":     ('_GATE_ID', SearchRe(O['_GATE_ID'])),
 "render_id_substring":      ('_RENDER_ID', SearchAny(O['_RENDER_ID'])),
 "gate_id_substring":        ('_GATE_ID', SearchAny(O['_GATE_ID'])),
 "render_id_RENDER-anyword": ('_RENDER_ID', re.compile(r"(?:RENDER-(?:\w+|S\d+(?:-U\d+)?)|R?U\d+-RENDER)(?:-\d+)?")),
 "render_id_any_prefix_U-RENDER": ('_RENDER_ID', re.compile(r"(?:RENDER-(?:U\d+|S\d+(?:-U\d+)?)|\w*U\d+-RENDER)(?:-\d+)?")),
 "render_id_suffix_any":     ('_RENDER_ID', re.compile(r"(?:RENDER-(?:U\d+|S\d+(?:-U\d+)?)|R?U\d+-RENDER)(?:-\w+)?")),
 "gate_id_unit_digits_opt":  ('_GATE_ID', re.compile(r"(?:GATE-U\d*(?:-(?:GEN|PRERENDER|FRESH))?|U\d*-GEN-EVALDUMP)(?:-\d+)?")),
 "gate_id_suffix_anyword":   ('_GATE_ID', re.compile(r"(?:GATE-U\d+(?:-[A-Z]+)?|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
 "gate_id_GATE-anything-U":  ('_GATE_ID', re.compile(r"(?:GATE-\w*U\d+(?:-(?:GEN|PRERENDER|FRESH))?|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
 # markers loosened
 "gate_marker_substring":    ('_is_gate_job', gate_with(pred_marker=lambda j: 'film_gate' in D._marker(j))),
 "gate_marker_dash_norm":    ('_is_gate_job', gate_with(pred_marker=lambda j: D._marker(j).replace('-', '_').replace(' ', '_') == 'film_gate')),
 "gate_marker_startswith_film": ('_is_gate_job', gate_with(pred_marker=lambda j: D._marker(j).startswith('film'))),
 "gate_marker_any_truthy":   ('_is_gate_job', gate_with(pred_marker=lambda j: bool(D._marker(j)))),
 "render_marker_startswith": ('_is_render_job', render_with(marker=lambda j: O['_marker'](j).startswith('render'))),
 "render_marker_substring":  ('_is_render_job', render_with(marker=lambda j: 'render' in O['_marker'](j))),
 # render_kind key loosened
 "render_key_any_render_key":('_is_render_job', render_with(kind=lambda j: any('render' in str(k) for k in j if k != 'id'))),
 "render_key_case_insens":   ('_is_render_job', render_with(kind=lambda j: any(str(k).strip().lower() == 'render_kind' for k in j))),
 # type acceptance loosened
 "gate_empty_type_ok":       ('_is_gate_job', gate_with(toks_ok=lambda t: t <= O['_KNOWN_TYPES'])),
 "gate_type_ignored":        ('_is_gate_job', gate_with(toks_ok=lambda t: True)),
 "gate_known_minus_review_check": ('_is_gate_job', gate_with(toks_ok=lambda t: bool(t) and (t - {'banana'}) <= O['_KNOWN_TYPES'])),
 "tokens_list_nonstr_str":   ('_type_tokens', lambda j: {t for p in (j.get('type') if isinstance(j.get('type'), (list, tuple)) else [j.get('type')])
                                              for t in re.split(r"[^a-z]+", str(p).strip().lower()) if t}),
 "tokens_non_list_any_str":  ('_type_tokens', lambda j: {t for t in re.split(r"[^a-z]+", str(j.get('type') or '').strip().lower()) if t}),
 "known_add_test":           ('_KNOWN_TYPES', {"build", "ops", "research", "publish", "review", "test"}),
 "known_add_preview_draft":  ('_KNOWN_TYPES', {"build", "ops", "research", "publish", "review", "draft"}),
 # review exclusion loosened
 "review_REV_without_dash":  ('_is_review_job', lambda j: 'review' in O['_type_tokens'](j) or str(j.get('id', '')).strip().upper().startswith('REV')),
 "review_only_first_token_sorted": ('_is_review_job', lambda j: (sorted(O['_type_tokens'](j)) or [''])[0] == 'review' or str(j.get('id', '')).strip().upper().startswith('REV-')),
 "review_type_only_no_prefix": ('_is_review_job', lambda j: 'review' in O['_type_tokens'](j)),
 # id normalisation loosened
 "gate_id_no_upper":         ('_is_gate_job', gate_with(idfn=lambda j: str(j.get('id', '')).strip())),
 "gate_id_nonstr_id":        ('_is_gate_job', gate_with(idfn=lambda j: str(j.get('id', '')).strip().upper().replace('_', '-'))),
}

def run():
    f = []; T._render_deps_table(f); return f

# value set for equivalence: ids x types x markers x render_kind
IDS = ["GATE-U3-GEN", "GATE-U3-GEN-2", "GATE-U3", "GATE-U3-GEN-X", "GATE-U-GEN", "GATE-X-U3-GEN", "GATE-U3-DRAFT",
       "U3-GEN-EVALDUMP", "U3-GEN-EVALDUMP-FOO", "RENDER-U3", "RENDER-U3-FOO", "RENDER-STATE-EVAL", "XU3-RENDER",
       "RENDER-U3-X", "SYS-RENDER-U3", "PRE-GATE-U3-GEN", "gate-u3-gen", "GATE_U3_GEN", "REVGATE-U3-GEN",
       "REV-GATE-U3-GEN", "DRAFT-U3-C1", "U3-DUMP", "SYS-CI-GREEN-U3-3", "REVIEW-GATE-U3"]
TYPES = ["build", "ops", "review", "build+review", "banana", "", None, ["build", 7], ["ops", "banana"], "test", "draft",
         7, "BUILD", "ops+review", "research+build"]
MARKS = [None, "film_gate", "film-gate", "FILM GATE", "film_gate_maybe", "not_film_gate", "film", "render", "render-later",
         "prerender", "banana", ""]
KINDS = ["absent", "draft", "", None]
EXTRA = [None, "render_note", "Render_Kind"]
def cells():
    for i in IDS:
        for t in TYPES:
            for m in MARKS:
                for k in KINDS:
                    for e in EXTRA:
                        j = {"id": i, "type": t, "status": "scheduled"}
                        if m is not None: j["admission_role"] = m
                        if k != "absent": j["render_kind"] = k
                        if e: j[e] = "x"
                        yield j

base = run(); print("baseline test_drift render-deps table fails:", len(base))
holes = []
for name, (k, v) in muts.items():
    setattr(D, k, v)
    try:
        diff = 0; ex = None
        for j in cells():
            a = D._admission_role(j)
            for kk, vv in orig.items(): setattr(D, kk, vv)
            b = D._admission_role(j); setattr(D, k, v)
            if a != b:
                diff += 1; ex = ex or (j, b, a)
        f = run(); r = ('CAUGHT %d' % len(f)) if f else 'MISSED'
    except Exception as e:
        r = 'CRASH ' + repr(e)[:120]; diff = '?'
    for kk, vv in orig.items(): setattr(D, kk, vv)
    eq = 'equivalent-on-valueset' if diff == 0 else f'differs on {diff} cells e.g. {ex[0]} real={ex[1]} mut={ex[2]}' if ex else ''
    print(f"{name:32s} {r:12s} {eq}"[:330])
    if r == 'MISSED' and diff: holes.append(name)
print("HOLES (missed and not equivalent):", holes or "none")
