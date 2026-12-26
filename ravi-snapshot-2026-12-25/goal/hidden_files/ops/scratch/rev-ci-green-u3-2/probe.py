import os,sys,re
OPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,OPS); os.chdir(OPS)
import drift_check as D, test_drift as T
KEYS=('_is_review_job','_KNOWN_TYPES','_type_tokens','_marker','_GATE_ID','_RENDER_ID','_is_render_job','_is_gate_job','_admission_role')
orig={k:getattr(D,k) for k in KEYS}
def tt_plus(j):
    v=j.get('type'); parts=v if isinstance(v,(list,tuple)) else [v]; o=set()
    for p in parts:
        if isinstance(p,str): o.update(t for t in p.strip().lower().split('+') if t)
    return o
def gate_anyknown(j):
    i=str(j.get('id','')).strip().upper()
    if not (orig['_GATE_ID'].fullmatch(i) or D._marker(j)=='film_gate'): return False
    t=orig['_type_tokens'](j); return bool(t & orig['_KNOWN_TYPES']) and not orig['_is_review_job'](j)
def gate_nostrip_rev(j):
    i=str(j.get('id','')).strip().upper()
    if not (orig['_GATE_ID'].fullmatch(i) or D._marker(j)=='film_gate'): return False
    t=orig['_type_tokens'](j)
    rev='review' in t or str(j.get('id','')).upper().startswith('REV-')
    return bool(t) and t<=orig['_KNOWN_TYPES'] and not rev
def role_gate_first(j):
    if orig['_is_gate_job'](j): return 'film_gate'
    if orig['_is_render_job'](j): return 'render'
    return 'neither'
def render_kind_truthy(j):
    i=str(j.get('id','')).strip().upper()
    return bool(orig['_RENDER_ID'].fullmatch(i)) or orig['_marker'](j)=='render' or bool(j.get('render_kind'))
def review_substring(j):
    return any('review' in t for t in orig['_type_tokens'](j)) or str(j.get('id','')).strip().upper().startswith('REV-')
muts={
 "type_split_plus_only": ('_type_tokens',tt_plus),
 "known_drop_publish": ('_KNOWN_TYPES',{"build","ops","research","review"}),
 "known_add_preview": ('_KNOWN_TYPES',{"build","ops","research","publish","review","preview"}),
 "gate_any_known_type": ('_is_gate_job',gate_anyknown),
 "rev_prefix_no_strip": ('_is_gate_job',gate_nostrip_rev),
 "role_gate_before_render": ('_admission_role',role_gate_first),
 "render_kind_truthy_only": ('_is_render_job',render_kind_truthy),
 "review_substring(preview)": ('_is_review_job',review_substring),
 "marker_str_any": ('_marker',lambda j: str(j.get('admission_role')).strip().lower() if j.get('admission_role') is not None else ''),
 "marker_no_lower": ('_marker',lambda j: j.get('admission_role').strip() if isinstance(j.get('admission_role'),str) else ''),
 "gate_suffix_star": ('_GATE_ID',re.compile(r"(?:GATE-U\d+(?:-(?:GEN|PRERENDER|FRESH))?|U\d+-GEN-EVALDUMP)(?:-\d+)*")),
 "gate_bare_GATE-U3_dropped": ('_GATE_ID',re.compile(r"(?:GATE-U\d+-(?:GEN|PRERENDER|FRESH)|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
 "gate_EVALDUMP_any_prefix": ('_GATE_ID',re.compile(r"(?:GATE-U\d+(?:-(?:GEN|PRERENDER|FRESH))?|U\d+-\w+-EVALDUMP)(?:-\d+)?")),
}
def run():
    f=[]; T._render_deps_table(f); return f
base=run(); print("baseline fails:",len(base), base[:2])
for name,(k,v) in muts.items():
    setattr(D,k,v)
    try: f=run(); r=('CAUGHT %d'%len(f)) if f else 'MISSED'; ex=f[:1]
    except Exception as e: r='CRASH'; ex=[repr(e)]
    for kk,vv in orig.items(): setattr(D,kk,vv)
    print(f"{name:28s} {r} :: {str(ex)[:220]}")
