#!/usr/bin/env python3
"""PIPELINE.md generator (Hadi 2026-12-16 04:10, r-981): three lists, always current.

TESTING      types in star rounds (star ledger, not graduated) + their live instances
GRADUATED    graduated types + every production instance minted/waiting/done
NEXT-TO-TEST catalog types with no instance yet, upstream layers first

Generated from job_instances/*.md front matter + star_ledger.json + catalog
type files. Never hand-edit PIPELINE.md; rerun this. A stale list is a defect:
--check refuses when the file on disk differs from a fresh generation
(timestamp line excluded).
"""
import json, os, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path: sys.path.insert(0, HERE)
import production_holds   # one reader for active production holds (fail-closed)
# upstream-first layer order: context/PDF before assets before assembly/render
GROUP_ORDER = ["ops", "pdf", "transcript", "audio", "visual", "asset",
               "structure", "json", "render", "review", "plan"]

def fm(path):
    d = {}
    try: text = open(path, encoding="utf-8", errors="replace").read()
    except OSError: return d
    if not text.startswith("---"): return d
    key = None
    for line in text.split("\n---", 1)[0].splitlines()[1:]:
        m = re.match(r"^([a-z_]+):\s*(.*?)\s*$", line)
        if m:
            key, v = m.group(1), m.group(2)
            # simple token lists (side_chats: ["builder"] in type files,
            # block "- builder" in instances) parse to a list; anything
            # richer stays the raw string this parser always returned
            if re.fullmatch(r"\[[A-Za-z0-9_, '\"]*\]", v):
                d[key] = [x.strip(" '\"") for x in v[1:-1].split(",") if x.strip()]
            elif v:
                # A-82: lifecycle is the authoritative state and one token;
                # a trailing YAML comment must not mint a phantom state
                # ("SUBMITTED # owed" counted as neither SUBMITTED nor DONE),
                # and done_at/status/history never override it.
                d[key] = v.split()[0].strip("'\"") if key == "lifecycle" \
                    else v.strip("'\"")
            else:
                d[key] = []
        elif key and isinstance(d.get(key), list):
            m = re.match(r"^-\s+(.*?)\s*$", line)
            if m: d[key].append(m.group(1).strip("'\""))
    return d

# WAKEUP rename (Hadi 2026-12-16 22:19-22:22, D61): legacy id -> current id.
# Identical predicate to star_ledger.catalog_denominator (A-112): one counting
# rule in both places -- counted = ASSIGNMENT row AND canonical cross-review,
# where a review filed under a legacy id counts for the renamed type, the
# renamed type counts once, and every other written file (incl. the kept
# legacy file) is an unlisted draft excluded from the star denominator.
LEGACY = {"OPS-LANE-TLDR": "OPS-LANE-WAKEUP"}

def canon_type(t):
    return LEGACY.get(t, t)

def catalog_phrase(counted_n, drafts):
    """Denominator rule (Ravi 2026-12-16, A-112): counted = ASSIGNMENT row AND
    canonical cross-review (legacy-id reviews canonicalised, see LEGACY);
    other written files are unlisted drafts."""
    phrase = f"{counted_n} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return phrase

def collect(plans=PLANS):
    inst = []
    idir = os.path.join(plans, "job_instances")
    for f in sorted(os.listdir(idir)) if os.path.isdir(idir) else []:
        if f.endswith(".md"):
            d = fm(os.path.join(idir, f)); d["_file"] = f; inst.append(d)
    ledger = {}
    try:
        doc = json.load(open(os.path.join(plans, "job_types", "_plan_jobs", "star_ledger.json")))
        ledger = {j["type"]: j for j in doc.get("jobs") or []}
    except Exception: pass
    catalog = {}
    tdir = os.path.join(plans, "job_types")
    for root, dirs, files in os.walk(tdir):
        dirs[:] = [d for d in dirs if not d.startswith("_")]
        for f in files:
            if f.endswith(".md") and f != "TEMPLATE.md":
                d = fm(os.path.join(root, f))
                # TEMPLATE.md's placeholder type_id (GROUP-NAME + inline
                # comment) leaked into NEXT-TO-TEST as a fake catalog type
                # (2026-12-16 12:00 manifesto); a real type_id is one token
                if d.get("type_id") and re.fullmatch(r"[A-Z][A-Z0-9-]*", d["type_id"]):
                    catalog[d["type_id"]] = d
    # Denominator rule (identical to star_ledger.catalog_denominator, A-112):
    # only ASSIGNMENT + canonical cross-review counts; TLDR-NOEMA (neither)
    # is an unlisted draft, never NEXT-TO-TEST.
    assigned = set()
    try:
        assigned = set(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9-]+)\s*\|",
                                  open(os.path.join(tdir, "ASSIGNMENT.md")).read(), re.M))
    except OSError:
        pass
    reviewed = set()
    rdir = os.path.join(tdir, "_reviews")
    for f in os.listdir(rdir) if os.path.isdir(rdir) else []:
        m = re.match(r"(.+)-(?:ravi|noema)-r\d+\.md$", f)
        if m: reviewed.add(m.group(1))
    reviewed |= {canon_type(r) for r in reviewed}  # WAKEUP rename: legacy-id reviews count for the renamed type
    counted = {t: d for t, d in catalog.items() if t in assigned and t in reviewed}
    drafts = sorted(set(catalog) - set(counted))
    # mint-on-claim next-input source: fills authored ahead, consumed at claim.
    # Keyed (type, side): a fill feeds only its own side's mint-ahead depth
    # (lane_wake refuses a fill whose side != its id side, and non-test
    # fills), so a side-less/pool/mismatched/non-test entry nets nothing.
    queue = Counter()
    minted_ids = {i.get("instance_id") for i in inst}
    try:
        for e in json.load(open(os.path.join(plans, "job_types", "_plan_jobs", "mint_queue.json")))["queue"]:
            fill = (e or {}).get("fill") or {}
            if not e.get("type"): continue
            # objquest83: a fill already minted at head is open depth, not
            # queued depth too -- counting both double-counts one job
            # [stale-fill-double-count] (live: 4 PDF-APPLY fills).
            if fill.get("instance_id") in minted_ids: continue
            # objquest87: production reservoir fills net no test depth, but
            # the pickup funnel must count them -- queued test-only hid
            # 40/98 reservoir fills from Hadi's stage line
            # [funnel-queued-test-only]. Special key: queued(t) never
            # matches it, so mint-ahead depth is unchanged.
            if (fill.get("run_kind") or "test") != "test":
                queue[("__reservoir_production__", "pool")] += 1; continue
            side = side_of(fill)
            id_side = side_of({"instance_id": fill.get("instance_id", "")})
            if side in ("ravi", "noema") and id_side in (None, side):
                queue[(e["type"], side)] += 1
    except Exception: pass
    holds = production_holds.load(os.path.join(plans, "job_types", "_plan_jobs",
                                               "production_holds.json"))
    return inst, ledger, counted, drafts, queue, holds

TEST_SLOTS = 3   # Hadi 2026-12-16 12:19: up to three non-TLDR types in testing at all times
REVIEW_DEADLINE_MIN = 30  # cross-review deadline; breach named RED (objquest79)
MINT_AHEAD = 2   # Hadi 2026-12-16 12:19: each minted >=2 rounds ahead
# MAIN-2021p (C147 mint-ahead / C110 lifecycle): a run SEALED or IN_REVIEW (own side chat
# reviewed, cross-review owed) is still in flight: it fills mint-ahead depth and the graduation
# cap, never claimable (pickable_lanes stays CLAIMABLE-only). Omitting it read Ravi FRESH-CHECK
# R3/R4 (IN_REVIEW) as depth 0/2 and demanded mints the backlog freeze refused. Same set as
# lane_wake.INFLIGHT_STATES and jobs.mint backlog freeze (+PENDING there).
OPEN_STATES = ("CLAIMABLE", "CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW", "HELD")
GAP_EVERY = 10   # Hadi 2026-12-16 12:40: every 10 graduated jobs, review for a missing type (0+ added)

def gap_due(n_grad, existing):
    """Highest multiple of GAP_EVERY reached with no GAP-<N>.md written; None if none due."""
    due = [m for m in range(GAP_EVERY, n_grad + 1, GAP_EVERY) if f"GAP-{m}.md" not in existing]
    return due[-1] if due else None

def gap_files(plans=PLANS):
    d = os.path.join(plans, "plan", "gap_reviews")
    return set(os.listdir(d)) if os.path.isdir(d) else set()

def is_lane_type(t, cat):
    """TLDR/lane types are uncapped (Hadi 12:19): OPS-LANE-*, *TLDR*, group tldr."""
    return t.startswith("OPS-LANE-") or "TLDR" in t or "WAKEUP" in t or cat.get("group") == "tldr"

# Per-lane claimable-ahead (sprint 2026-12-16 14:34/14:41): counting both
# sides together reported OK while the ravi builder lane sat empty (ravi
# builder CLAIMABLE 0 vs noema 7; Context picked none 14:29). A lane here is
# role x side, classified exactly as the picker classifies an instance:
# jobs.next_for matches side_chats + default_lane against the chat's name or
# any role lanes.<lead>.yaml gives it (types name roles only), and
# lane_wake.pick binds test rounds to their side while graduated production
# is one pool either side may claim (D28(a)); side-less passes neither.
LANES = [("ravi", "builder"), ("ravi", "reviewer"),
         ("noema", "builder"), ("noema", "reviewer")]
# lanes.ravi.yaml + lanes.noema.yaml role -> chats, inverted, for the rare
# instance naming a chat instead of a role
# A chat may hold several roles (TestB builder+reviewer since 2026-12-16
# 16:22 lane-map fix, n-2229): single-role map counted a TestB-named
# reviewer copy as builder-only, so claimable-ahead lied the same way.
CHAT_ROLE = {"Context": {"builder"}, "TestB": {"builder", "reviewer"},
             "Teamwork": {"builder"}, "Production": {"builder"},
             "Execute": {"builder"}, "Forward": {"builder"},
             "Reviews": {"reviewer"}}

def side_of(i):
    """lane_wake.side_of: explicit `side` (first token; fm keeps any trailing
    comment the YAML parser would drop), else -ravi-/-noema- in the id."""
    v = i.get("side")
    if isinstance(v, str) and v.split(): return v.split()[0]
    iid = i.get("instance_id", "") or ""
    for s in ("ravi", "noema"):
        if f"-{s}-" in iid or iid.endswith(f"-{s}"): return s
    return None

def roles_of(d):
    """Builder/reviewer roles an instance (or catalog type) names:
    side_chats + default_lane, chat names mapped through CHAT_ROLE."""
    names = d.get("side_chats") or []
    if isinstance(names, str): names = [names]
    names = list(names) + [d.get("default_lane")]
    out = set()
    for n in names:
        if isinstance(n, str) and n.split():
            n = n.split()[0]
            if n in ("builder", "reviewer"): out.add(n)
            elif n in CHAT_ROLE: out |= CHAT_ROLE[n]
    return out

def pickable_lanes(i):
    """{(side, role)} lanes that could claim this instance, picker rules:
    CLAIMABLE only; run_kind test|production (absent = test; a -PROD id
    without production is a refused mint fault); test side-bound, production
    pooled across both sides, side=pool both, side-less neither."""
    if i.get("lifecycle") != "CLAIMABLE": return set()
    rk = i.get("run_kind") or "test"
    if rk not in ("test", "production"): return set()
    if str(i.get("instance_id", "")).endswith("-PROD") and rk != "production":
        return set()
    side = side_of(i)
    if side == "pool" or (rk == "production" and side in ("ravi", "noema")):
        sides = ("ravi", "noema")
    elif side in ("ravi", "noema"):
        sides = (side,)
    else:
        return set()
    return {(s, r) for s in sides for r in roles_of(i)}

def unlocks(catalog):
    """{type: sorted [catalog types whose ready_when names it]} (C156).

    Computed from the catalog, never hand-set: a type unlocks the downstream
    types that wait on it. Naming means the type id as a whole token in
    ready_when — bounded by non-[A-Z0-9-] on both sides, so an instance
    id prefix (UP-U1-ravi-R1), a longer type id (UP-EXTRA), or a glued
    word never counts, and a type naming itself never counts.
    """
    out = {}
    for t in catalog:
        pat = re.compile(r"(?<![A-Z0-9-])" + re.escape(t) + r"(?![A-Z0-9-])")
        naming = []
        for other, d in catalog.items():
            if other == t: continue
            rw = d.get("ready_when") or ""
            if isinstance(rw, list): rw = " ".join(str(x) for x in rw)
            if pat.search(str(rw)): naming.append(other)
        out[t] = sorted(naming)
    return out

def load_parks(plans=PLANS):
    """Test-slot parks: types waiting on a named nonexistent input leave
    the 3 slots (2026-12-19 21:54 sprint, slots 6/3, 0 ready) and render
    under NEXT-TO-TEST with missing input + owner. A park row without
    missing_input/owner is ignored (never a silent slot exit)."""
    try:
        doc = json.load(open(os.path.join(plans, "job_types", "_plan_jobs",
                                          "test_parks.json")))
    except Exception:
        return {}
    parks = {}
    for row in doc.get("parks") or []:
        if row.get("type") and row.get("missing_input") and row.get("owner"):
            parks[row["type"]] = row
    return parks

def render(inst, ledger, catalog, now=None, gaps=None, drafts=(), queue=None, holds=(),
           coverage=None, parks=None):
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    by_type = defaultdict(list)
    for i in inst: by_type[i.get("type_id", "?")].append(i)
    states = Counter(i.get("lifecycle", "?") for i in inst)
    claimable = [i for i in inst if i.get("lifecycle") == "CLAIMABLE"]
    submitted = [i for i in inst if i.get("lifecycle") in ("SUBMITTED", "IN_REVIEW")]   # MAIN-1950r: IN_REVIEW = side chat reviewed, cross-review owed (C110)
    in_review = [i for i in inst if i.get("lifecycle") == "IN_REVIEW"]
    # A-249: both test sides always named, zero included. Omitting a
    # zero side ("Claimable now 21 (noema/test 21)", 08:30Z) broke
    # dashboard compute._pipeline_claimable, which requires the pair,
    # so S1 fell back to own rows. Other groups follow the pair.
    # objquest113: fm parses `side:` empty / `side: [noema]` to a list
    # (and a malformed run_kind likewise); concatenating either crashed
    # render before RED UNPICKABLE could name the mint fault
    # [claimable-label-crash]. Label from picker truth instead: side
    # token or id side or ?, run_kind token or absent=test or ? --
    # a malformed label never joins the noema/ravi test pair.
    def _claim_label(i):
        _sd = i.get('side')
        _sd = _sd.split()[0] if isinstance(_sd, str) and _sd.split() \
            else (side_of(i) or '?')
        _rk = i.get('run_kind')
        _rk = _rk.split()[0] if isinstance(_rk, str) and _rk.split() \
            else ('test' if not _rk else '?')
        return _sd + '/' + _rk
    _claim_groups = Counter(_claim_label(i) for i in claimable)
    _claim_pair = [f"noema/test {_claim_groups.pop('noema/test', 0)}",
                   f"ravi/test {_claim_groups.pop('ravi/test', 0)}"]
    _claim_rest = [f"{k} {v}" for k, v in sorted(_claim_groups.items())]
    out = [f"# PIPELINE — testing / graduated / next (generated {now} by core/jobs/pipeline.py; do not hand-edit)",
           "", f"Instances {len(inst)}: " + ", ".join(f"{k} {v}" for k, v in sorted(states.items()))
           + f". Claimable now {len(claimable)}"
           + " (" + ", ".join(_claim_pair + _claim_rest) + ")"
           + f"; awaiting review {len(submitted)} (side-chat reviewed, cross-review only: {len(in_review)}).",
           f"Catalog: {catalog_phrase(len(catalog), list(drafts))}; star denominator {5 * len(catalog)}.", ""]
    # objquest85: Hadi 02:23 via r-1543 asked how many jobs lanes picked
    # up and what stage we are at; board counted states scattered, no
    # funnel. One line: queued reservoir -> claimable -> picked
    # (CLAIMED+RUNNING) -> awaiting cross-review -> done, plus stars.
    _q = queue or {}
    _prod_q = _q.get(("__reservoir_production__", "pool"), 0) if hasattr(_q, "get") else 0
    _queued = sum(_q.values()) if hasattr(_q, "values") else 0
    _picked = states.get("CLAIMED", 0) + states.get("RUNNING", 0)
    _stars = sum(len((ledger.get(t) or {}).get("stars") or []) for t in catalog)
    # objquest88: funnel jumped queued -> claimable, hiding minted
    # PENDING instances (MINTCRIT critique wall, r-1547) and
    # BLOCKED/ESCALATED between reservoir and pickup; live PIPELINE
    # 07:19Z PENDING 20 BLOCKED 3 ESCALATED 7 were in no funnel stage.
    _pending = states.get("PENDING", 0)
    _blocked = states.get("BLOCKED", 0) + states.get("ESCALATED", 0)
    out.append(f"PICKUP FUNNEL: queued {_queued} (test {_queued - _prod_q} + production {_prod_q}) -> pending {_pending} -> claimable {len(claimable)} -> "
               f"picked {_picked} -> awaiting-review {len(submitted)} -> "
               f"done {states.get('DONE', 0)} | held {states.get('HELD', 0)} | blocked {_blocked} | "
               f"stars {_stars}/{5 * len(catalog)}")
    out.append("")
    # objquest79: cross-review is the star-farming constraint (awaiting 12,
    # oldest LEGIBILITY IN_REVIEW >90m at 2026-12-17 07:09Z) yet the board
    # only counted awaiting review; a 30m review-deadline breach was
    # invisible as a breach, so oldest-first drain had no RED forcing line.
    # Name every SUBMITTED/IN_REVIEW older than REVIEW_DEADLINE_MIN, oldest
    # first, with age; unparseable/missing since is named, never dropped.
    try:
        _now_dt = datetime.fromisoformat(str(now).replace("Z", "+00:00"))
    except Exception:
        _now_dt = None
    if _now_dt is not None:
        _overdue = []
        for i in submitted:
            _since = None
            for h in reversed(i.get("history") or []):
                m = re.match(r"(\S+)\s+\S+->(\S+)", str(h))
                if m and m.group(2) == i.get("lifecycle"):
                    try: _since = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
                    except Exception: _since = None
                    break
            if _since is None:
                _overdue.append((float("inf"), f"{i.get('instance_id')} {i.get('lifecycle')} since-unknown"))
            else:
                _age = (_now_dt - _since).total_seconds() / 60
                if _age > REVIEW_DEADLINE_MIN:
                    _overdue.append((_age, f"{i.get('instance_id')} {i.get('lifecycle')} {_age:.0f}m"))
        if _overdue:
            _overdue.sort(key=lambda x: -x[0])
            out.append(f"RED REVIEW OVERDUE {len(_overdue)} (>{REVIEW_DEADLINE_MIN}m awaiting cross-review, "
                       "oldest first): " + ", ".join(x[1] for x in _overdue)
                       + " \u2014 Reviews stamps oldest-first this wake; deadline fallback reassigns, "
                         "a star cannot land while its pair sits here")
            out.append("")
    def rows(types, kind=None):
        for t in types:
            j = ledger.get(t, {})
            live = [i for i in by_type.get(t, []) if kind is None or (i.get("run_kind") or "test") == kind]
            c = Counter(i.get("lifecycle", "?") for i in live)
            stars = len(j.get("stars") or [])
            # queueR294: ledger current_version lags type bumps (RESPOND/FRESH
            # printed v10 vs v11 files); type file is version truth, take max.
            _vs=[int(v) for v in (j.get('current_version'), catalog.get(t,{}).get('version'))
                 if str(v or '').isdigit()]
            out.append(f"- {t} v{max(_vs) if _vs else '?'} stars {stars}/5"
                       + (f" post-star versions {j['versions_since_last_star']}" if j.get("versions_since_last_star") else "")
                       + " | " + (", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "no instances"))
            # named rows cover ALL kinds: graduated types' test-kind
            # calibration rounds (PANEL u4p2-P2 SUBMITTED, u5p7-P4
            # IN_REVIEW) were awaiting review yet invisible (n-2342)
            for i in sorted(by_type.get(t, []), key=lambda x: x.get("instance_id", "")):
                # n-2342: IN_REVIEW/SEALED/BLOCKED were counted but never
                # named, so oldest-first drain could not be executed from
                # this board. Name every non-terminal instance + since
                # (last history transition into its current lifecycle).
                if i.get("lifecycle") not in ("DONE", "INVALIDATED", "REJECTED", "KILLED"):
                    since = ""
                    for h in reversed(i.get("history") or []):
                        m = re.match(r"(\S+)\s+\S+->(\S+)", str(h))
                        if m and m.group(2) == i.get("lifecycle"):
                            since = f" since {m.group(1)}"; break
                    out.append(f"  - {i.get('instance_id')} {i.get('lifecycle')}{since}"
                               + (f" held_on {i['held_on']}" if i.get("held_on") else ""))
    # a type in its first star round has test instances before any ledger row
    # exists (PDF-ASSEMBLE R1 was invisible here); testing = ledger rows not
    # graduated PLUS catalog types with test-kind instances, not graduated
    grad = {t for t, j in ledger.items() if j.get("graduated")}
    parks = parks or {}
    testing = sorted(({t for t, j in ledger.items() if not j.get("graduated")}
                     | {t for t, ii in by_type.items() if t in catalog and t not in grad
                        and any((i.get("run_kind") or "test") == "test" for i in ii)})
                     - set(parks))
    graduated = sorted(t for t, j in ledger.items() if j.get("graduated"))
    # MAIN-1213 guard (Hadi 12:13 "why only two jobs", 12:19 "up to three
    # non-TLDR types in testing at all times, minted >=2 rounds ahead"): an
    # empty atomic slot or a testing type with fewer than 2 open rounds is a
    # minting fault that must be visible in the first lines, never silent.
    lane_t = [t for t in testing if is_lane_type(t, catalog.get(t, {}))]
    atomic_t = [t for t in testing if t not in lane_t]
    # Queued mint fills count toward mint-ahead depth (2026-12-16 17:12:
    # 2 FRESH-CHECK ravi fills queued, board still printed ravi-reviewer
    # owed 0/2 + RED LANE EMPTY + "thin with queue 0" — a metric demanding
    # fills that already exist manufactures the next deviation, same shape
    # as cap-bound). queue is {(type, side): n} from collect(); a fill
    # nets only its own side. Depth everywhere below = open + queued.
    queue = queue or {}
    def queued(t, side=None):
        if side: return queue.get((t, side), 0)
        return sum(v for k, v in queue.items()
                   if isinstance(k, tuple) and len(k) == 2 and k[0] == t)
    openn = {t: sum(1 for i in by_type.get(t, []) if i.get("lifecycle") in OPEN_STATES
                    and (i.get("run_kind") or "test") == "test") for t in testing}
    slots_open = max(0, TEST_SLOTS - len(atomic_t))
    thin = [t for t in atomic_t if openn[t] + queued(t) < MINT_AHEAD]
    gd = gap_due(len(graduated), gap_files() if gaps is None else gaps)
    if gd:
        out += [f"CATALOG GAP REVIEW DUE (graduated={len(graduated)}): write plan/gap_reviews/GAP-{gd}.md "
                f"(both leads; 0+ new types, added to the list, never worked straight away; Hadi 2026-12-16 12:40)", ""]
    # Per-lane depth: a type owes a lane rounds while it is still earning
    # stars, names the lane's role, and that side holds fewer than
    # MINT_AHEAD open+queued test depth of it (mint-on-claim's target is per
    # side; both sides together hid the empty ravi builder lane, 14:29).
    lane_claimable = {lane: sum(1 for i in inst if lane in pickable_lanes(i)) for lane in LANES}
    # Cap-aware owed (n-2231, watchdog1628): room = 5 - stars - in-flight
    # rounds (distinct -R<n> among open test instances; unroundable open
    # instances count one each). At room <= 0 the graduation cap forbids
    # the mint RED LANE EMPTY / MINT-AHEAD THIN would demand, so the type
    # is cap-bound waiting on pair completion, never mint-owed. A metric
    # demanding a forbidden action manufactures the next deviation.
    def cap_room(t):
        stars = len(ledger.get(t, {}).get("stars") or [])
        rounds = set()
        for i in by_type.get(t, []):
            # inflight = lane_wake INFLIGHT_STATES (OPEN + PENDING), round
            # parse = lane_wake round_of shape, so both caps agree exactly
            if i.get("lifecycle") in OPEN_STATES + ("PENDING",) and (i.get("run_kind") or "test") == "test":
                m = re.search(r"-(?:ravi|noema)-R(\d+)", i.get("instance_id") or "")
                rounds.add(("R" + m.group(1)) if m else (i.get("instance_id") or "?"))
        return 5 - stars - len(rounds), stars, len(rounds)
    cap_bound = {t: cap_room(t) for t in atomic_t if cap_room(t)[0] <= 0
                 and len(ledger.get(t, {}).get("stars") or []) < 5}
    # HELD-BY-DESIGN (r-1624/r-1626 proposal, agreed n-2430): an owed type
    # whose test copies wait on a NAMED input is not starvation and must
    # not RED LANE EMPTY / MINT-AHEAD THIN demanding claimable copies that
    # would break the hold (live: ASSET-ADOPT held by PDF focus, PDF-APPLY
    # by PDF-STAMP80-U6 DONE). Type-level: any non-terminal test copy
    # (HELD/PENDING/BLOCKED/ESCALATED) with a named held_on binds the type;
    # held_on on a terminal copy (DONE/CANCELLED/INVALIDATED) is history
    # and never suppresses RED. The named input prints so the hold stays
    # releasable by evidence, not invisible.
    held_by_design = {}
    for t in atomic_t:
        for i in by_type.get(t, []):
            if (i.get("run_kind") or "test") != "test": continue
            if i.get("lifecycle") not in ("HELD", "PENDING", "BLOCKED", "ESCALATED"): continue
            _ho = str(i.get("held_on") or "").strip().strip("'\"").strip()
            if len(_ho) >= 8 and _ho.lower() not in ("none", "null"):
                held_by_design[t] = (i.get("instance_id", "?"), _ho)
                break
    held_owed = {}
    owed = {}
    for side, role in LANES:
        rows_owed = []
        for t in sorted(atomic_t):
            stars = len(ledger.get(t, {}).get("stars") or [])
            if stars >= 5: continue
            roles = roles_of(catalog.get(t, {}))
            if not roles:  # ledger-only type: read the role off its instances
                for i in by_type.get(t, []): roles |= roles_of(i)
            if role not in roles: continue
            open_depth = sum(1 for i in by_type.get(t, [])
                             if i.get("lifecycle") in OPEN_STATES
                             and (i.get("run_kind") or "test") == "test"
                             and side_of(i) in (side, "pool"))
            depth = open_depth + queued(t, side)
            if depth < MINT_AHEAD and t not in cap_bound:
                if t in held_by_design:
                    held_owed.setdefault(t, []).append(f"{side}-{role} {depth}/{MINT_AHEAD}")
                else:
                    rows_owed.append((t, stars, depth, open_depth, queued(t, side)))
        owed[(side, role)] = rows_owed
    thin = [t for t in thin if t not in cap_bound and t not in held_by_design]
    owed_flat = [f"{s}-{r} {t} {d}/{MINT_AHEAD} (open {o} + queued {q})"
                 for (s, r) in LANES for t, _, d, o, q in owed[(s, r)]]
    if thin or owed_flat:
        parts = [f"{t} {openn[t]} open + {queued(t)} queued" for t in thin]
        if owed_flat: parts.append(f"per-lane owed: {', '.join(owed_flat)}")
        mint_line = (f"MINT-AHEAD THIN (<{MINT_AHEAD} open+queued test depth): " + ", ".join(parts)
                     + " — mint-on-claim consumes queue fills at claim and queued fills count"
                       " toward depth; still thin = lead/sprint enqueues fills for the owed side")
    else:
        mint_line = (f"MINT-AHEAD OK (every non-TLDR testing type has >={MINT_AHEAD} open+queued"
                     " test depth per lane/side, cap-bound types excepted)")
    out += [f"TEST SLOTS OPEN: {slots_open} (non-TLDR types in testing {len(atomic_t)}/{TEST_SLOTS}: "
            f"{', '.join(sorted(atomic_t)) or 'none'}, Hadi 2026-12-16 12:19; "
            f"TLDR/lane types {len(lane_t)}, uncapped)"
            + (f" — MINT FAULT: refill from NEXT-TO-TEST this run" if slots_open else ""),
            mint_line,
            "CLAIMABLE-AHEAD PER LANE: "
            + ", ".join(f"{s}-{r} {lane_claimable[(s, r)]}" for s, r in LANES)
            + " (role x side, picker classification: test rounds side-bound, production pool both sides)"]
    # n-2229 residual: claimable-ahead must count only pickable copies; a
    # CLAIMABLE instance no lane can pick (side-less, bad run_kind, no role)
    # is named RED, never silently inside the claimable total.
    unpickable = [i.get("instance_id", "?") for i in claimable if not pickable_lanes(i)]
    if unpickable:
        out.append(f"RED UNPICKABLE CLAIMABLE {len(unpickable)}: {', '.join(sorted(unpickable))}"
                   " — CLAIMABLE but no lane can pick (side/run_kind/role); fix the mint, not the metric")
    for t in sorted(cap_bound):
        _room, _stars, _inflight = cap_bound[t]
        out.append(f"CAP-BOUND {t}: stars {_stars}/5, {_inflight} round(s) in flight, room {_room} "
                   "— graduation cap forbids new rounds; waiting on pair completion, mint-ahead yields")
    for t in sorted(held_owed):
        _iid, _ho = held_by_design[t]
        out.append(f"HELD-BY-DESIGN {t}: owed depth {', '.join(held_owed[t])} waits on "
                   f"{_iid} held_on {_ho[:160]} \u2014 mint-ahead/RED LANE EMPTY yield "
                   "until the named input lands (r-1624, agreed n-2430)")
    for side, role in LANES:
        if lane_claimable[(side, role)] == 0 and owed[(side, role)]:
            out.append(f"RED LANE EMPTY {side}-{role}: 0 claimable while rounds owed: "
                       + ", ".join(f"{t} (stars {stars}/5, {side} open+queued test depth {d}/{MINT_AHEAD}"
                                   f" = open {o} + queued {q})"
                                   for t, stars, d, o, q in owed[(side, role)])
                       + f" — mint for {side}-{role} this run; another lane's claimable does not feed it")
    # D25 defect (2026-12-16 manifesto): PDF-ASSEMBLE graduated 5/5 with 0
    # production instances and no production hold, and this board only said
    # "no instances" under GRADUATED — a graduated type owing its whole
    # production pool read as a neutral fact. Graduated + 0 production + no
    # active hold is a mint fault and gets a RED line naming the type; a held
    # type (production_holds.json, e.g. calibration) stays quiet, as does one
    # with any production instance. Shared-layer change: Noema's view is owed
    # before this is settled (D25 co-design); landed as a defect fix first.
    if production_holds.BROKEN in holds:
        out.append(f"RED PRODUCTION HOLDS UNREADABLE: {holds[production_holds.BROKEN]}"
                   " — graduated-without-production cannot be judged until the hold file reads")
    else:
        prod_open = prod_done = 0
        for t in graduated:
            prod = [i for i in by_type.get(t, [])
                    if (i.get("run_kind") or "test") == "production"]
            prod_open += sum(1 for i in prod if i.get("lifecycle") in OPEN_STATES)
            prod_done += sum(1 for i in prod if i.get("lifecycle") == "DONE")
            # Coverage-complete is caught up, never RED (Hadi 2026-12-16
            # 19:00; A-40, MAIN-1928m, restored MAIN-2042f after queueR317
            # overwrote pipeline.py from a pre-1928m base and dropped this):
            # ASSET-PLAN owed 5 / minted 5 / done 5 / gaps 0 in coverage.py,
            # but its DONE copies are test-kind, so the 0-production-instance
            # test below REDded a finished type. coverage = coverage.py
            # summary {type: owed/minted/done/gaps/held_gaps/owed_rule};
            # owed_rule False (owed unknown) or coverage missing keeps the
            # RED — unknown is not zero.
            cov = (coverage or {}).get(t) or {}
            cov_known = bool(cov.get("owed_rule"))
            if cov_known:
                # keys minted but not DONE are open work whatever run_kind
                # covers them; a caught-up line over open keys would lie
                prod_open += max(0, cov.get("minted", 0) - cov.get("done", 0)
                                 - sum(1 for i in prod
                                       if i.get("lifecycle") in OPEN_STATES))
                if not prod:
                    prod_done += cov.get("done", 0)
            covered = cov_known and cov.get("gaps", 1) == 0
            if not prod and t not in holds and not covered:
                stars = len(ledger.get(t, {}).get("stars") or [])
                gap_note = (f" coverage gaps {cov['gaps']} of owed {cov.get('owed', '?')} —"
                            if cov_known else "")
                out.append(f"RED GRADUATED NO PRODUCTION {t}: graduated (stars {stars}/5) with "
                           "0 production instances and no active production hold —"
                           f"{gap_note} mint its "
                           "production pool this run or record a hold in "
                           "job_types/_plan_jobs/production_holds.json")
        # Hadi 19:00 r-1288/r-1291: production caught up is a good state,
        # not a stall. Graduated types whose production is all DONE or
        # held, with nothing open to claim, must say so positively and
        # point capacity at graduation; silence read as video-not-moving.
        if graduated and prod_open == 0 and not any(
                "RED GRADUATED NO PRODUCTION" in line for line in out):
            out.append(f"PRODUCTION CAUGHT UP: {len(graduated)} graduated type(s), "
                       f"{prod_done} production DONE, 0 production open — "
                       "graduation is the bottleneck; allocate idle production "
                       "capacity there (Hadi 2026-12-16 19:00)")
    out.append("")
    out += ["## TESTING (in star rounds, not graduated)", ""]; rows(testing)
    out += ["", "## GRADUATED (production instances minted for this video)", ""]; rows(graduated, kind="production")
    tested = set(ledger) | set(by_type)
    nxt = [t for t in catalog if t not in tested]
    unl = unlocks(catalog)
    nxt.sort(key=lambda t: (GROUP_ORDER.index(catalog[t].get("group", ""))
                            if catalog[t].get("group") in GROUP_ORDER else 99,
                            -len(unl[t]), t))
    out += ["", f"## NEXT-TO-TEST ({len(nxt)} catalog types, no instance yet; upstream group first, "
            "rank inside a group by unlocks = catalog types whose ready_when names it)", ""]
    for t in nxt:
        out.append(f"- {t} ({catalog[t].get('group','?')}/{catalog[t].get('subgroup','?')})"
                   f" unlocks {len(unl[t])}"
                   + (f" ({', '.join(unl[t])})" if unl[t] else ""))
    for t in sorted(parks):
        row = parks[t]
        out.append(f"- PARKED {t} stars {len((ledger.get(t) or {}).get('stars') or [])}/5"
                   f" | missing input: {row['missing_input']} | owner: {row['owner']}"
                   + (f" | release: {row['release_condition']}"
                      if row.get("release_condition") else ""))
    out.append("")
    return "\n".join(out)

def write_atomic(dest, text):
    # concurrent generators must never interleave into one file (2026-12-16
    # 10:55 EST: two headers, ASSEMBLE both testing and graduated, from two
    # overlapping open("w") writes); write a sibling temp, then rename
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix=".pipeline-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(text)
        os.replace(tmp, dest)
    except BaseException:
        try: os.unlink(tmp)
        except OSError: pass
        raise

LEDGER_MAX_AGE_MIN = 60  # source: Noema n-2260 quote rule (no star count quoted from a ledger older than 60m without rerun); aligned 2026-12-16 dashboard S3/A-45, Hadi ledger-freshness sprint step still pending his yes; ledger_fresh.py MAX_AGE_MIN same bound

def ledger_freshness(plans, inst, now=None):
    """Quote-time gate (objquest2, OBJECT_DASHBOARD drop 3 red): PIPELINE
    quotes stars/graduated from star_ledger.json, so generating or checking
    it against a stale ledger manufactures a stale quote (33/6 quoted for
    an hour while files held 35/7). Stale = generated stamp missing, older
    than LEDGER_MAX_AGE_MIN, or older than the newest DONE test instance
    (a pair may have earned a star since). Returns (fresh, reason)."""
    now = now or datetime.now(timezone.utc)
    try:
        doc = json.load(open(os.path.join(plans, "job_types", "_plan_jobs",
                                          "star_ledger.json")))
        gen = datetime.fromisoformat(str(doc["generated"]).replace("Z", "+00:00"))
        if gen.tzinfo is None: gen = gen.replace(tzinfo=timezone.utc)
    except Exception as e:
        return False, f"star ledger unreadable/no generated stamp ({e}): regenerate star_ledger.py before quoting stars"
    age = (now - gen).total_seconds() / 60
    if age > LEDGER_MAX_AGE_MIN:
        return False, (f"star ledger STALE: generated {age:.0f} min ago "
                       f"(> {LEDGER_MAX_AGE_MIN}); regenerate star_ledger.py before quoting stars")
    for i in inst:
        if (i.get("run_kind") or "test") != "test" or i.get("lifecycle") != "DONE":
            continue
        try:
            done = datetime.fromisoformat(str(i.get("done_at")).replace("Z", "+00:00"))
        except Exception:
            continue
        if done.tzinfo is None: done = done.replace(tzinfo=timezone.utc)
        if done > gen:
            return False, (f"star ledger STALE: test instance {i.get('instance_id')} DONE "
                           f"{done.isoformat()} after ledger generated {gen.isoformat()}; "
                           "regenerate star_ledger.py before quoting stars")
    return True, f"star ledger fresh: generated {age:.0f} min ago"

PIPELINE_MAX_AGE_MIN = 20  # source: r-1351 named the 20-min-stale print a defect to close (A-90 stale-refusal); n-2342 stale-board-print red

def check_verdict(cur, text, now=None):
    # objquest1 (OBJECT_DASHBOARD drop1/2 red): --check stripped every
    # "# PIPELINE" line before comparing, so a spliced second generation
    # whose extra content was only its header passed as "current"
    # (planted: headers=2, strip_equal=True). Header count is part of
    # the truth: exactly one generation, then body equality.
    # objquest31 (A-90 stale-print): body equality alone certifies a
    # stale print whenever the local tree is equally stale -- the
    # generated stamp was stripped and never read, so a hours-old
    # PIPELINE passed "current" beside a matching stale tree. The
    # stamp is part of the truth too: missing/unparseable/future or
    # older than PIPELINE_MAX_AGE_MIN refuses, age named.
    n = sum(1 for l in cur.splitlines() if l.startswith("# PIPELINE"))
    if n != 1:
        return 1, f"PIPELINE.md spliced: {n} '# PIPELINE' headers, expected 1: rerun pipeline.py"
    m = re.search(r"\(generated ([^ ]+) by core/jobs/pipeline\.py", cur)
    try:
        gen = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
        if gen.tzinfo is None: gen = gen.replace(tzinfo=timezone.utc)
    except Exception:
        return 1, "PIPELINE.md STALE print: generated stamp missing/unparseable: rerun pipeline.py"
    age = ((now or datetime.now(timezone.utc)) - gen).total_seconds() / 60
    if age < -5:
        return 1, f"PIPELINE.md STALE print: generated {-age:.0f} min in the future: rerun pipeline.py"
    if age > PIPELINE_MAX_AGE_MIN:
        return 1, (f"PIPELINE.md STALE print: generated {age:.0f} min ago "
                   f"(> {PIPELINE_MAX_AGE_MIN}); rerun pipeline.py before quoting it")
    strip = lambda s: "\n".join(l for l in s.splitlines() if not l.startswith("# PIPELINE"))
    if strip(cur) != strip(text):
        return 1, "PIPELINE.md stale: rerun pipeline.py"
    return 0, f"PIPELINE.md current (generated {age:.0f} min ago)"

def mirror_consumer(plans):
    # queueR322: mirror_check (objquest23/24, landed queueR319) bound
    # batch_gate<->jobcommit rules 15-19 but had no consumer -- a new
    # batch_gate rule could sit unmirrored on Ravi's route while
    # --check certified state. Missing either file refuses fail-closed.
    import mirror_check
    try:
        batch = open(os.path.join(plans, "core", "jobs", "batch_gate.py"),
                     encoding="utf-8").read()
        job = open(os.path.join(plans, "context", "jobcommit.py"),
                   encoding="utf-8").read()
    except OSError as e:
        return 1, f"REFUSED mirror unproven: {e.filename} unreadable"
    return mirror_check.verdict(batch, job)

def deviation_consumer(plans):
    # queueR317: deviation_check (objquest20) had no consumer -- the
    # top10/queue two-truths gate ran only standalone, so quoting state
    # via --check could pass while a DONE/gated concept held a focus
    # slot. --check now refuses on it like dashboard/workclaim/resp.
    import deviation_check
    return deviation_check.verdict(plans)

def layer_role_consumer(plans):
    # C415 (DEV-2344a): PDF vs asset layer roles -- the role lines in
    # the SEG-IMAGE/ASSET-PLAN skills are the worker-facing rule; if a
    # later edit drops them, --check refuses instead of the deviation
    # silently returning to DESCRIBED-ONLY. Note scanning runs from
    # the skills before seal (layer_role_check.py <submit-note>).
    import layer_role_check
    errs = layer_role_check.check_surfaces(plans)
    if errs:
        return 1, "REFUSED C415 layer roles: " + "; ".join(errs)
    return 0, "C415 layer roles present in SEG-IMAGE + ASSET-PLAN skills"

def skill_bias_consumer(plans):
    # queueR327: skill_bias_check was an orphan checker (rule-20 audit,
    # queueR323) -- D32 one-sided bias gate ran only standalone, so
    # quoting state via --check never measured skill migration debt.
    # Audit shape: violations are counted and named, never refused
    # here (skills predate D32); missing checker/skills refuses
    # fail-closed so the measure cannot silently vanish.
    import glob as _glob
    import skill_bias_check
    files = sorted(_glob.glob(os.path.join(
        plans, "job_types", "_skills", "*.skill.md")))
    if not files:
        return 1, "REFUSED skill-bias unproven: no _skills/*.skill.md found"
    total = 0
    for f in files:
        try:
            text = open(f, encoding="utf-8").read()
        except OSError as e:
            return 1, f"REFUSED skill-bias unproven: {e.filename} unreadable"
        errs, _counts = skill_bias_check.check_text(
            text, os.path.basename(f))
        total += len(errs)
    return 0, (f"skill-bias audit: {total} violation(s) across "
               f"{len(files)} skill file(s) (migration debt, D32)")

def isolation_consumer(iso=None):
    # objquest29: isolation_check was the last named orphan checker
    # (queueR323 audit; queueR327 wired skill_bias, credited -- this
    # stream's combined pack collided and was rebased, not forced).
    # D20 deliverable-layer proof ran only standalone, so it could
    # rot or vanish while --check certified state. Consumer plant
    # proof: honest compartment fill passes, silent outside change
    # refuses; missing/broken checker refuses fail-closed. Honest
    # bound: a type deliverable check naming isolation_check with
    # real before/after is still owed -- this proves it alive.
    try:
        if iso is None:
            import isolation_check as iso
    except Exception as e:
        return 1, f"REFUSED isolation unproven: import {e}"
    before = {"beats": [{"id": "B1", "text": "a"}],
              "scenes": [{"id": "S1", "panel": 1}]}
    honest = {"beats": [{"id": "B1", "text": "b"}],
              "scenes": [{"id": "S1", "panel": 1}]}
    silent = {"beats": [{"id": "B1", "text": "b"}],
              "scenes": [{"id": "S1", "panel": 2}]}
    if iso.check(before, honest, ["beats[B1].text"], [])[0]:
        return 1, "REFUSED isolation_check honest plant refused"
    if not iso.check(before, silent, ["beats[B1].text"], [])[0]:
        return 1, "REFUSED isolation_check silent outside change passed"
    return 0, "isolation checker wired: honest passes, silent change refuses"

def selftest_gate(argv, runner=None, env=None):
    """objquest96 (r-1640): generation runs --selftest first.

    A red selftest nobody runs is a gate that does not exist
    (watchdog0438: plants 37/40 stale-red at head while PIPELINE.md
    kept regenerating). Generation and --check both refuse when the
    selftest fails; the --selftest run itself skips (main returns
    before the gate), so there is no recursion. objquest105: the
    env-marker skip was redundant for that child and let any caller
    set PIPELINE_SELFTEST_GATE=done to generate past a red selftest
    [selftest-gate-env-marker] -- no marker skip remains.
    """
    if "--selftest" in argv:
        return 0, ""
    if runner is None:
        import subprocess
        def runner():
            r = subprocess.run([sys.executable, os.path.abspath(__file__),
                                "--selftest"],
                               capture_output=True, text=True)
            return r.returncode, (r.stdout + r.stderr).strip()
    code, out = runner()
    if code:
        return code, ("REFUSED pipeline selftest red; generation "
                      f"refused\n{out}")
    return 0, out

def main(argv):
    if "--selftest" in argv:
        inst = [{"type_id": "A", "instance_id": "A-1", "lifecycle": "CLAIMABLE", "side": "noema"},
                {"type_id": "B", "instance_id": "B-1", "lifecycle": "DONE", "run_kind": "production"},
                {"type_id": "D", "instance_id": "D-1", "lifecycle": "CLAIMABLE", "run_kind": "test"}]
        led = {"A": {"graduated": False, "stars": [1, 2], "current_version": 3},
               "B": {"graduated": True, "stars": [1]*5, "current_version": 2}}
        cat_d = {"group": "pdf", "version": "7"}
        cat = {"A": {"group": "pdf", "version": "5"}, "B": {"group": "pdf", "version": "1"}, "C": {"group": "asset"}, "D": cat_d}
        s = render(inst, led, cat, now="T")
        assert "## TESTING" in s and "- A v5 stars 2/5" in s and "A-1 CLAIMABLE" in s  # queueR294 ledger-lag plant: catalog v5 > ledger v3
        assert "- B v2 stars 5/5" in s and "- C (asset/?)" in s and "Claimable now 2" in s
        # A-249 plants: zero side named (dashboard S1 source line);
        # one-sided, empty, and production-group cases all keep pair.
        _s_one = render([{"type_id": "A", "instance_id": "A-2",
                          "lifecycle": "CLAIMABLE", "side": "noema",
                          "run_kind": "test"}], led, cat, now="T")
        assert "Claimable now 1 (noema/test 1, ravi/test 0)" in _s_one, _s_one
        _s_none = render([], led, cat, now="T")
        assert "Claimable now 0 (noema/test 0, ravi/test 0)" in _s_none, _s_none
        _s_prod = render([{"type_id": "B", "instance_id": "B-2",
                           "lifecycle": "CLAIMABLE", "side": "pool",
                           "run_kind": "production"}], led, cat, now="T")
        assert ("Claimable now 1 (noema/test 0, ravi/test 0, "
                "pool/production 1)") in _s_prod, _s_prod
        assert "- D v7 stars 0/5" in s and "D-1 CLAIMABLE" in s  # first-round type, no ledger row yet
        # n-2342 plant: IN_REVIEW counted but unnamed hid the drain queue
        s_ir = render([{"type_id": "A", "instance_id": "A-9", "lifecycle": "IN_REVIEW",
                        "side": "ravi", "history": ["2026-12-17T01:01:30+00:00 SUBMITTED->IN_REVIEW side stamp"]}],
                      led, cat, now="T")
        assert "A-9 IN_REVIEW since 2026-12-17T01:01:30+00:00" in s_ir, s_ir
        assert s.count("# PIPELINE") == 1 and s.count("## GRADUATED") == 1
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            dest = os.path.join(td, "PIPELINE.md")
            write_atomic(dest, "one\n"); write_atomic(dest, "two\n")
            assert open(dest).read() == "two\n" and os.listdir(td) == ["PIPELINE.md"]
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_instances"))
            os.makedirs(os.path.join(td, "job_types", "pdf"))
            open(os.path.join(td, "job_types", "TEMPLATE.md"), "w").write(
                "---\ntype_id: GROUP-NAME            # unique, sortable\ngroup: pdf\n---\n")
            open(os.path.join(td, "job_types", "pdf", "REAL-TYPE.md"), "w").write(
                "---\ntype_id: REAL-TYPE\ngroup: pdf\n---\n")
            os.makedirs(os.path.join(td, "job_types", "tldr"))
            open(os.path.join(td, "job_types", "tldr", "TLDR-NOEMA.md"), "w").write(
                "---\ntype_id: TLDR-NOEMA\ngroup: tldr\n---\n")
            # A-112 plant: renamed type (ASSIGNMENT row = new id, review only
            # under legacy id, legacy file kept) counts once, legacy = draft
            os.makedirs(os.path.join(td, "job_types", "ops"))
            for _t in ("OPS-LANE-WAKEUP", "OPS-LANE-TLDR"):
                open(os.path.join(td, "job_types", "ops", _t + ".md"), "w").write(
                    f"---\ntype_id: {_t}\ngroup: ops\n---\n")
            open(os.path.join(td, "job_types", "ASSIGNMENT.md"), "w").write(
                "| 1 | REAL-TYPE | pdf | Ravi | Noema | written |\n"
                "| 2 | OPS-LANE-WAKEUP | ops | Ravi | Noema | written |\n")
            os.makedirs(os.path.join(td, "job_types", "_reviews"))
            open(os.path.join(td, "job_types", "_reviews", "REAL-TYPE-noema-r1.md"), "w").write("review\n")
            open(os.path.join(td, "job_types", "_reviews", "OPS-LANE-TLDR-noema-r12.md"), "w").write("review\n")
            os.makedirs(os.path.join(td, "job_types", "_plan_jobs"))
            json.dump({"holds": [{"type": "REAL-TYPE", "status": "active"}]},
                      open(os.path.join(td, "job_types", "_plan_jobs",
                                        "production_holds.json"), "w"))
            # 27a collect keys queue fills (type, side); lane_wake-unusable
            # fills (side != id side, pool, production) net nothing
            json.dump({"queue": [
                {"type": "FC", "fill": {"instance_id": "FC-U9-ravi-R3", "side": "ravi", "run_kind": "test"}},
                {"type": "FC", "fill": {"instance_id": "FC-U12-ravi-R4", "side": "ravi", "run_kind": "test"}},
                {"type": "FC", "fill": {"instance_id": "FC-U9-noema-R3", "side": "ravi", "run_kind": "test"}},
                {"type": "FC", "fill": {"instance_id": "FC-U9-pool-R3", "side": "pool", "run_kind": "test"}},
                {"type": "FC", "fill": {"instance_id": "FC-U9-ravi-PROD", "side": "ravi", "run_kind": "production"}},
            ]}, open(os.path.join(td, "job_types", "_plan_jobs", "mint_queue.json"), "w"))
            _, _, cat2, drafts2, _q2, holds2 = collect(plans=td)
            assert dict(_q2) == {("FC", "ravi"): 2, ("__reservoir_production__", "pool"): 1}, _q2  # objquest87 production counted for funnel, nets no test depth
            assert set(holds2) == {"REAL-TYPE"}, holds2  # collect reads active holds
            assert list(cat2) == ["OPS-LANE-WAKEUP", "REAL-TYPE"], cat2  # template placeholder is not a type; renamed type counted once on its legacy review (A-112)
            # 16-18 denominator: unlisted+unreviewed draft excluded + named
            assert drafts2 == ["OPS-LANE-TLDR", "TLDR-NOEMA"], drafts2
            assert catalog_phrase(len(cat2), drafts2) == "2 counted + 2 unlisted drafts (OPS-LANE-TLDR, TLDR-NOEMA)"
            assert "star denominator 10" in render([], {}, cat2, now="T", gaps=set(), drafts=drafts2)
            assert "TLDR-NOEMA" not in render([], {}, cat2, now="T", gaps=set(), drafts=drafts2).split("NEXT-TO-TEST")[1]
        # 9-11 MAIN-1213 slot guard: planted 1 atomic + 2 lane types -> 2 open, thin flagged
        led2 = {"X": {"stars": []}, "OPS-LANE-TLDR": {"stars": []}, "OPS-LANE-RESPOND": {"stars": []}}
        cat2b = {k: {"group": "ops" if k.startswith("OPS") else "pdf"} for k in led2}
        s2 = render([{"type_id": "X", "instance_id": "X-1", "lifecycle": "CLAIMABLE"}], led2, cat2b, now="T")
        assert "TEST SLOTS OPEN: 2 (non-TLDR types in testing 1/3: X," in s2 and "MINT FAULT" in s2, s2
        assert "MINT-AHEAD THIN (<2 open+queued test depth): X 1 open + 0 queued" in s2
        led3 = dict(led2, Y={"stars": []}, Z={"stars": []}); cat3 = dict(cat2b, Y={"group": "asset"}, Z={"group": "pdf"})
        inst3 = [{"type_id": t, "instance_id": f"{t}-{n}", "lifecycle": "CLAIMABLE"} for t in "XYZ" for n in (1, 2)]
        s3 = render(inst3, led3, cat3, now="T")
        assert "TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3: X, Y, Z," in s3 and "MINT FAULT" not in s3 and "MINT-AHEAD OK" in s3, s3
        # park plant (2026-12-19 21:54): a parked type leaves the slots and
        # renders under NEXT-TO-TEST naming missing input + owner; an
        # unparked over-full board still counts it
        _parks = {"Z": {"type": "Z", "missing_input": "no real input exists",
                        "owner": "input owner", "release_condition": "input lands"}}
        s3p = render(inst3, led3, cat3, now="T", parks=_parks)
        assert "non-TLDR types in testing 2/3: X, Y," in s3p, s3p
        assert "- PARKED Z stars 0/5 | missing input: no real input exists | owner: input owner | release: input lands" in s3p.split("## NEXT-TO-TEST")[1], s3p
        assert "- Z v" not in s3p.split("## TESTING")[1].split("## GRADUATED")[0], s3p
        # 12-14 D30 catalog gap gate: 10 graduated + no GAP-10.md -> due; file present -> quiet;
        # 9 graduated -> quiet; 21 graduated with GAP-10 only -> GAP-20 due
        assert gap_due(10, set()) == 10 and gap_due(10, {"GAP-10.md"}) is None
        assert gap_due(9, set()) is None and gap_due(21, {"GAP-10.md"}) == 20
        ledg = {f"G{k}": {"graduated": True, "stars": [1]*5} for k in range(10)}
        sg = render([], ledg, {t: {"group": "pdf"} for t in ledg}, now="T", gaps=set())
        assert "CATALOG GAP REVIEW DUE (graduated=10): write plan/gap_reviews/GAP-10.md" in sg, sg
        sq = render([], ledg, {t: {"group": "pdf"} for t in ledg}, now="T", gaps={"GAP-10.md"})
        assert "CATALOG GAP REVIEW DUE" not in sq
        # 19 mint-on-claim queue visibility: thin type names its queued fills
        # (queue keyed (type, side) since plant 27; 0 open + 1 queued is
        # still thin, and the line must show the queued fill, not hide it)
        s4 = render([], {"X": {"stars": []}}, {"X": {"group": "pdf"}}, now="T", gaps=set(),
                    queue={("X", "ravi"): 1})
        assert "MINT-AHEAD THIN (<2 open+queued test depth): X 0 open + 1 queued" in s4, s4
        # 20 per-lane claimable-ahead, planted 2026-12-16 14:29 case: ravi-builder
        # 0 vs noema-builder 7 with rounds owed -> RED naming lane + owed type,
        # and no MINT-AHEAD OK hiding it behind the combined count
        bp = [{"type_id": "BP", "instance_id": f"BP-U{n}-noema-R{n}", "lifecycle": "CLAIMABLE",
               "side": "noema", "default_lane": "builder", "side_chats": ["builder"],
               "run_kind": "test"} for n in range(1, 8)]
        s5 = render(bp, {"BP": {"stars": [1, 2, 3]}},
                    {"BP": {"group": "asset", "default_lane": "builder", "side_chats": ["builder"]}},
                    now="T", gaps=set())
        assert "CLAIMABLE-AHEAD PER LANE: ravi-builder 0, ravi-reviewer 0, noema-builder 7, noema-reviewer 0" in s5, s5
        # watchdog1628 cap-aware: stars 3 + 7 rounds in flight = room -5,
        # so this 14:29 shape is CAP-BOUND waiting on pairs, not mint-owed
        # (plant 26 keeps the room>0 RED case). Claimable-ahead still lies
        # for nobody: ravi-builder 0 is printed, just not demanded a mint.
        assert "CAP-BOUND BP: stars 3/5, 7 round(s) in flight, room -5" in s5, s5
        assert "RED LANE EMPTY" not in s5 and "per-lane owed" not in s5, s5
        # 21 balanced lanes: every lane fed, depth met per side -> no RED, OK stands
        bal = [{"type_id": t, "instance_id": f"{t}-{side}-{n}", "lifecycle": "CLAIMABLE",
                "side": side, "default_lane": role, "run_kind": "test"}
               for t, role in (("BP", "builder"), ("RV", "reviewer"))
               for side in ("ravi", "noema") for n in (1, 2)]
        s6 = render(bal, {"BP": {"stars": [1]}, "RV": {"stars": []}},
                    {"BP": {"group": "asset", "default_lane": "builder"},
                     "RV": {"group": "pdf", "default_lane": "reviewer"}}, now="T", gaps=set())
        assert "CLAIMABLE-AHEAD PER LANE: ravi-builder 2, ravi-reviewer 2, noema-builder 2, noema-reviewer 2" in s6, s6
        assert "RED LANE EMPTY" not in s6 and "MINT-AHEAD OK" in s6, s6
        # 22 picker classification mirrored: production pool counts both sides,
        # side read from the id, side-less test counts neither, -PROD without
        # run_kind production refused, side_chats naming both roles feeds both
        assert pickable_lanes({"instance_id": "P-noema-PROD", "lifecycle": "CLAIMABLE",
                               "side": "noema", "default_lane": "builder",
                               "run_kind": "production"}) == {("ravi", "builder"), ("noema", "builder")}
        assert pickable_lanes({"instance_id": "T-U4-ravi-R2", "lifecycle": "CLAIMABLE",
                               "default_lane": "reviewer"}) == {("ravi", "reviewer")}
        assert pickable_lanes({"instance_id": "T-U4-R2", "lifecycle": "CLAIMABLE",
                               "default_lane": "builder"}) == set()
        assert pickable_lanes({"instance_id": "P-ravi-PROD", "lifecycle": "CLAIMABLE",
                               "side": "ravi", "default_lane": "builder"}) == set()
        assert pickable_lanes({"instance_id": "L-noema-CAL", "lifecycle": "CLAIMABLE",
                               "side": "noema", "default_lane": "reviewer",
                               "side_chats": ["builder", "reviewer"]}) == \
            {("noema", "builder"), ("noema", "reviewer")}
        # 23 fm parses side_chats in both shapes instances/types actually use
        with tempfile.TemporaryDirectory() as td:
            p1 = os.path.join(td, "i.md")
            open(p1, "w").write("---\ntype_id: BP\nside_chats:\n- builder\n- reviewer\nside: ravi\n---\n")
            assert fm(p1)["side_chats"] == ["builder", "reviewer"] and fm(p1)["side"] == "ravi"
            open(p1, "w").write('---\ntype_id: BP\nside_chats: ["builder"]\ndefault_lane: builder\n---\n')
            assert fm(p1)["side_chats"] == ["builder"] and roles_of(fm(p1)) == {"builder"}
        # 24 D25 graduated-no-production RED: graduated + 0 production + no hold
        # -> RED naming the type; held -> quiet; with production -> quiet;
        # broken hold file -> its own RED, per-type judgement withheld
        led24 = {t: {"graduated": True, "stars": [1]*5, "current_version": 1}
                 for t in ("G-NOPROD", "G-HELD", "G-PROD")}
        cat24 = {t: {"group": "pdf"} for t in led24}
        inst24 = [{"type_id": "G-PROD", "instance_id": "G-PROD-U1-PROD",
                   "lifecycle": "DONE", "run_kind": "production"},
                  {"type_id": "G-NOPROD", "instance_id": "G-NOPROD-U1-ravi-R5",
                   "lifecycle": "DONE", "run_kind": "test"}]
        s7 = render(inst24, led24, cat24, now="T", gaps=set(), holds={"G-HELD": {}})
        assert "RED GRADUATED NO PRODUCTION G-NOPROD: graduated (stars 5/5) with 0 production instances" in s7, s7
        assert s7.count("RED GRADUATED NO PRODUCTION") == 1, s7  # held + has-production stay quiet
        s8 = render(inst24, led24, cat24, now="T", gaps=set(),
                    holds={production_holds.BROKEN: "h unreadable: production refused (fail closed)"})
        assert "RED PRODUCTION HOLDS UNREADABLE" in s8 and "RED GRADUATED NO PRODUCTION" not in s8, s8
        # 24b caught-up (Hadi 19:00): all graduated prod DONE/held, none
        # open -> positive line; open prod -> no caught-up; RED -> none
        assert "PRODUCTION CAUGHT UP" not in s7, s7  # G-NOPROD RED present
        s7b = render(inst24, led24, cat24, now="T", gaps=set(),
                     holds={"G-HELD": {}, "G-NOPROD": {}})
        assert "PRODUCTION CAUGHT UP: 3 graduated type(s), 1 production DONE, 0 production open" in s7b, s7b
        inst24c = inst24 + [{"type_id": "G-PROD", "instance_id": "G-PROD-U2-PROD",
                             "lifecycle": "CLAIMABLE", "run_kind": "production",
                             "side": "pool", "default_lane": "builder"}]
        s7c = render(inst24c, led24, cat24, now="T", gaps=set(),
                     holds={"G-HELD": {}, "G-NOPROD": {}})
        assert "PRODUCTION CAUGHT UP" not in s7c, s7c  # open production exists
        # 25 n-2229: TestB-named copy feeds builder+reviewer; side-less
        # CLAIMABLE is RED UNPICKABLE, not hidden in the total
        assert pickable_lanes({"instance_id": "T-ravi-R1", "lifecycle": "CLAIMABLE",
                               "side": "ravi", "default_lane": "TestB"}) == \
            {("ravi", "builder"), ("ravi", "reviewer")}
        s9 = render([{"type_id": "BP", "instance_id": "BP-U1-R1", "lifecycle": "CLAIMABLE",
                      "default_lane": "builder", "run_kind": "test"}],
                    {"BP": {"stars": []}}, {"BP": {"group": "asset", "default_lane": "builder"}},
                    now="T", gaps=set())
        assert "RED UNPICKABLE CLAIMABLE 1: BP-U1-R1" in s9, s9
        # 26 cap-aware (n-2231): stars 3 + 14 open noema rounds, ravi depth 0
        # is cap-bound waiting on pairs, never RED LANE EMPTY / mint-owed;
        # a stars-0 type with room still owes and still reds.
        cap_inst = [{"type_id": "BP", "instance_id": f"BP-U{k}-noema-R{k}",
                     "lifecycle": "CLAIMABLE", "side": "noema",
                     "default_lane": "builder", "run_kind": "test"} for k in range(1, 15)]
        s10 = render(cap_inst, {"BP": {"stars": [1, 2, 3]}},
                     {"BP": {"group": "asset", "default_lane": "builder"}},
                     now="T", gaps=set())
        assert "CAP-BOUND BP: stars 3/5, 14 round(s) in flight, room -12" in s10, s10
        assert "RED LANE EMPTY" not in s10 and "per-lane owed" not in s10, s10
        s11 = render([], {"BP": {"stars": []}},
                     {"BP": {"group": "asset", "default_lane": "builder"}},
                     now="T", gaps=set())
        assert "RED LANE EMPTY ravi-builder" in s11 and "CAP-BOUND" not in s11, s11
        # 27 queued fills net owed/RED (2026-12-16 17:12 FRESH-CHECK shape:
        # ravi open 0 + 2 queued ravi fills, noema pair CLAIMABLE -> owed 0,
        # no RED, no "queue 0" claim; empty queue -> RED still fires; one
        # fill -> owed 1/2 with breakdown; wrong-side fills net nothing)
        fc_inst = [{"type_id": "FC", "instance_id": f"FC-U{n}-noema-R{n}",
                    "lifecycle": "CLAIMABLE", "side": "noema",
                    "default_lane": "reviewer", "run_kind": "test"} for n in (8, 10)]
        fc_cat = {"FC": {"group": "pdf", "default_lane": "reviewer"}}
        s12 = render(fc_inst, {"FC": {"stars": []}}, fc_cat, now="T", gaps=set(),
                     queue={("FC", "ravi"): 2})
        assert "per-lane owed" not in s12 and "RED LANE EMPTY" not in s12, s12
        assert "MINT-AHEAD OK" in s12 and "queue 0" not in s12, s12
        s13 = render(fc_inst, {"FC": {"stars": []}}, fc_cat, now="T", gaps=set(), queue={})
        assert "ravi-reviewer FC 0/2 (open 0 + queued 0)" in s13, s13
        assert "RED LANE EMPTY ravi-reviewer" in s13, s13
        s14 = render(fc_inst, {"FC": {"stars": []}}, fc_cat, now="T", gaps=set(),
                     queue={("FC", "ravi"): 1})
        assert "ravi-reviewer FC 1/2 (open 0 + queued 1)" in s14, s14
        assert "RED LANE EMPTY ravi-reviewer" in s14 and "queue 0" not in s14, s14
        s15 = render(fc_inst, {"FC": {"stars": []}}, fc_cat, now="T", gaps=set(),
                     queue={("FC", "noema"): 2})
        assert "ravi-reviewer FC 0/2 (open 0 + queued 0)" in s15, s15
        assert "RED LANE EMPTY ravi-reviewer" in s15, s15
        # 27b HELD-BY-DESIGN (r-1624/n-2430): owed type with a named held_on
        # on a non-terminal test copy reads HELD-BY-DESIGN, never RED/thin;
        # terminal-only or empty held_on still REDs (history is not a hold)
        hd_cat = {"HD": {"group": "asset", "default_lane": "builder"}}
        hd_held = [{"type_id": "HD", "instance_id": "HD-U12-noema-R13",
                    "lifecycle": "HELD", "side": "noema", "run_kind": "test",
                    "held_on": "PDF focus Hadi 2026-12-16 23:28 - asset rounds wait"}]
        s_hd = render(hd_held, {"HD": {"stars": [1]}}, hd_cat, now="T", gaps=set())
        assert "HELD-BY-DESIGN HD: owed depth ravi-builder 0/2" in s_hd, s_hd
        assert "PDF focus Hadi" in s_hd and "RED LANE EMPTY ravi" not in s_hd, s_hd
        assert "per-lane owed" not in s_hd and "MINT-AHEAD THIN" not in s_hd, s_hd
        hd_term = [dict(hd_held[0], lifecycle="CANCELLED")]
        s_ht = render(hd_term, {"HD": {"stars": [1]}}, hd_cat, now="T", gaps=set())
        assert "HELD-BY-DESIGN" not in s_ht and "RED LANE EMPTY ravi-builder" in s_ht, s_ht
        hd_esc = [dict(hd_held[0], lifecycle="ESCALATED",
                       held_on="waits PDF-STAMP80-U6-ravi-R1 DONE")]
        s_he = render(hd_esc, {"HD": {"stars": [1]}}, hd_cat, now="T", gaps=set())
        assert "HELD-BY-DESIGN HD" in s_he and "RED LANE EMPTY ravi" not in s_he, s_he
        hd_empty = [dict(hd_held[0], held_on="''")]
        s_hx = render(hd_empty, {"HD": {"stars": [1]}}, hd_cat, now="T", gaps=set())
        assert "HELD-BY-DESIGN" not in s_hx and "RED LANE EMPTY ravi-builder" in s_hx, s_hx
        # 28 C156 unlocks computed from ready_when, never mint-planning prose:
        # UP named whole-token by DOWN-A/DOWN-B = 2; its self-mention and
        # DOWN-C's instance-id prefix (UP-U1-ravi-R1) never count; LONE named
        # by nobody (LONE-EXTRA is a different token) = 0; inside the pdf
        # group UP ranks above LONE despite alphabetical order.
        cat28 = {"UP": {"group": "pdf", "ready_when": "UP instance DONE (self-mention)"},
                 "LONE": {"group": "pdf", "ready_when": "clock wake"},
                 "DOWN-A": {"group": "asset", "ready_when": "UP instance DONE at sha"},
                 "DOWN-B": {"group": "asset", "ready_when": "depends_on UP, LONE-EXTRA DONE"},
                 "DOWN-C": {"group": "asset", "ready_when": "UP-U1-ravi-R1 DONE"}}
        unl28 = unlocks(cat28)
        assert unl28["UP"] == ["DOWN-A", "DOWN-B"] and unl28["LONE"] == [], unl28
        s16 = render([], {}, cat28, now="T", gaps=set())
        nxt16 = s16.split("## NEXT-TO-TEST")[1]
        assert "- UP (pdf/?) unlocks 2 (DOWN-A, DOWN-B)" in nxt16, s16
        assert "- LONE (pdf/?) unlocks 0" in nxt16, s16
        assert nxt16.index("- UP ") < nxt16.index("- LONE "), s16  # rank by unlocks desc
        assert "set at mint planning" not in s16, s16
        # objquest1 plants: honest current passes, header-only splice
        # refuses, stale body refuses. objquest31: header carries a
        # fresh generated stamp (render now="T" is unparseable by
        # design and must refuse, plant 51).
        from datetime import timedelta as _td31
        _now31 = datetime(2026, 12, 17, 4, 0, tzinfo=timezone.utc)
        _hdr = lambda mins: ("# PIPELINE — testing / graduated / next (generated "
            + (_now31 - _td31(minutes=mins)).strftime("%Y-%m-%dT%H:%M:%SZ")
            + " by core/jobs/pipeline.py; do not hand-edit)\n")
        _body = "\n".join(l for l in s.splitlines() if not l.startswith("# PIPELINE")) + "\n"
        _fresh = _hdr(5) + _body
        assert check_verdict(_fresh, s, now=_now31)[0] == 0  # 49 fresh stamp passes
        assert check_verdict(_fresh + "# PIPELINE — second generation\n", s, now=_now31)[0] == 1
        assert check_verdict(_fresh + "stale row\n", s, now=_now31)[0] == 1
        _stale = _hdr(25) + _body
        _c31, _m31 = check_verdict(_stale, s, now=_now31)
        assert _c31 == 1 and "STALE print" in _m31 and "25 min ago" in _m31  # 50 stale print refuses even when body matches
        assert check_verdict(s, s, now=_now31)[0] == 1  # 51 unparseable stamp refuses fail-closed
        # objquest2 plants: quote-time ledger freshness gate
        from datetime import timedelta
        _now = datetime(2026, 12, 16, 22, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_types", "_plan_jobs"))
            _lp = os.path.join(td, "job_types", "_plan_jobs", "star_ledger.json")
            json.dump({"generated": (_now - timedelta(minutes=5)).isoformat(), "jobs": []}, open(_lp, "w"))
            assert ledger_freshness(td, [], now=_now)[0]  # 32 fresh passes
            json.dump({"generated": (_now - timedelta(minutes=32)).isoformat(), "jobs": []}, open(_lp, "w"))
            assert ledger_freshness(td, [], now=_now)[0]  # 32b 32m passes under n-2260 60m bound (refused at old unsourced 20, A-45)
            json.dump({"generated": (_now - timedelta(minutes=64)).isoformat(), "jobs": []}, open(_lp, "w"))
            _f, _r = ledger_freshness(td, [], now=_now)
            assert not _f and "64 min ago" in _r  # 33 planted 16:26-ledger case refuses
            json.dump({"generated": (_now - timedelta(minutes=10)).isoformat(), "jobs": []}, open(_lp, "w"))
            _f, _r = ledger_freshness(td, [{"instance_id": "ASSET-PLAN-U2-noema-R6",
                "run_kind": "test", "lifecycle": "DONE",
                "done_at": (_now - timedelta(minutes=3)).isoformat()}], now=_now)
            assert not _f and "ASSET-PLAN-U2-noema-R6" in _r  # 34 DONE-after-ledger refuses
            assert ledger_freshness(td, [{"instance_id": "P-PROD", "run_kind": "production",
                "lifecycle": "DONE", "done_at": _now.isoformat()}], now=_now)[0]  # 35 prod DONE quiet
            json.dump({"jobs": []}, open(_lp, "w"))
            assert not ledger_freshness(td, [], now=_now)[0]  # 36 missing stamp fail-closed
        # queueR317 plants: deviation consumer -- honest top10/queue
        # passes, queue-head drift refuses through the --check wiring
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "plan"))
            _ids = [f"C{100 + i}" for i in range(10)]
            # objquest31: plant carries bound deviation headline
            # (objquest30 gate) -- checker changed, consumer plant
            # had gone stale and selftest failed at plant 37.
            open(os.path.join(td, "plan", "DEVIATION_TOP10.md"), "w").write(
                "Deviation 249/419\n" + "\n".join(
                    f"| {n} | {c} concept | both | o | d | OPEN |"
                    for n, c in enumerate(_ids, 1)))
            json.dump({"t": "2026-12-16T20:00", "source": "deviation 249/419 plant",
                       "hadi_gated_excluded": ["C018"], "queue": _ids},
                      open(os.path.join(td, "plan", "deviation_queue.json"), "w"))
            # queueR375 glossary binding: honest plant must carry glossary
            # truth 249 PARTIAL of 419, else consumer refuses unbound
            # (watchdog0438: plant 37 stale, selftest red at head)
            json.dump({"concepts": [{"id": f"C{i}", "status": "PARTIAL" if i < 249
                                     else "IMPLEMENTED"} for i in range(419)]},
                      open(os.path.join(td, "plan", "glossary.json"), "w"))
            assert deviation_consumer(td)[0] == 0  # 37 honest passes
            json.dump({"t": "2026-12-16T20:00", "source": "deviation 249/419 plant",
                       "hadi_gated_excluded": ["C018"], "queue": _ids[::-1]},
                      open(os.path.join(td, "plan", "deviation_queue.json"), "w"))
            _vc, _vm = deviation_consumer(td)
            assert _vc == 1 and "two truths" in _vm  # 38 drift refuses
        # 39 MAIN-2021p: own-side IN_REVIEW/SEALED test runs fill depth, never claimable
        ir_inst = [{"type_id": "FC", "instance_id": f"FC-U{n}-ravi-R{n}", "lifecycle": lc,
                    "side": "ravi", "default_lane": "reviewer", "run_kind": "test"}
                   for n, lc in ((9, "IN_REVIEW"), (12, "SEALED"))] + fc_inst
        s39 = render(ir_inst, {"FC": {"stars": []}}, fc_cat, now="T", gaps=set(), queue={})
        assert "ravi-reviewer FC" not in s39 and "RED LANE EMPTY ravi-reviewer" not in s39, s39
        assert "ravi-reviewer 0" in s39, s39   # depth 2/2, claimable 0 (IN_REVIEW never pickable)
        assert not pickable_lanes(ir_inst[0])
        # queueR322 plants: mirror consumer -- honest pair passes,
        # unwired rule refuses, missing file refuses fail-closed
        import mirror_check as _mc
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "core", "jobs"))
            os.makedirs(os.path.join(td, "context"))
            # watchdog0438: LOCAL_ONLY grew (claim/lifecycle/...); honest
            # plant must wire REQUIRED+LOCAL_ONLY and bg.validate, as
            # mirror_check's own selftest does, else plant 40 stale-red
            _batch = ("def validate(paths):\n    errs = []\n"
                      + "".join(f"    errs += {fn}(paths)\n"
                                for fn in _mc.REQUIRED + _mc.LOCAL_ONLY)
                      + "    return errs\n"
                      "def expiry_errs(paths):\n"
                      "    if p.endswith(\"batch_gate.py\") or p.endswith(\"jobcommit.py\"):\n"
                      "        continue\n")
            _job = ("_pys = [r for r in rels if r not in "
                    "('context/jobcommit.py', 'core/jobs/batch_gate.py')]\n"
                    + "".join(f"mirror_errs += bg.{fn}(manifest)\n" for fn in _mc.REQUIRED)
                    + "errs = bg.validate(manifest, pool, contents)\n")
            open(os.path.join(td, "core", "jobs", "batch_gate.py"), "w").write(_batch)
            open(os.path.join(td, "context", "jobcommit.py"), "w").write(_job)
            assert mirror_consumer(td)[0] == 0  # 40 honest passes
            open(os.path.join(td, "context", "jobcommit.py"), "w").write(
                _job.replace("bg.registry_errs(", "bg.other("))
            _mc_code, _mc_msg = mirror_consumer(td)
            assert _mc_code == 1 and "registry_errs not wired" in _mc_msg  # 41 unwired refuses
            os.unlink(os.path.join(td, "context", "jobcommit.py"))
            assert mirror_consumer(td)[0] == 1  # 42 missing refuses fail-closed
        # 43 coverage-complete caught up (Hadi 19:00, A-40 ASSET-PLAN
        # shape, restored MAIN-2042f): graduated, 0 production-kind
        # instances, coverage owed 5 minted 5 done 5 gaps 0 (test-kind
        # DONE covers) -> no RED, caught-up counts covered DONE;
        # gaps > 0 -> RED stays; owed_rule False -> RED stays
        cov24 = {"G-NOPROD": {"owed": 5, "minted": 5, "done": 5, "gaps": 0,
                              "held_gaps": 0, "owed_rule": True},
                 "G-HELD": {"owed": 0, "minted": 0, "done": 0, "gaps": 0,
                            "held_gaps": 0, "owed_rule": True},
                 "G-PROD": {"owed": 1, "minted": 1, "done": 1, "gaps": 0,
                            "held_gaps": 0, "owed_rule": True}}
        s7d = render(inst24, led24, cat24, now="T", gaps=set(),
                     holds={"G-HELD": {}}, coverage=cov24)
        assert "RED GRADUATED NO PRODUCTION" not in s7d, s7d
        assert "PRODUCTION CAUGHT UP: 3 graduated type(s), 6 production DONE" in s7d, s7d
        cov24e = dict(cov24, **{"G-NOPROD": {"owed": 5, "minted": 3, "done": 3,
                                             "gaps": 2, "held_gaps": 0,
                                             "owed_rule": True}})
        s7e = render(inst24, led24, cat24, now="T", gaps=set(),
                     holds={"G-HELD": {}}, coverage=cov24e)
        assert "RED GRADUATED NO PRODUCTION G-NOPROD" in s7e \
            and "coverage gaps 2 of owed 5" in s7e, s7e
        cov24f = dict(cov24, **{"G-NOPROD": {"owed": 0, "minted": 0, "done": 0,
                                             "gaps": 0, "held_gaps": 0,
                                             "owed_rule": False}})
        s7f = render(inst24, led24, cat24, now="T", gaps=set(),
                     holds={"G-HELD": {}}, coverage=cov24f)
        assert "RED GRADUATED NO PRODUCTION G-NOPROD" in s7f, s7f

        # queueR327 plants: skill-bias consumer -- audit counts debt
        # without refusing, missing skills refuse fail-closed
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_types", "_skills"))
            open(os.path.join(td, "job_types", "_skills",
                              "X.skill.md"), "w").write(
                "- Use a warm palette and centred composition.\n")
            _sc, _sm = skill_bias_consumer(td)
            assert _sc == 0 and "1 violation(s) across 1 skill" in _sm  # 44 debt counted
            os.unlink(os.path.join(td, "job_types", "_skills", "X.skill.md"))
            assert skill_bias_consumer(td)[0] == 1  # 45 missing refuses
        # A-82 plant: lifecycle authoritative over done_at/status/history;
        # trailing comment on lifecycle must not mint a phantom state
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_instances"))
            open(os.path.join(td, "job_instances", "FC-U12-noema-R4.md"),
                 "w").write(
                "---\ntype_id: FC\ninstance_id: FC-U12-noema-R4\n"
                "lifecycle: SUBMITTED # cross-review owed\nstatus: DONE\n"
                "done_at: '2026-12-17T00:20:05+00:00'\nhistory:\n"
                "- 2026-12-17T00:56:14+00:00 IN_REVIEW->DONE\n---\n")
            _i82, _l82, _c82, _d82, _q82, _h82 = collect(plans=td)
            assert _i82[0]["lifecycle"] == "SUBMITTED", _i82  # 46
            s82 = render(_i82, {}, {"FC": {"group": "pdf"}}, now="T")
            assert "Instances 1: SUBMITTED 1" in s82, s82
            assert "awaiting review 1" in s82, s82
        # objquest29 plants: isolation consumer
        assert isolation_consumer()[0] == 0  # 47 honest plant proof
        class _BrokenIso:
            @staticmethod
            def check(b, a, allow, deps): return [], []
        _ic, _im = isolation_consumer(iso=_BrokenIso)
        assert _ic == 1 and "silent" in _im, _im  # 48 broken refuses
        # C415 plants: layer-role consumer -- complete surfaces pass,
        # a dropped role line refuses fail-closed
        import layer_role_check as _lrc
        with tempfile.TemporaryDirectory() as td:
            for _rel, _needles in _lrc.SURFACES.items():
                _p = os.path.join(td, _rel)
                os.makedirs(os.path.dirname(_p), exist_ok=True)
                open(_p, "w").write(" ".join(_needles))
            assert layer_role_consumer(td)[0] == 0  # C415 honest passes
            open(os.path.join(td, "job_types/_skills/ASSET-PLAN.skill.md"),
                 "w").write("role lines dropped")
            assert layer_role_consumer(td)[0] == 1  # C415 dropped refuses
        # objquest79 plants: review-overdue RED line
        _ir = [{"type_id": "FC", "instance_id": "FC-U9-ravi-R7", "lifecycle": "IN_REVIEW",
                "side": "ravi", "history": ["2026-12-17T05:37:57+00:00 SUBMITTED->IN_REVIEW stamp"]},
               {"type_id": "FC", "instance_id": "FC-U6-ravi-R8", "lifecycle": "IN_REVIEW",
                "side": "ravi", "history": ["2026-12-17T06:50:02+00:00 SUBMITTED->IN_REVIEW stamp"]},
               {"type_id": "FC", "instance_id": "FC-U1-ravi-R1", "lifecycle": "IN_REVIEW",
                "side": "ravi", "history": []}]
        _s79 = render(_ir, {}, {"FC": {"group": "pdf"}}, now="2026-12-17T07:09:00Z")
        assert "RED REVIEW OVERDUE 2" in _s79 and "FC-U9-ravi-R7 IN_REVIEW 91m" in _s79, _s79  # 52 breach named+aged
        assert "FC-U6-ravi-R8" not in _s79.split("RED REVIEW OVERDUE")[1].split("\n")[0], _s79  # 53 fresh not overdue
        assert "FC-U1-ravi-R1 IN_REVIEW since-unknown" in _s79, _s79  # 54 unknown never dropped
        # objquest83 plants: already-minted fill nets no queued depth
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_instances"))
            os.makedirs(os.path.join(td, "job_types", "_plan_jobs"))
            open(os.path.join(td, "job_instances", "FC-U9-ravi-R3.md"), "w").write(
                "---\ntype_id: FC\ninstance_id: FC-U9-ravi-R3\nlifecycle: CLAIMABLE\n---\n")
            json.dump({"queue": [
                {"type": "FC", "fill": {"instance_id": "FC-U9-ravi-R3", "side": "ravi", "run_kind": "test"}},
                {"type": "FC", "fill": {"instance_id": "FC-U12-ravi-R4", "side": "ravi", "run_kind": "test"}},
            ]}, open(os.path.join(td, "job_types", "_plan_jobs", "mint_queue.json"), "w"))
            _q83 = collect(plans=td)[4]
            assert dict(_q83) == {("FC", "ravi"): 1}, _q83  # 55 stale excluded, fresh kept
        # objquest85 plants: pickup funnel counts every stage once
        _if = [{"type_id": "FC", "instance_id": f"FC-{n}", "lifecycle": lc, "side": "noema"}
               for n, lc in enumerate(["CLAIMABLE", "CLAIMED", "RUNNING", "IN_REVIEW", "DONE", "HELD"])]
        _sf = render(_if, {"FC": {"stars": [1, 2]}}, {"FC": {"group": "pdf"}},
                     now="2026-12-17T07:33:00Z", queue={("FC", "noema"): 3})
        assert "PICKUP FUNNEL: queued 3 (test 3 + production 0) -> pending 0 -> claimable 1 -> picked 2 -> awaiting-review 1 -> done 1 | held 1 | blocked 0 | stars 2/5" in _sf, _sf  # 56 funnel exact
        assert "PICKUP FUNNEL: queued 0 (test 0 + production 0)" in render([], {}, {}, now="2026-12-17T07:33:00Z"), "empty"  # 57 empty never crashes
        _sp = render(_if, {"FC": {"stars": [1, 2]}}, {"FC": {"group": "pdf"}},
                     now="2026-12-17T07:33:00Z",
                     queue={("FC", "noema"): 3, ("__reservoir_production__", "pool"): 40})
        assert "PICKUP FUNNEL: queued 43 (test 3 + production 40)" in _sp, _sp  # 58 production reservoir visible in funnel
        _ip = _if + [{"type_id": "FC", "instance_id": f"FC-P{n}", "lifecycle": lc, "side": "noema"}
                     for n, lc in enumerate(["PENDING", "PENDING", "BLOCKED", "ESCALATED"])]
        _spp = render(_ip, {"FC": {"stars": [1, 2]}}, {"FC": {"group": "pdf"}},
                      now="2026-12-17T07:33:00Z", queue={("FC", "noema"): 3})
        assert "-> pending 2 -> claimable 1" in _spp and "| blocked 2 |" in _spp, _spp  # 59 pending/blocked stages visible
        # 60-61 objquest96: generation gate refuses on red selftest,
        # passes on green, and never recurses into itself.
        _gc, _gm = selftest_gate([], runner=lambda: (1, "plant red"), env={})
        assert _gc == 1 and "REFUSED pipeline selftest red" in _gm, _gm
        assert selftest_gate([], runner=lambda: (0, "ok"), env={})[0] == 0
        assert selftest_gate(["--selftest"], runner=lambda: (1, "x"),
                             env={})[0] == 0
        # 62 objquest105: env marker no longer skips a red selftest.
        assert selftest_gate([], runner=lambda: (1, "x"),
                             env={"PIPELINE_SELFTEST_GATE": "done"})[0] == 1
        # 63 objquest113: malformed side/run_kind labels never crash
        # render; the mint fault is named RED UNPICKABLE instead.
        _sbad = render([{"type_id": "BP", "instance_id": "BP-U1-R1",
                         "lifecycle": "CLAIMABLE", "side": [],
                         "run_kind": ["production"],
                         "default_lane": "builder"}],
                       {"BP": {"stars": [1]}},
                       {"BP": {"group": "asset",
                               "default_lane": "builder",
                               "side_chats": ["builder"]}},
                       now="T", gaps=set())
        assert "Claimable now 1 (noema/test 0, ravi/test 0, ?/? 1)" in _sbad, _sbad
        assert "RED UNPICKABLE CLAIMABLE 1: BP-U1-R1" in _sbad, _sbad
        print("pipeline selftest 63/63 PASS"); return 0
    _gc, _gm = selftest_gate(argv)
    if _gm: print(_gm)
    if _gc: return _gc
    _inst, _ledger, _catalog, _drafts, _queue, _holds = collect()
    _fresh, _why = ledger_freshness(PLANS, _inst)
    if not _fresh:
        print(_why); return 7
    # coverage summary decides caught-up vs RED for graduated types with
    # no production-kind instances (A-40); unreadable coverage -> None,
    # render keeps the RED (fail visible, never silently caught up)
    try:
        import coverage as _coverage_mod
        _cov = _coverage_mod.compute(_coverage_mod.load())["summary"]
    except Exception as _e:
        print(f"coverage unreadable ({_e}); graduated-no-production REDs stand")
        _cov = None
    text = render(_inst, _ledger, _catalog, drafts=_drafts, queue=_queue, holds=_holds,
                  coverage=_cov, parks=load_parks())
    dest = os.path.join(PLANS, "plan", "PIPELINE.md")
    if "--check" in argv:
        try: cur = open(dest, encoding="utf-8").read()
        except OSError: print("PIPELINE.md missing"); return 1
        code, msg = check_verdict(cur, text); print(msg)
        if code: return code
        # objquest9: duplicate-dashboard consumer -- quoting state
        # refuses while OBJECT_DASHBOARD_noema.md carries drops beside
        # canonical OBJECT_DASHBOARD.md (drop 9 red, dashboard_check.py).
        import dashboard_check
        dcode, dmsg = dashboard_check.verdict(PLANS); print(dmsg)
        # objquest10: blind-claim consumer -- quoting state from a tree
        # whose sync set never fetched plans/hq/_workclaims/ refuses;
        # claim-first cannot bind locks the claimant cannot see.
        import workclaim_check
        wcode, wmsg = workclaim_check.verdict(PLANS); print(wmsg)
        # objquest11: resp-debt consumer -- census counted missing
        # resps (watchdog1813/1828) and r-1272 accepted it into
        # generation, but no consumer ran it; Noema-lane debt
        # pick-blocks that lane, so quoting state refuses on it.
        import resp_debt_check
        rcode, rmsg = resp_debt_check.verdict(PLANS); print(rmsg)
        # queueR317: deviation consumer (objquest20 owed wiring).
        vcode, vmsg = deviation_consumer(PLANS); print(vmsg)
        # queueR322: mirror consumer (objquest23 owed wiring).
        mcode, mmsg = mirror_consumer(PLANS); print(mmsg)
        # queueR327: skill-bias consumer (orphan checker wiring).
        scode, smsg = skill_bias_consumer(PLANS); print(smsg)
        icode, imsg = isolation_consumer(); print(imsg)
        # C415: layer-role consumer (DEV-2344a).
        lcode, lmsg = layer_role_consumer(PLANS); print(lmsg)
        return dcode or wcode or rcode or vcode or mcode or scode or icode or lcode
    write_atomic(dest, text)
    print(f"wrote {dest} ({len(text.splitlines())} lines)")
    # A-86: GRADUATED_COVERAGE.md sat 4h+ stale beside a fresh PIPELINE.md; regenerate it from the same run
    try:
        from datetime import datetime as _dt, timezone as _tz
        _coverage_mod.write_outputs(_coverage_mod.compute(_coverage_mod.load()), _dt.now(_tz.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print("wrote plan/GRADUATED_COVERAGE.md + plan/coverage.json")
    except Exception as _e:
        print(f"GRADUATED_COVERAGE.md not regenerated ({_e}); file is stale, coverage.py --write owed")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
