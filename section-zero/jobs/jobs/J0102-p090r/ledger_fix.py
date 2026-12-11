import importlib.util,re,sys
spec=importlib.util.spec_from_file_location('sz','/home/hatch/workspace/section-zero/polish/pipeline/wt/tools/sz_job.py');sz=importlib.util.module_from_spec(spec);spec.loader.exec_module(sz)
R=sz.EFFECTIVE_RE; C=sz.commit_link
FULL={ # hand-written short rows → 14 cells (id fam cat stretch agent title start end took status eff commit deliverable note)
'J0057':['J0057','REVIEW','REVIEW','all','ravi-sub','P042 wording review in context','2026-12-11 01:41:00','2026-12-11 02:17:00','36:00','superseded','n/a: stopped by Ravi 02:17 before the video finished; continued as J0061 (P042b)','—','plans/jobs/J0057-wording-context/','row rebuilt P090-R (hand-written short row); minutes only'],
'J0060':['J0060','TOOL','TOOL','fast-lane-warm','p045-sub','P045 fast-lane checks via warm server (<15 s hold, md5-identical)','2026-12-11 02:06:00','2026-12-11 02:26:07','20:07','done','effective: 5-frame check fast-lane hold 57–69 s → 8–10 s; warm = cold md5 5/5',C('192bd3b'),'plans/jobs/J0060-fast-warm/PROOF.md','row rebuilt P090-R; start minute from report'],
'J0061':['J0061','REVIEW','REVIEW','all','cae1409c','P042b finish in-context wording review video (continues J0057)','2026-12-11 02:18:37','2026-12-11 02:58:00','39:23','superseded','n/a: cancelled by Ravi 02:58, superseded by the full-video build (P062); incomplete, not empty','—','plans/jobs/J0057-wording-context/','row rebuilt P090-R'],
'J0062':['J0062','FIX','TOOL','assets','ravi-sub P046','P046 missing-pictures notice: diagnosis (all 1,678 assets on branch) + integrate asset guard','2026-12-11 02:17:14','2026-12-11 02:24:52','7:38','done','n/a: diagnosis (0 of 1,678 refs missing); asset guard not merged',C('5721b16'),'plans/jobs/J0062-p046-assets/REPORT.md','commit on muse/sz-tools-p046 (not integrated); row rebuilt P090-R'],
'J0063':['J0063','PLAN','PLAN','b021-tilt','p041-sub','P041 B021 tilt + sticker→3D re-plan','2026-12-11 02:27:08','2026-12-11 02:55:01','27:53','done','n/a: plan (effect measured by P061)',C('3a55f1f'),'plans/plan/PLN-P041-tilt.md','→ P058–P061; row rebuilt P090-R'],
'J0064':['J0064','AUDIO','RES','b031-035 voice pace','ravi-sub P049','P049 B032/B033 fast takes: measure + HQ re-take request + P050','2026-12-11 02:28:18','2026-12-11 02:35:27','7:09','done','n/a: measurement + HQ request (3 takes 5.6–6.4 syl/s vs band 4.8–5.4); effect at P050',C('f9e2e19'),'plans/jobs/J0064-voice-pace/MEASURE.md','was: done (effective: cause found, HQ m-muse-011 f9e2e19, P050 queued); row rebuilt P090-R'],
'J0070':['J0070','FIX','JSON-M','b006-010','ravi-sub P052','P052 revert B007 to original line (Hadi 02:35)','2026-12-11 02:35:52','2026-12-11 02:37:36','1:44','blocked','n/a: blocked, no clean take of the ticked wording (voice-07 says "the transformers", 2 ASR engines) → P052b','—','plans/jobs/J0070-b007-revert/FINDING.md','row rebuilt P090-R'],
'J0072':['J0072','AUDIO','HQ','b006-010','ravi-sub P052b','P052b HQ fal take request for B007 original line + P052c pending','2026-12-11 02:38:27','2026-12-11 02:39:39','1:12','done','n/a: HQ request m-muse-012 (DECISIONS corrected; P052c queued)',C('9416a41'),'plans/jobs/pending/P052c.md','row rebuilt P090-R'],
'J0073':['J0073','PLAN','PLAN','b011-015','ravi-sub P054a','P054a OBSERVE+PLAN B013–B015 "twice" token','2026-12-11 02:42:27','2026-12-11 02:53:50','11:29','done','n/a: plan (effect measured by P051 combine)',C('6b814c1'),'plans/plan/PLN-P054a-twice.md','Drive 1DxWr8FwNq10qaQj14048OQRdAasT9a94; commit message wrongly says P054c; row rebuilt P090-R'],
'J0074':['J0074','PLAN','PLAN','b026-030','ravi-sub P054b','P054b OBSERVE+PLAN B026–B027 richer direction animation','2026-12-11 02:42:35','2026-12-11 02:48:36','6:00','done','n/a: plan (effect measured by P051 combine)',C('c16454b'),'plans/plan/PLN-P054b-direction.md','row rebuilt P090-R'],
}
EFF={ # finished rows without effectiveness: one short evidence phrase; 'unknown' where the evidence is absent
'J0002':'n/a: research','J0003':'n/a: observe','J0006':'n/a: observe (11 defects found)','J0007':'n/a: observe','J0009':'n/a: observe',
'J0010':'effective: CND-2, B021–025 non-tilt fixes live v31 (label contrast ~5:1→~10:1; pulses 95/63 ms late→20 ms early)',
'J0011':'n/a: plan (effect measured at P015 VERIFY)','J0012':'n/a: read-only check',
'J0013':'effective: caps 21–22→36–37 px, contrast 4.84–5.50→9.76–10.01 (cream plaque look later rejected by Hadi, redone J0065)',
'J0014':'pending: yacht tilt views not live (depend on tilt redo, re-bound in P060)','J0015':'n/a: observe','J0016':'n/a: observe',
'J0018':'pending: time-insert tool not merged (P021)','J0019':'effective: B025 runabout own model live v31 (CND-2)','J0020':'n/a: observe (premise corrected)',
'J0021':'pending: stretch tool not integrated (P019)','J0022':'n/a: audit (0 faked of 10)','J0024':'n/a: observe',
'J0026':'effective: B024 motor yacht one eased slide 149.00–150.40 s, still during galleon pulse (live v31, CND-2)',
'J0027':'effective: kayak/canoe 26 px lower, clear of "Longer history" (live v31, CND-2); #20 MR partial → J0038',
'J0028':'n/a: observe (concept frames later superseded)','J0031':'n/a: observe','J0034':'n/a: observe','J0032':'n/a: prototype (rescoped by Hadi 00:53)',
'J0033':'no effect: one-camera tilt kept double image visible longer 128.0–128.8 s; excluded from v31 (CND-2), re-planned P041',
'J0038':'effective: B031 "More recent designs" starts on plane label and shrinks into place (live v31, CND-2)',
'J0039':'effective: pulses B021/B024/B025 95/63 ms late → 20 ms before stressed sound; yacht pulse added (live v31, CND-2)',
'J0040':'effective: generic 3D line tool live v32 after fix J0053 (bundle crossings 3,688→0); film unchanged',
'J0043':'n/a: plan','J0044':'effective: B025 hull/shadow/pin slide together once 159.13–160.63 s (live v31, CND-2)',
'J0045':'no effect: 3 ear-check clips (frozen frame) rejected by Hadi, replaced by J0051; HQ part n/a',
'J0049':'n/a: review (FAIL item 5 → fix J0053)','J0050':'n/a: study (pace rule later corrected by J0064)',
'J0051':'effective: 3 frozen ear-check clips → 1 moving clip with continuous music; Hadi judged the takes by ear 02:29',
'J0052':'n/a: mailbox','J0054':'effective: base worktree stale files 4→0, missing 39→0','J0056':'effective: loading page live v30 (one bar, last-5 cards, tap-to-play, no autoplay) as Hadi asked 01:32',
'J0058':'n/a: review','J0065':'unknown: merge and before/after not recorded in this row (reviews J0076 FAIL → J0089 PASS → J0095 PASS)',
'J0068':'n/a: review','J0075':'n/a: plan (effect measured by P051 combine)','J0076':'n/a: review (FAIL → fix)','J0077':'n/a: review (self-review flagged)',
'J0078':'n/a: plan (effect measured at b036-040 build)','J0079':'n/a: plan + key frames','J0080':'n/a: plan update',
'J0082':'effective: unit test double-image stills 0 (tool only; film unchanged, identity 9/10 + 1 run-noise)',
'J0084':'pending: Ravi takes 0→111 made, effect when placed (P068)','J0085':'n/a: review (self-review flagged)','J0086':'n/a: plan',
'J0088':'effective: narration ≠ final script 34→27 (rest = 24 new beats for P066 + 3 P051-locked)','J0089':'n/a: review','J0090':'n/a: structure only, no visible change (122-beat timeline, identity 10/10)',
'J0091':'n/a: review (self-review flagged)','J0092':'pending: full-length score not merged (P067m)','J0093':'n/a: review (self-review flagged)',
'J0094':'n/a: review','J0095':'n/a: review','J0096':'n/a: review','J0102':'n/a: review (integrated 8699f9c)',
}
STALE={'J0041':('2026-12-11 01:33:10','stopped','no effect: render loops orphaned and stopped by Ravi 01:33 (tray 12/41, book 30/41 kept in plans/jobs/J0041-tilt16b/); re-planned as P041/P059','closed P090-R: real end = Ravi stop 01:33:10 (TIMINGS)'),
'J0048':('2026-12-11 01:31:00','done','pending: 28 placeholder takes made (f2733ea, ASR 21/28 exact); superseded by P064 full Ravi takes, not placed','closed P090-R: end = last logged step 01:31:00 (TIMINGS row J0048 review file)')}
log={'rebuilt':0,'eff':0,'norm':0,'stale':0,'renum':[]}
def took(a,b):
    import datetime as dt; f='%Y-%m-%d %H:%M:%S'; s=int((dt.datetime.strptime(b,f)-dt.datetime.strptime(a,f)).total_seconds()); return f'{s//60}:{s%60:02d}'
def fx(lines):
    ids=[int(m.group(1)) for l in lines for m in [re.match(r'\| J(\d+) ',l)] if m]; nxt=max(ids)+1
    seen={}; out=[]
    for l in lines:
        if not re.match(r'\| J\d+ ',l): out.append(l); continue
        c=sz._cells(l); jid=c[0]
        if jid in FULL: c=FULL[jid][:]; log['rebuilt']+=1
        else:
            if len(c)==13: c.insert(10,'—')
            while len(c)<14: c.append('')
        # duplicates: the later-started FIX row of J0025/J0029 gets a new id
        if jid in ('J0025','J0029') and c[1]=='FIX':
            new='J%04d'%nxt; nxt+=1; log['renum'].append(f'{jid}→{new}')
            c[13]=(c[13]+'; ' if c[13] else '')+f'renumbered from {jid} (duplicate id) by P090-R; commits/branch notes still say {jid}'
            c[0]=new; jid=new
        if jid in STALE:
            e,st,ef,n=STALE[jid]; c[7]=e; c[8]=took(c[6],e); c[9]=st; c[10]=ef; c[13]=(c[13]+'; ' if c[13] else '')+n; log['stale']+=1
        key=c[0]
        if c[10].lower().startswith('n.a.'): c[10]='n/a:'+c[10][4:]; log['norm']+=1
        orig=jid if not any(r.endswith('→'+jid) for r in log['renum']) else [r.split('→')[0] for r in log['renum'] if r.endswith('→'+jid)][0]
        fin=c[9].split()[:1] and c[9].split()[0] in ('done','pass','fail','merged')
        if fin and not R.match(c[10] or ''):
            k=orig if orig in EFF and not (orig in ('J0025','J0029') and c[1]=='FIX') else None
            if c[1]=='FIX' and orig=='J0029': v='pending: motor-yacht views node held out of v31 (depends on tilt images; re-bound in P060)'
            elif c[1]=='FIX' and orig=='J0025': v=None
            else: v=EFF.get(orig)
            if v:
                old=c[10] if c[10] not in ('—','') else ''
                c[10]=v+(f' [was: {old}]' if old and not old.startswith('[') else ''); log['eff']+=1
        out.append(sz._row(c))
    # fix the cross-reference "re-queue of J0025" on the renumbered J0029 row
    m={r.split('→')[0]:r.split('→')[1] for r in log['renum']}
    out=[l.replace('(re-queue of J0025)',f'(re-queue of {m["J0025"]})') if m.get('J0025') and l.startswith('| '+m.get('J0029','x')+' ') else l for l in out]
    return out
sz._ledger(fx); print(log)
