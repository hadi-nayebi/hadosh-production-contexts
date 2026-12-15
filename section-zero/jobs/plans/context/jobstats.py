#!/usr/bin/env python3
"""Job stats from front matter only (plans/jobs/ctx/*.md). No other source.
Prints counts by stage/status/family/owner, effectiveness of reviewed jobs, ghosts
(status running but updated > 5 min ago). --json for machine output."""
import glob, os, re, sys, json, statistics, datetime, collections
D = os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/ctx/')
COUNTS_ONLY = '--counts-only' in sys.argv or bool(os.environ.get('JOBSTATS_COUNTS_ONLY'))  # REV-1713-1213: NO_REGEN still >60s full-file scan; counts path head-reads fm only
def fm(path):
    t = open(path).read(16384) if COUNTS_ONLY else open(path).read()
    m = re.match(r'^---\n(.*?)\n---', t, re.S)
    out, cur, sub = {}, None, None
    for l in (m.group(1).splitlines() if m else []):
        ls = l.strip()
        if ls.startswith('- ') and cur and sub is not None:
            v = ls[2:].strip().strip('"')
            if isinstance(out[cur].get(sub), list): out[cur][sub].append(v)
            else: out[cur][sub] = [v]
            continue
        if l.startswith('  ') and cur:
            k, _, v = l.strip().partition(':'); v = v.strip().strip('"')
            if v == '': out[cur][k] = []; sub = k
            else: out[cur][k] = v; sub = None
        else:
            k, _, v = l.partition(':'); v = v.strip().strip('"')
            if v == '': out[k] = {}; cur = k
            else: out[k] = v; cur = None
            sub = None
    # Reviews-landing 01:30: only staging-writer families own a sz-next landing (stage_writer.py header); an OBSERVE row
    # that merely MENTIONS another row's "landing owed" (RECIPE-AUDIO-B094a -> ALT-ADD-B094a) is not debt itself.
    out['_review_outside_fm'] = (not t.startswith('---')) and 'review:' in t.split('---')[0]  # REV-0243: 11 rows (mostly Noema) had review block before fm, parser-invisible, counted unreviewed
    out['_target_none'] = 'Target: none' in t
    out['_has_stamp'] = 'STAMP:' in t
    # REV-1843 RETURN: stamp-token defect 3rd in 24h (FWD1833 token absent in 13342) despite
    # jobcommit exit25 - Noema route bypasses jobcommit, so count it here for every route.
    _sm=[]
    if re.search(r'^status:\s*done-unreviewed', t, re.M) and not re.search(r'effective:\s*"?no"?', t):
        _base=os.path.expanduser('~/workspace/section-zero/polish')
        for _ln in t.splitlines():
            _m=re.search(r'Check:?\s+grep\s+([A-Za-z][A-Za-z0-9-]*\d{4}(?:-1213)?)\s+(.+?)>=1', _ln)  # REV-1913: MANIFESTO-1900 (uppercase, no -1213 suffix) evaded lowercase -1213-only token regex, counter read 0 while token absent
            if not _m: continue
            for _f in re.findall(r'(plans/[\w./-]+\.md)', _m.group(2)):
                _p=os.path.join(_base,_f)
                if os.path.exists(_p) and _m.group(1) not in open(_p,errors='ignore').read(): _sm.append(_m.group(1)+' absent in '+_f)
    out['_stamp_missing']=_sm
    out['_landing_owed'] = str(out.get('family', '')).upper().startswith(('ALT', 'SKEL-FIX', 'ATOM', 'EXEC', 'LAYER', 'TX-EXEC')) and bool(re.search(r'landing owed|ONE writer lands|ONE WRITER lands|ready-to-land', t)) and not re.search(r'^LANDED .*sz-next|Landed commit:.*sz-next', t, re.M|re.I)  # landed rows keep old ready-to-land text; counting them inflates debt (22:57: 5305/5306/5427)
    out['_path'] = path  # GHOST-ACTIVITY-0015: row-file mtime is last-activity evidence
    return out
jobs = [fm(p) for p in sorted(glob.glob(D + '*.md'))]
from zoneinfo import ZoneInfo
now = datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)  # job times are EST; VM clock is UTC
C = collections.Counter
res = {'total': len(jobs),
       'status': dict(C(j.get('status') for j in jobs)),
       'stage': dict(C(j.get('stage') for j in jobs)),
       # owner counts ALL jobs (50/50 split check); empty 'owner:' parses as {} -> 'none'
       'owner': dict(C((j.get('owner') if isinstance(j.get('owner'), str) and j.get('owner') else 'none') for j in jobs)),
       }
# Hadi 20:18 atomic rail: PLAN-ATOM jobs short of context wait (status waiting-context, waiting_for: <row>) and resume when the row lands
res['waiting_context'] = sum(1 for j in jobs if j.get('status') == 'waiting-context')
# TLDR 22:52 Lens1: done ALT/SKEL prep whose staging landing is still owed was invisible in every headline
# TLDR 23:42 Lens4: stage-ledger landed-staging ids still counted owed from stale row text
# (54 owed incl. ALT-ADD-B049/SKEL-FIX-B049/B050/B054/B056/ALT-ADD-B034 already landed) -> ledger wins over row text.
_landed=set()
for _f in glob.glob(os.path.join(os.path.dirname(D.rstrip('/')),'ledger','stage-*.json')):
    try:
        for _e in json.load(open(_f)):
            if _e.get('status')=='landed-staging': _landed.add(_e.get('job_id'))
    except Exception: pass
res['landing_landed_ledger']=len(_landed)
res['landing_owed'] = sum(1 for j in jobs if j.get('_landing_owed') and j.get('status') in ('done','done-unreviewed') and j.get('id') not in _landed)
# TLDR 23:07 Lens2: enqueued-but-not-landed pieces counted identically to never-enqueued prep,
# so landing_owed rose 43->48 while the ONE writer queue was actually draining (B049 landed/dequeued).
_q = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/STAGE_QUEUE.jsonl')
try: _enq = {json.loads(l).get('job_id') for l in open(_q) if l.strip()}
except Exception: _enq = set()
res['landing_enqueued'] = sum(1 for j in jobs if j.get('_landing_owed') and j.get('status') in ('done','done-unreviewed') and j.get('id') in _enq and j.get('id') not in _landed)
res['landing_owed_not_enqueued'] = res['landing_owed'] - res['landing_enqueued']
res['rail'] = {k: dict(C(j.get('status') for j in jobs if str(j.get('family', '')).startswith(k))) for k in ('PLAN-ATOM', 'EXEC-ATOM', 'VERIFY-ATOM')}
def num(v):
    if isinstance(v, list): return len(v)
    try: return int(str(v).strip())
    except Exception: return 0
def _placeholder(r):  # exact-template block written FIRST by a reviewer who then died (L-045)
    return str(r.get('minutes','')).strip().strip('"\'') in ('0','0.0') and num(r.get('verified_ok'))==0 and num(r.get('verified_wrong'))==0 and num(r.get('new_items'))==0
_allrev = [j['review'] for j in jobs if isinstance(j.get('review'), dict) and j['review'].get('effective')]
rev = [r for r in _allrev if not _placeholder(r)]
res['placeholder_reviews'] = len(_allrev) - len(rev)
res['placeholder_ids'] = [j.get('id') for j in jobs if isinstance(j.get('review'), dict) and j['review'].get('effective') and _placeholder(j['review'])]  # count must name rows (Reviews 01:13, L-048)
res['reviewed'] = len(rev)
_REQ19 = {'job','beat','pass','start','end','minutes','new_items','sourced_items','verified_ok','verified_wrong','duplicates','playbook_defects','effective','reviewer','json_writes','events_added','gaps_closed','plan_ready','authority_read'}
_short = [j.get('id') for j in jobs if isinstance(j.get('review'), dict) and j['review'].get('effective') and not _REQ19.issubset(j['review'].keys())]  # 7-key blocks (6050/6062 12:44) passed placeholder=0 (Reviews 12:52, L-264)
res['short_review_blocks'] = len(_short)
res['short_review_ids'] = _short[:20]
_outside=[j.get('id') for j in jobs if j.get('_review_outside_fm')]
res['review_outside_fm']=len(_outside); res['review_outside_fm_ids']=_outside[:20]
# REV-1413 RETURN: producer-report-missing recurred 5/5 in 3 runs as brief rule (L-253) -> count it in code.
# done-unreviewed row with no plans/context/reports/<id>.md = named here every run, no reviewer memory needed.
_rep = os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))), 'context', 'reports')  # REV-1713: was plans/jobs/context (nonexistent) -> counted every row missing
def _has_report(j):
    if os.path.exists(os.path.join(_rep, str(j.get('id','')).strip('f"') + '.md')): return True
    # REV-1743: fm report: <path> [token] is a real producer report (GAPCLOSE
    # manifesto rows); counting only reports/<id>.md made 13/19 false-missing.
    r = str(j.get('report','')).strip().strip('"').split()
    if r:
        p = r[0].replace('section-zero/jobs/','')
        base = os.path.dirname(os.path.dirname(os.path.dirname(D.rstrip('/'))))  # polish/
        if os.path.exists(os.path.join(base, p)): return True
    return False
_missing_rep = [j.get('id') for j in jobs if j.get('status') == 'done-unreviewed' and isinstance(j.get('id'), str) and not _has_report(j)]
res['missing_producer_reports'] = len(_missing_rep)
res['missing_producer_report_ids'] = _missing_rep[:20]
_stamp=[j.get('id') for j in jobs if j.get('_stamp_missing')]
res['stamp_token_missing']=len(_stamp); res['stamp_token_missing_ids']=_stamp[:20]
# REV-1443 RETURN: no-diff GAPCLOSE (row 7035 Target: none, gaps_open already 0) counted, never credited.
_noop=[j.get('id') for j in jobs if j.get('status')=='done-unreviewed' and str(j.get('id','')).startswith('GAPCLOSE') and j.get('_target_none')]
res['noop_gapclose']=len(_noop); res['noop_gapclose_ids']=_noop[:20]
# TOOLS-UPDATED-TZ-GUARD 5452: rows stamped in UTC read 5h future in EST (5403-5409);
# flag any updated: >5min ahead of NY now, count+ids, so TZ slips are a number not a ghost hunt.
_future=[]
for j in jobs:
    _u=str(j.get('updated','')).strip()
    try:
        _dt=datetime.datetime.strptime(_u.replace(' EST','').replace(' EDT','').strip()[:16],'%Y-%m-%d %H:%M')
        if (_dt-now).total_seconds()>300: _future.append(str(j.get('row') or j.get('id'))+':'+_u)
    except Exception: pass
res['future_updated']=len(_future); res['future_updated_ids']=_future[:20]
if COUNTS_ONLY:  # REV-1713-1213: skip B*.md rescans/image hashing below; counts print fast under load
    print(json.dumps(res, indent=1, default=str) if '--json' in sys.argv else res); sys.exit(0)
# REV-1643 RETURN: unlanded stamp recurred 3x Noema (7107/7109/7391) despite STAMP GATE in jobcommit (her rows bypass it) -> count in jobstats.
_unlanded=[]
for j in jobs:
    if j.get('status')=='done-unreviewed' and str(j.get('id','')).startswith('GAPCLOSE'):
        if j.get('_has_stamp'):
            _beat=str(j.get('beat','')).strip('f\"')
            try:
                _bt=open(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context',_beat+'.md')).read()  # REV-1713: was plans/jobs/context -> unlanded_stamp always 0, missed 7381
                if not re.search(r'CLOSED (by )?'+re.escape(str(j.get('id')).strip('f\"')), _bt): _unlanded.append(j.get('id'))  # REV-1843: stamp wording variant 'CLOSED <id>' evaded gate (8405/8406 false unlanded)
            except Exception: pass
res['unlanded_stamp']=len(_unlanded); res['unlanded_stamp_ids']=_unlanded[:20]
# REV-1743 RETURN: alias cites (src arc.md / src src/Bxxx.md) in closure stamps recurred (8106/8045, 41 lines in 19 beat files) despite L-232 alias map -> count in code; canonical paths only.
_alias=[]
for _bf in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','B*.md'))):
    for _i,_l in enumerate(open(_bf,errors='ignore'),1):
        if re.search(r'src:? (src/|arc\.md|clock\.md)',_l): _alias.append(os.path.basename(_bf)+':'+str(_i))
res['alias_stamp_cites']=len(_alias); res['alias_stamp_cite_ids']=_alias[:20]
# REV-1913 RETURN: closure stamp citing only its own beat file (Noema 8811-8814, 40+ lines) is not an outside source -> count in code.
_selfcite=[]
for _bf in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','B*.md'))):
    _bn=os.path.basename(_bf)[:-3]
    for _i,_l in enumerate(open(_bf,errors='ignore'),1):
        if re.search(r'CLOSED (by )?\S+.*?src[: ]+plans/context/'+_bn+r'\.md',_l) and not [x for x in re.findall(r'plans/[\w./-]+',_l) if x!='plans/context/'+_bn+'.md']: _selfcite.append(os.path.basename(_bf)+':'+str(_i))  # LEARN-2343 row66350: self+outside src (19/96, B010:188 std_full) is a valid cite; only self-only stamps count
res['selfcite_stamp']=len(_selfcite); res['selfcite_stamp_ids']=_selfcite[:20]
# REV-2113 RETURN: audit-row self-cites evaded selfcite_stamp (CLOSED-only regex; B099/B102 cycle2050 rows cited own file, citegate exit0). Count new audit passes (>=2050) citing own beat file; legacy 945 pre-2050 rows excluded.
_sca=[]
for _bf in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','B*.md'))):
    _bn=os.path.basename(_bf)[:-3]
    for _i,_l in enumerate(open(_bf,errors='ignore'),1):
        _m=re.search(r'pass: AUDIT-\S+-(\d{4})\b',_l)
        if _m and int(_m.group(1))>=2050 and re.search(r'src[: ].*plans/context/'+_bn+r'\.md',_l): _sca.append(os.path.basename(_bf)+':'+str(_i))
res['selfcite_audit_new']=len(_sca); res['selfcite_audit_new_ids']=_sca[:20]
# REV-2243 RETURN: duplicate gap-key copies pasted after closure regrew counted gaps
# (B051/B052/B054/B056 gaps 1/2/2/3 after TLDR-2234 claimed 0; same class L-219/L-394).
# Count keyed gap lines whose key repeats in the same beat file with an OPEN marker.
_dupgap=[]
for _bf in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','B*.md'))):
    _seen={}
    for _i,_l in enumerate(open(_bf,errors='ignore'),1):
        _m=re.match(r'- \*\*((?:gap|v2|classify)[^*]*)\*\*:',_l)
        if _m and 'OPEN' in _l and 'CLOSED' not in _l:  # REV-2313: stamped copies keep the word OPEN; counting them gave 227 false dups (226 stamped)
            _k=_m.group(1)
            if _k in _seen: _dupgap.append(os.path.basename(_bf)+':'+str(_i)+':'+_k)
            else: _seen[_k]=_i
res['dup_gap_copies']=len(_dupgap); res['dup_gap_copy_ids']=_dupgap[:20]
# REV-1613 RETURN: stale-evidence in Unit1 consolidation recurred 4 runs (L-286/L-295/L-299/L-304 class):
# evidence saying a check is "running" when its file already exists, or citing a superseded fresh_check.
import glob as _glob
_stale=[]
try:
    _cons=json.load(open(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','units','unit-01','consolidation.json')))
    _u01=os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','units','unit-01'); _checks=sorted(_glob.glob(os.path.join(_u01,'fresh_check_v*.md'))+_glob.glob(os.path.join(_u01,'comic_test','v7','fresh_check_*.md')),key=os.path.getmtime)  # REV-1713: v9 checks in unit-01/, gate only saw comic_test/v7
    _newest=os.path.basename(_checks[-1]) if _checks else ''
    for _it in _cons.get('items',[]):
        _ev=str(_it.get('evidence',''))
        if 'running' in _ev and _newest and _newest in _ev: _stale.append(_it.get('id')+':running-but-landed:'+_newest)
        elif _newest and 'fresh_check' in _ev and _newest not in _ev: _stale.append(_it.get('id')+':cites-old-check,newest='+_newest)
except Exception as _e: _stale=['error:'+str(_e)[:60]]
res['unit1_stale_evidence']=len(_stale); res['unit1_stale_evidence_ids']=_stale[:20]
# REV-2043 RETURN: unit desc moves/keepout empty 2nd unit (unit-02 desc_v1 REV-1913, unit-03 desc_v1 31/31) -> count in code, PDF build must read 0.
_descempty=[]
# CTXREV-2113: only the NEWEST desc per unit counts; a superseded desc_v1 with empty
# keepout kept unit_desc_empty_moves >0 forever after desc_v2 landed (unit-02 21:12).
_desc_by_unit={}
for _df in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(D.rstrip('/'))),'context','units','unit-*','desc_*.json'))):
    _m=re.search(r'desc_v(\d+)\.json$',_df)
    _u=os.path.basename(os.path.dirname(_df)); _v=int(_m.group(1)) if _m else 0
    if _u not in _desc_by_unit or _v>_desc_by_unit[_u][0]: _desc_by_unit[_u]=(_v,_df)
for _df in sorted(v[1] for v in _desc_by_unit.values()):
    try:
        _panels=json.load(open(_df)).get('panels',[])
        # CTXREV-2343-1214: split moves vs keepout — combined count minted rows
        # 65983/66023 as 'empty moves 13/13, 48/53' when moves were 0/13 and
        # 26/53 (rest keepout); a moves-only row could never clear the gate.
        _em=sum(1 for _pn in _panels if not _pn.get('moves'))
        _ek=sum(1 for _pn in _panels if not _pn.get('keepout'))
        _e=sum(1 for _pn in _panels if not _pn.get('moves') or not _pn.get('keepout'))
        if _e: _descempty.append(os.path.basename(os.path.dirname(_df))+'/'+os.path.basename(_df)+':moves'+str(_em)+'+keepout'+str(_ek)+'/'+str(len(_panels)))
    except Exception as _e: _descempty.append(os.path.basename(_df)+':error:'+str(_e)[:40])
res['unit_desc_empty_moves']=len(_descempty); res['unit_desc_empty_move_ids']=_descempty[:20]
# REV-0053 RETURN: desc panels without panel images (unit-06 desc_v1 21 panels vs panels_v1 8 images,
# Hadi 00:23 80% actual-visual gate) + stale verdicts (row 3229 FAIL block after landing, TLDR-0038 stale count).
_panelgap=[]
for _u,(_v,_df) in sorted(_desc_by_unit.items()):
    try:
        _np=len(json.load(open(_df)).get('panels',[]))
        _pd=os.path.join(os.path.dirname(_df),'panels_v%d'%_v)
        import hashlib as _hl
        _ld=os.path.join(os.path.dirname(_df),'out','lettered_v%d'%_v)
        _src=_ld if os.path.isdir(_ld) and glob.glob(os.path.join(_ld,'*.jpg')) else _pd  # REV-0313: held raw frame (unit-06 p14=p15, balloons differ) is not a dup panel; lettered distinct decides
        _ni=len({_hl.md5(open(_f,'rb').read()).hexdigest() for _f in glob.glob(os.path.join(_src,'*.jpg'))+glob.glob(os.path.join(_src,'*.png'))})  # REV-0113: distinct images, dup copies do not count
        if _ni<_np: _panelgap.append(_u+':images'+str(_ni)+'/panels'+str(_np))  # REV-0443: missing panels dir = 0 images, not exempt (unit-03 v4/unit-10 v1 escaped)
    except Exception as _e: _panelgap.append(_u+':error:'+str(_e)[:40])
res['unit_panel_image_gap']=len(_panelgap); res['unit_panel_image_gap_ids']=_panelgap[:20]
# REV-0213 RETURN: desc/consolidation filename vN but internal version field stale (unit-04 desc_v4+consolidation_v4 both say v3)
_vstale=[]
for _u,(_v,_df) in sorted(_desc_by_unit.items()):
    for _f in [_df, os.path.join(os.path.dirname(_df),'consolidation_v%d.json'%_v)]:
        try:
            _ver=str(json.load(open(_f)).get('version',''))
            if _ver and _ver!='v%d'%_v: _vstale.append(_u+'/'+os.path.basename(_f)+':'+_ver+'!=v%d'%_v)
        except Exception: pass
res['unit_version_field_stale']=len(_vstale); res['unit_version_field_stale_ids']=_vstale[:20]
_stalev=[j.get('id') for j in jobs if j.get('status')=='done-unreviewed' and isinstance(j.get('review'),dict) and j['review'].get('effective')=='no']
res['stale_verdict_rows']=len(_stalev); res['stale_verdict_ids']=_stalev[:20]
# REV-0443 RETURN: consolidation score quoted with no storyboard PDF for that version (unit-03 v4 93.25, unit-05 v4, unit-10 v1)
_nopdf=[]
for _u,(_v,_df) in sorted(_desc_by_unit.items()):
    _cf=os.path.join(os.path.dirname(_df),'consolidation_v%d.json'%_v)
    if os.path.exists(_cf) and not glob.glob(os.path.join(os.path.dirname(_df),'*storyboard-v%d.pdf'%_v)):
        _nopdf.append(_u+':v%d-no-pdf'%_v)
res['unit_score_without_pdf']=len(_nopdf); res['unit_score_without_pdf_ids']=_nopdf[:20]
# REV-0313 RETURN: maturity:checked on pass lines of a done-unreviewed row = pre-checked self-verdict (B017/B019 5/5, B018 3/4, nth since L-233)
_unrev={j.get('id') for j in jobs if j.get('status')=='done-unreviewed'}
_pre=[]
for _bf in glob.glob(os.path.join(os.path.dirname(__file__),'B*.md')):
    try:
        for _ln in open(_bf,errors='ignore'):
            if 'maturity: checked' in _ln:
                _m=re.search(r'pass:\s*(\S+)',_ln)
                if _m and _m.group(1) in _unrev: _pre.append(_m.group(1))
    except Exception: pass
res['prechecked_unreviewed']=len(set(_pre)); res['prechecked_unreviewed_ids']=sorted(set(_pre))[:20]
# REV-0513 RETURN: render-blocked P rows filed done B002-B005, warm server dead, dispatcher kept sending P rows; count OPEN render-blocked lines so the pile is a number
_rb=[]
for _bf in glob.glob(os.path.join(os.path.dirname(__file__),'B*.md')):
    try:
        for _ln in open(_bf,errors='ignore'):
            if 'OPEN render-blocked' in _ln:
                _m=re.search(r'pass:\s*(\S+)',_ln); _rb.append(_m.group(1) if _m else os.path.basename(_bf))
    except Exception: pass
res['render_blocked_open']=len(_rb); res['render_blocked_open_ids']=_rb[:20]
# REV-0713 RETURN: target_file in body only (12640/12691) is parser-invisible; exit20 commit gate missed pre-existing/other-route rows
_notf=[str(j.get('row') or j.get('id')) for j in jobs if j.get('status')=='done-unreviewed' and not j.get('target_file')]
res['done_unreviewed_no_fm_target']=len(_notf); res['done_unreviewed_no_fm_target_ids']=_notf[:20]
# REV-0813 RETURN: REF skeleton rows flipped done-unreviewed with ok0/all check cells missing (U01/U03/U05) read as finished REF; count them
_refsk=[]
for _rf in glob.glob(os.path.join(os.path.dirname(__file__),'units','unit-*','REF.md')):
    try:
        _l1=open(_rf,errors='ignore').readline()
        if 'ok 0' in _l1 or 'ok=0' in _l1: _refsk.append(os.path.basename(os.path.dirname(_rf)))
    except Exception: pass
res['ref_skeleton_ok0']=len(_refsk); res['ref_skeleton_ok0_ids']=_refsk[:20]
# REV-0843 RETURN: done-unreviewed waiting_for with no owner row id (3277 still/panel, 9221 ident4/ear) = verdict-pending nobody owns
_wno=[str(j.get('row') or j.get('id')) for j in jobs if j.get('status')=='done-unreviewed' and isinstance(j.get('waiting_for'),str) and j['waiting_for'] and not re.search(r'\b\d{4,5}\b',j['waiting_for'])]
res['waiting_no_owner_row']=len(_wno); res['waiting_no_owner_row_ids']=_wno[:20]
# REV-1113 RETURN: waiting_for dl in the past (14443 dl10:00 at 11:16; 3301/3302/3256 dl11:00 class L-561) = expired proof nobody re-owned; count it
_wdp=[]
for j in jobs:
    if j.get('status') in ('pending','done-unreviewed','claimed') and isinstance(j.get('waiting_for'),str):
        _m=re.search(r'dl\s*(?:2026-12-13\s*)?(\d{1,2}):(\d{2})',j['waiting_for'])
        if _m:
            _dl=now.replace(hour=int(_m.group(1)),minute=int(_m.group(2)),second=0,microsecond=0)
            if _dl<now: _wdp.append(str(j.get('row') or j.get('id')))
res['waiting_dl_past']=len(_wdp); res['waiting_dl_past_ids']=_wdp[:20]
res['effective'] = sum(1 for r in rev if r['effective'] == 'yes')
res['wrong'] = sum(num(r.get('wrong') or r.get('verified_wrong')) for r in rev)
res['checked'] = res['wrong'] + sum(num(r.get('ok') or r.get('verified_ok')) for r in rev)
mins = [float(str(r['minutes']).strip()) for r in rev if re.match(r'^[\d.]+$', str(r.get('minutes', '')).strip())]
res['median_min'] = round(statistics.median(mins), 1) if mins else None
# GHOST-ACTIVITY-0015 (row 5674): age alone cannot tell a dead worker from a slow
# one (jobs/AGENTS.md). Every claimed/running row whose updated: is >10m old is
# listed in ghost_activity with its last-activity evidence (row-file mtime,
# report/target mtime, newest matching ledger/batch entry); ghost_running holds
# only those with NO activity in the last 10m. Listing, never auto-flipping:
# re-queue (pending, attempts+1, cause) only after confirming the worker dead.
def _mtime_est(p):
    try: return datetime.datetime.fromtimestamp(os.path.getmtime(p), ZoneInfo('America/New_York')).replace(tzinfo=None)
    except Exception: return None
_polish = os.path.dirname(os.path.dirname(os.path.dirname(D.rstrip('/'))))  # polish/ (target_file is plans/...-relative)
_ledger_files = sorted(glob.glob(os.path.join(os.path.dirname(D.rstrip('/')), 'ledger', '*.json')))
def _ledger_last(j, since):
    keys = {str(j.get('id', '')), str(j.get('row', ''))}
    rowfile = 'jobs/ctx/' + os.path.basename(str(j.get('_path', '')))
    best = None
    for lf in _ledger_files:
        m = re.search(r'(\d{8})-(\d{6})', os.path.basename(lf))
        if not m: continue
        try: lts = datetime.datetime.strptime(m.group(1) + m.group(2), '%Y%m%d%H%M%S')
        except Exception: continue
        if lts < since: continue  # only activity at/after the claim stamp can prove life
        try: txt = open(lf, errors='ignore').read()
        except Exception: continue
        if not any(k and k in txt for k in keys) and rowfile not in txt: continue
        try: entries = json.load(open(lf))
        except Exception: continue
        for e in entries if isinstance(entries, list) else []:
            if str(e.get('job_id', '')) in keys or rowfile in (e.get('files') or []):
                if best is None or lts > best[0]: best = (lts, 'ledger ' + os.path.basename(lf))
    return best
ghost_activity, ghosts = [], []
for j in jobs:
    if j.get('status') not in ('claimed', 'running'): continue
    try: u = datetime.datetime.strptime(str(j['updated']).replace(' EST', '').replace(' EDT', '').strip()[:16], '%Y-%m-%d %H:%M')
    except Exception: u = None
    if u is not None and (now - u).total_seconds() <= 600: continue
    ev = []
    for label, p in [('row-file', j.get('_path')),
                     ('report', os.path.join(os.path.dirname(__file__), 'reports', str(j.get('id', '')) + '.md'))]:
        t = _mtime_est(p) if p else None
        if t: ev.append((t, label + ' ' + os.path.basename(str(p))))
    for field in ('report', 'target_file'):
        v = str(j.get(field, '')).strip().strip('"').split()
        if v:
            p = os.path.join(_polish, v[0].replace('section-zero/jobs/', ''))
            t = _mtime_est(p)
            if t: ev.append((t, field + ' ' + v[0]))
    led = _ledger_last(j, u or (now - datetime.timedelta(days=7)))
    if led: ev.append(led)
    last_t, last_src = max(ev) if ev else (u, 'updated: only, no file/ledger activity found')
    idle = round((now - last_t).total_seconds() / 60, 1) if last_t else None
    ghost_activity.append({'row': j.get('row'), 'id': j.get('id'), 'status': j.get('status'),
        'claimed_by': j.get('claimed_by'), 'updated': j.get('updated'),
        'age_min': round((now - u).total_seconds() / 60, 1) if u else None,
        'last_activity': last_t.strftime('%Y-%m-%d %H:%M EST') if last_t else None,
        'last_activity_source': last_src, 'idle_min': idle,
        'verdict': 'no activity >10m: confirm worker dead, then re-queue pending attempts+1 with cause' if (idle is None or idle > 10) else 'activity within 10m: live, do not steer/kill'})
    if idle is None or idle > 10: ghosts.append(j.get('id'))
res['ghost_running'] = ghosts
res['ghost_activity'] = ghost_activity
fam = collections.defaultdict(C)
for j in jobs: fam[j.get('family')][j.get('status')] += 1
res['family'] = {k: dict(v) for k, v in sorted(fam.items(), key=lambda kv: str(kv[0]))}
try:  # plan readiness is COMPUTED from beat files (GATE-1854), never a hand-written line
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import completeness as _cp
    _bs = [_cp.detail(f) for f in glob.glob(_cp.CTX + 'B*.md') if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f]
    res['beats'] = len(_bs)
    res['plan_ready'] = sorted(d['beat'] for d in _bs if d['plan_ready'])
    res['plan_ready_n'] = len(res['plan_ready'])
except Exception as e:
    res['plan_ready'] = {'error': str(e)}
if '--json' in sys.argv or '--growth' in sys.argv:
    try:  # git-based productivity per job (jobgrowth.py, Hadi 15:44)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import jobgrowth
        g = jobgrowth.build('--offline' in sys.argv)
        res['growth'] = {k: g[k] for k in ('since', 'commits_seen', 'unattributed_commits', 'jobs_with_commits',
                         'family_expected_min', 'global_expected_min', 'running_no_commit_flags',
                         'done_but_no_growth', 'last_finished', 'error')}
    except Exception as e:
        res['growth'] = {'error': str(e)}

# L-024/L-034 (ctx-review 00:40): written "regen views if stale" failed 19:44/21:37/23:37/00:37
# (views 59 min stale, STATS 418 vs reviewed 482). Bind it in code: whoever runs jobstats
# regenerates stale views first. Opt out: JOBSTATS_NO_REGEN=1.
if not os.environ.get('JOBSTATS_NO_REGEN'):
    try:
        import time as _time, subprocess as _sp
        _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _views = [os.path.join(_root,'context','STATS.csv'), os.path.join(_root,'CTX_JOBLIST.md')]
        _stale = any(not os.path.exists(v) or _time.time()-os.path.getmtime(v) > 900 for v in _views)
        if _stale:
            print('views stale >15m -> regenerating via jobviews.py', file=sys.stderr)
            _r = _sp.run([sys.executable, os.path.join(_root,'context','jobviews.py')], cwd=_root, timeout=25, stdout=sys.stderr)  # REV-1643-1213 L-620: stats print even if views regen slow
            if _r.returncode:  # FIX-STATS-LOSS-1827: a REFUSING regen (lost STATS row, owner named above) must not read as success
                print(f'jobstats: views regen REFUSED exit={_r.returncode} — STATS.csv/CTX_JOBLIST.md NOT written, stale views remain', file=sys.stderr)
    except Exception as _e:
        print(f'views regen failed: {_e}', file=sys.stderr)
if '--json' in sys.argv: print(json.dumps(res, indent=1, default=list))
else:
    for k in ('total','status','stage','owner','reviewed','effective','wrong','checked','median_min','ghost_running','ghost_activity','future_updated','future_updated_ids','unit_desc_empty_moves','unit_desc_empty_move_ids','plan_ready'):
        print(f'{k}: {res[k]}')
