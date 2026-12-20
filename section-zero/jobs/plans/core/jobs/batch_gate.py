#!/usr/bin/env python3
"""batch_gate.py — pre-flight refuse for Noema batch commits (r-865).

Two defect classes, both seen 2026-12-15, both refused before any GitHub call:
1. Manifest path outside section-zero/ (stray repo/ prefix landed queueR67;
   Ravi deleted it 2f06c05d). Every manifest path must start section-zero/,
   with no absolute path and no .. segment.
2. Alloc pairing (queueR156, switch-on agreed r-954): a NEW numeric inbox
   note (inbox_<lead>/<n|r>-<id>-*.md not in the existing tree) must carry
   its _alloc/<n|r>-<id>.lock in the SAME manifest, and a lock must carry
   its note — note-without-lock is how duplicate ids landed (two streams
   allocating max+1 from one head, neither lock visible). Existing notes
   (corrections) are exempt; non-numeric names (r-git-*, n-ack-*) exempt.
3. Duplicate inbox id at landing (queueR158, wake0218 proposal): a NEW
   numeric note whose id already exists in the tree under another slug is
   refused — pairing alone cannot stop two streams allocating from one
   head; the second landing must re-allocate. Existing path exempt. wake0223: intra-manifest twins,
   leading-zero and uppercase spellings of the same id also refused.
4. Lane resp bound shape + values (OPS-LANE-RESPOND r4 queueR160; values
   wake0243/n-2043, L4xI3=12): a NEW hq/lane_tldr/<lane>/<stamp>-resp.md
   must carry exactly one each of picked:/tldr_commit:/agent_session:/
   session_log:, session_log must name the derived worker log
   plans/hq/lane_tldr/<lane>/<stamp>.session.log exactly, and
   picked:/tldr_commit: must copy the paired TLDR's picked:/commit:
   lines exactly — Context 0240/0250 resp landed with the resp log named
   and inexact copies while lane-pair refused exit 1. Resp + paired TLDR
   content both required (missing = refused unproven); existing resp
   paths exempt (corrections/transition). Ravi mirrors in jobcommit.
5. Owner resp overwrite: _reviews/<TYPE>-<owner>-resp<N>.md is create-only.
   Resp scores were overwritten between streams (r-865: JSON-CHECK major12/9
   -> minor6/6), making the dispute record unstable. A resp path already in
   the existing tree is refused; a correction is a new resp<N+1> round.
6. Duplicate front-matter keys (queueR185): a job_instances/<id>.md in the
   manifest whose front matter repeats a top-level key is refused — parallel
   mints of PDF-SEG-IMAGE-U8S1-ravi-R2 union-merged into duplicate
   lifecycle/claimed_by blocks, YAML-unreadable, picker WARNs and the claimed
   instance cannot seal. Content required (missing = refused unproven).
7. Split seal (queueR177): a NEW instance output under
   plans/job_instances/<instance_id>/ or a NEW <instance_id>-submit.md note
   must carry plans/job_instances/<instance_id>.md in the same manifest.
   Context 0330 landed SEG-IMAGE pages.json + submit note while the instance
   stayed CLAIMABLE claimed_by '' with no skill pin, so the picker named the
   same instance NEXT again. Existing output corrections are exempt.

8. Resp session-log first line (OPS-LANE-RESPOND r6, watchdog0439): a NEW
   lane resp must carry its <stamp>-resp.session.log in the SAME manifest,
   first line exactly 'session_id: <agent_session>' with no second
   session_id line — Context 0300 resp landed with a timestamp-first log
   and lane-pair refused exit 1 after landing. Existing resp exempt.
10. Seal-files (r-996 mirror of Ravi jobcommit exit 35): a NEW lane TLDR
   (hq/lane_tldr/<lane>/<stamp>.md, not -resp) whose picked: names an
   instance and whose stamps: line claims submitted <timestamp> (not
   "submitted none") must carry plans/job_instances/<picked>.md in the
   same manifest — Context 0508 sealed locally, its TLDR carried only
   TLDR + session log, and the seal never landed while resp0508 marked
   landing verified. Existing TLDR exempt; content required.
   Historical-wake exception (n-3077 + r-2433, 2026-12-19): a wake stamped
   before 20261219 whose picked instance is already in the existing tree
   may land without carrying it — the seal already landed by another
   route, only the wake pair is missing (17 seal-held pairs). An instance
   absent from the tree (Forward 20261217-1409 / PDF-LEGIBILITY-U6-noema-R18)
   stays refused, and wakes stamped 20261219+ get no exception: a fresh
   seal must still ride its own manifest.
9. HQ.json integrity (queueR196): a manifest carrying plans/hq/HQ.json
   must carry content that parses as JSON with a messages list
   (duplicate-id refusal deliberately not gated: legacy dup
   ctx-20261211-1623 already in HQ would brick every HQ landing) — a missing comma between
   ctx-lane-20261216-0450-resp and fwd-lane-20261216-0448-resp landed at
   head and hq_append refused every later pointer (Execute 0449).
   Content required (missing = refused unproven). Ravi mirrors in jobcommit.
11. Claim-lock landing (queueR208, watchdog0538/0543 v2 plants 14/14):
   a manifest carrying job_types/_claims/locks/<TYPE>.<kind>.v<N>.lock
   must carry content matching the filename (type/kind/version, lead in
   {ravi,noema}, non-empty stream, tz-aware at not >2min future);
   overwriting a lock already in the tree is refused while the existing
   holder is within the 30min TTL and is not the same lead/stream --
   expired takeover and same-holder re-land pass; overwrite without the
   existing content given is refused unproven. .released-/.expired-
   records are create-only; .lock.takeover* mutexes never commit.
   Ravi mirrors in jobcommit.
12. Lifecycle regression (queueR257; clobbers queueR248 ASSEMBLE + queueR252
   U11S3P8: a parallel batch based on a pre-reactivate tree overwrote the
   landed CLAIMABLE attempts-1 file with KILLED attempts-0). An instance
   file already in the tree may only move along legal lifecycle edges
   (graph, not rank: HELD<->PENDING, CLAIMABLE->HELD, DONE->INVALIDATED
   are legal); KILLED/BLOCKED/REJECTED->CLAIMABLE only with attempts
   incremented (reactivate-with-change); attempts never regress; DONE
   goes nowhere but INVALIDATED; terminal CANCELLED/INVALIDATED never
   move. Overwrite without existing content given refused unproven.
   Ravi mirrors in jobcommit.
13. Result freshness (watchdog1048, r-1045): submit note beside its
   instance must not carry a stale result line (see result_freshness_errs).
14. Duplicate-mint reset (watchdog1108, queueR263 defect): an instance
   already in the tree whose history first entry is a mint stamp may not
   be overwritten by a copy whose first history entry is a DIFFERENT mint
   stamp, nor by a mint-state copy with a shorter history. Two streams
   minted PDF-SEG-IMAGE-U11S2/S3/S4/S5-noema-PROD in parallel; the second
   CLAIMABLE->CLAIMABLE copy passed rule 12 (same lifecycle) and was
   caught only by a hand parent-blob check. Legitimate transitions append
   history and keep the mint entry; a fresh mint resets it. Ravi mirrors
   in jobcommit.
22. Resp routed-binding (n-2359, gaps2236 invocation gap): resp_bind_check
   existed with _owned_errs but nothing invoked it at landing (this file
   and lane_pair_check mentioned it only in comments), so a lane resp
   could land person/place-routed on either side (Forward 2235 "a2:
   routed leads" / "findings routed: mint ahead to leads", Execute 2219
   "a2: routed Noema main" / "findings routed: builder starvation to
   main"). A NEW lane *-resp.md in the manifest now runs the shared
   resp_bind_check owned-item rule on every routed a-line and the
   findings routed: line (plus TLDR-findings A-id carry-over): routed
   text must cite an owned item -- A-<n> ask (verified against asks.jsonl
   content when supplied; asks.jsonl in tree/manifest without content
   accepts the token, existence re-checked by resp_bind_check --landed;
   asks nowhere = fail closed), r-/n- note, _later file or job_instance
   present in tree/manifest. Existing resp paths exempt (rule 4 mirror);
   no grace for new resps.
23. Role-claim (n-2422, watchdog0348): a NEW claim (claimed_by newly set
   vs existing content) whose lane role != instance role is refused --
   Reviews-0238/0338 claimed builder-role PANEL instances twice while a
   reviewer-role LEGIBILITY sat CLAIMABLE. Known lanes only:
   Reviews=reviewer, Execute/Forward=builder (Context/Production/TestA/
   TestB claim both roles in the tree, so unknown = pass); instance
   roles builder/reviewer only (storyboard-pdf/approved-unit-pdf pass).
   Learning condenser fallback exempt; seal of an already-landed claim
   (claimed_by unchanged vs existing) exempt, never retro-blocked.
24. Experience line (n-2422 answering r-1585; OPS-LANE-RESPOND v15,
   EXPERIENCE-0140): a lane resp in the batch (added or changed; only
   batch paths are gated, so untouched historical resps never break an
   unrelated batch -- a historical resp edited in a batch must gain the
   line) with decision accept on a picked real job (picked: <iid>
   (<TYPE>@vN)) and re:/filename stem >= 20261217-0300 (the
   lesson_exit_check EXPERIENCE_FROM cutover; earlier stems keep the
   v14 shape) must carry exactly one
   `experience: none|upgrade|minor|later-feature | type: <TYPE> ...`
   line with TYPE = picked type. Deeper shape (parked verbatim, commit
   cite) stays lesson_exit_check's deliverable check; this binds
   presence at landing, which neither push path did (n-2422).
25. Seal/forward identity (A-556): a forward move from CLAIMED/RUNNING/
   SUBMITTED/SEALED/IN_REVIEW must keep the landed claimed_by (and
   claimed_at on seal) while the claim is fresh (kill_at not passed),
   and always once past CLAIMED -- a second executor's stale copy sealed
   over a fresh lane claim and the worker's seal then refused
   SUBMITTED->SUBMITTED. Claim+seal from CLAIMABLE and stale-claim
   rescue stay legal; jobcommit imports this validate(), so both push
   paths enforce it.
26. Stamp gate (tldr0753, A-171 repeat x4): a NEW lane resp with
   decision accept on a picked real instance (stem >= 20261218-0800)
   must prove the review stamp landed in the instance state supplied
   with the batch (manifest content, else existing content; neither =
   refuse unproven): review pick / production -> lifecycle DONE with
   review verdict yes (jobs.py review cross stamp); test build pick ->
   IN_REVIEW with side_review verdict yes by this lane, or DONE by the
   other side's cross-review. A TLDR action naming the stamp command
   whose a-line is routed refuses outright. Context 0747/0751/0754/0759
   each accepted PDF-RAISE10-U7-noema-R23 with a1 routed and no stamp;
   side_review.py check refused the pair but no commit path ran it, so
   the picker re-offered the same review every wake. Routed stamp =
   decision blocked with flow escalated, never accept.
27. Dead-end reason (C110 mirror, r-2199 A-806 / r-2204): jobs.py write()
   refuses INVALIDATED/CANCELLED/KILLED/FAILED without a reasoned history
   move line, but Noema pipeline manifests bypass jobs.py -- planted bare
   CLAIMED->KILLED / PENDING->INVALIDATED / ->CANCELLED validated [].
   A transition into a dead-end state must append a NEW front-matter
   history entry "OLD->DEAD <reason>" (>=3 words after the arrow state;
   an earlier kill cycle's line does not count), a same-lifecycle
   dead-end edit must already carry one, and a new instance minted
   straight into a dead-end state must carry one. Mirrored in gh_batch.
28. Mint-straight-open critique (pipeline-next0710): the PENDING->
   CLAIMABLE flip requires the critique gate (A-551, lifecycle rule),
   but lifecycle_errs skips instances not yet in the tree, so a NEW
   test instance minted straight CLAIMABLE (or CLAIMED/SUBMITTED/...)
   with pass 1 only validated [] -- the pass-2 non-minting approval
   bypassed by minting past it. A new test instance landing in an
   open-or-later state must already satisfy mint_critique.critique_ok
   (pass 1 + non-minting pass >=2 clean/fixed); mint PENDING and let
   the other side pass it, or carry both passes in the mint.
   Production exempt (critique_ok), PLANNED/PENDING/HELD mints exempt.
34. Side-review stamp (n-3107 + r-2459, A-732): a side stamp claimed in a
   note/resp but absent from the instance file recurred three wakes --
   nothing at landing bound IN_REVIEW / a side-review history line to the
   side_review field side_review.py stamp writes. An instance diff whose
   after-state is IN_REVIEW, or a test instance entering DONE, or whose
   history gains a side-review line, or which newly writes/changes the
   side_review block, must carry side_review {by, verdict: yes, evidence,
   at} in the after-state with by != claimed_by (maker-as-reviewer).
   Scope guards (census 2026-12-19): production DONE is exempt (its stamp
   is review; side_review.py refuses production -- 267 landed), and an
   unrelated edit on an already-DONE legacy test instance is exempt
   (223 landed unstamped; entering DONE is the gated move). Ravi mirrors
   in jobcommit; Noema mirrors in gh_batch.
35. Ledger-quote (n-3141): a note/dashboard quoting star-ledger numbers
   must name the ledger head it read on the quote line (ledger@<hex>);
   that head must be the queue-receipt head (--head), else the quote
   must be labelled stale-as-of <hex>. Ravi mirrors in jobcommit.
36. Context-pack field binding (n-3167 mirror of Noema gh_batch
   context_pack_errs): an instance carrying BOTH a top-level
   context_pack: field and a context_pack deliverable must have them
   name the same path -- REG39-R was minted by copying the rejected
   instance, deliverable retargeted to the redo pack but the field
   still pointing at the rejected pack, so a builder brief reading
   the field would seal the rejected pack. Narrow: input-only
   carriers (field, no context_pack deliverable -- downstream jobs
   consuming the pack) and deliverable-only instances are untouched.
   Census 2026-12-19: 133 both-carriers, 0 mismatched, 46 field-only.
37. Cross-review sample-5 evidence (n-3168 unit 2, cross door of the
   n-3164 side mirror): the side door bound side_review evidence, but a
   direct batch stamp writing the review (cross) field bypassed jobs.py
   sample5_evidence_refusal the same way -- planted thin cross "cites
   resolved 0/5 sha checked" validated []. A changed review field (vs
   landed bytes; absent landed bytes bind, fail-closed like rule 34) on
   a sample-5 test type with verdict yes must carry wrong-count +
   cite/blob hex + enumerated sampled claims. Legacy unchanged review
   exempt; verdict no and production/adopted exempt (jobs.py scope).
38. Evidence panel existence (n-3186 unit 1, accepted r-2531): a changed
   side_review/review evidence string on an instance carrying panel_ids
   must name only panels in that fill -- REG19-ravi side stamp sampled
   (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 on a P6-only draft and passed because
   rules 34/37 check enumeration shape, not that named panels exist.
   P<n> tokens and P<a>-P<b> ranges in changed evidence refuse when any
   named panel is outside panel_ids. Legacy unchanged evidence exempt;
   instances without a panel_ids fill untouched (context packs name
   segment panels they do not own). Qualified ids are read whole
   (anchor-p<n>, S<seg>:P<n>, case-insensitive, incl. anchor-p<a>-p<b>
   ranges) and must match panel_ids exactly; a bare P<n> is shorthand
   and exists iff some panel_id ends in that P<n> -- extracting P1 out
   of anchor-p1 and comparing it to ANCHOR-P1 refused true evidence
   (PDF-LEGIBILITY-U8-noema-R55, TLDR-2124a).
39. Note lifecycle claim (n-3197 plant, r-2532/r-2533 class): a NEW inbox
   note asserting an instance DONE/CLAIMABLE/SEALED ("<id> is DONE",
   "<id> DONE", "DONE: <id>", "lifecycle DONE for <id>"; full id or
   REG<n>[-ravi|-noema] shorthand) must match that instance's lifecycle
   in the manifest-or-tree contents supplied, else refuse; a claim whose
   instance lifecycle is not supplied refuses unproven (carrier supplies
   the instance file). Negated/future/quoted mentions in the same clause
   (not/once/will/claimed/prose/quoted-claim:/-> ...) are not assertions;
   still/while/only do NOT exempt (n-3212 hole 2: "Still true: <id> DONE"
   shielded a false claim), and the lifecycle token is case-insensitive
   (n-3212 hole 3: lowercase "done" evaded).
   Census 2026-12-19: 56 assertive claims in the last 120 notes; vs
   today's lifecycle 13 refuse, every one CLAIMABLE->DONE moved since
   the note landed, 0 false DONE claims. Bare REG<n> matching several instances
   binds only when the claimed state matches none of them.
40. Phantom submit (n-3203): REG20-ravi flipped SUBMITTED in a batch
   carrying only the instance .md -- draft.json, briefs and submit note
   all 404 at head, a star-eligible seal over nothing. An instance
   ENTERING SUBMITTED or DONE (flip or mint-straight) refuses unless
   every target_files path (and seal_output) exists in the resulting
   tree (manifest union existing tree; conditional_targets exempt --
   commit_check owns their outcome logic). Same-state edits of legacy
   SUBMITTED/DONE are not re-gated (census 2026-12-19: 56 DONE targets
   absent locally, mostly unsynced binaries -- entering is the gated
   move, as rule 34). Ravi mirrors in jobcommit + commit_check.
41. CLAIMABLE skill pin (n-3204): REG47-noema reached CLAIMABLE (then
   SUBMITTED) with no skill_sha while REG47-ravi carried 80910dfc --
   D19 star evidence invalid for the pair, identity fields frozen
   after claim. An instance ENTERING CLAIMABLE (flip or mint) with
   skill_sha missing/empty/"-" refuses when its pair copy
   (-ravi- <-> -noema-) carries a pin, and two different non-empty pins
   refuse as a mismatch (n-3212 hole 1: presence-only check passed
   aaa111 vs bbb222; D19 needs equal pins); pair in tree/manifest
   without content supplied refuses unproven. No pair / both unpinned
   passes (production and skill-less types stay legal). Ravi mirrors
   in jobcommit + commit_check.
42. Right first time (C446/A-483, Hadi 2026-12-17 16:56/14:52/01:30):
   an instance ENTERING CLAIMABLE (flip or mint) must prove all four:
   source inputs exist (manifest union tree) and supplied bytes hash to
   their pins, every deliverable carries a proof check; exactly one
   owner and one default_lane; critique record >=2 passes (EVERY minted
   job, production included -- Hadi 01:30 binds everything created;
   side-chat review of graduated production output stays, in addition);
   flaw_checks carries the named check for
   the condition that deleted the type's last flawed batch
   (core/jobs/_flaw_conditions.json, explicit none-recorded when none).
   jobs.mint stamps flaw_checks; jobs.readiness/reactivate refuse the
   flip locally; this binds hand/batch flips. Same-state legacy edits
   not re-gated; empty-tree pre-flight binds owner/critique/flaw only.
43. Flaw-registry upkeep (Hadi 2026-12-17 14:52): a batch (>=2, same
   type) of open instances deleted as flawed in one landing (open ->
   INVALIDATED, flaw reason in history; upstream cascades exempt) must
   carry, in the SAME landing, a NEW row for that type in
   core/jobs/_flaw_conditions.json -- the condition becomes a gate
   before remint, never only an INVALIDATED history line. Registry
   absent, unchanged, or row added for another type refuses.
45. Mint-time shell-parse (C313/A-1237): a NEW instance minted in an
   open state (PLANNED/PENDING/HELD/CLAIMABLE or later) or an instance
   ENTERING CLAIMABLE refuses landing while any deliverable `check`
   does not shell-parse under `bash -n`, naming the exact offending
   command. PDF-SEG-DRAFT REG11 check 2 (balloons_effects_briefs)
   carried an apostrophe in panel text inside a single-quoted
   python3 -c: bash exit 2, other checks exit 0, finished draft
   BLOCKED at seal. mint_critique C70 audits it and pass 2 refuses
   clean, but a hand/batch mint or flip bypassed both; rule 42 binds
   only identity-carrying CLAIMABLE entries. Same-state legacy edits
   not re-gated. Ravi mirrors in jobcommit (validate) + jobs.mint.
Usage:
  batch_gate.py --manifest manifest.json [--tree-file tree.json] [--head <sha>]
  batch_gate.py --selftest
Exit 0 = ok, 3 = refused (reasons on stderr), 2 = usage.
tree.json shape: {"entries": [{"path": ...}]} (queue sync shape), or
{"tree": [...]} (GitHub), or a bare list. Without a tree, resp paths are
refused outright (existence unproven = not create-only-safe).
"""
import datetime as dt, hashlib, json, re, sys

# sprint0756: sibling modules (mint_critique, resp_bind_check) were loaded
# only from dirname(__file__), so a standalone copy of this file -- how
# n-3125 verified the unpatched fetch -- failed the bound-resp selftest
# assert and refused honest test CLAIMABLE flips as critique-unproven.
# One loader searches every standard layout (own dir, plans root, repo
# root, cwd variants, BATCH_GATE_SIBLINGS override); in-tree behaviour is
# unchanged because own dir is searched first.
_SIBLING_CACHE = {}
def _load_sibling(name):
    if name in _SIBLING_CACHE:
        return _SIBLING_CACHE[name]
    import importlib.util, os
    here = os.path.dirname(os.path.abspath(__file__))
    cwd = os.getcwd()
    dirs = [d for d in os.environ.get("BATCH_GATE_SIBLINGS", "").split(os.pathsep) if d]
    dirs += [here,
             os.path.join(here, "core", "jobs"),
             os.path.join(here, "plans", "core", "jobs"),
             cwd,
             os.path.join(cwd, "core", "jobs"),
             os.path.join(cwd, "plans", "core", "jobs"),
             os.path.expanduser("~/workspace/section-zero/polish/plans/core/jobs")]
    mod = None
    for d in dirs:
        p = os.path.join(d, name + ".py")
        if not os.path.isfile(p):
            continue
        try:
            spec = importlib.util.spec_from_file_location(name, p)
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            break
        except Exception:
            mod = None
    _SIBLING_CACHE[name] = mod
    return mod

RESP_RX = re.compile(r"(^|/)job_types/_reviews/[^/]+-(noema|ravi)-resp\d+\.md$")
# queueR152: alloc lock path is a pure function of lead+id; create-only like
# resp, so two streams allocating the same id from one head collide here.
ALLOC_RX = re.compile(r"(^|/)hq/inbox_(noema|ravi)/_alloc/([nr])-(\d+)\.lock$", re.I)
NOTE_RX = re.compile(r"(^|/)hq/inbox_(noema|ravi)/([nr])-(\d+)(-[^/]*)?\.md$", re.I)
LANE_RESP_RX = re.compile(r"(^|/)hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+-resp\.md$")
LANE_TLDR_RX = re.compile(r"^(.*/)plans/hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+(?<!-resp)\.md$")
RESP_KEYS = ("picked", "tldr_commit", "agent_session", "session_log")
INSTANCE_RX = re.compile(r"(^|/)plans/job_instances/[^/]+\.md$")
INSTANCE_OUTPUT_RX = re.compile(r"^(.*/)plans/job_instances/([^/]+)/.+$")
SUBMIT_RX = re.compile(r"^(.*/)plans/hq/inbox_(?:noema|ravi)/(.+)-submit\.md$")
# queueR208 rule 11: claim-lock landing (watchdog0538/0543/0628 defect:
# a live _claims lock could be silently overwritten by any manifest --
# claim.py checks at take time, nothing checked at landing).
CLAIM_RX = re.compile(r"(^|/)job_types/_claims/locks/([^/]+)\.(review|fix)\.v(\d+)\.lock$")
CLAIM_SUF_RX = re.compile(r"(^|/)job_types/_claims/locks/[^/]+\.(review|fix)\.v\d+\.lock\.(released|expired)-")
CLAIM_TAKEOVER_RX = re.compile(r"(^|/)job_types/_claims/locks/[^/]+\.lock\.takeover")
CLAIM_TTL_MIN = 30; CLAIM_SKEW_MIN = 2.0
def _claim_age(oi, now):
    try: a = (now - dt.datetime.fromisoformat(oi["at"])).total_seconds() / 60
    except Exception: return float("inf")
    return float("inf") if a < -CLAIM_SKEW_MIN else max(a, 0.0)
def _claim_new_errs(p, m, txt, now):
    try: ni = json.loads(txt or "")
    except Exception: return [f"claim lock content unparseable: {p}"], {}
    errs = []
    if (ni.get("type"), ni.get("kind"), ni.get("version")) != (m.group(2), m.group(3), int(m.group(4))):
        errs.append(f"claim lock content type/kind/version != filename: {p}")
    if ni.get("lead") not in ("ravi", "noema") or not str(ni.get("stream") or "").strip():
        errs.append(f"claim lock content lead/stream invalid: {p}")
    try:
        at = dt.datetime.fromisoformat(ni["at"])
        if at.tzinfo is None: errs.append(f"claim lock at not tz-aware: {p}")
        elif (now - at).total_seconds() / 60 < -CLAIM_SKEW_MIN:
            errs.append(f"claim lock at future beyond skew: {p}")
    except Exception: errs.append(f"claim lock at unparseable: {p}")
    return errs, ni
def claim_errs(paths, existing, contents, existing_contents=None, now=None):
    now = now or dt.datetime.now(dt.timezone.utc); errs = []
    for p in paths:
        if not isinstance(p, str): continue
        if CLAIM_TAKEOVER_RX.search(p):
            errs.append(f"claim takeover mutex must never be committed: {p}"); continue
        if CLAIM_SUF_RX.search(p):
            if existing is None: errs.append(f"claim release create-only unproven (no tree): {p}")
            elif p in existing: errs.append(f"claim release already exists, create-only: {p}")
            continue
        m = CLAIM_RX.search(p)
        if not m: continue
        ne, ni = _claim_new_errs(p, m, (contents or {}).get(p), now); errs += ne
        if existing is None or p not in existing: continue
        old = (existing_contents or {}).get(p)
        if old is None:
            errs.append(f"claim lock overwrite unproven (no existing content): {p}"); continue
        try: oi = json.loads(old)
        except Exception: oi = {}
        same = bool(oi.get("lead") and oi.get("stream")) and \
            (oi.get("lead"), oi.get("stream")) == (ni.get("lead"), ni.get("stream"))
        age = _claim_age(oi, now)
        if age <= CLAIM_TTL_MIN and not same:
            errs.append(f"claim lock held by {oi.get('lead')}/{oi.get('stream')} age {age:.1f}min <= TTL: {p}")
    return errs

# queueR257 rule 12: lifecycle regression (see docstring).
LC_EDGES = {
 "PLANNED": {"PENDING","HELD","CLAIMABLE","CANCELLED","INVALIDATED"},
 "PENDING": {"HELD","CLAIMABLE","CANCELLED","INVALIDATED"},
 "HELD": {"PENDING","CLAIMABLE","CANCELLED","INVALIDATED","ESCALATED"},
 "CLAIMABLE": {"CLAIMED","HELD","BLOCKED","CANCELLED","INVALIDATED"},
 "CLAIMED": {"RUNNING","SUBMITTED","KILLED","BLOCKED","INVALIDATED"},
 "RUNNING": {"SUBMITTED","KILLED","BLOCKED","INVALIDATED"},
 "SUBMITTED": {"SEALED","IN_REVIEW","DONE","REJECTED","INVALIDATED"},
 "SEALED": {"IN_REVIEW","DONE","REJECTED","INVALIDATED"},
 "IN_REVIEW": {"DONE","REJECTED","INVALIDATED"},
 "DONE": {"INVALIDATED"},
 "REJECTED": {"INVALIDATED"},
 "KILLED": set(), "BLOCKED": {"HELD","INVALIDATED","CANCELLED"},
 # TLDR-1528: jobs.py reactivate allows KILLED/ESCALATED/BLOCKED->CLAIMABLE
 # (attempt+1) and HELD->ESCALATED, FAILED->ESCALATED/CLAIMABLE; gate lacked
 # ESCALATED/FAILED entirely, refusing SEG-IMAGE-U4S1-CAL reactivation.
 # BACKLOG-W2: mirror jobs.py ESCALATED exits (rehold HELD / kill INVALIDATED, both noted)
 "ESCALATED": {"CLAIMABLE","CANCELLED","HELD","INVALIDATED"}, "FAILED": {"ESCALATED","CLAIMABLE"},
 "CANCELLED": set(), "INVALIDATED": set(),
}
LC_REACTIVATE = {"KILLED","BLOCKED","REJECTED","ESCALATED","FAILED"}
def _fm(text):
    # queueR388: line-anchored fences only — check strings inside front
    # matter contain bare --- (OPS-LANE-WAKEUP) before lifecycle:, so a
    # plain split truncates fm and refuses every edit as unparseable.
    if not text or not text.startswith("---"): return ""
    parts = re.split(r"(?m)^---\s*$", text, maxsplit=2)
    return parts[1] if len(parts) >= 3 else ""
def _lc(text):
    if not text or not text.startswith("---"): return None, None
    fm = _fm(text)
    m = re.search(r"(?m)^lifecycle: ([A-Z_]+)\s*$", fm)
    a = re.search(r"(?m)^attempts: (\d+)\s*$", fm)
    return (m.group(1) if m else None), (int(a.group(1)) if a else 0)
def _restore_ok(old, new, nlc, existing=None, inst_path=None):
    """queueR267 clobber restore: stale-base batch overwrote a landed
    SUBMITTED/DONE instance with its CLAIMED copy and kill-scan killed it
    (ASSEMBLE U14 noema R3 DONE + PANEL U13S3P6 SUBMITTED -> KILLED in the
    Execute-1134 commit). KILLED->SUBMITTED/DONE is allowed only as a
    restore of that landed file: same claimed_by, every old history entry
    except the kill present in the new history, and the new history proves
    the seal (and, for DONE, the stamp) before the kill timestamp.
    watchdog0343 answering r-1584: history alone is fabricable in the same
    hand edit (planted fake seal/DONE passed), so restore also needs seal
    evidence already in the tree bound to this instance id: the seal
    history output path, or a seal_evidence field, naming a path under
    plans/job_instances/<id>/ (or its submit note) present in existing.
    No evidence in tree = use jobs.py unkill (seal_evidence + reason)."""
    def hist(text):
        if not text or not text.startswith("---"): return []
        fm = _fm(text)
        m = re.search(r"(?m)^history:\s*$", fm)
        if not m: return []
        out = []
        for line in fm[m.end():].splitlines():
            if line.startswith("- "): out.append(line[2:].strip())
            elif line.strip() and not line.startswith((" ", "\t")): break
        return out
    def field(text, name):
        fm = _fm(text)
        m = re.search(r"(?m)^" + name + r":\s*(\S+)\s*$", fm)
        return m.group(1) if m else None
    oh, nh = hist(old), hist(new)
    kills = [e for e in oh if "->KILLED" in e]
    if not kills or not nh: return False
    kill_at = kills[-1].split()[0]
    if any(e not in nh for e in oh if "->KILLED" not in e): return False
    cb_old, cb_new = field(old, "claimed_by"), field(new, "claimed_by")
    if not cb_old or cb_old != cb_new: return False
    def before(needle):
        return any(needle in e and e.split()[0] < kill_at for e in nh)
    if not before("->SUBMITTED"): return False
    if nlc == "DONE" and not (before("->DONE") and field(new, "reviewed_at")): return False
    # evidence bound to this instance, already in tree (not just claimed)
    inst_id = (inst_path or "").rsplit("/", 1)[-1].removesuffix(".md")
    if not inst_id or not existing: return False
    cands = []
    ev = field(new, "seal_evidence")
    if ev: cands.append(ev.strip("'\""))
    for e in nh:
        m = re.search(r"->SUBMITTED output (\S+)", e)
        if m: cands.append(m.group(1))
    for c in cands:
        c = c.strip("'\"")
        if inst_id not in c: continue
        if c in existing or any(q.endswith("/" + c) or q == c for q in existing):
            return True
    return False

def lifecycle_errs(paths, existing, contents, existing_contents=None, now=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        if existing is None or p not in existing: continue
        old = (existing_contents or {}).get(p)
        if old is None:
            errs.append(f"instance overwrite unproven (no existing content, lifecycle regression unchecked): {p}"); continue
        olc, oat = _lc(old); nlc, nat = _lc((contents or {}).get(p))
        if not olc or not nlc:
            errs.append(f"instance lifecycle unparseable (old {olc!r} new {nlc!r}): {p}"); continue
        if nat < oat:
            errs.append(f"instance attempts regress {oat}->{nat}: {p}")
        # A-556 rule 25: seal/forward identity. A second executor's stale
        # copy sealed over a fresh landed claim (lane claimed
        # PDF-SEG-DRAFT-U13S8-noema-REG10 01:26:09Z, noema-pipeline-next2145
        # sealed SUBMITTED 01:26:23Z; worker seal refused
        # SUBMITTED->SUBMITTED): lifecycle edges allowed CLAIMED->SUBMITTED
        # and same-lifecycle overwrites skipped entirely, and neither
        # checked claimed_by. Forward moves (claim/seal/review path) must
        # keep the landed claimed_by (and claimed_at on seal) while the
        # claim is fresh (old kill_at not passed; unparseable = fresh),
        # and always once past CLAIMED (SUBMITTED+). Claim+seal from
        # CLAIMABLE (old claimed_by empty) and stale-claim rescue stay
        # legal; reactivate/kill/block clear or keep the claim under
        # their own gates and are exempt here.
        if olc in ("CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW") \
                and nlc in ("CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW", "DONE", "REJECTED"):
            def _idf(text, name):
                m = re.search(r"(?m)^" + name + r":\s*(.+?)\s*$", _fm(text or ""))
                v = m.group(1).strip("'\"") if m else ""
                return v if v and v not in ("''", '""', "[]", "{}") else ""
            _ocb, _ncb = _idf(old, "claimed_by"), _idf((contents or {}).get(p), "claimed_by")
            _oca, _nca = _idf(old, "claimed_at"), _idf((contents or {}).get(p), "claimed_at")
            _swap = bool(_ocb) and _ncb != _ocb
            _reseal = olc in ("CLAIMED", "RUNNING") and nlc in ("SUBMITTED", "SEALED") \
                and bool(_oca) and bool(_nca) and _nca != _oca
            if _swap or _reseal:
                _fresh = True
                try:
                    _ka = dt.datetime.fromisoformat(_idf(old, "kill_at"))
                    if _ka.tzinfo is None: _ka = _ka.replace(tzinfo=dt.timezone.utc)
                    _fresh = (now or dt.datetime.now(dt.timezone.utc)) <= _ka
                except Exception:
                    _fresh = True
                if olc in ("SUBMITTED", "SEALED", "IN_REVIEW") or _fresh:
                    errs.append(f"seal/forward over landed claim by another actor: claimed_by {_ocb!r}->{_ncb!r} "
                                f"claimed_at {_oca!r}->{_nca!r} {olc}->{nlc} (A-556, fresh claim or past CLAIMED): {p}")
                    continue
        if olc == nlc: continue
        if olc == "KILLED" and nlc in ("SUBMITTED", "DONE"):
            if _restore_ok(old, (contents or {}).get(p) or "", nlc, existing, p): continue
            errs.append(f"lifecycle KILLED->{nlc} not a proven clobber restore (history/claimed_by/seal-before-kill + seal evidence in tree bound to instance; else jobs.py unkill): {p}"); continue
        if olc in LC_REACTIVATE and nlc == "CLAIMABLE":
            if nat <= oat:
                errs.append(f"reactivate {olc}->CLAIMABLE without attempts increment ({oat}->{nat}): {p}")
            continue
        # watchdog1048 answering r-1045: reachability, not single-edge -- an honest
        # claim+seal commit moves CLAIMABLE->CLAIMED->RUNNING->SUBMITTED in one
        # manifest and single-edge refused it (planted). Cap: DONE/REJECTED is the
        # non-maker stamp, reachable only from a submitted state, never in the
        # maker's own claim+seal commit (maker-as-reviewer hole in pure reachability).
        if nlc in ("DONE", "REJECTED") and olc not in ("SUBMITTED", "SEALED", "IN_REVIEW"):
            errs.append(f"lifecycle {olc}->{nlc} skips non-maker stamp: {p}"); continue
        # watchdog1158 parity with gh_batch (n-2560, answering r-1838): jobs.py
        # via_claim/via_seal gates do not cover this batch route -- planted plain
        # CLAIMED (no claimed_by/claimed_at/kill_at) and plain SUBMITTED (no
        # seal_output/done_at) both validated [] here. The transition into a
        # claimed or sealed state must carry the marks claim()/seal() stamp;
        # legacy already-sealed files moving SUBMITTED->DONE are not re-gated.
        _new = (contents or {}).get(p) or ""
        def _fld(name):
            m = re.search(r"(?m)^" + name + r":\s*(.+?)\s*$", _fm(_new))
            v = m.group(1).strip("'\"") if m else ""
            return v if v and v not in ("''", '""', "[]", "{}") else ""
        # watchdog1233 via_readiness parity (r-1848, n-2563 shape; engine +
        # gh_batch halves prepared watchdog1218 never landed, landed here):
        # plain CLAIMABLE release skips critique/deps evaluation; readiness()
        # stamps a NEW history entry "<old>->CLAIMABLE inputs ready" --
        # require that mark (not present in old content) or an explicit
        # via_readiness stamp field. Reactivate states above keep their
        # attempts-increment gate.
        if nlc == "CLAIMABLE" and olc in ("PLANNED", "PENDING", "HELD"):
            # A-551 (sprint2031): the readiness mark and critique passes count
            # only in front matter -- a body-appended "- pass: 2 ... / PENDING
            # ->CLAIMABLE inputs ready" fragment (OPS-LANE-WAKEUP R7, FRESH
            # U14 R100) satisfied the whole-file search while the picker gate
            # read critique_ok False. Test rounds also need the critique gate
            # itself (mint_critique.critique_ok), not just the history mark.
            _hist_new = [ln.strip() for ln in _fm(_new).splitlines() if "->CLAIMABLE inputs ready" in ln]
            _hist_old = {ln.strip() for ln in _fm(old or "").splitlines()}
            if not _fld("via_readiness") and not [ln for ln in _hist_new if ln not in _hist_old]:
                errs.append(f"lifecycle {olc}->CLAIMABLE without readiness mark in front matter (plain-state/body-appended release bypass, r-1848/A-551): {p}"); continue
            if _fld("run_kind") == "test":
                try:
                    import yaml as _yaml
                    _mc = _load_sibling("mint_critique")
                    _crit_ok = bool(_mc) and _mc.critique_ok(_yaml.safe_load(_fm(_new)) or {})
                except Exception:
                    _crit_ok = False
                if not _crit_ok:
                    errs.append(f"lifecycle {olc}->CLAIMABLE test round without critique gate (front-matter pass 1 + non-minting pass >=2 clean/fixed, A-551): {p}"); continue
        # antistall0748 A-1289 claim-gate mirror: jobs.py claim() refuses
        # non-CLAIMABLE, but reachability here let PENDING->CLAIMED and
        # PENDING->SUBMITTED (no seal marks, no pass2) validate [] planted.
        # Claim/seal/review states are entered only from CLAIMABLE or later;
        # pass2 promotion to CLAIMABLE must land first, visibly.
        if nlc in ("CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW") and olc in ("PLANNED", "PENDING", "HELD"):
            # honest one-batch pass2+claim stays legal: critique pass>=2
            # non-minting clean/fixed in the same file proves pass2 happened
            try:
                import yaml as _y1289; _f1289 = _y1289.safe_load(_fm(_new)) or {}
            except Exception:
                _f1289 = {}
            _ms1289 = str(_f1289.get("minted_by") or "").strip().lower()
            _ps1289 = [x for x in (_f1289.get("critique") or []) if isinstance(x, dict) and str(x.get("pass") or "").isdigit()]
            _pass2 = any(int(x["pass"]) >= 2 and str(x.get("verdict") or "").lower() in ("clean", "fixed")
                         and (x.get("pass2_by_fallback") or str(x.get("side") or "").strip().lower() not in ("", _ms1289))
                         for x in _ps1289)
            if not _pass2:
                errs.append(f"lifecycle {olc}->{nlc} claim before CLAIMABLE/pass2 (A-1289 mirror): {p}"); continue
        if nlc in ("CLAIMED", "RUNNING") and olc in ("PLANNED", "PENDING", "HELD", "CLAIMABLE"):
            _miss = [k for k in ("claimed_by", "claimed_at", "kill_at") if not _fld(k)]
            if _miss:
                errs.append(f"lifecycle {olc}->{nlc} without claim marks {_miss} (plain-state claim bypass, r-1838): {p}"); continue
        if nlc in ("SUBMITTED", "SEALED") and olc in ("CLAIMABLE", "CLAIMED", "RUNNING"):
            _miss = [k for k in ("seal_output", "done_at") if not _fld(k) and not (k == "seal_output" and _fld("seal_evidence"))]
            if _miss:
                errs.append(f"lifecycle {olc}->{nlc} without seal marks {_miss} (plain-state seal bypass, r-1838): {p}"); continue
        seen, frontier = {olc}, [olc]
        while frontier:
            cur = frontier.pop()
            for nxt in LC_EDGES.get(cur, set()):
                if nxt not in seen: seen.add(nxt); frontier.append(nxt)
        if nlc not in seen:
            errs.append(f"lifecycle regression {olc}->{nlc} not reachable: {p}")
    return errs

def result_freshness_errs(paths, contents):
    """watchdog1048 answering r-1045 (3rd occurrence, major L3xI3=9): a submit
    note in the same manifest as its instance must not carry a stale result:
    BLOCKED/KILLED/FAILED text beside a SUBMITTED/DONE lifecycle, nor a
    submitted/done result beside BLOCKED/KILLED. Note without its instance in
    the manifest is the split-seal rule's case, not this one."""
    errs = []
    inst_lc = {}
    for p in paths:
        if isinstance(p, str) and INSTANCE_RX.search(p):
            lc, _ = _lc((contents or {}).get(p) or "")
            inst_lc[p.rsplit("/", 1)[-1][:-3]] = lc
    for p in paths:
        if not isinstance(p, str): continue
        m = SUBMIT_RX.search(p)
        if not m: continue
        iid, lc = m.group(2), inst_lc.get(m.group(2))
        if not lc: continue
        text = (contents or {}).get(p)
        if text is None:
            errs.append(f"submit note result-freshness unproven (no content given): {p}"); continue
        rm = re.search(r"(?mi)^result:\s*(.+)$", text)
        if not rm:
            errs.append(f"submit note missing result line: {p}"); continue
        res = rm.group(1).strip().upper()
        stale_bad = res.startswith(("BLOCKED", "KILLED", "FAILED"))
        stale_good = res.startswith(("SUBMITTED", "DONE", "SEALED"))
        if stale_bad and lc in ("SUBMITTED", "SEALED", "IN_REVIEW", "DONE"):
            errs.append(f"submit note stale result {res[:40]!r} beside lifecycle {lc}: {p}")
        if stale_good and lc in ("BLOCKED", "KILLED", "CLAIMABLE", "CLAIMED", "RUNNING"):
            errs.append(f"submit note result {res[:40]!r} ahead of lifecycle {lc}: {p}")
    return errs

def _history(text):
    if not text or not text.startswith("---"): return []
    fm = _fm(text)
    m = re.search(r"(?m)^history:\s*$", fm)
    if not m: return []
    out = []
    for line in fm[m.end():].splitlines():
        if line.startswith("- "): out.append(line[2:].strip())
        elif line.strip() and not line.startswith((" ", "\t")): break
    return out

# pipeline-next0600 rule 27 (C110 mirror, r-2199 A-806 / r-2204 ask):
# jobs.py write() refuses INVALIDATED/CANCELLED/KILLED/FAILED without a
# reasoned history move line, but the Noema pipeline writes lifecycle
# transitions through direct gh_batch manifests, not jobs.py -- planted
# bare CLAIMED->KILLED / PENDING->INVALIDATED / ->CANCELLED validated []
# here. Mirror: a transition into a dead-end state must append a NEW
# front-matter history entry "OLD->DEAD <reason>" (>=3 words after the
# arrow state; a pre-existing line from an earlier kill cycle does not
# count), a same-lifecycle dead-end edit must already carry one (the
# A-805 reason-line repair), and a NEW instance minted straight into a
# dead-end state must carry one. Body-appended lines do not count
# (_history reads front matter only, A-551 shape).
DEAD_END = {"INVALIDATED", "CANCELLED", "KILLED", "FAILED"}
def _dead_reasoned(entry, nlc):
    m = re.search(r"->" + nlc + r"\b[:\s]+(.+)$", entry)
    return bool(m) and len(m.group(1).split()) >= 3
def _dead_end_err(old, new, olc, nlc, p):
    if nlc not in DEAD_END: return None
    oh, nh = _history(old or ""), _history(new or "")
    if olc is not None and olc != nlc:
        app = nh[len(oh):] if nh[:len(oh)] == oh else []
        if any(_dead_reasoned(e, nlc) for e in app): return None
        return (f"lifecycle {olc}->{nlc} dead-end without newly appended "
                f"reasoned history line '{olc}->{nlc} <reason>' (C110 mirror, A-806): {p}")
    if any(_dead_reasoned(e, nlc) for e in nh): return None
    return (f"lifecycle {nlc} dead-end without reasoned history line "
            f"'-> {nlc} <reason>' (C110 mirror, A-806): {p}")
def dead_end_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        new = (contents or {}).get(p)
        if new is None: continue
        nlc, _ = _lc(new)
        if not nlc: continue
        if existing is not None and p in existing:
            old = (existing_contents or {}).get(p)
            if old is None: continue  # lifecycle rule refuses unproven
            olc, _ = _lc(old)
            e = _dead_end_err(old, new, olc, nlc, p)
        else:
            e = _dead_end_err(None, new, None, nlc, p)
        if e: errs.append(e)
    return errs

# pipeline-next0710 rule 28: mint-straight-open critique gate. The
# PENDING->CLAIMABLE flip checks critique_ok (A-551), but a NEW instance
# is skipped by lifecycle_errs (not in tree), so minting straight into
# CLAIMABLE/CLAIMED/SUBMITTED with pass 1 only validated [] planted --
# pass-2 non-minting approval bypassed by minting past the flip.
OPEN_OR_LATER = {"CLAIMABLE", "CLAIMED", "RUNNING", "SUBMITTED",
                 "SEALED", "IN_REVIEW", "DONE"}
def new_mint_errs(paths, existing, contents):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        if existing is not None and p in existing: continue
        new = (contents or {}).get(p)
        if new is None: continue  # duplicate-key rule refuses unproven
        nlc, _ = _lc(new)
        if nlc not in OPEN_OR_LATER: continue
        m = re.search(r"(?m)^run_kind:\s*(.+?)\s*$", _fm(new))
        if not m or m.group(1).strip("'\"") != "test": continue
        try:
            import yaml as _yaml
            _mc = _load_sibling("mint_critique")
            _ok = bool(_mc) and _mc.critique_ok(_yaml.safe_load(_fm(new)) or {})
        except Exception:
            _ok = False
        if not _ok:
            errs.append(f"new test instance minted straight {nlc} without critique gate "
                        f"(pass 1 + non-minting pass >=2 clean/fixed; mint PENDING for pass 2, rule 28): {p}")
    return errs

# pipeline-next1005 rule 29 (GAPS-1336b mirror, r-2259): jobs.py write()
# refuses non-positive-integer estimated_minutes and mint_critique C22
# flags it at critique time, but direct gh_batch manifests bypass both --
# planted PENDING instances with estimated_minutes soon/1.5/true/0/-5/'8'
# all validated [] here. The picker sorts the raw estimate in its
# candidate tuple, so one garbage value TypeErrors pickup lane-wide and
# 0/negative distorts order/kill bucket. Mirror write() exactly: when
# present and non-empty the mark must be a bare positive integer token
# (quoted digit-string refused, as write() refuses str); absent/empty
# stays allowed (picker default 10, adopted instances carry none).
# Repair = stamp the positive integer estimate from the type file.
def estimated_errs(paths, existing, contents):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        new = (contents or {}).get(p)
        if new is None: continue  # duplicate-key rule refuses unproven
        m = re.search(r"(?m)^estimated_minutes:\s*(.*?)\s*$", _fm(new))
        if not m: continue
        v = m.group(1).strip()
        if v in ("", "''", '\"\"', "null", "~"): continue
        core = re.sub(r"\s+#.*$", "", v).strip()
        if not (re.fullmatch(r"\+?[0-9]+", core) and int(core) >= 1):
            errs.append(f"estimated_minutes {v!r} is not a positive integer "
                        f"(picker sorts the raw estimate; stamp the integer estimate from the type file, rule 29): {p}")
    return errs

# pipeline-next1100 rule 30 (deadline batch mirror, n-2957 census-first
# promise): jobs.py write() refuses a non-ISO deadline and mint_critique
# C41 flags it at critique time, but direct gh_batch manifests bypass
# both -- planted PENDING instances with deadline soon/123/1.5/true/
# 2026-13-99/12/18/2026 all validated [] here. The picker sorts the raw
# deadline in its candidate tuple (jobs next_for), so an int deadline
# TypeErrors pickup lane-wide on a priority tie and a garbage string
# silently reorders it. Census 2026-12-18: deadline '' on 1133,
# '2026-12-16' on 1, absent on 5 -- clean by convention only, so no
# landed shape is refused. Mirror write() exactly: when present and
# non-empty the mark must parse as an ISO date/datetime (quoted ISO
# string allowed, as write() accepts the parsed string); absent/empty/
# null stays allowed (picker default '9999', adopted instances).
# Repair = stamp an ISO date (YYYY-MM-DD) or clear it.
def deadline_errs(paths, existing, contents):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        new = (contents or {}).get(p)
        if new is None: continue  # duplicate-key rule refuses unproven
        m = re.search(r"(?m)^deadline:\s*(.*?)\s*$", _fm(new))
        if not m: continue
        v = m.group(1).strip()
        if v in ("", "''", '\"\"', "null", "~"): continue
        core = re.sub(r"\s+#.*$", "", v).strip().strip("'\"")
        try:
            import datetime as _dt
            _dt.datetime.fromisoformat(core.replace("Z", "+00:00")); _ok = True
        except ValueError:
            _ok = False
        if not _ok:
            errs.append(f"deadline {v!r} is not an ISO date "
                        f"(picker sorts the raw deadline; stamp an ISO date YYYY-MM-DD or clear it, rule 30): {p}")
    return errs

def mint_reset_errs(paths, existing, contents, existing_contents=None):
    """watchdog1108 rule 14: duplicate mint overwriting a landed instance."""
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p): continue
        if existing is None or p not in existing: continue
        old = (existing_contents or {}).get(p)
        if old is None: continue  # lifecycle rule already refuses unproven
        oh, nh = _history(old), _history((contents or {}).get(p) or "")
        if not oh: continue
        nlc, _ = _lc((contents or {}).get(p) or "")
        if nh and nh[0] != oh[0] and nh[0].endswith("minted"):
            errs.append(f"duplicate mint reset: history mint entry {oh[0]!r} -> {nh[0]!r} (instance already landed, drop the copy): {p}")
        elif nlc in ("PLANNED", "PENDING", "HELD", "CLAIMABLE") and len(nh) < len(oh):
            errs.append(f"duplicate mint reset: mint-state {nlc} copy history {len(nh)} < landed {len(oh)} (instance already landed, drop the copy): {p}")
    return errs

def pipeline_errs(paths, contents):
    """watchdog1148 rule 15: PIPELINE.md splice refusal. pipeline.py writes
    atomically and selftests one header, yet landed PIPELINE.md at 850b84ff
    carried 3 '# PIPELINE' headers (16:45:40 summary spliced over the
    16:46:51 generation twice) -- a batch-landing splice, ungated. A
    generated file with !=1 header is two generations in one file; refuse
    at landing, regenerate single-copy, re-land."""
    errs = []
    for p in paths:
        if not isinstance(p, str) or not p.endswith("plans/plan/PIPELINE.md"):
            continue
        text = (contents or {}).get(p)
        if text is None:
            errs.append(f"PIPELINE single-generation check unproven (no content given): {p}"); continue
        n = len(re.findall(r"(?m)^# PIPELINE\b", text))
        if n != 1:
            errs.append(f"PIPELINE.md has {n} '# PIPELINE' headers, want exactly 1 (spliced generations; rerun pipeline.py): {p}")
    return errs

# objquest3 rule 16: work-claim pairing for singleton shared objects.
# Drop 4 red: three Noema streams (queueR305, watchdog1718, objquest1)
# built the same dashboard/review work in parallel; batch gate refused
# note collisions only after the work was duplicated. Claim-first existed
# for types (claim.py) and note ids (alloc lock) but not for owed-list
# singleton objects. A manifest touching OBJECT_DASHBOARD.md or
# OBJECT_REGISTER.md must carry plans/hq/_workclaims/<slug>.lock whose
# JSON {slug, stream, at, ttl_min} matches the touched slug; landing the
# lock alone first is the claim. An unexpired lock in the tree held by
# another stream refuses (existing content required to prove expiry).
# objquest5: n-2273 duplicate-unit-no-workclaim -- objquest4 and
# watchdog1805 built rule17 parity in parallel because claim slugs covered
# only dashboard/register. Checker/gate objects are singletons too.
# objquest19: twin pointer OBJECT_DASHBOARD_noema.md had no slug, so a
# drop landed there ungated (twin-object red, objquest9/18). Same slug:
# one object, one claim, whichever file a stream touches.
SINGLETONS = {"plans/plan/OBJECT_DASHBOARD.md": "object-dashboard",
              "plans/plan/OBJECT_DASHBOARD_noema.md": "object-dashboard",
              "plans/plan/OBJECT_REGISTER.md": "object-register",
              "plans/core/jobs/batch_gate.py": "batch-gate",
              "plans/core/jobs/lane_wake.py": "lane-wake",
              "plans/core/jobs/jobs.py": "jobs-engine",
              # objquest89: pipeline.py had no slug, so objquest83/85/87/88
              # each invented a pipeline-* lock and edited the same file
              # in 25m with zero mutual exclusion [lock-slug-per-stream].
              "plans/core/jobs/pipeline.py": "pipeline"}
WORKCLAIM_RX = re.compile(r"(^|/)hq/_workclaims/([a-z0-9-]+)\.lock$")

def _wc_parse(text):
    try:
        d = json.loads(text or "")
        at = dt.datetime.fromisoformat(str(d["at"]).replace("Z", "+00:00"))
        if at.tzinfo is None: at = at.replace(tzinfo=dt.timezone.utc)
        return d, at
    except Exception:
        return None, None

def workclaim_errs(paths, existing, contents, existing_contents=None, now=None):
    errs = []
    now = now or dt.datetime.now(dt.timezone.utc)
    if isinstance(now, (int, float)):
        now = dt.datetime.fromtimestamp(now, dt.timezone.utc)
    pathset = {p for p in paths if isinstance(p, str)}
    for p in pathset:
        m = WORKCLAIM_RX.search(p)
        if m:
            d, at = _wc_parse((contents or {}).get(p))
            if d is None:
                errs.append(f"work-claim lock unproven/bad JSON (need slug/stream/at): {p}")
            elif d.get("slug") != m.group(2) or not d.get("stream"):
                errs.append(f"work-claim lock slug/stream mismatch filename: {p}")
            old = (existing_contents or {}).get(p)
            if old is not None and d is not None:
                od, oat = _wc_parse(old)
                if od and oat and od.get("stream") != d.get("stream"):
                    ttl = float(od.get("ttl_min") or 30)
                    if (now - oat).total_seconds() < ttl * 60:
                        errs.append(f"work-claim held by {od.get('stream')} until ttl {ttl:g}m expires (claim-first, take another unit): {p}")
    for p in pathset:
        for suffix, slug in SINGLETONS.items():
            if p.endswith(suffix):
                lock = p.split("plans/")[0] + f"plans/hq/_workclaims/{slug}.lock"
                if lock not in pathset:
                    errs.append(f"singleton {slug} without work-claim lock in same manifest (claim-first, objquest3): {p} needs {lock}")
    return errs


# objquest4 rule 17: TLDR/note action binding (Hadi 17:11/17:23, O19).
# A new Noema inbox note is a worker report: it must carry exactly one
# found: line and one did: line, and did: must bind to a real object --
# a path in this manifest or the existing tree, a note id, or a commit
# hex. did: none / fake path / missing lines refuse, so a report that
# caused no landed action cannot land as if it did. Enforced when note
# content is given (main() loads note content, watchdog1805 -- without
# that load the CLI gate was toothless); no-content library callers skip.
def note_action_errs(paths, existing, contents):
    errs = []
    pathset = {p for p in paths if isinstance(p, str)}
    pool = pathset | set(existing or ())
    for p in pathset:
        m = NOTE_RX.search(p)
        if not m or m.group(2).lower() != "noema":
            continue
        if existing is not None and p in existing:
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue
        for k in ("found", "did"):
            got = re.findall(rf"(?m)^{k}: (.+)$", text)
            if len(got) != 1:
                errs.append(f"note needs exactly one {k}: line (found {len(got)}; TLDR action binding rule 17): {p}")
        did = re.findall(r"(?m)^did: (.+)$", text)
        if len(did) == 1:
            v = did[0].strip()
            if re.match(r"(?i)none\b", v):
                errs.append(f"note did: none refuses (every TLDR lands an action, rule 17): {p}")
            else:
                toks = re.findall(r"[A-Za-z0-9_./-]+", v)
                bound = any(t in pool or any(q.endswith("/" + t) or q == t for q in pool)
                            or re.fullmatch(r"[0-9a-f]{7,40}", t)
                            or re.fullmatch(r"[nr]-\d+", t) for t in toks)
                if not bound:
                    errs.append(f"note did: binds to no path/id/sha in manifest or tree (fake action, rule 17): {p} did: {v[:80]}")
    return errs

# objquest5 rule 18: expiry binding (queueR309 expiry-not-enforced).
# A temporary degradation in code with a prose expiry stayed live until a
# queue remembered it. Now: a .py file in the manifest whose content says
# "temporary degradation" / "TEMPORARY:" must carry an "expiry:" line --
# an ISO date/datetime (refused once past) or "expiry: when <path> lands"
# with <path> already in manifest/tree (refused: the event already
# happened, restore the refusal instead of re-landing the degradation).
# batch_gate.py and jobcommit.py are exempt: both carry these plants
# as strings (objquest24 carrier parity; mirror_check binds the pair).
EXPIRY_RX = re.compile(r"(?mi)^\s*#?\s*expiry:\s*(.+)$")
TEMP_RX = re.compile(r"(?i)temporary degradation|TEMPORARY:")
def expiry_errs(paths, existing, contents, now=None):
    errs = []
    now = now or dt.datetime.now(dt.timezone.utc)
    if isinstance(now, (int, float)):
        now = dt.datetime.fromtimestamp(now, dt.timezone.utc)
    pool = {p for p in paths if isinstance(p, str)} | set(existing or ())
    for p in pool:
        if not p.endswith(".py") or p.endswith("batch_gate.py") or p.endswith("jobcommit.py"):
            continue
        if p not in {q for q in paths if isinstance(q, str)}:
            continue
        text = (contents or {}).get(p)
        if text is None or not TEMP_RX.search(text):
            continue
        got = EXPIRY_RX.findall(text)
        if len(got) != 1:
            errs.append(f"temporary degradation without exactly one expiry: line (rule 18): {p}"); continue
        v = got[0].strip()
        m = re.match(r"when\s+(\S+)\s+lands$", v)
        if m:
            if any(q == m.group(1) or q.endswith("/" + m.group(1)) for q in pool):
                errs.append(f"expiry event already landed, degradation expired (rule 18): {p} expiry when {m.group(1)} lands")
            continue
        try:
            when = dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
            if when.tzinfo is None: when = when.replace(tzinfo=dt.timezone.utc)
        except Exception:
            errs.append(f"expiry: unparseable, want ISO date or 'when <path> lands' (rule 18): {p} expiry: {v[:60]}"); continue
        if when <= now:
            errs.append(f"expiry: {v} already past, temporary degradation expired (rule 18): {p}")
    return errs

# queueR312 rule 19: append-only asset registry (n-2281 clobber: a stale-base
# batch landed registry-test-noema.json holding only ADOPT-U4, silently
# deleting DONE entries U1/U2/U3; queueR311 restored them from seal blobs).
# A manifest touching plans/context/assets/registry*.json must parse as
# {entries: [...]}, carry no duplicate entry id, and preserve every existing
# entry verbatim (same id, same dict) -- appends only. Overwrite without
# existing content given is refused unproven (gh_batch fetches it push-time).
REGISTRY_RX = re.compile(r"(^|/)plans/context/assets/registry[^/]*\.json$")
def _reg_entries(text):
    try:
        d = json.loads(text or "")
        es = d["entries"]
        if not isinstance(es, list): return None
        ids = [e.get("id") for e in es]
        if any(not isinstance(i, str) or not i for i in ids): return None
        return es, ids
    except Exception:
        return None
def registry_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not REGISTRY_RX.search(p):
            continue
        got = _reg_entries((contents or {}).get(p))
        if got is None:
            errs.append(f"registry unparseable or entries/id shape bad (rule 19): {p}"); continue
        es, ids = got
        if len(ids) != len(set(ids)):
            errs.append(f"registry duplicate entry id (rule 19): {p}"); continue
        if existing is None or p not in existing:
            continue
        old = (existing_contents or {}).get(p)
        if old is None:
            errs.append(f"registry overwrite unproven (no existing content, append-only unchecked, rule 19): {p}"); continue
        ogot = _reg_entries(old)
        if ogot is None:
            errs.append(f"existing registry unparseable, cannot prove append-only (rule 19): {p}"); continue
        new_by_id = {e["id"]: e for e in es}
        for e in ogot[0]:
            if e["id"] not in new_by_id:
                errs.append(f"registry entry {e['id']} deleted (append-only, rule 19): {p}")
            elif new_by_id[e["id"]] != e:
                errs.append(f"registry entry {e['id']} mutated (append-only, rule 19): {p}")
    return errs

# queueR323 rule 20: checker-without-consumer (third instance in one
# evening: deviation_check queueR317, mirror_check queueR322 -- each
# landed, each sat unwired until a later stream noticed; live audit
# 2026-12-17 found 2 older orphans, isolation_check + skill_bias_check,
# referenced only in notes/reviews, never by an executable consumer).
# A NEW plans/core/jobs/<name>_check(s).py must land in the same
# manifest as an executable consumer naming it: a .py file importing
# or invoking it, or a catalog type file (job_types/<group>/*.md, not
# _reviews/_plan_jobs/_claims/_writer) whose check command names it.
# An inbox note naming it is prose, not a consumer. Edits to an
# existing checker are exempt (its consumer already landed or its
# orphan debt is named, not retro-refused here).
CHECKER_RX = re.compile(r"(^|/)plans/core/jobs/([a-z0-9_]+_checks?)\.py$")
_NONCONSUMER = ("/_reviews/", "/_plan_jobs/", "/_claims/", "/_writer/",
                "/_retired", "/_gate_attacks/", "/_later/", "/_skills/",
                "/inbox_noema/", "/inbox_ravi/", "/lane_tldr/", "/lane_wakeup/")
def consumer_errs(paths, existing, contents):
    errs = []
    pathset = [p for p in paths if isinstance(p, str)]
    for p in pathset:
        m = CHECKER_RX.search(p)
        if not m:
            continue
        if existing is None:
            errs.append(f"new checker consumer unproven (no tree given, rule 20): {p}")
            continue
        if not existing:
            continue  # empty tree = gh_batch pre-flight shape; push-time gate binds
        if p in existing:
            continue
        name = m.group(2)
        wired = False
        for q in pathset:
            if q == p or any(s in q for s in _NONCONSUMER):
                continue
            if not (q.endswith(".py") or ("/job_types/" in q and q.endswith(".md"))):
                continue
            text = (contents or {}).get(q)
            if text and (f"{name}.py" in text
                         or re.search(rf"\b(import|from)\s+{name}\b", text)):
                wired = True
                break
        if not wired:
            errs.append(f"new checker without executable consumer in same "
                        f"manifest (rule 20): {p} -- wire it into pipeline/"
                        f"batch_gate/jobcommit/lane_wake/jobs or a type "
                        f"deliverable check in this commit")
    return errs

# objquest28 rule 21: input-landed mirror (r-1330). Ravi's jobcommit
# refuses/auto-adds when a CLAIMABLE instance pins an input that has not
# landed (R8 race: instance landed 01:04Z, pinned REF 01:07Z, lane
# claimed in between and BLOCKED on a phantom regression). Noema's
# batch route had no such gate: planted CLAIMABLE instance pinning an
# unlanded REF validated [] (objquest28). A CLAIMABLE instance in the
# manifest may land only when every source pin is already landed at the
# pinned blob (existing_shas from the push-time tree / remote map) or
# rides this same manifest at the pinned blob. No auto-add here: the
# manifest is explicit, so refuse naming the pin to add or repin.
# Only the CLAIMABLE release moment is gated; later lifecycle edits
# were gated when they were released.
PIN_RX = re.compile(r"path:\s*[\"']?([^\s\"',}]+)[\"']?\s*,?\s*\n?\s*sha:\s*[\"']?([0-9a-f]{7,40})")
def _pin_blob(text):
    data = text.encode() if isinstance(text, str) else text
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
def pin_landed_errs(paths, existing, contents, existing_shas=None):
    # queueR373 mirror of gh_batch queueR372 fix: empty existing + no
    # shas = gh_batch pre-flight shape; push-time gate re-runs with the
    # real tree+shas and binds there. Without this, pre-flight refused
    # EVERY CLAIMABLE pin as absent (n-2375 landing refusal 2).
    if existing is not None and not existing and existing_shas is None:
        return []
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue  # duplicate-key check already refuses unproven
        m = re.match(r"---\n(.*?)\n---", text, re.S)
        fm = m.group(1) if m else ""
        if not re.search(r"^lifecycle:\s*CLAIMABLE\b", fm, re.M):
            continue
        src = re.search(r"^source:\s*\n((?:[ -].*\n?)*)", fm, re.M)
        for path, sha in PIN_RX.findall(src.group(1) if src else ""):
            if path.startswith("section-zero/"):
                full = path
            elif path.startswith("plans/"):
                full = "section-zero/jobs/" + path
            else:
                full = "section-zero/jobs/plans/" + path
            landed = (existing_shas or {}).get(full) or ""
            if landed.startswith(sha):
                continue
            ride = (contents or {}).get(full)
            if ride is not None and _pin_blob(ride).startswith(sha):
                continue
            if existing is None:
                errs.append(f"CLAIMABLE pin landed unproven (no tree given, rule 21): {p} pins {path}@{sha[:12]}")
            elif full in existing and existing_shas is None:
                errs.append(f"CLAIMABLE pin blob unproven (tree paths without shas, rule 21): {p} pins {path}@{sha[:12]} -- gate must pass existing_shas")
            else:
                errs.append(f"CLAIMABLE instance pins unlanded input (rule 21): {p} pins {path}@{sha[:12]} (landed {landed[:12] or 'absent'}) -- land the pinned input in this manifest at the pinned blob, or repin")
    return errs


# n-2359 rule 22: resp routed-binding invocation (see docstring). The
# owned-item token shape is resp_bind_check's OWNED, imported from the
# sibling file when present (one shared definition). sprint0756: a
# standalone copy of this file (n-3125 verified the unpatched fetch as a
# single extracted file) has no sibling, so the bound-resp selftest
# assert failed and every resp manifest refused "unloadable" -- the
# check must not depend on deployment shape. The embedded fallback is
# byte-identical to resp_bind_check.OWNED and the selftest plants a
# drift assert (fallback pattern == sibling pattern) so the two can
# never silently diverge in-tree.
_OWNED_FALLBACK = re.compile(r"\bA-\d+\b|\b[rn]-\d{3,}\b|(?:plans/)?job_types/_later/[A-Za-z0-9._-]+\.md|(?:plans/)?job_instances/[A-Za-z0-9._-]+")
def _resp_bind_owned_rx():
    mod = _load_sibling("resp_bind_check")
    return mod.OWNED if mod is not None else _OWNED_FALLBACK

def resp_bind_errs(paths, existing, contents, existing_contents=None):
    errs = []
    pathset = {p for p in paths if isinstance(p, str)}
    pool = pathset | set(existing or ())
    asks_txt = None
    for src in (contents, existing_contents):
        for k, v in (src or {}).items():
            if isinstance(k, str) and k.endswith("plans/hq/asks.jsonl") and v is not None:
                asks_txt = v
    asks_in_pool = any(p.endswith("plans/hq/asks.jsonl") for p in pool)
    owned_rx = None
    for p in sorted(pathset):
        if not LANE_RESP_RX.search(p):
            continue
        if existing is not None and p in existing:
            continue  # existing resp exempt (rule 4 mirror, corrections)
        text = (contents or {}).get(p)
        if text is None:
            continue  # rule 4 already refuses content-unproven
        if owned_rx is None:
            owned_rx = _resp_bind_owned_rx()
            if owned_rx is None:
                errs.append(f"lane resp routed-binding unproven (resp_bind_check unloadable, rule 22): {p}")
                continue
        routed = [(f"a-line {m.group(1)}", m.group(2))
                  for m in re.finditer(r"(?m)^a(\d+): routed (.+)$", text)]
        fr = re.findall(r"(?m)^findings routed: (.+)$", text)
        tldr = p[: -len("-resp.md")] + ".md"
        ttext = (contents or {}).get(tldr)
        t_asks = []
        if ttext:
            tf = re.findall(r"(?m)^findings: (.+)$", ttext)
            t_asks = re.findall(r"\bA-\d+\b", tf[0]) if tf else []
        if len(fr) == 1 and fr[0].strip().lower() != "none":
            routed.append(("findings routed", fr[0]))
            for aid in sorted(set(t_asks)):
                if aid not in fr[0]:
                    errs.append(f"lane resp findings routed drops {aid} named in TLDR findings "
                                f"(carry the owned ask id into the resp, rule 22): {p}")
        elif t_asks:
            errs.append(f"lane resp findings routed none/missing but TLDR findings name "
                        f"{sorted(set(t_asks))} (rule 22): {p}")
        for what, body in routed:
            toks = owned_rx.findall(body)
            if not toks:
                errs.append(f"lane resp {what} routed to a person/place with no owned item "
                            f"(cite an existing A-<n> ask, r-/n- note, job_types/_later/<TYPE>.md "
                            f"or job_instances/<id>; add the ask first if none exists, rule 22): {p} {body!r}")
                continue
            for tok in toks:
                if re.fullmatch(r"A-\d+", tok):
                    if asks_txt is not None:
                        if f'"id": "{tok}"' not in asks_txt:
                            errs.append(f"lane resp {what} cites {tok} but no such ask in hq/asks.jsonl (rule 22): {p}")
                    elif not asks_in_pool:
                        errs.append(f"lane resp {what} cites {tok} but hq/asks.jsonl is in neither "
                                    f"manifest nor tree (fail closed, rule 22): {p}")
                elif re.fullmatch(r"[rn]-\d+", tok):
                    inbox = "inbox_ravi" if tok[0] == "r" else "inbox_noema"
                    if not any(re.search(rf"/hq/{inbox}/{tok}(-[^/]*)?\.md$", q) for q in pool):
                        errs.append(f"lane resp {what} cites {tok} but no such note in hq/{inbox}/ "
                                    f"tree or manifest (rule 22): {p}")
                else:  # _later / job_instances path token
                    suffix = tok[len("plans/"):] if tok.startswith("plans/") else tok
                    if not any(q.endswith("plans/" + suffix) or q.endswith("/" + suffix) for q in pool):
                        errs.append(f"lane resp {what} cites {tok} but that file is not in tree "
                                    f"or manifest (rule 22): {p}")
    return errs

# watchdog0353 rules 23+24: role-claim + experience binding, mirrored
# from Noema pusher (watchdog0348 role gate, watchdog0353 experience
# gate; r-1585/r-1605, n-2422/n-2424). Role: Reviews lane claimed
# builder-role PANEL-IMAGE twice and SEG-DRAFT-U7S1-noema-REG1
# (Reviews-0208, KILLED at kill_at) while reviewer work sat CLAIMABLE;
# new claim lane-role != instance role refused, Learning fallback and
# seal of landed claim exempt. Experience: post-20261217-0300 accept
# on a picked job without exactly one well-formed experience: line
# refused (lesson_exit_check EXPERIENCE_FROM shape); existing resp
# and pre-cutover exempt.
EXPERIENCE_FROM="20261217-0300"
LANE_ROLE={"Reviews":"reviewer","Execute":"builder","Forward":"builder"}
def role_claim_errs(paths, existing, contents, existing_contents):
    # watchdog0348: reviewer lane claimed builder PANEL job twice
    # (Reviews-0238 killed, Reviews-0338 submitted) while reviewer-role
    # LEGIBILITY-U8-noema-R10 sat CLAIMABLE. New claim whose lane role
    # != instance role refused; Learning (condenser fallback) exempt;
    # seal of an already-landed claim (same claimed_by) exempt.
    errs=[]
    for p in paths:
        if not INSTANCE_RX.search(p): continue
        text=(contents or {}).get(p)
        if text is None: continue
        role=re.search(r"(?m)^role:\s*(\w+)",text)
        by=re.search(r"(?m)^claimed_by:\s*'?([A-Za-z]+)-",text)
        if not role or not by: continue
        lane_role=LANE_ROLE.get(by.group(1))
        if not lane_role or lane_role==role.group(1): continue
        old=(existing_contents or {}).get(p) or ""
        if re.search(r"(?m)^claimed_by:\s*'?"+by.group(1)+r"-",old): continue
        errs.append(f"role-claim mismatch: {by.group(1)} lane ({lane_role}) claims role:{role.group(1)} instance {p} -- route to {role.group(1)} lane")
    return errs

# watchdog0353 experience gate (r-1585, RESPOND v15 / lesson_exit_check
# EXPERIENCE_FROM=20261217-0300): shared batch_gate and this pusher both
# carried zero experience binding, so a post-cutover accept on a picked
# job missing its experience: line landed (TestB 0323/0326/0335 shape).
# Own RX covering lane_wakeup too: LANE_RESP_RX here is lane_tldr-only
# (mirror lag vs shared batch_gate lane_(tldr|wakeup)) -- widening it
# would suddenly bind RESP_KEYS/session-log rules to wakeup resps, a
# separate change; this gate binds only the experience line.
EXP_RESP_RX=re.compile(r"(^|/)hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+-resp\.md$")
EXPERIENCE_FROM="20261217-0300"

def experience_errs(paths, existing, contents):
    errs=[]
    for p in paths:
        if not LANE_RESP_RX.search(p): continue
        if existing is not None and p in existing: continue
        text=(contents or {}).get(p)
        if text is None: continue
        # objquest118: key-shape evasion -- "decision:accept" (no space),
        # tab after colon, leading space, or "Decision:" all read as no
        # decision line and skipped the gate [experience-key-shape].
        # Key match is whitespace/case tolerant for every field read here.
        get=lambda k:[m.group(1) for x in text.splitlines()
                      for m in [re.match(r"\s*"+re.escape(k)+r"\s*:\s?(.*)$",x,re.I)] if m]
        # objquest112: decision spelling evasion -- "Accept", trailing
        # space, or a reject line before an accept line all read as
        # not-accept and skipped the gate [experience-decision-spelling].
        # Any decision line normalising to accept binds the gate.
        if "accept" not in [d.strip().lower() for d in get("decision")]: continue
        pk=get("picked"); m=re.search(r"\(([A-Z0-9-]+)@v\d+\)",pk[0]) if pk else None
        # objquest97: cutover stem = max(self-reported re:, filename stamp)
        # -- a post-cutover resp filename carrying a pre-cutover re: stem
        # evaded the gate [experience-stem-re-only]; filename is not
        # self-reported inside the file it names.
        _fn=re.search(r"(\d{8}-\d{4})-resp\.md$",p)
        stem=max((get("re") or [""])[0], _fn.group(1) if _fn else "")
        exps=get("experience")
        if stem and stem<EXPERIENCE_FROM and not exps: continue
        if not m:
            # objquest104: picked naming a job without (TYPE@vN) evaded
            # the gate entirely [experience-picked-unbound] -- validate
            # binds picked: count + TLDR copy, never its shape. Fail
            # closed post-cutover; picked: none (no job) stays exempt.
            if pk and not re.match(r"none\b",pk[0].strip()):
                errs.append(f"experience gate: picked shape unbound {pk[0]!r}, want '<instance> (<TYPE>@v<N>) ...' so the experience type can bind: {p}")
            continue
        if len(exps)!=1:
            errs.append(f"experience gate: accept on {m.group(1)} needs exactly one experience: line (none|upgrade|minor|later-feature | type: {m.group(1)} ...), got {len(exps)}: {p}"); continue
        e=re.fullmatch(r"(none|upgrade|minor|later-feature) \| type: ([A-Z0-9-]+)(.*)",exps[0])
        if not e:
            errs.append(f"experience gate: shape refuses {exps[0]!r}: {p}"); continue
        kind,typ,rest=e.group(1),e.group(2),e.group(3)
        if typ!=m.group(1):
            errs.append(f"experience gate: type {typ} != picked type {m.group(1)}: {p}")
        if kind=="none":
            fr=" ".join(get("findings routed"))
            if re.search(r"\[L:(fm|body|check)\b",fr) or ("_later/"+typ+".md") in fr:
                errs.append(f"experience gate: none but findings routed raise a finding on {typ}: {p}")
        elif kind=="upgrade":
            if not re.fullmatch(r" \| .{10,}? \| commit: \S{4,}",rest):
                errs.append(f"experience gate: upgrade needs | <what changed> | commit: <JOBID or sha>: {p}")
        else:
            pm=re.fullmatch(r" \| (.{10,}?) \| L[x\u00d7]I=(\d{1,2}) \| parked: (\S+)",rest)
            if not pm:
                errs.append(f"experience gate: {kind} needs | <text> | L\u00d7I=<n> | parked: plans/job_types/_later/{typ}.md: {p}")
            else:
                n=int(pm.group(2))
                if kind=="minor" and n>=9: errs.append(f"experience gate: minor L\u00d7I={n} >=9 must be upgrade: {p}")
                if not re.fullmatch(r"(plans/)?job_types/_later/"+re.escape(typ)+r"\.md",pm.group(3)):
                    errs.append(f"experience gate: parked path {pm.group(3)} is not job_types/_later/{typ}.md: {p}")
                else:
                    pool=set(existing or ())|set(paths)
                    suffix="plans/job_types/_later/"+typ+".md"
                    if existing is not None and not any(q.endswith(suffix) for q in pool):
                        errs.append(f"experience gate: parked file {suffix} not in tree/manifest: {p}")
                    ride=[(contents or {}).get(q) for q in paths if q.endswith(suffix)]
                    if ride and ride[0] is not None:
                        hit=any(pm.group(1) in line and (f"L\u00d7I={n}" in line or f"LxI={n}" in line) and (kind!="later-feature" or "feature" in line.lower()) for line in ride[0].splitlines())
                        if not hit: errs.append(f"experience gate: {kind} text not verbatim+score in riding parked file: {p}")
    return errs

# tldr0753 rule 26: stamp gate (see docstring). Cutover stem like rule 24
# so historical/in-flight resps keep their shape; new resps bind.
STAMP_FROM="20261218-0800"
def stamp_errs(paths, existing, contents, existing_contents=None):
    errs=[]
    for p in paths:
        if not isinstance(p,str) or not LANE_RESP_RX.search(p): continue
        if existing is not None and p in existing: continue
        text=(contents or {}).get(p)
        if text is None: continue
        get=lambda k:[m.group(1) for x in text.splitlines()
                      for m in [re.match(r"\s*"+re.escape(k)+r"\s*:\s?(.*)$",x,re.I)] if m]
        if "accept" not in [d.strip().lower() for d in get("decision")]: continue
        pk=get("picked")
        if not pk or re.match(r"none\b",pk[0].strip()): continue
        iid=pk[0].strip().split()[0].strip("`*_")
        if not re.search(r"-(ravi|noema|pool)(-|$)",iid): continue
        _fn=re.search(r"(\d{8}-\d{4})-resp\.md$",p)
        stem=max((get("re") or [""])[0], _fn.group(1) if _fn else "")
        if stem and stem<STAMP_FROM: continue
        lane=re.search(r"hq/lane_(?:tldr|wakeup)/([^/]+)/",p).group(1)
        review_pick=bool(re.search(r"\breview\s*$",pk[0].strip()))
        # a routed stamp action refuses even before state is read
        tldr=p[:-len("-resp.md")]+".md"; ttext=(contents or {}).get(tldr) or ""
        acts={}
        if "\nactions:\n" in ttext:
            for m in re.finditer(r"(?ms)^(\d+)\. (.*?)(?=^\d+\. |\Z)",ttext.split("\nactions:\n",1)[1]):
                acts[int(m.group(1))]=m.group(2)
        for k,body in acts.items():
            if iid in body and ("jobs.py review" in body or "side_review.py stamp" in body):
                al=[x for x in text.splitlines() if re.match(rf"a{k}: ",x)]
                if al and re.match(rf"a{k}: routed\b",al[0]):
                    errs.append(f"stamp gate: a{k} routes the stamp action for {iid} but decision is accept -- stamp it, or decision blocked with flow escalated naming the routed destination: {p}")
        inst=re.sub(r"plans/hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+$",
                    f"plans/job_instances/{iid}.md",p)
        itext=(contents or {}).get(inst)
        if itext is None: itext=(existing_contents or {}).get(inst)
        other="noema" if "-ravi-" in iid or iid.endswith("-ravi") else "ravi"
        cross_cmd=f"python3 plans/core/jobs/jobs.py review {iid} --by {other}-{lane.lower()}-agent --verdict yes --evidence ..."
        side_cmd=f"python3 plans/core/jobs/side_review.py stamp {iid} --by {lane}-agent --verdict yes --evidence ..."
        if itext is None:
            errs.append(f"stamp gate: accept on {iid} with no instance state supplied -- include the stamped {inst} in the same commit so the stamp is proven, not claimed: {p}")
            continue
        fm=_fm(itext)
        lc=(re.search(r"(?m)^lifecycle:\s*'?([A-Z_]+)",fm) or [None,""])[1]
        kind=(re.search(r"(?m)^run_kind:\s*'?([a-z]+)",fm) or [None,""])[1]
        def block(name):
            m=re.search(r"(?ms)^"+name+r":\s*\n((?:[ ]+.*\n?)+)",fm)
            b=m.group(1) if m else ""
            by=(re.search(r"(?m)^\s+by:\s*'?([^'\n]+)",b) or [None,""])[1].strip()
            vd=(re.search(r"(?m)^\s+verdict:\s*'?([a-z]+)",b) or [None,""])[1]
            return by,vd
        rby,rvd=block("review"); sby,svd=block("side_review")
        if review_pick or kind=="production":
            if not (lc=="DONE" and rvd=="yes"):
                errs.append(f"stamp gate: accept on {'review pick' if review_pick else 'production'} {iid} but instance is {lc or 'unreadable'} review verdict {rvd or 'none'} -- stamp first ({cross_cmd}) and include {inst} in this commit, or decision blocked with flow escalated: {p}")
        elif kind=="test":
            by_tokens=re.split(r"[^a-z0-9]+",sby.lower())
            # REG53: cross-review may be a bare Ravi-unique lane agent or
            # ravi-<stream> distinct from the side-review lane, not only
            # the other side's prefix.
            _rt=[t for t in re.split(r"[^a-z0-9]+",rby.lower()) if t]
            _rlane=_rt[1] if len(_rt)>1 and _rt[0] in ("ravi","noema") else (_rt[0] if _rt else "")
            _slane=by_tokens[1] if len(by_tokens)>1 and by_tokens[0] in ("ravi","noema") else (by_tokens[0] if by_tokens else "")
            cross_done=(lc=="DONE" and rvd=="yes" and (other in _rt or
                        (_rlane and _rlane!=_slane and
                         (_rt[0]=="ravi" or _rlane in ("context","testb","production","teamwork")))))
            if cross_done: pass
            elif lc=="DONE":
                errs.append(f"stamp gate: test {iid} closed DONE by own-side review {rby or 'unreadable'} -- own side stamps side_review ({side_cmd}), cross-review closes: {p}")
            elif not (lc=="IN_REVIEW" and svd=="yes" and lane.lower() in by_tokens):
                errs.append(f"stamp gate: accept on test {iid} but instance is {lc or 'unreadable'} side_review {svd or 'none'} by {sby or 'none'} -- stamp first ({side_cmd}) and include {inst} in this commit, or decision blocked with flow escalated: {p}")
        else:
            errs.append(f"stamp gate: accept on {iid} but run_kind {kind!r} unreadable -- repair the instance before certifying the resp: {p}")
    return errs


# wake0213 rule 32: hand-written instance kind/children/parent gate
# (n-3071 parked follow-up; r-2412). jobs.py mint() refuses fill
# kind/children and gates parent kind, write() refuses garbage kind/
# children -- but a hand-written instance in a direct manifest bypasses
# both doors: planted kind banana, atomic+children, children string/
# ints, parent self/traversal/atomic-parent all validated [] here.
# Mirror both doors at landing: kind when present is atomic|composite,
# children when present is a list of non-empty id strings, atomic has
# no children, parent_instance is an instance id, never self, and when
# the parent content is available (same manifest or existing_contents)
# its kind must be composite. Parent not available stays mintable
# (mint-ahead, same bound as mint()); composite with empty children
# stays allowed (frames open first). C102/A-1159 completion: absent
# kind or children on an identified instance (instance_id+lifecycle)
# is refused here too, mirroring jobs.py write(); only the adopted
# legacy ids in adopted_kind_exemptions.json (run_kind adopted) may
# lack them. Census 2026-12-19: 1340 instances, 1335 complete, 5
# adopted exempt, 0 other would fail.
def kind_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue  # duplicate-key check already refuses unproven
        fm_text = _fm(text)
        if not re.search(r"(?m)^(kind|children|parent_instance|instance_id):", fm_text):
            continue
        try:
            import yaml as _yaml
            fm = _yaml.safe_load(fm_text) or {}
            if not isinstance(fm, dict):
                raise ValueError("front matter not a mapping")
        except Exception:
            errs.append(f"kind/children unproven (front matter unparseable, rule 32): {p}")
            continue
        kind = fm.get("kind")
        if kind is not None and kind != "" and kind not in ("atomic", "composite"):
            errs.append(f"kind {kind!r} is not atomic|composite (rule 32): {p} -- stamp the kind from the type file")
        kids = fm.get("children")
        if kids is not None and (not isinstance(kids, list) or any(
                not isinstance(e, str) or not e.strip() for e in kids)):
            errs.append(f"children {kids!r} is not a list of child instance ids (rule 32): {p}")
        elif kind == "atomic" and kids:
            errs.append(f"kind atomic with children {kids!r} (rule 32): {p} -- stamp kind composite or clear children")
        if (kind is None or kind == "" or kids is None) and fm.get("instance_id") and fm.get("lifecycle"):
            try:
                import json as _json, os
                _ex = frozenset(_json.load(open(os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "adopted_kind_exemptions.json"))).get("exempt_instance_ids") or [])
            except Exception:
                _ex = frozenset()
            if not (str(fm.get("run_kind") or "").strip() == "adopted"
                    and str(fm.get("instance_id")).strip() in _ex):
                errs.append(f"kind {kind!r} / children {kids!r} absent on non-adopted instance (rule 32): {p} -- stamp kind atomic|composite and children ([] for atomic) from the type file")
        parent = fm.get("parent_instance")
        if parent is not None and parent != "":
            iid = p.rsplit("/", 1)[-1].removesuffix(".md")
            if not isinstance(parent, str) or not parent.strip() or "/" in parent or "\\" in parent:
                errs.append(f"parent_instance {parent!r} is not an instance id (rule 32): {p}")
            elif parent == iid:
                errs.append(f"parent_instance {parent} is the instance itself (rule 32): {p}")
            else:
                ppath = p.rsplit("/", 1)[0] + "/" + parent + ".md"
                ptext = (contents or {}).get(ppath) or (existing_contents or {}).get(ppath)
                if ptext is not None:
                    try:
                        import yaml as _yaml
                        pfm = _yaml.safe_load(_fm(ptext)) or {}
                        pkind = pfm.get("kind") if isinstance(pfm, dict) else None
                    except Exception:
                        pkind = None
                    if pkind != "composite":
                        errs.append(f"parent_instance {parent} has kind {pkind!r}, not 'composite' (rule 32): {p} -- children hang only under a composite frame")
    return errs

# wake0243 rule 33: hand-written instance filter_tags/skills_to_load
# gate (r-2427 row60 follow-up). jobs.py write() gate is queued on
# Ravi's VM, absent fresh git 05befecb: planted write() garbage
# filter_tags/skills_to_load landed 10/10, and a hand-written
# instance in a direct manifest bypasses write() even after it
# lands -- planted validate() garbage shapes all returned [] here.
# Mirror mint_critique C35 shape at landing: when present, each is a
# list of non-empty strings; absent/None/empty stays allowed
# (adopted/legacy, empty list is honest). Picker lane-fit reads
# filter_tags raw (a string matches on characters, silently
# unpickable by real tag); garbage skills_to_load seeds nothing at
# claim. Repair = stamp both lists from the type file.
def list_mark_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue  # duplicate-key check already refuses unproven
        fm_text = _fm(text)
        if not re.search(r"(?m)^(filter_tags|skills_to_load):", fm_text):
            continue
        try:
            import yaml as _yaml
            fm = _yaml.safe_load(fm_text) or {}
            if not isinstance(fm, dict):
                raise ValueError("front matter not a mapping")
        except Exception:
            errs.append(f"filter_tags/skills_to_load unproven (front matter unparseable, rule 33): {p}")
            continue
        for key in ("filter_tags", "skills_to_load"):
            v = fm.get(key)
            if v is not None and (not isinstance(v, list) or any(
                    not isinstance(e, str) or not e.strip() for e in v)):
                errs.append(f"{key} {v!r} is not a list of non-empty names (rule 33): {p} -- stamp {key} from the type file")
    return errs

# sprint0619 rule 34: side-review stamp gate (n-3107 + r-2459, A-732).
# Plants (a)-(e) in selftest. Trigger = after IN_REVIEW, test entering
# DONE, history gains a side-review line, or side_review block newly
# written/changed; then after-state must carry a valid stamp.
def _sr_fm(text):
    try:
        import yaml as _yaml
        fm = _yaml.safe_load(_fm(text or "")) or {}
        return fm if isinstance(fm, dict) else {}
    except Exception:
        return {}
def side_review_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        new = (contents or {}).get(p)
        if new is None:
            continue  # duplicate-key rule refuses unproven
        fm = _sr_fm(new)
        nlc = str(fm.get("lifecycle") or "").strip().upper()
        if not nlc:
            m = re.search(r"(?m)^lifecycle:\s*'?([A-Z_]+)", _fm(new))
            nlc = m.group(1) if m else ""
        kind = str(fm.get("run_kind") or "").strip().lower()
        sr = fm.get("side_review")
        in_tree = existing is not None and p in existing
        old = (existing_contents or {}).get(p) if in_tree else None
        ofm = _sr_fm(old) if old is not None else {}
        olc = str(ofm.get("lifecycle") or "").strip().upper() if old is not None else None
        nh = _history(new)
        oh = _history(old) if old is not None else []
        gained = [e for e in nh if e not in oh] if old is not None else list(nh)
        hist_claim = any(re.search(r"side[-_]review", e) for e in gained)
        sr_changed = sr != ofm.get("side_review") if old is not None else sr is not None
        rv = fm.get("review")
        rv_changed = rv != ofm.get("review") if old is not None else rv is not None
        trigger = (nlc == "IN_REVIEW"
                   or (nlc == "DONE" and kind == "test" and olc != "DONE")
                   or hist_claim or sr_changed or rv_changed)
        if not trigger:
            continue
        claimed = str(fm.get("claimed_by") or "").strip()
        bad = []
        if not isinstance(sr, dict) or not sr:
            bad.append("side_review field absent")
        else:
            for k in ("by", "verdict", "evidence", "at"):
                if not str(sr.get(k) or "").strip():
                    bad.append(f"side_review.{k} missing")
            if sr.get("verdict") is not True and \
                    str(sr.get("verdict") or "").strip().lower() not in ("", "yes"):
                bad.append(f"side_review.verdict {sr.get('verdict')!r} != yes")
            by = str(sr.get("by") or "").strip()
            if by and claimed and by.lower() == claimed.lower():
                bad.append(f"side_review.by {by!r} == claimed_by (maker-as-reviewer)")
            # A-1591 mirror of side_review.py: a maker-lane stamp
            # (Production-agent over Production-2331, ravi- prefix dropped)
            # landing without independent:false poses as independent
            # evidence; placeholder/unverified evidence hex (abcdef12)
            # poses as a resolved cite. Direct-batch stamps bind here.
            def _lt(x):
                t=[q for q in str(x or "").lower().split("-") if q]
                if len(t)>1 and t[0] in ("ravi","noema"): t=t[1:]
                return t[0] if t else ""
            _makers={_lt(fm.get(k)) for k in ("claimed_by","maker_run")}-{"","ravi","noema"}
            if isinstance(fm.get("paired_makers"), list):
                _makers|={_lt(m) for m in fm["paired_makers"]}-{"","ravi","noema"}
            if sr_changed and by and _lt(by) in _makers and sr.get("independent") is not False:  # new/changed stamp only: legacy IN_REVIEW edits never trapped
                bad.append(f"side_review.by {by!r} is the maker lane without independent:false label (A-1591 non-independent stamp)")
            _ev=str(sr.get("evidence") or "")
            _cited=[t for t in re.findall(r"\b[0-9a-f]{7,64}\b",_ev.lower())
                    if any(c.isdigit() for c in t) and any(c.isalpha() for c in t)]
            if sr_changed and any(t in ("abcdef12","abcdef123","abcdef1234","deadbeef","cafebabe","01234567","0123456789abcdef","aaaaaaaa","1234567a","a1b2c3d4") for t in _cited):
                bad.append("side_review evidence cites placeholder hex (abcdef12 shape, A-1591/A-1583)")
            elif _cited and sr_changed:
                _pins=set()
                def _walk(v,key=""):
                    if key in ("side_review","side_reviews","review","history","reverted_reviews","adjudication"): return
                    if isinstance(v,dict):
                        for k,x in v.items(): _walk(x,str(k))
                    elif isinstance(v,list):
                        for x in v: _walk(x,key)
                    elif isinstance(v,str):
                        _pins.update(t for t in re.findall(r"\b[0-9a-f]{7,64}\b",v.lower())
                                     if any(c.isdigit() for c in t) and any(c.isalpha() for c in t))
                _walk(fm)
                if _pins and not any(c.startswith(pin) or pin.startswith(c) for c in _cited for pin in _pins):
                    bad.append(f"side_review evidence hex {_cited[0]} matches no pin/output hex on the instance (A-1591)")
            # n-3164 mirror of n-3161/n-3162 sample-5 conjunction: a direct
            # batch stamp bypassed jobs.py sample5_evidence_refusal because
            # this gate checked evidence presence only (planted: "cites
            # resolved", "0/5", "sha checked" and the REG38 thin cross
            # sentence all passed). Sample-5 types now need wrong-count AND
            # cite/blob hex AND enumerated sampled claims here too.
            if re.search(r"sample[- ]?5", str(fm.get("review_method") or ""), re.I):
                ev = str(sr.get("evidence") or "")
                _missing = []
                if not re.search(r"\b[01]\s*(?:/\s*5|of\s+5)\b", ev):
                    _missing.append("wrong-count (0/5 or 1/5)")
                if not re.search(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", ev, re.I):
                    _missing.append("cite/blob hex token (bare cite/blob/sha words do not count)")
                if len(re.findall(r"\(\d+\)", ev)) < 3 and ev.count(",") + ev.count(";") < 3:
                    _missing.append("enumerated sampled claims ((1)..(5) or a claim list)")
                if _missing:
                    bad.append("sample-5 evidence missing " + " + ".join(_missing)
                               + " (n-3161 conjunction, batch mirror)")
        # n-3165/n-3168 cross door: direct-batch cross review stamp on a
        # sample-5 type must carry the same conjunction as side_review;
        # thin cross evidence ("cites resolved 0/5 sha checked") passed []
        # here while jobs.py review refused it (REG38 shape). Landed
        # wake1213 on e1efd256 (context_pack rule 36 already in; this
        # hunk was the remaining piece, lock-held to 17:27Z).
        if rv_changed and isinstance(rv, dict) and rv and \
                (rv.get("verdict") is True or
                 str(rv.get("verdict") or "").strip().lower() == "yes") and \
                re.search(r"sample[- ]?5", str(fm.get("review_method") or ""), re.I):
            # n-3191: verdict-no exempt here too -- rule 37 cross door had
            # the verdict guard, this n-3165 mirror did not, so an honest
            # cross REJECT with thin evidence refused at landing (selftest
            # verdict-no plant was red at head bcd682fc).
            ev = str(rv.get("evidence") or "")
            _missing = []
            if not re.search(r"\b[01]\s*(?:/\s*5|of\s+5)\b", ev):
                _missing.append("wrong-count (0/5 or 1/5)")
            if not re.search(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", ev, re.I):
                _missing.append("cite/blob hex token (bare cite/blob/sha words do not count)")
            if len(re.findall(r"\(\d+\)", ev)) < 3 and ev.count(",") + ev.count(";") < 3:
                _missing.append("enumerated sampled claims ((1)..(5) or a claim list)")
            if _missing:
                bad.append("cross-review sample-5 evidence missing "
                           + " + ".join(_missing)
                           + " (n-3161 conjunction, batch cross mirror)")
        if bad:
            errs.append(f"side-review stamp gate: {olc or 'new'}->{nlc or '?'}"
                        f"{' + side-review history line' if hist_claim else ''} without valid "
                        f"side_review {{by,verdict:yes,evidence,at}} by != claimed_by "
                        f"({'; '.join(bad)}; stamp via side_review.py stamp, rule 34): {p}")
    return errs

# sprint1222 rule 37: cross-review sample-5 door (n-3168 unit 2).
# Trigger = review field newly written/changed vs landed bytes (or no
# landed bytes supplied: bind, fail-closed as rule 34) on a sample-5
# test type, verdict yes. Then evidence needs the n-3161 conjunction:
# wrong-count AND cite/blob hex AND enumerated sampled claims -- the
# same three legs as the n-3164 side mirror above, hex token required
# (bare cite/blob/sha words do not count). Legacy unchanged review,
# verdict no, and production/adopted are exempt (jobs.py scope).
def cross_review_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        new = (contents or {}).get(p)
        if new is None:
            continue  # duplicate-key rule refuses unproven
        fm = _sr_fm(new)
        if not re.search(r"sample[- ]?5", str(fm.get("review_method") or ""), re.I):
            continue
        if str(fm.get("run_kind") or "").strip().lower() in ("production", "adopted"):
            continue
        rv = fm.get("review")
        if not isinstance(rv, dict) or not rv:
            continue
        if rv.get("verdict") is not True and \
                str(rv.get("verdict") or "").strip().lower() != "yes":
            continue
        in_tree = existing is not None and p in existing
        old = (existing_contents or {}).get(p) if in_tree else None
        if old is not None and _sr_fm(old).get("review") == rv:
            continue  # legacy unchanged review exempt (n-3168 plant)
        ev = str(rv.get("evidence") or "")
        _missing = []
        if not re.search(r"\b[01]\s*(?:/\s*5|of\s+5)\b", ev):
            _missing.append("wrong-count (0/5 or 1/5)")
        if not re.search(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", ev, re.I):
            _missing.append("cite/blob hex token (bare cite/blob/sha words do not count)")
        if len(re.findall(r"\(\d+\)", ev)) < 3 and ev.count(",") + ev.count(";") < 3:
            _missing.append("enumerated sampled claims ((1)..(5) or a claim list)")
        if _missing:
            errs.append("cross-review sample-5 evidence missing "
                        + " + ".join(_missing)
                        + " (n-3161 conjunction, batch cross mirror, rule 37; "
                        + f"stamp via jobs.py review): {p}")
    return errs

# n-3191 rule 38: evidence panel existence (n-3186/r-2531 plant).
def evidence_panel_errs(paths, existing, contents, existing_contents=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        new = (contents or {}).get(p)
        if new is None:
            continue
        fm = _sr_fm(new)
        pids = fm.get("panel_ids")
        if not isinstance(pids, list) or not pids:
            continue
        allowed = {str(x).strip().upper() for x in pids}
        in_tree = existing is not None and p in existing
        old = (existing_contents or {}).get(p) if in_tree else None
        ofm = _sr_fm(old) if old is not None else {}
        for field in ("side_review", "review"):
            blk = fm.get(field)
            if not isinstance(blk, dict) or not blk:
                continue
            if old is not None and ofm.get(field) == blk:
                continue  # legacy unchanged evidence exempt
            ev = str(blk.get("evidence") or "")
            # Qualified ids whole (anchor-p1, S1:P1), bare P<n> shorthand.
            # The old \bP(\d+) scan split anchor-p1 into P1, which never
            # equals allowed ANCHOR-P1 (R55/TLDR-2124a false refusal).
            named, bare = set(), set()
            _tok = re.compile(
                r"\b(?P<qp>anchor-p|s\d+:p)(?P<qa>\d+)"
                r"(?:\s*[-\u2013]\s*(?P<qp2>anchor-p|s\d+:p|p)?(?P<qb>\d+))?\b"
                r"|\bP(?P<ba>\d+)(?:\s*[-\u2013]\s*P?(?P<bb>\d+))?\b",
                re.I)
            for m in _tok.finditer(ev):
                if m.group("qp"):
                    prefix, lo = m.group("qp").upper(), int(m.group("qa"))
                    if m.group("qb") is None:
                        named.add(f"{prefix}{lo}")
                        continue
                    hi = int(m.group("qb"))
                    p2 = (m.group("qp2") or "").upper()
                    if p2 and p2 not in (prefix, "P"):
                        named |= {f"{prefix}{lo}", f"{p2}{hi}"}
                    elif 0 <= hi - lo <= 64:
                        named |= {f"{prefix}{n}" for n in range(lo, hi + 1)}
                    else:
                        named |= {f"{prefix}{lo}", f"{prefix}{hi}"}
                else:
                    lo = int(m.group("ba"))
                    if m.group("bb") is None:
                        bare.add(lo)
                        continue
                    hi = int(m.group("bb"))
                    if 0 <= hi - lo <= 64:
                        bare |= set(range(lo, hi + 1))
                    else:
                        bare |= {lo, hi}
            suffixes = {int(x.rsplit("P", 1)[1]) for x in allowed
                        if re.search(r"(?:^|[-:])P\d+$", x)}
            outside = (named - allowed) | {f"P{n}" for n in bare
                                           if n not in suffixes}
            outside = sorted(
                outside,
                key=lambda s: (int(re.search(r"(\d+)$", s).group(1)), s))
            if outside:
                errs.append(
                    f"evidence panel existence (rule 38): {field} evidence "
                    f"names panels outside panel_ids {sorted(allowed)}: "
                    f"{outside} -- sampled panels must exist in the sealed "
                    f"instance (n-3186 REG19-ravi plant): {p}")
    return errs

# n-3141 rule 35: ledger-quote gate. A note/dashboard quoting star-ledger
# numbers (stars / graduated counts) must name the ledger head it read on
# the same line (ledger@<hex>), and that head must be the head at queue
# receipt -- otherwise the quote must be explicitly labelled
# stale-as-of <hex>. Planted (n-3141): "58 stars, 11/101 graduated
# (ledger@fca153c6)" at a later head without the stale label refuses;
# the same quote labelled stale-as-of fca153c6 passes. Printing the head
# alone did not stop r-2485 quoting a superseded ledger state.
# n-3147 mirror: every head named on a quote line (cite or stale-as-of
# label) must be prefix-compatible with every other, else refuse naming
# both -- a cite of one head dressed with another head's stale label, or
# two disagreeing stale labels, passed before this bind.
LEDGER_QUOTE_RX = re.compile(
    r"plans/(hq/(inbox_ravi|inbox_noema|team_ravi|team_noema)/[^/]+\.md"
    r"|hq/lane_(tldr|wakeup)/[^/]+/[^/]+\.md"
    r"|(plan|hq)/[^/]*DASHBOARD[^/]*\.md)$")
_LEDGER_NUM_RX = re.compile(
    r"(\b\d+\s*(?:stars?\b|★)|\bstars?\s*[:=]?\s*\d+\b"
    r"|\bgraduated\s+\d+\s*/\s*\d+\b|\b\d+\s*/\s*\d+\s+graduated\b"
    r"|\b\d+\s*/\s*505\b)", re.I)
_LEDGER_CITE_RX = re.compile(
    r"(?:ledger|STAR_LEDGER)[^\n]{0,40}?@\s*`?([0-9a-f]{7,40})", re.I)
_LEDGER_STALE_RX = re.compile(r"stale-as-of\s+`?([0-9a-f]{7,40})", re.I)

def ledger_quote_errs(paths, existing, contents, existing_contents=None,
                      head=None, require_content=True):
    """head = branch head at queue receipt (full or abbreviated sha).
    A quote line passes iff it cites that head, or is labelled
    stale-as-of the head it cites. No citation, a citation of another
    head without the stale label, or an unprovable receipt head refuse.
    Every head named on the line (cite or stale label) must also be
    prefix-compatible with every other named head (n-3147)."""
    errs = []
    for p in paths:
        if not isinstance(p, str) or not LEDGER_QUOTE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            # Missing content refuses unproven only for a NEW scoped file
            # when the caller supplied a content map (main()/gh_batch);
            # contents=None is the jobcommit test shape, where an absent
            # local file is another gate's refusal, not this one's.
            if require_content and contents is not None and (existing is None or p not in existing):
                errs.append(f"ledger-quote check unproven (no content given, rule 35): {p}")
            continue
        if existing_contents is not None and existing_contents.get(p) == text:
            continue  # unchanged re-commit of landed bytes
        lines = text.splitlines()
        if existing_contents is not None and p in existing_contents:
            # Append-history files (dashboards) carry historical quotes;
            # only lines gained vs landed bytes bind.
            from collections import Counter
            old = Counter(existing_contents[p].splitlines())
            gained = []
            for line in lines:
                if old[line]:
                    old[line] -= 1
                else:
                    gained.append(line)
            lines = gained
        for line in lines:
            if not (_LEDGER_NUM_RX.search(line)
                    or ("ledger" in line.lower()
                        and re.search(r"\b\d+\s*/\s*\d+\b", line))):
                continue
            stale = _LEDGER_STALE_RX.search(line)
            cite = _LEDGER_CITE_RX.search(line)
            named = [m.group(1).lower() for m in sorted(
                list(_LEDGER_CITE_RX.finditer(line))
                + list(_LEDGER_STALE_RX.finditer(line)),
                key=lambda m: m.start())]
            mismatch = next(((a, b) for i, a in enumerate(named)
                             for b in named[i + 1:]
                             if not (a.startswith(b) or b.startswith(a))),
                            None)
            if mismatch:
                errs.append(
                    f"ledger quote names disagreeing heads {mismatch[0]} "
                    f"and {mismatch[1]} (every cite/stale-as-of head on "
                    f"the quote line must be prefix-compatible, "
                    f"rule 35): {p}: {line.strip()[:100]}")
                continue
            cited = (stale or cite).group(1).lower() if (stale or cite) else None
            if cited is None:
                errs.append(
                    f"ledger quote without the ledger head it read (name "
                    f"ledger@<head> on the quote line, or label it "
                    f"stale-as-of <head>, rule 35): {p}: {line.strip()[:100]}")
            elif stale:
                continue  # explicitly stale-as-of its cited head: pass
            elif not head:
                errs.append(
                    f"ledger quote head unproven (no queue-receipt head "
                    f"given; pass head or label stale-as-of {cited}, "
                    f"rule 35): {p}: {line.strip()[:100]}")
            elif not (head.lower().startswith(cited)
                      or cited.startswith(head.lower())):
                errs.append(
                    f"ledger quote cites {cited} but queue-receipt head "
                    f"is {head[:12]} (regenerate the ledger and quote "
                    f"its head, or label the quote stale-as-of {cited}, "
                    f"rule 35): {p}: {line.strip()[:100]}")
    return errs

def context_pack_errs(paths, existing, contents, existing_contents=None):
    """Rule 36 (n-3167): context_pack field == context_pack deliverable
    path when an instance carries both. Input-only carriers (field
    only) untouched. Content absent is validate()'s duplicate-key
    unproven refusal, not double-counted here."""
    errs = []
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue
        fm = _fm(text)
        m = re.search(r"(?m)^context_pack:\s*(\S+)\s*$", fm)
        if not m:
            continue
        field = m.group(1).strip("'\"")
        delivs = [d.strip("'\"") for d in re.findall(
            r"(?m)^- kind: context_pack\s*\n\s+path:\s*(\S+)\s*$", fm)]
        for d in delivs:
            if d != field:
                errs.append(
                    f"context_pack field {field!r} != context_pack "
                    f"deliverable path {d!r} (redo copy-paste seals the "
                    f"wrong pack; retarget the field to the deliverable, "
                    f"rule 36): {p}")
    return errs

_CLAIM_TOK = (r"([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+){2,}"
              r"|REG\d+-(?:ravi|noema)|REG\d+)")
# n-3212 hole 3: lifecycle token case-insensitive (scoped (?i:...), so
# instance ids stay case-sensitive); _note_claims upper-cases the claim.
_CLAIM_LC = r"((?i:DONE|CLAIMABLE|SEALED))"
_CLAIM_PATS = (
    (re.compile(_CLAIM_TOK + r"\s+is\s+(?:now\s+|already\s+)?"
                + _CLAIM_LC + r"\b"), False),
    (re.compile(_CLAIM_TOK + r"\s+" + _CLAIM_LC + r"\b"), False),
    (re.compile(r"\b" + _CLAIM_LC + r"\s*:\s*" + _CLAIM_TOK), True),
    (re.compile(r"\blifecycle\s+" + _CLAIM_LC + r"\s+for\s+"
                + _CLAIM_TOK), True),
)
_CLAIM_EXEMPT = re.compile(
    r"(?i)\b(not|never|once|until|will|would|should|must|owed|claims?"
    r"|claimed|prose|false|withdrawn|retract\w*|quoted-claim|if|when"
    r"|land\w*|close\w*|cross\w*|stamp\w*|awaiting|before|needs?"
    r"|becomes?|flip\w*|mint\w*|except|but)\b"
    r"|->|\u2192|\"|\u201c")

def _note_claims(text):
    """(token, claimed_lifecycle) assertive claims in a note body."""
    out, seen = [], set()
    for pat, swapped in _CLAIM_PATS:
        for m in pat.finditer(text or ""):
            tok, lc = ((m.group(2), m.group(1)) if swapped
                       else (m.group(1), m.group(2)))
            lc = lc.upper()  # n-3212 hole 3: "done" claims DONE
            window = re.split(r"[.;\n]",
                              text[max(0, m.start() - 60):m.start()])[-1]
            if _CLAIM_EXEMPT.search(window):
                continue
            if re.match(r"\s+(claims?|count|pairs?|both)\b",
                        text[m.end():m.end() + 12]):
                continue
            if (tok, lc) not in seen:
                seen.add((tok, lc)); out.append((tok, lc))
    return out

def note_claim_errs(paths, existing, contents, existing_contents=None):
    errs = []
    contents = contents or {}
    existing_contents = existing_contents or {}
    # instance id -> lifecycle, from every supplied instance text
    # (manifest contents win over landed existing_contents)
    lifecycles = {}
    for src in (existing_contents, contents):
        for q, text in src.items():
            if isinstance(q, str) and INSTANCE_RX.search(q) and text:
                iid = q.rsplit("/", 1)[-1][:-len(".md")]
                lc, _ = _lc(text)
                if lc:
                    lifecycles[iid] = lc
    known = set(lifecycles)
    for q in list(existing or ()) + list(paths):
        if isinstance(q, str) and INSTANCE_RX.search(q):
            known.add(q.rsplit("/", 1)[-1][:-len(".md")])
    for p in paths:
        if not isinstance(p, str) or not NOTE_RX.search(p):
            continue
        if existing is not None and p in existing:
            continue  # existing note correction exempt (alloc rule shape)
        text = contents.get(p)
        if text is None:
            continue  # content absent: alloc/note-action gates own it
        if existing_contents.get(p) == text:
            continue
        for tok, claimed in _note_claims(text):
            if tok in known:
                matches = [tok]
            else:
                # shorthand REG46-noema names ...-noema-REG46 in tree
                _sh = re.fullmatch(r"REG(\d+)-(ravi|noema)", tok)
                _suf = (f"-{_sh.group(2)}-REG{_sh.group(1)}" if _sh
                        else "-" + tok)
                matches = sorted(i for i in known if i.endswith(_suf))
            if not matches:
                if re.fullmatch(r"REG\d+(-(ravi|noema))?", tok):
                    continue  # shorthand for an unminted round: no bind
                errs.append(
                    f"note lifecycle claim unproven: {tok} claimed "
                    f"{claimed} but no such instance in tree/manifest "
                    f"(land the instance or drop the claim, rule 39): {p}")
                continue
            states = {lifecycles[i] for i in matches if i in lifecycles}
            if not states:
                errs.append(
                    f"note lifecycle claim unproven: {tok} claimed "
                    f"{claimed} but instance lifecycle not supplied "
                    f"(carrier must supply {matches[0]}.md content, "
                    f"rule 39): {p}")
            elif claimed not in states:
                errs.append(
                    f"note lifecycle claim false: {tok} claimed "
                    f"{claimed} but lifecycle is "
                    f"{'/'.join(sorted(states))} in tree/manifest "
                    f"(prose DONE over a live instance, rule 39): {p}")
            elif len(matches) == 1 and states != {claimed}:
                errs.append(
                    f"note lifecycle claim false: {tok} claimed "
                    f"{claimed} but lifecycle is "
                    f"{'/'.join(sorted(states))} (rule 39): {p}")
            # bare shorthand matching several instances, claimed state
            # true of one: ambiguous shorthand, not a provable falsehood
    return errs

def _fm_dict(text):
    try:
        import yaml as _yaml
        d = _yaml.safe_load(_fm(text or ""))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}

def _entering(p, existing, contents, existing_contents, states):
    """(new_fm, True) when manifest instance p enters one of `states`:
    new mint in that state, or old lifecycle (when supplied) differs.
    Old content unsupplied for a landed instance = entering unproven,
    treated as entering (lifecycle rule 12 already refuses that shape)."""
    text = (contents or {}).get(p)
    if text is None:
        return None, False
    fm = _fm_dict(text)
    if fm.get("lifecycle") not in states:
        return fm, False
    if existing is not None and p in existing:
        old = (existing_contents or {}).get(p)
        if old is not None and _lc(old)[0] == fm.get("lifecycle"):
            return fm, False  # same-state legacy edit, not re-gated
    return fm, True

def target_existence_errs(paths, existing, contents, existing_contents=None):
    """Rule 40 (n-3203 phantom submit): entering SUBMITTED/DONE, every
    named target must exist in manifest union existing tree."""
    errs = []
    pathset = {p for p in paths if isinstance(p, str)}
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        fm, entering = _entering(p, existing, contents,
                                 existing_contents, ("SUBMITTED", "DONE"))
        if not entering:
            continue
        cond = {c.get("path") for c in fm.get("conditional_targets") or []
                if isinstance(c, dict)}
        # A-474/A-1531 mirror of pusher._seal_conditional_drops: counted
        # overlay spec/record are minted into target_files unconditionally
        # but produced only when counted_overlays is non-empty; the mask
        # only for approved_panel. Without this, rule 40 refused the seal
        # (jobcommit exit 34) until the worker hand-wrote both files
        # (PDF-PANEL-IMAGE-U9S2P6-noema-R57, counted_overlays []).
        # Fail-closed: only the proven-empty / draft_brief shapes drop.
        if fm.get("counted_overlays") == []:
            cond |= {fm.get(k) for k in ("overlay_spec_file",
                                          "overlay_record_file")}
            cond |= {t for t in fm.get("target_files") or []
                     if isinstance(t, str) and t.rsplit("/", 1)[-1]
                     in ("overlay-spec.json", "overlay-record.json")}
        if fm.get("ref_kind") == "draft_brief":
            cond.add(fm.get("overlay_mask_file"))
        targets = [t for t in fm.get("target_files") or []
                   if isinstance(t, str) and t not in cond]
        if isinstance(fm.get("seal_output"), str) \
                and fm["seal_output"].startswith(("plans/", "section-zero/")) \
                and fm["seal_output"] not in targets \
                and fm["seal_output"] not in cond:
            targets.append(fm["seal_output"])
        prefix = p.split("plans/job_instances/")[0]
        for t in targets:
            cand = t if t.startswith("section-zero/") else prefix + t
            if cand in pathset:
                continue
            if existing is None:
                errs.append(f"phantom submit unproven (no tree given, "
                            f"rule 40): {p} -> {fm.get('lifecycle')} "
                            f"target {t} not in manifest")
            elif cand not in existing:
                errs.append(f"phantom submit (rule 40): {p} -> "
                            f"{fm.get('lifecycle')} but target {t} absent "
                            f"from manifest and tree (land the real "
                            f"output in this batch or do not seal)")
    return errs

def _skill_pin(text):
    v = _fm_dict(text).get("skill_sha")
    v = str(v).strip().strip("'\"") if v is not None else ""
    return v if v and v != "-" else ""

def skill_pin_errs(paths, existing, contents, existing_contents=None):
    """Rule 41 (n-3204 REG47, n-3212 hole 1): entering CLAIMABLE while
    the pair copy's skill_sha pin differs from this copy's (either side
    unpinned, or two different non-empty pins) refuses (D19: the star
    needs equal non-empty pins, presence alone is not enough)."""
    errs = []
    pathset = {p for p in paths if isinstance(p, str)}
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        fm, entering = _entering(p, existing, contents,
                                 existing_contents, ("CLAIMABLE",))
        if not entering:
            continue
        mine = _skill_pin(text)
        m = re.search(r"-(ravi|noema)-", p)
        if not m:
            continue
        pair = (p[:m.start()] + "-"
                + ("noema" if m.group(1) == "ravi" else "ravi")
                + "-" + p[m.end():])
        pair_text = (contents or {}).get(pair)
        if pair_text is None:
            pair_text = (existing_contents or {}).get(pair)
        if pair_text is None:
            if pair in pathset or (existing is not None and pair in existing):
                errs.append(f"CLAIMABLE skill pin unproven (rule 41): {p} "
                            f"skill_sha {mine[:12] or 'empty'} and pair "
                            f"{pair} content not supplied, pin equality "
                            f"unproven (carrier must supply it)")
            continue
        pin = _skill_pin(pair_text)
        if mine and pin and mine != pin:
            errs.append(f"CLAIMABLE skill pin mismatch (rule 41): {p} "
                        f"skill_sha {mine[:12]} != pair {pair} {pin[:12]} "
                        f"(pin both copies to the same skill at mint, "
                        f"D19; unequal pins can never earn the pair star)")
        elif pin and not mine:
            errs.append(f"CLAIMABLE skill pin missing (rule 41): {p} "
                        f"skill_sha empty/'-' while pair {pair} carries "
                        f"{pin[:12]} (pin both copies at mint, D19; an "
                        f"unpinned copy can never earn the pair star)")
        elif mine and not pin:
            errs.append(f"CLAIMABLE skill pin mismatch (rule 41): {p} "
                        f"skill_sha {mine[:12]} while pair {pair} is "
                        f"unpinned (pin both copies at mint, D19; an "
                        f"unpinned copy can never earn the pair star)")
    return errs

def right_first_time_errs(paths, existing, contents, existing_contents=None):
    """Rule 42 (C446/A-483): entering CLAIMABLE, right first time.

    Hadi 2026-12-17 16:56 (do it right the first time) + 14:52 (flawed
    batch deleted whole, condition added as a gate) + 01:30 (criticize
    twice) was prose: pieces existed (critique rule 28, landed pins
    rule 21) but nothing bound all four at the flip and the deleted
    batch's flaw condition lived only in INVALIDATED history. An instance
    ENTERING CLAIMABLE (flip or mint) with instance_id+type_id (a real
    mint; shape plants without identity stay with their own rules) must
    pass right_first_time.errors: (1) every source input exists in
    manifest union tree and supplied bytes hash to its pin, every
    deliverable carries a proof check; (2) exactly one owner and one
    default_lane; (3) critique >=2 passes for EVERY run_kind, production
    included (right_first_time judges critique_ok with no exemption;
    graduated production's side-chat output review stays in addition);
    (4) flaw_checks carries the named check for the
    condition that deleted the type's last flawed batch
    (core/jobs/_flaw_conditions.json; explicit none-recorded when none).
    jobs.mint stamps flaw_checks, jobs.readiness/reactivate refuse the
    flip locally; this binds hand/batch flips that bypass jobs.py.
    Pre-flight shape (empty tree, queueR373): input existence is
    unprovable there and binds at push time with the real tree; owner,
    critique and flaw checks still bind."""
    errs = []
    mod = _load_sibling("right_first_time")
    pathset = {p for p in paths if isinstance(p, str)}
    registry = None
    for q in pathset:
        if q.endswith("core/jobs/_flaw_conditions.json") \
                and (contents or {}).get(q) is not None and mod is not None:
            registry = mod.load_registry(contents[q])
    preflight = existing is not None and not existing
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        fm, entering = _entering(p, existing, contents,
                                 existing_contents, ("CLAIMABLE",))
        if not entering or not fm.get("instance_id") or not fm.get("type_id"):
            continue
        if mod is None:
            errs.append(f"right-first-time unproven (rule 42): {p} "
                        f"right_first_time module unloadable")
            continue
        prefix = p.split("plans/job_instances/")[0]
        def _full(src):
            if src.startswith("section-zero/"):
                return src
            return prefix + src if src.startswith("plans/") \
                else prefix + "plans/" + src
        pool = pathset | set(existing or ())
        in_contents = {}
        for s in fm.get("source") or []:
            if isinstance(s, dict) and s.get("path"):
                ride = (contents or {}).get(_full(str(s["path"])))
                if ride is not None:
                    in_contents[str(s["path"])] = ride
        for e in mod.errors(
                fm,
                lambda src: True if preflight else _full(src) in pool,
                in_contents, registry):
            errs.append(e + f" (rule 42): {p}")
    return errs

OPEN_UNCLAIMED = {"PLANNED", "PENDING", "CLAIMABLE", "HELD", "ESCALATED",
                  "BLOCKED"}
_FLAW_REASON_RX = re.compile(
    r"flaw|mint[- ]fault|delete[^.]*batch|batch[^.]*delete", re.I)
_UPSTREAM_RX = re.compile(r"upstream\b.*\b(invalidated|cancelled)\b", re.I)

def best_output_errs(paths, existing, contents, existing_contents=None):
    """Rule 44 (C452/A-615): best output carries forward.

    Hadi 2026-12-17 22:39 (r-2116): minted test rounds must update the
    unit PDF, starting from its best-so-far draft. An instance ENTERING
    CLAIMABLE whose unit-PDF draft input is provably older/worse than
    core/jobs/_best_drafts.json is refused (best_output.errors; the
    manifest copy of the registry binds when it rides the landing, so a
    pointer update and the mint on the new best land together). A
    _best_drafts.json landing that deletes or moves a pointer backward
    is refused. Unprovable cases pass (C439: streams never pause);
    jobs.readiness/reactivate bind locally, jobs.review(yes) records
    the carry-forward; this binds hand/batch flips bypassing jobs.py."""
    errs = []
    mod = _load_sibling("best_output")
    pathset = {p for p in paths if isinstance(p, str)}
    registry = None
    for q in pathset:
        if q.endswith("core/jobs/_best_drafts.json") \
                and (contents or {}).get(q) is not None and mod is not None:
            registry = mod.load_registry(contents[q])
            old = (existing_contents or {}).get(q)
            if old is not None:
                for e in mod.pointer_regressions(old, contents[q]):
                    errs.append(f"best-output-carries-forward (rule 44): "
                                f"{q}: {e}")
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        fm, entering = _entering(p, existing, contents,
                                 existing_contents, ("CLAIMABLE",))
        if not entering or not fm.get("instance_id") or not fm.get("type_id"):
            continue
        if mod is None:
            if str(fm.get("type_id") or "").startswith(("PDF-", "UNIT-PDF")):
                errs.append(f"best-output-carries-forward unproven "
                            f"(rule 44): {p} best_output module unloadable")
            continue
        for e in mod.errors(fm, registry):
            errs.append(e + f" (rule 44): {p}")
    return errs

def flaw_registry_errs(paths, existing, contents, existing_contents=None):
    """Rule 43 (Hadi 2026-12-17 14:52): flawed-batch deletion lands only
    with its flaw condition added to the registry in the same commit.

    The delete path is jobs.invalidate: open instances flip to
    INVALIDATED with the flaw in the history line. That history line was
    the only record, so the condition never became a gate and the remint
    could repeat it. A batch = >=2 instances of one type flipping
    open -> INVALIDATED in this landing with a flaw reason (upstream
    cascades are not flawed batches). The landing must include
    _flaw_conditions.json gaining a row (new condition name) for that
    type versus the landed registry; when the landed registry content
    is not supplied, a row for the type in the landing copy is the
    proof available. Absent/unchanged/wrong-type registry refuses."""
    errs = []
    deleted = {}
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue
        fm = _fm_dict(text)
        if fm.get("lifecycle") != "INVALIDATED" or not fm.get("type_id"):
            continue
        old = (existing_contents or {}).get(p)
        old_lc = _lc(old)[0] if old is not None else None
        reason = ""
        for h in reversed(fm.get("history") or []):
            m = re.search(r"([A-Z_]+)->INVALIDATED\b(.*)", str(h))
            if m:
                if old_lc is None:
                    old_lc = m.group(1)
                reason = m.group(2)
                break
        if old_lc not in OPEN_UNCLAIMED:
            continue
        if _UPSTREAM_RX.search(reason) or not _FLAW_REASON_RX.search(reason):
            continue
        deleted.setdefault(str(fm["type_id"]), []).append(
            str(fm.get("instance_id") or p))
    batches = {t: ids for t, ids in deleted.items() if len(ids) >= 2}
    if not batches:
        return errs
    reg_path = next((q for q in paths if isinstance(q, str)
                     and q.endswith("core/jobs/_flaw_conditions.json")
                     and (contents or {}).get(q) is not None), None)
    def _rows(text):
        try:
            types = json.loads(text).get("types") or {}
        except Exception:
            return {}
        return {t: {str(r.get("name")) for r in rows or []
                    if isinstance(r, dict) and r.get("name")}
                for t, rows in types.items()}
    new_rows = _rows(contents[reg_path]) if reg_path else {}
    old_text = (existing_contents or {}).get(reg_path) if reg_path else None
    old_rows = _rows(old_text) if old_text is not None else None
    for t, ids in sorted(batches.items()):
        gained = new_rows.get(t, set())
        if old_rows is not None:
            gained = gained - old_rows.get(t, set())
        if not gained:
            errs.append(
                f"flaw-registry upkeep (rule 43): batch of {len(ids)} open "
                f"{t} instances deleted as flawed ({', '.join(sorted(ids))}) "
                f"but _flaw_conditions.json gains no row for {t} in this "
                f"landing (Hadi 14:52: delete the batch whole, add the "
                f"condition as a gate, then remint)")
    return errs


def unit_lock_errs(paths, existing, contents, existing_contents=None):
    """Rule 45 (C475/A-1480): unit lock enforcement (unit_lock_gate.py).

    Hadi 2026-12-19 16:18: a unit locks only at PDF+JSON+assets all 100%
    with his stamp, then changes only via A/B variant; U1/U2 at 95 are in
    the A/B era, NOT locked (21:11). A LOCK record landing as locked must
    prove 100%x3 + stamp (drafts pass); unlocking a landed locked record
    refuses; a direct edit to a locked unit's files refuses unless an A/B
    record naming the unit rides the same manifest. Lock content comes
    from the manifest, supplied contents, or existing_contents (jobcommit
    supplies local/landed lock text); a unit edit whose landed lock text
    is unprovable refuses named, never silently passes. Scope is only
    lock records + unit files: mint/approve/pickup never pause (C439)."""
    mod = _load_sibling("unit_lock_gate")
    if mod is None:
        return ["unit lock (rule 45): unit_lock_gate module unloadable"]
    errs = []
    contents = contents or {}; existing_contents = existing_contents or {}
    pathset = {q for q in paths if isinstance(q, str)}
    locks = {}
    for src in (existing_contents, contents):
        for q, text in src.items():
            m = mod.LOCK_RX.search(q or "")
            if m and text is not None:
                try:
                    locks[m.group(2)] = mod.load_record(text, q)
                except Exception as e:
                    errs.append(f"unit lock (rule 45): unreadable lock record {q}: {e}")
    for q in sorted(pathset):
        m = mod.LOCK_RX.search(q)
        if not m:
            continue
        text = contents.get(q)
        if text is None:
            errs.append(f"unit lock (rule 45) unproven (no content given): {q}")
            continue
        try:
            rec = mod.load_record(text, q)
        except Exception as e:
            errs.append(f"unit lock (rule 45): unreadable lock record {q}: {e}")
            continue
        if rec.get("unit") != m.group(2):
            errs.append(f"unit lock (rule 45): record unit {rec.get('unit')!r} "
                        f"!= path unit {m.group(2)}: {q}")
        errs += [f"{e} (rule 45): {q}" for e in mod.lock_record_errs(rec)]
        old_text = existing_contents.get(q)
        if old_text is not None:
            try:
                old = mod.load_record(old_text, q)
            except Exception:
                old = None
            if old is not None and mod.is_locked(old) and not mod.is_locked(rec):
                errs.append(f"unit lock (rule 45): unlocking landed locked "
                            f"{m.group(2)} refused: {q}")
    ab_texts = [contents[q] for q in pathset
                if mod.AB_PATH_RX.search(q) and contents.get(q) is not None]
    for q in sorted(pathset):
        if mod.LOCK_RX.search(q):
            continue
        unit = mod.unit_of_path(q)
        if not unit:
            continue
        if unit not in locks:
            lock_path = [x for x in (existing or set())
                         if mod.LOCK_RX.search(x or "")
                         and mod.LOCK_RX.search(x).group(2) == unit]
            if lock_path:
                errs.append(f"unit lock (rule 45) unproven (landed lock text "
                            f"not supplied for {unit}): {q}")
            continue
        errs += [f"{e} (rule 45)" for e in mod.edit_errs([q], locks, ab_texts)]
    return errs

def shell_parse_errs(paths, existing, contents, existing_contents=None):
    """Rule 45 (C313/A-1237): minted deliverable checks shell-parse.

    A new instance landing in an open state, or any instance entering
    CLAIMABLE, refuses while a deliverable check fails `bash -n`
    (right_first_time.deliverable_check_errors, the one shared rule;
    fail closed when the sibling is unloadable). Same-state legacy
    edits are not re-gated, so sealing/invalidating a pre-gate round
    (REG11 itself) never traps. Mint/approve/pickup are not paused:
    only the flawed mint/flip refuses, naming the exact command."""
    errs = []
    mod = _load_sibling("right_first_time")
    for p in paths:
        if not isinstance(p, str) or not INSTANCE_RX.search(p):
            continue
        text = (contents or {}).get(p)
        if text is None:
            continue  # duplicate-key rule refuses unproven
        fm = _fm_dict(text)
        lc = fm.get("lifecycle")
        is_new = existing is None or p not in existing
        _, entering = _entering(p, existing, contents,
                                 existing_contents, ("CLAIMABLE",))
        if not (entering or (is_new and lc in (
                "PLANNED", "PENDING", "HELD", "CLAIMABLE", "CLAIMED",
                "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW"))):
            continue
        if mod is None or not hasattr(mod, "deliverable_check_errors"):
            errs.append(f"shell-parse unproven (rule 45): {p} "
                        f"right_first_time module unloadable")
            continue
        for e in mod.deliverable_check_errors(fm):
            errs.append(e + f" (rule 45): {p}")
    return errs


def validate(paths, existing=None, contents=None, existing_contents=None, now=None, existing_shas=None, head=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not p:
            errs.append(f"manifest path not a non-empty string: {p!r}"); continue
        if p.startswith("/") or ".." in p.split("/"):
            errs.append(f"manifest path escapes repo: {p}")
        elif not p.startswith("section-zero/"):
            errs.append(f"manifest path must start section-zero/: {p}")
        if RESP_RX.search(p):
            if existing is None:
                errs.append(f"resp create-only unproven (no tree given): {p}")
            elif p in existing:
                errs.append(f"resp already exists, create-only (file resp<N+1>): {p}")
        if ALLOC_RX.search(p):
            if existing is None:
                errs.append(f"alloc lock create-only unproven (no tree given): {p}")
            elif p in existing:
                errs.append(f"alloc lock already exists, id reserved by another stream (re-allocate): {p}")
    for p in paths:
        if isinstance(p, str) and LANE_RESP_RX.search(p) and (existing is None or p not in existing):
            text = (contents or {}).get(p)
            if text is None:
                errs.append(f"lane resp bound shape unproven (no content given): {p}")
            else:
                vals = {}
                for k in RESP_KEYS:
                    got = re.findall(rf"(?m)^{k}: (.+)$", text)
                    if len(got) != 1:
                        errs.append(f"lane resp needs exactly one {k}: line (found {len(got)}): {p}")
                    else:
                        vals[k] = got[0].strip()
                m = re.search(r"(hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+)-resp\.md$", p)
                if m and "session_log" in vals:
                    want = "plans/" + m.group(1) + ".session.log"
                    if vals["session_log"] != want:
                        errs.append(f"lane resp session_log {vals['session_log']!r} != worker log {want!r}: {p}")
                rlog = p[: -len("-resp.md")] + "-resp.session.log"
                if rlog not in paths:
                    errs.append(f"lane resp without resp session log in same manifest: {p} needs {rlog}")
                elif "agent_session" in vals:
                    ltext = (contents or {}).get(rlog)
                    if ltext is None:
                        errs.append(f"lane resp session log unproven (no content given): {rlog}")
                    else:
                        lines = ltext.splitlines()
                        got = re.findall(r"(?m)^session_id: (.+)$", ltext)
                        if not lines or lines[0] != f"session_id: {vals['agent_session']}" or got != [vals["agent_session"]]:
                            errs.append(f"lane resp session log first line must be exactly 'session_id: {vals['agent_session']}' with no second session_id line, got {got}: {rlog}")
                tldr = p[: -len("-resp.md")] + ".md"
                ttext = (contents or {}).get(tldr)
                if ttext is None:
                    errs.append(f"lane resp value binding unproven (paired TLDR content not given): {p} needs {tldr}")
                else:
                    for rk, tk in (("picked", "picked"), ("tldr_commit", "commit")):
                        tv = re.findall(rf"(?m)^{tk}: (.+)$", ttext)
                        if len(tv) != 1:
                            errs.append(f"lane resp paired TLDR needs exactly one {tk}: line (found {len(tv)}): {tldr}")
                        elif rk in vals and vals[rk] != tv[0].strip():
                            errs.append(f"lane resp {rk} {vals[rk]!r} != TLDR {tk} {tv[0].strip()!r} (exact copy): {p}")
                    # r7 (tldr0737): a-line count/shape + decision/flow
                    # converse, mirroring OPS-LANE-RESPOND v9 deliverable
                    # check; Execute 0658 landed 3 a-lines for 2 actions
                    # with unbound done shapes.
                    df = {}
                    for k in ("decision", "flow"):
                        got = re.findall(rf"(?m)^{k}: (.+)$", text)
                        if len(got) != 1:
                            errs.append(f"lane resp needs exactly one {k}: line (found {len(got)}): {p}")
                        else:
                            df[k] = got[0].strip()
                    if len(df) == 2:
                        if not re.fullmatch(r"accept|blocked \u2014 .{10,}|rerun \u2014 .{10,}", df["decision"]):
                            errs.append(f"lane resp decision shape unbound {df['decision']!r}: {p}")
                        if not re.fullmatch(r"none|redo \S+-R|reactivated \S+|escalated .{3,}", df["flow"]):
                            errs.append(f"lane resp flow shape unbound {df['flow']!r}: {p}")
                        if (df["decision"] == "accept") != (df["flow"] == "none"):
                            errs.append(f"lane resp decision/flow converse broken ({df['decision']!r} vs flow {df['flow']!r}): {p}")
                    acts = re.findall(r"^([0-9]+)\. ", ttext.split("\nactions:\n", 1)[1], re.M) if "\nactions:\n" in ttext else []
                    none_acts = "actions: none" in ttext.splitlines()
                    alines = [x for x in text.splitlines() if re.match(r"a[0-9]+: ", x)]
                    if none_acts:
                        if alines:
                            errs.append(f"lane resp a-lines present but TLDR actions: none ({len(alines)}): {p}")
                    elif len(alines) != len(acts) or not acts:
                        errs.append(f"lane resp a-line count {len(alines)} != TLDR actions {len(acts)}: {p}")
                    else:
                        for i, line in enumerate(alines):
                            # v11 (r8-2): done cites its jobcommit job id
                            # (done queued <JOBID> / done <JOBID>); old bare
                            # queued/sha forms still pass this landing mirror
                            # during the transition so in-flight v10 resps
                            # are not refused at push — the v11 deliverable
                            # check (resp_bind_check) refuses them, and this
                            # mirror tightens once lanes write v11 shape
                            # (parked in job_types/_later/OPS-LANE-RESPOND.md).
                            if not re.fullmatch(r"a%d: (done (queued( (?!TLDR-(?![BP]?[0-9]{4}[a-z]?$))[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)+)?|TLDR-[BP]?[0-9]{4}[a-z]?|[0-9a-f]{12,40}|(?!TLDR-(?![BP]?[0-9]{4}[a-z]?$))[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)+)|routed .{3,})" % (i + 1), line):
                                errs.append(f"lane resp a-line {i + 1} shape unbound {line!r}: {p}")
    for p in paths:
        if isinstance(p, str) and INSTANCE_RX.search(p):
            text = (contents or {}).get(p)
            if text is None:
                errs.append(f"instance duplicate-key check unproven (no content given): {p}")
            else:
                fm = _fm(text)
                keys = re.findall(r"(?m)^([A-Za-z_][\w-]*):", fm)
                dup = sorted({k for k in keys if keys.count(k) > 1})
                if dup:
                    errs.append(f"instance duplicate front-matter keys {dup} (union-merged parallel mint?): {p}")
    for p in paths:
        if isinstance(p, str) and p.endswith("plans/hq/HQ.json"):
            text = (contents or {}).get(p)
            if text is None:
                errs.append(f"HQ.json integrity unproven (no content given): {p}")
            else:
                try:
                    msgs = json.loads(text).get("messages")
                except Exception as e:
                    errs.append(f"HQ.json does not parse ({e}): {p}"); msgs = None
                if msgs is not None:
                    if not isinstance(msgs, list):
                        errs.append(f"HQ.json messages is not a list: {p}")
    errs += claim_errs(paths, existing, contents, existing_contents, now)
    errs += lifecycle_errs(paths, existing, contents, existing_contents, now)
    errs += result_freshness_errs(paths, contents)
    errs += mint_reset_errs(paths, existing, contents, existing_contents)
    errs += pipeline_errs(paths, contents)
    errs += workclaim_errs(paths, existing, contents, existing_contents, now)
    errs += note_action_errs(paths, existing, contents)
    errs += expiry_errs(paths, existing, contents, now)
    errs += registry_errs(paths, existing, contents, existing_contents)
    errs += consumer_errs(paths, existing, contents)
    errs += pin_landed_errs(paths, existing, contents, existing_shas)
    errs += resp_bind_errs(paths, existing, contents, existing_contents)
    errs += role_claim_errs(paths, existing, contents, existing_contents)
    errs += experience_errs(paths, existing, contents)
    errs += stamp_errs(paths, existing, contents, existing_contents)
    errs += dead_end_errs(paths, existing, contents, existing_contents)
    errs += new_mint_errs(paths, existing, contents)
    errs += estimated_errs(paths, existing, contents)
    errs += deadline_errs(paths, existing, contents)
    errs += kind_errs(paths, existing, contents, existing_contents)
    errs += list_mark_errs(paths, existing, contents, existing_contents)
    errs += side_review_errs(paths, existing, contents, existing_contents)
    errs += cross_review_errs(paths, existing, contents, existing_contents)
    errs += evidence_panel_errs(paths, existing, contents, existing_contents)
    errs += ledger_quote_errs(paths, existing, contents, existing_contents, head)
    errs += context_pack_errs(paths, existing, contents, existing_contents)
    errs += note_claim_errs(paths, existing, contents, existing_contents)
    errs += target_existence_errs(paths, existing, contents, existing_contents)
    errs += skill_pin_errs(paths, existing, contents, existing_contents)
    errs += right_first_time_errs(paths, existing, contents, existing_contents)
    errs += flaw_registry_errs(paths, existing, contents, existing_contents)
    errs += unit_lock_errs(paths, existing, contents, existing_contents)
    errs += best_output_errs(paths, existing, contents, existing_contents)
    errs += shell_parse_errs(paths, existing, contents, existing_contents)
    # split seal: new instance output/submit note must carry its instance
    pathset = {p for p in paths if isinstance(p, str)}
    for p in pathset:
        if existing is not None and p in existing:
            continue
        m = INSTANCE_OUTPUT_RX.search(p) or SUBMIT_RX.search(p)
        if m:
            inst = f"{m.group(1)}plans/job_instances/{m.group(2).removesuffix('.files')}.md"  # queueR272: <id>.files/ is the instance files dir, not instance <id>.files
            if inst not in pathset:
                errs.append(f"split seal: new instance output/submit without instance file in same manifest: {p} needs {inst}")
    # seal-files: new lane TLDR claiming submitted must carry the instance
    for p in pathset:
        m = LANE_TLDR_RX.search(p)
        if not m or (existing is not None and p in existing):
            continue
        text = (contents or {}).get(p)
        if text is None:
            errs.append(f"lane TLDR seal-files check unproven (no content given): {p}"); continue
        picked = re.findall(r"(?m)^picked: ([A-Za-z0-9][\w-]*)", text)
        stamps = re.findall(r"(?m)^stamps: (.+)$", text)
        if picked and picked[0] != "none" and stamps and re.search(r"submitted (?!none\b)\S", stamps[0]):
            inst = f"{m.group(1)}plans/job_instances/{picked[0]}.md"
            # historical-wake exception (n-3077/r-2433): pre-20261219 wake
            # whose instance is already in tree lands without carrying it
            _stamp = re.search(r"/(\d{8})-\d{4}\.md$", p)
            _hist = bool(_stamp and _stamp.group(1) < "20261219"
                         and existing is not None and inst in existing)
            if inst not in pathset and not _hist:
                errs.append(f"seal-files: lane TLDR claims submitted for {picked[0]} without instance file in same manifest: {p} needs {inst}")
    # alloc pairing: new note <-> its lock, same manifest
    for p in pathset:
        m = NOTE_RX.search(p)
        if m and (existing is None or p not in existing):
            lead, pre, num = m.group(2), m.group(3), m.group(4)
            pool = (existing or set()) | pathset
            if pool:
                twin = [q for q in pool if q != p and NOTE_RX.search(q)
                        and NOTE_RX.search(q).group(2).lower() == lead.lower()
                        and int(NOTE_RX.search(q).group(4)) == int(num)]
                if twin:
                    errs.append(f"duplicate inbox id already in tree (re-allocate): {p} collides {sorted(twin)[0]}")
            lock = p.rsplit("/", 1)[0] + f"/_alloc/{pre}-{num}.lock"
            if lock not in pathset:
                errs.append(f"inbox note without alloc lock in same manifest (pairing, queueR156): {p} needs {lock}")
        m = ALLOC_RX.search(p)
        if m:
            lead, pre, num = m.group(2), m.group(3), m.group(4)
            if not any(NOTE_RX.search(q) and NOTE_RX.search(q).group(2) == lead
                       and int(NOTE_RX.search(q).group(4)) == int(num) for q in pathset):
                errs.append(f"alloc lock without its inbox note in same manifest (pairing, queueR156): {p}")
    return errs

def existing_from(tree):
    rows = tree.get("entries") or tree.get("tree") or [] if isinstance(tree, dict) else tree
    return {r["path"] for r in rows if isinstance(r, dict) and r.get("path")}

def selftest():
    ok = 0
    good = ["section-zero/jobs/plans/hq/inbox_noema/n-1-x.md",
            "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-1.lock",
            "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-noema-resp8.md"]
    assert validate(good, {"section-zero/other.md"}) == []; ok += 1
    assert validate(["repo/section-zero/x.md"], set()); ok += 1          # stray prefix
    assert validate(["plans/hq/inbox_noema/n-1.md"], set()); ok += 1    # missing prefix
    assert validate(["/section-zero/x.md"], set()); ok += 1              # absolute
    assert validate(["section-zero/../etc/passwd"], set()); ok += 1     # traversal
    resp = "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-noema-resp7.md"
    assert validate([resp], {resp}); ok += 1                             # resp overwrite
    assert validate([resp], None); ok += 1                               # resp, no tree
    assert validate([resp.replace("resp7", "resp8")], {resp}) == []; ok += 1  # new round ok
    review = "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-ravi-r8.md"
    assert validate([review], {review}) == []; ok += 1                   # reviews not resp-gated
    lock = "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-2028.lock"
    note = "section-zero/jobs/plans/hq/inbox_noema/n-2028-x.md"
    assert validate([lock, note], {"section-zero/other.md"}) == []; ok += 1  # paired ok
    assert validate([lock], {lock}); ok += 1                            # lock collision
    assert validate([lock], None); ok += 1                              # lock, no tree
    assert validate([note], set()); ok += 1                    # note w/o lock refused
    assert validate([lock], set()); ok += 1                    # lock w/o note refused
    assert validate([note], {note}) == []; ok += 1             # existing note exempt
    assert validate(["section-zero/jobs/plans/hq/inbox_ravi/r-git-161926.md"], set()) == []; ok += 1  # non-numeric exempt
    wrong = "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-2029.lock"
    assert validate([note, wrong], set()); ok += 1             # mismatched id refused
    twin = "section-zero/jobs/plans/hq/inbox_noema/n-2028-y.md"
    assert validate([note, lock], {twin}); ok += 1             # dup id other slug refused
    assert validate([note], {note}) == []; ok += 1             # same path exempt (again)
    other = "section-zero/jobs/plans/hq/inbox_ravi/r-2028-y.md"
    assert validate([note, lock], {other}) == []; ok += 1      # other lead same num ok
    twin2 = "section-zero/jobs/plans/hq/inbox_noema/n-2028-z.md"
    assert validate([note, twin2, lock], set()); ok += 1       # intra-manifest twin refused (wake0223)
    lz = "section-zero/jobs/plans/hq/inbox_noema/n-02028-x.md"
    lzlock = "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-02028.lock"
    assert validate([lz, lzlock], {twin}); ok += 1            # leading-zero twin refused (wake0223)
    up = "section-zero/jobs/plans/hq/inbox_noema/N-2028-x.md"
    assert validate([up], {twin}); ok += 1                     # uppercase twin refused (wake0223)
    lr = "section-zero/jobs/plans/hq/lane_tldr/Execute/20261216-0231-resp.md"
    lt = lr[: -len("-resp.md")] + ".md"
    good_resp = "re: 20261216-0231\nexperience: none | type: T\npicked: X (T@v1)\ntldr_commit: queued TLDR-0231\nagent_session: s1\nsession_log: plans/hq/lane_tldr/Execute/20261216-0231.session.log\ndecision: accept\nflow: none\na1: done TLDR-0231\na2: routed Ravi-main A-102\n"
    good_tldr = "picked: X (T@v1)\ncommit: queued TLDR-0231\nactions:\n1. review\n2. route\n"
    llog = lr[: -len("-resp.md")] + "-resp.session.log"
    good_log = "session_id: s1\nRUN y exit 0\n"
    asks_p = "section-zero/jobs/plans/hq/asks.jsonl"
    asks_c = json.dumps({"ev": "add", "id": "A-102", "job": "x"}) + "\n"  # rule 22 fixture
    assert validate([lr, llog], set(), {lr: good_resp, lt: good_tldr, llog: good_log, asks_p: asks_c}) == []; ok += 1   # bound resp+log ok
    # sprint0756 standalone-copy plants: fallback OWNED matches owned
    # tokens, never a bare person, and cannot drift from the sibling
    assert _OWNED_FALLBACK.findall("routed Ravi-main A-102 r-1234") == ["A-102", "r-1234"]; ok += 1
    assert _OWNED_FALLBACK.findall("routed Ravi-main") == []; ok += 1
    assert _resp_bind_owned_rx().pattern == _OWNED_FALLBACK.pattern; ok += 1  # drift guard vs sibling resp_bind_check.OWNED
    assert _load_sibling("mint_critique") is not None and hasattr(_load_sibling("mint_critique"), "critique_ok"); ok += 1  # sibling loader finds mint_critique in standard layouts
    assert validate([lr, llog], set(), {lr: good_resp + "a3: done resp commit\n", lt: good_tldr, llog: good_log}); ok += 1  # r7 Execute 0658 extra a-line refused
    assert validate([lr, llog], set(), {lr: good_resp.replace("a1: done TLDR-0231", "a1: done resp commit"), lt: good_tldr, llog: good_log}); ok += 1  # r7 unbound done shape refused
    assert validate([lr, llog], set(), {lr: good_resp.replace("a1: done TLDR-0231", "a1: done queued TLDR-0231"), lt: good_tldr, llog: good_log, asks_p: asks_c}) == []; ok += 1  # v11 r8-2 done queued <JOBID> passes mirror
    assert validate([lr, llog], set(), {lr: good_resp.replace("a1: done TLDR-0231", "a1: done queued DEV-0231a"), lt: good_tldr, llog: good_log, asks_p: asks_c}) == []; ok += 1  # v11 r8-2 non-TLDR job id passes mirror
    assert validate([lr, llog], set(), {lr: good_resp.replace("a1: done TLDR-0231", "a1: done queued TLDR-X0231"), lt: good_tldr, llog: good_log}); ok += 1  # invented TLDR-X family refused
    assert validate([lr, llog], set(), {lr: good_resp.replace("flow: none", "flow: redo X-R"), lt: good_tldr, llog: good_log}); ok += 1  # r7 accept+redo converse refused
    assert validate([lr, llog], set(), {lr: good_resp.replace("decision: accept", "decision: blocked"), lt: good_tldr, llog: good_log}); ok += 1  # r7 bare blocked refused
    assert validate([lr, llog], set(), {lr: good_resp, lt: good_tldr.replace("actions:\n1. review\n2. route\n", "actions: none\n"), llog: good_log}); ok += 1  # r7 a-lines vs actions none refused
    assert validate([lr], set(), {lr: good_resp, lt: good_tldr}); ok += 1   # resp w/o log refused (r6)
    assert validate([lr, llog], set(), {lr: good_resp, lt: good_tldr, llog: "2026-12-16T03:00Z start\n"}); ok += 1  # Context 0300 timestamp-first refused
    assert validate([lr, llog], set(), {lr: good_resp, lt: good_tldr, llog: good_log + "session_id: s1\n"}); ok += 1  # second id refused
    assert validate([lr, llog], set(), {lr: good_resp, lt: good_tldr, llog: "session_id: other\n"}); ok += 1  # mismatched id refused
    assert validate([lr], set(), {lr: "decision: accept\n", lt: good_tldr}); ok += 1  # Context 0220 shape refused
    assert validate([lr], set()); ok += 1                          # no content unproven
    assert validate([lr], {lr}, {lr: "decision: accept\n"}) == []; ok += 1  # existing exempt
    assert validate([lr], set(), {lr: good_resp + "picked: Y\n", lt: good_tldr}); ok += 1  # duplicate key refused
    assert validate([lr], set(), {lr: good_resp}); ok += 1  # no paired TLDR content unproven (wake0243)
    assert validate([lr], set(), {lr: good_resp.replace(".session.log", "-resp.session.log"), lt: good_tldr}); ok += 1  # resp log named refused (Context 0240/0250)
    assert validate([lr], set(), {lr: good_resp.replace("picked: X (T@v1)", "picked: X"), lt: good_tldr}); ok += 1  # inexact picked copy refused
    assert validate([lr], set(), {lr: good_resp.replace("queued TLDR-0231", "95d32cf9"), lt: good_tldr}); ok += 1  # inexact tldr_commit copy refused
    inst = "section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-R1.md"
    out = "section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-R1/pages.json"
    sub = "section-zero/jobs/plans/hq/inbox_ravi/PDF-SEG-IMAGE-U7S1-ravi-R1-submit.md"
    assert validate([out, sub], {inst}); ok += 1                     # Context 0330 split seal refused
    assert validate([sub], {inst}); ok += 1                          # submit alone refused
    assert validate([inst, out, sub], {inst}, {inst: "---\nlifecycle: SUBMITTED\nseal_output: pages.json\ndone_at: 2026-12-17T00:30:00+00:00\n---\n", sub: "instance: PDF-SEG-IMAGE-U7S1-ravi-R1\nresult: pages sealed\n"}, {inst: "---\nlifecycle: CLAIMED\nattempts: 0\n---\n"}) == []; ok += 1  # one-seal manifest ok
    assert _lc("---\ncheck: 'a --- b'\nlifecycle: PENDING\nattempts: 1\n---\n") == ("PENDING", 1); ok += 1  # queueR388 inner --- in check string does not truncate fm
    assert validate([out], {inst, out}) == []; ok += 1               # existing output correction exempt
    assert validate([inst, "section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-R1.files/panel_ids.txt"], {inst}, {inst: "---\nlifecycle: CLAIMABLE\nattempts: 1\n---\n"}, {inst: "---\nlifecycle: BLOCKED\nattempts: 0\n---\n"}) == []; ok += 1  # queueR272 .files dir maps to instance, not <id>.files.md
    assert validate([inst], {inst}, {inst: "---\nlifecycle: CLAIMED\nlifecycle: CLAIMABLE\n---\n"}); ok += 1  # queueR185 dup keys
    assert validate([inst], {inst}, {inst: "---\nlifecycle: CLAIMABLE\nclaimed_by: ''\n---\n"}, {inst: "---\nlifecycle: CLAIMABLE\nattempts: 0\n---\n"}) == []; ok += 1
    assert validate([inst], {inst}); ok += 1                          # no content unproven
    hq = "section-zero/jobs/plans/hq/HQ.json"
    assert validate([hq], {hq}, {hq: '{"messages":[{"id":"a"}]}'}) == []; ok += 1
    assert validate([hq], {hq}, {hq: '{"messages":[{"id":"a"}{"id":"b"}]}'}); ok += 1  # queueR196 missing comma
    assert validate([hq], {hq}, {hq: '{"messages":{}}'}); ok += 1  # messages not a list
    assert validate([hq], {hq}); ok += 1                          # no content unproven
    tldr8 = "section-zero/jobs/plans/hq/lane_tldr/Context/20261216-0508.md"
    seal8 = "picked: PDF-SEG-IMAGE-U6S1-ravi-R4-R (PDF-SEG-IMAGE@v11)\nstamps: handoff-free; claimed 2026-12-16T05:10:32+00:00 \u00b7 submitted 2026-12-16T05:12:21+00:00 \u00b7 own 1.8 min\n"
    inst8 = "section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R.md"
    assert validate([tldr8], set(), {tldr8: seal8}); ok += 1        # Context 0508 shape refused (r-996)
    assert validate([tldr8, inst8], set(), {tldr8: seal8, inst8: "---\nlifecycle: SUBMITTED\n---\n"}) == []; ok += 1
    assert validate([tldr8], set(), {tldr8: seal8.replace("submitted 2026", "submitted none 2026")}) == []; ok += 1
    assert validate([tldr8], set(), {tldr8: "picked: none \u2014 exit 3\nstamps: handoff-free; claimed none \u00b7 submitted none\n"}) == []; ok += 1
    assert validate([tldr8], {tldr8}, {tldr8: seal8}) == []; ok += 1  # existing TLDR exempt
    assert validate([tldr8], set()); ok += 1                          # no content unproven
    # historical-wake exception (n-3077/r-2433): pre-20261219 wake + instance in tree lands
    assert validate([tldr8], {inst8}, {tldr8: seal8}) == []; ok += 1
    # instance absent from tree (Forward 20261217-1409 / R18 shape) stays refused
    assert validate([tldr8], {"section-zero/jobs/plans/job_instances/OTHER.md"}, {tldr8: seal8}); ok += 1
    # fresh wake (20261219+) gets no exception even with instance in tree
    tldr9 = tldr8.replace("20261216-0508", "20261219-0508")
    assert validate([tldr9], {inst8}, {tldr9: seal8}); ok += 1
    # no tree given = unproven, exception never applies
    assert validate([tldr8], None, {tldr8: seal8}); ok += 1
    cp = "section-zero/jobs/plans/job_types/_claims/locks/PDF-SEG-IMAGE.review.v11.lock"
    cnow = dt.datetime(2026, 12, 16, 10, 45, tzinfo=dt.timezone.utc)
    def CL(lead, stream, at): return json.dumps({"type": "PDF-SEG-IMAGE", "kind": "review", "version": 11, "lead": lead, "stream": stream, "at": at})
    cmine = CL("noema", "w208", "2026-12-16T10:45:00+00:00")
    clive = CL("ravi", "s1", "2026-12-16T10:40:00+00:00")
    cdead = CL("ravi", "s1", "2026-12-16T09:00:00+00:00")
    assert validate([cp], set(), {cp: cmine}, now=cnow) == []; ok += 1                    # fresh lock ok
    assert validate([cp], {cp}, {cp: cmine}, {cp: clive}, cnow); ok += 1                 # live overwrite refused
    assert validate([cp], {cp}, {cp: cmine}, {cp: cdead}, cnow) == []; ok += 1           # expired takeover ok
    assert validate([cp], {cp}, {cp: cmine}, None, cnow); ok += 1                        # unproven refused
    assert validate([cp], {cp}, {cp: clive}, {cp: clive}, cnow) == []; ok += 1           # same holder ok
    assert validate([cp], set(), {cp: "not json"}, now=cnow); ok += 1                    # garbage refused
    assert validate([cp + ".takeover"], set(), {cp + ".takeover": ""}, now=cnow); ok += 1  # mutex refused
    crel = cp + ".released-20261216T104500"
    assert validate([crel], {crel}, {}, now=cnow); ok += 1                               # release create-only

    # queueR257 rule 12 lifecycle regression plants
    def LC(lc, at=0): return f"---\nlifecycle: {lc}\nattempts: {at}\n---\n"
    assert validate([inst], {inst}, {inst: LC("KILLED",0)}, {inst: LC("CLAIMABLE",1)}); ok += 1   # queueR252 clobber refused
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",1)}, {inst: LC("KILLED",0)}) == []; ok += 1  # reactivate ok
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",0)}, {inst: LC("KILLED",0)}); ok += 1   # reactivate no increment refused
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",1)}, {inst: LC("ESCALATED",0)}) == []; ok += 1  # TLDR-1528 escalated reactivate ok
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",0)}, {inst: LC("ESCALATED",0)}); ok += 1        # escalated no increment refused
    assert validate([inst], {inst}, {inst: LC("ESCALATED",0)}, {inst: LC("HELD",0)}) == []; ok += 1       # held->escalated ok
    assert validate([inst], {inst}, {inst: LC("HELD",0)}, {inst: LC("ESCALATED",0)}) == []; ok += 1       # BACKLOG-W2 escalated->held rehold ok
    assert validate([inst], {inst}, {inst: "---\nlifecycle: INVALIDATED\nattempts: 0\nhistory:\n- 2026-12-18T01:00:00+00:00 ESCALATED->INVALIDATED escalated kill noted reason here\n---\n"}, {inst: LC("ESCALATED",0)}) == []; ok += 1  # BACKLOG-W2 escalated->invalidated kill ok (reasoned, rule 27)

    # n-2422 rule 23 role-claim plants (Reviews-0238/0338 builder claims)
    rip = "section-zero/jobs/plans/job_instances/PDF-PANEL-IMAGE-U7S2P4-noema-REG1.md"
    def RI(lc, role, cb): return f"---\nlifecycle: {lc}\nattempts: 0\nrole: {role}\nclaimed_by: '{cb}'\nclaimed_at: 2026-12-17T04:00:00+00:00\nkill_at: 2026-12-17T04:20:00+00:00\nseal_output: out.md\ndone_at: 2026-12-17T04:10:00+00:00\n---\n"  # W11: claim/seal marks (watchdog1158 parity) so ok-plants stay ok
    _claimable = RI("CLAIMABLE", "builder", "")
    assert any("role-claim" in e for e in validate([rip], {rip}, {rip: RI("CLAIMED", "builder", "Reviews-0338")}, {rip: _claimable})); ok += 1  # Reviews->builder refused
    assert validate([rip], {rip}, {rip: RI("CLAIMED", "builder", "Execute-0338")}, {rip: _claimable}) == []; ok += 1   # Execute->builder ok
    assert validate([rip], {rip}, {rip: RI("CLAIMED", "reviewer", "Reviews-0338")}, {rip: RI("CLAIMABLE", "reviewer", "")}) == []; ok += 1  # Reviews->reviewer ok
    assert validate([rip], {rip}, {rip: RI("SUBMITTED", "builder", "Reviews-0338")}, {rip: RI("CLAIMED", "builder", "Reviews-0338")}) == []; ok += 1  # landed-claim seal exempt
    assert validate([rip], {rip}, {rip: RI("CLAIMED", "builder", "Learning-0338")}, {rip: _claimable}) == []; ok += 1  # Learning fallback exempt
    assert validate([rip], {rip}, {rip: RI("CLAIMED", "reviewer", "Context-0338")}, {rip: RI("CLAIMABLE", "reviewer", "")}) == []; ok += 1  # unknown lane role passes
    # n-2422 rule 24 experience plants (OPS-LANE-RESPOND v15 contract)
    er = "section-zero/jobs/plans/hq/lane_wakeup/Execute/20261217-0400-resp.md"
    et = er[: -len("-resp.md")] + ".md"; elog = er[: -len("-resp.md")] + "-resp.session.log"
    eresp = ("re: 20261217-0400\npicked: X-1 (PDF-X@v1)\ntldr_commit: queued TLDR-0400\n"
             "agent_session: s1\nsession_log: plans/hq/lane_wakeup/Execute/20261217-0400.session.log\n"
             "decision: accept\nflow: none\na1: done TLDR-0400\nfindings routed: none\n")
    etldr = "picked: X-1 (PDF-X@v1)\ncommit: queued TLDR-0400\nactions:\n1. run\n"
    def EXP(resp): return validate([er, elog], set(), {er: resp, et: etldr, elog: good_log})
    assert any("experience" in e for e in EXP(eresp)); ok += 1                       # accept+picked, no line refused
    assert EXP(eresp + "experience: none | type: PDF-X\n") == []; ok += 1          # with line passes
    assert EXP(eresp + "experience: minor | type: PDF-Y | t | L\u00d7I=3 | parked: plans/job_types/_later/PDF-Y.md\n"); ok += 1  # wrong type refused
    assert EXP(eresp.replace("decision: accept", "decision: blocked \u2014 xxxxxxxxxx").replace("flow: none", "flow: escalated owner")) == []; ok += 1  # blocked exempt
    assert validate([et], set(), {et: etldr}) == []; ok += 1                        # non-resp unaffected
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",0)}, {inst: LC("DONE",0)}); ok += 1     # DONE regression refused
    assert validate([inst], {inst}, {inst: "---\nlifecycle: INVALIDATED\nattempts: 0\nhistory:\n- 2026-12-18T01:00:00+00:00 DONE->INVALIDATED superseded batch flaw delete remint\n---\n"}, {inst: LC("DONE",0)}) == []; ok += 1  # DONE->INVALIDATED ok (reasoned, rule 27)
    assert validate([inst], {inst}, {inst: LC("HELD",0)}, {inst: LC("CLAIMABLE",0)}) == []; ok += 1     # CLAIMABLE->HELD ok
    assert validate([inst], {inst}, {inst: LC("DONE",0)}, {inst: LC("SUBMITTED",0)}) == []; ok += 1     # stamp ok
    assert validate([inst], {inst}, {inst: LC("CLAIMED",0)}); ok += 1                             # overwrite unproven refused
    # watchdog1048 reachability plants (r-1045 divergence, scored + capped)
    # watchdog1158 claim/seal-mark plants (r-1838 parity with gh_batch n-2560)
    def LCM(lc, extra=""): return "---\nlifecycle: " + lc + "\nattempts: 0\n" + extra + "---\n"
    _cm = "claimed_by: Forward-1158\nclaimed_at: 2026-12-17T17:00:00+00:00\nkill_at: 2026-12-17T17:20:00+00:00\n"
    _sm = "seal_output: out.md\ndone_at: 2026-12-17T17:10:00+00:00\n"
    assert validate([inst], {inst}, {inst: LC("CLAIMED",0)}, {inst: LC("CLAIMABLE",0)}); ok += 1        # plain claim refused
    assert validate([inst], {inst}, {inst: LC("RUNNING",0)}, {inst: LC("CLAIMABLE",0)}); ok += 1        # plain running refused
    assert validate([inst], {inst}, {inst: LCM("CLAIMED", _cm)}, {inst: LC("CLAIMABLE",0)}) == []; ok += 1  # honest claim ok
    assert validate([inst], {inst}, {inst: LC("SUBMITTED",0)}, {inst: LCM("RUNNING", _cm)}); ok += 1     # plain seal refused
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _cm + _sm)}, {inst: LCM("RUNNING", _cm)}) == []; ok += 1  # honest seal ok
    assert validate([inst], {inst}, {inst: LC("SUBMITTED",0)}, {inst: LC("CLAIMABLE",0)}); ok += 1       # plain claim+seal refused
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _cm + _sm)}, {inst: LC("CLAIMABLE",0)}) == []; ok += 1  # claim+seal one commit ok
    # A-556 seal-identity plants: other actor over fresh landed claim refused, claimer/stale ok
    _lane = "claimed_by: Context-2025\nclaimed_at: 2026-12-18T01:26:09+00:00\nkill_at: 2026-12-18T01:46:09+00:00\n"
    _pipe = "claimed_by: noema-pipeline-next2145\nclaimed_at: 2026-12-18T01:26:23+00:00\nkill_at: 2026-12-18T01:46:23+00:00\n"
    _t556 = dt.datetime(2026, 12, 18, 1, 26, 23, tzinfo=dt.timezone.utc)
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _pipe + _sm)}, {inst: LCM("CLAIMED", _lane)}, now=_t556); ok += 1  # A-556 pipeline seal over fresh lane claim refused
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _lane + _sm)}, {inst: LCM("CLAIMED", _lane)}, now=_t556) == []; ok += 1  # claimer seals own fresh claim ok
    assert validate([inst], {inst}, {inst: LCM("CLAIMED", _pipe)}, {inst: LCM("CLAIMED", _lane)}, now=_t556); ok += 1  # same-lifecycle claim steal refused
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _pipe + _sm)}, {inst: LCM("SUBMITTED", _lane + _sm)}, now=_t556); ok += 1  # reseal past CLAIMED by another refused
    assert validate([inst], {inst}, {inst: LCM("SUBMITTED", _pipe + _sm)}, {inst: LCM("CLAIMED", _lane)}, now=dt.datetime(2026, 12, 18, 2, 0, tzinfo=dt.timezone.utc)) == []; ok += 1  # stale-claim rescue seal ok
    assert validate([inst], {inst}, {inst: LC("DONE",0)}, {inst: LC("SUBMITTED",0)}) == []; ok += 1      # legacy sealed stamp not re-gated
    assert validate([inst], {inst}, {inst: LC("DONE",0)}, {inst: LC("CLAIMABLE",0)}); ok += 1            # maker self-DONE refused
    assert validate([inst], {inst}, {inst: LC("REJECTED",0)}, {inst: LC("CLAIMED",0)}); ok += 1          # maker self-REJECT refused
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",1)}, {inst: LC("SUBMITTED",0)}); ok += 1       # submitted->claimable no path refused
    # watchdog1233 via_readiness plants (r-1848): plain release refused, mark ok, stale mark refused
    def RH(lc, entries): return "---\nlifecycle: " + lc + "\nattempts: 0\nhistory:\n" + "".join("- " + e + "\n" for e in entries) + "---\n"
    _rd = "2026-12-17T17:40:00+00:00 PENDING->CLAIMABLE inputs ready"
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",0)}, {inst: LC("PENDING",0)}); ok += 1        # plain PENDING release refused
    assert validate([inst], {inst}, {inst: LC("CLAIMABLE",0)}, {inst: LC("HELD",0)}); ok += 1           # plain HELD release refused
    assert validate([inst], {inst}, {inst: RH("CLAIMABLE", [_rd])}, {inst: LC("PENDING",0)}) == []; ok += 1  # honest readiness mark ok
    assert validate([inst], {inst}, {inst: RH("CLAIMABLE", [_rd])}, {inst: RH("PENDING", [_rd])}); ok += 1   # stale copied mark refused
    # A-551 plants (sprint2031): body-appended critique+readiness fragment refused;
    # test round with fm mark but no fm critique refused; honest fm critique ok
    _bodyfrag = RH("CLAIMABLE", []).replace("history:\n", "run_kind: test\nminted_by: ravi\nhistory:\n") + "- pass: 2\n  by: noema-x\n  verdict: clean\n  note: 'x'\n  side: noema\n- " + _rd + "\n"
    assert validate([inst], {inst}, {inst: _bodyfrag}, {inst: LC("PENDING", 0)}); ok += 1               # body-appended pass+mark refused
    _nomark_crit = RH("CLAIMABLE", [_rd]).replace("history:\n", "run_kind: test\nminted_by: ravi\ncritique:\n- pass: 1\n  by: ravi-x\n  at: '2026-12-17T17:00:00+00:00'\n  verdict: clean\n  note: 'p1'\n  side: ravi\nhistory:\n")
    assert validate([inst], {inst}, {inst: _nomark_crit}, {inst: LC("PENDING", 0)}); ok += 1            # test, fm mark, pass2 missing refused
    _honest = _nomark_crit.replace("history:\n", "- pass: 2\n  by: noema-x\n  at: '2026-12-17T17:10:00+00:00'\n  verdict: clean\n  note: 'p2'\n  side: noema\nhistory:\n")
    assert validate([inst], {inst}, {inst: _honest}, {inst: LC("PENDING", 0)}) == []; ok += 1          # honest fm pass1+pass2 ok
    # watchdog1048 result-freshness plants (r-1045)
    inst = "section-zero/jobs/plans/job_instances/X-U1-noema-PROD.md"
    sub = "section-zero/jobs/plans/hq/inbox_noema/X-U1-noema-PROD-submit.md"
    assert validate([inst, sub], {inst}, {inst: LC("SUBMITTED",0), sub: "instance: X-U1-noema-PROD\nresult: BLOCKED on input\n"}, {inst: LC("CLAIMED",0)}); ok += 1  # stale BLOCKED refused
    assert validate([inst, sub], {inst}, {inst: LCM("SUBMITTED", _cm + _sm), sub: "instance: X-U1-noema-PROD\nresult: assembled 4 pages\n"}, {inst: LC("CLAIMED",0)}) == []; ok += 1  # honest seal ok
    assert validate([inst, sub], {inst}, {inst: LC("BLOCKED",0), sub: "instance: X-U1-noema-PROD\nresult: SUBMITTED done\n"}, {inst: LC("CLAIMED",0)}); ok += 1  # result ahead refused
    # watchdog1108 rule 14 duplicate-mint plants (queueR263 U11S2-S5)
    def HIST(lc, entries): return "---\nlifecycle: " + lc + "\nattempts: 0\nhistory:\n" + "".join("- " + e + "\n" for e in entries) + "---\n"
    m1 = "2026-12-16T16:04:32+00:00 PLANNED->PENDING minted"
    m2 = "2026-12-16T16:09:00+00:00 PLANNED->PENDING minted"
    ready = "2026-12-16T16:04:41+00:00 PENDING->CLAIMABLE inputs ready"
    landed = HIST("CLAIMABLE", [m1, ready])
    assert validate([inst], {inst}, {inst: HIST("CLAIMABLE", [m2, ready])}, {inst: landed}); ok += 1  # duplicate mint refused
    assert validate([inst], {inst}, {inst: HIST("CLAIMABLE", [m1])}, {inst: landed}); ok += 1        # history shrink refused
    assert validate([inst], {inst}, {inst: landed}, {inst: landed}) == []; ok += 1                   # identical re-land ok
    assert validate([inst], {inst}, {inst: HIST("CLAIMED", [m1, ready, "2026-12-16T16:10:00+00:00 CLAIMABLE->CLAIMED lane"]).replace("attempts: 0\n", "attempts: 0\n" + _cm)}, {inst: landed}) == []; ok += 1  # append ok (honest claim marks)
    assert validate([inst], set(), {inst: HIST("CLAIMABLE", [m2, ready])}) == []; ok += 1             # first mint ok
    assert validate([inst], {inst}, {inst: HIST("HELD", [m1, ready, "2026-12-16T16:12:00+00:00 CLAIMABLE->HELD waiting x"])}, {inst: landed}) == []; ok += 1  # held append ok
    # queueR267 clobber-restore plants (R3 DONE + P6 SUBMITTED -> KILLED)
    def RHIST(lc, entries, extra=""): return "---\nlifecycle: " + lc + "\nattempts: 0\nclaimed_by: Forward-1112\n" + extra + "history:\n" + "".join("- " + e + "\n" for e in entries) + "---\n"
    base = [m1, ready, "2026-12-16T16:15:07+00:00 CLAIMABLE->CLAIMED by Forward-1112"]
    killed = RHIST("KILLED", base + ["2026-12-16T16:36:03+00:00 CLAIMED->KILLED passed kill_at"])
    _iid = inst.rsplit("/", 1)[-1][:-3]
    _ev = f"plans/job_instances/{_iid}/out.json"
    sealed = base + [f"2026-12-16T16:16:38+00:00 RUNNING->SUBMITTED output {_ev}"]
    assert validate([inst], {inst, "section-zero/jobs/" + _ev}, {inst: RHIST("SUBMITTED", sealed)}, {inst: killed}) == []; ok += 1  # restore SUBMITTED with evidence in tree ok
    assert validate([inst], {inst, "section-zero/jobs/" + _ev}, {inst: RHIST("DONE", sealed + ["2026-12-16T16:25:24+00:00 IN_REVIEW->DONE"], "reviewed_at: '2026-12-16T16:25:24+00:00'\n")}, {inst: killed}) == []; ok += 1  # restore DONE with evidence ok
    # watchdog0343 r-1584: fabricated seal history, no evidence in tree -> refused (was [])
    assert validate([inst], {inst}, {inst: RHIST("SUBMITTED", sealed)}, {inst: killed}); ok += 1  # fake seal no evidence refused
    assert validate([inst], {inst}, {inst: RHIST("DONE", sealed + ["2026-12-16T16:25:24+00:00 IN_REVIEW->DONE"], "reviewed_at: '2026-12-16T16:25:24+00:00'\n")}, {inst: killed}); ok += 1  # fake DONE no evidence refused
    _oth = "plans/job_instances/OTHER-noema-R1/out.json"
    assert validate([inst], {inst, "section-zero/jobs/" + _oth}, {inst: RHIST("SUBMITTED", base + [f"2026-12-16T16:16:38+00:00 RUNNING->SUBMITTED output {_oth}"])}, {inst: killed}); ok += 1  # other instance evidence refused
    assert validate([inst], {inst}, {inst: RHIST("DONE", sealed)}, {inst: killed}); ok += 1             # DONE without stamp history refused
    assert validate([inst], {inst}, {inst: RHIST("SUBMITTED", base + ["2026-12-16T16:40:00+00:00 RUNNING->SUBMITTED output x"])}, {inst: killed}); ok += 1  # seal after kill refused
    # watchdog1148 rule 15 PIPELINE splice plants (850b84ff: 3 headers landed)
    pipe = "section-zero/jobs/plans/plan/PIPELINE.md"
    hdr = "# PIPELINE \u2014 testing / graduated / next (generated T by core/jobs/pipeline.py; do not hand-edit)\n"
    assert validate([pipe], {pipe}, {pipe: hdr + "\nInstances 1: DONE 1.\n"}) == []; ok += 1  # single generation ok
    assert validate([pipe], {pipe}, {pipe: hdr + "\nInstances 355.\n" + hdr + "\n" + hdr}); ok += 1  # 3-header splice refused
    assert validate([pipe], {pipe}, {pipe: "Instances 1: DONE 1.\n"}); ok += 1              # headerless refused
    assert validate([pipe], {pipe}); ok += 1                                                  # no content unproven
    # objquest3 rule 16 work-claim plants
    dash = "section-zero/jobs/plans/plan/OBJECT_DASHBOARD.md"
    wlock = "section-zero/jobs/plans/hq/_workclaims/object-dashboard.lock"
    wc = lambda stream, at: json.dumps({"slug": "object-dashboard", "stream": stream, "at": at, "ttl_min": 30})
    t0 = dt.datetime(2026, 12, 16, 22, 40, tzinfo=dt.timezone.utc)
    assert validate([dash], {dash}, {dash: "x"}, now=t0); ok += 1                       # dashboard no claim refused
    assert validate([wlock], set(), {wlock: wc("objquest3", "2026-12-16T22:38:34+00:00")}, now=t0) == []; ok += 1  # claim alone ok
    assert validate([dash, wlock], {dash, wlock}, {dash: "x", wlock: wc("objquest3", "2026-12-16T22:38:34+00:00")}, {wlock: wc("objquest3", "2026-12-16T22:38:34+00:00")}, now=t0) == []; ok += 1  # own claim ok
    assert validate([dash, wlock], {dash, wlock}, {dash: "x", wlock: wc("other", "2026-12-16T22:40:00+00:00")}, {wlock: wc("objquest3", "2026-12-16T22:38:34+00:00")}, now=t0); ok += 1  # other stream unexpired refused
    assert validate([dash, wlock], {dash, wlock}, {dash: "x", wlock: wc("other", "2026-12-16T23:20:00+00:00")}, {wlock: wc("objquest3", "2026-12-16T22:38:34+00:00")}, now=t0 + dt.timedelta(minutes=42)) == []; ok += 1  # expired takeover ok
    assert validate([wlock], set(), {wlock: "{bad"}, now=t0); ok += 1                    # bad lock refused
    twin = "section-zero/jobs/plans/plan/OBJECT_DASHBOARD_noema.md"
    assert validate([twin], {twin}, {twin: "## Drop 20 rogue\n"}, now=t0); ok += 1          # objquest19 twin no claim refused
    assert validate([twin, wlock], {twin, wlock}, {twin: "pointer\n", wlock: wc("objquest19", "2026-12-16T22:38:34+00:00")}, {wlock: wc("objquest19", "2026-12-16T22:38:34+00:00")}, now=t0) == []; ok += 1  # twin with claim ok
    pf = "section-zero/jobs/plans/core/jobs/pipeline.py"
    pl = "section-zero/jobs/plans/hq/_workclaims/pipeline.lock"
    pc = json.dumps({"slug": "pipeline", "stream": "objquest89", "at": "2026-12-16T22:38:34+00:00", "ttl_min": 30})
    assert validate([pf], {pf}, {pf: "x"}, now=t0); ok += 1                       # objquest89 pipeline no claim refused
    assert validate([pf, pl], {pf, pl}, {pf: "x", pl: pc}, {pl: pc}, now=t0) == []; ok += 1  # pipeline canonical claim ok
    rogue = "section-zero/jobs/plans/hq/_workclaims/pipeline-funnel-pending.lock"
    rc = json.dumps({"slug": "pipeline-funnel-pending", "stream": "objquest88", "at": "2026-12-16T22:38:34+00:00", "ttl_min": 30})
    assert validate([pf, rogue], {pf, rogue}, {pf: "x", rogue: rc}, now=t0); ok += 1  # invented slug does not claim pipeline
        # objquest4 rule 17 note action-binding plants
    nn = "section-zero/jobs/plans/hq/inbox_noema/n-3000-x.md"
    nl = "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-3000.lock"
    gatefile = "section-zero/jobs/plans/core/jobs/batch_gate.py"
    ok_note = "found: x\ndid: rule 17 in plans/core/jobs/batch_gate.py\n"
    gl = "section-zero/jobs/plans/hq/_workclaims/batch-gate.lock"
    assert validate([nn, nl, gatefile, gl], set(), {nn: ok_note, gl: json.dumps({"slug": "batch-gate", "stream": "objquest5", "at": "2026-12-16T23:13:26+00:00", "ttl_min": 30})}) == []; ok += 1  # bound did ok (gatefile now singleton, claim carried)
    assert validate([nn, nl], set(), {nn: "found: x\ndid: none — nothing\n"}); ok += 1  # did none refused
    assert validate([nn, nl], set(), {nn: "did: abc1234 landed\n"}); ok += 1      # missing found refused
    assert validate([nn, nl], set(), {nn: "found: x\nfound: y\ndid: abc1234\n"}); ok += 1  # dup found refused
    assert validate([nn, nl], set(), {nn: "found: x\ndid: fixed plans/core/jobs/nope.py\n"}); ok += 1  # fake path refused
    assert validate([nn, nl], {nn}, {nn: "no lines\n"}) == []; ok += 1            # existing note exempt
    # objquest5 rule16-extension + rule18 expiry plants
    bg = "section-zero/jobs/plans/core/jobs/batch_gate.py"
    bgl = "section-zero/jobs/plans/hq/_workclaims/batch-gate.lock"
    assert validate([bg], {bg}, {bg: "x"}, now=t0); ok += 1                       # checker singleton no claim refused
    assert validate([bg, bgl], {bg, bgl}, {bg: "x", bgl: json.dumps({"slug": "batch-gate", "stream": "objquest5", "at": "2026-12-16T23:13:26+00:00", "ttl_min": 30})}, now=t0) == []; ok += 1  # checker singleton with claim ok
    deg = "section-zero/jobs/plans/core/jobs/lane_wake.py"
    degl = "section-zero/jobs/plans/hq/_workclaims/lane-wake.lock"
    dl = json.dumps({"slug": "lane-wake", "stream": "objquest5", "at": "2026-12-16T23:13:26+00:00", "ttl_min": 30})
    base = {deg: "# temporary degradation\n", degl: dl}
    assert validate([deg, degl], {deg, degl}, base, now=t0); ok += 1              # degradation no expiry refused
    assert validate([deg, degl], {deg, degl}, {deg: "# temporary degradation\n# expiry: 2026-12-16T00:00:00+00:00\n", degl: dl}, now=t0); ok += 1  # past expiry refused
    assert validate([deg, degl], {deg, degl}, {deg: "# temporary degradation\n# expiry: 2027-01-01T00:00:00+00:00\n", degl: dl}, now=t0) == []; ok += 1  # future expiry ok
    assert validate([deg, degl], {deg, degl, "section-zero/jobs/plans/context/unit-06.pdf"}, {deg: "# temporary degradation\n# expiry: when plans/context/unit-06.pdf lands\n", degl: dl}, now=t0); ok += 1  # event landed refused
    assert validate([deg, degl], {deg, degl}, {deg: "# temporary degradation\n# expiry: when plans/context/unit-99.pdf lands\n", degl: dl}, now=t0) == []; ok += 1  # event pending ok
    assert validate([deg, degl], {deg, degl}, {deg: "# temporary degradation\n# expiry: someday\n", degl: dl}, now=t0); ok += 1  # unparseable refused
    assert validate(["section-zero/jobs/plans/context/jobcommit.py"], set(), {"section-zero/jobs/plans/context/jobcommit.py": "# temporary degradation\n"}, now=t0) == []; ok += 1  # jobcommit plant carrier exempt (objquest24)
    assert validate(["section-zero/jobs/plans/core/jobs/batch_gate.py","section-zero/jobs/plans/hq/_workclaims/batch-gate.lock"], set(), {"section-zero/jobs/plans/core/jobs/batch_gate.py": "# temporary degradation\n", "section-zero/jobs/plans/hq/_workclaims/batch-gate.lock": dl.replace("lane-wake","batch-gate")}, now=t0) == []; ok += 1  # batch_gate carrier exempt
        # queueR312 rule 19 append-only registry plants (n-2281 clobber)
    reg = "section-zero/jobs/plans/context/assets/registry-test-noema.json"
    E = lambda i, b: {"id": i, "status": "registered", "measured": {"bytes": b}}
    R = lambda es: json.dumps({"entries": es})
    old_reg = R([E("ADOPT-U1", 1), E("ADOPT-U2", 2)])
    assert validate([reg], {reg}, {reg: R([E("ADOPT-U1", 1), E("ADOPT-U2", 2), E("ADOPT-U3", 3)])}, {reg: old_reg}) == []; ok += 1  # append ok
    assert validate([reg], {reg}, {reg: R([E("ADOPT-U2", 2)])}, {reg: old_reg}); ok += 1        # n-2281 deletion refused
    assert validate([reg], {reg}, {reg: R([E("ADOPT-U1", 9), E("ADOPT-U2", 2)])}, {reg: old_reg}); ok += 1  # mutation refused
    assert validate([reg], {reg}, {reg: R([E("ADOPT-U1", 1), E("ADOPT-U1", 1)])}, {reg: old_reg}); ok += 1  # dup id refused
    assert validate([reg], {reg}, {reg: "{bad"}, {reg: old_reg}); ok += 1                       # unparseable refused
    assert validate([reg], {reg}, {reg: old_reg}); ok += 1                                      # overwrite unproven refused
    assert validate([reg], set(), {reg: R([E("ADOPT-U1", 1)])}) == []; ok += 1                   # first registry ok
    # queueR323 rule 20 checker-without-consumer plants
    chk = "section-zero/jobs/plans/core/jobs/newthing_check.py"
    pipe = "section-zero/jobs/plans/core/jobs/pipeline.py"
    typ = "section-zero/jobs/plans/job_types/pdf/PDF-NEWTHING.md"
    note20 = "section-zero/jobs/plans/hq/inbox_noema/n-9999-x.md"
    assert validate([chk], {"section-zero/other.md"}, {chk: "x"}); ok += 1        # orphan checker refused
    assert validate([chk], set(), {chk: "x"}) == []; ok += 1                      # empty-tree preflight shape, push-time binds
    _plock = "section-zero/jobs/plans/hq/_workclaims/pipeline.lock"
    _plc = json.dumps({"slug": "pipeline", "stream": "watchdog0343", "at": "2026-12-17T08:50:00+00:00", "ttl_min": 30})
    assert validate([chk, pipe, _plock], set(), {chk: "x", pipe: "import newthing_check\n", _plock: _plc}) == []; ok += 1  # py consumer ok (pipeline singleton lock, objquest89)
    assert validate([chk, typ], set(), {chk: "x", typ: "check: python3 plans/core/jobs/newthing_check.py\n"}) == []; ok += 1  # type check consumer ok
    assert validate([chk, note20], {"section-zero/other.md"}, {chk: "x", note20: "found: newthing_check.py\ndid: plans/core/jobs/newthing_check.py\n"}); ok += 1  # note prose is not a consumer
    assert validate([chk], {chk}, {chk: "x"}) == []; ok += 1                      # existing checker edit exempt
    assert validate([chk], None, {chk: "x"}); ok += 1                             # no tree unproven refused
    # objquest28 rule 21 input-landed plants
    _ref = "section-zero/jobs/plans/context/units/u7/REF.md"
    _refb = _pin_blob("REF body\n")
    def _inst(lc, sha):
        return f"---\ninstance_id: X-R8\nlifecycle: {lc}\nkind: atomic\nchildren: []\nsource:\n- path: plans/context/units/u7/REF.md\n  sha: {sha}\n---\nbody\n"
    _ip = "section-zero/jobs/plans/job_instances/X-R8.md"
    assert validate([_ip], {"section-zero/other.md"}, {_ip: _inst("CLAIMABLE", _refb)}, existing_shas={}); ok += 1  # unlanded pin refused (R8 shape)
    assert validate([_ip], {_ref}, {_ip: _inst("CLAIMABLE", _refb)}, existing_shas={_ref: _refb}) == []; ok += 1  # landed pin ok
    assert validate([_ip, _ref], set(), {_ip: _inst("CLAIMABLE", _refb), _ref: "REF body\n"}, existing_shas={}) == []; ok += 1  # pin rides same manifest ok
    assert validate([_ip, _ref], set(), {_ip: _inst("CLAIMABLE", _refb), _ref: "other\n"}, existing_shas={}); ok += 1  # riding blob differs refused
    assert validate([_ip], {_ref}, {_ip: _inst("CLAIMABLE", _refb)}); ok += 1  # tree paths without shas unproven refused
    assert validate([_ip], None, {_ip: _inst("CLAIMABLE", _refb)}); ok += 1  # no tree unproven refused
    assert validate([_ip], set(), {_ip: _inst("SUBMITTED", "5cc9e14b35ba")}, existing_shas={}) == []; ok += 1  # only CLAIMABLE gated
    assert validate([_ip], set(), {_ip: _inst("CLAIMABLE", _refb)}) == []; ok += 1  # queueR373: pre-flight shape (empty tree, no shas) skips, push-time binds
    assert validate([_ip], set(), {_ip: _inst("CLAIMABLE", _refb)}, existing_shas={}); ok += 1  # queueR373: empty tree WITH shas still refuses unlanded pin
    # n-2359 rule 22 resp routed-binding plants (Forward 2235 / Execute 2219 real lines)
    def RB(resp_text, tree=None, asks=True):
        c = {lr: resp_text, lt: good_tldr, llog: good_log}
        if asks: c[asks_p] = asks_c
        return validate([lr, llog], set() if tree is None else tree, c)
    assert RB(good_resp.replace("routed Ravi-main A-102", "routed leads")); ok += 1            # Forward 2235 a2 refused
    assert RB(good_resp + "findings routed: mint ahead to leads\n"); ok += 1                    # Forward 2235 findings refused
    assert RB(good_resp.replace("routed Ravi-main A-102", "routed Noema main")); ok += 1        # Execute 2219 a2 refused
    assert RB(good_resp + "findings routed: builder starvation to main\n"); ok += 1             # Execute 2219 findings refused
    assert RB(good_resp + "findings routed: F1 A-102\n") == []; ok += 1                         # routed Ravi-main A-102 passes
    assert RB(good_resp.replace("A-102", "A-999")); ok += 1                                     # invented ask refused (asks fixture)
    assert RB(good_resp, asks=False); ok += 1                                                    # A-token, asks nowhere: fail closed
    assert RB(good_resp.replace("routed Ravi-main A-102", "routed leads r-1386"),
              tree={"section-zero/jobs/plans/hq/inbox_ravi/r-1386-x.md"}) == []; ok += 1         # r-note in tree passes
    assert RB(good_resp.replace("routed Ravi-main A-102", "routed leads r-1386")); ok += 1       # r-note absent refused
    # watchdog0353 rule23/24 plants
    _ri="section-zero/jobs/plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1.md"
    _rc=lambda role,by: "---\nrole: %s\nlifecycle: CLAIMED\nattempts: 0\nclaimed_by: %s\n---\n"%(role,by)
    assert role_claim_errs([_ri],{_ri},{_ri:_rc("builder","Reviews-0208")},{_ri:_rc("builder","")}); ok+=1
    assert role_claim_errs([_ri],{_ri},{_ri:_rc("builder","Execute-0353")},{_ri:_rc("builder","")})==[]; ok+=1
    assert role_claim_errs([_ri],{_ri},{_ri:_rc("reviewer","Reviews-0353")},{_ri:_rc("reviewer","")})==[]; ok+=1
    _er="section-zero/jobs/plans/hq/lane_wakeup/TestB/20261217-0323-resp.md"
    _eb="re: 20261217-0323\npicked: OPS-LANE-WAKEUP-ravi-R1 (OPS-LANE-WAKEUP@v14) review\ndecision: accept\n"
    assert experience_errs([_er],set(),{_er:_eb}); ok+=1
    assert experience_errs([_er],set(),{_er:_eb+"experience: none | type: OPS-LANE-WAKEUP\n"})==[]; ok+=1
    _ep=_er.replace("20261217-0323","20261217-0130")
    assert experience_errs([_ep],set(),{_ep:_eb.replace("20261217-0323","20261217-0130")})==[]; ok+=1  # pre-cutover filename+re exempt
    assert experience_errs([_er],set(),{_er:_eb.replace("20261217-0323","20261217-0130")}); ok+=1  # objquest97 evasion: post-cutover filename, pre-cutover re: flagged
    assert experience_errs([_er],set(),{_er:_eb.replace(" (OPS-LANE-WAKEUP@v14)","")}); ok+=1  # objquest104: picked without (TYPE@vN) flagged, not exempt
    assert experience_errs([_er],set(),{_er:_eb.replace("OPS-LANE-WAKEUP-ravi-R1 (OPS-LANE-WAKEUP@v14) review","none")})==[]; ok+=1  # picked none: no job, exempt
    assert experience_errs([_ep],set(),{_ep:_eb.replace("20261217-0323","20261217-0130").replace(" (OPS-LANE-WAKEUP@v14)","")})==[]; ok+=1  # pre-cutover unbound picked exempt
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision: Accept")}); ok+=1  # objquest112: capitalised accept binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision: accept ")}); ok+=1  # objquest112: trailing space binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision: reject\ndecision: accept")}); ok+=1  # objquest112: second accept line binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision: reject")})==[]; ok+=1  # reject alone exempt
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision:accept")}); ok+=1  # objquest118: no-space accept binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision:\taccept")}); ok+=1  # objquest118: tab accept binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision:"," decision:")}); ok+=1  # objquest118: leading-space accept binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision:","Decision:")}); ok+=1  # objquest118: capitalised key binds
    assert experience_errs([_er],set(),{_er:_eb.replace("decision: accept","decision:accept")+"experience: none | type: OPS-LANE-WAKEUP\n"})==[]; ok+=1  # objquest118: no-space accept with experience clean

    # tldr0753 rule 26 stamp gate plants (Context 0747 shape)
    _sr="section-zero/jobs/plans/hq/lane_wakeup/Context/20261218-0804-resp.md"
    _st=_sr[:-len("-resp.md")]+".md"; _sl=_sr[:-len("-resp.md")]+"-resp.session.log"
    _si="section-zero/jobs/plans/job_instances/PDF-RAISE10-U7-noema-R23.md"
    _sresp=("re: 20261218-0804\npicked: PDF-RAISE10-U7-noema-R23 (PDF-RAISE10@v10) review\n"
            "tldr_commit: queued TLDR-0804\nagent_session: s9\n"
            "session_log: plans/hq/lane_wakeup/Context/20261218-0804.session.log\n"
            "decision: accept\nflow: none\nexperience: none | type: PDF-RAISE10\n"
            "a1: routed A-171\na2: done TLDR-0804\nfindings routed: A-171\n")
    _stldr=("picked: PDF-RAISE10-U7-noema-R23 (PDF-RAISE10@v10) review\ncommit: queued TLDR-0804\n"
            "actions:\n1. Stamp cross-review: python3 plans/core/jobs/jobs.py review PDF-RAISE10-U7-noema-R23 --by ravi-context-agent --verdict yes\n2. route\n")
    _sub="---\nlifecycle: SUBMITTED\nrun_kind: test\n---\n"
    _done="---\nlifecycle: DONE\nrun_kind: test\nreview:\n  by: ravi-context-agent\n  verdict: yes\n---\n"
    _asks2=json.dumps({"ev":"add","id":"A-171","job":"x"})+"\n"
    _base={_sr:_sresp,_st:_stldr,_sl:"session_id: s9\n",asks_p:_asks2}
    assert any("stamp gate" in e for e in stamp_errs([_sr],set(),dict(_base,**{_si:_sub}))); ok+=1  # accept+routed stamp+SUBMITTED refused
    assert any("no instance state" in e for e in stamp_errs([_sr],set(),_base)); ok+=1  # unproven stamp refused
    assert stamp_errs([_sr],set(),dict(_base,**{_si:_done}))!=[]; ok+=1  # routed stamp action still refused even when DONE
    assert stamp_errs([_sr],set(),dict(_base,**{_sr:_sresp.replace("a1: routed A-171","a1: done TLDR-0804"),_si:_done}))==[]; ok+=1  # stamped DONE + done a-line passes
    assert stamp_errs([_sr],set(),dict(_base,**{_sr:_sresp.replace("decision: accept","decision: blocked \u2014 stamp routed to lead").replace("flow: none","flow: escalated lead")}))==[]; ok+=1  # blocked+escalated routed reason exempt
    _br=_sresp.replace(" review\n","\n").replace("a1: routed A-171","a1: done TLDR-0804")
    _bt=_stldr.replace(" review\n","\n")
    _inrev="---\nlifecycle: IN_REVIEW\nrun_kind: test\nside_review:\n  by: Context-agent\n  verdict: yes\n---\n"
    _ravi_i="section-zero/jobs/plans/job_instances/PDF-RAISE10-U7-ravi-R23.md"
    _br2=_br.replace("noema-R23","ravi-R23"); _bt2=_bt.replace("noema-R23","ravi-R23")
    assert stamp_errs([_sr],set(),{_sr:_br2,_st:_bt2,_ravi_i:_inrev})==[]; ok+=1  # test build accept + side_review IN_REVIEW passes
    assert any("stamp gate" in e for e in stamp_errs([_sr],set(),{_sr:_br2,_st:_bt2,_ravi_i:_sub})); ok+=1  # test build accept unstamped refused
    # pipeline-next0600 rule 27 C110 dead-end plants (r-2199 A-806)
    _dp = "section-zero/jobs/plans/job_instances/X-R27.md"
    def _dinst(lc, hist):
        return "---\nlifecycle: %s\nattempts: 0\nhistory:\n%s---\n" % (lc, hist)
    _dh = "- 2026-12-18T00:00:00+00:00 CLAIMABLE->CLAIMED by a\n"
    for _dead in ("KILLED", "INVALIDATED", "CANCELLED", "FAILED"):
        assert validate([_dp], {_dp}, {_dp: _dinst(_dead, _dh)}, {_dp: _dinst("CLAIMED", _dh)}); ok += 1  # bare dead-end refused
        assert validate([_dp], {_dp}, {_dp: _dinst(_dead, _dh + "- 2026-12-18T01:00:00+00:00 CLAIMED->%s expired claim no seal partials never merged\n" % _dead)}, {_dp: _dinst("CLAIMED", _dh)}) == [] or _dead == "FAILED"; ok += 1  # reasoned passes (FAILED unreachable edge still refused)
    assert validate([_dp], {_dp}, {_dp: _dinst("KILLED", _dh + "- 2026-12-18T01:00:00+00:00 CLAIMED->KILLED by a\n")}, {_dp: _dinst("CLAIMED", _dh)}); ok += 1  # actor-only line is not a reason
    _dh2 = _dh + "- 2026-12-18T01:00:00+00:00 CLAIMED->KILLED expired claim no seal\n- 2026-12-18T02:00:00+00:00 KILLED->CLAIMABLE inputs ready reactivate attempts 0->1\n- 2026-12-18T03:00:00+00:00 CLAIMABLE->CLAIMED by b\n"
    assert validate([_dp], {_dp}, {_dp: _dinst("KILLED", _dh2)}, {_dp: _dinst("CLAIMED", _dh2)}); ok += 1  # earlier kill cycle line does not count
    assert validate([_dp], {_dp}, {_dp: _dinst("KILLED", _dh)}, {_dp: _dinst("KILLED", _dh)}); ok += 1  # same-lifecycle dead-end, no reason anywhere
    assert validate([_dp], {_dp}, {_dp: _dinst("KILLED", _dh + "- 2026-12-18T01:00:00+00:00 CLAIMED->KILLED expired claim no seal\n")}, {_dp: _dinst("KILLED", _dh)}) == []; ok += 1  # A-805 reason-line repair passes
    assert validate([_dp], set(), {_dp: _dinst("INVALIDATED", "- 2026-12-18T00:00:00+00:00 PLANNED->PENDING minted\n")}); ok += 1  # minted straight dead-end, no reason
    assert validate([_dp], set(), {_dp: _dinst("INVALIDATED", "- 2026-12-18T00:00:00+00:00 PLANNED->INVALIDATED batch flaw clone aspect duplicate\n")}) == []; ok += 1  # minted dead-end reasoned passes
    assert validate([_dp], {_dp}, {_dp: _dinst("KILLED", _dh) + "- 2026-12-18T01:00:00+00:00 CLAIMED->KILLED expired claim no seal\n"}, {_dp: _dinst("CLAIMED", _dh)}); ok += 1  # body-appended reason does not count
    # pipeline-next0710 rule 28 mint-straight-open plants
    _mp = "section-zero/jobs/plans/job_instances/PDF-LEGIBILITY-U99-noema-R1.md"
    def _minst(lc, kind, crit):
        return ("---\nlifecycle: %s\nrun_kind: %s\nminted_by: ravi\nside: noema\nattempts: 0\n"
                "critique:\n%s---\n" % (lc, kind, crit))
    _p1 = ("- pass: 1\n  by: ravi-mint\n  at: '2026-12-18T14:00:00+00:00'\n"
           "  verdict: clean\n  note: pass1 only\n  side: ravi\n")
    _p2 = _p1 + ("- pass: 2\n  by: noema-pass\n  at: '2026-12-18T14:05:00+00:00'\n"
                  "  verdict: clean\n  note: pass2 non-minting\n  side: noema\n")
    for _lc28 in ("CLAIMABLE", "CLAIMED", "SUBMITTED", "DONE"):
        assert any("rule 28" in e for e in validate([_mp], set(), {_mp: _minst(_lc28, "test", _p1)})); ok += 1  # mint straight open pass1-only refused
    assert validate([_mp], set(), {_mp: _minst("CLAIMABLE", "test", _p2)}) == []; ok += 1  # both passes in mint passes
    assert validate([_mp], set(), {_mp: _minst("PENDING", "test", _p1)}) == []; ok += 1    # PENDING mint exempt (pass 2 owed)
    assert validate([_mp], set(), {_mp: _minst("CLAIMABLE", "production", "")}) == []; ok += 1  # production exempt
    assert validate([_mp], {_mp}, {_mp: _minst("CLAIMABLE", "test", _p1)}, {_mp: _minst("CLAIMABLE", "test", _p1)}) == []; ok += 1  # landed instance not re-gated
    # pipeline-next1005 rule 29 estimated_minutes plants (r-2259 mirror)
    _ep = "section-zero/jobs/plans/job_instances/X-R29.md"
    def _einst(v):
        return "---\nlifecycle: PENDING\nrun_kind: test\nattempts: 0\n" + ("" if v is None else f"estimated_minutes: {v}\n") + "---\n"
    for _bad in ("soon", "1.5", "true", "0", "-5", "'8'"):
        assert any("rule 29" in e for e in validate([_ep], set(), {_ep: _einst(_bad)})); ok += 1  # garbage estimate refused
    assert validate([_ep], set(), {_ep: _einst("8")}) == []; ok += 1  # positive integer passes
    assert validate([_ep], set(), {_ep: _einst(None)}) == []; ok += 1  # absent adopted passes
    assert validate([_ep], set(), {_ep: _einst("''")}) == []; ok += 1  # empty passes (picker default)
    # pipeline-next1100 rule 30 deadline plants (n-2957 census-first mirror)
    _xp = "section-zero/jobs/plans/job_instances/X-R30.md"
    def _xinst(v):
        return "---\nlifecycle: PENDING\nrun_kind: test\nattempts: 0\n" + ("" if v is None else f"deadline: {v}\n") + "---\n"
    for _bad in ("soon", "123", "1.5", "true", "2026-13-99", "12/18/2026"):
        assert any("rule 30" in e for e in validate([_xp], set(), {_xp: _xinst(_bad)})); ok += 1  # garbage deadline refused
    assert validate([_xp], set(), {_xp: _xinst("'2026-12-16'")}) == []; ok += 1  # quoted ISO date passes (landed shape)
    assert validate([_xp], set(), {_xp: _xinst("2026-12-20T00:00:00+00:00")}) == []; ok += 1  # ISO datetime passes
    assert validate([_xp], set(), {_xp: _xinst(None)}) == []; ok += 1  # absent adopted passes
    assert validate([_xp], set(), {_xp: _xinst("''")}) == []; ok += 1  # empty passes (picker default)
    # wake0213 rule 32 kind/children/parent plants (n-3071 follow-up)
    _kp = "section-zero/jobs/plans/job_instances/X-KIND32.md"
    def _kinst(extra):
        return "---\nlifecycle: PENDING\nrun_kind: production\nattempts: 0\n" + extra + "---\n"
    for _bad in ("kind: banana\nchildren: []\n", "kind: 123\n",
                 "kind: atomic\nchildren: [A-1, B-2]\n",
                 "kind: composite\nchildren: KID1\n",
                 "kind: composite\nchildren: [123]\n",
                 "kind: composite\nchildren: ['']\n",
                 "kind: atomic\nchildren: []\nparent_instance: X-KIND32\n",
                 "kind: atomic\nchildren: []\nparent_instance: ../etc\n"):
        assert any("rule 32" in e for e in validate([_kp], set(), {_kp: _kinst(_bad)})); ok += 1  # garbage kind mark refused
    _pp32 = "section-zero/jobs/plans/job_instances/PARENT-32.md"
    _child32 = _kinst("kind: atomic\nchildren: []\nparent_instance: PARENT-32\n")
    assert any("rule 32" in e for e in validate([_kp], {_pp32}, {_kp: _child32},
               {_pp32: _kinst("kind: atomic\nchildren: []\n")})); ok += 1  # atomic parent refused
    assert validate([_kp], {_pp32}, {_kp: _child32},
               {_pp32: _kinst("kind: composite\nchildren: [X-KIND32]\n")}) == []; ok += 1  # composite parent passes
    assert validate([_kp], set(), {_kp: _child32}) == []; ok += 1  # parent unavailable mint-ahead passes
    for _good in ("kind: atomic\nchildren: []\n", "kind: composite\nchildren: [A-1]\n",
                  "kind: composite\nchildren: []\n"):
        assert validate([_kp], set(), {_kp: _kinst(_good)}) == []; ok += 1  # complete kind passes
    # C102/A-1159: absent kind/children refused on identified non-adopted
    for _abs in ("instance_id: X-KIND32\n", "instance_id: X-KIND32\nkind: atomic\n",
                 "instance_id: X-KIND32\nchildren: []\n"):
        assert any("rule 32" in e and "absent" in e for e in validate([_kp], set(), {_kp: _kinst(_abs)})); ok += 1  # absent refused
    _adopt32 = ("---\ninstance_id: PDF-FINAL100-U01-ravi-ADOPT\nlifecycle: DONE\n"
                "run_kind: adopted\nattempts: 0\n---\n")
    assert validate([_kp], set(), {_kp: _adopt32}) == []; ok += 1  # listed adopted exemption passes
    assert any("absent" in e for e in validate([_kp], set(),
               {_kp: _adopt32.replace("run_kind: adopted", "run_kind: test")})); ok += 1  # listed id as test refused

    # wake0243 rule 33 filter_tags/skills_to_load plants (r-2427)
    _tp = "section-zero/jobs/plans/job_instances/X-TAGS33.md"
    def _tinst(extra):
        return "---\nlifecycle: PENDING\nrun_kind: production\nattempts: 0\nkind: atomic\nchildren: []\n" + extra + "---\n"
    for _bad in ("filter_tags: pdf\n", "filter_tags: [123]\n",
                 "filter_tags: ['']\n", "filter_tags: 123\n",
                 "skills_to_load: pdf\n", "skills_to_load: [123]\n",
                 "skills_to_load: ['']\n", "skills_to_load: 123\n"):
        assert any("rule 33" in e for e in validate([_tp], set(), {_tp: _tinst(_bad)})); ok += 1  # garbage list mark refused
    for _good in ("filter_tags: [pdf, review]\nskills_to_load: []\n",
                  "filter_tags: []\nskills_to_load: [shopping]\n", ""):
        assert validate([_tp], set(), {_tp: _tinst(_good)}) == []; ok += 1  # clean/absent list mark passes
    # sprint0619 rule 34 side-review stamp plants (a)-(e), n-3107/r-2459
    _sp = "section-zero/jobs/plans/job_instances/X-SR34-ravi-R1.md"
    _stamp = ("side_review:\n  by: Context-agent\n  verdict: yes\n"
              "  evidence: checks 2/2 sampled exact\n  at: '2026-12-19T06:00:00-05:00'\n")
    def _sinst(lc, extra="", hist="- 2026-12-19T05:00:00-05:00 RUNNING->SUBMITTED output x\n",
               kind="test"):
        return ("---\nlifecycle: " + lc + "\nrun_kind: " + kind +
                "\nattempts: 1\nclaimed_by: Ravi-agent\n" + extra +
                "history:\n" + hist + "---\n")
    _sub = _sinst("SUBMITTED")
    def _sval(new, old=_sub):
        return validate([_sp], {_sp}, {_sp: new}, {_sp: old})
    # (a) SUBMITTED->IN_REVIEW without field refuses
    assert any("rule 34" in e for e in _sval(_sinst("IN_REVIEW"))); ok += 1
    # (b) history side-review line without field refuses (still SUBMITTED)
    assert any("rule 34" in e for e in _sval(_sinst(
        "SUBMITTED", hist="- 2026-12-19T05:00:00-05:00 RUNNING->SUBMITTED output x\n"
        "- 2026-12-19T06:00:00-05:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent\n"))); ok += 1
    # (c) field with by == claimed_by refuses
    assert any("rule 34" in e for e in _sval(_sinst(
        "IN_REVIEW", _stamp.replace("Context-agent", "Ravi-agent")))); ok += 1
    # (d) stamped IN_REVIEW passes
    assert _sval(_sinst("IN_REVIEW", _stamp,
        hist="- 2026-12-19T05:00:00-05:00 RUNNING->SUBMITTED output x\n"
             "- 2026-12-19T06:00:00-05:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent\n")) == []; ok += 1
    # (e) unrelated edit on already-stamped IN_REVIEW passes
    _stamped = _sinst("IN_REVIEW", _stamp)
    assert _sval(_stamped.replace("attempts: 1", "attempts: 1\npriority: 3"),
                 old=_stamped) == []; ok += 1
    # A-1591 plants: maker-lane stamp unlabeled refuses at landing,
    # independent:false labelled passes; placeholder/unverified hex refuses
    _mk = _sinst("IN_REVIEW", _stamp.replace("Context-agent", "Production-agent")).replace(
        "claimed_by: Ravi-agent", "claimed_by: Production-2331\nmaker_run: Production-2331\npdf_sha256: c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55")
    _mk_old = _sinst("SUBMITTED").replace(
        "claimed_by: Ravi-agent", "claimed_by: Production-2331\nmaker_run: Production-2331\npdf_sha256: c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55")
    assert any("A-1591" in e and "maker lane" in e for e in _sval(_mk, old=_mk_old)); ok += 1
    assert _sval(_mk.replace("  at:", "  independent: false\n  maker_lane: production\n  at:"), old=_mk_old) == []; ok += 1  # labelled non-independent passes (evidence cites no hex)
    _mk_ev = _mk.replace("  at:", "  independent: false\n  at:").replace(
        "checks 2/2 sampled exact", "sampled 5 (1) a (2) b (3) c (4) d (5) e wrong 0/5 cite abcdef12")
    assert any("placeholder hex" in e for e in _sval(_mk_ev, old=_mk_old)); ok += 1
    assert any("matches no pin" in e for e in _sval(_mk_ev.replace("abcdef12", "1234abcd"), old=_mk_old)); ok += 1
    assert _sval(_mk_ev.replace("abcdef12", "c7d725b7"), old=_mk_old) == []; ok += 1  # pin-prefix cite passes
    assert _sval(_mk_ev.replace("attempts: 1", "attempts: 1\npriority: 3"), old=_mk_ev) == []; ok += 1  # legacy unlabeled/placeholder stamp, unrelated edit: no trap
    # scope guards: test entering DONE unstamped refuses; production DONE
    # unstamped passes (review is its stamp); legacy DONE test edit passes
    assert any("rule 34" in e for e in _sval(_sinst("DONE"))); ok += 1
    assert _sval(_sinst("DONE", kind="production")) == []; ok += 1
    _legacy = _sinst("DONE")
    assert _sval(_legacy.replace("attempts: 1", "attempts: 1\npriority: 3"),
                 old=_legacy) == []; ok += 1
    # incomplete stamp (evidence missing) refuses
    assert any("rule 34" in e for e in _sval(_sinst(
        "IN_REVIEW", _stamp.replace("  evidence: checks 2/2 sampled exact\n", "")))); ok += 1
    # n-3164 sample-5 conjunction mirror plants: thin evidence refuses on a
    # sample-5 type, enumerated + hex + wrong-count passes
    _s5m = "review_method: sample 5 claims, resolve each cite\n"
    for _thin in ("cites resolved", "0/5", "sha checked",
                  "sample-5 claims checked, wrong-count 0/5, cites resolved"):
        assert any("conjunction" in e for e in _sval(_sinst(
            "IN_REVIEW", _s5m + _stamp.replace(
                "checks 2/2 sampled exact", _thin)))); ok += 1
    assert _sval(_sinst("IN_REVIEW", _s5m + _stamp.replace(
        "checks 2/2 sampled exact",
        "sampled 5 - (1) Purpose, (2) panels, (3) balloon, (4) carry_in, "  # no ": " in unquoted YAML evidence (plant bug: field parsed absent)
        "(5) axes; cites 63f7522f 3a7e1415, wrong-count 0/5"))) == []; ok += 1
    # n-3165/n-3168 cross-door plants: thin cross review refuses, good
    # cross passes, unchanged legacy cross passes (rv_changed gate)
    _good_side = _s5m + _stamp.replace(
        "checks 2/2 sampled exact",
        "sampled 5 - (1) Purpose, (2) panels, (3) balloon, (4) carry_in, "
        "(5) axes; cites 63f7522f, wrong-count 0/5")
    _inrev = _sinst("IN_REVIEW", _good_side)
    def _cross(ev):
        return _sinst("DONE", _good_side + "review:\n  by: Cross-1\n"
                      "  verdict: yes\n  evidence: '" + ev + "'\n")
    assert any("cross-review sample-5" in e for e in _sval(
        _cross("cites resolved 0/5 sha checked"), old=_inrev)); ok += 1
    _good_cross = _cross("sampled (1) a (2) b (3) c (4) d (5) e "
                         "cites 63f7522f wrong-count 0/5")
    assert _sval(_good_cross, old=_inrev) == []; ok += 1
    assert _sval(_good_cross, old=_good_cross) == []; ok += 1

    # sprint1222 rule 37 cross-door plants (n-3168 unit 2): thin cross
    # refuses naming hex+enumerated, good cross passes, legacy unchanged
    # passes, verdict-no exempt, validate wires it.
    _good_ev = ("sampled 5 - (1) Purpose, (2) panels, (3) balloon, "
                "(4) carry_in, (5) axes; cites 63f7522f, wrong-count 0/5")
    def _cinst(ev, verdict="yes"):
        return _sinst("DONE", _s5m + _stamp.replace(
            "checks 2/2 sampled exact", _good_ev)
            + "review:\n  by: noema-Forward-agent\n  verdict: " + verdict
            + "\n  evidence: " + ev
            + "\n  at: '2026-12-19T07:00:00-05:00'\n")
    _thin_cross = _cinst("cites resolved 0/5 sha checked")
    _cerrs = _sval(_thin_cross)
    assert any("cross-review sample-5 evidence missing" in e
               and "cite/blob hex" in e and "enumerated" in e
               for e in _cerrs); ok += 1  # thin cross refuses, legs named
    assert _sval(_cinst(_good_ev)) == []; ok += 1  # good cross passes
    assert _sval(_thin_cross, old=_thin_cross) == []; ok += 1  # legacy unchanged passes
    assert _sval(_cinst("cites resolved 0/5 sha checked", verdict="no")) == []; ok += 1  # verdict no exempt
    assert any("rule 37" in e for e in cross_review_errs(
        [_sp], {_sp}, {_sp: _thin_cross}, {_sp: _sub})); ok += 1  # direct fn refuses

    # Rule 35 ledger-quote plants (n-3141): quote 58/11 citing fca153c6
    # at a later head without the stale label refuses; labelled passes.
    _lq = "section-zero/jobs/plans/hq/inbox_ravi/r-9999-x.md"
    _later = "5867ef11" + "0" * 32
    def _lqe(text, head=_later, existing=set(), ec=None):
        return ledger_quote_errs([_lq], existing, {_lq: text}, ec, head)
    assert any("rule 35" in e for e in _lqe(
        "58 stars, 11/101 graduated (ledger@fca153c6)\n")); ok += 1  # planted refuse
    assert _lqe("58 stars, 11/101 graduated, stale-as-of fca153c6\n") == []; ok += 1  # planted pass
    assert _lqe("58 stars, 11/101 graduated (ledger@5867ef11)\n") == []; ok += 1  # cites receipt head
    assert any("without the ledger head" in e for e in _lqe(
        "58 stars, 11/101 graduated\n")); ok += 1  # no citation refuses
    assert any("unproven" in e for e in _lqe(
        "58 stars (ledger@fca153c6)\n", head=None)); ok += 1  # no receipt head refuses
    assert _lqe("58 stars, stale-as-of fca153c6\n", head=None) == []; ok += 1  # stale label needs no head
    assert _lqe("no ledger numbers here\n") == []; ok += 1
    assert _lqe("58 stars (ledger@fca153c6)\n", existing={_lq},
                ec={_lq: "58 stars (ledger@fca153c6)\n"}) == []; ok += 1  # unchanged landed bytes exempt
    _dash35 = "section-zero/jobs/plans/plan/OBJECT_DASHBOARD.md"
    assert any("rule 35" in e for e in ledger_quote_errs(
        [_dash35], {_dash35}, {_dash35: "Stars 58 · graduated 11/101\n"},
        {_dash35: "old\n"}, _later)); ok += 1  # dashboard in scope, changed bytes bind
    assert any("rule 35" in e for e in validate(
        [_lq], set(), {_lq: "58 stars (ledger@fca153c6)\n"}, head=_later)); ok += 1  # validate wires it
    _hist = "Stars 35, graduated 7/101.\n"
    assert ledger_quote_errs([_dash35], {_dash35},
        {_dash35: _hist + "new drop, no quote\n"}, {_dash35: _hist},
        _later) == []; ok += 1  # historical dashboard quote, gained lines clean
    assert any("rule 35" in e for e in ledger_quote_errs([_dash35],
        {_dash35}, {_dash35: _hist + "Stars 58, graduated 11/101.\n"},
        {_dash35: _hist}, _later)); ok += 1  # gained quote line binds
    # n-3147 mismatch plants: cite vs stale label, two stale labels.
    _mm = _lqe("58 stars, 11/101 graduated (ledger@fca153c6), "
               "stale-as-of 5867ef11\n")
    assert any("rule 35" in e and "fca153c6" in e and "5867ef11" in e
               for e in _mm); ok += 1  # cite/stale mismatch refuses, both named
    assert any("rule 35" in e for e in _lqe(
        "58 stars, stale-as-of fca153c6, stale-as-of 5867ef11\n")); ok += 1  # two stale labels refuse
    assert _lqe("58 stars (ledger@fca153c6), "
                "stale-as-of fca153c6aabb\n") == []; ok += 1  # prefix-compatible cite+label passes

    # Rule 36 context-pack binding plants (n-3167): REG39-R pre-fix
    # shape refused, fixed shape passes, input-only carrier passes.
    _cp = "section-zero/jobs/plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39-R.md"
    def _cpinst(field, deliv=None):
        d = (f"deliverables:\n- kind: context_pack\n  path: {deliv}\n"
             if deliv else "deliverables: []\n")
        return f"---\ninstance_id: X\n{d}context_pack: {field}\n---\n"
    _redo = "plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39-R/context_pack.md"
    _rej = "plans/job_instances/PDF-SEG-CONTEXT-U6S3-noema-REG39/context_pack.md"
    assert any("rule 36" in e for e in context_pack_errs(
        [_cp], set(), {_cp: _cpinst(_rej, _redo)})); ok += 1  # pre-fix refused
    assert context_pack_errs([_cp], set(), {_cp: _cpinst(_redo, _redo)}) == []; ok += 1  # fixed passes
    assert context_pack_errs([_cp], set(), {_cp: _cpinst(_rej)}) == []; ok += 1  # input-only passes
    assert any("rule 36" in e for e in validate(
        [_cp], set(), {_cp: _cpinst(_rej, _redo)})); ok += 1  # validate wires it

    # Rule 38 evidence-panel plants (n-3186 REG19-ravi): P6-only draft,
    # stamp sampling P6-P10 refuses naming P7-P10; true P6-only passes;
    # legacy unchanged passes; range form refuses; no panel_ids untouched.
    _p38 = "section-zero/jobs/plans/job_instances/PDF-SEG-DRAFT-U6S3-ravi-REG19.md"
    def _pinst(ev, pids="- P6\n"):
        return ("---\ninstance_id: X\nlifecycle: IN_REVIEW\nkind: atomic\nchildren: []\npanel_ids:\n" + pids
                + "side_review:\n  by: Context-agent\n  verdict: yes\n"
                + "  evidence: '" + ev + "'\n  at: '2026-12-19T18:53:05+00:00'\n---\n")
    _false_ev = ("sampled panels (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 0/5 wrong, "
                 "cites @83e93eea9f75")
    _e38 = evidence_panel_errs([_p38], set(), {_p38: _pinst(_false_ev)})
    assert any("rule 38" in e and "P7" in e and "P10" in e for e in _e38); ok += 1
    assert evidence_panel_errs([_p38], set(), {_p38: _pinst(
        "sampled (1)P6 balloons verbatim (2)P6 purpose (3)P6 axes 0/5 cites 1632cbce")}) == []; ok += 1
    assert evidence_panel_errs([_p38], {_p38}, {_p38: _pinst(_false_ev)},
                               {_p38: _pinst(_false_ev)}) == []; ok += 1  # legacy unchanged
    assert any("rule 38" in e for e in evidence_panel_errs(
        [_p38], set(), {_p38: _pinst("panels P6-P10 sampled 0/5 cites 1632cbce")})); ok += 1
    assert evidence_panel_errs([_p38], set(), {_p38: _pinst(_false_ev, pids="")}) == []; ok += 1
    assert any("rule 38" in e for e in validate(
        [_p38], set(), {_p38: _pinst(_false_ev)})); ok += 1  # validate wires it
    # Qualified-id plants (R55/TLDR-2124a): anchor-p<n> read whole, bare
    # P<n> shorthand by suffix; invented qualified/range panels refuse.
    _anchor_pids = "".join(f"- anchor-p{n}\n" for n in range(1, 24))
    assert evidence_panel_errs([_p38], set(), {_p38: _pinst(
        "sampled (1)anchor-p1 (2)anchor-p3 (3)anchor-p10 (4)anchor-p18 "
        "(5)anchor-p23 fail_count 8 (p1,p2,p18-p23) P15/P16 balloons "
        "0/5 cites df2a23d2", pids=_anchor_pids)}) == []; ok += 1
    assert any("rule 38" in e and "ANCHOR-P99" in e
               for e in evidence_panel_errs([_p38], set(), {_p38: _pinst(
                   "sampled (1)anchor-p99 0/5 cites df2a23d2",
                   pids=_anchor_pids)})); ok += 1
    assert any("rule 38" in e and "ANCHOR-P25" in e
               for e in evidence_panel_errs([_p38], set(), {_p38: _pinst(
                   "sampled anchor-p22-p25 0/5 cites df2a23d2",
                   pids=_anchor_pids)})); ok += 1
    _seg_pids = "- S1:P1\n- S1:P2\n"
    assert evidence_panel_errs([_p38], set(), {_p38: _pinst(
        "sampled (1)S1:P1 (2)S1:P2 (3)P1 0/5 cites 1632cbce",
        pids=_seg_pids)}) == []; ok += 1
    assert any("rule 38" in e and "S2:P1" in e
               for e in evidence_panel_errs([_p38], set(), {_p38: _pinst(
                   "sampled (1)S2:P1 0/5 cites 1632cbce",
                   pids=_seg_pids)})); ok += 1
    assert any("rule 38" in e and "P9" in e
               for e in evidence_panel_errs([_p38], set(), {_p38: _pinst(
                   "sampled (1)P9 0/5 cites 1632cbce",
                   pids=_seg_pids)})); ok += 1

    # Rule 39 note-claim plants (n-3197): note asserting DONE over
    # lifecycle IN_REVIEW refuses (her exact plant, alloc included);
    # true claim passes; shorthand binds; quoted/negated/future exempt;
    # unproven refuses; validate wires it.
    _nc_note = "section-zero/jobs/plans/hq/inbox_ravi/r-9998-x.md"
    _nc_lock = "section-zero/jobs/plans/hq/inbox_ravi/_alloc/r-9998.lock"
    _nc_inst = ("section-zero/jobs/plans/job_instances/"
                "PDF-SEG-CONTEXT-U8S3-noema-REG46.md")
    def _nc(text, lc="IN_REVIEW", existing=None, ec=None):
        ex = {_nc_inst} if existing is None else existing
        e = {_nc_inst: f"---\nlifecycle: {lc}\n---\n"} if ec is None else ec
        return note_claim_errs([_nc_note, _nc_lock], ex,
                               {_nc_note: text}, e)
    assert any("rule 39" in e and "IN_REVIEW" in e for e in _nc(
        "PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n")); ok += 1
    assert _nc("PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n",
               lc="DONE") == []; ok += 1  # true claim passes
    assert any("rule 39" in e for e in _nc("REG46-noema DONE.\n")); ok += 1
    assert _nc("REG46-noema DONE.\n", lc="DONE") == []; ok += 1
    assert _nc("r-2532 claimed REG46-noema DONE in prose, withdrawn\n") == []; ok += 1
    assert _nc("REG46-noema is not DONE yet\n") == []; ok += 1
    assert _nc("cross REG46-noema once the stamp lands, then DONE\n") == []; ok += 1
    assert _nc("quoted-claim: REG46-noema DONE (r-2532)\n") == []; ok += 1
    assert any("unproven" in e and "rule 39" in e
               for e in _nc("REG46-noema DONE.\n", ec={})); ok += 1
    assert any("rule 39" in e for e in validate(
        [_nc_note, _nc_lock], {_nc_inst},
        {_nc_note: "PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n"
                   "found: x\ndid: y r-9998\n"},
        {_nc_inst: "---\nlifecycle: IN_REVIEW\n---\n"})); ok += 1
    assert validate(
        [_nc_note, _nc_lock], {_nc_inst},
        {_nc_note: "PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n"},
        {_nc_inst: "---\nlifecycle: DONE\n---\n"}) == []; ok += 1
    # n-3212 hole 2: exempt-word shield -- still/while/only opening the
    # claim sentence no longer exempts a false claim (SUBMITTED plant).
    assert any("rule 39" in e and "SUBMITTED" in e for e in _nc(
        "Still true: PDF-SEG-CONTEXT-U8S3-noema-REG46 DONE\n",
        lc="SUBMITTED")); ok += 1  # still-shield refused
    assert any("rule 39" in e for e in _nc(
        "While PDF-SEG-CONTEXT-U8S3-noema-REG46 DONE, stamps owed\n",
        lc="SUBMITTED")); ok += 1  # while-shield refused
    assert any("rule 39" in e for e in _nc(
        "Only PDF-SEG-CONTEXT-U8S3-noema-REG46 DONE so far\n",
        lc="SUBMITTED")); ok += 1  # only-shield refused
    assert _nc("Still true: PDF-SEG-CONTEXT-U8S3-noema-REG46 DONE\n",
               lc="DONE") == []; ok += 1  # shield wording, true claim passes
    # n-3212 hole 3: lowercase lifecycle token still claims.
    assert any("rule 39" in e and "SUBMITTED" in e for e in _nc(
        "PDF-SEG-CONTEXT-U8S3-noema-REG46 is done\n",
        lc="SUBMITTED")); ok += 1  # lowercase done refused
    assert _nc("PDF-SEG-CONTEXT-U8S3-noema-REG46 is done\n",
               lc="DONE") == []; ok += 1  # lowercase true claim passes
    assert any("rule 39" in e for e in _nc(
        "done: REG46-noema\n", lc="SUBMITTED")); ok += 1  # lowercase colon form

    # Rule 40 phantom-submit plants (n-3203 REG20-ravi shape: instance
    # .md only in manifest, draft/briefs/submit absent from tree).
    _ph = ("section-zero/jobs/plans/job_instances/"
           "PDF-SEG-DRAFT-U6S4-ravi-REG20.md")
    _ph_t = ["plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.md",
             "plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json",
             "plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/briefs/P7.txt",
             "plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files/submit.md"]
    def _ph_inst(lc):
        return ("---\nlifecycle: " + lc + "\ntarget_files:\n"
                + "".join(f"- {t}\n" for t in _ph_t)
                + "seal_output: " + _ph_t[1] + "\n---\n")
    _ph_old = {_ph: "---\nlifecycle: RUNNING\n---\n"}
    assert any("rule 40" in e and "draft.json" in e for e in
               target_existence_errs([_ph], {_ph}, {_ph: _ph_inst("SUBMITTED")},
                                     _ph_old)); ok += 1  # phantom shape refused
    assert any("rule 40" in e for e in validate(
        [_ph], {_ph}, {_ph: _ph_inst("SUBMITTED")}, _ph_old)); ok += 1
    _ph_full = [_ph] + ["section-zero/jobs/" + t for t in _ph_t[1:]]
    assert target_existence_errs(_ph_full, {_ph},
                                 {_ph: _ph_inst("SUBMITTED")}, _ph_old) == []; ok += 1
    assert target_existence_errs([_ph], set(_ph_full),
                                 {_ph: _ph_inst("SUBMITTED")}, _ph_old) == []; ok += 1  # targets already in tree
    assert any("rule 40" in e for e in target_existence_errs(
        [_ph], {_ph}, {_ph: _ph_inst("DONE")},
        {_ph: "---\nlifecycle: IN_REVIEW\n---\n"})); ok += 1  # DONE over 404 refused
    assert target_existence_errs([_ph], {_ph}, {_ph: _ph_inst("DONE")},
                                 {_ph: _ph_inst("DONE")}) == []; ok += 1  # legacy same-state exempt
    assert any("unproven" in e and "rule 40" in e for e in
               target_existence_errs([_ph], None, {_ph: _ph_inst("SUBMITTED")})); ok += 1
    # A-474/A-1531 plants: counted-empty panel image seals without the
    # conditional overlay-spec/record (and draft_brief mask); counted
    # non-empty still refuses when they are absent.
    _co = ("section-zero/jobs/plans/job_instances/"
           "PDF-PANEL-IMAGE-U9S2P6-noema-R57.md")
    _co_t = ["plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R57/P6.png",
             "plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R57/P6-mask.png",
             "plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R57/overlay-spec.json",
             "plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R57/overlay-record.json"]
    def _co_inst(counted):
        return ("---\nlifecycle: SUBMITTED\nref_kind: draft_brief\n"
                "counted_overlays: " + counted + "\n"
                "overlay_spec_file: " + _co_t[2] + "\n"
                "overlay_record_file: " + _co_t[3] + "\n"
                "overlay_mask_file: " + _co_t[1] + "\n"
                "target_files:\n" + "".join(f"- {x}\n" for x in _co_t)
                + "seal_output: " + _co_t[0] + "\n---\n")
    _co_old = {_co: "---\nlifecycle: RUNNING\n---\n"}
    _co_tree = {_co, "section-zero/jobs/" + _co_t[0]}
    assert target_existence_errs([_co], _co_tree,
                                 {_co: _co_inst("[]")}, _co_old) == []; ok += 1
    assert any("overlay-spec.json" in e for e in target_existence_errs(
        [_co], _co_tree,
        {_co: _co_inst("[{element: arrow, count_key: rig_arrow_count}]")},
        _co_old)); ok += 1  # counted non-empty: spec/record still binding

    # Rule 41 skill-pin plants (n-3204 REG47 front matter: noema copy
    # skill_sha '-' / absent, ravi copy pinned 80910dfc...).
    _sp_n = ("section-zero/jobs/plans/job_instances/"
             "PDF-SEG-CONTEXT-U8S4-noema-REG47.md")
    _sp_r = _sp_n.replace("-noema-", "-ravi-")
    _sp_pin = "80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4"
    def _sp_inst(sha_line):
        return "---\nlifecycle: CLAIMABLE\n" + sha_line + "---\n"
    _sp_pair = {_sp_r: _sp_inst(f"skill_sha: {_sp_pin}\n")}
    assert any("rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_n, _sp_r}, {_sp_n: _sp_inst("skill_sha: '-'\n")},
        {**_sp_pair, _sp_n: "---\nlifecycle: PENDING\n---\n"})); ok += 1  # '-' refused
    assert any("rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst("")}, _sp_pair)); ok += 1  # absent, mint-straight refused
    assert any("rule 41" in e for e in validate(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst("skill_sha: ''\n")},
        _sp_pair)); ok += 1  # validate wires it
    assert skill_pin_errs([_sp_n], {_sp_r},
                          {_sp_n: _sp_inst(f"skill_sha: {_sp_pin}\n")},
                          _sp_pair) == []; ok += 1  # pinned both passes
    assert skill_pin_errs([_sp_n], set(), {_sp_n: _sp_inst("")},
                          {}) == []; ok += 1  # no pair passes
    assert skill_pin_errs([_sp_n], {_sp_r}, {_sp_n: _sp_inst("")},
                          {_sp_r: _sp_inst("")}) == []; ok += 1  # pair unpinned passes
    assert any("unproven" in e and "rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst("")}, {})); ok += 1  # pair content unsupplied
    # n-3212 hole 1 (major): two different non-empty pins refuse --
    # her exact plant aaa111 vs bbb222 passed presence-only.
    assert any("mismatch" in e and "rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst("skill_sha: aaa111\n")},
        {_sp_r: _sp_inst("skill_sha: bbb222\n")})); ok += 1  # unequal pins refused
    assert any("mismatch" in e and "rule 41" in e for e in validate(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst("skill_sha: aaa111\n")},
        {_sp_r: _sp_inst("skill_sha: bbb222\n")})); ok += 1  # validate wires mismatch
    assert any("mismatch" in e and "rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst(f"skill_sha: {_sp_pin}\n")},
        {_sp_r: _sp_inst("")})); ok += 1  # pinned vs unpinned pair refused
    assert any("unproven" in e and "rule 41" in e for e in skill_pin_errs(
        [_sp_n], {_sp_r}, {_sp_n: _sp_inst(f"skill_sha: {_sp_pin}\n")},
        {})); ok += 1  # pinned, pair content unsupplied: equality unproven

    # Rule 42 right-first-time plants (C446/A-483): clean CLAIMABLE mint
    # passes; missing input / two owners / one critique pass / missing
    # flaw-condition each refuse. Registry rides the manifest.
    _rft_p = ("section-zero/jobs/plans/job_instances/"
              "PDF-SEG-DRAFT-U99-ravi-R1.md")
    _rft_reg = "section-zero/jobs/plans/core/jobs/_flaw_conditions.json"
    _rft_reg_text = json.dumps({"types": {"PDF-SEG-DRAFT": [
        {"name": "segments-sha-matches-panel-list",
         "condition": "segments_sha of another unit",
         "check": "segments_sha == blob(panel_list)"}]}})
    _rft_src = "section-zero/jobs/plans/context/in.md"
    _rft_pin = _pin_blob("input bytes\n")
    def _rft_inst(owner="lane", crit=2, flaw=True, src="plans/context/in.md", kind="test"):
        passes = "".join(
            f"- pass: {i}\n  by: {'ravi-mint' if i == 1 else 'ravi-critic9'}\n"
            f"  verdict: clean\n  note: p{i}\n  side: ravi\n"
            for i in range(1, crit + 1))
        return ("---\ninstance_id: PDF-SEG-DRAFT-U99-ravi-R1\n"
                "type_id: PDF-SEG-DRAFT\nlifecycle: CLAIMABLE\nkind: atomic\nchildren: []\n"
                f"run_kind: {kind}\nminted_by: ravi\n"
                f"owner: {owner}\ndefault_lane: builder\n"
                f"source:\n- path: {src}\n  sha: {_rft_pin}\n"
                "deliverables:\n- kind: draft\n  path: plans/x.json\n"
                "  check: test -f plans/x.json\n"
                + ("flaw_checks:\n- name: segments-sha-matches-panel-list\n"
                   "  check: segments_sha == blob(panel_list)\n" if flaw else "")
                + "critique:\n" + passes + "---\n")
    def _rft_val(inst):
        return validate([_rft_p, _rft_reg], {_rft_src},
                        {_rft_p: inst, _rft_reg: _rft_reg_text,
                         _rft_src: "input bytes\n"})
    assert not any("rule 42" in e for e in _rft_val(_rft_inst())); ok += 1  # clean passes
    assert any("does not exist" in e and "rule 42" in e for e in
               _rft_val(_rft_inst(src="plans/context/gone.md"))); ok += 1  # missing input refused
    assert any("exactly one" in e and "rule 42" in e for e in
               _rft_val(_rft_inst(owner="[ravi, noema]"))); ok += 1  # two owners refused
    assert any("critique" in e and "rule 42" in e for e in
               _rft_val(_rft_inst(crit=1))); ok += 1  # one critique pass refused
    assert any("flaw_checks" in e and "rule 42" in e for e in
               _rft_val(_rft_inst(flaw=False))); ok += 1  # missing flaw-condition refused
    assert right_first_time_errs(
        [_rft_p], {_rft_p}, {_rft_p: _rft_inst(flaw=False)},
        {_rft_p: _rft_inst(flaw=False)}) == []; ok += 1  # same-state legacy not re-gated
    assert any("critique" in e and "rule 42" in e for e in
               _rft_val(_rft_inst(kind="production", crit=0))); ok += 1  # production without critique refused (no exemption)
    assert not any("rule 42" in e for e in
                   _rft_val(_rft_inst(kind="production"))); ok += 1  # production with critique >=2 passes


    # Rule 44 best-output plants (C452/A-615): stale-draft CLAIMABLE mint
    # refuses, best-draft mint passes, pointer moving backward refuses.
    # _best_drafts.json rides the manifest.
    _bo_p = ("section-zero/jobs/plans/job_instances/"
             "PDF-RAISE10-U8-ravi-R9.md")
    _bo_reg = "section-zero/jobs/plans/core/jobs/_best_drafts.json"
    _bo_best = {"units": {"unit-08": {
        "path": "plans/context/units/unit-08/unit-08-ravi-v31.pdf",
        "sha": "8d334c8f", "version": 31, "score": 80}}}
    def _bo_inst(v):
        return ("---\ninstance_id: PDF-RAISE10-U8-ravi-R9\n"
                "type_id: PDF-RAISE10\nlifecycle: CLAIMABLE\nkind: atomic\nchildren: []\n"
                "scope:\n  unit: unit-08\n"
                "source:\n- path: plans/context/units/unit-08/"
                f"unit-08-ravi-v{v}.pdf\n  sha: aa\n---\n")
    def _bo_val(inst, reg=None, old=None):
        return best_output_errs(
            [_bo_p, _bo_reg], {_bo_p, _bo_reg},
            {_bo_p: inst, _bo_reg: json.dumps(reg or _bo_best)},
            {_bo_p: _bo_inst(31).replace("CLAIMABLE", "PENDING"),
             _bo_reg: old} if old else
            {_bo_p: _bo_inst(31).replace("CLAIMABLE", "PENDING")})
    assert any("best-output-carries-forward" in e and "rule 44" in e
               for e in _bo_val(_bo_inst(29))); ok += 1  # stale draft refused
    assert _bo_val(_bo_inst(31)) == []; ok += 1  # best draft passes
    assert _bo_val(_bo_inst(33)) == []; ok += 1  # newer draft passes
    _bo_back = {"units": {"unit-08": {
        "path": "plans/context/units/unit-08/unit-08-ravi-v29.pdf",
        "version": 29, "score": 79}}}
    assert any("moved backward" in e and "rule 44" in e for e in _bo_val(
        _bo_inst(29), reg=_bo_back, old=json.dumps(_bo_best))); ok += 1

    # Rule 43 flaw-registry upkeep plants: batch of open instances deleted
    # as flawed refuses unless _flaw_conditions.json gains a row for the
    # type in the same landing.
    def _fr_inst(iid, lc, hist=""):
        return ("---\ninstance_id: %s\ntype_id: PDF-SEG-DRAFT\n"
                "lifecycle: %s\nkind: atomic\nchildren: []\nattempts: 0\nhistory:\n%s---\n"
                % (iid, lc, hist))
    _fr_ids = ["PDF-SEG-DRAFT-U99-ravi-R1", "PDF-SEG-DRAFT-U99-noema-R1"]
    _fr_ps = ["section-zero/jobs/plans/job_instances/%s.md" % i
              for i in _fr_ids]
    _fr_old = {q: _fr_inst(i, "CLAIMABLE") for q, i in zip(_fr_ps, _fr_ids)}
    _fr_hist = ("- 2026-12-19T18:00:00+00:00 CLAIMABLE->INVALIDATED "
                "batch flaw: segments_sha of another unit; delete whole, "
                "remint under gate\n")
    _fr_new = {q: _fr_inst(i, "INVALIDATED", _fr_hist)
               for q, i in zip(_fr_ps, _fr_ids)}
    assert any("rule 43" in e for e in validate(
        _fr_ps, set(_fr_ps), _fr_new, _fr_old)); ok += 1  # batch delete, no registry row refused
    _fr_reg_old = json.dumps({"types": {}})
    _fr_reg_new = json.dumps({"types": {"PDF-SEG-DRAFT": [
        {"name": "segments-sha-matches-panel-list",
         "condition": "segments_sha of another unit",
         "check": "segments_sha == blob(panel_list)"}]}})
    assert not any("rule 43" in e for e in validate(
        _fr_ps + [_rft_reg], set(_fr_ps) | {_rft_reg},
        dict(_fr_new, **{_rft_reg: _fr_reg_new}),
        dict(_fr_old, **{_rft_reg: _fr_reg_old}))); ok += 1  # registry gains row same landing passes
    assert any("rule 43" in e for e in validate(
        _fr_ps + [_rft_reg], set(_fr_ps) | {_rft_reg},
        dict(_fr_new, **{_rft_reg: _fr_reg_new}),
        dict(_fr_old, **{_rft_reg: _fr_reg_new}))); ok += 1  # unchanged registry refused
    assert not any("rule 43" in e for e in validate(
        _fr_ps[:1], {_fr_ps[0]}, {_fr_ps[0]: _fr_new[_fr_ps[0]]},
        {_fr_ps[0]: _fr_old[_fr_ps[0]]})); ok += 1  # single deletion is not a batch
    _fr_up = {q: _fr_inst(i, "INVALIDATED",
                          "- 2026-12-19T18:00:00+00:00 CLAIMABLE->INVALIDATED "
                          "upstream PDF-SEG-DRAFT-U98-ravi-R1 invalidated\n")
              for q, i in zip(_fr_ps, _fr_ids)}
    assert not any("rule 43" in e for e in validate(
        _fr_ps, set(_fr_ps), _fr_up, _fr_old)); ok += 1  # upstream cascade exempt


    # rule 45 (C475): locked record must prove 100%x3+stamp; locked unit
    # direct edit refused, A/B record passes, draft unit editable.
    _ul_lock = "section-zero/jobs/plans/context/locks/unit-99.LOCK.json"
    _ul_full = {"unit": "unit-99", "status": "locked", "hadi_stamp": "msg-1",
                "pdf": {"path": "p.pdf", "sha256": "a" * 64, "approved": "Hadi 100%"},
                "beats": [{"id": "B001", "gate": {"pass": True}}],
                "verdicts": [{"id": "U99-SCENE-R1", "result": "PASS", "path": "v/s.md"},
                             {"id": "U99-UNIT-R1", "result": "PASS", "path": "v/u.md"}],
                "asset_table": {"single_table": "ASSET_NEEDS_U99.md"},
                "assets": [{"id": "a1", "sha256": "b" * 64,
                            "exists_sha_ok_now": True, "status": "review-pass"}]}
    _ul_unit = "section-zero/jobs/plans/context/units/unit-99/unit-99.json"
    assert not any("rule 45" in e for e in validate(
        [_ul_lock], set(), {_ul_lock: json.dumps(_ul_full)})); ok += 1
    _ul_bad = dict(_ul_full, hadi_stamp=None)
    assert any("rule 45" in e for e in validate(
        [_ul_lock], set(), {_ul_lock: json.dumps(_ul_bad)})); ok += 1
    assert any("rule 45" in e for e in validate(
        [_ul_unit], {_ul_lock}, {_ul_lock: json.dumps(_ul_full)})); ok += 1
    _ul_ab = "section-zero/jobs/plans/context/units/unit-99/ab_regions.json"
    assert not any("rule 45" in e for e in validate(
        [_ul_unit, _ul_ab], {_ul_lock},
        {_ul_lock: json.dumps(_ul_full),
         _ul_ab: '{"ab_regions": [{"unit": "unit-99"}]}'})); ok += 1
    _ul_draft = dict(_ul_full, status="draft", hadi_stamp=None)
    assert not any("rule 45" in e for e in validate(
        [_ul_unit], {_ul_lock}, {_ul_lock: json.dumps(_ul_draft)})); ok += 1
    assert any("rule 45" in e for e in validate(
        [_ul_lock], {_ul_lock}, {_ul_lock: json.dumps(_ul_draft)},
        {_ul_lock: json.dumps(_ul_full)})); ok += 1  # unlock refused

    # C313/A-1237 rule 45 plants: apostrophe-in-text check refused at
    # mint (new PENDING) and at CLAIMABLE flip, exact command named;
    # clean mint passes rule 45; same-state legacy edit not trapped.
    _sp = "section-zero/jobs/plans/job_instances/PDF-SEG-DRAFT-U99S1-ravi-REG99.md"
    _apos = "python3 -c 'import sys; sys.exit(0 if \"panel's purpose\" else 1)' draft.json"
    def _spfm(lc, chk):
        return ("---\ninstance_id: PDF-SEG-DRAFT-U99S1-ravi-REG99\n"
                "type_id: PDF-SEG-DRAFT\nrun_kind: production\n"
                f"lifecycle: {lc}\nattempts: 0\n"
                "deliverables:\n- kind: balloons_effects_briefs\n"
                f"  path: draft.json\n  check: {json.dumps(chk)}\n---\n")
    _e45 = shell_parse_errs([_sp], set(), {_sp: _spfm("PENDING", _apos)})
    assert any("does not shell-parse" in e and _apos in e and "rule 45" in e for e in _e45); ok += 1  # new PENDING mint refused, exact command
    _e45 = shell_parse_errs([_sp], {_sp}, {_sp: _spfm("CLAIMABLE", _apos)},
                            {_sp: _spfm("PENDING", _apos)})
    assert any("does not shell-parse" in e for e in _e45); ok += 1  # CLAIMABLE flip refused (production too)
    assert shell_parse_errs([_sp], set(), {_sp: _spfm("PENDING", "test -f draft.json")}) == []; ok += 1  # clean command passes
    assert shell_parse_errs([_sp], {_sp}, {_sp: _spfm("PENDING", _apos)},
                            {_sp: _spfm("PENDING", _apos)}) == []; ok += 1  # same-state legacy edit not trapped
    assert any("rule 45" in e for e in validate([_sp], set(), {_sp: _spfm("PENDING", _apos)})); ok += 1  # wired into validate (jobcommit mirror)
    print(f"batch_gate selftest {ok}/{ok} PASS"); return 0

def main(argv):
    if "--selftest" in argv: return selftest()
    man = tree_file = head = None
    it = iter(argv)
    for a in it:
        if a == "--manifest": man = next(it, None)
        elif a == "--tree-file": tree_file = next(it, None)
        elif a == "--head": head = next(it, None)  # queue-receipt head, rule 35
        else: print(f"usage: unknown arg {a}", file=sys.stderr); return 2
    if not man: print("usage: --manifest required", file=sys.stderr); return 2
    try: files = json.load(open(man))["files"]
    except Exception as e: print(f"usage: bad manifest: {e}", file=sys.stderr); return 2
    existing = None
    if tree_file:
        try: existing = existing_from(json.load(open(tree_file)))
        except Exception as e: print(f"usage: bad tree file: {e}", file=sys.stderr); return 2
    contents = {}
    for path, local in files.items():
        if LANE_RESP_RX.search(path) or LANE_TLDR_RX.search(path) or INSTANCE_RX.search(path) or CLAIM_RX.search(path) or SUBMIT_RX.search(path) or path.endswith("plans/hq/HQ.json") or path.endswith("plans/plan/PIPELINE.md") or WORKCLAIM_RX.search(path) or NOTE_RX.search(path) or REGISTRY_RX.search(path) or CHECKER_RX.search(path) or path.endswith(".py") or ("/job_types/" in path and path.endswith(".md")) or any(path.endswith(s) for s in SINGLETONS) or LEDGER_QUOTE_RX.search(path):
            try: contents[path] = open(local, encoding="utf-8", errors="replace").read()
            except Exception: pass  # missing content -> refused unproven in validate
            # paired TLDR: in manifest, else beside the resp local file
            tldr = path[: -len("-resp.md")] + ".md"
            tlocal = files.get(tldr) or (local[: -len("-resp.md")] + ".md"
                                         if local.endswith("-resp.md") else None)
            if tlocal:
                try: contents[tldr] = open(tlocal, encoding="utf-8", errors="replace").read()
                except Exception: pass  # missing -> value binding refused unproven
            rlog = path[: -len("-resp.md")] + "-resp.session.log"
            rlocal = files.get(rlog) or (local[: -len("-resp.md")] + "-resp.session.log"
                                         if local.endswith("-resp.md") else None)
            if rlocal:
                try: contents[rlog] = open(rlocal, encoding="utf-8", errors="replace").read()
                except Exception: pass  # missing -> resp log refused unproven
            # rule 22: asks.jsonl content so A-<n> cites verify at landing
            # (manifest copy wins; else beside the resp local tree).
            if LANE_RESP_RX.search(path) and "plans/" in path:
                asks_key = path.split("plans/")[0] + "plans/hq/asks.jsonl"
                if asks_key not in contents:
                    alocal = files.get(asks_key)
                    if not alocal and "/plans/hq/" in local:
                        alocal = local.split("/plans/hq/")[0] + "/plans/hq/asks.jsonl"
                    if alocal:
                        try: contents[asks_key] = open(alocal, encoding="utf-8", errors="replace").read()
                        except Exception: pass  # absent -> rule 22 tree/fail-closed path
    # rule 39: a note's lifecycle claim binds to the instance file;
    # supply it from beside the note's local tree when not in manifest.
    import os as _os
    for path, local in list(files.items()):
        if not NOTE_RX.search(path) or path not in contents:
            continue
        for tok, _claimed in _note_claims(contents[path]):
            cands = [tok] if not re.fullmatch(r"REG\d+(-(ravi|noema))?", tok) else []
            for iid in cands:
                key = path.split("plans/")[0] + f"plans/job_instances/{iid}.md"
                if key in contents:
                    continue
                ilocal = (local.split("/plans/")[0]
                          + f"/plans/job_instances/{iid}.md"
                          if "/plans/" in local else None)
                if ilocal and _os.path.isfile(ilocal):
                    try:
                        contents[key] = open(ilocal, encoding="utf-8",
                                             errors="replace").read()
                    except Exception:
                        pass
    # rule 41: a CLAIMABLE instance's pair copy content, from beside
    # the instance's local tree when not in the manifest.
    for path, local in list(files.items()):
        if not INSTANCE_RX.search(path) or path not in contents:
            continue
        m = re.search(r"-(ravi|noema)-", path)
        if not m:
            continue
        pair = (path[:m.start()] + "-"
                + ("noema" if m.group(1) == "ravi" else "ravi")
                + "-" + path[m.end():])
        if pair in contents:
            continue
        plocal = files.get(pair)
        if not plocal and "/plans/job_instances/" in local:
            plocal = (local.split("/plans/job_instances/")[0]
                      + "/plans/job_instances/"
                      + pair.rsplit("/", 1)[-1])
        if plocal and _os.path.isfile(plocal):
            try:
                contents[pair] = open(plocal, encoding="utf-8",
                                      errors="replace").read()
            except Exception:
                pass
    errs = validate(list(files), existing, contents, head=head)
    for e in errs: print(f"REFUSED {e}", file=sys.stderr)
    return 3 if errs else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
