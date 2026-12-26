"""SYS-CLAIMPROOF-QUALITY-U3-3 (redo of -2; round-2 copy kept as cpq_enum_r2.py) enumeration: every review that GAVE a verdict,
finished Dec 25 2026 12:00 EST .. job start, read across all four verdict
spellings; holes listed per shortcut review; set-equality both ways."""
import sys, json, datetime as dt, collections
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb

W0 = dt.datetime.fromisoformat('2026-12-25T12:00:00-05:00')
W1 = dt.datetime.fromisoformat('2026-12-25T16:49:00-05:00')   # this job's start
SPELL = ('review_verdicts', 'method_verdict', 'verdict', 'method_verdict_given')

def verdict(j):
    for k in SPELL:
        v = j.get(k)
        if isinstance(v, dict):
            v = ' '.join(map(str, v.values()))
        if isinstance(v, str) and v.strip():
            return v.strip().lower()
    return None

def gave_verdict(j):
    # a review job: REV- id, or type review that names what it reviews.
    # AUDIT-U3-METHOD is type review but RECEIVED its verdict (no reviews field).
    return j['id'].startswith('REV-') or (j.get('type') == 'review' and j.get('reviews'))

class FinishedAtError(ValueError):
    pass

PRE_SNAPSHOT = None   # jobs.json as committed just before W0 (git), loaded lazily

def _pre_snapshot():
    global PRE_SNAPSHOT
    if PRE_SNAPSHOT is None:
        import subprocess
        ops = '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops'
        c = subprocess.check_output(['git', '-C', ops, 'rev-list', '-1', '--before=2026-12-25 12:00:00 -0500',
                                     'HEAD', '--', 'jobs.json'], text=True).strip()
        raw = subprocess.check_output(['git', '-C', ops, 'show', c + ':jobs.json'], text=True)
        PRE_SNAPSHOT = {j['id']: j for j in json.loads(raw)['jobs']}
    return PRE_SNAPSHOT

def finished_ts(j):
    """finished_at -> epoch seconds. ISO text (tz-aware) or finite epoch int/float.
    Absent -> None. Anything else (bool, naive/garbage text, inf/nan, other types,
    huge ints) is refused by name -- never silently dropped (REV-...-U3-2 H1)."""
    v = j.get('finished_at')
    if v is None:
        return None
    if isinstance(v, bool):
        raise FinishedAtError(f"{j['id']}: finished_at is a boolean {v!r}")
    if isinstance(v, (int, float)):
        try:
            f = float(v)
        except OverflowError:
            raise FinishedAtError(f"{j['id']}: finished_at epoch too large")
        if f != f or f in (float('inf'), float('-inf')) or not (1e9 <= f <= 1e10):
            raise FinishedAtError(f"{j['id']}: finished_at epoch out of range {str(v)[:30]}")
        return f
    if isinstance(v, str):
        try:
            t = dt.datetime.fromisoformat(v.strip())
        except ValueError:
            raise FinishedAtError(f"{j['id']}: finished_at not ISO text {v[:40]!r}")
        if t.tzinfo is None:
            raise FinishedAtError(f"{j['id']}: finished_at ISO text without timezone {v[:40]!r}")
        return t.timestamp()
    raise FinishedAtError(f"{j['id']}: finished_at of type {type(v).__name__}")

def in_window(j, pre=None):
    t = finished_ts(j)
    if t is None:
        # absent: only allowed when the verdict already existed before the window
        if verdict(j) is None:
            return False                      # not finished, no verdict: not a review result
        snap = _pre_snapshot() if pre is None else pre
        if j['id'] in snap and verdict(snap[j['id']]):
            return False                      # proven finished before W0
        raise FinishedAtError(f"{j['id']}: verdict present but finished_at absent and no verdict before 12:00")
    return W0.timestamp() <= t <= W1.timestamp()

# (review id, hole tag, class, caught?, gate sub-check or reason)
# classes: a interface/consumer field unprobed, b outside boundary, c wrong
# reference/class, d relationship/lifecycle/provenance, e live/planned values,
# f consistency across enforcement points/consumers.
HOLES = [
 ("REV-SYS-GEN-LAYER-PREFLIGHT-4","H1 dispatch/assignment/import spellings the live builder does not use","b",0,"outside: rescope 12:15 accepted; live builder sites all covered"),
 ("REV-U2-COMPARE-SET-INSTANCE","H1 anisotropic/reflected transform passes (only max column norm pinned)","a",0,"matrix IS read; G1 forces the field, not the sub-property partition"),
 ("REV-U2-COMPARE-SET-INSTANCE","H2 instance present in one dump only (FIX1-only rendered, GEN-only recoloured)","d",1,"G4 missing-in-each per source pair"),
 ("REV-U2-COMPARE-CAMERA-FILTER","H1 GEN intrinsics unchecked, missing GEN lens falls back to FIX1","d",1,"G4 missing-in-GEN / disagree cases"),
 ("REV-SYS-REDO-CHAIN-REVIEW-TYPE","H1 reviews target malformed or nonexistent still exempts","d",1,"G4 record vs register lookup, missing target"),
 ("REV-SYS-REDO-CHAIN-REVIEW-TYPE","H2 type/reviews read differently by redo_chain predicate and jobsdb._copy_review_verdicts","f",1,"G2 field read in two modules"),
 ("REV-U2-COMPARE-CAMERA-FILTER-2","H1 duplicate channel names, wrong-first passes","a",1,"survivor rule: catalogue duplicate shape must be killed"),
 ("REV-U2-COMPARE-CAMERA-FILTER-2","H2 fractional res accepted","a",1,"survivor rule: catalogue fraction-as-int shape"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE","H1 silent site cap (_CAP=16)","a",0,"internal constant of the mutation tool, not an input read"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE","H2 crashed mutants ignored by assert_all_fail","a",0,"outcome classification internal to the tool"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE","H3 no equivalent-mutant triage","c",0,"method reference wrong; reviewer judgement"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE","H4 live verdict spellings (shortcut (superseded), mixed) not enumerated","e",1,"G3 census of register verdict values"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE","H5 _verdict_time accepts garbage/-1/inf","a",1,"G1 finished_at read -> malformed partition"),
 ("REV-U2-COMPARE","H1 PACING-P1 subtree span-exempt instead of judged vs time-shifted FIX1","d",0,"needs a functional invariant (time shift); not derivable"),
 ("REV-U2-COMPARE","H2 fade member sz_fade not judged against control","d",0,"relationship inside one source; G4 pairs sources only"),
 ("REV-U2-COMPARE","H3 unknown one-sided channel / duplicate object key pass","a",1,"G4 missing-in-each + survivor duplicate shape"),
 ("REV-U2-COMPARE","H4 provenance late_keys/unreadable/sha256 fields not required valid","a",1,"G1 provenance keys are read -> missing/malformed partitions (round 2 filed d; review flag 3: G1-only catch = class a)"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE-2","H1 mutant labels collide (dotted keys)","a",0,"internal label encoding"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE-2","H2 malformed allow containers crash unnamed","a",1,"G1 allow_* arguments read -> malformed partition"),
 ("REV-SYS-KNOWN-BAD-CATALOGUE-2","H3 mutants alias base (mutating one corrupts base)","d",0,"state aliasing; no persisted output, G5 does not trigger"),
 ("REV-U2-COMPARE-2","H1 fade control holds outside enter span not judged","d",0,"functional invariant over frames"),
 ("REV-SYS-RENDER-ADMISSION-DEPS","H1 live render id spellings (U3-render, U6-render) escape","e",1,"G3 census of register id shapes"),
 ("REV-SYS-RENDER-ADMISSION-DEPS","H2 gate identified by substring GATE/EVALDUMP/PROOF, not the film-proven gate","c",0,"wrong class identity; reviewer judgement"),
 ("REV-SYS-CONSTRAINT-STRIP-STR","H1 promises fallback filters kind promise; live watchable items are kind estimate","e",1,"G3 census of register kind values"),
 ("REV-SYS-PREVIEW-ESTIMATE-PASS","H1 odd_last_t missing/None/inf falls back to last_frame_t","a",1,"G1 odd_last_t read -> missing/malformed partition"),
 ("REV-U3-KIT-STAGING","H1 kept overlap shrink x0.904/x0.612 refused (reference FIX-PATTERNS only)","c",0,"wrong reference; reviewer judgement"),
 ("REV-U3-KIT-STAGING","H2 leader radius not judged in world space (inherits parent scale)","d",0,"transform-inheritance semantics; not derivable from reads"),
 ("REV-U3-SPEC-SKELETON","H1 builder-consumed literals unpinned (0/16); 347 survivors triaged without consumer","a",1,"G1 consumer scan of kit/build_unit + survivor file:line rule"),
 ("REV-U3-SPEC-SKELETON","H2 workshop path kit/assets/workshop_set.blend does not exist (skill rule 5 wrong)","c",0,"cited source itself wrong; pin-source check passes it"),
 ("REV-U3-KIT-STAGING-3","H1 declared overlap span licenses any size (breathing, pop, hold 0.3)","d",0,"temporal invariant inside span"),
 ("REV-U3-KIT-STAGING-2","N1 world_sizing refuses the kit's own draw_on entrance","c",0,"kit grammar not consulted; reviewer judgement"),
 ("REV-U3-KIT-STAGING-2","N2 leader pin end never judged (word end only)","d",0,"pin end never read, so G1/G4 never see it"),
 ("REV-SYS-CONTENTION-ATTRIB","H1 heredoc python3 - and python3 -c workers classify non-worker","e",1,"G3 census of live process argv shapes"),
 ("REV-SYS-CONTENTION-ATTRIB","H2 offender between 5-min polls invisible; absolute 'no worker' wording","d",0,"sampling lifecycle; functional"),
 ("REV-U3-SPEC-SKELETON-2","H1 mix.score pinned to old baked score; pin provenance 'file exists'","c",1,"G3b pin source: cited PLAN.md line must contain the pinned value"),
 ("REV-CHUNK-MAP","H1 10/18 boundaries start even; draft_core.validate_chunks refuses","f",1,"G2 producer and consumer validator both read chunk starts"),
 ("REV-SYS-CONTENTION-ATTRIB-2","H1 system identity by cmdline substring (mention of hatch-execd)","e",1,"G3 census: live bash -c wrappers carry script text"),
 ("REV-SYS-CONTENTION-ATTRIB-2","H2 mixed material precedence names only the worker","d",0,"combination inside one source; G4 pairs sources only"),
 ("REV-DRAFT-PRESET","H1 stale frames kept on re-draw (overwrite off, no binding)","d",1,"G5 persisted output -> rerun-after-input-change case"),
 ("REV-DRAFT-PRESET","H2 audio unbound (wav twice unit length passes)","d",1,"G4 wav vs unit frames disagree case"),
 ("REV-U3-SPEC-SKELETON-3","H1 AUDIO_MAP hand-written, misses pauses/gain_env/env_unit","a",1,"G1 consumer scan includes callee signature params"),
 ("REV-U3-KIT-STAGING-4","H1 one overlap factor consumed with two meanings (x0.375)","f",1,"G2 overlap read by arrow_seat and world_sizing -> joint case"),
 ("REV-SYS-DRAFT-POLICY","H1 status superseded/cancelled treated open (live false ESTOPEN)","e",1,"G3 census of register status values"),
 ("REV-SYS-DRAFT-POLICY","H2 per-chunk render ids (DRAFT-U3-C1...) invisible","e",0,"planned values; no live job yet, gate cannot discover"),
 ("REV-DRAFT-PRESET-2","H1 linked libraries and preset scripts not bound to frames","d",1,"G5 .blend input -> library/script census required"),
 ("REV-CHUNK-MAP-2","H1 hand overrides applied to any footage (no source binding)","d",1,"G5 stored measured values -> source-changed case"),
 ("REV-CHUNK-MAP-2","H2 hard parity raise refuses valid starts after H147","c",0,"reference changed by Hadi decision; reviewer judgement"),
 ("REV-AUDIT-U3-METHOD","H1 construction judged from pre-v3 inventory, not v6","c",0,"research audit; gate domain is check code"),
 ("REV-AUDIT-U3-METHOD","H2 verdict classes by keyword with default fallback","c",0,"research audit; method wrong"),
 ("REV-AUDIT-U3-METHOD","H3 U3-57 objective fix presented as taste; questions lack spoken words","a",0,"research audit; gate domain is check code"),
 ("REV-SYS-DRAFT-POLICY-2","H1 two render-identity predicates disagree","f",1,"G2 render_kind read in render_policy and drift_check"),
 ("REV-SYS-DRAFT-POLICY-2","H2 15 fps text left in docstring/order/skill lines","f",1,"G2 edited-line prefix grep"),
 ("REV-SYS-DRAFT-POLICY-3","H1 RENDER POLICY line updated in 2 of 4 skills","f",1,"G2 edited-line prefix grep ('RENDER POLICY:') finds 4 files"),
 ("REV-U3-KIT-STAGING-5","H1 shaft_d/length/overlap carried per record, not bound across records/spec","f",1,"G2b cross-record case (amended G2): seat and world records each valid alone, disagreeing on shaft_d/length"),
 ("REV-SYS-CLAIMPROOF-QUALITY-U3","H1 rule from 2 builds; misses most holes; presence-only","c",0,"research; sample/reference wrong"),
 ("REV-DRAFT-PRESET-3","H1 indirect relative library resolved parent-relative (Blender: main-relative)","c",0,"wrong model of Blender semantics; reviewer judgement"),
# --- round 3: the 7 shortcut reviews round 2 dropped (epoch finished_at), holes split
# on the reviewer's ';'-separated shortcut clauses, quoted in CLAIMPROOF-QUALITY-U3.md ---
 ("REV-GATE-U2-GEN","H1 compare proof not content-bound (colour cell/0.5 shift at non-proof frame, truncated proof PASS)","d",1,"G5 stored measured values -> re-run after dump input changes while proof stays"),
 ("REV-GATE-U2-GEN","H2 missing not_evaluated/late_keys/unreadable/shapes PASS (vs present-and-empty)","a",1,"G1 keys read -> missing partition"),
 ("REV-GATE-U2-GEN","H3 shapes entry deleted and MESH->EMPTY retype PASS","d",1,"G4 gen vs fix1 dump: missing-in-one and disagree cases"),
 ("REV-GATE-U2-GEN","H4 presence covers 1217/1315 keys, 98 undeclared, flip PASS","d",1,"G4 dump keys vs presence declarations: missing-in-B case"),
 ("REV-GATE-U2-GEN","H5 measured_alpha deleted/wrong frames silently skipped","a",1,"G1 measured_alpha read -> missing/malformed partition"),
 ("REV-GATE-U2-GEN-2","H1 compare contract pins count not identity (42 copies of row0, points_judged=True)","a",1,"survivor rule duplicate-row shape + G1 bool-for-int malformed"),
 ("REV-GATE-U2-GEN-2","H2 FIX1 reference provenance unvalidated (gate hashes fix1, never validates)","d",1,"G4 gen vs fix1 provenance: malformed/missing in B"),
 ("REV-GATE-U2-GEN-2","H3 malformed shapes entry (int) / type value (list) crash unnamed TypeError","a",1,"G1 malformed partition"),
 ("REV-GATE-U2-GEN-3","H1 gen channels=5/True crashes check_provenance unnamed","a",1,"G1 malformed partition"),
 ("REV-GATE-U2-GEN-3","H2 malformed compare result (required=int, stats/camera=list) crashes detail formatting","a",1,"G1 malformed partition"),
 ("REV-SYS-DAILIES-TRIGGER","H1 parity count not frame identity (duplicate/out-of-range odd files complete pass A)","d",0,"missed: G4 forces a disagree case, not equal-count/different-identity"),
 ("REV-SYS-DAILIES-TRIGGER","H2 render job None proves parity","a",1,"G1 render job read -> missing partition"),
 ("REV-SYS-DAILIES-TRIGGER","H3 inf odd_done met; inf/nan total/rate crash unnamed","a",1,"G1 malformed partition"),
 ("REV-SYS-DAILIES-TRIGGER","H4 preview_job substring id shadowed by held preview-mentioning job","e",1,"G3 census of live register values of the field read (the held job is live)"),
 ("REV-SYS-DAILIES-TRIGGER-2","H1 parity_counts 10**400 OverflowError unnamed","a",0,"missed: G1 forces a malformed partition, not the beyond-float block (builders already used 10**30)"),
 ("REV-SYS-ESTIMATE-DONE-PROMISE","H1 told_finish=10**400/negative OverflowError unnamed","a",0,"missed: enumeration probed 10**30; G1 does not fix which huge value"),
 ("REV-SYS-WRANGLER-ESTIMATE-BIND","H1 streak uncapped (10^9 wakes, 10**5000 crash) vs drift cap","f",0,"missed: amended G2 runs G1 partitions through both points, not each point's cap constant"),
 ("REV-SYS-WRANGLER-ESTIMATE-BIND","H2 promises {}/items None silent vs drift named","f",1,"G2 joint malformed-partition case through wrangler and drift"),
]

FIRST_ROUND = {  # reviewed target is round 1 (no predecessor in the chain)
 "REV-U2-COMPARE-SET-INSTANCE","REV-U2-COMPARE-CAMERA-FILTER","REV-SYS-REDO-CHAIN-REVIEW-TYPE",
 "REV-SYS-KNOWN-BAD-CATALOGUE","REV-U2-COMPARE","REV-SYS-RENDER-ADMISSION-DEPS",
 "REV-SYS-CONSTRAINT-STRIP-STR","REV-SYS-PREVIEW-ESTIMATE-PASS","REV-U3-KIT-STAGING",
 "REV-U3-SPEC-SKELETON","REV-SYS-CONTENTION-ATTRIB","REV-CHUNK-MAP","REV-DRAFT-PRESET",
 "REV-SYS-DRAFT-POLICY","REV-AUDIT-U3-METHOD","REV-SYS-CLAIMPROOF-QUALITY-U3",
 "REV-GATE-U2-GEN","REV-SYS-DAILIES-TRIGGER","REV-SYS-ESTIMATE-DONE-PROMISE","REV-SYS-WRANGLER-ESTIMATE-BIND"}
UNAMENDED_G2_MISSES = {("REV-U3-KIT-STAGING-5",), ("REV-SYS-WRANGLER-ESTIMATE-BIND","H2")}
EXPECTED = (59, 39)   # reviewer probe REV-SYS-CLAIMPROOF-QUALITY-U3-2

import re
def checks_of(h):
    return set(re.findall(r'\bG[1-5]b?\b|survivor', h[4])) if h[3] else set()

def class_check_consistent():
    """review flag 3: a catch by field-level checks only (G1/survivor) is class a;
    a catch by G2 only is class f; by G3 only is e (G3b pin -> c allowed)."""
    bad = []
    for h in HOLES:
        c = checks_of(h)
        if c and c <= {'G1', 'survivor'} and h[2] != 'a': bad.append(h[:2])
        if c and c <= {'G2', 'G2b'} and h[2] != 'f': bad.append(h[:2])
        if c == {'G3'} and h[2] != 'e': bad.append(h[:2])
        if c == {'G3b'} and h[2] not in 'ce': bad.append(h[:2])
    return bad

def main():
    d = jobsdb.read()
    rev = [j for j in d['jobs'] if gave_verdict(j) and in_window(j)]
    v = {j['id']: verdict(j) for j in rev}
    bad = [i for i, x in v.items() if x is None]
    assert not bad, f"review without readable verdict: {bad}"
    shortcut = {i for i, x in v.items() if x.startswith('shortcut')}
    right = {i for i, x in v.items() if x.startswith('right way')}
    other = set(v) - shortcut - right
    assert not other, f"unknown verdict words: {other}"
    listed = {h[0] for h in HOLES}
    assert listed == shortcut, f"missing {shortcut-listed} extra {listed-shortcut}"
    named10 = {"REV-U3-KIT-STAGING","REV-U3-SPEC-SKELETON","REV-DRAFT-PRESET","REV-SYS-DRAFT-POLICY",
               "REV-CHUNK-MAP","REV-SYS-CONTENTION-ATTRIB","REV-DRAFT-PRESET-2","REV-SYS-DRAFT-POLICY-2",
               "REV-U3-KIT-STAGING-4","REV-CHUNK-MAP-2"}
    later = {"REV-AUDIT-U3-METHOD","REV-SYS-DRAFT-POLICY-3","REV-U3-KIT-STAGING-5"}
    assert named10 | later <= listed
    assert len({(h[0], h[1]) for h in HOLES}) == len(HOLES), "hole listed twice"
    assert all(h[2] in "abcdef" and len(h[2]) == 1 for h in HOLES), "one class per hole"
    assert FIRST_ROUND <= shortcut
    cls = collections.Counter(h[2] for h in HOLES)
    caught = collections.Counter(h[2] for h in HOLES if h[3])
    fr = [h for h in HOLES if h[0] in FIRST_ROUND]
    assert (len(rev), len(shortcut)) == EXPECTED, f"census {len(rev)}/{len(shortcut)} != reviewer {EXPECTED}"
    bad = class_check_consistent(); assert not bad, f"class vs catching check: {bad}"
    print(f"reviews in window {len(rev)}: shortcut {len(shortcut)}, right way {len(right)}")
    print(f"holes {len(HOLES)}; first-round holes {len(fr)}")
    for c in "abcdef":
        print(f"  {c}: {cls[c]:2d} holes, caught {caught[c]}")
    print(f"caught {sum(caught.values())}/{len(HOLES)}; first-round caught {sum(h[3] for h in fr)}/{len(fr)}")
    frs = {h[0] for h in fr}
    fr_review_caught = sum(1 for r in frs if all(h[3] for h in HOLES if h[0] == r))
    print(f"first-round reviews whose every hole is caught: {fr_review_caught}/{len(frs)}")
    un = sum(1 for h in HOLES if h[3] and not any(h[0] == k[0] and (len(k) == 1 or h[1].startswith(k[1])) for k in UNAMENDED_G2_MISSES))
    r1 = sum(1 for h in HOLES if h[3] and checks_of(h) <= {'G1', 'survivor'})
    print(f"round-1 rule (consumer scan + survivor only) catches {r1}/{len(HOLES)}")
    print(f"caught under round-2 (unamended) G2: {un}/{len(HOLES)}")
    print("OK set-equality both ways; census equals reviewer 59/39; class/check consistent")

if __name__ == '__main__':
    main()
