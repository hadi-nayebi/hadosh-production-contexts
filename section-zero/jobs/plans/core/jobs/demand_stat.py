#!/usr/bin/env python3
"""demand_stat.py — line 1 of the SPRINT wakeup report, recomputed from fresh git.

Hadi 2026-12-17 14:04 on the 13:58 sprint report: "is this any useful form of
report?" The report led with throughput jargon and internal ids, never the
state of his live demand (12:48: 100 minted PDF-chain test jobs, one shared
target, cross-approved, picked, starred). This script is the only source of
that line, so the number is counted, never typed.

Counts PDF-chain TEST instances (run_kind: test; type PDF-*, UNIT-PDF or
OPS-LANE-WAKEUP / OPS-LANE-RESPOND) minted since --since (default the 12:48 EST ruling,
2026-12-17T17:48Z), per side, by stage:
  minted      instance exists in git, not INVALIDATED/KILLED
  approved    >=2 critique passes, at least one by the non-minting side,
              newest verdict clean/fixed (the "pass 2 by the other side" rule)
  claimable   "ready to pick": lifecycle CLAIMABLE AND approved (genuine
              other-side pass, same rule) AND good-font pinned PDF AND not an
              exact duplicate -- the picker (lane_wake.pickable_state) refuses
              a CLAIMABLE round whose pass 2 was self-recorded, so counting it
              ready contradicted the picker (43 ready vs 3 approved, 14:37).
              CLAIMABLE but unapproved counts as not ready yet; the good-font
              ones carrying a refused self-pass are subcounted for the audit line
  running     lifecycle CLAIMED
  submitted   lifecycle SUBMITTED or IN_REVIEW
  done        lifecycle DONE
  held        lifecycle HELD / BLOCKED / ESCALATED
  rejected    lifecycle REJECTED: terminal review verdict (engine OK_NEXT
              REJECTED->{CONDENSED}, no mover), successor -R/REG round carries
              the work; counted in minted, never held (held-clear 00:05:
              6 superseded REJECTED copies counted held forever, no action
              owed on them)
Pairs = rounds where both sides' copies exist (same type + round id).
Stars come from star_ledger.json totals at the same ref (its own generated
time is printed so a stale ledger shows its age).

Usage:
  demand_stat.py [--ref FETCH_HEAD] [--since ISO] [--json]
Output: 4 demand lines (paste above the audit marker) + one 'audit:' source line
(paste below the '— audit' marker; it carries the git sha).
  demand_stat.py selftest
"""
import json, os, re, subprocess, sys, time, datetime as dt

REPO = "/home/hatch/workspace/section-zero/repo"
PREFIX = "section-zero/jobs/plans/"
# SPRINT-2041/A-1046: one cat-file --batch over all ~2600 instance blobs
# (partial-clone lazy fetch per blob, load ~12) blew its 45s timeout and the
# sprint demand line crashed with no output. Parsed instances are now cached
# by BLOB SHA (content-addressed: a hit is exact, never stale -- the tree at
# the pinned ref decides which shas count), misses fetch in chunks under an
# overall deadline, and the cache saves after every chunk so a timed-out
# cold run still leaves progress. Report-time freshness is unchanged: ref is
# pinned fresh, ls-tree is fresh, only unchanged blob parses are reused.
CACHE_PATH = os.environ.get("SZ_DEMAND_CACHE", os.path.join(REPO, ".git", "demand_stat_cache.json"))
BATCH_CHUNK = 128
BATCH_MIN_CHUNK = 16  # timeout splits halve down to this, then one same-size retry
BATCH_DEADLINE_S = 30
# 2026-12-20 00:58 sprint crash: attempt 0 took timeout=min(20,left)=20s of
# the 30s deadline, sleep(1), so the retry got only the residual ~8.9s under
# the same load (8-10) and timed out too -- the retry budget was whatever
# the first attempt had not eaten, and a 128-blob chunk was all-or-nothing
# (cat-file output discarded, no cache progress). Fix in _load_paths: cap a
# large chunk's attempt at left/3 so a timeout leaves budget to split it in
# half (progress caches per sub-chunk), cap a small chunk's first attempt at
# left/2 so its retry is no shorter, and grant ONE +15s grace extension on
# the first timeout (evidence of load, not slow success): worst case 45s of
# batch inside the sprint's 60s timeout on the warm-cache path, and a run
# that would certainly have raised instead gets a real second chance.
BATCH_GRACE_S = 15
DEFAULT_SINCE = "2026-12-17T17:48:00+00:00"
TARGET = 100
DEAD = {"INVALIDATED", "KILLED", "CANCELLED"}
HELD = {"HELD", "BLOCKED", "ESCALATED"}
SUBM = {"SUBMITTED", "IN_REVIEW"}
OK_VERDICTS = {"clean", "fixed", "pass", "approved"}


def pin_ref(ref, run=subprocess.run, sleep=time.sleep, attempts=5):
    """rev-parse ref -> sha, retrying transient failures (BACKLOG-W13).

    FETCH_HEAD in the shared mirror is rewritten by concurrent fetches
    (pusher + lanes); a mid-rewrite read fails rev-parse and, with
    check=True and no retry, killed the pulse (17:15 check; green again
    17:17). Retry up to `attempts` with short backoff, then raise."""
    # TLDR-1249g: 5 tries span only ~1.5s of backoff; a concurrent
    # depth-1500 fetch holds FETCH_HEAD unreadable longer than that
    # (12:49 wake: rev-parse exit 128 through all retries, repeat_warn
    # UNLANDED gate same window). After the first round, refetch once
    # ourselves (rewrites FETCH_HEAD to a readable sha; if a concurrent
    # fetch holds the lock ours fails and the second round still rides
    # out its finish), then retry. Never fall back to
    # refs/remotes/origin/muse/sz-jobs: explicit-refspec fetches do not
    # update it, so it is silently stale and would undercount demand.
    last = None
    for rnd in range(2):
        for i in range(attempts):
            try:
                sha = run(["git", "-C", REPO, "rev-parse", ref],
                          capture_output=True, text=True, check=True, timeout=10).stdout.strip()
                if sha:
                    return sha
                last = subprocess.CalledProcessError(1, "git rev-parse %s" % ref)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
                last = e
            if i + 1 < attempts:
                sleep(min(0.1 * 2 ** i, 1.0))
        if rnd == 0 and ref == "FETCH_HEAD":
            try:
                # TLDR-1932b: unbounded, this refetch hung the 19:23 sprint
                # demand line past its 60s timeout with no output at all
                # (a lane's identical fetch measured 14s; cap at 15s --
                # SPRINT-2041, was 25 -- then round 2 retries rev-parse
                # and the failure is reported).
                run(["git", "-C", REPO, "fetch", "-q", "--depth", "1500",
                     "origin", "muse/sz-jobs"],
                    capture_output=True, text=True, check=True, timeout=15)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                pass  # lock held by the concurrent fetch; round 2 retries
        else:
            break
    raise last


def is_chain(type_id):
    # TLDR-0123c: UNIT-PDF is the composite parent of the PDF chain, minted
    # under the same 100-job demand (hadi_exception on UNIT-PDF-U6-*-R2), but
    # "UNIT-PDF" does not start with "PDF-", so the pair was invisible in
    # every funnel stage (minted/approved/held), not just ready.
    return type_id.startswith("PDF-") or type_id in ("UNIT-PDF", "OPS-LANE-WAKEUP", "OPS-LANE-RESPOND")


def field(fm, key):
    m = re.search(r"^%s:\s*(.*)$" % re.escape(key), fm, re.M)
    return m.group(1).strip().strip("'\"") if m else ""


def parse(text):
    """Return dict for one instance file's front matter, or None.

    TLDR-1932b: ~35 full-front-matter regex scans per file (field() per key
    plus findalls) cost ~30s over 1291 instances under load, so the sprint
    demand line timed out at 60s with no output. One line scan now collects
    everything with the old regexes' exact semantics (first ^key: line
    wins, value stripped of quotes; list blocks stop at the first non-list
    line; per-line regexes only on candidate lines). Equivalence-checked
    against the old parse on the whole local instance corpus."""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    fm = text[3:end] if end > 0 else text
    top, unit, aspect, minted_at = {}, "", "", ""
    side_chats, sc_matched = [], False
    outs, seen_blocks, block = set(), set(), None
    pdfs_dash, pdfs_indent, history, passes_raw, cur_pass = [], [], [], [], None
    for line in fm.splitlines():
        if not aspect and "aspect:" in line:
            _a = re.search(r"aspect: *([^;'\n]+)", line)
            if _a:
                aspect = _a.group(1).strip().lower()
        if line.startswith("- "):
            if block == "side_chats":
                sc_matched = True
                _t = line[2:].split()
                if len(_t) == 1:
                    side_chats.append(_t[0])
            elif block in ("target_files", "may_create_paths"):
                seen_blocks.add(block)
                _o = re.match(r"^- '?(plans/\S+?)'?\s*$", line)
                if _o:
                    outs.add(_o.group(1))
            cur_pass = None
            _p = re.match(r"^- pass: *(\d+)$", line) if line.startswith("- pass:") else None
            if _p:
                cur_pass = [int(_p.group(1)), []]
                passes_raw.append(cur_pass)
            if "minted" in line or "redo of" in line:
                if re.match(r"^- '?\S+.*(?:\bredo of\b|\bPLANNED->\S+\s+minted\b).*$", line):
                    history.append(line)
            if not minted_at and ("->PENDING" in line or "->HELD" in line or "PLANNED->" in line):
                _m = re.match(r"^- (\S+) \S+->PENDING|^- (\S+) \S+->HELD|^- (\S+) PLANNED->", line)
                if _m:
                    minted_at = next((g.strip("'\"") for g in _m.groups() if g), "")
            if ".pdf" in line:
                _f = re.match(r"^- (?:path: *)?'?(plans/\S+?\.pdf)", line)
                if _f:
                    pdfs_dash.append(_f.group(1))
        elif line.startswith("  "):
            block = None
            if cur_pass is not None:
                cur_pass[1].append(line)
            if line.startswith("  unit:") and not unit:
                _u = line[7:].split()
                unit = _u[0].strip("'\"") if _u else ""
            if line.startswith("  path:") and ".pdf" in line:
                _f = re.match(r"^  path: *'?(plans/\S+?\.pdf)", line)
                if _f:
                    pdfs_indent.append(_f.group(1))
        elif line and line[0] not in " -":
            block, cur_pass = None, None
            k, sep, v = line.partition(":")
            if sep and re.fullmatch(r"[A-Za-z0-9_-]+", k):
                if k not in top:
                    top[k] = v.strip().strip("'\"")
                if k in ("side_chats", "target_files", "may_create_paths") \
                        and not v.strip() and k not in seen_blocks:
                    block = k
                    if k != "side_chats":
                        seen_blocks.add(k)   # block form: inline value ignored, as before
        else:
            block, cur_pass = None, None
    d = {k: top.get(k, "") for k in ("instance_id", "type_id", "side", "run_kind", "lifecycle",
                                     "held_on", "claimed_by", "default_lane")}
    d["side_chats"] = side_chats if sc_matched else \
        ([top.get("side_chats", "").strip("[]")] if top.get("side_chats", "").strip("[]") else [])
    passes = []
    for _num, _blk_lines in passes_raw:
        if not _blk_lines:
            continue   # old regex required >=1 indented block line
        blk = "\n".join(_blk_lines) + "\n"
        side = re.search(r"^  side: *(\S+)", blk, re.M)
        ver = re.search(r"^  verdict: *(\S+)", blk, re.M)
        by = re.search(r"^  by: *(.+)$", blk, re.M)
        at = re.search(r"^  at: *(\S+)", blk, re.M)
        note = re.search(r"^  note: *(\S.*)$", blk, re.M)
        # TLDR-0133a: approval-deadline fallback passes (UNBLOCK-2210) carry
        # pass2_by_fallback: true; dropping it made critique_ok read a valid
        # same-side fallback pass3 as a self-pass (OPS-LANE-WAKEUP-ravi-R10
        # CLAIMABLE+pickable, demand ready 0). One gate, both readers (W4).
        fb = re.search(r"^  pass2_by_fallback: *(true|True)\s*$", blk, re.M)
        passes.append({"pass": _num,
                       "side": side.group(1).strip("'\"") if side else "",
                       "verdict": ver.group(1).strip("'\"").lower() if ver else "",
                       "by": by.group(1).strip().strip("'\"") if by else "",
                       "at": at.group(1).strip("'\"") if at else "",
                       "note": note.group(1).strip() if note else "",
                       "pass2_by_fallback": bool(fb),
                       "fixes": ["x"] if re.search(r"^  fixes:", blk, re.M) else None})
    d["passes"] = passes
    # A-987: redo_of + its history creation line ride into critique_ok, so
    # inherited pre-redo critique stamps count approved here exactly as
    # the picker gate counts them (not at all). One gate, both readers.
    d["redo_of"] = top.get("redo_of", "")
    d["history"] = history
    d["minted_by"] = top.get("minted_by", "").lower()
    d["input_sha"] = top.get("input_sha", "")
    d["unit"] = unit
    d["aspect"] = aspect
    pdfs = [top.get("pdf_file", "")] + pdfs_dash + pdfs_indent
    # A-456 (2026-12-17 16:44): pdf_file/deliverable path lines also name the
    # round's OWN output PDF (ASSEMBLE REG6 pdf_file, RAISE10 raise10 pdf),
    # which does not exist until the round runs. Counting it as a bad-font
    # input flagged 16 clean V44 ready rounds. Exclude outputs exactly as
    # mint_critique C6 does (target_files + may_create_paths). Block-form
    # outs were collected in the line scan; inline-list form here.
    for key in ("target_files", "may_create_paths"):
        if key not in seen_blocks:
            v = top.get(key, "")
            if v.startswith("["):
                outs.update(re.findall(r"plans/\S+?\.pdf", v))
    d["pdfs"] = [x for x in dict.fromkeys(pdfs) if x.endswith(".pdf") and x not in outs]
    d["expected_verdict"] = top.get("expected_verdict", "").upper()
    d["expected_verdict_reason"] = top.get("expected_verdict_reason", "")
    # TLDR-0312h: YAML-quoted history lines ('2026-... PLANNED->PENDING')
    # captured the leading quote, so minted_at < since string-wise and the
    # instance vanished from demand (PDF-SEG-DRAFT-U4S1-noema-CAL2 BLOCKED
    # minted 21:34Z counted nowhere). Strip quotes like field() does.
    d["minted_at"] = minted_at
    d["prose_hold"] = bool(re.search(r"HELD after critique|HELD next on|not claimable", fm, re.I))  # A-1555
    return d


sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mint_critique import self_pass_reason, font_violations, critique_ok   # GATE4-1415 + W4: one fake-pass rule, one V44 font rule, one critique gate


def approved(d):
    """W4 reconcile (Hadi 16:06 capacity): approved == the picker's critique
    gate (mint_critique.critique_ok, the rule lane_wake.pickable_state
    applies) on the same marks, in file order. The old local rule sorted by
    pass number and needed only ANY genuine other-side pass, so a round
    with pass 2/3 recorded but no pass 1 (LEGIBILITY CAL9 shape) counted
    ready while the picker refused it; empty notes / fixed-without-fixes /
    a second minting-side pass >=2 also counted. One gate, both readers."""
    return critique_ok({"run_kind": d.get("run_kind") or "test",
                        "minted_by": d.get("minted_by") or d.get("side"),
                        "redo_of": d.get("redo_of") or "",
                        "history": d.get("history") or [],
                        "critique": d["passes"]})


def has_self_pass(d):
    """True when a pass >=2 is a GATE4 self-pass (same stream / <60 s / side mislabel)."""
    ps = d["passes"]
    return any(p["pass"] >= 2 and self_pass_reason(ps[:i], p) for i, p in enumerate(ps))


def dup_key(d):
    """Exact duplicate = same type + unit + input sha + aspect on one side (approver3 note2 #3)."""
    return (d["type_id"], d.get("unit", ""), d.get("input_sha", ""), d.get("aspect", ""), d["side"])


def round_key(iid, side):
    return iid.replace("-%s-" % side, "-*-", 1)


# Duplicate-group representative priority (TLDR-1000L, repeat_warn pickup
# ready 0/0 running 0/0 x2): minted counts once per dup_key (GATE4-1415),
# but the funnel stage is the LIVE copy, never the earliest. First-copy-wins
# hid PDF-FRESH-CHECK-U6-*-R49 (CLAIMABLE+approved, then CLAIMED/SUBMITTED)
# behind its flawed PENDING R47/R48 predecessors, so ready/running read 0/0
# while the picker had already handed R49 to TestB/Noema. Live/blocked
# stages outrank PENDING, which outranks DONE, which outranks REJECTED:
# a BLOCKED copy stays held even beside a DONE duplicate (U12-noema-R101),
# and a REJECTED->DONE remint still counts done.
DUP_STAGE_RANK = {"CLAIMED": 70, "SUBMITTED": 60, "IN_REVIEW": 60,
                  "CLAIMABLE": 50, "HELD": 40, "BLOCKED": 40, "ESCALATED": 40,
                  "PENDING": 30, "DONE": 20, "REJECTED": 10}

# A-1558 (2026-12-19 21:02): demand read fresh git only, so three rounds the
# lanes had already claimed (20:44/20:48/20:54 EST) and submitted (by 20:58)
# still read CLAIMABLE at 21:02 -- their lifecycle writes landed in the 21:07
# batch. "2 ready, 0 running" was landing lag, not an unpicked queue, and it
# filed a false lane ask. The picker works on the local tree, so a git-
# CLAIMABLE round whose local instance file is already CLAIMED/SUBMITTED/
# IN_REVIEW/DONE with a claimer counts at that real stage; the audit line
# names the landing-lag count so the lag itself stays visible, never hidden.
LOCAL_AHEAD_STAGES = {"CLAIMED", "SUBMITTED", "IN_REVIEW", "DONE"}


def apply_local_ahead(insts, local_dir=None):
    """Replace git-CLAIMABLE copies with their local-ahead stage. Returns
    (insts, n_ahead). local_dir defaults to plans/job_instances beside this
    script; SZ_DEMAND_LOCAL_INSTANCES overrides (empty/none disables)."""
    if local_dir is None:
        local_dir = os.environ.get("SZ_DEMAND_LOCAL_INSTANCES")
        if local_dir is None:
            local_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "..", "..", "job_instances")
    if not local_dir or local_dir.lower() == "none" or not os.path.isdir(local_dir):
        return insts, 0
    out, ahead = [], 0
    for d in insts:
        iid = d.get("instance_id") or ""
        if d.get("lifecycle") == "CLAIMABLE" and re.fullmatch(r"[A-Za-z0-9_.-]+", iid):
            try:
                with open(os.path.join(local_dir, iid + ".md"),
                          encoding="utf-8", errors="replace") as f:
                    loc = parse(f.read(65536))
            except OSError:
                loc = None
            if loc and loc.get("lifecycle") in LOCAL_AHEAD_STAGES \
                    and loc.get("claimed_by"):
                d = dict(d, lifecycle=loc["lifecycle"],
                         claimed_by=loc["claimed_by"], local_ahead=True)
                ahead += 1
        out.append(d)
    return out, ahead


def count(insts, since, fonts_of=None):
    """fonts_of(path) -> font list | None (unreadable); None = no font check (selftest/offline)."""
    sides = {"ravi": {}, "noema": {}}
    keys = {"ravi": set(), "noema": set()}
    eligible = []
    for d in sorted(insts, key=lambda x: (x.get("minted_at") or "", x.get("instance_id") or "")):
        if d["run_kind"] != "test" or not is_chain(d["type_id"]) or d["side"] not in sides:
            continue
        if d["lifecycle"] in DEAD:
            continue
        if since and d["minted_at"] and d["minted_at"] < since:
            continue
        if since and not d["minted_at"]:
            continue
        eligible.append(d)
    reps, dup_extra = {}, {}
    for d in eligible:
        if not d.get("input_sha"):
            continue
        k = dup_key(d)
        cur = reps.get(k)
        if cur is None:
            reps[k] = d
        else:
            dup_extra[d["side"]] = dup_extra.get(d["side"], 0) + 1
            rank = lambda x: (DUP_STAGE_RANK.get(x["lifecycle"], 30),
                              x.get("minted_at") or "", x.get("instance_id") or "")
            if rank(d) > rank(cur):
                reps[k] = d
    for side, n in dup_extra.items():
        sides[side]["duplicates"] = n
    rep_ids = {id(d) for d in reps.values()}
    for d in eligible:
        if d.get("input_sha") and id(d) not in rep_ids:
            continue   # GATE4-1415: one round minted twice counts once
        s = sides[d["side"]]
        lc = d["lifecycle"]
        s["minted"] = s.get("minted", 0) + 1
        ap = approved(d)
        if ap:
            s["approved"] = s.get("approved", 0) + 1
        stage = ("claimable" if lc == "CLAIMABLE" else "running" if lc == "CLAIMED"
                 else "submitted" if lc in SUBM else "done" if lc == "DONE"
                 else "held" if lc in HELD else "rejected" if lc == "REJECTED" else "pending")
        if stage == "claimable" and d.get("prose_hold"):  # A-1555: picker refuses prose holds
            stage = "held"
        if stage == "claimable" and (d.get("held_on") or d.get("claimed_by")):
            # W4: pickable_state refuses held_on/claimed_by CLAIMABLE rows;
            # counting them ready contradicted the picker the same way.
            stage = "pending"
        if stage == "claimable":
            # TLDR-0123c: pickable_state does not check lane role. A lead-only
            # instance (default_lane/side_chats = lead; lanes.<side>.yaml maps
            # lead->[main], main never consumes lane work, and lane_wake's
            # idle/other-side fallbacks refuse lead/main by design) is main's
            # queue, never a lane's ready-to-pick. UNIT-PDF-U6-ravi-R2 sat
            # CLAIMABLE+approved with ready 0 and no funnel stage named why.
            _names = {d.get("default_lane")} | set(d.get("side_chats") or [])
            _names.discard("")
            _names.discard(None)
            if _names and _names <= {"lead", "main"}:
                stage = "pending"
        if stage == "claimable" and fonts_of is not None:
            # GATE4-1415 audit subcount only: picker offers a bad-font round
            # (mint gate should have refused it), so ready stays pickable-
            # exact and bad_font names the subset to remint.
            # A-456: only a PRESENT pinned input PDF embedding a non-V44 font
            # counts. fonts_of None = absent/unreadable (C1/mint-gate
            # fail-closed owns it), never a font verdict; a declared
            # honest-fail LEGIBILITY round (D31) is exempt, as in
            # mint_input_gate (c) / mint_critique C6.
            honest = (d["type_id"] == "PDF-LEGIBILITY"
                      and d.get("expected_verdict") == "FAIL"
                      and d.get("expected_verdict_reason"))
            if not honest:
                for pp in d.get("pdfs") or []:
                    fl = fonts_of(pp)
                    if fl is not None and font_violations(fl):
                        s["bad_font"] = s.get("bad_font", 0) + 1
                        break
        if stage == "claimable" and not ap:
            # DEMANDREADY: CLAIMABLE in the file is not pickable without a genuine
            # other-side pass -- lane_wake.pickable_state refuses it (critique gate).
            # It is not ready yet; subcount the self-pass ones for the audit line.
            stage = "pending"
            if has_self_pass(d):
                s["self_pass_refused"] = s.get("self_pass_refused", 0) + 1
        s[stage] = s.get(stage, 0) + 1
        if d.get("local_ahead"):  # A-1558: git CLAIMABLE, lane already claimed locally
            s["local_ahead"] = s.get("local_ahead", 0) + 1
        keys[d["side"]].add(round_key(d["instance_id"], d["side"]))
    pairs = len(keys["ravi"] & keys["noema"])
    one_sided = len(keys["ravi"] ^ keys["noema"])
    return sides, pairs, one_sided


def _cache_load(path=None):
    try:
        c = json.load(open(path or CACHE_PATH))
        return {"inst": c.get("inst", {}), "fonts": c.get("fonts", {})}
    except Exception:
        return {"inst": {}, "fonts": {}}


def _cache_save(cache, keep_inst=None, path=None):
    """Atomic save; prune instance entries to the current tree's shas."""
    path = path or CACHE_PATH
    if keep_inst is not None:
        # prune in place: _load_paths holds a reference to cache["inst"] and
        # keeps updating it between chunk saves; rebinding here froze the
        # saved cache at the first chunk (512/2622 after 4 runs, SPRINT-2041)
        for k in [k for k in cache["inst"] if k not in keep_inst]:
            del cache["inst"][k]
    try:
        tmp = path + ".tmp%d" % os.getpid()
        with open(tmp, "w") as f:
            json.dump(cache, f)
        os.replace(tmp, path)
    except OSError:
        pass   # cache is an accelerator; a failed save never fails the count


def _batch(shas, timeout, run=subprocess.run):
    """cat-file --batch for blob shas -> ({sha: parsed|None}, missing shas)."""
    inp = "".join("%s\n" % s for s in shas)
    out = run(["git", "-C", REPO, "cat-file", "--batch"], input=inp.encode(),
              capture_output=True, check=True, timeout=timeout).stdout
    got, missing, i, order = {}, [], 0, list(shas)
    while i < len(out):
        nl = out.index(b"\n", i)
        hdr = out[i:nl].split()
        want = order.pop(0) if order else "?"
        if len(hdr) < 3 or hdr[1] == b"missing":
            # TLDR-1932b: missing used to be skipped silently. In the
            # blob:none partial-clone mirror that turned a lazy-fetch
            # failure into a plausible-looking 0/100 minted (19:40/19:43,
            # stars ? from the same cause on the ledger blob).
            missing.append(want)
            i = nl + 1
            continue
        size = int(hdr[2])
        body = out[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        i = nl + 1 + size + 1
        got[hdr[0].decode()] = parse(body)
    return got, missing


def _load_paths(entries, cache=None, batch=_batch, sleep=time.sleep,
                deadline_s=BATCH_DEADLINE_S, clock=time.monotonic, save=_cache_save):
    """Parsed instances for [(path, blob_sha)], cache-first, chunked, bounded.

    Never a silent zero: persistent missing blobs or a blown deadline raise
    with progress named. Cache saves after each (sub-)chunk, so progress
    survives a timeout. On TimeoutExpired a chunk above BATCH_MIN_CHUNK
    splits in half instead of retrying whole; a small chunk retries once
    with a timeout no shorter than its first attempt; the first timeout
    grants one BATCH_GRACE_S deadline extension. The missing-blob retry
    goes through the same path, so no raw TimeoutExpired ever escapes
    (2026-12-20 00:58: residual-budget retry timed out at 8.9s)."""
    cache = _cache_load() if cache is None else cache
    inst_cache = cache.setdefault("inst", {})
    keep = {sha for _p, sha in entries}
    todo = [sha for _p, sha in entries if sha not in inst_cache]
    todo = list(dict.fromkeys(todo))
    state = {"t_end": clock() + deadline_s, "done": 0, "grace": False}

    def fetch(chunk):
        for attempt in (0, 1):
            left = state["t_end"] - clock()
            if left <= 1:
                raise RuntimeError(
                    "demand_stat: batch deadline %ds%s blown after %d/%d uncached "
                    "blobs (cache saved; rerun resumes) -- refusing a partial count"
                    % (deadline_s, "+%ds grace" % BATCH_GRACE_S if state["grace"] else "",
                       state["done"], len(todo)))
            if len(chunk) > BATCH_MIN_CHUNK:
                timeout = max(2, min(20, left, max(4, left / 3)))
            elif attempt == 0:
                timeout = max(2, min(20, left, max(4, left / 2)))
            else:
                timeout = max(2, min(20, left))
            try:
                got, missing = batch(chunk, timeout=timeout)
            except subprocess.TimeoutExpired:
                if not state["grace"]:
                    state["grace"] = True
                    state["t_end"] += BATCH_GRACE_S
                if len(chunk) > BATCH_MIN_CHUNK:
                    mid = len(chunk) // 2
                    got1, miss1 = fetch(chunk[:mid])
                    got2, miss2 = fetch(chunk[mid:])
                    got1.update(got2)
                    return got1, miss1 + miss2
                if attempt == 1:
                    raise RuntimeError(
                        "demand_stat: cat-file chunk of %d blobs timed out twice "
                        "(%d/%d uncached done, cache saved; rerun resumes)"
                        % (len(chunk), state["done"], len(todo)))
                sleep(1)
                continue
            except subprocess.CalledProcessError as e:
                raise RuntimeError(
                    "demand_stat: cat-file chunk of %d blobs failed (exit %s; "
                    "%d/%d uncached done, cache saved; rerun resumes)"
                    % (len(chunk), e.returncode, state["done"], len(todo)))
            if got:
                inst_cache.update(got)
                state["done"] += len(got)
                save(cache, keep_inst=keep)
            return got, missing

    for i in range(0, len(todo), BATCH_CHUNK):
        chunk = todo[i:i + BATCH_CHUNK]
        got, missing = fetch(chunk)
        if missing:
            left = state["t_end"] - clock()
            if left > 2:
                sleep(min(2, left - 2))
            got2, missing = fetch(missing)
            got.update(got2)
        if missing:
            raise RuntimeError(
                "demand_stat: %d/%d instance blobs missing (partial-clone "
                "lazy fetch failed, e.g. %s); refusing to print an undercount"
                % (len(missing), len(entries), missing[0][:12]))
        save(cache, keep_inst=keep)
    if todo:
        save(cache, keep_inst=keep)
    return [inst_cache[sha] for _p, sha in entries if inst_cache.get(sha)]


def load(ref):
    ls = subprocess.run(["git", "-C", REPO, "ls-tree", ref, PREFIX + "job_instances/"],
                        capture_output=True, text=True, check=True, timeout=15).stdout.splitlines()
    entries = []
    for line in ls:
        meta, _tab, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3 and path.endswith(".md"):
            entries.append((path, parts[2]))
    if not entries:
        raise RuntimeError("demand_stat: no instance files listed at %s under %sjob_instances/; "
                           "refusing to print 0/100" % (ref[:12], PREFIX))
    insts = _load_paths(entries)
    head = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%h %cI", ref],
                          capture_output=True, text=True, timeout=15).stdout.split()
    led = {}
    for _try in range(2):
        try:
            led = json.loads(subprocess.run(["git", "-C", REPO, "show",
                             ref + ":" + PREFIX + "job_types/_plan_jobs/star_ledger.json"],
                             capture_output=True, text=True, check=True, timeout=15).stdout)
            break
        except Exception:
            led = {}
            time.sleep(1)
    return insts, head, led


def git_fonts(ref):
    """fonts_of for PDFs pinned at ref: pdffonts on the blob, cached by blob
    sha in the same persistent cache (SPRINT-2041: per-run rev-parse +
    cat-file + pdffonts for every claimable PDF was the other unbounded
    tail). Absent -> None (fail closed, not cached: path may exist at a
    later ref)."""
    import tempfile
    cache = _cache_load()
    fonts_cache = cache.setdefault("fonts", {})
    path_cache = {}
    def fonts_of(path):
        if path in path_cache:
            return path_cache[path]
        gp = PREFIX + path[len("plans/"):] if path.startswith("plans/") else path
        try:
            sha = subprocess.run(["git", "-C", REPO, "rev-parse", "--verify", "-q", "%s:%s" % (ref, gp)],
                                 capture_output=True, text=True, timeout=5).stdout.strip()
        except subprocess.TimeoutExpired:
            sha = ""
        if not sha:
            path_cache[path] = None
            return None
        if sha not in fonts_cache:
            try:
                data = subprocess.run(["git", "-C", REPO, "cat-file", "blob", sha],
                                      capture_output=True, timeout=15).stdout
            except subprocess.TimeoutExpired:
                path_cache[path] = None
                return None
            with tempfile.NamedTemporaryFile(suffix=".pdf", dir=os.path.expanduser("~/workspace/scratch"), delete=False) as f:
                f.write(data); tmp = f.name
            try:
                out = subprocess.run(["pdffonts", tmp], capture_output=True, text=True, timeout=10)
                fonts_cache[sha] = None if out.returncode else sorted({l.split()[0].split("+")[-1] for l in out.stdout.splitlines()[2:] if l.strip()})
            except Exception:
                fonts_cache[sha] = None
            finally:
                os.unlink(tmp)
            _cache_save(cache)
        path_cache[path] = fonts_cache[sha]
        return fonts_cache[sha]
    return fonts_of


def line(sides, pairs, one_sided, stars, grad, led_age):
    def side(n, s):
        return ("%s %d minted · %d approved · %d ready to pick · %d running · %d waiting review · %d done · %d held · %d not ready yet · %d bad-font input · %d duplicates not counted"
                % (n, s.get("minted", 0), s.get("approved", 0), s.get("claimable", 0),
                   s.get("running", 0), s.get("submitted", 0), s.get("done", 0), s.get("held", 0),
                   s.get("pending", 0), s.get("bad_font", 0), s.get("duplicates", 0)))
    total = sum(s.get("minted", 0) for s in sides.values())
    return ("🎯 100 PDF jobs: %d/%d minted (%d pairs + %d one-sided)\n   %s\n   %s\n   ⭐ stars %s · graduated %s/101 (ledger %s old)"
            % (total, TARGET, pairs, one_sided, side("Ravi ", sides["ravi"]),
               side("Noema", sides["noema"]), stars, grad, led_age))


def selftest():
    def mk(iid, side, lc, passes, minted="2026-12-17T18:00:00+00:00", rk="test", t="PDF-LEGIBILITY"):
        crit = "".join("- pass: %d\n  by: %s\n  at: '2026-12-17T%02d:%02d:00+00:00'\n  verdict: %s\n  side: %s\n  note: checked\n%s"
                       % (p[0], (p[3] if len(p) > 3 else "%s-crit%d" % (p[1], p[0])), 18 + (p[4] if len(p) > 4 else 10 * p[0]) // 60, (p[4] if len(p) > 4 else 10 * p[0]) % 60, p[2], p[1],
                          "  pass2_by_fallback: true\n" if len(p) > 5 and p[5] else "") for p in passes)
        return ("---\ntype_id: %s\ninstance_id: %s\nlifecycle: %s\nside: %s\nrun_kind: %s\ncritique:\n%shistory:\n- %s PLANNED->PENDING minted\n---\n"
                % (t, iid, lc, side, rk, crit, minted))
    docs = [
        mk("PDF-LEGIBILITY-U8-ravi-R16", "ravi", "CLAIMABLE", [(1, "ravi", "clean"), (2, "noema", "clean")]),
        mk("PDF-LEGIBILITY-U8-noema-R16", "noema", "CLAIMED", [(1, "noema", "clean"), (2, "ravi", "clean")]),
        mk("PDF-LEGIBILITY-U9-ravi-R20", "ravi", "PENDING", [(1, "ravi", "clean"), (2, "ravi", "clean")]),  # same-side pass 2: not approved
        mk("PDF-FRESH-CHECK-U9-ravi-R13", "ravi", "HELD", [(1, "ravi", "clean"), (2, "noema", "flagged")]),  # newest flagged
        mk("PDF-FRESH-CHECK-U9-noema-R13", "noema", "INVALIDATED", []),  # dead: not counted
        mk("PDF-SEGMENT-U10-ravi-REG9", "ravi", "DONE", [], rk="production"),  # production: not counted
        mk("PDF-LEGIBILITY-U1-ravi-R1", "ravi", "DONE", [], minted="2026-12-16T10:00:00+00:00"),  # before demand
        mk("ASSET-PLAN-U1-ravi-R1", "ravi", "DONE", [], t="ASSET-PLAN"),  # not PDF chain
    ]
    insts = [parse(x) for x in docs]
    sides, pairs, one = count(insts, DEFAULT_SINCE)
    exp = ({"minted": 3, "approved": 1, "claimable": 1, "pending": 1, "held": 1}, {"minted": 1, "approved": 1, "running": 1})
    ok = sides["ravi"] == exp[0] and sides["noema"] == exp[1] and pairs == 1 and one == 2
    print("selftest base", "PASS" if ok else "FAIL", sides, pairs, one)
    # GATE4-1415 plants, both ways
    def mk2(iid, side, lc, passes, extra="", t="PDF-LEGIBILITY"):
        return mk(iid, side, lc, passes, t=t).replace("run_kind: test\n", "run_kind: test\nminted_by: %s\n%s" % (side, extra))
    g = [parse(mk2("PDF-FRESH-CHECK-U12-noema-R53", "noema", "CLAIMABLE",
                   [(1, "noema", "clean", "mintapprove-next1350", 10), (2, "ravi", "clean", "mintapprove-next1350-p2", 10)])),   # same stream -p2
         parse(mk2("PDF-FRESH-CHECK-U12-noema-R54", "noema", "CLAIMABLE",
                   [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "Ravi-APPR3", 10)])),                             # same second
         parse(mk2("PDF-FRESH-CHECK-U12-noema-R55", "noema", "CLAIMABLE",
                   [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "noema-q", 30)])),                                # by names noema, labelled ravi
         parse(mk2("PDF-FRESH-CHECK-U12-noema-R56", "noema", "CLAIMABLE",
                   [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "Ravi-APPR3", 40)]))]                             # genuine
    ok2 = [approved(x) for x in g] == [False, False, False, True]
    print("selftest G4 fake-pass", "PASS" if ok2 else "FAIL", [approved(x) for x in g])
    sha = "input_sha: aaaa\n"
    du = [parse(mk2("PDF-LEGIBILITY-U12-noema-R40", "noema", "PENDING", [], sha + "objective: 'aspect: arrowhead visibility at 390px'\n")),
          parse(mk2("PDF-LEGIBILITY-U12-noema-R45", "noema", "PENDING", [], sha + "objective: 'aspect: arrowhead visibility at 390px'\n")),
          parse(mk2("PDF-LEGIBILITY-U12-noema-R46", "noema", "PENDING", [], sha + "objective: 'aspect: caption line breaks'\n"))]
    sd, _, _ = count(du, DEFAULT_SINCE)
    ok3 = sd["noema"].get("minted") == 2 and sd["noema"].get("duplicates") == 1
    print("selftest G4 duplicates", "PASS" if ok3 else "FAIL", sd["noema"])
    gp = [(1, "ravi", "clean", "mintx", 10), (2, "noema", "clean", "Noema-Q", 40)]  # genuine approval: font is the only variable
    bf = [parse(mk2("PDF-LEGIBILITY-U12-ravi-R27", "ravi", "CLAIMABLE", gp, "pdf_file: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf\n")),
          parse(mk2("PDF-LEGIBILITY-U12-ravi-R28", "ravi", "CLAIMABLE", gp, "pdf_file: plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG5/unit-12.pdf\n")),
          parse(mk2("PDF-LEGIBILITY-U12-ravi-R29", "ravi", "CLAIMABLE", gp, "pdf_file: plans/job_instances/GONE/unit-12.pdf\n")),
          # A-456 plants: ASSEMBLE pdf_file is its OWN output (absent until run);
          # RAISE10 deliverable path is its output; honest-fail LEGIBILITY exempt.
          parse(mk2("PDF-ASSEMBLE-U8-ravi-REG6", "ravi", "CLAIMABLE", gp,
                    "pdf_file: plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf\n"
                    "target_files:\n- plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf\n", t="PDF-ASSEMBLE")),
          parse(mk2("PDF-RAISE10-U10-ravi-R8", "ravi", "CLAIMABLE", gp,
                    "deliverables:\n- kind: pdf\n  path: plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf\n"
                    "may_create_paths:\n- plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf\n", t="PDF-RAISE10")),
          parse(mk2("PDF-LEGIBILITY-U12-ravi-R30", "ravi", "CLAIMABLE", gp,
                    "pdf_file: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf\n"
                    "expected_verdict: FAIL\nexpected_verdict_reason: D31 typed-sans measurement\n"))]
    fo = {"plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf": ["Helvetica", "Helvetica-Bold"],
          "plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG5/unit-12.pdf": ["PatrickHand-Regular"],
          # outputs stubbed Helvetica: only output-exclusion keeps them uncounted
          "plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf": ["Helvetica"],
          "plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf": ["Helvetica"]}
    sb, _, _ = count(bf, DEFAULT_SINCE, fonts_of=fo.get)
    # W4: bad-font is a ready subset, picker offers it. A-456: only R27 (present
    # Helvetica input) counts; absent GONE, own outputs, honest-fail do not.
    ok4 = sb["ravi"].get("claimable") == 6 and sb["ravi"].get("bad_font") == 1
    print("selftest G4 bad-font not ready", "PASS" if ok4 else "FAIL", sb["ravi"])
    # DEMANDREADY plants, both ways: self-pass CLAIMABLE is NOT ready (picker refuses it),
    # genuine-pass CLAIMABLE IS ready; same-side/no pass CLAIMABLE is not ready either.
    sg, _, _ = count(g, DEFAULT_SINCE)
    h = [parse(mk2("PDF-FRESH-CHECK-U9-ravi-R30", "ravi", "CLAIMABLE",
                   [(1, "ravi", "clean"), (2, "ravi", "clean")])),          # same-side pass 2
         parse(mk2("PDF-FRESH-CHECK-U9-ravi-R31", "ravi", "CLAIMABLE", []))]  # no passes
    sh, _, _ = count(h, DEFAULT_SINCE)
    ok5 = (sg["noema"].get("claimable") == 1 and sg["noema"].get("pending") == 3
           and sg["noema"].get("self_pass_refused") == 3 and sg["noema"].get("approved") == 1
           and sh["ravi"].get("claimable", 0) == 0 and sh["ravi"].get("pending") == 2
           and sh["ravi"].get("self_pass_refused", 0) == 0)
    print("selftest DEMANDREADY ready=genuine", "PASS" if ok5 else "FAIL", sg["noema"], sh["ravi"])
    ph = [parse(mk2("PDF-LEGIBILITY-U9-ravi-R59", "ravi", "CLAIMABLE", gp,
                    "objective: 'x. HELD after critique: U9 paused'\n"))]
    sph, _, _ = count(ph, DEFAULT_SINCE)
    print("selftest A-1555 prose-hold not ready", "PASS" if sph["ravi"].get("claimable",0)==0 and sph["ravi"].get("held")==1 else "FAIL", sph["ravi"])
    # W4 reconcile plants: ready == pickable_state. No pass 1 (CAL9 shape),
    # held_on set, claimed_by set: none ready. Late pass 1 appended after a
    # clean non-minting pass 3: ready (file order, critique_ok).
    w4 = [parse(mk2("PDF-LEGIBILITY-U1-ravi-CAL9", "ravi", "CLAIMABLE",
                    [(2, "noema", "flagged", "approve-half", 20), (3, "noema", "clean", "noema-pipe", 40)])),
          parse(mk2("PDF-LEGIBILITY-U2-ravi-R1", "ravi", "CLAIMABLE", gp, "held_on: PDF-ASSEMBLE-U2\n")),
          parse(mk2("PDF-LEGIBILITY-U3-ravi-R1", "ravi", "CLAIMABLE", gp, "claimed_by: Context-0001\n")),
          parse(mk2("PDF-LEGIBILITY-U4-ravi-CAL9", "ravi", "CLAIMABLE",
                    [(2, "noema", "flagged", "approve-half", 20), (3, "noema", "clean", "noema-pipe", 40),
                     (1, "ravi", "clean", "ravi-W4", 50)]))]
    # mk() emits no note: lines; critique_ok requires a note per pass, so
    # plant notes the way real mints carry them.
    for d in w4:
        for p in d["passes"]:
            p["note"] = "checked"
    sw, _, _ = count(w4, DEFAULT_SINCE)
    ok6 = sw["ravi"].get("claimable", 0) == 1 and sw["ravi"].get("pending") == 3
    print("selftest W4 ready=pickable", "PASS" if ok6 else "FAIL", sw["ravi"])
    # BACKLOG-W13 pin_ref plants: rev-parse failing mid-FETCH_HEAD-rewrite
    # then succeeding returns the sha; persistent failure raises after 5.
    class _R:  # subprocess.run result stand-in
        def __init__(self, out): self.stdout = out
    calls, sleeps = [], []
    def flaky(cmd, **kw):
        calls.append(cmd)
        if len(calls) < 3:
            raise subprocess.CalledProcessError(128, cmd)
        return _R("abc123\n")
    ok7 = pin_ref("FETCH_HEAD", run=flaky, sleep=sleeps.append) == "abc123" \
        and len(calls) == 3 and sleeps == [0.1, 0.2]
    calls.clear(); sleeps.clear()
    def dead(cmd, **kw):
        calls.append(cmd)
        raise subprocess.CalledProcessError(128, cmd)
    try:
        pin_ref("FETCH_HEAD", run=dead, sleep=sleeps.append); ok7 = False
    except subprocess.CalledProcessError:
        # TLDR-1249g: 5 parse + 1 refetch + 5 parse, then raise
        ok7 = ok7 and len(calls) == 11 and len(sleeps) == 8 \
            and "fetch" in calls[5]
    # TLDR-1249g plant: FETCH_HEAD unreadable through round 1 (concurrent
    # fetch outlasts 1.5s backoff), own refetch lands, round 2 reads sha
    calls.clear(); sleeps.clear(); state = {"fetched": False}
    def needs_fetch(cmd, **kw):
        calls.append(cmd)
        if "fetch" in cmd:
            state["fetched"] = True; return _R("")
        if not state["fetched"]:
            raise subprocess.CalledProcessError(128, cmd)
        return _R("def456\n")
    ok7 = ok7 and pin_ref("FETCH_HEAD", run=needs_fetch,
                          sleep=sleeps.append) == "def456" \
        and len(calls) == 7
    print("selftest pin_ref retry+refetch", "PASS" if ok7 else "FAIL", len(calls), sleeps)
    # held-clear 00:05 plants: REJECTED is terminal (successor carries work),
    # never held; HELD/BLOCKED/ESCALATED still held.
    rj = [parse(mk2("PDF-FRESH-CHECK-U10-noema-R14", "noema", "REJECTED", [])),
          parse(mk2("PDF-FRESH-CHECK-U14-noema-R100", "noema", "BLOCKED", [])),
          parse(mk2("PDF-FINAL100-U6-noema-R10", "noema", "ESCALATED", []))]
    sr, _, _ = count(rj, DEFAULT_SINCE)
    ok8 = sr["noema"].get("held") == 2 and sr["noema"].get("rejected") == 1 and sr["noema"].get("minted") == 3
    print("selftest REJECTED not held", "PASS" if ok8 else "FAIL", sr["noema"])
    # TLDR-0123c plants, both ways: UNIT-PDF is PDF-chain (counted minted/
    # approved) but a lead-only CLAIMABLE copy is main's queue, not lane
    # ready-to-pick; the same type naming a builder lane IS ready, proving
    # the demotion is the lane role, not the type.
    up = [parse(mk2("UNIT-PDF-U6-ravi-R2", "ravi", "CLAIMABLE", gp,
                    "default_lane: lead\nside_chats:\n- lead\n", t="UNIT-PDF")),
          parse(mk2("UNIT-PDF-U7-ravi-R2", "ravi", "CLAIMABLE", gp,
                    "default_lane: builder\nside_chats:\n- builder\n", t="UNIT-PDF")),
          parse(mk2("UNIT-PDF-U6-noema-R2", "noema", "HELD",
                    [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "Ravi-Q", 40)],
                    "default_lane: lead\nside_chats:\n- lead\n", t="UNIT-PDF"))]
    su, pu, _ou = count(up, DEFAULT_SINCE)
    ok9 = (su["ravi"].get("minted") == 2 and su["ravi"].get("approved") == 2
           and su["ravi"].get("claimable") == 1 and su["ravi"].get("pending") == 1
           and su["noema"].get("minted") == 1 and su["noema"].get("held") == 1 and pu == 1)
    print("selftest UNIT-PDF lead-not-ready", "PASS" if ok9 else "FAIL", su, pu)
    # TLDR-0133a plants, both ways: same-side fallback pass3 >=30m after the
    # flagged pass2 counts ready ONLY with pass2_by_fallback: true parsed
    # (OPS-LANE-WAKEUP-ravi-R10 shape); unflagged identical shape stays pending.
    fbshape = [(1, "ravi", "clean", "ravi-mint-0021", 0), (2, "ravi", "flagged", "Production", 35, True),
               (3, "ravi", "clean", "Context", 70, True)]
    sfb, _, _ = count([parse(mk2("OPS-LANE-WAKEUP-ravi-R10", "ravi", "CLAIMABLE", fbshape, t="OPS-LANE-WAKEUP")),
                       parse(mk2("OPS-LANE-WAKEUP-ravi-R11", "ravi", "CLAIMABLE",
                                 [(a, b, c, d, e) for a, b, c, d, e, *_ in fbshape], t="OPS-LANE-WAKEUP"))], DEFAULT_SINCE)
    ok10 = sfb["ravi"].get("claimable") == 1 and sfb["ravi"].get("pending") == 1 and sfb["ravi"].get("approved") == 1
    print("selftest fallback-pass ready", "PASS" if ok10 else "FAIL", sfb["ravi"])
    # A-987 plant: redo inheriting pre-redo pass1/pass2 (REG11-R shape) is
    # neither approved nor ready here, exactly as the picker gate reads it;
    # the same stamps on the original (no redo_of) stay approved.
    _redo987 = parse(mk2("PDF-PANEL-IMAGE-U6-ravi-REG11-R", "ravi", "CLAIMABLE",
                         [(1, "ravi", "clean", "sprint-mint-1346", 10),
                          (2, "noema", "clean", "noema-pipe", 20)],
                         "redo_of: PDF-PANEL-IMAGE-U6-ravi-REG11\n", t="PDF-PANEL-IMAGE")
                     .replace("- 2026-12-17T18:00:00+00:00 PLANNED->PENDING minted",
                              "- 2026-12-17T19:00:00+00:00 PLANNED->PENDING redo of PDF-PANEL-IMAGE-U6-ravi-REG11"))
    _orig987 = parse(mk2("PDF-PANEL-IMAGE-U6-ravi-REG11", "ravi", "CLAIMABLE",
                         [(1, "ravi", "clean", "sprint-mint-1346", 10),
                          (2, "noema", "clean", "noema-pipe", 20)], t="PDF-PANEL-IMAGE"))
    # REG13 remint lineage: redo_of + normal minted history + fresh passes
    # after the mint is approved/ready, exactly as the picker gate reads it.
    _remint987 = parse(mk2("PDF-PANEL-IMAGE-U6-ravi-REG13", "ravi", "CLAIMABLE",
                         [(1, "ravi", "clean", "sprint1642-mint", 10),
                          (2, "noema", "clean", "noema-antistall-1739", 20)],
                         "redo_of: PDF-PANEL-IMAGE-U6-ravi-REG12\n", t="PDF-PANEL-IMAGE"))
    ok987 = not approved(_redo987) and approved(_orig987) and approved(_remint987)
    print("selftest A-987 inherited redo not approved", "PASS" if ok987 else "FAIL",
          approved(_redo987), approved(_orig987))
    # TLDR-0312h plant: quoted history mint line counts (CAL2 BLOCKED shape);
    # quoted pre-demand mint still excluded.
    qd = [parse(mk("PDF-SEG-DRAFT-U4S1-noema-CAL2", "noema", "BLOCKED", gp, t="PDF-SEG-DRAFT")
                .replace("- 2026-12-17T18:00:00+00:00 PLANNED->PENDING",
                         "- '2026-12-17T21:34:59+00:00 PLANNED->PENDING minted'")),
          parse(mk("PDF-SEG-DRAFT-U4S1-noema-CAL1", "noema", "BLOCKED", gp, t="PDF-SEG-DRAFT")
                .replace("- 2026-12-17T18:00:00+00:00 PLANNED->PENDING",
                         "- '2026-12-17T07:34:59+00:00 PLANNED->PENDING minted'"))]
    sq, _, _ = count(qd, DEFAULT_SINCE)
    ok11 = sq["noema"].get("minted") == 1 and sq["noema"].get("held") == 1
    print("selftest quoted-mint counted", "PASS" if ok11 else "FAIL", sq["noema"])
    # TLDR-1000L plants: duplicate group stage = live copy, minted once.
    # (a) PENDING flagged predecessor + CLAIMED approved successor (U6 R48->R49
    # shape): running 1, pending 0 -- first-copy-wins read ready/running 0/0.
    # (b) BLOCKED beside DONE duplicate (U12-noema-R101 shape): held stays.
    # (c) REJECTED -> DONE remint: done counts, as before.
    _np = [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "Ravi-Q", 40)]
    _asp = "input_sha: bbbb\nobjective: 'aspect: live copy wins'\n"
    _asp2 = "input_sha: cccc\nobjective: 'aspect: blocked stays held'\n"
    _asp3 = "input_sha: dddd\nobjective: 'aspect: rejected remint done'\n"
    dl = [parse(mk2("PDF-FRESH-CHECK-U6-ravi-R48", "ravi", "PENDING",
                    [(1, "ravi", "clean", "mintx", 10), (2, "noema", "flagged", "Noema-Q", 40)], _asp)),
          parse(mk2("PDF-FRESH-CHECK-U6-ravi-R49", "ravi", "CLAIMED", gp, _asp)),
          parse(mk2("PDF-FRESH-CHECK-U12-noema-R101", "noema", "BLOCKED", _np, _asp2)),
          parse(mk2("PDF-FRESH-CHECK-U12-noema-R29-R", "noema", "DONE", _np, _asp2)),
          parse(mk2("PDF-FRESH-CHECK-U13-noema-R19", "noema", "REJECTED", _np, _asp3)),
          parse(mk2("PDF-FRESH-CHECK-U13-noema-R25", "noema", "DONE", _np, _asp3))]
    sdl, _, _ = count(dl, DEFAULT_SINCE)
    ok12 = (sdl["ravi"] == {"duplicates": 1, "minted": 1, "approved": 1, "running": 1}
            and sdl["noema"] == {"duplicates": 2, "minted": 2, "approved": 2, "held": 1, "done": 1})
    print("selftest dup live-copy stage", "PASS" if ok12 else "FAIL", sdl)
    # TLDR-1932b plants: line-scan parse keeps field() semantics (first
    # top-level key wins, indented decoy ignored, nested unit captured);
    # pin_ref survives a fetch TimeoutExpired and reads the sha in round 2.
    _fast = parse("---\ninstance_id: X-ravi-R1\ntype_id: PDF-LEGIBILITY\nside: ravi\n"
                  "  side: noema\nside: noema\nrun_kind: test\nlifecycle: CLAIMABLE\n"
                  "scope:\n  unit: unit-08\nhistory:\n- 2026-12-17T18:00:00+00:00 PLANNED->PENDING minted\n---\n")
    ok13 = _fast["side"] == "ravi" and _fast["unit"] == "unit-08" \
        and _fast["minted_at"] == "2026-12-17T18:00:00+00:00"
    calls.clear(); sleeps.clear(); state = {"fetched": False}
    def fetch_times_out(cmd, **kw):
        calls.append(cmd)
        assert kw.get("timeout"), cmd   # every git call in pin_ref is bounded
        if "fetch" in cmd:
            state["fetched"] = True
            raise subprocess.TimeoutExpired(cmd, kw["timeout"])
        if not state["fetched"]:
            raise subprocess.CalledProcessError(128, cmd)
        return _R("abc999\n")
    ok13 = ok13 and pin_ref("FETCH_HEAD", run=fetch_times_out,
                            sleep=sleeps.append) == "abc999"
    # missing-blob plants: transient missing retries to full count;
    # persistent missing raises instead of printing 0/100.
    _calls = []
    def _flaky_batch(shas, timeout):
        _calls.append(list(shas))
        assert timeout and timeout <= 20, timeout   # every chunk bounded
        return ({s: {"instance_id": s} for s in shas if len(_calls) > 1 or s != "bbb"},
                ["bbb"] if len(_calls) == 1 else [])
    _ent = [("a.md", "aaa"), ("b.md", "bbb")]
    ok13 = ok13 and len(_load_paths(_ent, cache={"inst": {}, "fonts": {}},
                                    batch=_flaky_batch, sleep=lambda s: None,
                                    save=lambda c, keep_inst=None: None)) == 2
    try:
        _load_paths([("a.md", "aaa")], cache={"inst": {}, "fonts": {}},
                    batch=lambda shas, timeout: ({}, list(shas)),
                    sleep=lambda s: None, save=lambda c, keep_inst=None: None)
        ok13 = False
    except RuntimeError:
        pass
    # SPRINT-2041 plants: (a) warm cache = zero batch calls (the load-proof
    # path); (b) chunk TimeoutExpired once -> retry succeeds; (c) persistent
    # timeout -> bounded RuntimeError naming progress, cache save attempted;
    # (d) deadline blown mid-load -> raises, never a partial count.
    def _no_batch(shas, timeout):
        raise AssertionError("batch called on warm cache")
    ok13 = ok13 and len(_load_paths(_ent, cache={"inst": {"aaa": {"x": 1}, "bbb": {"x": 2}}, "fonts": {}},
                                    batch=_no_batch, sleep=lambda s: None,
                                    save=lambda c, keep_inst=None: None)) == 2
    _tc = []
    def _timeout_once(shas, timeout):
        _tc.append(1)
        if len(_tc) == 1:
            raise subprocess.TimeoutExpired("git cat-file", timeout)
        return ({s: {"instance_id": s} for s in shas}, [])
    ok13 = ok13 and len(_load_paths(_ent, cache={"inst": {}, "fonts": {}},
                                    batch=_timeout_once, sleep=lambda s: None,
                                    save=lambda c, keep_inst=None: None)) == 2
    _saves = []
    try:
        _load_paths(_ent, cache={"inst": {}, "fonts": {}},
                    batch=lambda shas, timeout: (_ for _ in ()).throw(
                        subprocess.TimeoutExpired("git cat-file", timeout)),
                    sleep=lambda s: None,
                    save=lambda c, keep_inst=None: _saves.append(1))
        ok13 = False
    except RuntimeError as _e:
        ok13 = ok13 and "timed out twice" in str(_e)
    _tick = [0.0]
    def _slow_batch(shas, timeout):
        _tick[0] += 30   # each chunk eats 30s of the 40s deadline
        return ({s: {"instance_id": s} for s in shas}, [])
    try:
        _load_paths([("p%d.md" % i, "sha%04d" % i) for i in range(BATCH_CHUNK * 3)],
                    cache={"inst": {}, "fonts": {}}, batch=_slow_batch,
                    sleep=lambda s: None, clock=lambda: _tick[0],
                    save=lambda c, keep_inst=None: _saves.append(1))
        ok13 = False
    except RuntimeError as _e:
        ok13 = ok13 and "deadline" in str(_e) and bool(_saves)
    # SPRINT-2041 plant: chunk saves prune in place -- after a multi-chunk
    # load every chunk is in the saved cache (rebinding froze it at chunk 1).
    _mc = {"inst": {"stale": {"x": 0}}, "fonts": {}}
    _saved = []
    _load_paths([("p%d.md" % i, "mc%04d" % i) for i in range(BATCH_CHUNK * 2 + 5)],
                cache=_mc,
                batch=lambda shas, timeout: ({s: {"instance_id": s} for s in shas}, []),
                sleep=lambda s: None,
                save=lambda c, keep_inst=None: (_cache_save(c, keep_inst=keep_inst,
                                                           path="/dev/null"),
                                               _saved.append(len(c["inst"]))))
    ok13 = ok13 and _saved[-1] == BATCH_CHUNK * 2 + 5 and "stale" not in _mc["inst"]
    print("selftest TLDR-1932b fast-parse+bounded-fetch+no-silent-zero", "PASS" if ok13 else "FAIL", _fast["side"], _fast["unit"])
    # 2026-12-20 00:58 plants: (a) a 128-blob chunk that times out whole
    # under load splits until sub-chunks succeed, all 128 cached, first
    # attempt capped at deadline/3 (old code: 20s then ~8.9s residual
    # retry, both whole-chunk, crash); (b) a small chunk needing an 18s
    # attempt still succeeds via the grace extension (the left/2 first-
    # attempt cap must not regress it); (c) a TimeoutExpired on the
    # missing-blob retry is retried, never raw (old code: unguarded batch
    # call there); (d) persistent timeout at every size raises a named
    # RuntimeError within deadline+grace, never a raw TimeoutExpired.
    _tick2, _timeouts = [0.0], []
    def _large_slow(shas, timeout):
        _timeouts.append(timeout)
        if len(shas) > 32:
            _tick2[0] += timeout
            raise subprocess.TimeoutExpired("git cat-file", timeout)
        _tick2[0] += 1
        return ({s: {"instance_id": s} for s in shas}, [])
    _big = [("p%d.md" % i, "big%04d" % i) for i in range(BATCH_CHUNK)]
    _big_cache = {"inst": {}, "fonts": {}}
    ok15 = len(_load_paths(_big, cache=_big_cache, batch=_large_slow,
                           sleep=lambda s: None, clock=lambda: _tick2[0],
                           save=lambda c, keep_inst=None: None)) == BATCH_CHUNK \
        and len(_big_cache["inst"]) == BATCH_CHUNK \
        and _timeouts[0] <= BATCH_DEADLINE_S / 3 + 0.01 and _tick2[0] <= BATCH_DEADLINE_S + BATCH_GRACE_S
    _tick3 = [0.0]
    def _needs_18(shas, timeout):
        if timeout < 18:
            _tick3[0] += timeout
            raise subprocess.TimeoutExpired("git cat-file", timeout)
        return ({s: {"instance_id": s} for s in shas}, [])
    ok15 = ok15 and len(_load_paths(_ent, cache={"inst": {}, "fonts": {}},
                                    batch=_needs_18, clock=lambda: _tick3[0],
                                    sleep=lambda s: _tick3.__setitem__(0, _tick3[0] + s),
                                    save=lambda c, keep_inst=None: None)) == 2
    _mcalls = []
    def _missing_times_out(shas, timeout):
        _mcalls.append(list(shas))
        if len(_mcalls) == 1:
            return ({"aaa": {"instance_id": "aaa"}}, ["bbb"])
        if len(_mcalls) == 2:
            raise subprocess.TimeoutExpired("git cat-file", timeout)
        return ({s: {"instance_id": s} for s in shas}, [])
    ok15 = ok15 and len(_load_paths(_ent, cache={"inst": {}, "fonts": {}},
                                    batch=_missing_times_out, sleep=lambda s: None,
                                    save=lambda c, keep_inst=None: None)) == 2
    _tick4, _timeouts4 = [0.0], []
    def _always_timeout(shas, timeout):
        _timeouts4.append(timeout)
        _tick4[0] += timeout
        raise subprocess.TimeoutExpired("git cat-file", timeout)
    try:
        _load_paths(_big, cache={"inst": {}, "fonts": {}}, batch=_always_timeout,
                    clock=lambda: _tick4[0],
                    sleep=lambda s: _tick4.__setitem__(0, _tick4[0] + s),
                    save=lambda c, keep_inst=None: None)
        ok15 = False
    except RuntimeError as _e:
        ok15 = ok15 and "timed out twice" in str(_e) \
            and _timeouts4[0] <= BATCH_DEADLINE_S / 3 + 0.01 \
            and _tick4[0] <= BATCH_DEADLINE_S + BATCH_GRACE_S + 1
    except subprocess.TimeoutExpired:
        ok15 = False   # raw timeout escaping is the 00:58 crash shape
    print("selftest timeout-split+grace+missing-retry", "PASS" if ok15 else "FAIL",
          "first_timeout=%.1f large_slow_t=%.1f persistent_t=%.1f" % (_timeouts[0], _tick2[0], _tick4[0]))
    # A-1558 plants, both ways: git CLAIMABLE + local IN_REVIEW with claimer
    # counts waiting-review (landing lag, not ready); git CLAIMABLE + local
    # still CLAIMABLE stays ready; local ahead without a claimer is not
    # trusted (a stray lifecycle edit must not hide ready work).
    import tempfile
    _la_dir = tempfile.mkdtemp(prefix="demand-local-ahead-", dir=os.path.expanduser("~/workspace/scratch"))
    for _iid, _lc, _by in (("PDF-SEG-CONTEXT-U12S3-ravi-REG62", "IN_REVIEW", "Production-2042"),
                           ("PDF-SEG-CONTEXT-U12S6-ravi-REG63", "CLAIMABLE", ""),
                           ("PDF-SEG-CONTEXT-U12S6-noema-REG63", "IN_REVIEW", "")):
        with open(os.path.join(_la_dir, _iid + ".md"), "w") as _f:
            _f.write(mk2(_iid, _iid.split("-")[-2], _lc, gp,
                         ("claimed_by: %s\n" % _by) if _by else "", t="PDF-SEG-CONTEXT"))
    _la_in = [parse(mk2("PDF-SEG-CONTEXT-U12S3-ravi-REG62", "ravi", "CLAIMABLE", gp, t="PDF-SEG-CONTEXT")),
              parse(mk2("PDF-SEG-CONTEXT-U12S6-ravi-REG63", "ravi", "CLAIMABLE", gp, t="PDF-SEG-CONTEXT")),
              parse(mk2("PDF-SEG-CONTEXT-U12S6-noema-REG63", "noema", "CLAIMABLE",
                        [(1, "noema", "clean", "mintx", 10), (2, "ravi", "clean", "Ravi-Q", 40)],
                        t="PDF-SEG-CONTEXT"))]
    _la_out, _la_n = apply_local_ahead(_la_in, local_dir=_la_dir)
    _sla, _, _ = count(_la_out, DEFAULT_SINCE)
    ok14 = (_la_n == 1 and _sla["ravi"].get("claimable") == 1
            and _sla["ravi"].get("submitted") == 1
            and _sla["ravi"].get("local_ahead") == 1
            and _sla["noema"].get("claimable") == 1
            and not _sla["noema"].get("local_ahead"))
    print("selftest A-1558 landing-lag local-ahead", "PASS" if ok14 else "FAIL", _la_n, _sla)
    ok = ok and ok2 and ok3 and ok4 and ok5 and ok6 and ok7 and ok8 and ok9 and ok10 and ok11 and ok12 and ok987 and ok13 and ok14 and ok15
    print("selftest", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    ref, since, js = "FETCH_HEAD", DEFAULT_SINCE, False
    i = 0
    while i < len(argv):
        if argv[i] == "--ref": ref = argv[i + 1]; i += 2; continue
        if argv[i] == "--since": since = argv[i + 1]; i += 2; continue
        if argv[i] == "--json": js = True; i += 1; continue
        print("unknown arg", argv[i]); return 2
    # GATE4-1415: FETCH_HEAD in the shared mirror is rewritten by other fetches mid-run (two reads of one
    # "FETCH_HEAD" gave 1069 vs 450 instances, 14:28) -- pin the ref to one sha before reading anything.
    ref = pin_ref(ref)   # BACKLOG-W13: retry mid-rewrite FETCH_HEAD reads
    insts, head, led = load(ref)
    insts, _ahead = apply_local_ahead(insts)  # A-1558 landing-lag guard
    sides, pairs, one = count(insts, since, fonts_of=git_fonts(ref))
    tot = led.get("totals", {})
    age = "?"
    if led.get("generated"):
        g = dt.datetime.fromisoformat(led["generated"])
        age = "%dm" % ((dt.datetime.now(dt.timezone.utc) - g).total_seconds() // 60)
    if js:
        print(json.dumps({"ref": head, "since": since, "sides": sides, "pairs": pairs, "one_sided": one,
                          "stars": tot.get("stars"), "graduated": tot.get("graduated"), "ledger_age": age}))
    else:
        print(line(sides, pairs, one, tot.get("stars", "?"), tot.get("graduated", "?"), age))
        # source line carries a sha: it belongs in the audit block, not Hadi's lines
        print("audit: demand_stat fresh git %s %s; test instances minted since %s; approved = mint_critique.critique_ok (the picker gate, file order); duplicates (type+unit+input+aspect) minted once, stage = live copy; ready to pick = lane_wake.pickable_state (CLAIMABLE, no held_on/claimed_by, critique gate) and not lead-only (lead = main's queue, no lane picks it; UNIT-PDF counted in minted/approved/held), bad-font = audit subset of ready, good-font CLAIMABLE refused for self-pass: ravi %d · noema %d (counted in not ready yet); landing-lag local-ahead (git CLAIMABLE, lane already claimed locally, counted at real stage): ravi %d · noema %d"
              % (head[0] if head else "?", head[1][11:16] if len(head) > 1 else "", since[11:16] + "Z",
                 sides["ravi"].get("self_pass_refused", 0), sides["noema"].get("self_pass_refused", 0),
                 sides["ravi"].get("local_ahead", 0), sides["noema"].get("local_ahead", 0)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
