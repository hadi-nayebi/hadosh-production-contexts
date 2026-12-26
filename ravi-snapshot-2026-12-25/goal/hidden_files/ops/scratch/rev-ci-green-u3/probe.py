import os,sys,re,json,copy
OPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
sys.path.insert(0,OPS)
import drift_check as D, test_drift as T
def run():
    f=[]; T._render_deps_table(f); return f
base=run(); print("baseline fails:",len(base), base[:3])
orig={k:getattr(D,k) for k in ('_is_review_job','_KNOWN_TYPES','_type_tokens','_marker','_GATE_ID','_RENDER_ID','_is_gate_job','_is_render_job')}
def restore():
    for k,v in orig.items(): setattr(D,k,v)
muts={
 # helpers the oracle shares with drift_check
 "is_review_never": lambda: setattr(D,'_is_review_job',lambda j: False),
 "is_review_prefix_only": lambda: setattr(D,'_is_review_job',lambda j: str(j.get('id','')).strip().upper().startswith('REV-')),
 "known_types_+banana": lambda: setattr(D,'_KNOWN_TYPES',orig['_KNOWN_TYPES']|{'banana'}),
 "known_types_+review_types_any": lambda: setattr(D,'_KNOWN_TYPES',orig['_KNOWN_TYPES']|{'review'}),
 "type_tokens_first_word": lambda: setattr(D,'_type_tokens',lambda j: {str(j.get('type','')).split('+')[0].strip().lower()} if isinstance(j.get('type'),str) else set()),
 "type_tokens_substring": lambda: setattr(D,'_type_tokens',lambda j: {w for w in orig['_KNOWN_TYPES'] if w in str(j.get('type','')).lower()}),
 # rules the oracle re-implements (should be caught by oracle/reference)
 "gate_id_+DRAFT": lambda: setattr(D,'_GATE_ID',re.compile(r"(?:GATE-U\d+(?:-(?:GEN|PRERENDER|FRESH|DRAFT))?|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
 "gate_id_any_suffix": lambda: setattr(D,'_GATE_ID',re.compile(r"(?:GATE-U\d+(?:-\w+)?|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
 "marker_case_sensitive": lambda: setattr(D,'_marker',lambda j: j.get('admission_role') if isinstance(j.get('admission_role'),str) else ''),
 "render_kind_ignored": lambda: setattr(D,'_is_render_job',lambda j: bool(D._RENDER_ID.fullmatch(str(j.get('id','')).strip().upper())) or D._marker(j)=='render'),
}
for name,m in muts.items():
    m()
    try: f=run()
    except Exception as e: f=[f"RAISED {e!r}"]
    restore()
    print(f"{name:32s} {'CAUGHT' if len(f)>len(base) else 'MISSED'} ({len(f)} fails)", (f[0][:140] if f else ''))
# planned Unit 3 ids
live=json.load(open(os.path.join(OPS,'jobs.json')))['jobs']
for i,extra in [("GATE-U3-GEN",{"type":"ops"}),("GATE-U3-PRERENDER",{"type":"ops"}),("U3-GEN-EVALDUMP",{"type":"build"}),("RENDER-U3",{}),("DRAFT-U3-C1",{"render_kind":"draft"}),("DRAFT-U3-C1",{}),("GATE-U3-DRAFT",{"type":"ops"}),("GATE-U3-GEN",{"type":"review"}),("GATE-U3-GEN",{"type":"ops","admission_role":" FILM_GATE "})]:
    j=dict(id=i,**extra); print("planned",i,extra,D._admission_role(j))
print("FINAL-U2/DRAFT-BENCH-RES:",[ (j['id'],D._admission_role(j)) for j in live if j['id'] in('FINAL-U2','DRAFT-BENCH-RES')])
