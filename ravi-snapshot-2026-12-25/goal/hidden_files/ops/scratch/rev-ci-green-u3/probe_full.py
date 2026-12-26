import os,sys,re,io,contextlib
OPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,OPS); os.chdir(OPS)
import drift_check as D, test_drift as T
orig={k:getattr(D,k) for k in ('_is_review_job','_KNOWN_TYPES','_type_tokens','_marker','_GATE_ID','_is_render_job')}
muts={
 "is_review_never": ('_is_review_job',lambda j: False),
 "is_review_prefix_only": ('_is_review_job',lambda j: str(j.get('id','')).strip().upper().startswith('REV-')),
 "type_tokens_first_word": ('_type_tokens',lambda j: {str(j.get('type','')).split('+')[0].strip().lower()} if isinstance(j.get('type'),str) else set()),
 "marker_case_sensitive": ('_marker',lambda j: j.get('admission_role') if isinstance(j.get('admission_role'),str) else ''),
 "render_kind_ignored": ('_is_render_job',lambda j: bool(D._RENDER_ID.fullmatch(str(j.get('id','')).strip().upper())) or D._marker(j)=='render'),
 "gate_id_+DRAFT": ('_GATE_ID',re.compile(r"(?:GATE-U\d+(?:-(?:GEN|PRERENDER|FRESH|DRAFT))?|U\d+-GEN-EVALDUMP)(?:-\d+)?")),
}
for name,(k,v) in muts.items():
    setattr(D,k,v); buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): rc=T.main()
    except Exception as e: rc=f"raised {e!r}"
    for kk,vv in orig.items(): setattr(D,kk,vv)
    out=buf.getvalue().strip().splitlines()
    print(f"{name:26s} rc={rc} {'CAUGHT' if rc else 'MISSED'} :: {[l for l in out if l.startswith(' -')][:2]}")
