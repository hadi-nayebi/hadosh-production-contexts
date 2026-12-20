#!/usr/bin/env python3
"""mint_critique.py -- create -> criticize -> update, at least twice (Hadi 2026-12-17 01:30).

Hadi 01:30: "Everything you create whether it's a minted job or even the
responses ... they all must be at least iterated twice ... Stop waiting for me
to criticize it."  Hadi 01:31: "continue to do the same thing proactively
rather than waiting for me".

This module is the shared critique layer for TEST rounds:
  * audit(inst)        -> list of findings (deterministic checks C1..C10)
  * passes(inst)       -> recorded critique passes from front matter `critique:`
  * critique_ok(inst)  -> True when >=2 passes recorded and the newest pass is
                          clean or every finding it names was fixed
  * record(id, n, by, note) -> append one pass (front matter `critique:` list)

The gate (jobs.py readiness / lane_wake) calls critique_ok. Production is
judged the same as test for critique owed (critique_needed): the 18:10
right-first-time tightening requires >=2 passes before CLAIMABLE for every
minted job, so production PENDING/HELD must be offered critique passes or it
deadlocks (37 HELD on C173, 2026-12-19). critique_ok keeps its production
exemption only so already-CLAIMABLE production stays claimable
(grandfathered, Ravi 2026-12-19); the CLAIMABLE flip itself is gated strict
by right_first_time. Graduated production also keeps its side-chat review
of the run (Hadi 2026-12-16 20:19) -- that reviews the output, this
critiques the mint.  SINGLE-LEAD pass 2 (Hadi 2026-12-19 16:42: Noema
stopped, Ravi runs everything, nothing waits on Noema): the pass-2 critic must
be a distinct stream from the minter, the pass-1 critic and the input
producers; the side label alone never refuses, and no approval-deadline wait
applies to a distinct-stream critic.

CLI:
  mint_critique.py audit [--types T,..] [--json]       one pass over open rounds
  mint_critique.py record <id> --pass N --by <who> --note "..."
  mint_critique.py ok <id>                              exit 0 ok / 1 not
  mint_critique.py selftest
"""
import argparse, datetime as dt, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))           # .../polish/plans
ROOT = os.path.dirname(PLANS)                                     # .../polish
INST = os.path.join(PLANS, "job_instances")

PDF_TYPES = ["PDF-SEGMENT", "PDF-SEG-CONTEXT", "PDF-SEG-DRAFT", "PDF-PANEL-IMAGE",
             "PDF-SEG-IMAGE", "PDF-ASSEMBLE", "PDF-FRESH-CHECK", "PDF-LEGIBILITY",
             "PDF-RAISE10", "PDF-APPLY", "PDF-STAMP80", "PDF-FINAL100",
             "OPS-LANE-WAKEUP", "OPS-LANE-RESPOND"]
OPEN = {"PLANNED", "PENDING", "CLAIMABLE", "HELD", "ESCALATED", "BLOCKED"}
KNOWN_LIFECYCLES = OPEN | {"CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW",
                           "DONE", "CONDENSED", "KILLED", "INVALIDATED",
                           "CANCELLED", "REJECTED"}
MIN_PASSES = 2                       # Hadi 01:30 "at least iterated twice"
CRITIQUE_LIFECYCLES = ("PENDING", "HELD", "CLAIMABLE")  # only these owe/record critique
V44_FONT = "PatrickHand-Regular"     # STANDARDS V44 caption_font (FONT-0110)
# STAMPFIX-1400 (A-294, Ravi proposal r-1908, Noema view owed): Hadi stamps a
# unit once, so the unit-level files his stamp writes are ONE canonical copy
# that downstream readers (next unit's ready-pdf --prev-stamps, FINAL100,
# stamp_check pdf_score_<sha>.md basename, shared-pack readers) read; both
# copies of a test round target them, the second copy re-reads the same row.
# UNIT-PDF likewise: its final_pdf deliverable is the one shared-pack
# approved_units/unit-NN.pdf (input:true in the type), both copies bind it.
CANON_SHARED_TYPES = {"PDF-STAMP80", "PDF-FINAL100", "UNIT-PDF"}
def _canon_unit_out(p):
    return bool(re.fullmatch(r"plans/context/units/unit-\d+/(STAMPS\.md|pdf_score_[0-9a-f]{64}\.md|segments\.json)", p)
                or re.fullmatch(r"plans/shared/(approved_units/(unit-\d+\.pdf|MANIFEST\.md)|CHANGELOG\.md)", p))
FEEDBACK_TYPES = {"PDF-APPLY"}   # type inputs name HADI_FEEDBACK_*.md; PDF-RAISE10 dropped (RAISEFB Hadi 2026-12-17 13:24: raise precedes STAMP80, the feedback writer; mint_input_gate (a) pins it when present)


# ---------------------------------------------------------------- front matter
def split_fm(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text
    return text[4:end], text[end + 5:]

def load(path):
    import yaml
    text = open(path, encoding="utf-8").read()
    fm, body = split_fm(text)
    if fm is None:
        return {}, text
    return (yaml.safe_load(fm) or {}), body

def scalar(fm_text, key):
    m = re.search(r"^" + re.escape(key) + r":\s*'?([^'\n]*)", fm_text or "", re.M)
    return (m.group(1).strip() if m else "")

def inst_path(iid):
    return os.path.join(INST, iid + ".md")

def type_version(t):
    for p in glob.glob(os.path.join(PLANS, "job_types", "*", t + ".md")):
        if "/_later/" in p or "/_reviews/" in p:
            continue
        m = re.search(r"^version:\s*(\d+)", open(p, encoding="utf-8").read(), re.M)
        if m:
            return int(m.group(1))
    return None


# A-1269 (n-3112): pair table + form resolver live in pin_pairs.py, shared
# with clone_mint re-pin so minter and critic cannot drift on the pair list.
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from pin_pairs import PIN_PAIRS, pin_hash_form, hash_pin, pin_hexlen
PIN_FORMS_OF = pin_hash_form   # selftests swap this


# ---------------------------------------------------------------- passes
def passes(fm):
    c = fm.get("critique") or []
    return [p for p in c if isinstance(p, dict) and p.get("pass")]

# GATE4-1415 (approver3 evidence ~/workspace/scratch/appr3/note1.md, note2.md; Hadi 13:03
# "inspect and approve each other's"): Noema's mint streams recorded pass 2 themselves --
# by "<stream>-p2", side "ravi", same second as pass 1 -- so 40+ rounds went CLAIMABLE
# with no other-side look. A pass >=2 is a self-pass (never counts, never recordable) when
# its critic is pass 1's stream (after stripping a -p<N> suffix), when it lands within
# SELF_PASS_WINDOW_S of pass 1, or when its `by` names one lead and its side label the other.
SELF_PASS_WINDOW_S = 60   # source: same-second self passes (identical at) in approver3 evidence; a real second look takes minutes
def _stream(by):
    return re.sub(r"-p\d+$", "", str(by or "").strip().lower())
def _at(x):
    try:
        t = dt.datetime.fromisoformat(str(x).strip().replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        return None
def self_pass_reason(earlier, p, now=None):
    """earlier = passes before p (list of dicts). '' when p is a genuine later pass."""
    by = str(p.get("by", "") or "")
    st = _stream(by)
    for e in earlier:
        es = _stream(e.get("by"))
        if st and es and (st == es or st.startswith(es + "-") or es.startswith(st + "-")):
            return f"critic {by!r} is the same stream as earlier pass {e.get('pass')} ({e.get('by')!r})"
    named, label = _side_of(by), _side_of(p.get("side"))
    if named and label and named != label:
        return f"critic {by!r} names {named} but is labelled side {label}"
    p1 = [e for e in earlier if str(e.get("pass")) == "1"]
    t = _at(p.get("at")) if now is None else now
    t1 = _at(p1[0].get("at")) if p1 else None
    if t and t1 and abs((t - t1).total_seconds()) < SELF_PASS_WINDOW_S:
        return f"recorded {abs((t - t1).total_seconds()):.0f}s after pass 1 (< {SELF_PASS_WINDOW_S}s: not a second look)"
    return ""

# A-987 (manifesto 15:00, REG11-R shape): a redo copy inherits the rejected
# original's critique block verbatim (jobs.py review() copied the whole fm),
# so pass1 19:07 + pass2 19:12 on PDF-PANEL-IMAGE-U6S1P1-noema-REG11 opened
# its redo (minted 19:26) CLAIMABLE 33s later with no critique of the redo
# itself -- audit C65 flagged copied critique, but critique_ok (the picker /
# readiness / batch gate) never read redo_of, so the picker counted it ready.
# A critique stamp counts only for the instance that existed when it was
# recorded: on a redo (redo_of set) passes stamped before the redo's own
# creation (history "redo of" entry, else the attempt_history rejection that
# minted it) are inherited marks, dropped like GATE4 self-passes; a redo
# whose creation time cannot be proven drops every stamp (fail closed, the
# engine stamps history on every redo). Non-redo rounds unchanged.
def redo_created_at(fm):
    if not str(fm.get("redo_of") or "").strip():
        return None
    # Reviews-2038 plant (REG13-R shape): redo_of stamped at mint, then a
    # BLOCKED->CLAIMABLE reactivate appends attempt_history AFTER the fresh
    # critique passes; taking min(attempt_history) as creation moved t0 past
    # pass1/pass2, own_passes=[] and the picker re-owed pass 1 on a CLAIMABLE
    # job. A "minted" history stamp is this instance's own creation and wins
    # over any later attempt entry; inherited stamps predate it and drop.
    for h in fm.get("history") or []:
        m = re.match(r"-?\s*'?(\S+?)'?\s+PLANNED->PENDING minted\b", str(h))
        if m and _at(m.group(1)):
            return _at(m.group(1))
    ts = []
    for h in fm.get("history") or []:
        m = re.match(r"-?\s*'?(\S+?)'?\s+.*\bredo of\b", str(h))  # history lines may carry the YAML "- " item prefix
        if m and _at(m.group(1)):
            ts.append(_at(m.group(1)))
    for a in fm.get("attempt_history") or []:
        if isinstance(a, dict) and _at(a.get("at")):
            ts.append(_at(a.get("at")))
    if ts:
        return min(ts)
    # Reviews-1748 (REG12/REG13 shape): redo_of is also stamped at mint on
    # regression rounds that are not engine redos; their history carries
    # "PLANNED->PENDING minted", never "redo of", so creation was
    # unprovable and EVERY stamp dropped forever -- picker re-offered
    # pass 1 on REG12 (already flagged pair-complete) and REG13 (pass1+
    # pass2 clean, CLAIMABLE) every wake. The earliest history stamp
    # proves this instance existed from then; inherited stamps predate
    # it and still drop, stamps recorded on this instance count.
    for h in fm.get("history") or []:
        m = re.match(r"-?\s*'?(\S+?)'?\s+", str(h))
        if m and _at(m.group(1)):
            ts.append(_at(m.group(1)))
    return min(ts) if ts else None
def own_passes(fm):
    """Critique passes recorded on THIS instance (A-987: inherited redo
    stamps predate the redo and never count toward its gate)."""
    ps = passes(fm)
    if not str(fm.get("redo_of") or "").strip():
        return ps
    t0 = redo_created_at(fm)
    if t0 is None:
        return []
    return [p for p in ps if _at(p.get("at")) and _at(p.get("at")) >= t0]

# SINGLE-LEAD PASS-2 INDEPENDENCE (Hadi 2026-12-19 16:42: Noema stopped, Ravi
# runs everything including reviews, nothing waits on Noema; REG48 pair minted
# pass1 clean 21:45Z, independent Ravi critic verified clean, but the old
# non-minting-side rule + 30m approval deadline idled lanes 30m per fresh
# pair). Supersedes UNBLOCK-2210's side/deadline gate: a pass 2+ critic is
# independent iff its stream is distinct from the minter stream, every earlier
# pass critic, and every input producer. Side label alone never refuses.
# A bare lead name (minted_by "ravi") names a side, not a stream: a suffixed
# critic stream (ravi-critic1646) is distinct from it, while the bare lead
# itself, the exact minter stream, and its -p<N>/suffixed variants are not.
# APPROVAL_DEADLINE_MIN stays only as a legacy constant for lane_wake text.
APPROVAL_DEADLINE_MIN = 30
def _stream_conflict(critic, other):
    """True when critic cannot be shown distinct from `other`'s stream."""
    sc, so = _stream(critic), _stream(other)
    if not sc or not so:
        return False
    if sc == so:
        return True
    if so in ("ravi", "noema") and sc.startswith(so + "-"):
        return False   # bare other = side label; suffixed critic is a distinct stream
    if sc in ("ravi", "noema") and so.startswith(sc + "-"):
        return True    # bare-lead critic vs that lead's stream: distinctness unprovable
    return sc.startswith(so + "-") or so.startswith(sc + "-")
def _minter_stream(fm):
    return fm.get("minted_by") or fm.get("writer") or ""
def _latest_at(fm):
    ts = [t for t in (_at(p.get("at")) for p in own_passes(fm)) if t]  # A-987 inherited stamps start no clock
    return max(ts) if ts else None
def pass2_fallback_due(fm, now=None):
    """Legacy name (lane_wake): a distinct-stream pass 2+ is due immediately
    once owed -- no 30m approval-deadline wait under single-lead (16:42)."""
    if str(fm.get("run_kind", "")).strip() not in ("test", "production"): return False
    return critique_needed(fm) >= 2
_INPUT_MAKER_CACHE = {}
def input_makers(fm, read=None):
    """Streams that claimed/produced this round's depends_on instances (never pass-2 critics)."""
    out = set()
    for d in fm.get("depends_on_instances") or []:
        dfm = None
        if read:
            try: dfm = read(d)
            except Exception: continue
        else:
            path = inst_path(str(d))
            try: key = (path, os.path.getmtime(path), os.path.getsize(path))
            except OSError: continue
            if key not in _INPUT_MAKER_CACHE:
                try: _INPUT_MAKER_CACHE[key] = load(path)[0]
                except Exception: _INPUT_MAKER_CACHE[key] = {}
            dfm = _INPUT_MAKER_CACHE[key]
        for k in ("claimed_by", "run_by", "submitted_by"):
            if dfm.get(k): out.add(_stream(dfm.get(k)))
        for h in dfm.get("history") or []:
            if isinstance(h, dict) and h.get("by"): out.add(_stream(h.get("by")))
    out.discard("")
    return out
def _pass2_independence_reason(fm, by):
    """'' when `by` is a distinct stream from minter + input producers."""
    if _stream_conflict(by, _minter_stream(fm)):
        return f"critic {by!r} is the minter stream ({_minter_stream(fm)!r})"
    for maker in sorted(input_makers(fm)):
        if _stream_conflict(by, maker):
            return f"critic {by!r} produced this round's inputs ({maker!r})"
    return ""
def _fallback_pass_ok(fm, ps, i):
    """Legacy pass2_by_fallback stamps: valid iff distinct-stream independent
    (no deadline: a flagged pass recorded <30m after pass 1 now counts)."""
    p = ps[i]
    if not p.get("pass2_by_fallback"): return False
    if not str(p.get("by") or "").strip(): return False
    if _pass2_independence_reason(fm, p.get("by")): return False
    return not any(_stream_conflict(p.get("by"), e.get("by")) for e in ps[:i])

def critique_ok(fm):
    """True when the instance needs no more critique before it is claimable.

    GAPS-0436 C430: the gate validates the marks themselves, not only their
    count. may_record() enforces independence at record time, but a hand-edited
    critique: block (same critic twice, minter/input-maker pass 2, passes 2+3 with no
    pass 1, fixed with no fixes) previously read as ok and opened CLAIMABLE --
    the hand-off mark existed with no gate behind it (Hadi 19:51)."""
    if str(fm.get("run_kind", "")).strip() != "test":
        # Production exemption = grandfather only: an already-CLAIMABLE
        # production job stays claimable/pickable (Ravi 2026-12-19).
        # Whether critique is OWED is critique_needed, which judges
        # production strict; the PENDING/HELD -> CLAIMABLE flip is gated
        # strict by right_first_time._critique_ok.
        return True
    ps = own_passes(fm)  # A-987: inherited redo stamps never open the gate
    try:
        nums = sorted(int(p.get("pass")) for p in ps)
    except (TypeError, ValueError):
        return False
    # GATE4-1415 + single-lead 16:42: self-passes and non-independent passes
    # (minter stream / input producer) never count (dropped, not fatal), so a
    # genuine later distinct-stream pass still opens it; side label alone
    # never drops a pass.
    ps = [p for i, p in enumerate(ps) if int(p.get("pass")) < 2
          or not (self_pass_reason(ps[:i], p) or _pass2_independence_reason(fm, p.get("by")))]
    nums = sorted(int(p.get("pass")) for p in ps)
    # Duplicate pass numbers are real (parallel critics both record pass 1:
    # PDF-ASSEMBLE-U13-noema-REG5), so numbering need not be unique; what must
    # hold is a pass 1, a pass >=2, and >=2 distinct critics.
    if 1 not in nums or max(nums) < MIN_PASSES:
        return False
    bys = [str(p.get("by", "")).strip().lower() for p in ps]
    if not all(bys) or len(set(bys)) < MIN_PASSES:
        return False
    for _i, p in enumerate(ps):
        if not str(p.get("note") or "").strip():
            return False
        if str(p.get("verdict", "")).lower() == "fixed" and not p.get("fixes"):
            return False
    # List order is append order: the newest mark decides. max(pass) took the
    # first of duplicate pass-2 entries, so a flagged pass 2 recorded after a
    # clean pass 2 still read ok (PDF-LEGIBILITY-U3-noema-CAL7, CLAIMABLE).
    return str(ps[-1].get("verdict", "")).lower() in ("clean", "fixed")

def critique_needed(fm):
    """Pass number owed next, or 0 when none is owed.

    Production judged the same as test (Ravi 2026-12-19): right_first_time
    demands >=2 passes before CLAIMABLE for every minted job, so a
    production job that owes passes must say so here or no lane is ever
    offered the critique and it sticks PENDING/HELD forever. Judged strict
    (as a test round) because critique_ok's production exemption is the
    already-CLAIMABLE grandfather, not a statement that nothing is owed.
    Other run_kinds (adopted/typo) owe nothing here; C15 owns the typo."""
    if str(fm.get("run_kind", "")).strip() not in ("test", "production"):
        return 0
    # Cancelled-pair race (TestB 2026-12-19 20:27): picker offered CRITIQUE
    # from a snapshot taken before the pair was CANCELLED. A round outside
    # the critique states owes nothing, so the offer-print recheck and
    # may_record both refuse instead of burning a lane wake / stamping a
    # dead round. Absent lifecycle (plants, pre-stamp mints) still owes.
    _lc = str(fm.get("lifecycle") or "").strip()
    if _lc and _lc not in CRITIQUE_LIFECYCLES:
        return 0
    if critique_ok(dict(fm, run_kind="test")):
        return 0
    ps = own_passes(fm)  # A-987: inherited redo stamps never open the gate
    try:
        nums = [int(p["pass"]) for p in ps]
    except (TypeError, ValueError):
        return 1  # C48: unparseable pass mark; owed restarts at pass 1, never crash
    if 1 not in nums:
        # W4 backlog (LEGIBILITY CAL9 x5): minted with no pass 1, other side
        # recorded pass 2/3, gate requires pass 1 but may_record refused it
        # as "already recorded" -- permanently unpickable. The minting-side
        # pass 1 is still owed and recordable late; independence rests on
        # the non-minting pass already on file.
        return 1
    return max(nums) + 1

def _side_of(x):
    x = str(x or "").strip().lower()
    for side in ("ravi", "noema"):
        if x == side or x.startswith(side + "-") or x.startswith(side + " "):
            return side
    return ""

def minting_side(fm):
    """Side that ran the mint: minted_by (stamped by jobs.py mint), else writer."""
    return _side_of(fm.get("minted_by")) or _side_of(fm.get("writer"))

def may_record(fm, n, by, by_side="", fallback=False):
    """Hadi 01:30/01:31 + single-lead 2026-12-19 16:42: pass 2+ is recorded by a
    stream distinct from the minter, earlier critics and input producers;
    side label alone never refuses and no deadline wait applies. `fallback`
    is accepted for legacy callers and changes nothing."""
    if n < 1:
        return False, "pass numbers start at 1"
    _lc = str(fm.get("lifecycle") or "").strip()
    if _lc and _lc not in CRITIQUE_LIFECYCLES:
        return False, f"pass {n} refused: round is {_lc}, out of the critique pool (cancelled-pair race recheck)"
    owed = critique_needed(fm) or (max([int(p["pass"]) for p in own_passes(fm)] or [0]) + 1)
    if n < owed:
        return False, f"pass {n} refused: already recorded (pass {owed} is owed next); a re-recorded pass is not a second look"
    if n != owed and n > owed:
        return False, f"pass {n} refused: pass {owed} is owed first"
    if not str(by or "").strip():
        return False, f"pass {n} refused: critic (by) is empty"
    if n == 1 and own_passes(fm):  # A-987: inherited stamps do not make pass 1 "late"
        # late pass 1 (see critique_needed): minting side only, shown by side
        side = _side_of(by_side) or _side_of(by)
        ms = minting_side(fm)
        if ms and side != ms:
            return False, f"pass 1 refused: late pass 1 is the minting side's ({ms}), critic side {side or 'unknown'}"
    if n >= 2:
        side = _side_of(by_side) or _side_of(by)
        _indep = _pass2_independence_reason(fm, by)
        if _indep:
            return False, f"pass {n} refused: {_indep}; pass 2+ needs a distinct-stream critic (single-lead 16:42)"
        if by and any(str(p.get("by", "")).strip().lower() == by.strip().lower() for p in own_passes(fm)):
            return False, f"pass {n} refused: {by} already recorded a pass on this round; pass 2 needs another critic"
        # GATE4-1415: same stream, side mislabel, or <60 s after pass 1 is a self-pass.
        _why = self_pass_reason(own_passes(fm), {"by": by, "side": by_side}, now=dt.datetime.now(dt.timezone.utc))
        if _why:
            return False, f"pass {n} refused: {_why} (GATE4 self-pass)"
        # GATE4-1415: the side label must be the recording lead's (SZ_AUTHOR) when known.
        _lead = _side_of(os.environ.get("SZ_AUTHOR"))
        if _lead and side and side != _lead:
            return False, f"pass {n} refused: labelled side {side} but recorded by lead {_lead} (GATE4 side label)"
    return True, ""

# A-1569 (manifesto 2026-12-19 22:00): pass 2 called 15 reservoir jobs
# clean 21:15-21:17 that audit invalidated minutes later. The checks
# existed in audit() -- C1e stale embedded pin (standards_sha), C75
# phantom overlay / thirteen-arrow counted_overlays, C70 deliverable
# check does not shell-parse, C6 font mismatch -- but record() never
# ran them, so a critic who skipped or ignored `audit --ids` could
# still stamp clean. The pass-2 gate now runs audit itself: an
# approving verdict (clean/fixed) at pass >= 2 is refused while any
# of these codes fire. Flagged stays recordable (that is how the
# flaw gets on file); pass 1 is untouched (A-1569 names pass 2, and
# pass 1 may precede the fix that pass 2 then verifies).
PASS2_AUDIT_CODES = ("C1e", "C75", "C70", "C6")
def pass2_audit_findings(iid, fm):
    """audit() findings in PASS2_AUDIT_CODES for this instance. Fail
    closed: an audit crash is a finding, never a clean pass."""
    try:
        tv = {fm.get("type_id"): type_version(fm.get("type_id"))}
        return [f for f in audit(iid, fm, {iid: fm}, tv)
                if f[0] in PASS2_AUDIT_CODES]
    except Exception as e:
        return [("C1e", f"pass-2 audit could not run: {type(e).__name__}: {e}",
                 "fix the audit crash; unchecked is not clean")]

def record(iid, n, by, note, verdict="clean", fixes=None, path=None, by_side="", fallback=False):
    """Append one pass to front matter `critique:` (text edit, rest of file byte-identical)."""
    path = path or inst_path(iid)
    text = open(path, encoding="utf-8").read()
    fm_text, body = split_fm(text)
    if fm_text is None:
        raise SystemExit(f"no front matter: {path}")
    import yaml
    fm = yaml.safe_load(fm_text) or {}
    ok, why = may_record(fm, n, by, by_side, fallback=fallback)
    if not ok:
        raise SystemExit(why)
    if int(n) >= 2 and str(verdict).lower() in ("clean", "fixed"):
        _bad = pass2_audit_findings(iid, fm)
        if _bad:
            raise SystemExit(
                f"pass {n} {verdict} refused (A-1569 pass-2 audit gate): "
                + "; ".join(f"{c}: {t} [{h}]" for c, t, h in _bad)
                + " -- record --verdict flagged, or delete both copies and remint under the fix; never clean")
    fallback = bool(fallback) and n >= 2   # legacy provenance stamp; independence is the gate
    if not str(note or "").strip():
        raise SystemExit(f"pass {n} refused: note is empty (the mark must say what was checked)")
    if str(verdict).lower() == "fixed" and not fixes:
        raise SystemExit(f"pass {n} refused: verdict fixed with no --fix lines (name what was fixed)")
    entry = {"pass": int(n), "by": by, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "verdict": verdict, "note": note}
    if by_side:
        entry["side"] = by_side
    if fixes:
        entry["fixes"] = list(fixes)
    if fallback:
        entry["pass2_by_fallback"] = True
    line = yaml.safe_dump([entry], width=10000, sort_keys=False, allow_unicode=True).rstrip("\n")
    if re.search(r"^critique:\s*\[\]\s*$", fm_text, re.M):
        fm_text = re.sub(r"^critique:\s*\[\]\s*$", "critique:\n" + line, fm_text, count=1, flags=re.M)
    elif re.search(r"^critique:\s*$", fm_text, re.M):
        # append after the last item of the existing block
        lines = fm_text.split("\n"); i = lines.index("critique:") + 1
        while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("  ")):
            i += 1
        lines[i:i] = line.split("\n"); fm_text = "\n".join(lines)
    else:
        fm_text = fm_text.rstrip("\n") + "\ncritique:\n" + line
    yaml.safe_load(fm_text)  # must still parse
    open(path, "w", encoding="utf-8").write("---\n" + fm_text + "\n---\n" + body)
    return entry


# GATE4-1415 font-by-bytes helpers (shared rule with mint_input_gate (c))
FONT_CONSUMERS = {"PDF-FRESH-CHECK", "PDF-LEGIBILITY", "PDF-STAMP80", "PDF-FINAL100", "PDF-RAISE10", "PDF-APPLY"}
PDF_FIELD_KEYS = ("pdf", "pdf_path", "pdf_file", "unit_pdf", "source_pdf", "before_file")
_FONT_CACHE = {}
def pdf_fonts(path):
    key = (path, os.path.getmtime(path) if os.path.exists(path) else 0)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    try:
        out = subprocess.run(["pdffonts", path], capture_output=True, text=True, timeout=60)
        r = None if out.returncode else sorted({l.split()[0].split("+")[-1] for l in out.stdout.splitlines()[2:] if l.strip()})
    except Exception:
        r = None
    _FONT_CACHE[key] = r
    return r
FONTS_OF = pdf_fonts   # selftests swap this
def font_violations(fonts):
    """V44: only PatrickHand* allowed; an empty list (raster pages) is clean."""
    return sorted(x for x in (fonts or []) if not str(x).startswith("PatrickHand"))
def pinned_pdfs(fm):
    out = []
    for s in fm.get("source") or []:
        sp = str(s.get("path", "")) if isinstance(s, dict) else str(s).strip().split()[0] if str(s).strip() else ""
        if sp.lower().endswith(".pdf"):
            out.append(sp)
    for k in PDF_FIELD_KEYS:
        v = fm.get(k)
        if isinstance(v, str) and v.lower().endswith(".pdf"):
            out.append(v.strip())
    return list(dict.fromkeys(out))

# ---------------------------------------------------------------- audit checks
def git_blob(path):
    try:
        return subprocess.run(["git", "hash-object", path], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""

def pair_id(iid):
    if "-ravi-" in iid:
        return iid.replace("-ravi-", "-noema-")
    if "-noema-" in iid:
        return iid.replace("-noema-", "-ravi-")
    return ""

def _fm_of(iid, cache):
    if iid not in cache:
        p = inst_path(iid)
        if not os.path.exists(p):
            cache[iid] = None
        else:
            try:
                fm = load(p)[0]
                cache[iid] = fm if isinstance(fm, dict) else {"_fm_error": f"front matter is {type(fm).__name__}, not a mapping"}
            except Exception as e:
                # ENGFIX-1507b: a sibling with unparseable front matter crashed the whole
                # audit sweep (yaml error out of _fm_of: pair C3, deps C2, producer C1).
                # Cache the error; audit() reports it as a C59 finding and continues.
                cache[iid] = {"_fm_error": f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else e}"}
    return cache[iid]

def segment_roots(iid, cache, seen=None):
    """PDF-SEGMENT instances reachable upstream through depends_on_instances."""
    seen = seen if seen is not None else set()
    if iid in seen:
        return set()
    seen.add(iid)
    fm = _fm_of(iid, cache)
    if not fm:
        return set()
    if fm.get("type_id") == "PDF-SEGMENT":
        return {iid}
    out = set()
    for d in fm.get("depends_on_instances") or []:
        out |= segment_roots(str(d), cache, seen)
    sf = str(fm.get("segments_file") or "")
    m = re.search(r"job_instances/(PDF-SEGMENT-[^/]+)/", sf)
    if m:
        out.add(m.group(1))
    return out

_SEG_OVERRIDE = {}

def _other_unit(fm, unit):
    """STAMPFIX-1400: a node scoped to a different unit (story-order prev-unit
    STAMP80 edge) carries that unit's segment plan; C4 compares plans only
    within this instance's unit."""
    sc = fm.get("scope")
    u = str(sc.get("unit", "") or "") if isinstance(sc, dict) else ""
    return bool(unit and u and u != unit)

def _nearest_plan(deps, cache, seen, unit=""):
    """segments_file plan of the nearest upstream assembler (the plan the PDF was built on).

    Breadth-first with a visited set (queueR406): the old two-loop recursion
    re-entered on already-seen deps in its second loop, so a self- or
    cyclic depends_on chain recursed until RecursionError — the audit sweep
    crashed instead of flagging the cycle [c18-dep-cycle-crash]."""
    queue = [d for d in deps if d not in seen]
    while queue:
        nxt = []
        for d in queue:
            if d in seen:
                continue
            seen.add(d)
            fm = _fm_of(d, cache) or {}
            if _other_unit(fm, unit):
                continue
            m = re.search(r"job_instances/(PDF-SEGMENT-[^/]+)/", str(fm.get("segments_file") or ""))
            if m:
                return m.group(1)
            nxt += [str(x) for x in fm.get("depends_on_instances") or []]
        queue = nxt
    return None

def _root_segs(iid, cache, seg, seen, unit=""):
    """(segment-plan root, segment carried on this path) pairs upstream of iid."""
    if iid in seen:
        return set()
    seen = seen | {iid}
    fm = _fm_of(iid, cache)
    if not fm or _other_unit(fm, unit):
        return set()
    seg = seg or str((fm.get("scope") or {}).get("segment", "") or "")
    if fm.get("type_id") == "PDF-SEGMENT":
        return {(iid, seg)}
    out = set()
    for d in fm.get("depends_on_instances") or []:
        out |= _root_segs(str(d), cache, seg, seen, unit)
    m = re.search(r"job_instances/(PDF-SEGMENT-[^/]+)/", str(fm.get("segments_file") or ""))
    if m:
        out.add((m.group(1), seg))
    return out

def _segments(seg_iid):
    if seg_iid in _SEG_OVERRIDE:
        return _SEG_OVERRIDE[seg_iid]
    p = os.path.join(INST, seg_iid, "segments.json")
    if not os.path.exists(p):
        return {} if not seg_iid.startswith("PDF-SEGMENT") else None
    d = json.load(open(p))
    segs = d.get("segments", []) if isinstance(d, dict) else d
    return {str(x.get("id")): {k: x.get(k) for k in ("panels", "beats", "scene_id")} for x in segs if isinstance(x, dict)}

def _consumes(fm, seg, deps, cache):
    """Does this round consume segment `seg`? Unit-level rounds consume all."""
    sc = str((fm.get("scope") or {}).get("segment", "") or "")
    return (not sc) or sc == seg


def _live_lanes(side):
    """Lane names a cron actually wakes on `side`, from lanes.<side>.yaml chats
    `live:` flags. None when that side declares no live flags yet (staged:
    gate binds only sides that declare them)."""
    try:
        txt = open(os.path.join(PLANS, "job_types", "lanes", f"lanes.{side}.yaml")).read()
    except OSError:
        return None
    flags = re.findall(r"^  (\w+):\s*\{[^}]*live:\s*(true|false)", txt, re.M)
    if not flags:
        return None
    return {name for name, live in flags if live == "true"}

# C70 deliverable-check shell-parse (sprint0519; Noema n-3094/n-3095):
# PDF-SEG-DRAFT v19 check 2 (balloons_effects_briefs) carried an apostrophe
# in panel'?s? inside a single-quoted python3 -c, so bash -n exited 2 on
# BOTH REG11 copies -- noema BLOCKED honestly, ravi sealed SUBMITTED past
# it. No critique check ever shell-parsed a minted deliverable check, so
# pass 1 + pass 2 approved a check no worker could run verbatim. Every
# minted (filled) deliverable check on a live round (open, claimed,
# submitted or in review -- the ravi REG11 copy sealed IN_REVIEW past it,
# so review must see the flag), test or production, must parse under
# bash -n; an unfilled <placeholder> fails parse too and is the same
# class of mint defect. Done/dead rounds exempt (history).
_BASH_N_CACHE = {}
def shell_parse_error(check):
    """'' when `check` shell-parses under bash -n, else the first error line."""
    if check not in _BASH_N_CACHE:
        try:
            r = subprocess.run(["bash", "-n"], input=check, text=True,
                               capture_output=True, timeout=10)
            err = "" if r.returncode == 0 else \
                f"bash -n exit {r.returncode}: {(r.stderr.strip().splitlines() or [''])[0][:160]}"
        except Exception as e:   # fail closed: unparseable-by-us is not clean
            err = f"bash -n could not run: {type(e).__name__}: {e}"
        _BASH_N_CACHE[check] = err
    return _BASH_N_CACHE[check]

# C72 standards_ids = whole pinned groups (A-1316, Context 0819 REG30):
# the pair minted standards_ids T1-T4 V1-V37 (cloned from an older round)
# while its pinned STANDARDS.draft.json blob 02ed877b -- and lane_wake's
# whole-group injection -- carry visual to V45. The pack check binds the
# minted set, so V38-V45 could never reach the drafter and pass1+pass2
# approved it: C26 checks standards_groups names whole groups, nothing
# checked the minted ids equal those groups in the pinned file.
_STD_DOC_CACHE = {}
def standards_doc(fm):
    """{group: [ids]} from the instance's pinned standards file, or None
    when the pinned bytes cannot be read here (C1/C54 own missing pins;
    an unreadable pin is never judged against a drifted disk copy)."""
    sha = str(fm.get("standards_sha") or "").strip().lower()
    paths = [str(fm.get(k) or "").strip() for k in ("standards_file", "video_json")]
    for s in fm.get("source") or []:
        sp = str(s.get("path", "")) if isinstance(s, dict) else str(s).strip().split()[0] if str(s).strip() else ""
        if "/context/STANDARDS" in sp:
            paths.append(sp)
            if not sha and isinstance(s, dict):
                sha = str(s.get("sha") or "").strip().lower()
    key = (tuple(p for p in paths if p), sha)
    if key in _STD_DOC_CACHE:
        return _STD_DOC_CACHE[key]
    raw = None
    if re.fullmatch(r"[0-9a-f]{40}", sha):   # pinned git blob, exact bytes
        for root in (os.environ.get("SZ_GIT_ROOT", ""), ROOT, PLANS,
                     os.path.expanduser("~/workspace/section-zero/repo")):
            if root and os.path.isdir(os.path.join(root, ".git")):
                try:
                    r = subprocess.run(["git", "-C", root, "cat-file", "blob", sha],
                                       capture_output=True, timeout=20)
                except Exception:
                    continue
                if r.returncode == 0:
                    raw = r.stdout
                    break
    if raw is None:
        for p in paths:
            if not p:
                continue
            fp = p if os.path.isabs(p) else os.path.join(ROOT, p)
            if not os.path.exists(fp):
                fp = os.path.join(PLANS, p)
            if not os.path.exists(fp):
                continue
            data = open(fp, "rb").read()
            if sha and sha not in (git_blob(fp), hashlib.sha256(data).hexdigest()):
                continue   # disk drifted from the pin: not the pinned groups
            raw = data
            break
    doc = None
    if raw is not None:
        try:
            d = json.loads(raw.decode("utf-8"))
            d = d.get("standards", d) if isinstance(d, dict) else {}
            doc = {g: [str(x["id"]) for x in rows if isinstance(x, dict) and x.get("id")]
                   for g, rows in d.items() if isinstance(rows, list)}
        except Exception:
            doc = None
    _STD_DOC_CACHE[key] = doc
    return doc

def audit(iid, fm, cache, tv):
    """Deterministic critique checks.  Each finding = (code, text, fix_hint)."""
    f = []
    t = fm.get("type_id"); lc = fm.get("lifecycle"); side = str(fm.get("side", "")).split()[0] if fm.get("side") else ""
    # C1 inputs exist at pinned sha.  Pass-2 refinement (critique of the checker):
    # STANDARDS.* evolve and are injected at pickup, so their pin drift is not a
    # defect; a missing output of a producer that is not DONE yet is the expected
    # HELD wait (C2 covers producers that do not exist or are dead).
    deps = [str(d) for d in fm.get("depends_on_instances") or []]
    # TLDR-0310b: sources also arrive as strings "path @<sha256>" (PDF-FRESH-CHECK);
    # skipping non-dict entries made C1 blind to every pin on those rounds, so a
    # stale embedded video_json_sha passed pass1+pass2 clean (U11-R8/U8-R9).
    def _src(s):
        if isinstance(s, dict):
            return str(s.get("path", "")), str(s.get("sha") or "")
        m = re.match(r"^(\S+)\s+@([0-9a-f]{40,64})$", str(s).strip())
        return (m.group(1), m.group(2)) if m else (str(s).strip(), "")
    for s in fm.get("source") or []:
        sp, spin = _src(s)
        if not sp:
            continue
        if "/context/STANDARDS" in sp:
            continue
        p = os.path.join(ROOT, sp)
        m = re.search(r"job_instances/([^/]+)/", sp)
        prod = m.group(1) if m else ""
        pfm = _fm_of(prod, cache) if prod else None
        waiting = bool(prod) and pfm is not None and pfm.get("lifecycle") not in ("DONE",)
        if not os.path.exists(p):
            if not waiting:
                f.append(("C1", f"source missing: {sp}", "hold on exact producer or remint"))
        elif spin and not waiting:
            if len(spin) == 64:
                b = hashlib.sha256(open(p, "rb").read()).hexdigest()
            else:
                b = git_blob(p)
            if b and b != spin:
                f.append(("C1s", f"source sha drift: {sp}", "repin or remint"))
    # C1e embedded resolve pins: blind/done checks enforce *_sha fields against the
    # file itself, so a stale one refuses at run time even when source pins are fresh
    # (U11-R8: video_json_sha abf1da27 vs STANDARDS.draft.json actual cd3798bd).
    # A-1269: every PIN_PAIRS pair value-checked in the form the type's
    # checks compare (40-hex git oid or 64-hex sha256); before, only 64-hex
    # pins were checked, so REG14's stale 40-hex segments_sha (U11 oid vs
    # U13 panel_list) audited clean. Wrong-length pins are C54's shape flag.
    for _pk, _sk, _form in PIN_PAIRS:
        _pp, _pin = str(fm.get(_pk) or ""), str(fm.get(_sk) or "")
        _resolved = PIN_FORMS_OF(fm.get("type_id"), _pk, _sk) if _form == "type" else _form
        if _pp and re.fullmatch(r"[0-9a-f]{%d}" % pin_hexlen(_resolved), _pin):
            _fp = os.path.join(ROOT, _pp)
            if os.path.exists(_fp) and hash_pin(_fp, _resolved) != _pin:
                f.append(("C1e", f"embedded {_sk} stale vs {_pp}", "repin embedded sha both copies"))
    # C2 depends_on exist and are not dead
    for d in deps:
        dfm = _fm_of(d, cache)
        if dfm is None:
            f.append(("C2", f"depends_on missing instance {d}", "remint on real producer"))
        elif dfm.get("lifecycle") in ("INVALIDATED", "KILLED", "REJECTED", "CANCELLED"):
            # CANCELLED added queueR400: a cancelled producer's input can never
            # arrive either, but C2's dead list omitted it, so a round depending
            # on a cancelled instance audited clean of C2 [c2-cancelled-blind]
            f.append(("C2", f"depends_on {d} is {dfm.get('lifecycle')} (input can never arrive)", "remint on live producer"))
    # C3 same input both sides
    pid = pair_id(iid)
    if pid:
        pfm = _fm_of(pid, cache)
        if pfm is None:
            # lane rounds run per side chat, so a missing pair is not a C3 fault;
            # every other type needs both copies on one input.
            # A-1288 (REG15-R): a redo (-R) is a single-side retry of an
            # already-paired round, not a new round -- when the original's
            # pair exists, no -R pair is owed (minting one would rerun the
            # side that already passed). An unpaired original still flags.
            _orig3 = str(fm.get("redo_of") or "").strip() or (iid[:-2] if iid.endswith("-R") else "")
            _redo_paired = bool(_orig3) and iid == _orig3 + "-R" and pair_id(_orig3) \
                and _fm_of(_orig3, cache) is not None \
                and _fm_of(pair_id(_orig3), cache) is not None
            if t not in ("OPS-LANE-WAKEUP", "OPS-LANE-RESPOND") and not _redo_paired:
                f.append(("C3", f"no paired copy {pid}", "mint other side on same input (or claim-deadline covers)"))
        else:
            # pass-2 refinement: a side-own upstream chain (CAL/REG chains each side runs itself) differs
            # only by the side token in producer paths; that is the same input, not a repin fault.
            # ASSET-ADOPT/REGISTER test rounds likewise pin the per-side
            # registry-test-<side>.json by type design (r-1230/n-2251;
            # jobs.py queueR310 mint already treats it as not-an-input-
            # difference) -- audit lagged and flagged every pair C3
            # (A-1513/A-1515/A-1525 mint-mix R14/R15).
            def _n(x):
                x = re.sub(r"-(ravi|noema)-", "-SIDE-", x)
                x = re.sub(r"registry-test-(ravi|noema)\.json", "registry-test-SIDE.json", x)
                return re.sub(r"inbox_(ravi|noema)\b", "inbox_SIDE", x)
            a = sorted(_n(_src(s)[0]) for s in fm.get("source") or [])
            b = sorted(_n(_src(s)[0]) for s in pfm.get("source") or [])
            if a != b and t not in ("OPS-LANE-WAKEUP", "OPS-LANE-RESPOND") and pfm.get("lifecycle") not in ("INVALIDATED", "KILLED"):
                f.append(("C3", f"paired copy {pid} pins different inputs", "repin both to one input"))
            # C3 pins, not just paths (queueR399): same source path pinned at two
            # different shas, or divergent input_sha, is two different inputs
            # wearing one round — path-only compare audited it clean. Exact-path
            # pins only: a side-own chain path differs by the side token and its
            # bytes legitimately differ. Lane rounds exempt like C3 inputs.
            if t not in ("OPS-LANE-WAKEUP", "OPS-LANE-RESPOND") and pfm.get("lifecycle") not in ("INVALIDATED", "KILLED"):
                _pa = {_src(s)[0]: _src(s)[1] for s in fm.get("source") or []}
                _pb = {_src(s)[0]: _src(s)[1] for s in pfm.get("source") or []}
                _div = sorted(k for k in _pa.keys() & _pb.keys() if _pa[k] and _pb[k] and _pa[k] != _pb[k])
                if _div:
                    f.append(("C3", f"paired copy {pid} pins same source at different sha {_div}", "repin both copies to one sha"))
                _ia, _ib = str(fm.get("input_sha") or ""), str(pfm.get("input_sha") or "")
                if _ia and _ib and _ia != _ib:
                    f.append(("C3", f"paired copy {pid} input_sha differs ({_ia[:12]} vs {_ib[:12]})", "remint/repin pair on one input identity"))
            # C13 pair outputs must be side-owned (n-2436 RAISE10 U6 R4: both copies
            # targeted one unit-dir report+log, second run overwrites first evidence).
            # Applies to lane rounds too: C3 input pairing is exempt there (each side
            # chat wakes on its own report), but a shared report/resp target still
            # lets the second lane run overwrite the first lane's evidence.
            def _tgts(x):
                out = set()
                for k in ("target_files", "may_create_paths"):
                    for v in x.get(k) or []:
                        out.add(str(v.get("path", "") if isinstance(v, dict) else v).strip())
                # may_create_paths also holds JSON pointers (/panels, /pdf_sha) into the
                # instance's own target file (LEGIBILITY CAL8) — not shared outputs
                return {v for v in out if v and not v.startswith("/")}
            _shared = sorted(_tgts(fm) & _tgts(pfm))
            if t in CANON_SHARED_TYPES:
                _shared = [x for x in _shared if not _canon_unit_out(x)]
            if _shared and pfm.get("lifecycle") not in ("INVALIDATED", "KILLED"):
                f.append(("C13", f"paired copy {pid} shares target/may_create outputs {_shared}", "side-name outputs both copies"))
    # C4 single producer chain (A-138 mixed segment plans).  Pass-2 refinement:
    # two plans upstream are a defect only when they DISAGREE on a segment this
    # round consumes (U6 S1 is identical in both U6 plans, so S1 from the noema
    # chain beside S2-S4 from ravi-PROD is one consistent input).
    _c4sc = fm.get("scope")
    _c4unit = str(_c4sc.get("unit", "") or "") if isinstance(_c4sc, dict) else ""
    pairs = set()
    for d in deps:
        pairs |= _root_segs(d, cache, "", set(), _c4unit)
    m = re.search(r"job_instances/(PDF-SEGMENT-[^/]+)/", str(fm.get("segments_file") or ""))
    ref = m.group(1) if m else _nearest_plan(deps, cache, set(), _c4unit)
    roots = {r for r, _ in pairs} | ({ref} if ref else set())
    roots.discard(iid)
    if len(roots) > 1:
        ref = ref or sorted(roots)[0]
        refplan = _segments(ref)
        bad = []
        for r, seg in sorted(pairs):
            if r == ref:
                continue
            other = _segments(r)
            if refplan is None or other is None:
                bad.append(f"{r}:unreadable"); continue
            segs = [seg] if seg else sorted(set(refplan) | set(other))
            for sg in segs:
                if json.dumps(refplan.get(sg), sort_keys=True) != json.dumps(other.get(sg), sort_keys=True):
                    bad.append(f"{sg} via {r}")
        if bad:
            f.append(("C4", f"input chain mixes segment plans that disagree vs {ref}: {sorted(set(bad))}", "repoint to one plan (A-138)"))
    # C5 held_on exact
    if lc in ("HELD", "ESCALATED"):
        ho = str(fm.get("held_on") or "").strip()
        if not ho:
            f.append(("C5", "held with empty held_on", "name the exact instance/state"))
        else:
            for ref in re.findall(r"\b((?:PDF|OPS|ASSET)-[A-Z0-9-]+-(?:ravi|noema|pool)-[A-Za-z0-9-]+)", ho):
                if _fm_of(ref, cache) is None:
                    f.append(("C5", f"held_on names unknown instance {ref}", "fix held_on"))
    # C6 font V44
    if t == "PDF-ASSEMBLE" and str(fm.get("caption_font", "")).strip() not in ("", V44_FONT):
        f.append(("C6", f"caption_font {fm.get('caption_font')} != V44 {V44_FONT} (LEGIBILITY V5 ban: fails by construction)", "invalidate; REG3 carries V44"))
    if t in ("PDF-FRESH-CHECK", "PDF-LEGIBILITY"):
        for d in deps:
            dfm = _fm_of(d, cache) or {}
            if dfm.get("type_id") == "PDF-ASSEMBLE" and str(dfm.get("caption_font", "")).strip() not in ("", V44_FONT):
                f.append(("C6", f"checks a DejaVuSans PDF from {d}", "invalidate; remint on V44 PDF"))
    # GATE4-1415 C6 by bytes: pdffonts on every pinned input PDF of a PDF consumer, fail closed.
    # The caption_font field check above passed LEGIBILITY U12 R16-R50 clean while they pin
    # PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf (Helvetica, Helvetica-Bold; approver3 note2).
    # V44: only PatrickHand* (raster pages with no fonts pass). Honest-fail LEGIBILITY (D31,
    # expected_verdict FAIL + reason) is exempt, same as mint_input_gate (c).
    if t in FONT_CONSUMERS and str(fm.get("run_kind") or "") == "test" and lc in OPEN:
        _honest = (t == "PDF-LEGIBILITY" and str(fm.get("expected_verdict") or "").upper() == "FAIL"
                   and str(fm.get("expected_verdict_reason") or "").strip())
        _outs = {str(x) for k in ("target_files", "may_create_paths") for x in (fm.get(k) or []) if isinstance(fm.get(k), list)}
        for _pp in pinned_pdfs(fm):
            if _pp in _outs or _honest:
                continue
            _fp = os.path.join(ROOT, _pp)
            if not os.path.isfile(_fp):
                continue   # C1 owns absent sources (and the HELD producer wait)
            _fonts = FONTS_OF(_fp)
            if _fonts is None:
                f.append(("C6", f"pinned PDF {_pp} fonts unreadable (pdffonts failed)", "repair/sync the PDF; fail closed"))
                continue
            _bad = font_violations(_fonts)
            if _bad:
                f.append(("C6", f"pinned PDF {_pp} uses {_bad}, not V44 {V44_FONT}", "invalidate; remint on a V44 (PatrickHand) PDF"))
    # GATE4-1415 C58 self pass: a pass >=2 from the minting stream / mislabelled side / <60 s after pass 1
    if str(fm.get("run_kind") or "") == "test":
        _ps = passes(fm)
        for _i, _p in enumerate(_ps):
            try:
                _n = int(_p.get("pass"))
            except (TypeError, ValueError):
                continue
            if _n >= 2 and not critique_ok(fm):
                _why = self_pass_reason(_ps[:_i], _p) or _pass2_independence_reason(fm, _p.get("by"))
                if _why:
                    f.append(("C58", f"pass {_n} is a self-pass: {_why}", "record a real distinct-stream pass; it does not count toward CLAIMABLE"))
    # C61 RAISE10 source consolidation shape/headroom (A-708): U11-R11/U12-R12
    # pinned consolidation_v2.json with label-only items (no id, no unit);
    # mint_input_gate (d) now refuses that at mint, but critique audit never
    # read the consolidation, so already-minted copies passed pass1/2/3 clean
    # and BLOCKED on the lane (pdf_raise10_check known_items={None}). Same
    # rule, one owner: delegate to mint_input_gate.raise_headroom_errors so
    # critique approval refuses exactly what mint refuses.
    if t == "PDF-RAISE10" and str(fm.get("run_kind") or "") == "test" and lc in OPEN:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import mint_input_gate as _mig
        _fill = dict(fm); _fill.setdefault("instance_id", iid)
        for _e in _mig.raise_headroom_errors(t, _fill, ROOT):
            f.append(("C61", _e, "invalidate both copies; mint an id+unit-bearing consolidation version (producer) and remint (A-708)"))
    # C7 feedback source
    if t in FEEDBACK_TYPES:
        unit = str((fm.get("scope") or {}).get("unit", ""))
        # STAMPFIX-1400: mint_input_gate (a) accepts a feedback file that a
        # not-yet-DONE depends_on PDF-STAMP80 producer writes (mint-ahead,
        # placeholder = dependency, Hadi 13:19); C7 agrees with the gate.
        _fb_prod = any((_fm_of(str(d), cache) or {}).get("type_id") == "PDF-STAMP80"
                       and any("HADI_FEEDBACK_" in str(x) for x in ((_fm_of(str(d), cache) or {}).get("target_files") or []))
                       for d in deps)
        if not glob.glob(os.path.join(PLANS, "context", "units", unit, "HADI_FEEDBACK_*.md")) and not _fb_prod:
            f.append(("C7", f"no Hadi feedback file for {unit}", "invalidate; remint on a unit with feedback"))
    # C8 PDF focus, scope-lifted 2026-12-19: asset line launched 13:54,
    # U6/U7 final, U8 stamped 80 — ASSET-ADOPT/ASSET-PLAN test rounds on
    # final/stamped units 06/07/08 are film line, exempt; all other
    # ASSET-* test rounds still park during PDF focus.
    _c8_scope = fm.get("scope") if isinstance(fm.get("scope"), dict) else {}
    _c8_unit = str(_c8_scope.get("unit") or fm.get("unit") or "")
    _c8_exempt = t in ("ASSET-ADOPT", "ASSET-PLAN") and _c8_unit in ("unit-06", "unit-07", "unit-08")
    if str(t).startswith("ASSET-") and fm.get("run_kind") == "test" and lc in ("CLAIMABLE", "PENDING") and not _c8_exempt:
        f.append(("C8", "ASSET test round open during PDF focus (Hadi 23:28)", "park HELD on PDF focus"))
    # C9 superseded version
    try:
        v = int(fm.get("type_version") or 0)
    except Exception:
        v = 0
    cur = tv.get(t)
    if cur and v and v < cur and fm.get("run_kind") == "test" and lc in ("HELD", "CLAIMABLE", "PENDING"):
        f.append(("C9", f"pinned v{v} < current v{cur}", "invalidate superseded round"))
    # C12 embedded snapshot skew (A-282, LEGIBILITY U2 CAL7 REJECTED 08:42Z;
    # A-215/A-222/A-242/A-243/A-245 same fault): clone fills carried the
    # template's embedded `version:` (13) into a mint whose type_version pin
    # was current (16); C9 compared only the pin, so audit passed clean and
    # cross-review rejected the skew after the run. Embedded version must
    # equal the type_version pin on every open test round.
    try:
        ev = int(fm.get("version") or 0)
    except Exception:
        ev = 0
    if ev and v and ev != v and fm.get("run_kind") == "test" and lc in OPEN:
        f.append(("C12", f"embedded version {ev} != type_version {v}",
                  "invalidate; remint so embedded snapshot matches pin (A-282)"))
    # C14 test output is never accepted into production (Hadi 2026-12-16 23:41,
    # reservoir fills carry accept_output: false; queueR401): audit never read
    # the field, so a test round minted/cloned with accept_output true audited
    # clean and pass-2 critics checked it by hand every time. Explicit true
    # only — absent/false is the normal test shape, production may accept.
    if fm.get("run_kind") == "test" and lc in OPEN and \
            str(fm.get("accept_output")).strip().lower() in ("true", "yes", "1"):
        f.append(("C14", "test round carries accept_output true (test output must not enter production)",
                  "set accept_output false both copies; re-mint owed work as production after graduation"))
    # C15 identity fields agree with the instance id (queueR402): audit never
    # compared them, so a clone/remint carrying the other copy's instance_id or
    # side audited clean (picker/star attribution reads side, pair logic reads
    # the id token — disagreement is two identities on one round), and a
    # missing/typo'd run_kind escaped critique entirely: critique_ok treats
    # anything not exactly "test" as production-exempt and open_rounds swept
    # only run_kind == "test", so the round was never even audited
    # [c15-identity-blind]. Explicit production stays exempt; absent identity
    # fields are not flagged here (mint stamps them, other gates own presence).
    if lc in OPEN:
        _rk = str(fm.get("run_kind") or "").strip()
        if _rk not in ("test", "production"):
            f.append(("C15", f"run_kind {_rk!r} is neither test nor production (critique gate reads non-test as exempt)",
                      "stamp run_kind test or production, both copies"))
        _iid_fm = str(fm.get("instance_id") or "").strip()
        if _iid_fm and _iid_fm != iid:
            f.append(("C15", f"instance_id {_iid_fm} != instance {iid} (cloned identity)",
                      "restamp instance_id to this instance, both copies"))
        _sm = re.search(r"-(ravi|noema)-", iid)
        if _sm and side and side != _sm.group(1):
            f.append(("C15", f"side {side} != id side token {_sm.group(1)}",
                      "restamp side to the id token, both copies"))
        if t and not iid.startswith(str(t) + "-"):
            f.append(("C15", f"type_id {t} is not the id prefix of {iid}",
                      "restamp type_id to the id prefix or remint under the true type"))
    # C16 mint contract present (queueR404): an instance with empty source or
    # target never queues (TEMPLATE instance contract), but audit never read
    # either list for presence — C1 iterates source (empty iterates clean) and
    # C13 intersects targets (empty intersects clean), so a clone/remint that
    # dropped both audited [] clean and could pass critique into CLAIMABLE
    # with nothing to read and nothing to seal [c16-empty-contract-blind].
    # Entries that name no path (blank string, dict without path) count empty.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if not any(_src(s)[0] for s in fm.get("source") or []):
            f.append(("C16", "open test round has empty source (nothing pinned to read)",
                      "pin source paths at sha both copies, or invalidate"))
        _tf = [str(v.get("path", "") if isinstance(v, dict) else v).strip()
               for v in fm.get("target_files") or []]
        if not any(_tf):
            f.append(("C16", "open test round has empty target_files (nothing to seal)",
                      "name target_files both copies, or invalidate"))
    # C17 targets name this instance, not another (queueR405): queueR403 found
    # OPS-LANE-RESPOND-ravi-R2-R target_files[0] naming its REJECTED predecessor
    # R2.md by hand — a run would edit/seal against the rejected copy. Audit
    # never read target identity (C13 compares pair overlap only), so the
    # foreign-instance target audited [] clean [c17-foreign-target-blind].
    # Own instance file/dir is the normal shape; shared unit-dir canonical
    # targets stay C13/A-294 territory, not flagged here.
    if fm.get("run_kind") == "test" and lc in OPEN:
        for _k in ("target_files", "may_create_paths"):
            for _v in fm.get(_k) or []:
                _tp = str(_v.get("path", "") if isinstance(_v, dict) else _v).strip()
                _tm = re.search(r"job_instances/([A-Za-z0-9-]+-(?:ravi|noema|pool)-[A-Za-z0-9-]+?)(?:\.md|\.files/|/|$)", _tp)
                if _tm and _tm.group(1) != iid:
                    f.append(("C17", f"{_k} names foreign instance {_tm.group(1)} (run would seal against another copy)",
                              "retarget to this instance both copies, or remint"))
    # C62 target_files covers every output deliverable (n-2857: LEGIBILITY
    # U7 R39 both copies omitted deliverable hq_note <id>.files/submit.md
    # from target_files; seal touches exactly target_files and the hq_note
    # check reads that submit.md, yet audit p0 passed clean). Flag any
    # deliverable path absent from target_files unless it is an input or a
    # producer's file (in source, or under a foreign instance dir — gate /
    # pdf_binding / font_binding checks read those, the run never writes
    # them), or a directory covered by targets under it. A render_set dir
    # (.../<id>/render) is covered by its render-<n>.png sibling targets.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _tg62 = [str(v.get("path", "") if isinstance(v, dict) else v).strip()
                 for v in fm.get("target_files") or []]
        _src62 = {_src(s)[0] for s in fm.get("source") or []}
        for _d62 in fm.get("deliverables") or []:
            if not isinstance(_d62, dict):
                continue
            _dp = str(_d62.get("path") or "").strip().rstrip("/")
            if not _dp or _dp in _tg62 or _dp in _src62:
                continue
            _fm62 = re.search(r"job_instances/([A-Za-z0-9-]+?)(?:\.md|\.files/|/|$)", _dp)
            if _fm62 and _fm62.group(1) != iid:
                continue   # producer/input file under a foreign instance
            if any(_tg.startswith(_dp + "/") for _tg in _tg62):
                continue   # directory deliverable covered by targets under it
            if str(_d62.get("kind") or "") == "render_set" and \
                    any(re.fullmatch(re.escape(_dp) + r"-\d+\.png", _tg) for _tg in _tg62):
                continue   # render dir covered by render-<n>.png targets
            f.append(("C62", f"deliverable {_d62.get('kind')} {_dp} not in target_files "
                             "(seal touches exactly target_files; output would never land)",
                      "delete both copies; remint with every deliverable path in target_files"))
    # C63 deliverable-check pins vs record/file contents (n-2869/n-2872/n-2881:
    # LEGIBILITY U9 R41 + U8 R42 pdf_binding record-sha-full read the pre-raise
    # ASSEMBLE record against the raised PDF, FRESH-CHECK U6 R48 --assemble-record
    # likewise, RAISE10 U8 R17 --source-consolidation-sha != consolidation file;
    # every copy failed by construction, no worker could pass, yet audit passed
    # clean because C1/C1e check source/embedded pins, never the pins embedded
    # in deliverable check commands). Flag, deduped per check string:
    # record-sha-full <record> <key> <file> where record key != sha256(file);
    # --assemble-record <record> where its pdf_sha != --sha pin / sha256(--pdf);
    # --<x>-sha <64hex> where the paired --<x>[-pdf|-file] file exists and its
    # sha256 != pin. Absent files skip (output not built / producer waiting);
    # STANDARDS paths skip (injected at pickup, C1 precedent).
    if fm.get("run_kind") == "test" and lc in OPEN:
        _seen63 = set()
        def _sha63(_path):
            _fp = os.path.join(ROOT, _path)
            if "/context/STANDARDS" in _path or not os.path.isfile(_fp):
                return None
            return hashlib.sha256(open(_fp, "rb").read()).hexdigest()
        def _flag63(_msg):
            if _msg not in _seen63:
                _seen63.add(_msg)
                f.append(("C63", _msg,
                          "delete both copies; remint with mint-written record/pin carrying the judged file sha, never hand-repair"))
        for _d63 in fm.get("deliverables") or []:
            _chk63 = str(_d63.get("check") or "") if isinstance(_d63, dict) else ""
            if not _chk63:
                continue
            for _rec, _key, _file in re.findall(
                    r"record-sha-full\s+(\S+)\s+(\w+)\s+(\S+)", _chk63):
                _rp = os.path.join(ROOT, _rec)
                _actual = _sha63(_file)
                if _actual and os.path.isfile(_rp):
                    _m = re.search(rf"^{_key}:\s*([0-9a-f]{{64}})",
                                   open(_rp, encoding="utf-8", errors="replace").read(), re.M)
                    if _m and _m.group(1) != _actual:
                        _flag63(f"deliverable check record-sha-full {_rec} {_key}={_m.group(1)[:12]} "
                                f"!= sha256({_file})={_actual[:12]} (fails by construction)")
            _flags = dict(re.findall(r"--([a-z0-9-]+)\s+(\S+)", _chk63))
            _arec = _flags.get("assemble-record")
            if _arec:
                _rp = os.path.join(ROOT, _arec)
                _judged = _flags.get("sha") if re.fullmatch(r"[0-9a-f]{64}", _flags.get("sha") or "") else None
                _judged = _judged or (_sha63(_flags["pdf"]) if _flags.get("pdf") else None)
                if _judged and os.path.isfile(_rp):
                    _m = re.search(r"^pdf_sha:\s*([0-9a-f]{64})",
                                   open(_rp, encoding="utf-8", errors="replace").read(), re.M)
                    if _m and _m.group(1) != _judged:
                        _flag63(f"deliverable check --assemble-record {_arec} pdf_sha={_m.group(1)[:12]} "
                                f"!= judged pdf sha {_judged[:12]} (fails by construction)")
            for _name, _pin in _flags.items():
                if not re.fullmatch(r"[0-9a-f]{64}", _pin):
                    continue
                if _name == "sha":
                    _cands = ["pdf"]
                elif _name.endswith("-sha"):
                    _b = _name[:-4]
                    _cands = [_b, _b + "-pdf", _b + "-file"]
                else:
                    continue
                for _c in _cands:
                    _path = _flags.get(_c)
                    if _path:
                        _actual = _sha63(_path)
                        if _actual and _actual != _pin:
                            _flag63(f"deliverable check --{_name} {_pin[:12]} != sha256({_path})="
                                    f"{_actual[:12]} (fails by construction)")
                        break
    # C18 dependency graph is acyclic at this round (queueR406): C2 checks a
    # producer exists and is not dead, but a round depending on itself — or on
    # a producer that depends back on it — waits on its own output forever,
    # and pristine audit did worse than pass it clean: _nearest_plan recursed
    # on the cycle until RecursionError, killing the whole critique sweep
    # [c18-dep-cycle-crash]. Flag self/direct cycle; traversal is BFS now.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if iid in deps:
            f.append(("C18", "depends_on_instances names itself (waits on its own output)",
                      "drop the self-dependency both copies, or remint on the real producer"))
        for d in deps:
            if d != iid and iid in [str(x) for x in (_fm_of(d, cache) or {}).get("depends_on_instances") or []]:
                f.append(("C18", f"dependency cycle: {d} depends back on {iid} (neither can run first)",
                          "break the cycle both copies, or remint on a live producer"))
    # C19 lifecycle is a known state (queueR407): most checks gate on
    # lc in OPEN and open_rounds sweeps only OPEN, so a typo'd/missing
    # lifecycle (PENDNG) evaded C12/C14/C16-C18 and the sweep entirely —
    # planted PENDNG + embedded skew + accept_output true + empty contract
    # audited with none of those findings [c19-lifecycle-blind]. The round
    # is also never claimable (picker reads exact states), so it sits stuck
    # and unaudited. Same class as C15 run_kind. Production exempt.
    if fm.get("run_kind") == "test" and str(lc or "").strip() not in KNOWN_LIFECYCLES:
        f.append(("C19", f"lifecycle {lc!r} is not a known state (round escapes audit sweep and picker)",
                  "restamp lifecycle to a known state both copies, or invalidate"))
    # C20 version pin present, parseable and not from the future (queueR408):
    # C9 compares type_version only when it parses to a positive int below
    # current, and C12 embedded skew only when both parse positive, so an
    # open test round with no type_version/version, a garbage/zero pin, or a
    # pin ahead of the current type (v99 vs v12) audited [] clean — planted
    # all five shapes on pristine code [c20-version-pin-blind]. Star rounds
    # are version-bound (equal skill/version pairs), so an unbound or future
    # pin cannot certify which type shape the round tests. TEMPLATE instance
    # fields carry type_version filled at mint and the embedded type
    # `version:` snapshot; production exempt like C14/C16-C19.
    if fm.get("run_kind") == "test" and lc in OPEN:
        def _pos_int(x):
            if isinstance(x, bool):
                return 0
            try:
                n = int(str(x).strip())
            except Exception:
                return 0
            return n if n > 0 else 0
        if not _pos_int(fm.get("type_version")):
            f.append(("C20", f"type_version {fm.get('type_version')!r} is missing/not a positive version pin",
                      "stamp type_version to the minted type version, both copies"))
        elif cur and v > cur:
            f.append(("C20", f"type_version v{v} is ahead of current {t} v{cur} (pin names a type shape that does not exist)",
                      "remint at the current type version, both copies"))
        if not _pos_int(fm.get("version")):
            f.append(("C20", f"embedded version {fm.get('version')!r} is missing/not a positive version snapshot",
                      "remint so the embedded snapshot carries the type version, both copies"))
    # C21 sizing contract coherent (queueR409): TEMPLATE sizes every type
    # into bucket 5|10|20|30|60 (no type above 60) with kill_at_minutes =
    # 2 x bucket, and the kill rule reads those fields — but audit never
    # read either, so an open test round with size_bucket 90, a non-bucket
    # 7, kill_at 999 on bucket 10, or both fields missing audited [] clean
    # on pristine code [c21-sizing-blind]. A round whose kill clock is
    # unbound or incoherent cannot be killed on the rule, so a stuck lane
    # run holds its claim past every bound. Sampled live instances carry
    # coherent 10/20. Production exempt like C14/C16-C20.
    if fm.get("run_kind") == "test" and lc in OPEN:
        def _pos_int21(x):
            if isinstance(x, bool):
                return 0
            try:
                n = int(str(x).strip())
            except Exception:
                return 0
            return n if n > 0 else 0
        _bucket = _pos_int21(fm.get("size_bucket"))
        _kill = _pos_int21(fm.get("kill_at_minutes"))
        if _bucket not in (5, 10, 20, 30, 60):
            f.append(("C21", f"size_bucket {fm.get('size_bucket')!r} is not a sizing bucket 5|10|20|30|60",
                      "restamp size_bucket to the type bucket, both copies"))
        elif _kill != 2 * _bucket:
            f.append(("C21", f"kill_at_minutes {fm.get('kill_at_minutes')!r} != 2 x size_bucket {_bucket} (kill clock unbound)",
                      "restamp kill_at_minutes to twice the bucket, both copies"))
    # C22 estimate fits the bucket (queueR410): the bucket is the estimate
    # rounded up (TEMPLATE sizing), so estimated_minutes must be present,
    # positive and no larger than size_bucket — but audit never read it, so
    # an open test round estimating 45 minutes inside bucket 10 (kill 20),
    # or carrying estimated_minutes 0 / "soon" / nothing, audited [] clean
    # on pristine code [c22-estimate-blind]. An estimate above the bucket
    # means the kill clock understates the work and fires mid-run on a
    # healthy lane; a missing/garbage estimate means the bucket was never
    # derived from anything. Sampled live instances carry 6-10 in bucket
    # 10. Production exempt like C14/C16-C21.
    if fm.get("run_kind") == "test" and lc in OPEN:
        def _pos_int22(x):
            if isinstance(x, bool):
                return 0
            try:
                n = int(str(x).strip())
            except Exception:
                return 0
            return n if n > 0 else 0
        _est = _pos_int22(fm.get("estimated_minutes"))
        _bkt = _pos_int22(fm.get("size_bucket"))
        if not _est:
            f.append(("C22", f"estimated_minutes {fm.get('estimated_minutes')!r} is missing/not a positive estimate",
                      "stamp estimated_minutes from the type estimate, both copies"))
        elif _bkt in (5, 10, 20, 30, 60) and _est > _bkt:
            f.append(("C22", f"estimated_minutes {_est} exceeds size_bucket {_bkt} (kill clock understates the work)",
                      "re-bucket to the estimate rounded up and restamp kill_at_minutes, both copies"))
    # C23 priority is a positive allocation rank (queueR411): the lane picker
    # sorts claimable rounds by priority (CAL rounds buried at priority 30
    # behind rounds 1-16 was the lane-pickup root cause, n-2406), but audit
    # never read the field, so an open test round with priority missing, 0,
    # negative, garbage or bool audited [] clean on pristine code, all five
    # shapes planted [c23-priority-blind]. A missing/garbage rank sorts
    # wherever the picker's fallback puts it, and a zero/negative rank jumps
    # ahead of every honestly ranked round — allocation by typo, not by the
    # graduation order. Sampled live instances carry priority 11-18.
    # Production exempt like C14/C16-C22.
    if fm.get("run_kind") == "test" and lc in OPEN:
        def _pos_int23(x):
            if isinstance(x, bool):
                return 0
            try:
                n = int(str(x).strip())
            except Exception:
                return 0
            return n if n > 0 else 0
        if not _pos_int23(fm.get("priority")):
            f.append(("C23", f"priority {fm.get('priority')!r} is missing/not a positive allocation rank (picker sorts by it)",
                      "stamp priority to the intended rank, both copies"))
    # C24 every deliverable carries a proof check (queueR412): the type
    # contract is deliverables each with a proof `check` command (no check
    # = defect), and the done-check runs those commands — but audit never
    # read `deliverables`, so an open test round with deliverables empty/
    # missing, or a deliverable with no/blank check, audited [] clean on
    # pristine code, all four shapes planted [c24-deliverable-check-blind].
    # A round with nothing checkable can seal on the maker's word alone,
    # which is exactly what the proof-check contract exists to refuse.
    # Sampled live instances carry deliverables with check commands.
    # Production exempt like C14/C16-C23.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _delivs = fm.get("deliverables")
        if not isinstance(_delivs, list) or not _delivs:
            f.append(("C24", "open test round has empty/missing deliverables (nothing proof-checked to seal)",
                      "stamp deliverables with proof check commands, both copies"))
        else:
            for _dv in _delivs:
                _chk = str(_dv.get("check") or "").strip() if isinstance(_dv, dict) else ""
                if not _chk:
                    f.append(("C24", f"deliverable {_dv!r} carries no proof check command",
                              "add a check command to every deliverable, both copies"))
    # C25 role-lane contract present and role-named (queueR413): TEMPLATE
    # default_lane/side_chats carry ROLES (builder|reviewer|condenser|lead),
    # never team lane names; each lead maps roles to its own side chats.
    # Audit never read either field, so an open test round with both missing,
    # side_chats empty, a team lane (Reviews) in place of a role, a default
    # role outside side_chats, or an unknown role audited [] clean on
    # pristine code, all five shapes planted [c25-role-lane-blind]. Such a
    # round is unclaimable by the role picker or claimable by the wrong lane
    # -- allocation by typo, the lane-pickup failure class. Sampled live
    # instances carry reviewer/[reviewer] and builder/[builder, reviewer,
    # condenser]. Production exempt like C14/C16-C24.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _roles = {"builder", "reviewer", "condenser", "lead"}
        _default = str(fm.get("default_lane") or "").strip().lower()
        _allowed_raw = fm.get("side_chats")
        _allowed = [str(x).strip().lower() for x in _allowed_raw] \
            if isinstance(_allowed_raw, list) else []
        if _default not in _roles:
            f.append(("C25", f"default_lane {fm.get('default_lane')!r} is not a role builder|reviewer|condenser|lead",
                      "stamp default_lane to a role, never a team lane name, both copies"))
        if not _allowed or any(x not in _roles for x in _allowed):
            f.append(("C25", f"side_chats {_allowed_raw!r} is empty or names a non-role (roles allowed to claim)",
                      "stamp side_chats to the claiming roles, both copies"))
        elif _default in _roles and _default not in _allowed:
            f.append(("C25", f"default_lane {_default} is not in side_chats {_allowed} (default lane cannot claim its own round)",
                      "add the default role to side_chats or restamp default_lane, both copies"))
    # C26 standards_groups name whole groups (queueR414): TEMPLATE injects
    # whole standard GROUPS (transcript|audio|visual|structure) at claim and
    # the job stops if a group is missing; never per-job standards. Audit
    # never read the field, so an open test round with standards_groups
    # missing, a bare string, a typo'd group (visaul), a per-standard id
    # (V44) in place of a group, or a duplicated group audited [] clean on
    # pristine code, all five shapes planted [c26-standards-groups-blind].
    # A typo/per-standard entry injects nothing, so the round runs without
    # the standards it claims to test against -- a star earned against the
    # wrong bar. Explicit [] is the TEMPLATE default (ops rounds carry no
    # groups) and stays clean. Sampled live PDF instances carry
    # [transcript, visual, structure]. Production exempt like C14/C16-C25.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _groups = {"transcript", "audio", "visual", "structure"}
        _sg_raw = fm.get("standards_groups")
        if not isinstance(_sg_raw, list):
            f.append(("C26", f"standards_groups {_sg_raw!r} is missing/not a list of whole groups",
                      "stamp standards_groups to whole groups transcript|audio|visual|structure (or []), both copies"))
        else:
            _sg = [str(x).strip().lower() for x in _sg_raw]
            if any(x not in _groups for x in _sg):
                f.append(("C26", f"standards_groups {_sg_raw!r} names a non-group (whole groups only, never per-standard)",
                          "restamp standards_groups to whole groups transcript|audio|visual|structure, both copies"))
            elif len(set(_sg)) != len(_sg):
                f.append(("C26", f"standards_groups {_sg_raw!r} duplicates a group",
                          "dedupe standards_groups, both copies"))
    # C27 compartment + info_flow name the layer this round writes in
    # (queueR415): TEMPLATE compartment is the depth the type WRITES at
    # (video|unit|segment|scene|beat|none; checker: target_paths must sit
    # at this depth) and info_flow is one named production stage. Audit
    # never read either, so an open test round with both missing, a typo'd
    # compartment (segmnt), or an invented info_flow stage audited [] clean
    # on pristine code, all three shapes planted
    # [c27-compartment-info-flow-blind]. A round whose layer is unnamed or
    # misspelled cannot be checked for writing at the wrong depth -- the
    # compartment edge is exactly what keeps change local. Sampled live
    # PDF-FRESH-CHECK carries compartment unit / info_flow review.
    # Production exempt like C14/C16-C26.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _compartment = str(fm.get("compartment") or "").strip().lower()
        if _compartment not in ("video", "unit", "segment", "scene", "beat", "none"):
            f.append(("C27", f"compartment {fm.get('compartment')!r} is not a write depth video|unit|segment|scene|beat|none",
                      "stamp compartment to the depth this type writes at, both copies"))
        _flow = str(fm.get("info_flow") or "").strip()
        if _flow not in ("conversation->standards", "transcript", "transcript->PDF",
                         "PDF->assets", "assets->JSON", "JSON->live", "A/B",
                         "review", "ops"):
            f.append(("C27", f"info_flow {fm.get('info_flow')!r} is not a named production stage",
                      "stamp info_flow to one TEMPLATE stage, both copies"))
    # C28 reviewer is the non-maker (queueR416): TEMPLATE reviewer is
    # non-maker, never the maker, and review is by a non-maker sampling
    # claims -- but audit never read reviewer, so an open test round with
    # reviewer missing, "maker", or "self" audited [] clean on pristine
    # code, all three shapes planted [c28-reviewer-blind]. A round whose
    # reviewer names the maker can seal on its own word, exactly what
    # cross-review exists to prevent. Sampled live PDF-FRESH-CHECK
    # carries reviewer non-maker. Production exempt like C14/C16-C27.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if str(fm.get("reviewer") or "").strip().lower() != "non-maker":
            f.append(("C28", f"reviewer {fm.get('reviewer')!r} is not non-maker (review is never the maker)",
                      "stamp reviewer non-maker, both copies"))
    # C29 kind/children shape coherent (queueR417): TEMPLATE kind is
    # atomic|composite (composite = waits on children; own work only) and
    # children lists child type_ids, composite only -- but audit never read
    # either, so an open test round with kind missing, a composite with no
    # children, an atomic carrying children, or an invented kind audited
    # clean of any such check on pristine code, all four shapes planted
    # [c29-kind-children-blind]. A composite with no children can close
    # before any child is checked; an atomic with children waits on work
    # its shape says does not exist -- the frame edge is what graduation
    # closes on. Sampled live PDF-FRESH-CHECK carries kind atomic,
    # children []. Production exempt like C14/C16-C28.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _kind = str(fm.get("kind") or "").strip().lower()
        _children = fm.get("children")
        _child_ok = isinstance(_children, list) and all(
            isinstance(c, str) and c.strip() for c in _children)
        if _kind not in ("atomic", "composite"):
            f.append(("C29", f"kind {fm.get('kind')!r} is not atomic|composite",
                      "stamp kind from the type, both copies"))
        elif not _child_ok:
            f.append(("C29", f"children {_children!r} is not a list of child type_ids",
                      "stamp children as a list of child type_ids, both copies"))
        elif _kind == "composite" and not _children:
            f.append(("C29", "composite round has no children (frame can close before any child is checked)",
                      "name the child type_ids, both copies"))
        elif _kind == "atomic" and _children:
            f.append(("C29", f"atomic round carries children {_children!r} (children are composite only)",
                      "clear children or stamp kind composite, both copies"))
    # C30 owner + film_or_system name who runs it and what it credits
    # (queueR418): TEMPLATE owner is lane (side chats) | main (lead
    # workers) | adhoc and film_or_system is film | system (credit) --
    # but audit never read either, so an open test round with both
    # missing, an invented owner, or an invented film_or_system audited
    # clean of any such check on pristine code, all three shapes
    # planted [c30-owner-credit-blind]. A round whose owner is unnamed
    # is claimable by nobody or everybody -- allocation by typo, the
    # lane-pickup failure class -- and an unnamed credit axis lets a
    # star claim film change for system work or the reverse. Sampled
    # live PDF-FRESH-CHECK + PDF-SEGMENT carry owner lane,
    # film_or_system film. Production exempt like C14/C16-C29.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if str(fm.get("owner") or "").strip().lower() not in ("lane", "main", "adhoc"):
            f.append(("C30", f"owner {fm.get('owner')!r} is not lane|main|adhoc (who may claim this round)",
                      "stamp owner from the type, both copies"))
        if str(fm.get("film_or_system") or "").strip().lower() not in ("film", "system"):
            f.append(("C30", f"film_or_system {fm.get('film_or_system')!r} is not film|system (credit axis)",
                      "stamp film_or_system from the type, both copies"))
    # C31 group + status name the catalog shelf and whether the type
    # is live (queueR419): TEMPLATE group is transcript|pdf|json|
    # asset|ab|review|delivery|ops|system and status is
    # draft-for-review|agreed|retired -- but audit never read either,
    # so an open test round with both missing, an invented group, or
    # status retired audited clean of any such check on pristine code,
    # all three shapes planted [c31-group-status-blind]. A round on a
    # retired type can earn a star for a shape the catalog withdrew,
    # and an unnamed group shelves the round where graduation counting
    # never looks. Sampled live PDF-FRESH-CHECK + PDF-SEGMENT carry
    # group pdf, status draft-for-review; OPS-LANE-WAKEUP group ops.
    # Production exempt like C14/C16-C30.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if str(fm.get("group") or "").strip().lower() not in (
                "transcript", "pdf", "json", "asset", "ab", "review",
                "delivery", "ops", "system"):
            f.append(("C31", f"group {fm.get('group')!r} is not a catalog group (transcript|pdf|json|asset|ab|review|delivery|ops|system)",
                      "stamp group from the type, both copies"))
        if str(fm.get("status") or "").strip().lower() not in (
                "draft-for-review", "agreed"):
            f.append(("C31", f"status {fm.get('status')!r} is not draft-for-review|agreed (a retired type earns no star)",
                      "restamp status from the live type or retire the round, both copies"))
    # C32 hadi_verdict names whose verdict closes the round (queueR420):
    # TEMPLATE hadi_verdict is true for types whose verdict is Hadi's
    # (stamps, A/B pick, final100; review commit needs Hadi-Ref trailer,
    # committer a lead) and false otherwise -- but audit never read it,
    # so an open test round with hadi_verdict missing, a string "true",
    # or a number audited clean of any such check on pristine code, all
    # three shapes planted [c32-hadi-verdict-blind]. A stamp round whose
    # verdict owner is unbound can seal on a lane verdict Hadi never
    # gave -- the 80->Hadi->99 gate bypassed by typo. Sampled live
    # PDF-FRESH-CHECK/PDF-SEGMENT carry hadi_verdict false,
    # PDF-STAMP80-U6-R4 carries true. Production exempt like C14/C16-C31.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if not isinstance(fm.get("hadi_verdict"), bool):
            f.append(("C32", f"hadi_verdict {fm.get('hadi_verdict')!r} is not true|false (whose verdict closes this round)",
                      "stamp hadi_verdict from the type, both copies"))
    # C33 pick edges name when a round may be claimed (queueR421):
    # TEMPLATE ready_when is the input class that makes an instance
    # claimable, pick_when the claim condition, do_not_pick_when the
    # type-specific exclusions -- but audit never read any of them, so
    # an open test round with all three missing, ready_when empty, a
    # list pick_when, or a numeric do_not_pick_when audited clean of
    # any such check on pristine code, all shapes planted
    # [c33-pick-edges-blind]. A round whose pick edges are unnamed is
    # claimable on any input or none -- allocation by guess, the
    # lane-pickup failure class. Sampled live PDF-FRESH-CHECK,
    # PDF-SEGMENT, PDF-STAMP80 and OPS-LANE-WAKEUP all carry the trio
    # as non-empty strings. Production exempt like C14/C16-C32.
    if fm.get("run_kind") == "test" and lc in OPEN:
        for _pk in ("ready_when", "pick_when", "do_not_pick_when"):
            if not isinstance(fm.get(_pk), str) or not fm.get(_pk).strip():
                f.append(("C33", f"{_pk} {fm.get(_pk)!r} is not a non-empty string (when this round may be picked)",
                          f"stamp {_pk} from the type, both copies"))
    # C34 input/output/review edges name what the round consumes,
    # produces and how it is checked (queueR422): TEMPLATE inputs is
    # the input-class list, output what exists when done, and
    # review_method how the non-maker samples claims -- but audit
    # never read any of them, so an open test round with all three
    # missing, empty inputs, a string inputs, an empty output, or a
    # list review_method audited clean of any such check on pristine
    # code, all shapes planted [c34-io-review-blind]. A round whose
    # input, output or review edge is unnamed can seal work nobody
    # can trace to an input or check by a named method. Sampled live
    # PDF-SEGMENT-U9-ravi-R6 and OPS-LANE-WAKEUP-ravi-R4 carry inputs
    # as a list and output/review_method as non-empty strings.
    # Production exempt like C14/C16-C33.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _inputs = fm.get("inputs")
        if not isinstance(_inputs, list) or not _inputs or \
                any(not isinstance(_i, str) or not _i.strip() for _i in _inputs):
            f.append(("C34", f"inputs {_inputs!r} is not a non-empty list of input classes",
                      "stamp inputs from the type, both copies"))
        for _io in ("output", "review_method"):
            if not isinstance(fm.get(_io), str) or not fm.get(_io).strip():
                f.append(("C34", f"{_io} {fm.get(_io)!r} is not a non-empty string (what exists / how it is checked)",
                          f"stamp {_io} from the type, both copies"))
    # C35 shelf/routing edges name where the round sits and what it
    # loads (queueR423): TEMPLATE subgroup is the readiness line or
    # medium inside the group, filter_tags the routing tags and
    # skills_to_load the skills seeded at claim -- but audit never
    # read any of them, so an open test round with all three missing,
    # an empty subgroup, a string filter_tags, or a numeric
    # skills_to_load entry audited clean of any such check on pristine
    # code, all shapes planted [c35-shelf-routing-blind]. A round
    # whose shelf is unnamed is invisible to graduation counting by
    # subgroup, and a malformed skills list seeds nothing or crashes
    # the claim injection. Sampled live PDF-FRESH-CHECK-U11-noema-R8
    # carries subgroup pdf-80-path, filter_tags [pdf, review, fresh,
    # atomic], skills_to_load []; PDF-SEGMENT-U9-ravi-R6 subgroup
    # transcript-ready with list tags. Empty tag/skill lists are
    # honest (TEMPLATE []); missing or malformed is not. Production
    # exempt like C14/C16-C34.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if not isinstance(fm.get("subgroup"), str) or not fm.get("subgroup").strip():
            f.append(("C35", f"subgroup {fm.get('subgroup')!r} is not a non-empty string (readiness line inside the group)",
                      "stamp subgroup from the type, both copies"))
        for _lst in ("filter_tags", "skills_to_load"):
            _v = fm.get(_lst)
            if not isinstance(_v, list) or \
                    any(not isinstance(_i, str) or not _i.strip() for _i in _v):
                f.append(("C35", f"{_lst} {_v!r} is not a list of non-empty strings (empty list is honest)",
                          f"stamp {_lst} from the type, both copies"))
    # C36 git_schema names the commit contract overrides (queueR424):
    # TEMPLATE git_schema is read by commit_check.py in the commit
    # queue, a type lists only keys it overrides ({} = default schema,
    # git_schema_override accepted as alias) -- but audit never read
    # it, so an open test round with git_schema missing, a string, a
    # list, or an invented override key (cliam for claim) audited
    # clean of any such check on pristine code, all shapes planted
    # [c36-git-schema-blind]. A typo'd override key silently falls
    # back to the default schema, so the round seals under a commit
    # contract nobody chose. Sampled live PDF-FRESH-CHECK-U11-noema-R8
    # and PDF-SEGMENT-U9-ravi-R6 carry git_schema: {}. Empty dict is
    # honest; missing or malformed is not. Production exempt like
    # C14/C16-C35.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _gs = fm.get("git_schema", fm.get("git_schema_override"))
        _gs_keys = {"claim", "blocked", "checkpoint", "submit", "review",
                    "killed", "reactivate", "invalidate", "condense",
                    "conditional", "merge_order", "inbox_file"}
        if not isinstance(_gs, dict) or \
                any(k not in _gs_keys for k in _gs):
            f.append(("C36", f"git_schema {_gs!r} is not a dict of TEMPLATE override keys ({{}} = default schema)",
                      "stamp git_schema overrides from the type, both copies"))
    # C37 scope names where the round writes (watchdog0758): TEMPLATE
    # scope is {video, unit, segment, scene, beat} strings (empty =
    # not at that depth) and audit's segment/unit reads assume that
    # dict -- but audit never validated it, so an open test round
    # with scope missing, a string, a list, a numeric unit, or an
    # invented panel key audited with identical findings on pristine
    # code, all shapes planted [c37-scope-blind]. A round whose scope
    # is unbound can claim the wrong unit/segment and seal against a
    # compartment nobody named. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 carries scope video section-zero,
    # unit unit-11, segment/scene/beat empty strings. Empty strings
    # are honest; missing/malformed/invented keys are not.
    # Production exempt like C14/C16-C36.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _sc = fm.get("scope")
        if not isinstance(_sc, dict) or \
                set(_sc) != {"video", "unit", "segment", "scene", "beat"} or \
                any(not isinstance(_v, str) for _v in _sc.values()):
            f.append(("C37", f"scope {_sc!r} is not a dict of video|unit|segment|scene|beat strings (where this round writes)",
                      "stamp scope from the instance compartment, both copies"))
    # C38 instance counters name the round's history (queueR425):
    # TEMPLATE attempts counts tries and held_minutes is queue-measured
    # held time (kill clock excludes it) -- but audit never read either,
    # so an open test round with both missing, string counters, negative
    # counters, floats or bools audited with identical findings on
    # pristine code, all shapes planted [c38-counters-blind]. A negative
    # or forged held_minutes stretches the kill clock; a string attempts
    # breaks the killed-twice escalation count. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8, PDF-SEGMENT-U9-ravi-R6 and
    # OPS-LANE-WAKEUP-ravi-R4 carry attempts 0, held_minutes 0.
    # Production exempt like C14/C16-C37.
    if fm.get("run_kind") == "test" and lc in OPEN:
        for _cnt in ("attempts", "held_minutes"):
            _v = fm.get(_cnt)
            if not isinstance(_v, int) or isinstance(_v, bool) or _v < 0:
                f.append(("C38", f"{_cnt} {_v!r} is not a non-negative integer (round history counter)",
                          "stamp attempts/held_minutes as queue-measured integers, both copies"))
    # C39 target_paths names the JSON pointers this round may change
    # (watchdog0803): TEMPLATE target_paths is the list of JSON pointers
    # the job may change (done-check: JSON diff stays inside it), but
    # audit never read the field, so an open test round with it missing,
    # a string, a dict, or numeric/empty entries audited with identical
    # findings on pristine code, all shapes planted
    # [c39-target-paths-blind]. A malformed pointer list is a write
    # boundary nobody can enforce at seal. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 and PDF-LEGIBILITY-U6-noema-R10 carry
    # target_paths [] (empty is honest: no JSON writes). Production
    # exempt like C14/C16-C38.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _tp = fm.get("target_paths")
        if not isinstance(_tp, list) or \
                any(not isinstance(_v, str) or not _v.strip() for _v in _tp):
            f.append(("C39", f"target_paths {_tp!r} is not a list of JSON-pointer strings (write boundary)",
                      "stamp target_paths as pointer strings, [] if no JSON writes, both copies"))
    # C40 may_create_paths names the create boundary (watchdog0813):
    # TEMPLATE may_create_paths is CREATE types only -- the paths/pointers
    # a round may bring into existence (key_add_remove_outside_may_create
    # at seal) -- but audit only intersected it (C13) and identity-checked
    # it (C17), never validated its shape, so an open test round with it
    # missing, a string, or numeric/empty entries audited with findings
    # identical to a clean [] on pristine code, all shapes planted
    # [c40-may-create-blind]. A string value iterates per-character in
    # C13/C17, so the create boundary is unenforceable and pair overlap
    # compares characters, not paths. Entries may be path strings or
    # {path: ...} dicts (the shape C13/C17 already read); empty list is
    # honest (no creates). Production exempt like C14/C16-C39. Sampled
    # live PDF-FRESH-CHECK-U11-noema-R8 (two instance paths) and
    # PDF-LEGIBILITY-U6-noema-R10 (JSON pointers) carry string lists.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _mc = fm.get("may_create_paths")
        def _mc_ok(_v):
            if isinstance(_v, dict):
                _v = _v.get("path")
            return isinstance(_v, str) and bool(_v.strip())
        if not isinstance(_mc, list) or any(not _mc_ok(_v) for _v in _mc):
            f.append(("C40", f"may_create_paths {_mc!r} is not a list of create-path strings (create boundary)",
                      "stamp may_create_paths as path strings, [] if no creates, both copies"))
    # C41 lineage + deadline name where the round came from and when it
    # is due (queueR426): TEMPLATE parent_instance is the composite
    # parent, redo_of is set on -R/reactivated copies, deadline is the
    # due stamp -- but audit never read any of them, so an open test
    # round with all three missing, a list parent, a numeric or self
    # redo_of, or a garbage/numeric deadline audited with identical
    # findings on pristine code, all shapes planted
    # [c41-lineage-deadline-blind]. A self redo_of loops the attempt
    # trail; a deadline no clock can parse can never fire the
    # claim-deadline star exclusion. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8, PDF-LEGIBILITY-U6-noema-R10 and
    # OPS-LANE-WAKEUP-ravi-R4 carry all three empty (honest: no
    # parent, no redo, no deadline). Production exempt like
    # C14/C16-C40.
    if fm.get("run_kind") == "test" and lc in OPEN:
        for _lin in ("parent_instance", "redo_of"):
            _v = fm.get(_lin)
            if not isinstance(_v, str) or _v.strip() == iid:
                f.append(("C41", f"{_lin} {_v!r} is not an empty or other-instance id string (lineage)",
                          "stamp parent_instance/redo_of as an instance id or empty, both copies"))
        _dl = fm.get("deadline")
        _dl_ok = isinstance(_dl, str) and not _dl.strip()
        if isinstance(_dl, str) and _dl.strip():
            try:
                dt.datetime.fromisoformat(_dl.strip().replace("Z", "+00:00"))
                _dl_ok = True
            except ValueError:
                _dl_ok = False
        if not _dl_ok:
            f.append(("C41", f"deadline {_dl!r} is not empty or an ISO timestamp (due stamp)",
                      "stamp deadline as ISO or empty, both copies"))
    # C42 depends_on_instances names the wait edges (watchdog0822):
    # TEMPLATE depends_on_instances is the list of instance ids this round
    # waits on (claim only when every one is DONE), but audit never
    # validated its shape -- C2/C18 and the upstream walks iterate it
    # directly, so an open test round with it missing audited with
    # findings identical to a clean [] on pristine code (selftest
    # 234/234 at plant time), a string value exploded into
    # per-character C2 findings (21 for one id), and numeric/empty/dict
    # shapes drew only a generic C2, all shapes planted
    # [c42-depends-blind]. A malformed wait list is a dependency edge
    # nobody can enforce at claim: the round can start before its
    # producer finishes. Empty list is honest (no waits). Production
    # exempt like C14/C16-C41. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 carries depends_on_instances: [].
    # Numbered C42: queueR426 landed C41 lineage/deadline (n-2514)
    # during this wake's pace wait -- credited, reapplied on fresh
    # parent, never overwrote.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _dep = fm.get("depends_on_instances")
        if not isinstance(_dep, list) or any(
                not isinstance(_v, str) or not _v.strip() for _v in _dep):
            f.append(("C42", f"depends_on_instances {_dep!r} is not a list of instance-id strings (wait edges)",
                      "stamp depends_on_instances as instance ids, [] if no waits, both copies"))
    # C43 claim/run stamps name who holds the round and its clocks
    # (watchdog0828): TEMPLATE claimed_by/maker_run identify the holder
    # and maker (reviewer must differ from maker_run), claimed_at starts
    # the kill clock, held_since starts held time, done_at/own_minutes
    # close it -- but audit never read any of them, so an open test
    # round with all six missing, a numeric claimed_by, a list
    # maker_run, garbage claimed_at/done_at, a numeric held_since, or
    # string/negative own_minutes audited with findings identical to
    # clean stamps on pristine code (selftest 251/251), all shapes
    # planted [c43-claim-stamps-blind]. A stamp no clock can parse can
    # never fire kill_at; a maker_run that is not a run id can never be
    # checked against the reviewer. Shape only, not emptiness: BLOCKED
    # rounds legitimately carry claimed_by/claimed_at/held_since and
    # HELD rounds a prior maker_run. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 (BLOCKED, claimed_by Reviews-0348,
    # ISO claimed_at/held_since, empty maker_run/done_at/own_minutes)
    # and PDF-LEGIBILITY-U6-noema-R10 (HELD, maker_run TestB-0104, ISO
    # held_since, rest empty). Production exempt like C14/C16-C42.
    if fm.get("run_kind") == "test" and lc in OPEN:
        for _who in ("claimed_by", "maker_run"):
            if not isinstance(fm.get(_who), str):
                f.append(("C43", f"{_who} {fm.get(_who)!r} is not a holder/run id string (claim identity)",
                          "stamp claimed_by/maker_run as id strings, empty if none, both copies"))
        for _clk in ("claimed_at", "held_since", "done_at"):
            _v = fm.get(_clk)
            _ok = isinstance(_v, str) and not _v.strip()
            if isinstance(_v, str) and _v.strip():
                try:
                    dt.datetime.fromisoformat(_v.strip().replace("Z", "+00:00"))
                    _ok = True
                except ValueError:
                    _ok = False
            if not _ok:
                f.append(("C43", f"{_clk} {_v!r} is not empty or an ISO timestamp (round clock)",
                          "stamp claimed_at/held_since/done_at as ISO or empty, both copies"))
        _om = fm.get("own_minutes")
        if not (isinstance(_om, str) and not _om.strip()) and not (
                isinstance(_om, (int, float)) and not isinstance(_om, bool) and _om >= 0):
            f.append(("C43", f"own_minutes {_om!r} is not empty or a non-negative number (round clock)",
                      "stamp own_minutes as measured minutes or empty, both copies"))
    # C44 held/blocker identity names what the round waits on
    # (watchdog0838): TEMPLATE held_on is the exact missing input when
    # HELD/BLOCKED and git_schema blocked requires held_on +
    # blocker_owner -- but C5 reads held_on only for HELD/ESCALATED
    # and audit never read blocker_owner, so an open test round
    # BLOCKED with empty or list held_on, or a numeric blocker_owner,
    # audited with findings identical to a named blocker on pristine
    # code (selftest 262/262), all shapes planted
    # [c44-blocked-held-blind]. A BLOCKED round naming nothing waits
    # on nobody: no owner can unblock it and held time accrues
    # against an unnamed input. Shape: held_on is a string, non-empty
    # when HELD/ESCALATED/BLOCKED (empty honest otherwise);
    # blocker_owner, when present, is an id string (absent is the
    # live shape -- sampled PDF-FRESH-CHECK-U11-noema-R8 BLOCKED
    # carries a held_on string and no blocker_owner field).
    # Production exempt like C14/C16-C43.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _ho = fm.get("held_on")
        if not isinstance(_ho, str) or (
                lc in ("HELD", "ESCALATED", "BLOCKED") and not _ho.strip()):
            f.append(("C44", f"held_on {_ho!r} is not an exact-input string for lifecycle {lc} (wait identity)",
                      "stamp held_on naming the exact missing input, both copies"))
        if "blocker_owner" in fm and not isinstance(fm.get("blocker_owner"), str):
            f.append(("C44", f"blocker_owner {fm.get('blocker_owner')!r} is not an owner id string (wait identity)",
                      "stamp blocker_owner as the unblocking owner id, both copies"))
    # C45 minting side names who must not record pass 2 (queueR427):
    # minting_side() reads minted_by (stamped by jobs.py mint) else
    # writer, and may_record refuses a pass 2+ from that side -- but
    # when both are missing or garbage minting_side is "" and both
    # pass-2 side checks in may_record are skipped, so the minting
    # side can criticise its own mint twice alone; audit never read
    # either field, so an open test round with minted_by/writer
    # missing, garbage, numeric, or a list writer audited with no
    # such finding on pristine code (selftest 271/271), all shapes
    # planted [c45-minting-side-blind]. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 carries minted_by noema;
    # PDF-LEGIBILITY-U6-noema-R10 carries writer Noema (the fallback
    # shape). Either field naming ravi|noema is honest. Production
    # exempt like C14/C16-C44. Parallel C42 depends_on
    # (watchdog0822), C43 claim stamps (watchdog0828) and C44
    # held/blocker (watchdog0838) landed during this wake's pace
    # waits -- credited, not duplicated; this unit is C45 on the
    # fresh parent, never overwrote.
    if fm.get("run_kind") == "test" and lc in OPEN and not minting_side(fm):
        f.append(("C45", f"minted_by {fm.get('minted_by')!r} / writer {fm.get('writer')!r} name no minting side (pass 2 non-minting check cannot bind)",
                  "stamp minted_by ravi|noema at mint, both copies"))
    # C46 source/target identity names the locked inputs and the seal
    # boundary (watchdog0843): TEMPLATE source is [{path, sha}] locked
    # inputs (a sha change invalidates dependents) and target_files is
    # every file the commit must touch -- but audit only iterated them
    # (C1/C3/C13/C16/C17), never validated shape, so an open test round
    # with source as a bare string, a dict entry with no sha, a bare
    # path entry with no @sha, a numeric entry, target_files as a bare
    # string, or a numeric target entry audited with findings identical
    # to the pinned shape on pristine code (selftest 278/278), all shapes
    # planted [c45-source-target-shape-blind]. An unpinned source can
    # drift without ever firing C1s or invalidation, so the round tests
    # an input nobody locked; a string target_files iterates
    # per-character in C13/C16/C17, so the seal boundary is
    # unenforceable. Entries: source dict {path, sha} or "path @<sha>"
    # string, sha 40-64 hex; target path strings or {path: ...} dicts
    # (the shapes C13/C16/C17 already read). Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 (string @sha64 sources) and
    # PDF-LEGIBILITY-U6-noema-R10 (dict path+sha40 sources) both pass.
    # Production exempt like C14/C16-C45.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _srcs = fm.get("source")
        def _src_ok(_v):
            _p, _pin = _src(_v)
            return bool(_p.strip()) and bool(re.fullmatch(r"[0-9a-f]{40,64}", _pin or ""))
        if not isinstance(_srcs, list) or any(not _src_ok(_v) for _v in _srcs):
            f.append(("C46", f"source {_srcs!r} is not a list of path+sha locked inputs (input identity)",
                      "pin every source as {path, sha} or 'path @<sha>', both copies"))
        _tfs = fm.get("target_files")
        def _tf_ok(_v):
            if isinstance(_v, dict):
                _v = _v.get("path")
            return isinstance(_v, str) and bool(_v.strip())
        if not isinstance(_tfs, list) or any(not _tf_ok(_v) for _v in _tfs):
            f.append(("C46", f"target_files {_tfs!r} is not a list of target path strings (seal boundary)",
                      "stamp target_files as path strings, both copies"))
    # C47 title/instance_fill name the round and its fill contract
    # (watchdog0848): every catalog type carries a title and an
    # instance_fill list naming each <placeholder> the mint must fill
    # (check_types W-FILL) -- but audit never read either field, so an
    # open test round with both missing, an empty/list title, a string
    # instance_fill, or a numeric fill entry audited with findings
    # identical to the named shape on pristine code (selftest 290/290),
    # all shapes planted [c47-title-fill-blind]. A round with no title
    # is unnamed in every picker/dashboard listing, and a malformed
    # instance_fill means placeholders in deliverable checks were never
    # bound to minted values -- the seal check runs against literal
    # <placeholder> text. Empty instance_fill list is honest (a type
    # with no placeholders); missing/malformed is not. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8, PDF-LEGIBILITY-U6-noema-R10 and
    # OPS-LANE-WAKEUP-ravi-R4 carry title strings and instance_fill
    # string lists. Production exempt like C14/C16-C46.
    if fm.get("run_kind") == "test" and lc in OPEN:
        if not isinstance(fm.get("title"), str) or not fm.get("title").strip():
            f.append(("C47", f"title {fm.get('title')!r} is not a non-empty string (round name)",
                      "stamp title from the type, both copies"))
        _fill = fm.get("instance_fill")
        if not isinstance(_fill, list) or \
                any(not isinstance(_v, str) or not _v.strip() for _v in _fill):
            f.append(("C47", f"instance_fill {_fill!r} is not a list of placeholder-fill strings (fill contract)",
                      "stamp instance_fill from the type, [] if no placeholders, both copies"))
    # C48 critique trail shape names the passes the gate counts
    # (queueR428): passes() silently drops non-dict entries and a
    # string critique, and a garbage pass number crashed
    # critique_needed with ValueError -- audit never read critique,
    # so an open test round with critique as a string, a string
    # entry, a garbage/bool pass, an empty by/note, an invented
    # verdict or a garbage side audited with no such finding on
    # pristine code (selftest 299/299; first prepared as C46 at 278/278, renumbered C48 after parallel C46 source/target n-2520 + C47 title/fill n-2521 landed, credited not duplicated), all shapes planted
    # [c48-critique-shape-blind]. A trail the gate cannot read is
    # not two passes; it is no evidence wearing pass numbers.
    # Empty list honest (no pass recorded yet). Production exempt
    # like C14/C16-C47.
    if fm.get("run_kind") == "test" and lc in OPEN and "critique" in fm:
        _cr = fm.get("critique")
        _bad = []
        if not isinstance(_cr, list):
            _bad.append(f"critique {_cr!r} is not a list of pass entries")
        else:
            for _e in _cr:
                if not isinstance(_e, dict):
                    _bad.append(f"critique entry {_e!r} is not a pass dict"); continue
                _pn = _e.get("pass")
                if isinstance(_pn, bool) or not isinstance(_pn, int) or _pn < 1:
                    _bad.append(f"critique pass {_pn!r} is not a positive pass number")
                for _k in ("by", "note"):
                    if not isinstance(_e.get(_k), str) or not _e[_k].strip():
                        _bad.append(f"critique {_k} {_e.get(_k)!r} is not a non-empty string")
                if "verdict" in _e and str(_e.get("verdict")).lower() not in ("clean", "fixed", "flagged"):
                    _bad.append(f"critique verdict {_e.get('verdict')!r} is not clean|fixed|flagged")
                if "side" in _e and _e.get("side") not in ("ravi", "noema"):
                    _bad.append(f"critique side {_e.get('side')!r} is not ravi|noema")
        for _b in _bad:
            f.append(("C48", _b + " (critique trail)", "record passes via mint_critique record, both copies"))
    # C49 role/lead_inbox name who may claim and where evidence lands
    # (watchdog0853): instances carry role (builder|reviewer|condenser|
    # lead, the picker role filter) and lead_inbox (inbox_<side>, where
    # the submit note lands) -- but audit never read either, so an open
    # test round with role as a team lane name (Reviews), a numeric
    # role, lead_inbox naming the other side, a garbage inbox, or a
    # list lead_inbox audited with findings identical to the routed
    # shape on pristine code (selftest 310/310), all shapes planted
    # [c49-role-inbox-blind]. A team-name role is the picker
    # role-mismatch defect class (builder lane handed reviewer rounds,
    # claim refused at the gate); a wrong-side lead_inbox splits the
    # pair evidence across inboxes. Absent is the legacy shape
    # (sampled PDF-FRESH-CHECK-U11-noema-R8 carries lead_inbox
    # inbox_noema and no role; PDF-LEGIBILITY-U6-noema-R10 role
    # reviewer + inbox_noema; OPS-LANE-WAKEUP-ravi-R4 role builder +
    # inbox_ravi) -- present-but-malformed is not. Production exempt
    # like C14/C16-C48. queueR428 landed C48 critique trail (n-2523)
    # during this wake -- credited, renumbered C49 on fresh parent.
    if fm.get("run_kind") == "test" and lc in OPEN:
        # ASSET-ADOPT/ASSET-REGISTER: `role` is a declared instance_fill
        # naming the REGISTRY ENTRY's asset role (storyboard-pdf,
        # approved-unit-pdf), bound in the deliverable check --arg role;
        # claim routing is the type's role/default_lane builder. Every
        # DONE star round of both types carries an asset role, so C49
        # flagging it is a false positive (A-1513/A-1515/A-1525), not a
        # routing defect. lead_inbox still binds below.
        if "role" in fm and t not in ("ASSET-ADOPT", "ASSET-REGISTER") and fm.get("role") not in (
                "builder", "reviewer", "condenser", "lead"):
            f.append(("C49", f"role {fm.get('role')!r} is not a role builder|reviewer|condenser|lead (claim routing)",
                      "stamp role to a role, never a team lane name, both copies"))
        if "lead_inbox" in fm:
            _want_inbox = f"inbox_{side}" if side in ("ravi", "noema") else None
            if fm.get("lead_inbox") not in ("inbox_ravi", "inbox_noema") or (
                    _want_inbox and fm.get("lead_inbox") != _want_inbox):
                f.append(("C49", f"lead_inbox {fm.get('lead_inbox')!r} does not name this side's inbox (evidence routing)",
                          "stamp lead_inbox inbox_<side>, both copies"))
    # C50 history names the lifecycle trail (watchdog0903): instances
    # carry history (timestamped lifecycle transitions; the commit
    # checker reads it for restore proof) -- but audit never read it,
    # so an open test round with history as a string, a dict, a numeric
    # entry or an empty entry audited with findings identical to the
    # list-of-strings shape on pristine code (selftest 318/318), all
    # shapes planted [c50-history-blind]. A malformed trail breaks
    # kill-scan/restore reasoning that trusts history entries. Absent
    # is the legacy shape (sampled PDF-FRESH-CHECK-U11-noema-R8 carries
    # a 4-entry string history) -- present-but-malformed is not.
    # Production exempt like C14/C16-C49.
    if fm.get("run_kind") == "test" and lc in OPEN and "history" in fm:
        _hist = fm.get("history")
        if not isinstance(_hist, list) or any(
                not isinstance(_h, str) or not _h.strip() for _h in _hist):
            f.append(("C50", f"history {_hist!r} is not a list of lifecycle-trail strings (trail identity)",
                      "stamp history as timestamped transition strings, both copies"))
    # C51 skill pin names the skill-injected proof (queueR429):
    # graduation requires a star round where both sides were
    # lane-claimed with equal non-empty skill_sha pinned (D19), and
    # instances carry skill_path + skill_sha naming that injected
    # skill -- but audit never read either, so an open test round
    # with path-only, sha-only, a garbage/list skill_sha, or a
    # numeric/empty skill_path audited with findings identical to
    # the pinned pair on pristine code (selftest 326/326), all
    # shapes planted [c51-skill-pin-blind]. A half or malformed pin
    # can never prove both sides ran the same skill, so the
    # skill-injected star is claimable on an unbound skill. Absent
    # pair is the legacy shape (sampled PDF-LEGIBILITY-U6-noema-R10
    # carries neither; PDF-FRESH-CHECK-U11-noema-R8 and
    # PDF-SEGMENT-U9-ravi-R6 carry path + 64-hex sha) -- present
    # must be a whole pair: non-empty path string + 40-64 hex sha.
    # Production exempt like C14/C16-C50. Parallel C49
    # role/inbox (watchdog0853, n-2524) and C50 history
    # (watchdog0903) landed during this wake's pace waits --
    # credited, not duplicated; this unit is C51 on the fresh
    # parent.
    # TLDR-2145c: C51 read shape only, never value, and absent pair
    # was clean -- so PDF-SEG-CONTEXT-U9S5-ravi-REG12 (no pin at all)
    # audited clean while Noema pass2 flagged it, and the correctly
    # pinned PDF-PANEL-IMAGE-U9S5P12-ravi-REG10 + u4p2 CAL3 batch
    # (skill_sha 47434c0c = sha256 of the INJECTED BODY, contested
    # lines parked out, lane_wake.skill_for / jobs.convention_skill)
    # was flagged against the file-bytes sha256 90398693. One rule,
    # in the gate: an open test round whose type has a convention
    # skill must pin that path + the injected-body sha; the audit
    # finding names the expected sha so pass 2 compares the same
    # number the picker injects, never the file bytes.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _sp, _ss = fm.get("skill_path"), fm.get("skill_sha")
        _conv = os.path.join(PLANS, "job_types", "_skills",
                             "%s.skill.md" % fm.get("type_id"))
        _want = None
        if os.path.exists(_conv):
            _txt = open(_conv, encoding="utf-8").read()
            if _txt.strip():
                _body = "\n".join(ln for ln in _txt.splitlines()
                                  if "[contested" not in ln.lower()).strip() + "\n"
                _want = hashlib.sha256(_body.encode()).hexdigest()
        if "skill_path" in fm or "skill_sha" in fm:
            if not isinstance(_sp, str) or not _sp.strip() or \
                    not isinstance(_ss, str) or \
                    not re.fullmatch(r"[0-9a-f]{40,64}", _ss.strip()):
                f.append(("C51", f"skill_path {_sp!r} / skill_sha {_ss!r} is not a whole skill pin pair (skill-injected proof)",
                          "pin skill_path + skill_sha together at mint, both copies"))
            elif _want and _sp.strip() == \
                    "plans/job_types/_skills/%s.skill.md" % fm.get("type_id") and \
                    _ss.strip() != _want:
                f.append(("C51", f"skill_sha {_ss.strip()[:12]} != injected-body sha256 {_want[:12]} of {_sp.strip()} (contested lines parked out; file-bytes hash is not the pin)",
                          "repin both copies to the injected-body sha, then pass 3"))
        elif _want:
            f.append(("C51", f"no skill pin; type {fm.get('type_id')} has convention skill plans/job_types/_skills/{fm.get('type_id')}.skill.md injected-body sha256 {_want[:12]}",
                      "repin both copies to the injected-body sha, then pass 3"))
    # C52 authorship names who wrote and who reviewed the type
    # (queueR430): instances carry written_by/reviewed_by from the
    # type file -- but audit never read either, so an open test
    # round with a numeric written_by, a list reviewed_by, an
    # empty written_by, or reviewed_by naming the writer audited
    # with findings identical to the honest shape on pristine code
    # (selftest 335/335), all shapes planted [c52-authorship-blind].
    # A self-reviewed type wears cross-review it never had, the
    # owner-first review rule bypassed by a stamp. Absent pair is
    # the legacy shape (sampled PDF-FRESH-CHECK-U11-noema-R8
    # carries written_by Ravi, reviewed_by empty) -- present must
    # be readable and not self-review. Production exempt like
    # C14/C16-C51.
    if fm.get("run_kind") == "test" and lc in OPEN and \
            ("written_by" in fm or "reviewed_by" in fm):
        _wb, _rb = fm.get("written_by"), fm.get("reviewed_by")
        _wok = isinstance(_wb, str) and bool(_wb.strip())
        _rok = _rb is None or (isinstance(_rb, str) and
                               _rb.strip().lower() != str(_wb).strip().lower())
        if not _wok or not _rok:
            f.append(("C52", f"written_by {_wb!r} / reviewed_by {_rb!r} is not readable non-self authorship (cross-review)",
                      "stamp written_by author and a different reviewed_by, both copies"))
    # C53 input/style identity (watchdog0958): C3/C11 read
    # input_sha as the round's input identity and C51 binds the
    # skill pin pair's shape -- but audit never validated
    # input_sha itself, that skill_path names THIS type's skill,
    # or a present style_sha, so an open test round with
    # input_sha missing/"not-a-sha"/numeric, skill_path naming
    # WRONG.skill.md beside a well-shaped sha, or style_sha
    # "zz" audited with findings identical to the honest shape
    # on pristine code (selftest 344/344), all shapes planted
    # [c53-input-identity-blind]. Pair/dedup compares then
    # compare garbage and the skill-injected star can pin
    # another type's skill. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 carries input_sha 40-hex,
    # skill_path plans/job_types/_skills/PDF-FRESH-CHECK.skill.md,
    # style_sha 64-hex; PDF-LEGIBILITY-U6-noema-R10 carries
    # input_sha and no skill/style pin, so absent pins stay
    # honest, present-but-foreign/malformed do not. Production
    # exempt like C14/C16-C52.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _is, _sty = fm.get("input_sha"), fm.get("style_sha")
        _sp2 = fm.get("skill_path")
        _tid = str(fm.get("type_id") or "")
        if not isinstance(_is, str) or not re.fullmatch(
                r"[0-9a-f]{40}|[0-9a-f]{64}", _is.strip()):
            f.append(("C53", f"input_sha {_is!r} is not a 40/64-hex input identity (pair/dedup compare)",
                      "pin input_sha at mint, both copies"))
        if "style_sha" in fm and (not isinstance(_sty, str) or
                not re.fullmatch(r"[0-9a-f]{64}", _sty.strip())):
            f.append(("C53", f"style_sha {_sty!r} is not a 64-hex style pin (style identity)",
                      "pin style_sha 64-hex or drop it, both copies"))
        if isinstance(_sp2, str) and _sp2.strip() and _tid and \
                not _sp2.strip().endswith(f"/{_tid}.skill.md"):
            f.append(("C53", f"skill_path {_sp2!r} does not name this type's {_tid}.skill.md (skill identity)",
                      "pin this type's skill_path, both copies"))
    # C54 embedded resolve-pin pair identity (watchdog1003):
    # C1e enforces an embedded *_sha against its file only when
    # the path is present AND the pin is already 64-hex, so an
    # open test round with pdf present but sha missing/"zz"/
    # numeric, transcript_sha present with no transcript, or
    # pdf_file beside a garbage pdf_sha256 audited with findings
    # identical to the whole-pair shape on pristine code
    # (selftest 352/352), all shapes planted
    # [c54-embedded-pin-blind]. The blind/done checks resolve
    # exactly these pins at run time, so a half/garbage pair is
    # an input identity nobody locked. Sampled live
    # PDF-FRESH-CHECK-U11-noema-R8 carries all six C1e pairs
    # whole (pdf/sha, transcript, video_json, panel_list,
    # panel_map, assemble_record, each 64-hex);
    # PDF-LEGIBILITY-U6-noema-R10 carries pdf_file +
    # pdf_sha256 64-hex. Absent pair is honest (types without
    # that resolve edge); present must be whole. Production
    # exempt like C14/C16-C53.
    if fm.get("run_kind") == "test" and lc in OPEN:
        # A-1017: standards_file/standards_sha + composition_ref/
        # composition_ref_sha were missing here, so the REG12 pair's
        # 40-hex git oids (standards_sha 02ed877b..., composition_ref_sha
        # 263ee387...) audited clean; both are sha256 pins on
        # PDF-PANEL-IMAGE (counted-bind / record-sha-full, jobs.s256_keys),
        # resolved per type by PIN_FORMS_OF like every pair below.
        for _pk, _sk, _form in PIN_PAIRS:   # A-1269 shared table (pin_pairs.py)
            if _pk == "pdf_file" and \
                    str(fm.get("pdf_file") or "").strip() in [str(x).strip() for x in fm.get("target_files") or []] and \
                    _sk not in fm:
                continue   # STAMPFIX-1400: APPLY's pdf_file is its OUTPUT (in target_files), not an input; before_file is the input.
                           # REG6V15 (2026-12-17 16:20): same for every producer type -- PDF-ASSEMBLE pdf_file is the PDF it seals
                           # (in target_files), its sha cannot exist at mint; an input pdf_file (not in target_files) still needs the pin.
            if _pk in fm or _sk in fm:
                _pp, _pin = fm.get(_pk), fm.get(_sk)
                _form = PIN_FORMS_OF(fm.get("type_id"), _pk, _sk) if _form == "type" else _form   # GATE4-1415 r-1908: the form the type check compares
                _hexn = 40 if _form == "git" else 64
                if not isinstance(_pp, str) or not _pp.strip() or \
                        not isinstance(_pin, str) or \
                        not re.fullmatch(r"[0-9a-f]{%d}" % _hexn, _pin.strip()):
                    f.append(("C54", f"{_pk} {_pp!r} / {_sk} {_pin!r} is not a whole embedded resolve-pin pair (input identity)",
                              f"pin {_pk} + {_sk} {_hexn}-hex together ({'git hash-object' if _form == 'git' else 'sha256'}, as the type check compares), both copies"))
    # C55 graduated mark names the star-ledger graduation
    # (queueR431): TEMPLATE graduated_version is set ONLY when
    # the ledger calls the type graduated, to the last star
    # round version, with graduated_at the round-end ISO stamp
    # -- but audit never read either, so an open test round
    # with a half pair, a string/zero/future graduated_version,
    # or a garbage graduated_at audited with findings identical
    # to the honest shape on pristine code (selftest 361/361),
    # all shapes planted [c55-graduated-mark-blind]. A forged
    # or half graduation mark lets a regression round claim a
    # graduated type the ledger never graduated. Absent pair
    # is the ungraduated shape (sampled live
    # PDF-SEGMENT-U11-noema-REG3 carries graduated_version 16,
    # graduated_at 2026-12-16T07:08:08+00:00) -- present must
    # be a whole readable pair. Production exempt like
    # C14/C16-C54.
    if fm.get("run_kind") == "test" and lc in OPEN and \
            ("graduated_version" in fm or "graduated_at" in fm):
        _gv, _ga = fm.get("graduated_version"), fm.get("graduated_at")
        _ver = fm.get("version")
        _gok = isinstance(_gv, int) and not isinstance(_gv, bool) \
            and _gv >= 1 and (not isinstance(_ver, int)
                              or isinstance(_ver, bool) or _gv <= _ver)
        try:
            _aok = isinstance(_ga, str) and bool(_ga.strip()) and \
                dt.datetime.fromisoformat(_ga.strip().replace("Z", "+00:00")) is not None
        except Exception:
            _aok = False
        if not _gok or not _aok:
            f.append(("C55", f"graduated_version {_gv!r} / graduated_at {_ga!r} is not a whole graduated mark (star ledger)",
                      "stamp graduated_version last star version + graduated_at ISO, or drop both, both copies"))
    # C57 round-clock order names a clock that can fire
    # (watchdog1053): C43 checks stamp shape only, so an open
    # test round with done_at before claimed_at, held_since
    # before claimed_at, or claimed_at in year 2999 audited
    # with findings identical to honest stamps on pristine
    # code (selftest 371/371), all shapes planted on the live
    # PDF-LEGIBILITY-U9-noema-R14 front matter
    # [c57-clock-order-blind]. Kill_at counts from claimed_at
    # and own_minutes from claim to done: an inverted pair
    # yields negative own time and a future claim stamp never
    # fires the kill clock, so the round can run forever
    # unmeasured. Naive stamps read as UTC (shape is C43);
    # future means >24h ahead, past clock skew. Production
    # exempt like C14/C16-C55.
    if fm.get("run_kind") == "test" and lc in OPEN:
        _stamps = {}
        for _clk in ("claimed_at", "held_since", "done_at"):
            _v = fm.get(_clk)
            if isinstance(_v, str) and _v.strip():
                try:
                    _t = dt.datetime.fromisoformat(_v.strip().replace("Z", "+00:00"))
                except ValueError:
                    continue
                _stamps[_clk] = _t if _t.tzinfo else _t.replace(tzinfo=dt.timezone.utc)
        _now = dt.datetime.now(dt.timezone.utc)
        for _clk, _t in _stamps.items():
            if _t > _now + dt.timedelta(hours=24):
                f.append(("C57", f"{_clk} {fm.get(_clk)!r} is stamped in the future (round clock)",
                          "restamp claimed_at/held_since/done_at at queue time, both copies"))
        for _a, _b in (("claimed_at", "held_since"), ("claimed_at", "done_at"),
                       ("held_since", "done_at")):
            if _a in _stamps and _b in _stamps and _stamps[_b] < _stamps[_a]:
                f.append(("C57", f"{_b} {fm.get(_b)!r} precedes {_a} {fm.get(_a)!r} (round clock)",
                          "restamp the round clocks in claim->held->done order, both copies"))
    # C10 objective present
    if fm.get("run_kind") == "test" and len(str(fm.get("objective") or "")) < 40:
        f.append(("C10", "objective missing/too thin to differ from other rounds", "write a distinct objective"))
    # C12 objective declares a different round than the instance id (A-247 class):
    # a remint that keeps the old objective text (REG5 objective on a REG7 copy,
    # round 9 on R10) teaches the maker the wrong round and passed audit clean.
    # Only the opening declaration counts; later mentions of prior rounds are history.
    _suf = re.search(r"-((?:REG|CAL|R)\d+)(?:-R)?$", iid)
    _decl = re.search(r"\bround\s+(REG\d+|CAL\d+|R\d+|\d+)\b", str(fm.get("objective") or "")[:80], re.I)
    if _suf and _decl:
        _want = _suf.group(1).upper()
        _got = _decl.group(1).upper()
        if _got.isdigit():
            _got = re.match(r"[A-Z]+", _want).group(0) + _got
        if _got != _want:
            f.append(("C12", f"objective declares round {_got} but instance is {_want} (stale remint objective)",
                      "rewrite objective head to the true round, both copies"))
    # C59 (ENGFIX-1507b): every sibling this audit touched whose front matter would not
    # parse is named as a finding; the audit of this round continues past it.
    for _sid in sorted(cache):
        _sfm = cache[_sid]
        if _sid != iid and isinstance(_sfm, dict) and _sfm.get("_fm_error"):
            f.append(("C59", f"sibling {_sid} front matter unparseable ({_sfm['_fm_error']}): "
                             "pair/dep/producer checks on it are blind",
                      "fix that instance's front matter, then re-audit"))
    # C60 named lane must be a LIVE lane on the instance's side (sprint
    # 2026-12-18 0144): OPS-LANE-WAKEUP-ravi-R10 minted lane Teamwork (copied
    # from the noema pair) -- Ravi has no Teamwork lane cron, the picker binds
    # named-lane rounds to that lane, and its check2 binds claimed_by to it,
    # so no Ravi lane could ever pick or pass it (Context 0142 picked none).
    # Audit read no lane field, so it passed critique clean. A bound named
    # lane (lane + lane-folder report/response/tldr file, lane_wake's rule)
    # outside the side's live lanes is a mint flaw: cancel + remint routed
    # to a live lane, never hand-edit.
    if lc in OPEN and side in ("ravi", "noema"):
        _nl = str(fm.get("lane") or "")
        _bound = next((k for k in ("report_file", "response_file", "tldr_file")
                       if _nl and f"/{_nl}/" in str(fm.get(k) or "")), None)
        _live = _live_lanes(side) if _bound else None
        if _bound and _live is not None and _nl not in _live:
            f.append(("C60", f"named lane {_nl} is not a live {side} lane (live: {sorted(_live)}); "
                             f"{_bound} binds this round to a lane that never wakes",
                      "cancel + remint routed to a live lane of this side"))
    # C64 claim window can fire (pipeline-next0730, r-2225 ask 2): OPEN
    # excludes CLAIMED/RUNNING, so no audit rule ever read the absolute
    # kill_at -- planted CLAIMED rounds with kill_at before claimed_at,
    # 10h after it (bucket 10, kill_at_minutes 20), missing, or garbage
    # audited with findings identical to the honest window. Claim-expiry
    # kills (LEGIBILITY U6-noema-R46 n-2890/91, PANEL REG1) are the cost
    # when the window is wrong the other way: an inverted kill_at kills
    # on first scan, an overlong one never fires and the round sits
    # claimed unmeasured. A claimed/running test round must carry a
    # parseable claimed_at + kill_at with 0 < kill_at-claimed_at ==
    # kill_at_minutes when stamped (1min tolerance), else <=120min
    # (2x the 60min max bucket). Production exempt like C14-C60.
    if fm.get("run_kind") == "test" and lc in ("CLAIMED", "RUNNING"):
        def _ts64(_k):
            _v = fm.get(_k)
            if not isinstance(_v, str) or not _v.strip():
                return None
            try:
                _t = dt.datetime.fromisoformat(_v.strip().replace("Z", "+00:00"))
            except ValueError:
                return None
            return _t if _t.tzinfo else _t.replace(tzinfo=dt.timezone.utc)
        _ca64, _ka64 = _ts64("claimed_at"), _ts64("kill_at")
        if _ca64 is None or _ka64 is None:
            f.append(("C64", f"claimed round without parseable claimed_at/kill_at "
                             f"({fm.get('claimed_at')!r} / {fm.get('kill_at')!r}); kill clock cannot fire",
                      "restamp claimed_at + kill_at = claimed_at + kill_at_minutes at claim"))
        else:
            _win64 = (_ka64 - _ca64).total_seconds() / 60.0
            _km64 = fm.get("kill_at_minutes")
            _km64 = _km64 if isinstance(_km64, int) and not isinstance(_km64, bool) and _km64 > 0 else None
            if _win64 <= 0 or (_km64 is not None and abs(_win64 - _km64) > 1) or (_km64 is None and _win64 > 120):
                f.append(("C64", f"kill_at window {_win64:g}min from claimed_at "
                                 f"(kill_at_minutes {_km64!r}); inverted or overlong claim window",
                          "restamp kill_at = claimed_at + kill_at_minutes (2x size_bucket)"))
    # C65 redo mint is its own instance (pipeline-next0745, n-2901 shape):
    # PDF-FRESH-CHECK-U6-noema-R49-R landed CLAIMABLE with
    # target_files/may_create_paths/every deliverable path+check naming
    # the REJECTED original (executing would overwrite the rejected
    # seal), skill_path/skill_sha dropped vs the pair pin, maker_run +
    # side_review inherited from the rejected seal, and critique
    # pass1/pass2 copied verbatim -- audit read none of redo_of vs the
    # copy's own identity, so the flawed redo passed as executable.
    # An open test redo must target/check its OWN files (redo_of as a
    # path segment, not the -R own id), carry the original's skill pin
    # pair unchanged, start with maker_run/side_review/review cleared,
    # and earn fresh critique passes (no entry copied from the
    # original by pass+by+at). Production exempt like C51/C64.
    _redo65 = fm.get("redo_of")
    if fm.get("run_kind") == "test" and lc in OPEN and isinstance(_redo65, str) and _redo65.strip() and _redo65.strip() != iid:
        _redo65 = _redo65.strip()
        _rx65 = re.compile(re.escape(_redo65) + r"(?=[/.\s'\"]|$)")
        _bad65 = []
        for _k65 in ("target_files", "may_create_paths"):
            for _v65 in fm.get(_k65) or []:
                _p65 = str(_v65.get("path", "") if isinstance(_v65, dict) else _v65)
                if _rx65.search(_p65):
                    _bad65.append(f"{_k65} {_p65}")
        for _d65 in fm.get("deliverables") or []:
            if isinstance(_d65, dict):
                for _k65 in ("path", "check"):
                    _p65 = str(_d65.get(_k65) or "")
                    if _rx65.search(_p65):
                        _bad65.append(f"deliverable {_k65} {_p65[:90]}")
        if _bad65:
            f.append(("C65", f"redo of {_redo65} targets/checks the rejected original, not own {iid} files: {_bad65[:3]}",
                      "delete+remint redo clean with own -R target_files/deliverable paths+checks, never hand-repair"))
        _ofm65 = _fm_of(_redo65, cache)
        if isinstance(_ofm65, dict) and "_fm_error" not in _ofm65:
            _os65, _op65 = _ofm65.get("skill_sha"), _ofm65.get("skill_path")
            if isinstance(_os65, str) and _os65.strip() and (fm.get("skill_sha") != _os65 or fm.get("skill_path") != _op65):
                f.append(("C65", f"redo skill pin {fm.get('skill_path')!r}/{str(fm.get('skill_sha') or '')[:12]} dropped or divergent vs original {_op65!r}/{_os65[:12]} (injected-body pin)",
                          "remint redo carrying the original skill_path+skill_sha pair unchanged"))
            def _crit65(_x):
                return {(c.get("pass"), c.get("by"), str(c.get("at"))) for c in _x.get("critique") or []
                        if isinstance(c, dict) and c.get("at")}
            _copied65 = sorted(_crit65(fm) & _crit65(_ofm65), key=str)
            if _copied65:
                f.append(("C65", f"redo critique copied verbatim from {_redo65}: {_copied65[:3]} (inherited passes are not this copy's critique)",
                          "remint redo with fresh critique pass1+pass2 recorded on the redo itself"))
        _inh65 = [k for k in ("maker_run", "side_review", "review") if fm.get(k)]
        if _inh65:
            f.append(("C65", f"open redo carries inherited {_inh65} from the rejected original before executing",
                      "remint redo with maker_run/side_review/review cleared; they are earned by this copy's run"))
    # C66 pair contract identity (pipeline-next0790): C3 compares pair
    # source paths/pins/input_sha, but audit never compared the pair's
    # objective, scope, type_version or priority -- two copies could
    # carry different work (objective condition learned from a failed
    # attempt present on one copy only, RAISE10 U8 R18->R19 shape;
    # WAKEUP R11 non-identical pair) and pass as one star round, so
    # the pair proves nothing about the same job. An open test round
    # whose pair exists must match it on objective + scope (side token
    # normalised) + type_version + priority when both carry them.
    # Lane rounds exempt (per-side report scope, like C3); production
    # exempt like C51/C64/C65; dead pair exempt like C3.
    _pid66 = pair_id(iid)
    if fm.get("run_kind") == "test" and lc in OPEN and _pid66 and t not in ("OPS-LANE-WAKEUP", "OPS-LANE-RESPOND"):
        _pfm66 = _fm_of(_pid66, cache)
        if isinstance(_pfm66, dict) and "_fm_error" not in _pfm66 and _pfm66.get("lifecycle") not in ("INVALIDATED", "KILLED", "REJECTED", "CANCELLED"):
            _div66 = []
            # Side-name-only objective wording is identity, not contract:
            # "(ravi): ... registry-test-ravi.json" vs "(noema): ...
            # registry-test-noema.json", "ravi side" vs "noema side"
            # flagged every mint-mix pair C66 (A-1513/A-1525/A-1526).
            def _norm_obj66(_x):
                _x = re.sub(r"registry-test-(ravi|noema)\.json", "registry-test-SIDE.json", _x)
                _x = re.sub(r"inbox_(ravi|noema)\b", "inbox_SIDE", _x)
                _x = re.sub(r"-(ravi|noema)-", "-SIDE-", _x)
                _x = re.sub(r"\((ravi|noema)\)", "(SIDE)", _x)
                return re.sub(r"\b(ravi|noema) side\b", "SIDE side", _x)
            _oa = _norm_obj66(str(fm.get("objective") or "").strip())
            _ob = _norm_obj66(str(_pfm66.get("objective") or "").strip())
            if _oa and _ob and _oa != _ob:
                _div66.append("objective")
            def _norm66(_x):
                return re.sub(r"-(ravi|noema)-", "-SIDE-", json.dumps(_x, sort_keys=True, default=str))
            if fm.get("scope") and _pfm66.get("scope") and _norm66(fm.get("scope")) != _norm66(_pfm66.get("scope")):
                _div66.append("scope")
            for _k66 in ("type_version", "priority"):
                if fm.get(_k66) is not None and _pfm66.get(_k66) is not None and fm.get(_k66) != _pfm66.get(_k66):
                    _div66.append(_k66)
            if _div66:
                f.append(("C66", f"paired copy {_pid66} diverges on {_div66} (same round, different contract)",
                          "remint/repin pair on one objective/scope/version/priority, both copies"))
    # C67 lane session-log target (pipeline-next0930, n-2925 shape):
    # OPS-LANE-WAKEUP R13 pair first landed PENDING with neither copy
    # carrying a session-log path in target_files/may_create_paths,
    # while the type body step 3 requires <stamp>.session.log committed
    # beside the report (D16 worker_session binding) -- an honest seal
    # would land a file outside target_files or omit the bound log, yet
    # audit passed it (C62 covers deliverable paths only, the log is a
    # body-required output, not a deliverable). An open test lane round
    # (WAKEUP/RESPOND, the types whose bodies require the log) must
    # carry a .session.log in BOTH target_files (seal touches it) and
    # may_create_paths (creation permitted). Production exempt like
    # C51/C64-C66; closed rounds exempt (log already landed or dead).
    if fm.get("run_kind") == "test" and lc in OPEN and t in ("OPS-LANE-WAKEUP", "OPS-LANE-RESPOND"):
        def _logs67(_k):
            return [str(_v.get("path", "") if isinstance(_v, dict) else _v).strip()
                    for _v in fm.get(_k) or []
                    if str(_v.get("path", "") if isinstance(_v, dict) else _v).strip().endswith(".session.log")]
        _miss67 = [_k for _k in ("target_files", "may_create_paths") if not _logs67(_k)]
        if _miss67:
            f.append(("C67", f"lane round body requires a .session.log beside the report (D16) but {_miss67} carry none",
                      "delete both copies; remint with side-disjoint .session.log in target_files + may_create_paths, never hand-repair"))
    # C68 pair skill-pin identity (pipeline-next0995): D19 graduation
    # needs a star round with EQUAL non-empty skill_sha both sides,
    # C51 binds each copy to the current convention skill file and
    # C66 compares pair objective/scope/version/priority -- but C66
    # and C3 exempt lane rounds, and C51 cannot see divergence when
    # the skill file is absent from a sparse tree or changed between
    # the two mints, so a pair pinning two different skills (or one
    # test + one production copy) audited clean and the star would
    # prove two different jobs. An open test round whose pair exists
    # must match it on skill_path + skill_sha + run_kind when both
    # carry them; lane rounds included (their star needs it most).
    # Production exempt like C51/C64-C67; dead pair exempt like C3.
    _pid68 = pair_id(iid)
    if fm.get("run_kind") == "test" and lc in OPEN and _pid68:
        _pfm68 = _fm_of(_pid68, cache)
        if isinstance(_pfm68, dict) and "_fm_error" not in _pfm68 and _pfm68.get("lifecycle") not in ("INVALIDATED", "KILLED", "REJECTED", "CANCELLED"):
            _div68 = [_k68 for _k68 in ("skill_path", "skill_sha", "run_kind")
                      if fm.get(_k68) and _pfm68.get(_k68) and fm.get(_k68) != _pfm68.get(_k68)]
            if _div68:
                f.append(("C68", f"paired copy {_pid68} diverges on {_div68} (D19 equal skill pin / one run_kind)",
                          "delete both copies; remint pair on one skill_path+skill_sha+run_kind, never hand-repair"))
    # C69 sha-bearing field bind (r-2445 yes, n-3090 scope = any
    # sha-bearing field, n-3091 plant): a clone-fill mint can leave a
    # stale descriptive sha in input_space/hadi_exception while every
    # real pin was repinned (R53 shape: input_space named the pre-raise
    # sha, pdf_sha256 the raised one) and audit passed it -- only a
    # human pass2 caught it. Any field bearing a sha that purports to
    # name this round's PDF/input must agree with the pdf_sha256 /
    # record binding: (a) any pdf_sha/pdf_sha256-named field anywhere
    # in front matter must prefix-match the binding; (b) any hex sha
    # token (>=8, digit+letter) in a descriptive field (input_space,
    # hadi_exception, objective, title, scope) must prefix-match the
    # binding or another real pin carried by this instance (input_sha,
    # skill_sha, source pins, any *_sha value) -- a token matching no
    # pin in the instance is a stale clone-fill leftover. Open rounds
    # only; no binding = other checks own the missing pin.
    _bind69 = str(fm.get("pdf_sha256") or fm.get("pdf_sha") or "").strip().lower()
    if lc in OPEN and re.fullmatch(r"[0-9a-f]{40,64}", _bind69):
        _pins69 = {_bind69}
        def _walk69(_x, _key=""):
            if isinstance(_x, dict):
                for _k, _v in _x.items():
                    yield from _walk69(_v, str(_k))
            elif isinstance(_x, list):
                for _v in _x:
                    yield from _walk69(_v, _key)
            elif isinstance(_x, str):
                yield _key, _x
        for _k69, _v69 in _walk69(fm):
            _vv = _v69.strip().lower()
            if re.fullmatch(r"[0-9a-f]{40,64}", _vv) and ("sha" in _k69 or _k69 in ("source", "sha")):
                _pins69.add(_vv)
            if _k69 in ("pdf_sha", "pdf_sha256") and re.fullmatch(r"[0-9a-f]{8,64}", _vv) \
                    and not _bind69.startswith(_vv) and not _vv.startswith(_bind69[:len(_vv)]):
                f.append(("C69", f"{_k69} {_vv[:12]} disagrees with pdf binding {_bind69[:12]}",
                          "delete both copies; remint with every pdf sha field on the one binding, never hand-repair"))
        for _k69 in ("input_space", "hadi_exception", "objective", "title", "scope"):
            _txt69 = json.dumps(fm.get(_k69) or "", default=str).lower()
            for _m69 in re.finditer(r"\b[0-9a-f]{8,64}\b", _txt69):
                _tok = _m69.group(0)
                # a sha named only as the prior round this one is distinct
                # from (R53 objective: "distinct from R52 ... sha a12ae3e8")
                # is a contrast, not a claim about this round's binding
                if re.search(r"distinct from|previous|prior|pre-raise|earlier|superseded|not the",
                             _txt69[max(0, _m69.start() - 80):_m69.start()]):
                    continue
                if not (any(c.isdigit() for c in _tok) and any(c in "abcdef" for c in _tok)):
                    continue
                if not any(_pin.startswith(_tok) for _pin in _pins69):
                    f.append(("C69", f"{_k69} names sha {_tok[:12]} matching no pin in this instance (pdf binding {_bind69[:12]}; stale clone-fill descriptive sha)",
                              "delete both copies; remint with descriptive sha fields on the pdf_sha256/record binding, never hand-repair"))
    # C70 deliverable-check shell-parse (sprint0519, n-3094/n-3095 REG11):
    # see shell_parse_error above. Live rounds (open through in-review),
    # test and production alike (the two pool-PROD copies carry the same
    # broken check 2; ravi REG11 is IN_REVIEW sealed past it).
    if lc in OPEN | {"CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW"}:
        for _d70 in fm.get("deliverables") or []:
            if not isinstance(_d70, dict):
                continue
            _chk70 = str(_d70.get("check") or "")
            if not _chk70.strip():
                continue   # C24 owns missing/empty deliverable checks
            _err70 = shell_parse_error(_chk70)
            if _err70:
                f.append(("C70", f"deliverable {_d70.get('kind')} check does not shell-parse ({_err70})",
                          "delete both copies; fix the type check quoting, bump version, remint -- never hand-repair the instance check"))
    # C71 input_space identity bind (n-3099/n-3104 REG21, r-2453 Ravi
    # owns plant): clone-fill left input_space "unit-13 S5 ... first S5
    # context regression" on an S2 round (scope/objective/check all S2)
    # and audit passed it -- C69 binds descriptive sha tokens, nothing
    # bound descriptive unit/segment tokens to scope. If input_space
    # names any unit-NN / S<n> token, the scope unit/segment must be
    # among them (contrast mentions like "distinct from S5" stay clean
    # when the scope segment is also named). Open rounds only. Planted
    # with the exact REG21 string; live sweep flags exactly that pair.
    if lc in OPEN:
        _is71 = str(fm.get("input_space") or "")
        _sc71 = fm.get("scope") if isinstance(fm.get("scope"), dict) else {}
        _un71 = re.fullmatch(r"unit-(\d{1,2})", str(_sc71.get("unit") or ""))
        _sg71 = re.fullmatch(r"S(\d{1,2})", str(_sc71.get("segment") or ""))
        _units71 = {u.lstrip("0") for u in re.findall(r"unit-(\d{1,2})\b", _is71)}
        _segs71 = {s.lstrip("0") for s in re.findall(r"\bS(\d{1,2})\b", _is71)}
        _bad71 = []
        if _un71 and _units71 and _un71.group(1).lstrip("0") not in _units71:
            _bad71.append(f"unit tokens {sorted(_units71)} vs scope {_sc71.get('unit')}")
        if _sg71 and _segs71 and _sg71.group(1).lstrip("0") not in _segs71:
            _bad71.append(f"segment tokens S{sorted(_segs71)} vs scope {_sc71.get('segment')}")
        if _bad71:
            f.append(("C71", f"input_space identity contradicts scope ({'; '.join(_bad71)}): {_is71[:110]!r} (stale clone-fill descriptive identity)",
                      "delete both copies; remint with input_space naming the scope unit/segment, never hand-repair"))
    # C73 panel identity bind (A-1520/A-1522/A-1524 R54/R55): C71 binds
    # unit/segment only; stale clone-fill left input_space/same_input_reason
    # naming P2 and target plate/mask P2-* on P5/P6 rounds and audit passed
    # identity. Bind descriptive panel tokens + plate/mask basenames to
    # panel_id. Pin drift is already C1s (40-hex = git blob, not sha256).
    if lc in OPEN and re.fullmatch(r"P\d{1,2}", str(fm.get("panel_id") or "")):
        _pid73 = str(fm["panel_id"]); _bad73 = []
        for _k73 in ("input_space", "same_input_reason"):
            _toks73 = {"P" + n.lstrip("0") for n in re.findall(r"\bP(\d{1,2})\b", str(fm.get(_k73) or ""))}
            if _toks73 and _pid73 not in _toks73:
                _bad73.append(f"{_k73} panels {sorted(_toks73)} vs panel_id {_pid73}")
        for _tf73 in fm.get("target_files") or []:
            _m73 = re.search(r"/(P\d{1,2})-(plate|mask)\.", str(_tf73))
            if _m73 and _m73.group(1) != _pid73:
                _bad73.append(f"target {_m73.group(1)}-{_m73.group(2)} vs panel_id {_pid73}")
        if _bad73:
            f.append(("C73", f"panel identity contradicts panel_id ({'; '.join(_bad73)}) (stale clone-fill)",
                      "delete both copies; remint with input_space/same_input/plate/mask naming panel_id, never hand-repair"))
    # C74 fill identity (mint-mix batch 2026-12-19, A-1493/A-1513/A-1515/
    # A-1525/A-1526): clone fills kept the template unit's unit_num,
    # pdfscore.py <n>, input_space upstream/sha, objective plan_row
    # version and evidence citing an older asset sha; pass-1 critique
    # waved them clean. Delegate to mint_input_gate.fill_identity_errors
    # (MINTGATE h) so mint refusal and audit can never drift. Open only.
    if lc in OPEN:
        try:
            if HERE not in sys.path:
                sys.path.insert(0, HERE)
            import mint_input_gate as _mig74
            def _reader74(_p):
                _rid = os.path.basename(str(_p))[:-3]
                if _rid in cache:
                    return cache[_rid], ""
                _rfp = os.path.join(INST, _rid + ".md")
                if os.path.isfile(_rfp):
                    return load(_rfp)[0], ""
                return None, ""
            for _e74 in _mig74.fill_identity_errors(t, dict(fm, instance_id=iid), ROOT, _reader74):
                f.append(("C74", _e74,
                          "delete both copies; remint with identity fills naming this instance/unit/input, never hand-repair"))
        except Exception as _ex74:
            f.append(("C74", f"fill-identity gate unavailable: {_ex74!r}",
                      "fix mint_input_gate import; identity unchecked is not clean"))
    # C75 counted-overlay bind (A-1527/A-1528/A-1531/A-1535/A-1541,
    # R56/R57): briefs naming thirteen-arrow (rig_arrow_count) rigs minted
    # counted_overlays=[] -- the generator counts 10-16, workers rightly
    # BLOCKED 3 of 4 copies, and the counted-empty target_files still
    # listed overlay-spec/record (phantom submit, seal exit34). Ready_when
    # (type v15): a brief/prompt naming the counted element mints exactly
    # one counted entry (multi-rig overlay draws the standard per rig) with
    # prompt_strike substrings; counted-empty mints list no overlay
    # spec/record targets. Open rounds only; closed copies are evidence.
    if lc in OPEN and t == "PDF-PANEL-IMAGE":
        _counted75 = fm.get("counted_overlays")
        _texts75 = []
        for _k75 in ("brief_file", "prompt_file"):
            _p75 = str(fm.get(_k75) or "")
            for _cand75 in (_p75, os.path.join(ROOT, _p75), os.path.join(PLANS, _p75)):
                if _p75 and os.path.isfile(_cand75):
                    try:
                        _texts75.append(open(_cand75, encoding="utf-8", errors="replace").read())
                    except OSError:
                        pass
                    break
        _blob75 = "\n".join(_texts75)
        _named75 = bool(re.search(r"\b(?:thirteen|13)[-\s]arrows?\b|rig_arrow_count",
                                  _blob75, re.I))
        if _named75 and not _counted75:
            f.append(("C75", "brief/prompt names thirteen-arrow (rig_arrow_count) rigs but counted_overlays is empty: generator cannot place the exact per-rig count",
                      "delete both copies; remint with counted_overlays=[{element: arrow, count_key: rig_arrow_count}] + prompt_strike substrings (multi-rig overlay draws the standard per rig), never hand-repair"))
        if not _counted75:
            _phantom75 = sorted({os.path.basename(str(x)) for x in
                                 list(fm.get("target_files") or []) + list(fm.get("may_create_paths") or [])
                                 if os.path.basename(str(x)) in ("overlay-spec.json", "overlay-record.json")})
            if _phantom75:
                f.append(("C75", f"counted_overlays empty but target_files/may_create_paths list {_phantom75}: phantom submit, nothing produces them",
                          "delete both copies; remint counted-empty without overlay-spec/record targets, or counted with the entry that produces them, never hand-repair"))
        if _counted75:
            _bad75 = []
            if str(fm.get("ref_kind") or "") != "draft_brief":
                _bad75.append(f"ref_kind {fm.get('ref_kind')!r} (counted draw is draft_brief only)")
            if not isinstance(_counted75, list) or len(_counted75) != 1:
                _bad75.append("counted_overlays is not exactly one entry")
            elif isinstance(_counted75[0], dict) and _counted75[0].get("count_key") != fm.get("count_key"):
                _bad75.append(f"entry count_key {_counted75[0].get('count_key')!r} != count_key fill {fm.get('count_key')!r}")
            _strike75 = fm.get("prompt_strike") or []
            if not _strike75:
                _bad75.append("prompt_strike empty (counted clause would be generated, then drawn again)")
            elif _blob75 and any(str(s) not in _blob75 for s in _strike75):
                _bad75.append("prompt_strike clause is not an exact substring of brief/prompt")
            if _bad75:
                f.append(("C75", "counted_overlays mint is not drawable: " + "; ".join(_bad75),
                          "delete both copies; remint one counted entry, count_key bound, prompt_strike exact substrings, never hand-repair"))
    # C72 standards_ids = whole pinned groups (A-1316 REG30, see
    # standards_doc): a minted standards_ids that is a proper subset of
    # the pinned file's standards_groups (or carries invented/duplicate
    # ids) binds every downstream check to a stale bar the injection
    # does not match. Open rounds, test and production alike (the
    # production minter derives ids from the file; a subset there is
    # the same defect). 'none' is clean only when no groups inject.
    # Lifecycle guard (Noema n-3134): the delete+remint hint fires only
    # pre-pickup -- OPEN = PLANNED/PENDING/CLAIMABLE/HELD/ESCALATED/
    # BLOCKED (HELD included: critique passes are recorded while HELD,
    # so exempting it would let a subset mint collect clean passes and
    # unhold past the gate). CLAIMED/RUNNING/SUBMITTED/SEALED/IN_REVIEW/
    # DONE and later never get the hint: a submitted pair stands as
    # regression evidence, reminting it would destroy that evidence.
    if lc in OPEN:
        _sid72 = fm.get("standards_ids")
        if _sid72 is None and isinstance(fm.get("resolve"), dict):
            _sid72 = fm["resolve"].get("standards_ids")
        _grp72 = [str(g).strip().lower() for g in
                  (fm.get("standards_groups") or fm.get("requires_standards") or [])
                  if str(g).strip().lower() in ("transcript", "audio", "visual", "structure")]
        if _sid72 is not None and _grp72:
            _ids72 = [x for x in re.split(r"[,\s]+", str(_sid72)) if x]
            if _ids72 == ["none"]:
                _ids72 = []
            _doc72 = standards_doc(fm)
            if _doc72 is not None:
                _want72 = [i for g in _grp72 for i in _doc72.get(g, [])]
                _miss72 = [i for i in _want72 if i not in _ids72]
                _extra72 = sorted({i for i in _ids72 if i not in _want72})
                _dup72 = sorted({i for i in _ids72 if _ids72.count(i) > 1})
                if _miss72 or _extra72 or _dup72:
                    f.append(("C72", f"standards_ids is not the whole pinned {'+'.join(_grp72)} groups "
                                     f"(missing {_miss72 or '[]'} extra {_extra72 or '[]'} dup {_dup72 or '[]'}; "
                                     f"minted {len(_ids72)} of {len(_want72)} ids)",
                              "delete both copies; remint standards_ids from the pinned standards file's whole groups, never hand-repair"))
    # C76 Hadi feedback scope (C458/A-1054, Hadi 2026-12-18 20:17/20:34:
    # "Don't generalize if something for a specific part of a video").
    # The brief this mint hands a worker -- objective/title/source paths/
    # brief+prompt files -- may cite a Hadi feedback note only when the
    # note's scope tag covers this instance's unit: scope: general always,
    # unit:U<n>/part:<id> only its own unit/part, untagged/unknown/
    # ambiguous-basename never. feedback_scope.py owns the rule; this
    # wires it into the mint path that actually runs (audit gates
    # critique_ok, so a cross-unit citation cannot collect clean passes
    # and go CLAIMABLE). Open rounds only; closed rounds stand.
    if lc in OPEN:
        _txt76 = [str(fm.get(k) or "") for k in
                  ("objective", "title", "hadi_exception",
                   "feedback_file", "hadi_feedback")]
        _txt76 += [_src(x)[0] for x in fm.get("source") or []]
        for _k76 in ("brief_file", "prompt_file"):
            _bp76 = str(fm.get(_k76) or "")
            if _bp76:
                for _cand76 in (_bp76, os.path.join(ROOT, _bp76),
                                os.path.join(PLANS, _bp76)):
                    if os.path.isfile(_cand76):
                        try:
                            _txt76.append(open(_cand76, encoding="utf-8",
                                               errors="replace").read())
                        except OSError:
                            pass
                        break
        _blob76 = "\n".join(_txt76)
        if "HADI" in _blob76:
            _sc76 = fm.get("scope") if isinstance(fm.get("scope"), dict) else {}
            _unit76 = None
            for _u76 in (_sc76.get("unit"), fm.get("unit")):
                _m76 = re.search(r"(?:unit-?|U)(\d{1,2})\b", str(_u76 or ""))
                if _m76:
                    _unit76 = int(_m76.group(1)); break
            if _unit76 is None:
                _m76 = re.search(r"-U(\d{1,2})(?:[A-Z]\d*)?[-_]", iid)
                _unit76 = int(_m76.group(1)) if _m76 else None
            _part76 = None
            if _unit76 and fm.get("panel_id"):
                _part76 = f"U{_unit76}-{fm['panel_id']}"
            try:
                if HERE not in sys.path:
                    sys.path.insert(0, HERE)
                import feedback_scope as _fs76
                _rows76 = _fs76.brief_violations(_blob76, _unit76, _part76,
                                                 plans=PLANS)
            except Exception as _e76:  # fail closed: gate unavailable
                _rows76 = [("feedback_scope", False,
                            f"scope gate unavailable: {_e76}")]
            for _name76, _ok76, _why76 in _rows76:
                if not _ok76:
                    f.append(("C76",
                              f"brief cites Hadi feedback {_name76} out of "
                              f"scope for U{_unit76}: {_why76} (C458: only "
                              "scope: general carries across units)",
                              "cite only general or same-unit/part notes; "
                              "tag the note or drop the citation, both copies"))
    out = []
    for x in f:
        if x not in out:
            out.append(x)
    return out


def open_rounds(types=None):
    types = types or PDF_TYPES
    out = []
    for p in sorted(glob.glob(os.path.join(INST, "*.md"))):
        try:
            fm = load(p)[0]
        except Exception:
            continue
        # explicit production is exempt; a missing/typo'd run_kind must enter
        # the sweep so C15 flags it instead of escaping critique (queueR402);
        # likewise an unknown lifecycle enters so C19 flags it (queueR407),
        # while known non-open states (CLAIMED..DONE, dead) stay out
        if fm.get("type_id") in types and fm.get("run_kind") != "production" and \
                (fm.get("lifecycle") in OPEN or str(fm.get("lifecycle") or "").strip() not in KNOWN_LIFECYCLES):
            out.append((os.path.basename(p)[:-3], fm))
    return out


# ---------------------------------------------------------------- selftest
def selftest():
    import tempfile, yaml
    ok = 0; bad = 0
    def chk(name, cond):
        nonlocal ok, bad
        if cond: ok += 1
        else: bad += 1; print("FAIL", name)
    global SELF_PASS_WINDOW_S, FONTS_OF, PIN_FORMS_OF
    _win0, _fo0 = SELF_PASS_WINDOW_S, FONTS_OF
    SELF_PASS_WINDOW_S = 0   # older plants record passes back to back; GATE4 plants below set 60 explicitly
    d = tempfile.mkdtemp()
    p = os.path.join(d, "X-ravi-R1.md")
    open(p, "w").write("---\ntype_id: PDF-SEGMENT\nrun_kind: test\nwriter: Ravi\nlifecycle: CLAIMABLE\ncritique: []\n---\nbody\n")
    fm = load(p)[0]
    chk("0 passes not ok", not critique_ok(fm))
    chk("needs pass 1", critique_needed(fm) == 1)
    try:
        record("X", 2, "Context-0130", "skip", path=p, by_side="noema"); chk("pass 2 before pass 1 refused", False)
    except SystemExit:
        chk("pass 2 before pass 1 refused", True)
    record("X", 1, "Ravi", "pass1 clean", path=p, by_side="ravi")
    fm = load(p)[0]
    chk("1 pass not ok", not critique_ok(fm))
    chk("needs pass 2", critique_needed(fm) == 2)
    try:
        record("X", 2, "Ravi", "self pass2", path=p); chk("minter pass2 refused", False)
    except SystemExit:
        chk("minter pass2 refused", True)
    chk("single-lead minting-side distinct lane pass2 allowed", may_record(fm, 2, "Execute-0130", "ravi")[0])
    chk("single-lead unknown-side distinct pass2 allowed", may_record(fm, 2, "Context-0130", "")[0])
    for _by, _sd, _nm in (("Ravi", "noema", "same critic as pass1 refused"),):
        try:
            record("X", 2, _by, "x", path=p, by_side=_sd); chk(_nm, False)
        except SystemExit:
            chk(_nm, True)
    record("X", 2, "Context-0130", "pass2 clean", path=p, by_side="noema")
    fm = load(p)[0]
    chk("2 passes ok", critique_ok(fm))
    chk("body kept", open(p).read().endswith("---\nbody\n"))
    record("X", 3, "Reviews-1", "flagged", verdict="flagged", path=p, by_side="noema")
    chk("side stamped on entry", load(p)[0]["critique"][1].get("side") == "noema")
    chk("minted_by beats writer", minting_side({"minted_by": "noema", "writer": "Ravi"}) == "noema")
    chk("flagged latest not ok", not critique_ok(load(p)[0]))
    prod = {"run_kind": "production"}
    chk("production owes critique like test", critique_needed(prod) == 1)
    chk("production 1 pass owes pass 2", critique_needed(dict(prod, critique=[
        {"pass": 1, "by": "ravi-mint", "verdict": "clean", "note": "p1"}])) == 2)
    chk("production 2 passes owes none", critique_needed(dict(prod, critique=[
        {"pass": 1, "by": "ravi-mint", "verdict": "clean", "note": "p1"},
        {"pass": 2, "by": "Context-1900", "verdict": "clean", "note": "p2"}])) == 0)
    chk("production critique_ok grandfather kept", critique_ok(prod))
    chk("production pass 1 recordable", may_record(prod, 1, "ravi-mint", by_side="ravi")[0])
    # Cancelled-pair race plants (TestB 2026-12-19 20:27): a round cancelled
    # after the picker snapshot owes nothing and refuses recording; live
    # critique states unchanged.
    for _dead in ("CANCELLED", "INVALIDATED", "KILLED", "REJECTED", "DONE", "CLAIMED"):
        _dfm = {"run_kind": "test", "lifecycle": _dead, "critique": []}
        chk(f"{_dead} owes no critique", critique_needed(_dfm) == 0)
        chk(f"{_dead} critique record refused", not may_record(_dfm, 1, "ravi-critic", by_side="ravi")[0])
    for _live in CRITIQUE_LIFECYCLES:
        chk(f"{_live} still owes pass 1",
            critique_needed({"run_kind": "test", "lifecycle": _live, "critique": []}) == 1)
    # A-987 plants (REG11-R shape): redo inheriting the original's pass1/pass2
    # stamped before the redo existed never opens the gate; fresh passes
    # recorded on the redo itself do; owed restarts at pass 1 and pass 1 is
    # recordable (not "late"), pass 2 before it refused.
    _redo987 = {"run_kind": "test", "minted_by": "ravi", "redo_of": "X-noema-REG11",
                "history": ["2026-12-18T19:26:26+00:00 PLANNED->PENDING redo of X-noema-REG11"],
                "critique": [
                    {"pass": 1, "by": "sprint-mint-1346", "at": "2026-12-18T19:07:38+00:00",
                     "verdict": "clean", "note": "inherited p1", "side": "ravi"},
                    {"pass": 2, "by": "noema-pipeline-next1010", "at": "2026-12-18T19:12:40+00:00",
                     "verdict": "clean", "note": "inherited p2", "side": "noema"}]}
    chk("A-987 inherited redo critique not ok", not critique_ok(_redo987))
    chk("A-987 inherited redo owes pass 1", critique_needed(_redo987) == 1)
    chk("A-987 redo pass 1 recordable", may_record(_redo987, 1, "ravi-mint", by_side="ravi")[0])
    chk("A-987 redo pass 2 before fresh pass 1 refused",
        not may_record(_redo987, 2, "noema-pipe", by_side="noema")[0])
    _fresh987 = dict(_redo987, critique=_redo987["critique"] + [
        {"pass": 1, "by": "ravi-mint", "at": "2026-12-18T19:30:00+00:00",
         "verdict": "clean", "note": "fresh p1", "side": "ravi"},
        {"pass": 2, "by": "noema-pipe", "at": "2026-12-18T19:35:00+00:00",
         "verdict": "clean", "note": "fresh p2", "side": "noema"}])
    chk("A-987 fresh redo critique ok", critique_ok(_fresh987) and critique_needed(_fresh987) == 0)
    chk("A-987 redo with unprovable creation drops stamps",
        not critique_ok(dict(_redo987, history=[], attempt_history=[])))
    # Reviews-1748 plant (REG13 shape): redo_of stamped at mint, history
    # "minted" not "redo of"; inherited stamps before mint drop, fresh
    # pass1/pass2 after mint count, gate opens, nothing owed.
    _mint987 = {"run_kind": "test", "minted_by": "ravi", "redo_of": "X-ravi-REG12",
                "history": ["2026-12-18T22:00:25+00:00 PLANNED->PENDING minted"],
                "critique": [
                    {"pass": 1, "by": "old-mint", "at": "2026-12-18T21:32:23+00:00",
                     "verdict": "clean", "note": "inherited", "side": "ravi"},
                    {"pass": 1, "by": "sprint-mint", "at": "2026-12-18T22:01:00+00:00",
                     "verdict": "clean", "note": "fresh p1", "side": "ravi"},
                    {"pass": 2, "by": "noema-antistall", "at": "2026-12-18T22:39:00+00:00",
                     "verdict": "clean", "note": "fresh p2", "side": "noema"}]}
    chk("Reviews-1748 mint-stamped redo_of fresh critique ok",
        critique_ok(_mint987) and critique_needed(_mint987) == 0)
    chk("Reviews-1748 mint-stamped redo_of inherited-only owes pass 1",
        critique_needed(dict(_mint987, critique=_mint987["critique"][:1])) == 1)
    # Reviews-2038 plant: reactivate attempt_history after fresh passes must
    # not move creation past them (REG13-R BLOCKED->CLAIMABLE 01:28Z shape).
    _react987 = dict(_mint987, attempt_history=[
        {"id": "X-noema-REG13-R", "by": "Forward-2012",
         "at": "2026-12-18T23:30:00+00:00", "verdict": "killed/reactivated",
         "cause": "generation_failed transient; fresh generation by different worker"}])
    chk("Reviews-2038 reactivate attempt_history keeps fresh critique ok",
        critique_ok(_react987) and critique_needed(_react987) == 0)
    chk("Reviews-2038 reactivate inherited-only still owes pass 1",
        critique_needed(dict(_react987, critique=_mint987["critique"][:1])) == 1)
    # audit plants
    tv = {"PDF-ASSEMBLE": 13, "PDF-RAISE10": 9}
    a = audit("A-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test", "caption_font": "DejaVuSans",
                             "type_version": 13, "objective": "x" * 50}, {}, tv)
    chk("C6 DejaVuSans flagged", any(c == "C6" for c, *_ in a))
    a = audit("A-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test", "caption_font": V44_FONT,
                             "type_version": 13, "objective": "x" * 50}, {}, tv)
    chk("C6 V44 clean", not any(c == "C6" for c, *_ in a))
    a = audit("P-ravi-R1", {"type_id": "PDF-APPLY", "lifecycle": "CLAIMABLE", "run_kind": "test", "scope": {"unit": "unit-99"},
                             "type_version": 9, "objective": "x" * 50}, {}, tv)
    chk("C7 APPLY no feedback flagged", any(c == "C7" for c, *_ in a))
    a = audit("R-ravi-R1", {"type_id": "PDF-RAISE10", "lifecycle": "CLAIMABLE", "run_kind": "test", "scope": {"unit": "unit-99"},
                             "type_version": 9, "objective": "x" * 50}, {}, tv)
    chk("C7 RAISE10 pre-stamp no feedback not flagged (RAISEFB)", not any(c == "C7" for c, *_ in a))
    # C61 plants (A-708): id-less/unit-less consolidation flagged, id+unit clean.
    # ROOT is swapped to a temp tree so the plant never reads live unit files.
    global ROOT
    _root0 = ROOT
    try:
        _ud = os.path.join(d, "plans", "context", "units", "unit-99")
        os.makedirs(_ud)
        open(os.path.join(_ud, "consolidation_noid.json"), "w").write(json.dumps(
            {"items": [{"label": "x", "weight": 50, "done": 0.5},
                       {"label": "y", "weight": 50, "done": 0.5}]}))
        open(os.path.join(_ud, "consolidation_id.json"), "w").write(json.dumps(
            {"unit": "unit-99", "items": [{"id": "comic", "weight": 86, "done": 0.8645},
                                          {"id": "fresh_check", "weight": 14, "done": 0.5}]}))
        ROOT = d
        for _fn, _want, _nm in (("consolidation_noid.json", True, "C61 id-less consolidation flagged (A-708)"),
                                ("consolidation_id.json", False, "C61 id+unit consolidation clean (A-708)")):
            a = audit("R-ravi-R1", {"type_id": "PDF-RAISE10", "lifecycle": "CLAIMABLE", "run_kind": "test",
                                    "scope": {"unit": "unit-99"}, "unit_dir": "plans/context/units/unit-99",
                                    "source_consolidation": f"plans/context/units/unit-99/{_fn}",
                                    "type_version": 9, "objective": "x" * 50}, {}, tv)
            chk(_nm, any(c == "C61" for c, *_ in a) == _want)
    finally:
        ROOT = _root0
    # C62 plants (n-2857): R39 shape (hq_note submit.md omitted, render_set
    # covered by render-<n>.png, pdf_binding on producer PDF exempt) flags
    # once; clean shape with submit.md in target_files passes; a unit-dir
    # output deliverable omitted from target_files flags too.
    _c62 = {"type_id": "PDF-LEGIBILITY", "lifecycle": "HELD", "run_kind": "test",
            "held_on": "PDF-ASSEMBLE-U7-ravi-REG7 DONE", "type_version": 17, "version": 17,
            "objective": "x" * 50, "side": "ravi", "instance_id": "PDF-LEGIBILITY-U7-ravi-R39",
            "source": [{"path": "plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf", "sha": ""}],
            "target_files": ["plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39.md",
                             "plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39/checklist.json",
                             "plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39/render-1.png"],
            "deliverables": [
                {"kind": "checklist", "path": "plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39/checklist.json"},
                {"kind": "pdf_binding", "path": "plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf"},
                {"kind": "render_set", "path": "plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39/render"},
                {"kind": "hq_note", "path": "plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39.files/submit.md"}]}
    a = audit("PDF-LEGIBILITY-U7-ravi-R39", dict(_c62), {}, {"PDF-LEGIBILITY": 17})
    chk("C62 R39 shape flags omitted hq_note once",
        [c for c, *_ in a].count("C62") == 1 and any("submit.md" in m for c, m, *_ in a if c == "C62"))
    _c62clean = dict(_c62, target_files=_c62["target_files"] +
                     ["plans/job_instances/PDF-LEGIBILITY-U7-ravi-R39.files/submit.md"])
    a = audit("PDF-LEGIBILITY-U7-ravi-R39", _c62clean, {}, {"PDF-LEGIBILITY": 17})
    chk("C62 clean shape (submit.md targeted, render_set covered) passes",
        not any(c == "C62" for c, *_ in a))
    _c62unit = dict(_c62clean, deliverables=_c62["deliverables"] +
                    [{"kind": "file", "path": "plans/context/units/unit-07/unit-07-raise10-ravi-r22.pdf"}])
    a = audit("PDF-LEGIBILITY-U7-ravi-R39", _c62unit, {}, {"PDF-LEGIBILITY": 17})
    chk("C62 unit-dir output omitted from target_files flagged",
        any(c == "C62" for c, *_ in a))
    # C63 plants (n-2869/n-2872/n-2881 shapes): record/pin mismatch in a
    # deliverable check flags; matching record/pin clean; absent output skips.
    _root63 = ROOT
    try:
        _d63 = os.path.join(d, "c63", "plans", "context", "units", "unit-99")
        os.makedirs(_d63)
        _pdf63 = os.path.join(_d63, "unit-99.pdf"); open(_pdf63, "wb").write(b"%PDF-plant")
        _psha63 = hashlib.sha256(b"%PDF-plant").hexdigest()
        _cons63 = os.path.join(_d63, "consolidation.json"); open(_cons63, "w").write("{}")
        _csha63 = hashlib.sha256(b"{}").hexdigest()
        open(os.path.join(_d63, "record_bad.txt"), "w").write("pdf_sha: " + "a" * 64 + "\n")
        open(os.path.join(_d63, "record_ok.txt"), "w").write(f"pdf_sha: {_psha63}\n")
        ROOT = os.path.join(d, "c63")
        def _a63(_check):
            return audit("PDF-LEGIBILITY-U99-ravi-R1",
                         {"type_id": "PDF-LEGIBILITY", "lifecycle": "PENDING", "run_kind": "test",
                          "type_version": 17, "version": 17, "objective": "x" * 50, "side": "ravi",
                          "target_files": ["plans/job_instances/PDF-LEGIBILITY-U99-ravi-R1.md"],
                          "deliverables": [{"kind": "pdf_binding", "path": "plans/context/units/unit-99/unit-99.pdf",
                                            "check": _check}]},
                         {}, {"PDF-LEGIBILITY": 17})
        _u = "plans/context/units/unit-99/"
        chk("C63 record-sha-full pre-raise record flagged (R41/R42 shape)",
            any(c == "C63" for c, *_ in _a63(f"asset_checks.py record-sha-full {_u}record_bad.txt pdf_sha {_u}unit-99.pdf")))
        chk("C63 record-sha-full matching record clean (R44 shape)",
            not any(c == "C63" for c, *_ in _a63(f"asset_checks.py record-sha-full {_u}record_ok.txt pdf_sha {_u}unit-99.pdf")))
        chk("C63 assemble-record pdf_sha != judged --sha flagged (FRESH R48 shape)",
            any(c == "C63" for c, *_ in _a63(f"pdf_fresh_check.py report x.md --pdf {_u}unit-99.pdf --sha {_psha63} --assemble-record {_u}record_bad.txt")))
        chk("C63 assemble-record matching clean",
            not any(c == "C63" for c, *_ in _a63(f"pdf_fresh_check.py report x.md --pdf {_u}unit-99.pdf --sha {_psha63} --assemble-record {_u}record_ok.txt")))
        chk("C63 --source-consolidation-sha mismatch flagged (RAISE R17 shape)",
            any(c == "C63" for c, *_ in _a63(f"pdf_raise10_check.py score --source-consolidation {_u}consolidation.json --source-consolidation-sha {'b' * 64}")))
        chk("C63 matching pin + absent output pin clean",
            not any(c == "C63" for c, *_ in _a63(f"pdf_raise10_check.py score --source-consolidation {_u}consolidation.json --source-consolidation-sha {_csha63} --new-pdf {_u}not-built.pdf --new-pdf-sha {'c' * 64}")))
    finally:
        ROOT = _root63
    # C64 plants (pipeline-next0730): claimed window inverted / overlong /
    # missing / garbage flags; honest window and unclaimed round clean.
    _c64 = {"type_id": "PDF-LEGIBILITY", "lifecycle": "CLAIMED", "run_kind": "test",
            "type_version": 17, "version": 17, "objective": "x" * 50, "side": "noema",
            "claimed_by": "Execute-1", "claimed_at": "2026-12-18T10:00:00+00:00",
            "size_bucket": 10, "kill_at_minutes": 20}
    for _mut64, _want64, _nm64 in (
            ({"kill_at": "2026-12-18T09:50:00+00:00"}, True, "C64 inverted kill_at flagged"),
            ({"kill_at": "2026-12-18T20:00:00+00:00"}, True, "C64 overlong kill_at flagged"),
            ({}, True, "C64 missing kill_at flagged"),
            ({"kill_at": "soon"}, True, "C64 garbage kill_at flagged"),
            ({"kill_at": "2026-12-18T10:20:00+00:00"}, False, "C64 honest window clean"),
            ({"lifecycle": "CLAIMABLE"}, False, "C64 unclaimed round exempt")):
        a = audit("PDF-LEGIBILITY-U7-noema-R99", dict(_c64, **_mut64), {}, {"PDF-LEGIBILITY": 17})
        chk(_nm64, any(c == "C64" for c, *_ in a) == _want64)
    # C65 plants (pipeline-next0745, n-2901 redo shape): targets/checks
    # naming the rejected original, dropped skill pin, inherited
    # maker/side_review, copied critique flag; clean redo, non-redo and
    # production exempt.
    _orig65 = "PDF-FRESH-CHECK-U6-noema-R49"
    _ofm65 = {"skill_path": "plans/job_types/_skills/PDF-FRESH-CHECK.skill.md",
              "skill_sha": "f" * 64,
              "critique": [{"pass": 1, "by": "Ravi", "at": "2026-12-18T14:50:00+00:00"},
                           {"pass": 2, "by": "noema-x", "at": "2026-12-18T14:55:00+00:00"}]}
    _redo65 = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "CLAIMABLE", "run_kind": "test",
               "type_version": 13, "version": 13, "objective": "x" * 50, "side": "noema",
               "redo_of": _orig65, "skill_path": _ofm65["skill_path"], "skill_sha": "f" * 64,
               "target_files": [f"plans/job_instances/{_orig65}-R.md",
                                f"plans/job_instances/{_orig65}-R/submit.md"],
               "deliverables": [{"kind": "hq_note", "path": f"plans/job_instances/{_orig65}-R/submit.md",
                                 "check": f"pdf_fresh_check.py note plans/job_instances/{_orig65}-R/submit.md"}],
               "critique": [{"pass": 1, "by": "Ravi", "at": "2026-12-18T15:20:00+00:00"}]}
    def _a65(_mut):
        _fm = dict(_redo65); _fm.update(_mut)
        return audit(_orig65 + "-R", _fm, {_orig65: dict(_ofm65), "PDF-FRESH-CHECK-U6-ravi-R49-R": None},
                     {"PDF-FRESH-CHECK": 13})
    for _mut65, _want65, _nm65 in (
            ({"target_files": [f"plans/job_instances/{_orig65}.md"]}, True, "C65 redo target naming original flagged"),
            ({"deliverables": [{"kind": "hq_note", "path": f"plans/job_instances/{_orig65}/submit.md",
                                "check": "true"}]}, True, "C65 redo deliverable path naming original flagged"),
            ({"deliverables": [{"kind": "hq_note", "path": f"plans/job_instances/{_orig65}-R/submit.md",
                                "check": f"pdf_fresh_check.py note plans/job_instances/{_orig65}/submit.md"}]},
             True, "C65 redo deliverable check naming original flagged"),
            ({"skill_path": "", "skill_sha": ""}, True, "C65 redo dropped skill pin flagged"),
            ({"maker_run": "noema-pipeline-next0720", "side_review": {"by": "noema-pipeline-next0725"}},
             True, "C65 redo inherited maker/side_review flagged"),
            ({"critique": list(_ofm65["critique"])}, True, "C65 redo copied critique flagged"),
            ({}, False, "C65 clean redo passes"),
            ({"redo_of": "", "maker_run": "someone"}, False, "C65 non-redo exempt"),
            ({"run_kind": "production", "maker_run": "someone"}, False, "C65 production exempt")):
        chk(_nm65, any(c == "C65" for c, *_ in _a65(_mut65)) == _want65)
    # C66 plants (pipeline-next0790): pair objective/scope/version/
    # priority divergence flags; identical pair, dead pair, lane round
    # and production exempt.
    _pair66 = {"type_id": "PDF-RAISE10", "lifecycle": "PENDING", "run_kind": "test",
               "type_version": 10, "version": 10, "priority": 7, "side": "ravi",
               "objective": "raise unit seven " + "x" * 50,
               "scope": {"unit": "unit-07", "aspect": "second raise"}}
    _mine66 = dict(_pair66, side="noema")
    def _a66(_mut, _pmut=None, _iid="PDF-RAISE10-U7-noema-R99"):
        _fm = dict(_mine66); _fm.update(_mut)
        _pf = dict(_pair66); _pf.update(_pmut or {})
        return audit(_iid, _fm, {pair_id(_iid): _pf}, {"PDF-RAISE10": 10})
    for _mut66, _pmut66, _want66, _nm66 in (
            ({"objective": "raise unit seven wider footer " + "x" * 50}, None, True, "C66 pair objective divergence flagged"),
            ({"scope": {"unit": "unit-07", "aspect": "third raise"}}, None, True, "C66 pair scope divergence flagged"),
            ({"type_version": 9}, None, True, "C66 pair type_version divergence flagged"),
            ({"priority": 8}, None, True, "C66 pair priority divergence flagged"),
            ({}, None, False, "C66 identical pair clean"),
            ({"objective": "other " + "x" * 50}, {"lifecycle": "INVALIDATED"}, False, "C66 dead pair exempt"),
            ({"run_kind": "production", "objective": "other " + "x" * 50}, None, False, "C66 production exempt")):
        chk(_nm66, any(c == "C66" for c, *_ in _a66(_mut66, _pmut66)) == _want66)
    _lane66 = audit("OPS-LANE-WAKEUP-noema-R99",
                    dict(_mine66, type_id="OPS-LANE-WAKEUP", objective="wake execute " + "x" * 50),
                    {"OPS-LANE-WAKEUP-ravi-R99": dict(_pair66, type_id="OPS-LANE-WAKEUP")},
                    {"OPS-LANE-WAKEUP": 15})
    chk("C66 lane round exempt", not any(c == "C66" for c, *_ in _lane66))
    # C67 plants (pipeline-next0930, n-2925 WAKEUP R13 shape): lane
    # round missing session-log target/may_create flags; both present
    # clean; production, non-lane and closed exempt.
    _lane67 = {"type_id": "OPS-LANE-WAKEUP", "lifecycle": "PENDING", "run_kind": "test",
               "type_version": 15, "version": 15, "priority": 10, "side": "noema",
               "objective": "wake execute " + "x" * 50,
               "target_files": ["plans/job_instances/OPS-LANE-WAKEUP-noema-R99.md",
                                "plans/hq/lane_wakeup/Execute/TEST-WAKE.session.log"],
               "may_create_paths": ["plans/hq/lane_wakeup/Execute/TEST-WAKE.session.log"]}
    def _a67(_mut):
        _fm = dict(_lane67); _fm.update(_mut)
        return audit("OPS-LANE-WAKEUP-noema-R99", _fm, {}, {"OPS-LANE-WAKEUP": 15})
    for _mut67, _want67, _nm67 in (
            ({"target_files": ["plans/job_instances/OPS-LANE-WAKEUP-noema-R99.md"],
              "may_create_paths": []}, True, "C67 lane round no session-log anywhere flagged"),
            ({"may_create_paths": []}, True, "C67 session-log target only flagged"),
            ({"target_files": ["plans/job_instances/OPS-LANE-WAKEUP-noema-R99.md"]},
             True, "C67 session-log may_create only flagged"),
            ({}, False, "C67 session-log in both clean"),
            ({"run_kind": "production", "target_files": [], "may_create_paths": []},
             False, "C67 production exempt"),
            ({"lifecycle": "DONE", "target_files": [], "may_create_paths": []},
             False, "C67 closed round exempt"),
            ({"type_id": "PDF-RAISE10", "target_files": [], "may_create_paths": []},
             False, "C67 non-lane type exempt")):
        chk(_nm67, any(c == "C67" for c, *_ in _a67(_mut67)) == _want67)
    # C68 plants (pipeline-next0995): pair skill_path/skill_sha/
    # run_kind divergence flags incl lane rounds; identical pair,
    # dead pair and production exempt.
    _pair68 = {"type_id": "OPS-LANE-WAKEUP", "lifecycle": "PENDING", "run_kind": "test",
               "type_version": 15, "version": 15, "priority": 10, "side": "ravi",
               "objective": "wake execute " + "x" * 50,
               "skill_path": "plans/job_types/_skills/OPS-LANE-WAKEUP.skill.md",
               "skill_sha": "a" * 64,
               "target_files": ["plans/job_instances/OPS-LANE-WAKEUP-ravi-R99.md",
                                "plans/hq/lane_wakeup/Context/TEST-WAKE.session.log"],
               "may_create_paths": ["plans/hq/lane_wakeup/Context/TEST-WAKE.session.log"]}
    _mine68 = dict(_pair68, side="noema",
                   target_files=["plans/job_instances/OPS-LANE-WAKEUP-noema-R99.md",
                                 "plans/hq/lane_wakeup/Execute/TEST-WAKE.session.log"],
                   may_create_paths=["plans/hq/lane_wakeup/Execute/TEST-WAKE.session.log"])
    def _a68(_mut, _pmut=None):
        _fm = dict(_mine68); _fm.update(_mut)
        _pf = dict(_pair68); _pf.update(_pmut or {})
        return audit("OPS-LANE-WAKEUP-noema-R99", _fm,
                     {"OPS-LANE-WAKEUP-ravi-R99": _pf}, {"OPS-LANE-WAKEUP": 15})
    for _mut68, _pmut68, _want68, _nm68 in (
            ({"skill_sha": "b" * 64}, None, True, "C68 lane pair skill_sha divergence flagged"),
            ({"skill_path": "plans/job_types/_skills/OPS-LANE-RESPOND.skill.md"}, None, True, "C68 lane pair skill_path divergence flagged"),
            ({}, {"run_kind": "production"}, True, "C68 pair run_kind divergence flagged"),
            ({}, None, False, "C68 identical lane pair clean"),
            ({"skill_sha": "b" * 64}, {"lifecycle": "INVALIDATED"}, False, "C68 dead pair exempt"),
            ({"run_kind": "production", "skill_sha": "b" * 64}, None, False, "C68 production exempt"),
            ({"skill_sha": ""}, None, False, "C68 absent pin left to C51")):
        chk(_nm68, any(c == "C68" for c, *_ in _a68(_mut68, _pmut68)) == _want68)
    a = audit("R-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "HELD", "run_kind": "test", "held_on": "",
                             "type_version": 12, "objective": "x" * 50, "caption_font": V44_FONT}, {}, tv)
    chk("C5 empty held_on", any(c == "C5" for c, *_ in a))
    chk("C9 superseded", any(c == "C9" for c, *_ in a))
    # A-282 plants: embedded snapshot skew flagged, matched snapshot clean
    a = audit("L-ravi-CAL8", {"type_id": "PDF-LEGIBILITY", "lifecycle": "PENDING", "run_kind": "test",
                              "version": 13, "type_version": 16, "objective": "x" * 50},
              {}, {"PDF-LEGIBILITY": 16})
    chk("C12 embedded v13 vs pin v16 flagged", any(c == "C12" for c, *_ in a))
    a = audit("L-ravi-CAL8", {"type_id": "PDF-LEGIBILITY", "lifecycle": "PENDING", "run_kind": "test",
                              "version": 16, "type_version": 16, "objective": "x" * 50},
              {}, {"PDF-LEGIBILITY": 16})
    chk("C12 embedded v16 = pin clean", not any(c == "C12" for c, *_ in a))
    a = audit("Z-ravi-R1", {"type_id": "ASSET-ADOPT", "lifecycle": "CLAIMABLE", "run_kind": "test", "objective": "x" * 50}, {}, {})
    chk("C8 asset in focus", any(c == "C8" for c, *_ in a))
    # C8 scope-lift plants (2026-12-19): exempt pair passes, others flag
    for _t8, _u8, _want8, _nm8 in (
            ("ASSET-ADOPT", "unit-08", False, "C8 exempt ASSET-ADOPT unit-08 clean"),
            ("ASSET-PLAN", "unit-06", False, "C8 exempt ASSET-PLAN unit-06 clean"),
            ("ASSET-PLAN", "unit-07", False, "C8 exempt ASSET-PLAN unit-07 clean"),
            ("ASSET-ADOPT", "unit-09", True, "C8 ASSET-ADOPT unit-09 still flags"),
            ("ASSET-REGISTER", "unit-08", True, "C8 non-exempt ASSET type unit-08 still flags"),
            ("ASSET-PLAN", "unit-05", True, "C8 ASSET-PLAN unit-05 still flags")):
        a = audit("Z-ravi-R1", {"type_id": _t8, "lifecycle": "PENDING", "run_kind": "test",
                                "objective": "x" * 50, "scope": {"unit": _u8}, "unit": _u8}, {}, {})
        chk(_nm8, any(c == "C8" for c, *_ in a) == _want8)
    _SEG_OVERRIDE.update({"S-a": {"S1": {"panels": ["P1"]}, "S3": {"panels": ["P6", "P7"]}},
                          "S-b": {"S1": {"panels": ["P1"]}, "S3": {"panels": ["P6"]}},
                          "S-c": {"S1": {"panels": ["P1"]}}, "S-d": {"S1": {"panels": ["P1"]}},
                          "PDF-SEGMENT-x": {"S1": {"panels": ["P1"]}, "S3": {"panels": ["P6"]}}})
    cache = {"S-a": {"type_id": "PDF-SEGMENT"}, "S-b": {"type_id": "PDF-SEGMENT"},
             "I-1": {"type_id": "PDF-SEG-IMAGE", "scope": {"segment": "S3"}, "depends_on_instances": ["S-a"]}}
    a = audit("M-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test", "caption_font": V44_FONT,
                             "type_version": 13, "objective": "x" * 50, "depends_on_instances": ["I-1", "S-b"],
                             "segments_file": "plans/job_instances/PDF-SEGMENT-x/segments.json"}, cache, tv)
    chk("C4 mixed plans", any(c == "C4" for c, *_ in a))
    cache2 = {"S-a": {"type_id": "PDF-SEGMENT"}, "I-1": {"type_id": "PDF-SEG-IMAGE", "depends_on_instances": ["S-a"]}}
    a = audit("M-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test", "caption_font": V44_FONT,
                             "type_version": 13, "objective": "x" * 50, "depends_on_instances": ["I-1", "S-a"]}, cache2, tv)
    chk("C4 one plan clean", not any(c == "C4" for c, *_ in a))
    cache3 = {"S-c": {"type_id": "PDF-SEGMENT"}, "S-d": {"type_id": "PDF-SEGMENT"},
              "I-2": {"type_id": "PDF-SEG-IMAGE", "scope": {"segment": "S1"}, "depends_on_instances": ["S-c"]}}
    a = audit("M-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test", "caption_font": V44_FONT,
                             "type_version": 13, "objective": "x" * 50, "depends_on_instances": ["I-2", "S-d"]}, cache3, tv)
    chk("C4 two plans agreeing = clean (U6 S1 case)", not any(c == "C4" for c, *_ in a))
    # STAMPFIX-1400 plants: U9 STAMP80 depending on U8 STAMP80 (story-order edge)
    # whose chain carries U8's plan = clean; a same-unit mixed plan still fails.
    _SEG_OVERRIDE.update({"S-u8": {"S1": {"panels": ["Q1"]}}, "S-u9": {"S1": {"panels": ["P1"]}},
                          "S-u9b": {"S1": {"panels": ["P9"]}}})
    cache4 = {"S-u8": {"type_id": "PDF-SEGMENT", "scope": {"unit": "unit-08"}},
              "S-u9": {"type_id": "PDF-SEGMENT", "scope": {"unit": "unit-09"}},
              "S-u9b": {"type_id": "PDF-SEGMENT", "scope": {"unit": "unit-09"}},
              "A8": {"type_id": "PDF-ASSEMBLE", "scope": {"unit": "unit-08"}, "depends_on_instances": ["S-u8"]},
              "ST8": {"type_id": "PDF-STAMP80", "scope": {"unit": "unit-08"}, "depends_on_instances": ["A8"]},
              "A9": {"type_id": "PDF-ASSEMBLE", "scope": {"unit": "unit-09"}, "depends_on_instances": ["S-u9"]},
              "A9b": {"type_id": "PDF-ASSEMBLE", "scope": {"unit": "unit-09"}, "depends_on_instances": ["S-u9b"]}}
    _st9 = {"type_id": "PDF-STAMP80", "lifecycle": "HELD", "held_on": "x", "run_kind": "test", "scope": {"unit": "unit-09"},
            "objective": "x" * 50, "depends_on_instances": ["A9", "ST8"]}
    a = audit("ST9-ravi-R1", _st9, cache4, {})
    chk("C4 prev-unit STAMP80 edge = clean (STAMPFIX)", not any(c == "C4" for c, *_ in a))
    a = audit("ST9-ravi-R1", dict(_st9, depends_on_instances=["A9", "A9b", "ST8"]), cache4, {})
    chk("C4 same-unit mixed plan still flagged (STAMPFIX)", any(c == "C4" for c, *_ in a))
    # C7: feedback written by a depends_on STAMP80 producer passes; none fails
    cache5 = {"STP": {"type_id": "PDF-STAMP80", "target_files": ["plans/context/units/unit-99/HADI_FEEDBACK_STP.md"]},
              "STQ": {"type_id": "PDF-STAMP80", "target_files": ["plans/context/units/unit-99/STAMPS.md"]}}
    _ap = {"type_id": "PDF-APPLY", "lifecycle": "HELD", "held_on": "STP", "run_kind": "test", "scope": {"unit": "unit-99"},
           "type_version": 9, "objective": "x" * 50, "depends_on_instances": ["STP"]}
    a = audit("P-ravi-R2", _ap, cache5, tv)
    chk("C7 feedback from depends_on STAMP80 producer = clean (STAMPFIX)", not any(c == "C7" for c, *_ in a))
    a = audit("P-ravi-R2", dict(_ap, depends_on_instances=["STQ"]), cache5, tv)
    chk("C7 producer writing no feedback still flagged (STAMPFIX)", any(c == "C7" for c, *_ in a))
    # C54: APPLY output pdf_file (in target_files) needs no sha; an input pdf_file still does
    _apo = dict(_ap, pdf_file="plans/job_instances/P-ravi-R2/unit-99.pdf",
                target_files=["plans/job_instances/P-ravi-R2/unit-99.pdf"])
    a = audit("P-ravi-R2", _apo, cache5, tv)
    chk("C54 APPLY output pdf_file no sha = clean (STAMPFIX)", not any(c == "C54" for c, *_ in a))
    a = audit("P-ravi-R2", dict(_apo, target_files=[]), cache5, tv)
    chk("C54 APPLY input pdf_file no sha still flagged (STAMPFIX)", any(c == "C54" for c, *_ in a))
    _aso = dict(_apo, type_id="PDF-ASSEMBLE")
    a = audit("P-ravi-R2", _aso, cache5, tv)
    chk("C54 ASSEMBLE output pdf_file no sha = clean (REG6V15)", not any(c == "C54" for c, *_ in a))
    a = audit("P-ravi-R2", dict(_aso, target_files=[]), cache5, tv)
    chk("C54 ASSEMBLE input pdf_file no sha still flagged (REG6V15)", any(c == "C54" for c, *_ in a))
    # C13: canonical STAMPS.md shared by STAMP80 copies = clean; another shared target still flagged
    _cs = {"STC-ravi-R1": {"type_id": "PDF-STAMP80", "lifecycle": "HELD",
                           "target_files": ["plans/context/units/unit-09/STAMPS.md", "plans/context/units/unit-09/X.md"]}}
    a = audit("STC-noema-R1", {"type_id": "PDF-STAMP80", "lifecycle": "HELD", "held_on": "x", "run_kind": "test",
                               "objective": "x" * 50, "target_files": ["plans/context/units/unit-09/STAMPS.md"]}, _cs, {})
    chk("C13 canonical STAMPS.md shared = clean (STAMPFIX)", not any(c == "C13" for c, *_ in a))
    a = audit("STC-noema-R1", {"type_id": "PDF-STAMP80", "lifecycle": "HELD", "held_on": "x", "run_kind": "test",
                               "objective": "x" * 50, "target_files": ["plans/context/units/unit-09/STAMPS.md",
                                                                      "plans/context/units/unit-09/X.md"]}, _cs, {})
    chk("C13 non-canonical shared target still flagged (STAMPFIX)", any(c == "C13" for c, *_ in a))
    _c3 = {"type_id": "PDF-SEG-IMAGE", "lifecycle": "HELD", "run_kind": "test", "type_version": 12, "objective": "y" * 50,
           "source": [{"path": "plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-ravi-CAL/P1.png"}]}
    _c3n = dict(_c3, source=[{"path": "plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png"}])
    _cc = {"S-ravi-CAL": _c3, "S-noema-CAL": _c3n}
    chk("C3 side-own chain not a repin", not any(c == "C3" for c, *_ in audit("S-ravi-CAL", _c3, _cc, {"PDF-SEG-IMAGE": 12})))
    _c3x = dict(_c3n, source=[{"path": "plans/job_instances/PDF-PANEL-IMAGE-U5S1P1-noema-CAL/P1.png"}])
    chk("C3 different unit still flagged", any(c == "C3" for c, *_ in audit("S-ravi-CAL", _c3, {"S-ravi-CAL": _c3, "S-noema-CAL": _c3x}, {"PDF-SEG-IMAGE": 12})))
    _pin = dict(_c3, source=[{"path": "plans/context/units/unit-04/transcript.md", "sha": "a" * 40}], input_sha="1" * 40)
    _pinn = dict(_pin, source=[{"path": "plans/context/units/unit-04/transcript.md", "sha": "b" * 40}], input_sha="2" * 40)
    _pa = audit("S-ravi-CAL", _pin, {"S-ravi-CAL": _pin, "S-noema-CAL": _pinn}, {"PDF-SEG-IMAGE": 12})
    chk("C3 pair same path different pin flagged", any(c == "C3" and "different sha" in x for c, x, *_ in _pa))
    chk("C3 pair input_sha divergence flagged", any(c == "C3" and "input_sha differs" in x for c, x, *_ in _pa))
    _pins = dict(_pin, source=[{"path": "plans/context/units/unit-04/transcript.md", "sha": "a" * 40}])
    chk("C3 pair same pin + input_sha clean", not any(c == "C3" for c, *_ in audit(
        "S-ravi-CAL", _pin, {"S-ravi-CAL": _pin, "S-noema-CAL": _pins}, {"PDF-SEG-IMAGE": 12})))
    # A-1288 C3 redo exemption (REG15-R shape): a -R whose original's pair
    # exists needs no -R pair; an unpaired original's redo still flags, and
    # a non-redo missing pair still flags.
    _redo3 = dict(_c3, redo_of="S-noema-CAL")
    _rcache = {"S-noema-CAL": _c3n, "S-ravi-CAL": _c3, "S-ravi-CAL-R": None}
    chk("C3 redo of paired original needs no -R pair (A-1288)",
        not any(c == "C3" for c, *_ in audit("S-noema-CAL-R", _redo3, _rcache, {"PDF-SEG-IMAGE": 12})))
    chk("C3 redo of unpaired original still flagged (A-1288)",
        any(c == "C3" for c, *_ in audit("S-noema-CAL-R", _redo3,
            {"S-noema-CAL": _c3n, "S-ravi-CAL": None, "S-ravi-CAL-R": None}, {"PDF-SEG-IMAGE": 12})))
    chk("C3 non-redo missing pair still flagged (A-1288)",
        any(c == "C3" for c, *_ in audit("S-noema-CAL", _c3n,
            {"S-ravi-CAL": None}, {"PDF-SEG-IMAGE": 12})))
    _t1 = dict(_c3, target_files=["plans/context/units/unit-06/RAISE10_x.md"], may_create_paths=["plans/context/units/unit-06/RAISE10_x.build.log"])
    _t2 = dict(_c3n, target_files=["plans/context/units/unit-06/RAISE10_x.md"], may_create_paths=["plans/context/units/unit-06/RAISE10_x.build.log"])
    chk("C13 shared pair targets flagged", any(c == "C13" for c, *_ in audit("S-ravi-CAL", _t1, {"S-ravi-CAL": _t1, "S-noema-CAL": _t2}, {"PDF-SEG-IMAGE": 12})))
    _t3 = dict(_c3n, target_files=["plans/context/units/unit-06/RAISE10_x-noema-r4.md"], may_create_paths=["plans/context/units/unit-06/RAISE10_x-noema-r4.build.log"])
    _t1s = dict(_c3, target_files=["plans/context/units/unit-06/RAISE10_x-ravi-r4.md"], may_create_paths=["plans/context/units/unit-06/RAISE10_x-ravi-r4.build.log"])
    chk("C13 side-named targets clean", not any(c == "C13" for c, *_ in audit("S-ravi-CAL", _t1s, {"S-ravi-CAL": _t1s, "S-noema-CAL": _t3}, {"PDF-SEG-IMAGE": 12})))
    _jp = ["/measure_method", "/panels", "/pdf_sha"]
    _j1 = dict(_c3, target_files=["plans/job_instances/S-ravi-CAL.md"], may_create_paths=_jp)
    _j2 = dict(_c3n, target_files=["plans/job_instances/S-noema-CAL.md"], may_create_paths=_jp)
    chk("C13 shared JSON pointers clean", not any(c == "C13" for c, *_ in audit("S-ravi-CAL", _j1, {"S-ravi-CAL": _j1, "S-noema-CAL": _j2}, {"PDF-SEG-IMAGE": 12})))
    _lw = {"type_id": "OPS-LANE-WAKEUP", "lifecycle": "PENDING", "run_kind": "test", "type_version": 15,
           "version": 15, "objective": "Test round R3 OPS-LANE-WAKEUP v15 " + "x" * 40,
           "source": [{"path": "plans/hq/lane_wakeup/Execute/a.md"}],
           "target_files": ["plans/hq/lane_wakeup/Execute/TEST-shared.md"],
           "may_create_paths": ["plans/hq/lane_wakeup/Execute/TEST-shared.md"]}
    _lwn = dict(_lw, source=[{"path": "plans/hq/lane_wakeup/Production/b.md"}])
    _lwa = audit("OPS-LANE-WAKEUP-ravi-R3", _lw, {"OPS-LANE-WAKEUP-noema-R3": _lwn}, {"OPS-LANE-WAKEUP": 15})
    chk("C13 lane shared report target flagged", any(c == "C13" for c, *_ in _lwa))
    chk("C3 lane different inputs still exempt", not any(c == "C3" for c, *_ in _lwa))
    _lwn2 = dict(_lwn, target_files=["plans/hq/lane_wakeup/Production/TEST-ravi.md"],
                 may_create_paths=["plans/hq/lane_wakeup/Production/TEST-ravi.md"])
    _lw2 = dict(_lw, target_files=["plans/hq/lane_wakeup/Execute/TEST-noema.md"],
                may_create_paths=["plans/hq/lane_wakeup/Execute/TEST-noema.md"])
    chk("C13 lane side-named targets clean", not any(c == "C13" for c, *_ in audit(
        "OPS-LANE-WAKEUP-ravi-R3", _lw2, {"OPS-LANE-WAKEUP-noema-R3": _lwn2}, {"OPS-LANE-WAKEUP": 15})))
    # TLDR-0310b plants: string-form source pins + embedded *_sha (U11-R8 fault)
    _tf = os.path.join(d, "std.json"); open(_tf, "wb").write(b"{}")
    _good = hashlib.sha256(b"{}").hexdigest()
    _base = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "PENDING", "run_kind": "test",
             "type_version": 12, "objective": "x" * 50, "video_json": _tf}
    a = audit("F-ravi-R1", dict(_base, source=[f"{_tf} @{'0' * 64}"], video_json_sha="0" * 64), {}, {"PDF-FRESH-CHECK": 12})
    chk("C1s string-source sha drift flagged", any(c == "C1s" for c, *_ in a))
    chk("C1e embedded video_json_sha stale flagged", any(c == "C1e" for c, *_ in a))
    a = audit("F-ravi-R1", dict(_base, source=[f"{_tf} @{_good}"], video_json_sha=_good), {}, {"PDF-FRESH-CHECK": 12})
    chk("C1 string-source + embedded fresh clean", not any(c in ("C1", "C1s", "C1e") for c, *_ in a))
    # A-1269 plants (REG14/n-3112): panel_list at U13 segments, segments_sha
    # at the U11 git oid must REFUSE (C1e, 40-hex git form); the U13 oid is
    # clean; the same pair on PDF-FRESH-CHECK is sha256-form and a stale
    # 64-hex pin refuses too. Live-layout only; sparse checkouts skip.
    _u13seg = "plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json"
    if os.path.exists(os.path.join(ROOT, _u13seg)):
        _reg14 = {"type_id": "PDF-SEG-DRAFT", "lifecycle": "PENDING", "run_kind": "test",
                  "type_version": 19, "objective": "x" * 50, "panel_list": _u13seg,
                  "segments_sha": "633a678c2d3675007b9d3210df0af5bfeb294a02"}  # U11 oid
        a = audit("PDF-SEG-DRAFT-U13S6-ravi-REG14", _reg14, {}, {"PDF-SEG-DRAFT": 19})
        chk("A-1269 C1e REG14 stale 40-hex segments_sha refused", any(c == "C1e" for c, *_ in a))
        a = audit("PDF-SEG-DRAFT-U13S6-ravi-REG15",
                  dict(_reg14, segments_sha="5f9da1b0a8e0fc9a0fc1d3086920c393e1fc03ae"), {}, {"PDF-SEG-DRAFT": 19})
        chk("A-1269 C1e fresh U13 segments_sha clean", not any(c == "C1e" for c, *_ in a))
        _seg256 = hashlib.sha256(open(os.path.join(ROOT, _u13seg), "rb").read()).hexdigest()
        _fc = dict(_reg14, type_id="PDF-FRESH-CHECK", segments_sha="0" * 64)
        a = audit("F-ravi-R1", _fc, {}, {"PDF-FRESH-CHECK": 12})
        chk("A-1269 C1e stale 64-hex segments_sha refused", any(c == "C1e" for c, *_ in a))
        a = audit("F-ravi-R1", dict(_fc, segments_sha=_seg256), {}, {"PDF-FRESH-CHECK": 12})
        chk("A-1269 C1e fresh 64-hex segments_sha clean", not any(c == "C1e" for c, *_ in a))
    # GAPS-0436 C430 plants: hand-edited marks must not open the gate
    _g = {"run_kind": "test", "minted_by": "ravi", "critique": [
        {"pass": 1, "by": "Ravi", "side": "ravi", "verdict": "clean", "note": "p1"},
        {"pass": 2, "by": "Context-1", "side": "noema", "verdict": "clean", "note": "p2"}]}
    chk("C430 genuine two-pass ok", critique_ok(_g))
    import copy as _cp2
    _f = _cp2.deepcopy(_g); _f["critique"][1]["by"] = "Ravi"
    chk("C430 same critic twice refused by gate", not critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"].insert(1, {"pass": 1, "by": "Production", "side": "ravi", "verdict": "flagged", "note": "parallel p1"})
    chk("C430 duplicate pass1 then clean pass2 ok", critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"].append({"pass": 2, "by": "TestB", "side": "noema", "verdict": "flagged", "note": "later flag"})
    chk("C430 flagged after clean same pass refused by gate", not critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"][1]["side"] = "ravi"
    chk("C430 minting-side distinct-stream pass2 ok by gate (single-lead)", critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"][0]["pass"] = 3
    chk("C430 passes 2+3 no pass1 refused by gate", not critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"][1].update(verdict="fixed", fixes=[])
    chk("C430 fixed-no-fixes refused by gate", not critique_ok(_f))
    _f = _cp2.deepcopy(_g); _f["critique"][1]["note"] = "  "
    chk("C430 empty-note pass refused by gate", not critique_ok(_f))
    _f = _cp2.deepcopy(_g); del _f["critique"][1]["side"]
    chk("C430 pass2 unknown side distinct-stream ok by gate (single-lead)", critique_ok(_f))
    for _args, _nm in (((1, "Other", "again"), "C430 re-recorded pass1 refused"),
                       ((4, "Reviews-2", "  "), "C430 empty note refused at record")):
        try:
            record("X", _args[0], _args[1], _args[2], path=p, by_side="noema"); chk(_nm, False)
        except SystemExit:
            chk(_nm, True)
    try:
        record("X", 4, "Reviews-2", "fixed it", verdict="fixed", path=p, by_side="noema")
        chk("C430 fixed-no-fix refused at record", False)
    except SystemExit:
        chk("C430 fixed-no-fix refused at record", True)
    # C12 plants: stale remint objective round vs instance id (A-247)
    _o = {"type_id": "PDF-SEGMENT", "lifecycle": "PENDING", "run_kind": "test", "type_version": 16}
    a = audit("PDF-SEGMENT-U12-noema-REG7", dict(_o, objective="REGRESSION round REG5 (graduated re-test) " + "x" * 50), {}, {"PDF-SEGMENT": 16})
    chk("C12 stale REG objective flagged", any(c == "C12" for c, *_ in a))
    a = audit("PDF-SEGMENT-U12-noema-REG7", dict(_o, objective="REGRESSION round REG7 (graduated re-test; REG5 pair invalidated) " + "x" * 50), {}, {"PDF-SEGMENT": 16})
    chk("C12 true round + history mention clean", not any(c == "C12" for c, *_ in a))
    a = audit("PDF-FRESH-CHECK-U6-ravi-R10", dict(_o, type_id="PDF-FRESH-CHECK", type_version=12,
              objective="PDF-FRESH-CHECK v11 round 9 (remint at v12) " + "x" * 50), {}, {"PDF-FRESH-CHECK": 12})
    chk("C12 bare-digit stale round flagged", any(c == "C12" for c, *_ in a))
    a = audit("OPS-LANE-RESPOND-ravi-R2-R", dict(_o, type_id="OPS-LANE-RESPOND", type_version=15,
              objective="Test round R2 OPS-LANE-RESPOND v14 " + "x" * 50), {}, {"OPS-LANE-RESPOND": 15})
    chk("C12 remint -R suffix match clean", not any(c == "C12" for c, *_ in a))
    # C2 plants: cancelled producer is dead input too (queueR400)
    _d = {"type_id": "PDF-ASSEMBLE", "lifecycle": "PENDING", "run_kind": "test",
          "caption_font": V44_FONT, "type_version": 14, "objective": "x" * 50,
          "depends_on_instances": ["PDF-SEG-DRAFT-U6-ravi-REG5"]}
    a = audit("PDF-ASSEMBLE-U6-ravi-REG5", _d,
              {"PDF-SEG-DRAFT-U6-ravi-REG5": {"lifecycle": "CANCELLED"}}, {"PDF-ASSEMBLE": 14})
    chk("C2 cancelled producer flagged", any(c == "C2" for c, *_ in a))
    a = audit("PDF-ASSEMBLE-U6-ravi-REG5", _d,
              {"PDF-SEG-DRAFT-U6-ravi-REG5": {"lifecycle": "DONE"}}, {"PDF-ASSEMBLE": 14})
    chk("C2 done producer clean", not any(c == "C2" for c, *_ in a))
    # C14 plants: test round must not accept output into production (queueR401)
    _a = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "PENDING", "run_kind": "test",
          "type_version": 12, "objective": "x" * 50}
    a = audit("F-ravi-R1", dict(_a, accept_output=True), {}, {"PDF-FRESH-CHECK": 12})
    chk("C14 test accept_output true flagged", any(c == "C14" for c, *_ in a))
    a = audit("F-ravi-R1", dict(_a, accept_output="true"), {}, {"PDF-FRESH-CHECK": 12})
    chk("C14 test accept_output string true flagged", any(c == "C14" for c, *_ in a))
    a = audit("F-ravi-R1", dict(_a, accept_output=False), {}, {"PDF-FRESH-CHECK": 12})
    chk("C14 test accept_output false clean", not any(c == "C14" for c, *_ in a))
    a = audit("F-ravi-R1", dict(_a, run_kind="production", accept_output=True), {}, {"PDF-FRESH-CHECK": 12})
    chk("C14 production accept_output true clean", not any(c == "C14" for c, *_ in a))
    # C15 plants: identity fields vs instance id (queueR402)
    _i = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "PENDING", "run_kind": "test", "side": "noema",
          "instance_id": "PDF-FRESH-CHECK-U6-noema-R10", "type_version": 12, "objective": "x" * 50}
    _ic = {"PDF-FRESH-CHECK-U6-ravi-R10": dict(_i, side="ravi", instance_id="PDF-FRESH-CHECK-U6-ravi-R10")}
    def _c15(mut):
        return any(c == "C15" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10", dict(_i, **mut), _ic, {"PDF-FRESH-CHECK": 12}))
    chk("C15 consistent identity clean", not _c15({}))
    chk("C15 side mismatch flagged", _c15({"side": "ravi"}))
    chk("C15 cloned instance_id flagged", _c15({"instance_id": "PDF-FRESH-CHECK-U6-ravi-R10"}))
    chk("C15 run_kind missing flagged", _c15({"run_kind": ""}))
    chk("C15 run_kind typo flagged", _c15({"run_kind": "tset"}))
    chk("C15 production identity clean", not _c15({"run_kind": "production"}))
    # C15 sweep plant: bogus run_kind enters open_rounds, explicit production stays out
    with tempfile.TemporaryDirectory() as _td:
        for _nm, _rk in (("PDF-FRESH-CHECK-U6-noema-R10", "test"),
                         ("PDF-FRESH-CHECK-U7-noema-R10", "tset"),
                         ("PDF-FRESH-CHECK-U8-noema-R10", "production")):
            open(os.path.join(_td, _nm + ".md"), "w").write(
                f"---\ntype_id: PDF-FRESH-CHECK\nlifecycle: PENDING\nrun_kind: {_rk}\n---\nbody\n")
        _old_inst = globals()["INST"]; globals()["INST"] = _td
        try:
            _swept = {i for i, _ in open_rounds(["PDF-FRESH-CHECK"])}
        finally:
            globals()["INST"] = _old_inst
    chk("C15 sweep catches bogus run_kind, skips production",
        _swept == {"PDF-FRESH-CHECK-U6-noema-R10", "PDF-FRESH-CHECK-U7-noema-R10"})
    # C16 plants: empty source/target contract (queueR404)
    _c16base = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "PENDING", "run_kind": "test",
                "type_version": 12, "version": 12, "side": "noema",
                "instance_id": "PDF-FRESH-CHECK-U6-noema-R10", "objective": "x" * 60,
                "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": "a" * 40}],
                "target_files": ["plans/job_instances/PDF-FRESH-CHECK-U6-noema-R10.md"]}
    _c16pair = dict(_c16base, side="ravi", instance_id="PDF-FRESH-CHECK-U6-ravi-R10",
                    target_files=["plans/job_instances/PDF-FRESH-CHECK-U6-ravi-R10.md"])
    _c16cache = {"PDF-FRESH-CHECK-U6-ravi-R10": _c16pair}
    def _c16(mut):
        return any(c == "C16" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c16base, **mut), _c16cache, {"PDF-FRESH-CHECK": 12}))
    chk("C16 full contract clean", not _c16({}))
    chk("C16 empty source flagged", _c16({"source": []}))
    chk("C16 blank source entries flagged", _c16({"source": ["", {"sha": "a" * 40}]}))
    chk("C16 empty target_files flagged", _c16({"target_files": []}))
    chk("C16 production empty contract clean", not _c16({"run_kind": "production", "source": [], "target_files": []}))
    # C17 plants: target naming a foreign instance (queueR405, R403 shape)
    _c17base = {"type_id": "OPS-LANE-RESPOND", "lifecycle": "PENDING", "run_kind": "test",
                "type_version": 15, "version": 15, "side": "ravi",
                "instance_id": "OPS-LANE-RESPOND-ravi-R2-R", "objective": "x" * 60,
                "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": "a" * 40}],
                "target_files": ["plans/job_instances/OPS-LANE-RESPOND-ravi-R2-R.md"]}
    def _c17(mut):
        return any(c == "C17" for c, *_ in audit("OPS-LANE-RESPOND-ravi-R2-R",
                   dict(_c17base, **mut), {}, {"OPS-LANE-RESPOND": 15}))
    chk("C17 own instance target clean", not _c17({}))
    chk("C17 predecessor instance target flagged",
        _c17({"target_files": ["plans/job_instances/OPS-LANE-RESPOND-ravi-R2.md"]}))
    chk("C17 foreign instance dir may_create flagged",
        _c17({"may_create_paths": ["plans/job_instances/OPS-LANE-RESPOND-noema-R2-R/report.md"]}))
    chk("C17 foreign .files dir target flagged",
        _c17({"target_files": ["plans/job_instances/OPS-LANE-RESPOND-ravi-R2.files/panel_ids.txt"]}))
    chk("C17 shared unit-dir target clean (C13 owns)",
        not _c17({"target_files": ["plans/context/units/unit-06/STAMPS.md"]}))
    chk("C17 production foreign target clean",
        not _c17({"run_kind": "production",
                  "target_files": ["plans/job_instances/OPS-LANE-RESPOND-ravi-R2.md"]}))
    # C18 plants: self/cyclic dependency flagged, audit must not crash (queueR406)
    _c18base = {"type_id": "PDF-FRESH-CHECK", "lifecycle": "PENDING", "run_kind": "test",
                "type_version": 12, "version": 12, "side": "noema",
                "instance_id": "PDF-FRESH-CHECK-U6-noema-R10", "objective": "x" * 60,
                "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": "a" * 40}],
                "target_files": ["plans/job_instances/PDF-FRESH-CHECK-U6-noema-R10.md"]}
    _c18pair = dict(_c18base, side="ravi", instance_id="PDF-FRESH-CHECK-U6-ravi-R10",
                    target_files=["plans/job_instances/PDF-FRESH-CHECK-U6-ravi-R10.md"])
    def _c18(deps, cache, **mut):
        return any(c == "C18" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, depends_on_instances=deps, **mut),
                   dict({"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair}, **cache),
                   {"PDF-FRESH-CHECK": 12}))
    chk("C18 self-dependency flagged, no crash",
        _c18(["PDF-FRESH-CHECK-U6-noema-R10"],
             {"PDF-FRESH-CHECK-U6-noema-R10": dict(_c18base, depends_on_instances=["PDF-FRESH-CHECK-U6-noema-R10"])}))
    chk("C18 direct cycle flagged, no crash",
        _c18(["PDF-ASSEMBLE-U6-noema-REG3"],
             {"PDF-ASSEMBLE-U6-noema-REG3": {"type_id": "PDF-ASSEMBLE", "lifecycle": "PENDING",
                                             "depends_on_instances": ["PDF-FRESH-CHECK-U6-noema-R10"]}}))
    chk("C18 normal done producer clean",
        not _c18(["PDF-ASSEMBLE-U6-noema-REG3"],
                 {"PDF-ASSEMBLE-U6-noema-REG3": {"type_id": "PDF-ASSEMBLE", "lifecycle": "DONE",
                                                 "depends_on_instances": []}}))
    chk("C18 production self-dependency clean, no crash",
        not _c18(["PDF-FRESH-CHECK-U6-noema-R10"],
                 {"PDF-FRESH-CHECK-U6-noema-R10": dict(_c18base, depends_on_instances=["PDF-FRESH-CHECK-U6-noema-R10"])},
                 run_kind="production"))
    # C19 plants: unknown lifecycle escapes audit + sweep (queueR407)
    def _c19(mut):
        return any(c == "C19" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, **mut), {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C19 known open lifecycle clean", not _c19({}))
    chk("C19 typo lifecycle flagged", _c19({"lifecycle": "PENDNG"}))
    chk("C19 missing lifecycle flagged", _c19({"lifecycle": ""}))
    chk("C19 known terminal lifecycle clean", not _c19({"lifecycle": "DONE"}))
    chk("C19 production typo lifecycle clean", not _c19({"run_kind": "production", "lifecycle": "PENDNG"}))
    with tempfile.TemporaryDirectory() as _td:
        for _nm, _lc in (("PDF-FRESH-CHECK-U6-noema-R10", "PENDING"),
                         ("PDF-FRESH-CHECK-U7-noema-R10", "PENDNG"),
                         ("PDF-FRESH-CHECK-U8-noema-R10", "DONE")):
            open(os.path.join(_td, _nm + ".md"), "w").write(
                f"---\ntype_id: PDF-FRESH-CHECK\nlifecycle: {_lc}\nrun_kind: test\n---\nbody\n")
        _old_inst = globals()["INST"]; globals()["INST"] = _td
        try:
            _swept19 = {i for i, _ in open_rounds(["PDF-FRESH-CHECK"])}
        finally:
            globals()["INST"] = _old_inst
    chk("C19 sweep catches typo lifecycle, skips DONE",
        _swept19 == {"PDF-FRESH-CHECK-U6-noema-R10", "PDF-FRESH-CHECK-U7-noema-R10"})
    # C20 plants: version pin present/parseable/not future (queueR408)
    def _c20(mut):
        return any(c == "C20" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, **mut), {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C20 current pin + embedded clean", not _c20({}))
    chk("C20 missing type_version flagged", _c20({"type_version": ""}))
    chk("C20 garbage type_version flagged", _c20({"type_version": "v12"}))
    chk("C20 zero type_version flagged", _c20({"type_version": 0, "version": 0}))
    chk("C20 future type_version flagged", _c20({"type_version": 99, "version": 99}))
    chk("C20 missing embedded version flagged", _c20({"version": ""}))
    chk("C20 production missing pin clean",
        not _c20({"run_kind": "production", "type_version": "", "version": ""}))
    # C21 plants: sizing bucket + kill clock coherent (queueR409)
    def _c21(mut):
        return any(c == "C21" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, **mut), {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C21 coherent bucket/kill clean", not _c21({"size_bucket": 10, "kill_at_minutes": 20}))
    chk("C21 bucket above 60 flagged", _c21({"size_bucket": 90, "kill_at_minutes": 180}))
    chk("C21 non-bucket size flagged", _c21({"size_bucket": 7, "kill_at_minutes": 14}))
    chk("C21 kill mismatch flagged", _c21({"size_bucket": 10, "kill_at_minutes": 999}))
    chk("C21 missing sizing flagged", _c21({}))
    chk("C21 production bad sizing clean",
        not _c21({"run_kind": "production", "size_bucket": 90, "kill_at_minutes": 999}))
    # C22 plants: estimate present, positive, fits bucket (queueR410)
    def _c22(mut):
        return any(c == "C22" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C22 estimate fits bucket clean", not _c22({"estimated_minutes": 9}))
    chk("C22 estimate equals bucket clean", not _c22({"estimated_minutes": 10}))
    chk("C22 estimate above bucket flagged", _c22({"estimated_minutes": 45}))
    chk("C22 zero estimate flagged", _c22({"estimated_minutes": 0}))
    chk("C22 garbage estimate flagged", _c22({"estimated_minutes": "soon"}))
    chk("C22 missing estimate flagged", _c22({}))
    chk("C22 production bad estimate clean",
        not _c22({"run_kind": "production", "estimated_minutes": 45}))
    # C23 plants: priority present, positive allocation rank (queueR411)
    def _c23(mut):
        return any(c == "C23" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C23 positive priority clean", not _c23({"priority": 17}))
    chk("C23 missing priority flagged", _c23({}))
    chk("C23 zero priority flagged", _c23({"priority": 0}))
    chk("C23 negative priority flagged", _c23({"priority": -5}))
    chk("C23 garbage priority flagged", _c23({"priority": "soon"}))
    chk("C23 bool priority flagged", _c23({"priority": True}))
    chk("C23 production missing priority clean",
        not _c23({"run_kind": "production"}))
    # C24 plants: deliverables present, each with a proof check (queueR412)
    def _c24(mut):
        return any(c == "C24" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    _dv = [{"kind": "gate", "path": "plans/job_instances/PDF-FRESH-CHECK-U6-noema-R10.md",
            "check": "python3 plans/core/jobs/pdf_fresh_check.py blind x"}]
    chk("C24 deliverable with check clean", not _c24({"deliverables": _dv}))
    chk("C24 missing deliverables flagged", _c24({}))
    chk("C24 empty deliverables flagged", _c24({"deliverables": []}))
    chk("C24 deliverable no check flagged",
        _c24({"deliverables": [{"kind": "file", "path": "x.md"}]}))
    chk("C24 deliverable blank check flagged",
        _c24({"deliverables": [{"kind": "file", "path": "x.md", "check": "  "}]}))
    chk("C24 second deliverable unchecked flagged",
        _c24({"deliverables": _dv + [{"kind": "file", "path": "y.md"}]}))
    chk("C24 production missing deliverables clean",
        not _c24({"run_kind": "production"}))
    # C25 plants: default_lane/side_chats name roles, never team lanes (queueR413)
    def _c25(mut):
        return any(c == "C25" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C25 valid role contract clean",
        not _c25({"default_lane": "reviewer", "side_chats": ["reviewer"]}))
    chk("C25 missing role contract flagged", _c25({}))
    chk("C25 empty side_chats flagged",
        _c25({"default_lane": "reviewer", "side_chats": []}))
    chk("C25 team lane name flagged",
        _c25({"default_lane": "Reviews", "side_chats": ["Reviews"]}))
    chk("C25 default role not allowed flagged",
        _c25({"default_lane": "builder", "side_chats": ["reviewer"]}))
    chk("C25 unknown side role flagged",
        _c25({"default_lane": "reviewer", "side_chats": ["reviewer", "wizard"]}))
    chk("C25 production missing role contract clean",
        not _c25({"run_kind": "production"}))
    # C26 plants: standards_groups name whole groups only (queueR414)
    def _c26(mut):
        return any(c == "C26" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"], **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C26 whole groups clean",
        not _c26({"standards_groups": ["transcript", "visual", "structure"]}))
    chk("C26 explicit empty groups clean", not _c26({"standards_groups": []}))
    chk("C26 missing standards_groups flagged", _c26({}))
    chk("C26 typo group flagged",
        _c26({"standards_groups": ["transcript", "visaul"]}))
    chk("C26 bare string flagged", _c26({"standards_groups": "visual"}))
    chk("C26 per-standard id flagged", _c26({"standards_groups": ["V44"]}))
    chk("C26 duplicate group flagged",
        _c26({"standards_groups": ["visual", "visual"]}))
    chk("C26 production missing groups clean",
        not _c26({"run_kind": "production"}))
    # C27 plants: compartment + info_flow name the write layer (queueR415)
    def _c27(mut):
        return any(c == "C27" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C27 unit/review layer clean",
        not _c27({"compartment": "unit", "info_flow": "review"}))
    chk("C27 none/ops layer clean",
        not _c27({"compartment": "none", "info_flow": "ops"}))
    chk("C27 missing compartment + info_flow flagged", _c27({}))
    chk("C27 typo compartment flagged",
        _c27({"compartment": "segmnt", "info_flow": "review"}))
    chk("C27 invented info_flow flagged",
        _c27({"compartment": "unit", "info_flow": "pdf-to-live"}))
    chk("C27 production missing layer clean",
        not _c27({"run_kind": "production"}))
    # C28 plants: reviewer is the non-maker, never the maker (queueR416)
    def _c28(mut):
        return any(c == "C28" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C28 non-maker reviewer clean", not _c28({"reviewer": "non-maker"}))
    chk("C28 missing reviewer flagged", _c28({}))
    chk("C28 maker reviewer flagged", _c28({"reviewer": "maker"}))
    chk("C28 self reviewer flagged", _c28({"reviewer": "self"}))
    chk("C28 production missing reviewer clean",
        not _c28({"run_kind": "production"}))
    # C29 plants: kind/children shape coherent (queueR417)
    def _c29(mut):
        return any(c == "C29" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker",
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C29 atomic no children clean", not _c29({"kind": "atomic", "children": []}))
    chk("C29 composite with children clean", not _c29({"kind": "composite", "children": ["PDF-SEGMENT"]}))
    chk("C29 missing kind flagged", _c29({"children": []}))
    chk("C29 composite no children flagged", _c29({"kind": "composite", "children": []}))
    chk("C29 atomic with children flagged", _c29({"kind": "atomic", "children": ["PDF-SEGMENT"]}))
    chk("C29 invented kind flagged", _c29({"kind": "frame", "children": []}))
    chk("C29 production missing kind clean",
        not _c29({"run_kind": "production"}))
    # C30 plants: owner + film_or_system enums present (queueR418)
    def _c30(mut):
        return any(c == "C30" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C30 lane/film clean", not _c30({"owner": "lane", "film_or_system": "film"}))
    chk("C30 main/system clean", not _c30({"owner": "main", "film_or_system": "system"}))
    chk("C30 missing owner + credit flagged", _c30({}))
    chk("C30 invented owner flagged",
        _c30({"owner": "everyone", "film_or_system": "film"}))
    chk("C30 invented credit flagged",
        _c30({"owner": "lane", "film_or_system": "both"}))
    chk("C30 production missing owner/credit clean",
        not _c30({"run_kind": "production"}))
    # C31 plants: group/status enums present, retired flagged (queueR419)
    def _c31(mut):
        return any(c == "C31" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C31 pdf/draft clean", not _c31({"group": "pdf", "status": "draft-for-review"}))
    chk("C31 ops/agreed clean", not _c31({"group": "ops", "status": "agreed"}))
    chk("C31 missing group + status flagged", _c31({}))
    chk("C31 invented group flagged",
        _c31({"group": "misc", "status": "agreed"}))
    chk("C31 retired status flagged",
        _c31({"group": "pdf", "status": "retired"}))
    chk("C31 production missing group/status clean",
        not _c31({"run_kind": "production"}))
    # C32 plants: hadi_verdict bool present (queueR420)
    def _c32(mut):
        return any(c == "C32" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C32 hadi_verdict false clean", not _c32({"hadi_verdict": False}))
    chk("C32 hadi_verdict true clean", not _c32({"hadi_verdict": True}))
    chk("C32 missing hadi_verdict flagged", _c32({}))
    chk("C32 string hadi_verdict flagged", _c32({"hadi_verdict": "true"}))
    chk("C32 numeric hadi_verdict flagged", _c32({"hadi_verdict": 1}))
    chk("C32 production missing hadi_verdict clean",
        not _c32({"run_kind": "production"}))
    # C33 plants: pick-edge trio present as strings (queueR421)
    _pick = {"ready_when": "unit PDF at pinned sha",
             "pick_when": "lifecycle CLAIMABLE, sources present at sha",
             "do_not_pick_when": "a fresh check for this sha exists"}
    def _c33(mut):
        return any(c == "C33" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C33 pick trio clean", not _c33(dict(_pick)))
    chk("C33 missing pick trio flagged", _c33({}))
    chk("C33 empty ready_when flagged",
        _c33(dict(_pick, ready_when="  ")))
    chk("C33 list pick_when flagged",
        _c33(dict(_pick, pick_when=["CLAIMABLE"])))
    chk("C33 numeric do_not_pick_when flagged",
        _c33(dict(_pick, do_not_pick_when=123)))
    chk("C33 production missing pick trio clean",
        not _c33({"run_kind": "production"}))
    # C34 plants: input/output/review edges present (queueR422)
    _io = {"inputs": ["unit PDF at pinned sha"],
           "output": "fresh-check verdict naming stale or current",
           "review_method": "sample 5 claims from the report"}
    def _c34(mut):
        return any(c == "C34" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, **dict(_pick), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C34 io/review trio clean", not _c34(dict(_io)))
    chk("C34 missing io/review trio flagged", _c34({}))
    chk("C34 empty inputs flagged", _c34(dict(_io, inputs=[])))
    chk("C34 string inputs flagged", _c34(dict(_io, inputs="unit PDF")))
    chk("C34 empty output flagged", _c34(dict(_io, output="  ")))
    chk("C34 list review_method flagged",
        _c34(dict(_io, review_method=["sample 5"])))
    chk("C34 production missing io/review trio clean",
        not _c34({"run_kind": "production"}))
    # C35 plants: subgroup/filter_tags/skills_to_load present (queueR423)
    _shelf = {"subgroup": "pdf-80-path",
              "filter_tags": ["pdf", "review", "fresh", "atomic"],
              "skills_to_load": []}
    def _c35(mut):
        return any(c == "C35" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, **dict(_pick), **dict(_io), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C35 shelf/routing trio clean", not _c35(dict(_shelf)))
    chk("C35 missing shelf/routing trio flagged", _c35({}))
    chk("C35 empty subgroup flagged",
        _c35(dict(_shelf, subgroup="  ")))
    chk("C35 string filter_tags flagged",
        _c35(dict(_shelf, filter_tags="pdf")))
    chk("C35 numeric skills_to_load entry flagged",
        _c35(dict(_shelf, skills_to_load=[123])))
    chk("C35 empty tag/skill lists clean",
        not _c35(dict(_shelf, filter_tags=[], skills_to_load=[])))
    chk("C35 production missing shelf/routing trio clean",
        not _c35({"run_kind": "production"}))
    # C36 plants: git_schema override dict present (queueR424)
    def _c36(mut):
        return any(c == "C36" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, **dict(_pick), **dict(_io),
                        **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C36 empty git_schema clean", not _c36({"git_schema": {}}))
    chk("C36 override git_schema clean",
        not _c36({"git_schema": {"submit": {"commits": ["job_file"]}}}))
    chk("C36 alias git_schema_override clean",
        not _c36({"git_schema_override": {}}))
    chk("C36 missing git_schema flagged", _c36({}))
    chk("C36 string git_schema flagged", _c36({"git_schema": "default"}))
    chk("C36 invented override key flagged",
        _c36({"git_schema": {"cliam": {}}}))
    chk("C36 production missing git_schema clean",
        not _c36({"run_kind": "production"}))
    # C37 plants: scope dict shape present (watchdog0758)
    def _c37(mut):
        return any(c == "C37" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, **dict(_pick), **dict(_io),
                        **dict(_shelf), git_schema={}, **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    _scope = {"video": "section-zero", "unit": "unit-11",
              "segment": "", "scene": "", "beat": ""}
    chk("C37 scope dict clean", not _c37({"scope": dict(_scope)}))
    chk("C37 missing scope flagged", _c37({}))
    chk("C37 string scope flagged", _c37({"scope": "unit-11"}))
    chk("C37 list scope flagged", _c37({"scope": ["unit-11"]}))
    chk("C37 numeric unit flagged",
        _c37({"scope": dict(_scope, unit=11)}))
    chk("C37 invented panel key flagged",
        _c37({"scope": dict(_scope, panel="p1")}))
    chk("C37 production missing scope clean",
        not _c37({"run_kind": "production"}))
    # C38 plants: attempts/held_minutes counters present (queueR425)
    def _c38(mut):
        return any(c == "C38" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        **dict(_pick), **dict(_io), **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C38 honest counters clean",
        not _c38({"attempts": 0, "held_minutes": 0}))
    chk("C38 counted counters clean",
        not _c38({"attempts": 2, "held_minutes": 15}))
    chk("C38 missing counters flagged", _c38({}))
    chk("C38 string counters flagged",
        _c38({"attempts": "0", "held_minutes": "0"}))
    chk("C38 negative counters flagged",
        _c38({"attempts": -1, "held_minutes": -5}))
    chk("C38 float counters flagged",
        _c38({"attempts": 0.5, "held_minutes": 1.5}))
    chk("C38 bool counters flagged",
        _c38({"attempts": True, "held_minutes": False}))
    chk("C38 production missing counters clean",
        not _c38({"run_kind": "production"}))
    # C39 plants: target_paths pointer list present (watchdog0803)
    def _c39(mut):
        return any(c == "C39" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0,
                        **dict(_pick), **dict(_io), **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C39 empty target_paths clean", not _c39({"target_paths": []}))
    chk("C39 pointer target_paths clean",
        not _c39({"target_paths": ["/panels", "/pdf_sha"]}))
    chk("C39 missing target_paths flagged", _c39({}))
    chk("C39 string target_paths flagged", _c39({"target_paths": "/panels"}))
    chk("C39 dict target_paths flagged",
        _c39({"target_paths": {"/panels": 1}}))
    chk("C39 numeric entry flagged", _c39({"target_paths": [7]}))
    chk("C39 empty entry flagged", _c39({"target_paths": ["  "]}))
    chk("C39 production missing target_paths clean",
        not _c39({"run_kind": "production"}))
    # C40 plants: may_create_paths create list present (watchdog0813)
    def _c40(mut):
        return any(c == "C40" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        **dict(_pick), **dict(_io), **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C40 empty may_create_paths clean", not _c40({"may_create_paths": []}))
    chk("C40 path may_create_paths clean",
        not _c40({"may_create_paths": ["plans/x.md", "/panels"]}))
    chk("C40 dict-path may_create_paths clean",
        not _c40({"may_create_paths": [{"path": "plans/x.md"}]}))
    chk("C40 missing may_create_paths flagged", _c40({}))
    chk("C40 string may_create_paths flagged",
        _c40({"may_create_paths": "plans/x.md"}))
    chk("C40 numeric entry flagged", _c40({"may_create_paths": [7]}))
    chk("C40 empty entry flagged", _c40({"may_create_paths": ["  "]}))
    chk("C40 dict without path flagged", _c40({"may_create_paths": [{}]}))
    chk("C40 production missing may_create_paths clean",
        not _c40({"run_kind": "production"}))
    # C41 plants: lineage/deadline shapes present (queueR426)
    def _c41(mut):
        return any(c == "C41" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[], may_create_paths=[],
                        **dict(_pick), **dict(_io), **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C41 honest lineage clean",
        not _c41({"parent_instance": "", "redo_of": "", "deadline": ""}))
    chk("C41 named lineage + ISO deadline clean",
        not _c41({"parent_instance": "UNIT-PDF-U6-noema-R1",
                  "redo_of": "PDF-FRESH-CHECK-U6-noema-R9",
                  "deadline": "2026-12-20T00:00:00+00:00"}))
    chk("C41 missing lineage flagged", _c41({}))
    chk("C41 list parent flagged",
        _c41({"parent_instance": ["UNIT-PDF-U6-noema-R1"],
              "redo_of": "", "deadline": ""}))
    chk("C41 numeric redo flagged",
        _c41({"parent_instance": "", "redo_of": 9, "deadline": ""}))
    chk("C41 self redo flagged",
        _c41({"parent_instance": "",
              "redo_of": "PDF-FRESH-CHECK-U6-noema-R10", "deadline": ""}))
    chk("C41 garbage deadline flagged",
        _c41({"parent_instance": "", "redo_of": "",
              "deadline": "next friday-ish"}))
    chk("C41 numeric deadline flagged",
        _c41({"parent_instance": "", "redo_of": "", "deadline": 20261220}))
    chk("C41 production missing lineage clean",
        not _c41({"run_kind": "production"}))
    # C42 plants: depends_on_instances wait list present (watchdog0822)
    def _c42(mut):
        return any(c == "C42" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="",
                        **dict(_pick), **dict(_io), **dict(_shelf), **mut),
                   {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C42 empty depends_on_instances clean",
        not _c42({"depends_on_instances": []}))
    chk("C42 id depends_on_instances clean",
        not _c42({"depends_on_instances": ["PDF-ASSEMBLE-U6-noema-REG3"]}))
    chk("C42 missing depends_on_instances flagged", _c42({}))
    chk("C42 string depends_on_instances flagged",
        _c42({"depends_on_instances": "PDF-ASSEMBLE-U6-noema-REG3"}))
    chk("C42 dict depends_on_instances flagged",
        _c42({"depends_on_instances": {"a": 1}}))
    chk("C42 numeric entry flagged", _c42({"depends_on_instances": [7]}))
    chk("C42 empty entry flagged", _c42({"depends_on_instances": ["  "]}))
    chk("C42 production missing depends_on_instances clean",
        not _c42({"run_kind": "production"}))
    # C43 plants: claim/run stamps present and parseable (watchdog0828)
    def _c43(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C43" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C43 empty claim stamps clean", not _c43({}))
    chk("C43 filled claim stamps clean",
        not _c43({"claimed_by": "Reviews-0348", "maker_run": "TestB-0104",
                  "claimed_at": "2026-12-17T08:50:10+00:00",
                  "held_since": "2026-12-17T08:52:54+00:00",
                  "done_at": "", "own_minutes": 12}))
    chk("C43 missing claim stamps flagged",
        _c43({"claimed_by": None, "maker_run": None, "claimed_at": None,
              "held_since": None, "done_at": None, "own_minutes": None}))
    chk("C43 numeric claimed_by flagged", _c43({"claimed_by": 7}))
    chk("C43 list maker_run flagged", _c43({"maker_run": ["x"]}))
    chk("C43 garbage claimed_at flagged", _c43({"claimed_at": "yesterday-ish"}))
    chk("C43 numeric held_since flagged", _c43({"held_since": 20261217}))
    chk("C43 garbage done_at flagged", _c43({"done_at": "soon"}))
    chk("C43 string own_minutes flagged", _c43({"own_minutes": "lots"}))
    chk("C43 negative own_minutes flagged", _c43({"own_minutes": -5}))
    chk("C43 production garbage stamps clean",
        not _c43({"run_kind": "production", "claimed_by": 7,
                  "claimed_at": "yesterday-ish", "own_minutes": "lots"}))
    # C44 plants: held/blocker identity present (watchdog0838)
    def _c44(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C44" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C44 empty held_on claimable clean", not _c44({}))
    chk("C44 blocked named held_on clean",
        not _c44({"lifecycle": "BLOCKED",
                  "held_on": "blind check exit 1: chain_makers omits producer"}))
    chk("C44 blocked named owner clean",
        not _c44({"lifecycle": "BLOCKED", "held_on": "PDF-ASSEMBLE-U6-ravi-REG3",
                  "blocker_owner": "ravi"}))
    chk("C44 blocked empty held_on flagged",
        _c44({"lifecycle": "BLOCKED", "held_on": ""}))
    chk("C44 blocked missing held_on flagged",
        _c44({"lifecycle": "BLOCKED", "held_on": None}))
    chk("C44 list held_on flagged", _c44({"held_on": ["x"]}))
    chk("C44 numeric blocker_owner flagged", _c44({"blocker_owner": 7}))
    chk("C44 list blocker_owner flagged", _c44({"blocker_owner": ["ravi"]}))
    chk("C44 production blocked empty held_on clean",
        not _c44({"run_kind": "production", "lifecycle": "BLOCKED",
                  "held_on": "", "blocker_owner": 7}))
    # C45 plants: minting side named (queueR427)
    def _c45(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C45" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C45 minted_by noema clean", not _c45({}))
    chk("C45 writer Ravi fallback clean",
        not _c45({"minted_by": None, "writer": "Ravi"}))
    chk("C45 missing minting side flagged", _c45({"minted_by": None}))
    chk("C45 garbage minted_by flagged", _c45({"minted_by": "someone"}))
    chk("C45 numeric minted_by flagged", _c45({"minted_by": 7}))
    chk("C45 list writer flagged",
        _c45({"minted_by": None, "writer": ["Ravi"]}))
    chk("C45 production missing minting side clean",
        not _c45({"run_kind": "production", "minted_by": None}))
    # C46 plants: source/target shape present (watchdog0843)
    def _c46(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C46" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C46 pinned source + target clean", not _c46({}))
    chk("C46 string @sha source clean",
        not _c46({"source": ["plans/context/STANDARDS.draft.json @" + "a" * 64]}))
    chk("C46 dict target clean",
        not _c46({"target_files": [{"path": "plans/job_instances/PDF-FRESH-CHECK-U6-noema-R10.md"}]}))
    chk("C46 bare string source flagged", _c46({"source": "plans/x.pdf"}))
    chk("C46 source dict no sha flagged", _c46({"source": [{"path": "plans/x.pdf"}]}))
    chk("C46 source bare path entry flagged", _c46({"source": ["plans/x.pdf"]}))
    chk("C46 source numeric entry flagged", _c46({"source": [123]}))
    chk("C46 source short sha flagged",
        _c46({"source": [{"path": "plans/x.pdf", "sha": "abc123"}]}))
    chk("C46 bare string target_files flagged", _c46({"target_files": "plans/x.md"}))
    chk("C46 numeric target entry flagged", _c46({"target_files": [123]}))
    chk("C46 target dict no path flagged", _c46({"target_files": [{"sha": "abc"}]}))
    chk("C46 production unpinned source clean",
        not _c46({"run_kind": "production", "source": "plans/x.pdf",
                  "target_files": "plans/x.md"}))
    # C47 plants: title/instance_fill present (watchdog0848)
    def _c47(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", title="Score one exact PDF sha",
                        instance_fill=["scope.unit"],
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C47" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C47 title + fill clean", not _c47({}))
    chk("C47 empty fill list clean", not _c47({"instance_fill": []}))
    chk("C47 missing title flagged", _c47({"title": None}))
    chk("C47 empty title flagged", _c47({"title": "  "}))
    chk("C47 list title flagged", _c47({"title": ["x"]}))
    chk("C47 missing instance_fill flagged", _c47({"instance_fill": None}))
    chk("C47 string instance_fill flagged", _c47({"instance_fill": "scope.unit"}))
    chk("C47 numeric fill entry flagged", _c47({"instance_fill": [7]}))
    chk("C47 production missing title clean",
        not _c47({"run_kind": "production", "title": None,
                  "instance_fill": None}))
    # C48 plants: critique trail shape readable (queueR428)
    def _c48(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C48" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    _p1 = {"pass": 1, "by": "Noema", "side": "noema", "verdict": "clean", "note": "p1"}
    chk("C48 empty critique clean", not _c48({}))
    chk("C48 honest pass clean", not _c48({"critique": [_p1]}))
    chk("C48 string critique flagged", _c48({"critique": "clean"}))
    chk("C48 string entry flagged", _c48({"critique": ["pass1 clean"]}))
    chk("C48 garbage pass flagged", _c48({"critique": [dict(_p1, **{"pass": "x"})]}))
    chk("C48 bool pass flagged", _c48({"critique": [dict(_p1, **{"pass": True})]}))
    chk("C48 empty note flagged", _c48({"critique": [dict(_p1, note="  ")]}))
    chk("C48 invented verdict flagged", _c48({"critique": [dict(_p1, verdict="ok")]}))
    chk("C48 garbage side flagged", _c48({"critique": [dict(_p1, side="both")]}))
    chk("C48 production string critique clean",
        not _c48({"run_kind": "production", "critique": "clean"}))
    chk("C48 needed garbage pass no crash",
        critique_needed({"run_kind": "test", "critique": [dict(_p1, **{"pass": "x"})]}) == 1)
    # C49 plants: role/lead_inbox routing readable (watchdog0853)
    def _c49(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C49" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C49 routed role+inbox clean", not _c49({}))
    chk("C49 absent role+inbox clean",
        not _c49({"role": None, "lead_inbox": None}))
    chk("C49 team-name role flagged", _c49({"role": "Reviews"}))
    chk("C49 numeric role flagged", _c49({"role": 7}))
    chk("C49 wrong-side inbox flagged", _c49({"lead_inbox": "inbox_ravi"}))
    chk("C49 garbage inbox flagged", _c49({"lead_inbox": "hq"}))
    chk("C49 list inbox flagged", _c49({"lead_inbox": ["inbox_noema"]}))
    chk("C49 production garbage role clean",
        not _c49({"run_kind": "production", "role": "Reviews",
                  "lead_inbox": "hq"}))
    # C50 plants: history trail readable (watchdog0903)
    def _c50(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        history=["2026-12-17T07:30:00+00:00 PLANNED->PENDING minted"],
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C50" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C50 string-list history clean", not _c50({}))
    chk("C50 absent history clean", not _c50({"history": None}))
    chk("C50 empty history clean", not _c50({"history": []}))
    chk("C50 string history flagged", _c50({"history": "minted"}))
    chk("C50 dict history flagged", _c50({"history": {}}))
    chk("C50 numeric entry flagged", _c50({"history": [7]}))
    chk("C50 empty entry flagged", _c50({"history": ["  "]}))
    chk("C50 production string history clean",
        not _c50({"run_kind": "production", "history": "minted"}))
    # C51 plants: skill pin pair readable (queueR429)
    def _c51(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        skill_path="plans/job_types/_skills/PDF-FRESH-CHECK.skill.md",
                        skill_sha="f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C51" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C51 pinned pair clean", not _c51({}))
    # TLDR-2145c plants: absent pin on a type WITH a convention skill
    # flags (REG12 shape); a well-formed but wrong-value pin flags
    # (file-bytes hash instead of injected-body hash, REG10 shape).
    chk("C51 absent pair flagged (convention skill exists)",
        _c51({"skill_path": None, "skill_sha": None}))
    chk("C51 wrong-value pin flagged", _c51({"skill_sha": "0" * 64}))
    chk("C51 production absent pin clean",
        not _c51({"run_kind": "production",
                  "skill_path": None, "skill_sha": None}))
    chk("C51 path-only flagged", _c51({"skill_sha": None}))
    chk("C51 sha-only flagged", _c51({"skill_path": None}))
    chk("C51 garbage sha flagged", _c51({"skill_sha": "xyz"}))
    chk("C51 numeric path flagged", _c51({"skill_path": 7}))
    chk("C51 list sha flagged", _c51({"skill_sha": ["a"]}))
    chk("C51 empty path flagged", _c51({"skill_path": "  "}))
    chk("C51 production garbage pin clean",
        not _c51({"run_kind": "production", "skill_sha": "xyz"}))
    # C52 plants: authorship readable, no self-review (queueR430)
    def _c52(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        written_by="Ravi", reviewed_by="",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C52" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C52 honest authorship clean", not _c52({}))
    chk("C52 absent pair clean",
        not _c52({"written_by": None, "reviewed_by": None}))
    chk("C52 cross-reviewed clean", not _c52({"reviewed_by": "Noema"}))
    chk("C52 numeric written_by flagged", _c52({"written_by": 7}))
    chk("C52 empty written_by flagged", _c52({"written_by": "  "}))
    chk("C52 list reviewed_by flagged", _c52({"reviewed_by": ["Noema"]}))
    chk("C52 self-review flagged", _c52({"reviewed_by": "Ravi"}))
    chk("C52 case self-review flagged",
        _c52({"written_by": "ravi", "reviewed_by": "Ravi"}))
    chk("C52 production self-review clean",
        not _c52({"run_kind": "production", "reviewed_by": "Ravi"}))
    # C53 plants: input/style/skill identity (watchdog0958)
    def _c53(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        input_sha="1" * 40,
                        skill_path="plans/job_types/_skills/PDF-FRESH-CHECK.skill.md",
                        skill_sha="f" * 64, style_sha="a" * 64,
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C53" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C53 honest identity clean", not _c53({}))
    chk("C53 absent style/skill clean",
        not _c53({"style_sha": None, "skill_path": None, "skill_sha": None}))
    chk("C53 missing input_sha flagged", _c53({"input_sha": None}))
    chk("C53 garbage input_sha flagged", _c53({"input_sha": "not-a-sha"}))
    chk("C53 numeric input_sha flagged", _c53({"input_sha": 7}))
    chk("C53 foreign skill_path flagged",
        _c53({"skill_path": "plans/job_types/_skills/WRONG.skill.md"}))
    chk("C53 garbage style_sha flagged", _c53({"style_sha": "zz"}))
    chk("C53 production garbage identity clean",
        not _c53({"run_kind": "production", "input_sha": "zz"}))
    # C54 plants: embedded resolve-pin pairs (watchdog1003)
    def _c54(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        input_sha="1" * 40,
                        pdf="plans/job_instances/X/unit-06.pdf",
                        sha="b" * 64,
                        pdf_file="plans/job_instances/X/unit-06.pdf",
                        pdf_sha256="c" * 64,
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C54" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C54 whole embedded pairs clean", not _c54({}))
    chk("C54 absent pairs clean",
        not _c54({"pdf": None, "sha": None,
                  "pdf_file": None, "pdf_sha256": None}))
    chk("C54 pdf without sha flagged", _c54({"sha": None}))
    chk("C54 garbage sha flagged", _c54({"sha": "zz"}))
    chk("C54 numeric pdf flagged", _c54({"pdf": 7}))
    chk("C54 sha without pdf flagged", _c54({"pdf": None}))
    chk("C54 garbage pdf_sha256 flagged",
        _c54({"pdf_sha256": "not-a-sha"}))
    chk("C54 transcript_sha without transcript flagged",
        _c54({"transcript_sha": "d" * 64}))
    chk("C54 production garbage pair clean",
        not _c54({"run_kind": "production", "sha": "zz"}))
    # C55 plants: graduated mark whole pair (queueR431)
    def _c53(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", claimed_at="",
                        held_since="", done_at="", own_minutes="",
                        held_on="", minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        written_by="Ravi", reviewed_by="",
                        graduated_version=12,
                        graduated_at="2026-12-16T07:08:08+00:00",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C55" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C55 honest graduated mark clean", not _c53({}))
    chk("C55 absent pair clean",
        not _c53({"graduated_version": None, "graduated_at": None}))
    chk("C55 half version flagged", _c53({"graduated_at": None}))
    chk("C55 half at flagged", _c53({"graduated_version": None}))
    chk("C55 string version flagged", _c53({"graduated_version": "12"}))
    chk("C55 zero version flagged", _c53({"graduated_version": 0}))
    chk("C55 bool version flagged", _c53({"graduated_version": True}))
    chk("C55 future version flagged", _c53({"graduated_version": 99}))
    chk("C55 garbage at flagged", _c53({"graduated_at": "yesterday"}))
    chk("C55 production garbage mark clean",
        not _c53({"run_kind": "production", "graduated_version": "x"}))
    # C57 plants: round-clock order (watchdog1053)
    def _c57f(mut):
        _fm = dict(_c18base, size_bucket=10, kill_at_minutes=20,
                        estimated_minutes=9, priority=17,
                        deliverables=_dv, default_lane="reviewer",
                        side_chats=["reviewer"],
                        standards_groups=["transcript", "visual", "structure"],
                        compartment="unit", info_flow="review",
                        reviewer="non-maker", kind="atomic", children=[],
                        owner="lane", film_or_system="film",
                        group="pdf", status="draft-for-review",
                        hadi_verdict=False, git_schema={},
                        scope={"video": "section-zero", "unit": "unit-06",
                               "segment": "", "scene": "", "beat": ""},
                        attempts=0, held_minutes=0, target_paths=[],
                        may_create_paths=[], parent_instance="", redo_of="",
                        deadline="", depends_on_instances=[],
                        claimed_by="", maker_run="", held_on="",
                        minted_by="noema", critique=[],
                        role="reviewer", lead_inbox="inbox_noema",
                        written_by="Ravi", reviewed_by="",
                        claimed_at="2026-12-17T10:00:00+00:00",
                        held_since="2026-12-17T10:05:00+00:00",
                        done_at="", own_minutes="",
                        **dict(_pick), **dict(_io), **dict(_shelf))
        _fm.update(mut)
        return any(c == "C57" for c, *_ in audit("PDF-FRESH-CHECK-U6-noema-R10",
                   _fm, {"PDF-FRESH-CHECK-U6-ravi-R10": _c18pair},
                   {"PDF-FRESH-CHECK": 12}))
    chk("C57 honest clock order clean", not _c57f({}))
    chk("C57 empty stamps clean",
        not _c57f({"claimed_at": "", "held_since": "", "done_at": ""}))
    chk("C57 done before claimed flagged",
        _c57f({"held_since": "", "done_at": "2026-12-17T09:00:00+00:00"}))
    chk("C57 held before claimed flagged",
        _c57f({"held_since": "2026-12-17T09:00:00+00:00"}))
    chk("C57 done before held flagged",
        _c57f({"done_at": "2026-12-17T10:02:00+00:00"}))
    chk("C57 future claimed flagged",
        _c57f({"claimed_at": "2999-01-01T00:00:00+00:00", "held_since": ""}))
    chk("C57 naive honest order clean",
        not _c57f({"claimed_at": "2026-12-17T10:00:00",
                   "held_since": "2026-12-17T10:05:00"}))
    chk("C57 production inverted clean",
        not _c57f({"run_kind": "production", "held_since": "",
                   "done_at": "2026-12-17T09:00:00+00:00"}))
    # ---- GATE4-1415 plants (both ways)
    SELF_PASS_WINDOW_S = 60
    _p1 = {"pass": 1, "by": "mintlive2", "at": "2026-12-17T18:43:51+00:00", "verdict": "clean", "note": "n", "side": "noema"}
    _g = lambda *ps: {"run_kind": "test", "minted_by": "noema", "critique": list(ps)}
    chk("G4 self -p2 same stream refused", not critique_ok(_g(_p1, dict(_p1, **{"pass": 2, "by": "mintlive2-p2", "side": "ravi", "at": "2026-12-17T18:50:00+00:00"}))))
    chk("G4 same-second pass 2 refused", not critique_ok(_g(_p1, {"pass": 2, "by": "Ravi-APPR3", "side": "ravi", "at": "2026-12-17T18:43:51+00:00", "verdict": "clean", "note": "n"})))
    chk("G4 side mislabel refused", not critique_ok(_g(_p1, {"pass": 2, "by": "noema-x", "side": "ravi", "at": "2026-12-17T19:00:00+00:00", "verdict": "clean", "note": "n"})))
    chk("G4 genuine Ravi pass 2 ok", critique_ok(_g(_p1, {"pass": 2, "by": "Ravi-APPR3", "side": "ravi", "at": "2026-12-17T19:01:21+00:00", "verdict": "clean", "note": "n"})))
    chk("G4 lane critic pass 2 ok", critique_ok(_g(_p1, {"pass": 2, "by": "Context-1400", "side": "ravi", "at": "2026-12-17T19:05:00+00:00", "verdict": "clean", "note": "n"})))
    chk("G4 genuine pass 3 rescues a self pass 2", critique_ok(_g(_p1,
        {"pass": 2, "by": "mintlive2-p2", "side": "ravi", "at": "2026-12-17T18:43:51+00:00", "verdict": "clean", "note": "n"},
        {"pass": 3, "by": "Ravi-APPR3", "side": "ravi", "at": "2026-12-17T19:08:00+00:00", "verdict": "clean", "note": "n"})))
    _a = audit("PDF-FRESH-CHECK-U1-noema-R1", dict(_g(_p1, dict(_p1, **{"pass": 2, "by": "mintlive2-p2", "side": "ravi"})), type_id="PDF-FRESH-CHECK", lifecycle="CLAIMABLE"), {}, {})
    chk("G4 C58 flags self pass in audit", any(c == "C58" for c, *_ in _a))
    _a = audit("PDF-FRESH-CHECK-U1-noema-R1", dict(_g(_p1, {"pass": 2, "by": "Ravi-APPR3", "side": "ravi", "at": "2026-12-17T19:01:21+00:00", "verdict": "clean", "note": "n"}), type_id="PDF-FRESH-CHECK", lifecycle="CLAIMABLE"), {}, {})
    chk("G4 C58 silent on genuine pass", not any(c == "C58" for c, *_ in _a))
    _fm2 = {"pass": 1, "by": "mintx", "at": dt.datetime.now(dt.timezone.utc).isoformat(), "verdict": "clean", "note": "n", "side": "noema"}
    chk("G4 may_record refuses pass 2 <60s after pass 1", not may_record(_g(_fm2), 2, "Ravi-z", "ravi")[0])
    chk("G4 may_record refuses same-stream -p2", not may_record(_g(dict(_fm2, at="2026-12-17T10:00:00+00:00")), 2, "mintx-p2", "ravi")[0])
    chk("G4 may_record allows genuine later pass", may_record(_g(dict(_fm2, at="2026-12-17T10:00:00+00:00")), 2, "Ravi-z", "ravi")[0])
    _env0 = os.environ.get("SZ_AUTHOR"); os.environ["SZ_AUTHOR"] = "noema"
    _mr = dict(_g(dict(_fm2, at="2026-12-17T10:00:00+00:00")), minted_by="ravi")
    chk("G4 may_record refuses side label != recording lead", not may_record(dict(_mr, minted_by="noema"), 2, "Context-9", "ravi")[0])
    chk("G4 may_record allows side label == recording lead", may_record(_mr, 2, "Context-9", "noema")[0])
    if _env0 is None: os.environ.pop("SZ_AUTHOR", None)
    else: os.environ["SZ_AUTHOR"] = _env0
    # W4 plants: no pass 1 on file, non-minting pass 2/3 recorded (CAL9 shape)
    _late = {"run_kind": "test", "minted_by": "ravi", "critique": [
        {"pass": 2, "by": "approve-half", "side": "noema", "verdict": "flagged", "note": "n",
         "at": "2026-12-17T18:44:18+00:00"},
        {"pass": 3, "by": "noema-pipeline-x", "side": "noema", "verdict": "clean", "note": "n",
         "at": "2026-12-17T20:27:53+00:00"}]}
    chk("W4 missing pass1 owed first", critique_needed(_late) == 1 and not critique_ok(_late))
    chk("W4 late pass1 minting side allowed", may_record(_late, 1, "ravi-W4", "ravi")[0])
    chk("W4 late pass1 non-minting refused", not may_record(_late, 1, "noema-x", "noema")[0])
    _late2 = dict(_late, critique=_late["critique"] + [
        {"pass": 1, "by": "ravi-W4", "side": "ravi", "verdict": "clean", "note": "n",
         "at": "2026-12-17T21:10:00+00:00"}])
    chk("W4 late pass1 clean opens gate", critique_ok(_late2) and critique_needed(_late2) == 0)
    # font by bytes
    _pdfd = os.path.join(d, "fontplant"); os.makedirs(_pdfd, exist_ok=True)
    _pp = os.path.join(_pdfd, "u.pdf"); open(_pp, "wb").write(b"%PDF")
    _rel = os.path.relpath(_pp, ROOT)
    _ff = lambda fonts: dict(run_kind="test", type_id="PDF-LEGIBILITY", lifecycle="CLAIMABLE", minted_by="ravi", pdf_file=_rel, critique=[])
    FONTS_OF = lambda p: ["Helvetica", "Helvetica-Bold"]
    chk("G4 C6 Helvetica pinned PDF flagged (U12-noema-R1 shape)", any(c == "C6" and "Helvetica" in t for c, t, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", _ff(0), {}, {})))
    FONTS_OF = lambda p: ["PatrickHand-Regular"]
    chk("G4 C6 PatrickHand pinned PDF clean", not any(c == "C6" for c, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", _ff(0), {}, {})))
    FONTS_OF = lambda p: []
    chk("G4 C6 raster (no fonts) clean", not any(c == "C6" for c, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", _ff(0), {}, {})))
    FONTS_OF = lambda p: None
    chk("G4 C6 unreadable fonts fail closed", any(c == "C6" for c, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", _ff(0), {}, {})))
    FONTS_OF = lambda p: ["SomeNewSans"]
    chk("G4 C6 unknown non-V44 font flagged (allow-list)", any(c == "C6" for c, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", _ff(0), {}, {})))
    chk("G4 C6 honest-fail LEGIBILITY exempt", not any(c == "C6" for c, *_ in audit("PDF-LEGIBILITY-U12-ravi-R1", dict(_ff(0), expected_verdict="FAIL", expected_verdict_reason="D31"), {}, {})))
    # C54 hash form follows the type's check (r-1908): SEG-IMAGE compares git hash-object (40-hex)
    _real_form = PIN_FORMS_OF
    chk("G4 C54 SEG-IMAGE type file reads as git form", pin_hash_form("PDF-SEG-IMAGE", "transcript", "transcript_sha") == "git")
    chk("G4 C54 SEG-DRAFT type file reads as git form", pin_hash_form("PDF-SEG-DRAFT", "transcript", "transcript_sha") == "git")
    # ENGFIX2-1528 fix 6: C54 form = jobs.py mint form (jobs.s256_keys), both ways on the real type files
    import jobs as _jb6
    for _t6, _pk6, _sk6 in (("PDF-SEG-CONTEXT", "transcript", "transcript_sha"), ("PDF-PANEL-IMAGE", "standards_file", "standards_sha"),
                            ("PDF-FRESH-CHECK", "transcript", "transcript_sha"), ("PDF-SEG-IMAGE", "video_json", "video_json_sha")):
        _tf6 = glob.glob(os.path.join(PLANS, "job_types", "*", _t6 + ".md"))[0]
        _want6 = "sha256" if _sk6 in _jb6.s256_keys(_jb6.read(_tf6)[0]) else "git"
        chk(f"G6 C54 form of {_t6} {_sk6} equals jobs.py mint form ({_want6})", pin_hash_form(_t6, _pk6, _sk6) == _want6)
    chk("G6 SEG-CONTEXT transcript_sha is git form (mint refuses 64-hex there)", pin_hash_form("PDF-SEG-CONTEXT", "transcript", "transcript_sha") == "git")
    chk("G6 PANEL-IMAGE standards_sha is sha256 (counted-bind reads sha256)", pin_hash_form("PDF-PANEL-IMAGE", "standards_file", "standards_sha") == "sha256")
    # A-1017 plants: C54 covers standards + composition_ref pairs; REG12's
    # 40-hex git oids refuse, whole 64-hex sha256 pairs pass (real type,
    # real PIN_FORMS_OF -- no swap).
    chk("A-1017 PANEL-IMAGE composition_ref_sha is sha256 (record-sha-full)", pin_hash_form("PDF-PANEL-IMAGE", "composition_ref", "composition_ref_sha") == "sha256")
    def _c54pi(mut):
        _fm = {"type_id": "PDF-PANEL-IMAGE", "run_kind": "test", "lifecycle": "CLAIMABLE",
               "standards_file": "plans/context/STANDARDS.json", "standards_sha": "a" * 64,
               "composition_ref": "plans/context/units/unit-06/brief.json",
               "composition_ref_sha": "b" * 64}
        for _k, _v in mut.items():
            if _v is None:
                _fm.pop(_k, None)
            else:
                _fm[_k] = _v
        return any(c == "C54" for c, *_ in audit("PDF-PANEL-IMAGE-U6-ravi-REG12", _fm, {}, {}))
    chk("A-1017 C54 whole standards+composition pairs clean", not _c54pi({}))
    chk("A-1017 C54 40-hex standards_sha flagged (REG12 02ed877b)", _c54pi({"standards_sha": "02ed877b" + "0" * 32}))
    chk("A-1017 C54 40-hex composition_ref_sha flagged (REG12 263ee387)", _c54pi({"composition_ref_sha": "263ee387" + "0" * 32}))
    chk("A-1017 C54 standards_file without sha flagged", _c54pi({"standards_sha": None}))
    chk("A-1017 C54 composition_ref_sha without ref flagged", _c54pi({"composition_ref": None}))
    chk("A-1017 C54 absent standards+composition pairs clean",
        not _c54pi({"standards_file": None, "standards_sha": None,
                    "composition_ref": None, "composition_ref_sha": None}))
    _c54 = lambda sha, form: (globals().__setitem__("PIN_FORMS_OF", lambda *a: form),
                              any(c == "C54" for c, *_ in audit("PDF-SEG-IMAGE-U7S1-ravi-REG4",
                                  {"type_id": "PDF-SEG-IMAGE", "run_kind": "test", "lifecycle": "CLAIMABLE",
                                   "transcript": "plans/context/units/unit-07/TRANSCRIPT_LOCKED.md", "transcript_sha": sha}, {}, {})))[1]
    chk("G4 C54 40-hex clean when check compares git hash-object", not _c54("b" * 40, "git"))
    chk("G4 C54 64-hex flagged when check compares git hash-object", _c54("b" * 64, "git"))
    chk("G4 C54 64-hex clean when check compares sha256", not _c54("b" * 64, "sha256"))
    chk("G4 C54 40-hex still flagged when check compares sha256", _c54("b" * 40, "sha256"))
    PIN_FORMS_OF = _real_form
    # ENGFIX-1507b plants: unparseable sibling front matter is a finding, never a crash
    _bd = tempfile.mkdtemp(); _inst0 = globals()["INST"]
    open(os.path.join(_bd, "BAD-noema-R1.md"), "w").write("---\ntype_id: [unclosed\n  bad: : :\n---\nbody\n")
    open(os.path.join(_bd, "DEP-ravi-R1.md"), "w").write("---\ntype_id: PDF-SEGMENT\nlifecycle: DONE\n---\nbody\n")
    globals()["INST"] = _bd
    try:
        _bf = audit("BAD-ravi-R1", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test",
                                    "caption_font": V44_FONT, "type_version": 13, "objective": "x" * 50,
                                    "depends_on_instances": ["DEP-ravi-R1"]}, {}, tv)
        chk("C59 unparseable pair sibling reported, audit continues",
            any(c == "C59" and "BAD-noema-R1" in t for c, t, *_ in _bf))
        chk("C59 parseable dep sibling still audited (no C2/C59 on it)",
            not any(("DEP-ravi-R1" in t) for c, t, *_ in _bf if c in ("C2", "C59")))
        _bf2 = audit("BAD-ravi-R2", {"type_id": "PDF-ASSEMBLE", "lifecycle": "CLAIMABLE", "run_kind": "test",
                                     "caption_font": V44_FONT, "type_version": 13, "objective": "x" * 50,
                                     "depends_on_instances": ["BAD-noema-R1"]}, {}, tv)
        chk("C59 unparseable depends_on sibling reported, not C2-missing",
            any(c == "C59" and "BAD-noema-R1" in t for c, t, *_ in _bf2)
            and not any(c == "C2" for c, *_ in _bf2))
    finally:
        globals()["INST"] = _inst0
        _c60 = audit("WAKE-ravi-R1", {"type_id": "OPS-LANE-WAKEUP", "lifecycle": "PENDING",
                                      "run_kind": "test", "side": "ravi", "lane": "Teamwork",
                                      "report_file": "plans/hq/lane_wakeup/Teamwork/TEST-WAKE-ravi-R1.md",
                                      "objective": "x" * 50}, {}, tv)
        chk("C60 named lane Teamwork (no live Ravi lane) flagged",
            any(c == "C60" for c, *_ in _c60))
        _c60b = audit("WAKE-ravi-R2", {"type_id": "OPS-LANE-WAKEUP", "lifecycle": "PENDING",
                                       "run_kind": "test", "side": "ravi", "lane": "Context",
                                       "report_file": "plans/hq/lane_wakeup/Context/TEST-WAKE-ravi-R2.md",
                                       "objective": "x" * 50}, {}, tv)
        chk("C60 named lane Context (live) clean", not any(c == "C60" for c, *_ in _c60b))
    SELF_PASS_WINDOW_S, FONTS_OF = _win0, _fo0
    # UNBLOCK-2210 approval deadline planted cases
    _now = dt.datetime.now(dt.timezone.utc)
    _old = (_now - dt.timedelta(minutes=45)).isoformat(timespec="seconds")
    _new = (_now - dt.timedelta(minutes=5)).isoformat(timespec="seconds")
    _fa = {"type_id": "PDF-SEGMENT", "run_kind": "test", "minted_by": "ravi", "lifecycle": "CLAIMABLE",
           "critique": [{"pass": 1, "by": "ravi-mint", "side": "ravi", "at": _old, "verdict": "clean", "note": "p1"}]}
    _sa = os.environ.pop("SZ_AUTHOR", None)
    chk("APPRDL due after 30m", pass2_fallback_due(_fa, _now))
    chk("single-lead same side allowed without --fallback", may_record(_fa, 2, "Reviews-2210", "ravi")[0])
    chk("single-lead same side allowed with --fallback after 30m", may_record(_fa, 2, "Reviews-2210", "ravi", fallback=True)[0])
    _fb = dict(_fa, critique=[dict(_fa["critique"][0], at=_new)])
    chk("single-lead due immediately, no 30m wait", pass2_fallback_due(_fb, _now))
    chk("single-lead allowed before 30m", may_record(_fb, 2, "Reviews-2210", "ravi", fallback=True)[0])
    chk("APPRDL minter refused", not may_record(_fa, 2, "ravi", "ravi", fallback=True)[0])
    chk("single-lead pass1 stream refused", not may_record(_fa, 2, "ravi-mint", "ravi")[0])
    chk("single-lead pass1 stream -p2 refused", not may_record(_fa, 2, "ravi-mint-p2", "ravi")[0])
    _fc = dict(_fa, critique=_fa["critique"] + [{"pass": 2, "by": "Reviews-2210", "side": "ravi", "at": _now.isoformat(timespec="seconds"),
                                                  "verdict": "clean", "note": "p2", "pass2_by_fallback": True}])
    chk("APPRDL fallback pass opens critique_ok", critique_ok(_fc))
    _fd = dict(_fc, critique=[dict(x) for x in _fc["critique"]]); _fd["critique"][1].pop("pass2_by_fallback")
    chk("single-lead same-side distinct pass without flag opens", critique_ok(_fd))
    _fe = dict(_fc, critique=[dict(x) for x in _fc["critique"]]); _fe["critique"][1]["at"] = _fe["critique"][0]["at"]
    chk("single-lead flagged same-second pass never opens (self-pass)", not critique_ok(_fe))
    chk("APPRDL input maker excluded", "context-2045" in input_makers({"depends_on_instances": ["D1"]}, read=lambda d: {"claimed_by": "Context-2045"}))
    # SINGLE-LEAD REG48 shape (Hadi 16:42): minted_by ravi (bare side), pass1
    # ravi-mint1644, input maker context-1246, critic ravi-critic1646 side ravi.
    _im0 = globals()["input_makers"]; globals()["input_makers"] = lambda fm, read=None: {"context-1246"}
    try:
        _reg48 = {"run_kind": "test", "minted_by": "ravi", "depends_on_instances": ["PDF-SEG-CONTEXT-U7S5-ravi-REG44"],
                  "critique": [{"pass": 1, "by": "ravi-mint1644", "side": "ravi", "at": _new, "verdict": "clean", "note": "p1"}]}
        chk("REG48 distinct-stream same-side pass2 accepted immediately", may_record(_reg48, 2, "ravi-critic1646", "ravi")[0])
        chk("REG48 same stream as pass1 refused", not may_record(_reg48, 2, "ravi-mint1644", "ravi")[0])
        chk("REG48 input maker refused", not may_record(_reg48, 2, "Context-1246", "ravi")[0])
        _reg48b = dict(_reg48, critique=_reg48["critique"] + [{"pass": 2, "by": "ravi-critic1646", "side": "ravi",
                        "at": _now.isoformat(timespec="seconds"), "verdict": "clean", "note": "p2"}])
        chk("REG48 picker critique_ok true", critique_ok(_reg48b))
        _reg48c = dict(_reg48, critique=_reg48["critique"] + [{"pass": 2, "by": "Context-1246", "side": "ravi",
                        "at": _now.isoformat(timespec="seconds"), "verdict": "clean", "note": "p2"}])
        chk("REG48 input-maker pass2 critique_ok false", not critique_ok(_reg48c))
        _reg48d = dict(_reg48, minted_by="ravi-mint1644",
                       critique=[dict(_reg48["critique"][0], by="someone-else")])
        chk("single-lead minter stream refused", not may_record(_reg48d, 2, "ravi-mint1644", "ravi")[0])
        chk("single-lead distinct from named minter stream allowed", may_record(_reg48d, 2, "ravi-critic1646", "ravi")[0])
    finally:
        globals()["input_makers"] = _im0
    if _sa is not None: os.environ["SZ_AUTHOR"] = _sa
    # C69 plants (n-3091 acceptance): stale descriptive sha must refuse
    _pdf69 = "4f73984b859658050d33b2c160e97fd18ceaeabf9744d8ee92b590d113d3e8e9"
    def _c69(mut):
        _fm = {"type_id": "PDF-LEGIBILITY", "run_kind": "test", "lifecycle": "CLAIMABLE",
               "pdf_sha256": _pdf69, "input_sha": "76acc9d6a3108c69bdd9829a951045d370c353eb",
               "input_space": "unit-08 third-raise PDF 4f73984b8596 legibility",
               "hadi_exception": "raised U8 sha 4f73984b8596 never judged",
               "objective": "judge pdf 4f73984b8596 at phone size " + "x" * 40}
        _fm.update(mut)
        return any(c == "C69" for c, *_ in audit("PDF-LEGIBILITY-U8-ravi-R53", _fm, {}, {}))
    chk("C69 clean descriptive shas on binding", not _c69({}))
    chk("C69 n-3091 plant input_space stale a12ae3e80000 flagged",
        _c69({"input_space": "unit-08 third-and-final-raise PDF a12ae3e80000 (PDF-RAISE10-U8-ravi-R30) legibility"}))
    chk("C69 hadi_exception stale sha flagged", _c69({"hadi_exception": "raised U8 sha a12ae3e80000 never judged"}))
    chk("C69 objective stale sha flagged", _c69({"objective": "judge pdf a12ae3e80000 " + "x" * 40}))
    chk("C69 nested pdf_sha disagreeing flagged", _c69({"record": {"pdf_sha": "a12ae3e80000" + "0" * 52}}))
    chk("C69 distinct-from prior sha clean",
        not _c69({"objective": "distinct from R52 second-raise sha a12ae3e8; judge 4f73984b8596 " + "x" * 40}))
    chk("C69 descriptive input_sha prefix clean", not _c69({"input_space": "input 76acc9d6a310 pdf 4f73984b8596"}))
    chk("C69 no binding left to pin checks", not _c69({"pdf_sha256": "", "input_space": "pdf a12ae3e80000"}))
    chk("C69 closed round exempt", not _c69({"lifecycle": "DONE", "input_space": "pdf a12ae3e80000"}))
    # C70 plants (sprint0519, n-3094/n-3095): the exact v19 REG11 ravi
    # check-2 string must refuse; the v20 \x27-escaped string must parse;
    # production open rounds are gated too, closed rounds exempt.
    _old70 = 'jq -e --argjson max 2 --argjson maxp 3 --arg bd plans/job_instances/PDF-SEG-DRAFT-U11S1-ravi-REG11/briefs \'(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length)) and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string" or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)")) and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)\' plans/job_instances/PDF-SEG-DRAFT-U11S1-ravi-REG11/draft.json && python3 -c \'import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U11S1-ravi-PROD/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U11S1-ravi-REG11/draft.json")); trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous panel\'?s? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"]) and all(l in pack or l in open("plans/context/units/unit-11/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or p["axis_labels"]==d["panels"][i-1]["axis_labels"])) for i,p in enumerate(d["panels"])) else 1)\''
    _new70 = _old70.replace("previous panel'?s? +", r"previous panel(\x27s|s)? +")
    def _c70(chk, **over):
        _fm = {"type_id": "PDF-SEG-DRAFT", "lifecycle": "CLAIMABLE", "run_kind": "test",
               "deliverables": [{"kind": "balloons_effects_briefs", "check": chk}]}
        _fm.update(over)
        return any(c == "C70" for c, *_ in audit("PDF-SEG-DRAFT-U11S1-ravi-REG11", _fm, {}, {}))
    chk("C70 exact v19 REG11 check-2 string flagged (bash -n exit 2)", _c70(_old70))
    chk("C70 v20 x27-escaped check-2 string clean", not _c70(_new70))
    chk("C70 production open round gated too", _c70(_old70, run_kind="production"))
    chk("C70 closed round exempt", not _c70(_old70, lifecycle="DONE"))
    chk("C70 in-review sealed-past-it copy flagged", _c70(_old70, lifecycle="IN_REVIEW"))
    chk("C70 unfilled placeholder check flagged", _c70("test $(git hash-object <transcript>) = <transcript_sha>"))
    # C71 plants (n-3099 REG21 exact string): input_space S5 on S2 scope
    def _c71(ispace, **over):
        _fm = {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "PENDING", "run_kind": "test",
               "scope": {"unit": "unit-13", "segment": "S2"}, "input_space": ispace}
        _fm.update(over)
        return any(c == "C71" for c, *_ in audit("PDF-SEG-CONTEXT-U13S2-ravi-REG21", _fm, {}, {}))
    chk("C71 exact REG21 input_space S5 on S2 flagged",
        _c71("unit-13 S5 plain one-beat-per-panel segment (PDF-SEGMENT-U13-ravi-PROD); first S5 context regression"))
    chk("C71 reminted S2 input_space clean",
        not _c71("unit-13 S2 early segment, prev S1 (PDF-SEGMENT-U13-ravi-PROD); first S2 context regression"))
    chk("C71 wrong unit flagged", _c71("unit-12 S2 segment"))
    chk("C71 contrast mention with scope named clean",
        not _c71("unit-13 S2 segment, distinct from S5 regression"))
    chk("C71 no identity tokens clean", not _c71("plain one-beat-per-panel segment"))
    chk("C71 closed round exempt",
        not _c71("unit-13 S5 segment", lifecycle="DONE"))
    # C73 plants (A-1520 R54 exact shape): P2 fills on P5 panel
    def _c73(**over):
        _fm = {"type_id": "PDF-PANEL-IMAGE", "lifecycle": "PENDING", "run_kind": "test",
               "panel_id": "P5", "scope": {"unit": "unit-09", "segment": "S2"},
               "input_space": "unit-09 S2 P5 draft brief",
               "same_input_reason": "same P5 brief both copies",
               "target_files": ["plans/job_instances/X-ravi-R56/P5-plate.png",
                                "plans/job_instances/X-ravi-R56/P5-mask.png"]}
        _fm.update(over)
        return any(c == "C73" for c, *_ in audit("PDF-PANEL-IMAGE-U9S2P5-ravi-R56", _fm, {}, {}))
    chk("C73 R54 stale P2 input_space+plate flagged",
        _c73(input_space="unit-09 S1 P2 draft brief",
             target_files=["plans/job_instances/X-ravi-R54/P2-plate.png"]))
    chk("C73 stale same_input P2 flagged", _c73(same_input_reason="same P2 brief both sides"))
    chk("C73 reminted P5 identity clean", not _c73())
    chk("C73 contrast mention with panel named clean",
        not _c73(input_space="unit-09 S2 P5 brief, distinct from P2"))
    chk("C73 closed round exempt", not _c73(lifecycle="INVALIDATED",
        input_space="unit-09 S1 P2 draft brief"))
    # C74 plants (mint-mix 2026-12-19): identity fills bind this instance.
    def _c74(**over):
        _fm = {"type_id": "UNIT-PDF", "lifecycle": "HELD", "run_kind": "test",
               "scope": {"unit": "unit-11"}, "unit": "unit-11", "unit_num": 11}
        _fm.update(over)
        return [m for c, m, *_ in audit("UNIT-PDF-U11-ravi-R8", _fm, {}, {}) if c == "C74"]
    chk("C74 U11 unit_num=9 flagged", bool(_c74(unit_num=9)))
    chk("C74 U11 unit_num=11 clean", not _c74())
    chk("C74 objective plan_row version mismatch flagged",
        bool(_c74(type_id="ASSET-ADOPT", plan_row="ADOPT-U10-STORYBOARD-V1-PDF",
                  objective="adopt ADOPT-U10-STORYBOARD-V2-PDF")))
    chk("C74 closed round exempt", not _c74(unit_num=9, lifecycle="INVALIDATED"))
    # C75 plants (A-1527/A-1528/A-1531/A-1535 R56/R57 exact shape).
    _d75 = tempfile.mkdtemp()
    _brief75 = os.path.join(_d75, "P5.txt"); _prompt75 = os.path.join(_d75, "P5.prompt.txt")
    open(_brief75, "w").write("two neighbouring thirteen-arrow local objects, more thirteen-arrow objects around them")
    open(_prompt75, "w").write("a ring of thirteen-arrow local objects; no text")
    _plain75 = os.path.join(_d75, "plain.txt")
    open(_plain75, "w").write("a plain boat silhouette on calm water; no text")
    def _c75(**over):
        _fm = {"type_id": "PDF-PANEL-IMAGE", "lifecycle": "PENDING", "run_kind": "test",
               "panel_id": "P5", "ref_kind": "draft_brief", "count_key": "rig_arrow_count",
               "brief_file": _brief75, "prompt_file": _prompt75,
               "counted_overlays": [], "prompt_strike": [],
               "target_files": ["plans/job_instances/X-ravi-R58/P5-plate.png"],
               "may_create_paths": []}
        _fm.update(over)
        return [m for c, m, *_ in audit("PDF-PANEL-IMAGE-U9S2P5-ravi-R58", _fm, {}, {}) if c == "C75"]
    chk("C75 R56 shape thirteen-arrow brief + counted [] flagged", bool(_c75()))
    chk("C75 phantom overlay targets with counted [] flagged",
        bool(_c75(brief_file=_plain75, prompt_file=_plain75,
                  target_files=["plans/job_instances/X-ravi-R58/overlay-spec.json",
                                "plans/job_instances/X-ravi-R58/overlay-record.json"])))
    chk("C75 counted multi-rig remint clean (entry+strike+overlay targets)",
        not _c75(counted_overlays=[{"element": "arrow", "count_key": "rig_arrow_count"}],
                 prompt_strike=["thirteen-arrow local objects"],
                 target_files=["plans/job_instances/X-ravi-R58/overlay-spec.json",
                               "plans/job_instances/X-ravi-R58/overlay-record.json"]))
    chk("C75 counted-empty plain brief without overlay targets clean",
        not _c75(brief_file=_plain75, prompt_file=_plain75))
    chk("C75 counted with non-substring strike flagged",
        bool(_c75(counted_overlays=[{"element": "arrow", "count_key": "rig_arrow_count"}],
                  prompt_strike=["clause not in the prompt"])))
    chk("C75 closed round exempt", not _c75(lifecycle="INVALIDATED"))
    # A-1569 pass-2 gate plants: record() itself runs audit codes
    # C1e/C75/C70/C6 -- an approving pass >=2 on a flawed round is
    # refused even when the critic never ran audit; flagged records;
    # the clean shape of each flaw records clean.
    def _p2gate(name, over, code, verdict="clean", fixes=None):
        _fm = {"instance_id": "P2GATE-ravi-R1", "type_id": "PDF-SEGMENT",
               "run_kind": "test", "lifecycle": "PENDING",
               "minted_by": "ravi-mint", "objective": "x" * 50,
               "critique": [{"pass": 1, "by": "ravi-mint", "side": "ravi",
                             "verdict": "clean", "note": "p1",
                             "at": "2026-12-19T00:00:00+00:00"}]}
        _fm.update(over)
        _p = os.path.join(_d75, "p2gate.md")
        open(_p, "w").write("---\n" + yaml.safe_dump(_fm) + "---\nbody\n")
        try:
            record("P2GATE-ravi-R1", 2, "Context-0130", "p2", verdict=verdict,
                   fixes=fixes, path=_p, by_side="noema")
            chk(name, code is None)
        except SystemExit as e:
            chk(name, code is not None and f"{code}:" in str(e)
                and "A-1569" in str(e))
    _p2gate("A-1569 pass2 clean refused C1e stale standards_sha",
            {"type_id": "PDF-PANEL-IMAGE", "brief_file": _plain75,
             "prompt_file": _plain75, "counted_overlays": [],
             "standards_file": _plain75, "standards_sha": "0" * 64}, "C1e")
    _p2gate("A-1569 pass2 clean allowed fresh standards_sha",
            {"type_id": "PDF-PANEL-IMAGE", "brief_file": _plain75,
             "prompt_file": _plain75, "counted_overlays": [],
             "standards_file": _plain75,
             "standards_sha": hashlib.sha256(open(_plain75, "rb").read()).hexdigest()}, None)
    _p2gate("A-1569 pass2 clean refused C75 thirteen-arrow counted []",
            {"type_id": "PDF-PANEL-IMAGE", "brief_file": _brief75,
             "prompt_file": _prompt75, "counted_overlays": [],
             "count_key": "rig_arrow_count"}, "C75")
    _p2gate("A-1569 pass2 fixed refused C75 phantom overlay targets",
            {"type_id": "PDF-PANEL-IMAGE", "brief_file": _plain75,
             "prompt_file": _plain75, "counted_overlays": [],
             "target_files": ["plans/job_instances/X-ravi-R58/overlay-spec.json"]},
            "C75", verdict="fixed", fixes=["claimed fix"])
    _p2gate("A-1569 pass2 clean allowed counted multi-rig",
            {"type_id": "PDF-PANEL-IMAGE", "brief_file": _brief75,
             "prompt_file": _prompt75, "ref_kind": "draft_brief",
             "count_key": "rig_arrow_count",
             "counted_overlays": [{"element": "arrow", "count_key": "rig_arrow_count"}],
             "prompt_strike": ["thirteen-arrow local objects"]}, None)
    _p2gate("A-1569 pass2 clean refused C70 check does not shell-parse",
            {"type_id": "PDF-SEG-DRAFT",
             "deliverables": [{"kind": "draft", "check": "echo 'unterminated"}]}, "C70")
    _p2gate("A-1569 pass2 flagged allowed C70 on file",
            {"type_id": "PDF-SEG-DRAFT",
             "deliverables": [{"kind": "draft", "check": "echo 'unterminated"}]},
            None, verdict="flagged")
    _p2gate("A-1569 pass2 clean allowed shell-parsing check",
            {"type_id": "PDF-SEG-DRAFT",
             "deliverables": [{"kind": "draft", "check": "true"}]}, None)
    _p2gate("A-1569 pass2 clean refused C6 caption_font mismatch",
            {"type_id": "PDF-ASSEMBLE", "caption_font": "DejaVuSans"}, "C6")
    _p2gate("A-1569 pass2 clean allowed V44 caption_font",
            {"type_id": "PDF-ASSEMBLE", "caption_font": V44_FONT}, None)
    # ASSET-ADOPT C3/C49/C66 false positives (A-1513/A-1515/A-1525):
    # per-side registry + asset role + side-name objective are type design.
    _asset_pair = {}
    for _side in ("ravi", "noema"):
        _asset_pair[f"ASSET-ADOPT-U10T-{_side}-R15"] = {
            "type_id": "ASSET-ADOPT", "type_version": 7, "run_kind": "test",
            "lifecycle": "HELD", "side": _side, "role": "storyboard-pdf",
            "lead_inbox": f"inbox_{_side}", "scope": {"unit": "unit-10"},
            "unit": "unit-10", "priority": 5,
            "objective": f"adopt U10 storyboard ({_side}) into registry-test-{_side}.json",
            "source": [{"path": "plans/context/units/unit-10/unit-10-storyboard-v1.pdf",
                        "sha": "a" * 64},
                       {"path": f"plans/context/assets/registry-test-{_side}.json",
                        "sha": "b" * 64}]}
    _asset_find = audit("ASSET-ADOPT-U10T-ravi-R15",
                        _asset_pair["ASSET-ADOPT-U10T-ravi-R15"], _asset_pair, {})
    chk("ASSET-ADOPT per-side registry/asset-role/side objective: no C3/C49/C66",
        not [c for c, *_ in _asset_find if c in ("C3", "C49", "C66")])
    _asset_bad = dict(_asset_pair)
    _asset_bad["ASSET-ADOPT-U10T-noema-R15"] = dict(
        _asset_pair["ASSET-ADOPT-U10T-noema-R15"],
        objective="adopt a DIFFERENT storyboard (noema) into registry-test-noema.json")
    chk("ASSET-ADOPT real objective divergence still C66",
        any(c == "C66" for c, *_ in audit(
            "ASSET-ADOPT-U10T-ravi-R15", _asset_pair["ASSET-ADOPT-U10T-ravi-R15"],
            _asset_bad, {})))
    # C72 plants (A-1316 REG30): minted subset of the pinned whole groups
    # refuses, the whole set passes (space and comma forms).
    _std72 = os.path.join(tempfile.mkdtemp(), "STANDARDS.draft.json")
    json.dump({"transcript": [{"id": "T1"}, {"id": "T2"}],
               "visual": [{"id": "V1"}, {"id": "V2"}, {"id": "V3"}]},
              open(_std72, "w"))
    def _c72(sids, **over):
        _fm = {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "PENDING", "run_kind": "test",
               "standards_groups": ["transcript", "visual"],
               "standards_file": _std72, "standards_ids": sids}
        _fm.update(over)
        return any(c == "C72" for c, *_ in audit("PDF-SEG-CONTEXT-U11S1-ravi-REG30", _fm, {}, {}))
    chk("C72 REG30-shape subset T1 T2 V1 V2 (missing V3) flagged", _c72("T1 T2 V1 V2"))
    chk("C72 whole pinned groups clean", not _c72("T1 T2 V1 V2 V3"))
    chk("C72 whole groups comma form clean", not _c72("T1,T2,V1,V2,V3"))
    chk("C72 invented extra id flagged", _c72("T1 T2 V1 V2 V3 V99"))
    chk("C72 duplicate id flagged", _c72("T1 T2 V1 V2 V3 V3"))
    chk("C72 none with groups injected flagged", _c72("none"))
    chk("C72 production open subset gated too", _c72("T1 T2 V1", run_kind="production"))
    # n-3134 lifecycle plants: delete+remint hint only pre-pickup.
    chk("C72 PENDING subset flagged (delete+remint hint fires)",
        _c72("T1 T2 V1", lifecycle="PENDING"))
    chk("C72 CLAIMABLE subset flagged (delete+remint hint fires)",
        _c72("T1 T2 V1", lifecycle="CLAIMABLE"))
    chk("C72 SUBMITTED subset no hint (submitted pair stands)",
        not _c72("T1 T2 V1", lifecycle="SUBMITTED"))
    chk("C72 IN_REVIEW subset no hint (submitted pair stands)",
        not _c72("T1 T2 V1", lifecycle="IN_REVIEW"))
    chk("C72 closed round exempt", not _c72("T1 T2 V1", lifecycle="DONE"))
    # C76 plants (C458/A-1054): unit-specific Hadi note in another unit's
    # brief refused, general passes, untagged/unknown refused. Real
    # tagged notes: U6 feedback unit:U6, HADI_ARC scope: general,
    # HADI_DESCRIPTION.md unit:U9 + unit:U10 (ambiguous bare basename).
    def _c76(obj, unit="unit-09", iid="PDF-APPLY-U9-ravi-R99", **over):
        _fm = {"type_id": "PDF-APPLY", "lifecycle": "PENDING",
               "run_kind": "test", "scope": {"unit": unit},
               "objective": obj}
        _fm.update(over)
        return any(c == "C76" for c, *_ in audit(iid, _fm, {}, {}))
    _u6note = "HADI_FEEDBACK_20261214-1426.md"
    chk("C76 unit:U6 note in U9 brief refused",
        _c76(f"apply {_u6note} camera rules to this unit"))
    chk("C76 unit:U6 note in U6 brief clean",
        not _c76(f"apply {_u6note} camera rules", unit="unit-06",
                 iid="PDF-APPLY-U6-ravi-R99"))
    chk("C76 general note in U11 brief clean",
        not _c76("per HADI_ARC_20261211-1635.md whole-section skeleton",
                 unit="unit-11", iid="PDF-APPLY-U11-ravi-R99"))
    chk("C76 part:ending note in U9 brief refused",
        _c76("per HADI_ENDING_20261211-1729.md do the ending here"))
    chk("C76 unknown/untagged HADI citation refused",
        _c76("per HADI-NOPE-2099.md do it"))
    chk("C76 bare duplicate HADI_DESCRIPTION.md refused ambiguous",
        _c76("score against HADI_DESCRIPTION.md"))
    chk("C76 unit-path HADI_DESCRIPTION citation same unit clean",
        not _c76("score against unit-09/HADI_DESCRIPTION.md"))
    chk("C76 cross-unit source-path citation refused",
        _c76("apply the feedback note",
             source=[{"path": "plans/context/units/unit-06/" + _u6note,
                      "sha": ""}]))
    chk("C76 units:U1,U2 note in U1 brief clean (A-1576)",
        not _c76("per HADI-U1U2-95-ABTEST-20261219-2111.md A/B era",
                 unit="unit-01", iid="AB-SPEC-U01-ravi-R99"))
    chk("C76 units:U1,U2 note in U3 brief refused (A-1576)",
        _c76("per HADI-U1U2-95-ABTEST-20261219-2111.md A/B era",
             unit="unit-03", iid="AB-SPEC-U03-ravi-R99"))
    chk("C76 no HADI citation clean", not _c76("build panels from transcript"))
    chk("C76 closed round exempt",
        not _c76(f"apply {_u6note}", lifecycle="DONE"))
    print(f"mint_critique selftest {ok}/{ok + bad}")
    return 0 if bad == 0 else 1


def main():
    ap = argparse.ArgumentParser()
    s = ap.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("audit"); a.add_argument("--types"); a.add_argument("--json", action="store_true"); a.add_argument("--ids", help="comma list of instance ids (CRITIQUE job)")
    r = s.add_parser("record"); r.add_argument("instance"); r.add_argument("--pass", dest="n", type=int, required=True)
    r.add_argument("--by", required=True); r.add_argument("--note", required=True)
    r.add_argument("--verdict", default="clean", choices=["clean", "fixed", "flagged"]); r.add_argument("--fix", action="append")
    r.add_argument("--side", default="", choices=["", "ravi", "noema"], help="critic's side label (provenance; distinct stream is the pass-2 gate)")
    r.add_argument("--fallback", action="store_true", help="legacy provenance stamp; single-lead distinct-stream pass 2 needs no deadline")
    o = s.add_parser("ok"); o.add_argument("instance")
    s.add_parser("selftest")
    x = ap.parse_args()
    if x.cmd == "selftest":
        return selftest()
    if x.cmd == "record":
        print(json.dumps(record(x.instance, x.n, x.by, x.note, x.verdict, x.fix, by_side=x.side, fallback=x.fallback)))
        return 0
    if x.cmd == "ok":
        fm = load(inst_path(x.instance))[0]
        _n = critique_needed(fm); ok = _n == 0
        print("ok" if ok else f"needs pass {_n}")
        return 0 if ok else 1
    types = x.types.split(",") if x.types else None
    ids = [i.strip() for i in x.ids.split(",")] if x.ids else None
    if ids:
        sel = [(i, load(inst_path(i))[0]) for i in ids]
        types = sorted({fm.get("type_id") for _, fm in sel})
    tv = {t: type_version(t) for t in (types or PDF_TYPES + ["ASSET-ADOPT", "ASSET-PLAN"])}
    cache = {}; rows = []
    for iid, fm in (sel if ids else open_rounds(types)):
        cache[iid] = fm
        rows.append({"id": iid, "type": fm.get("type_id"), "lifecycle": fm.get("lifecycle"),
                     "passes": len(passes(fm)), "findings": [list(t) for t in audit(iid, fm, cache, tv)]})
    # C11 (pass 2 refinement): two open test rounds of one type+side on the same input identity
    # teach nothing new (Hadi 23:40 "every round a different real input"); flag the younger one.
    seen = {}
    for r in rows:
        fm = cache[r["id"]]
        key = (fm.get("type_id"), fm.get("side"), fm.get("input_sha"))
        if key[2] and key in seen:
            r["findings"].append(["C11", f"same input_sha {str(key[2])[:12]} as open round {seen[key]}", ""])
        else:
            seen[key] = r["id"]
    if x.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            print(f"{r['id']:45s} {r['lifecycle']:10s} p{r['passes']} " + ("; ".join(f"{c}:{t}" for c, t, _ in r["findings"]) or "clean"))
    return 0

if __name__ == "__main__":
    sys.exit(main())

