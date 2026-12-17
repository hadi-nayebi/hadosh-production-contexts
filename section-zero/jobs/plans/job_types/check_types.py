#!/usr/bin/env python3
"""Validate written job-type files against TEMPLATE.md (Hadi 2026-12-15 01:53/01:59).

Checks, per file with `type_id:` front matter:
- required type fields present (incl. standards_groups: keys only, never values)
- estimated_minutes <= size_bucket in {5,10,20,30,60}; kill_at_minutes == 2*bucket
- body sections 1..5 present (Start/Context/Steps/Done-check/Report)
- instance fields empty in the type file
- video-agnostic: no video names/numbers (Section Zero, beat ids, 13-arrow)
- C138 graduated mark: a star-ledger-graduated type carries graduated_version/at matching the ledger; an unbacked mark refuses (GAPS-2336)
Exit 1 with one line per defect. --test runs planted bad/good cases.

GATES (2026-12-15, rejection analysis: ~35% of 1,162 review change lines were three mechanical defects).
WARN by default (printed, exit unchanged); --strict turns every WARN into a defect (exit 1):
- W-EST    estimated_minutes != sum of the step minutes in "## 3. Steps" (the minute target of a step = the LAST
           "(N min)" on its line, so sub-step lists ending in a total are not double counted; TEMPLATE states no
           tolerance, so equal). Steps with no minutes and variable steps ("(~duration_s + 2 min)") are named.
- W-NOTE   an hq-note deliverable (kind hq_note or a plans/hq/<inbox>/ path) whose check calls no note-proof mode
           (plans/core/jobs/note_check.py, or an existing <x>_checks.py *note mode): `test -s`/grep only.
- W-EQUAL  an asset_checks deliverable check whose --equal pairs are comma-joined (k=v,k=v): asset_checks splits
           --equal on ';', so a comma form refuses every correct note and no instance can seal (LIVE-PROMOTE v4,
           HARDENING all-types sweep wake1938: 0 current types, gate so it cannot recur). Use 'k=v;k=v'.
- W-FILL   a <placeholder> used in a deliverable check/path is not named in instance_fill (82 of 141 "fill/paths"
           review lines were "resolve <x> in instance_fill"), or a file deliverable is missing from a spelled-out
           target_files=[...] (written output not in targets = commit_check refusal; an input proof says so with `input: true` on the deliverable). The job file and the inbox note are NOT required in
           target_files: git_schema submit commits [job_file, target_files, inbox_file] and commit_check allows all three.
- W-FONT   a type line naming a caption_font default that differs from the standards caption_font value
           (A-214: PDF-ASSEMBLE v13 still said "default DejaVuSans" after V44 pinned PatrickHand-Regular;
           mint refuses the pin, but the stale type text teaches every reader the banned default).
- W-LAYER  a worker-role type (default_lane builder|condenser) whose body tells the worker to do a step that belongs to
           another layer (Hadi 2026-12-15 23:06/23:26/23:57): team/HQ posting (team_post, hq_append, HQ.json), sending
           or voicing anything to Hadi or Noema, or deciding a review verdict/rerun. Why: the worker has one job's
           context; the side-chat agent (a different session) is the first review and owns communication; the lead owns
           Hadi and cross-lead review. Lines saying never/not/agent/lead are allowed (they restate the boundary).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
REQUIRED = ["type_id","title","group","version","status","kind","owner","default_lane",
            "ready_when","pick_when","do_not_pick_when","inputs","output",
            "estimated_minutes","size_bucket","kill_at_minutes","reviewer",
            "review_method","film_or_system","side_chats","standards_groups","instance_fill"]
SECTIONS = ["## 1. Start","## 2. Context","## 3. Steps","## 4. Done-check","## 5. Report"]
VIDEO_SPECIFIC = [r"section zero", r"\bB0\d\d\b", r"13[- ]arrow", r"slot[- ]machine"]
BUCKETS = {5,10,20,30,60}
LANE_ROLES = {"builder","reviewer","condenser","lead"}  # roles only; lanes.yaml maps role -> each lead's side chats (Noema review 2026-12-15)
TEAM_LANES = {"execute","context","learning","reviews","teamwork","dashboard","converge","dispatcher","storage","noema","ravi"}
GROUPS = {"transcript","audio","visual","structure"}
FLOWS = {"conversation->standards","transcript","transcript->PDF","PDF->assets","assets->JSON","assets+PDF->JSON",
         "JSON->live","A/B","review","ops","transcript->assets","assets->assets"}   # agreed list; assets+PDF->JSON added r-686; transcript->assets + assets->assets added queueQ2 (O5 pack A D1)
COMPARTMENTS = {"video","unit","segment","scene","beat","none"}
CMD_PREFIX = ("python3 ","test ","bash ","sh ","jq ","git ","cmp ","diff ","ffprobe ","grep ")  # a check is a command, never prose

def deliverable_errs(name, raw):
    """n-1654 follow-up: parse deliverables as YAML (flow or JSON style) instead of regex; every deliverable
    carries a runnable `check` that proves the deliverable itself (not the type file), with its operands."""
    import shlex, yaml
    errs = []
    try:
        ds = yaml.safe_load(raw) if raw.strip() else None
    except yaml.YAMLError as e:
        return [f"{name}: deliverables not parseable: {str(e).splitlines()[0]}"]
    if not isinstance(ds, list) or not ds:
        return [f"{name}: no deliverables"]
    for i, d in enumerate(ds):
        chk = d.get("check") if isinstance(d, dict) else None
        if not isinstance(chk, str) or not chk.strip():
            errs.append(f"{name}: deliverable {i} has no check command" + (" (has 'prove' instead)" if isinstance(d, dict) and "prove" in d else "")); continue
        c = chk.strip()
        if not c.startswith(CMD_PREFIX):
            errs.append(f"{name}: deliverable {i} check is prose, not a command: '{c[:50]}'"); continue
        if "check_types.py" in c:
            errs.append(f"{name}: deliverable {i} check proves the type file, not the deliverable"); continue
        try: argv = shlex.split(c)
        except ValueError: argv = c.split()
        ops = [a for a in argv[1:] if not a.startswith("-")]
        if argv[0] == "test" and not ops:
            errs.append(f"{name}: deliverable {i} check '{c}' has no operand")
        if argv[0] == "grep" and len(ops) < 2:
            errs.append(f"{name}: deliverable {i} check '{c[:50]}' greps no file")
    return errs

STEP_MIN = re.compile(r'(?:~|≤|<=|about\s+)?\s*(\d+(?:\.\d+)?)\s*(?:own\s+)?min(?:ute)?s?\b', re.I)
VARIABLE_MIN = re.compile(r'[a-z_]{3,}\s*[+*]\s*\d+(?:\.\d+)?\s*(?:own\s+)?min', re.I)
INSTANCE_TOKENS = {"instance_id","type_version","lifecycle","held_on","objective","source","scope","target_files","target_paths",
                   "may_create_paths","parent_instance","redo_of","deadline","claimed_by","maker_run","claimed_at","lead_inbox"}
NOTE_PATH = re.compile(r'plans/hq/(<lead_inbox>|inbox_\w+|team_\w+)/')   # notes, not hq records (comms/plan/queue files have their own record modes)
NOTE_PROOF = re.compile(r'note_check\.py|\b\w+_checks?\.py\s+[\w-]*note\b')

def step_minutes(body):
    """(sum, [(step_no, minutes|None)], variable) for top-level numbered steps in '## 3. Steps'."""
    m = re.search(r'^## 3\. Steps[^\n]*\n(.*?)(?=^## 4\.|\Z)', body, re.S | re.M)
    if not m: return None, [], False
    steps, variable = [], False
    for line in m.group(1).splitlines():
        s = re.match(r'^(\d+)\.\s', line)
        if not s: continue
        pars = [p for p in re.findall(r'\(([^()]*)\)', line) if STEP_MIN.search(p)]
        if pars:
            variable |= bool(VARIABLE_MIN.search(pars[-1])); val = float(STEP_MIN.search(pars[-1]).group(1))
        else:
            mm = STEP_MIN.search(line); val = float(mm.group(1)) if mm else None
        steps.append((int(s.group(1)), val))
    return sum(v for _, v in steps if v is not None), steps, variable

LAYER_BAD = re.compile(r"team_post|hq_append|HQ\.json|voice note|send (?:the |a |it |this )?\S* ?(?:to|with) (?:Hadi|Noema)|message (?:Hadi|Noema)|(?:decide|choose) (?:accept|reject|rerun)", re.I)
LAYER_CLAIM = re.compile(r"jobs\.py claim|write `?claimed_by`?", re.I)
LAYER_INBOX = re.compile(r"note to the lead inbox|<lead_inbox>", re.I)
LAYER_FM_INBOX = re.compile(r"plans/hq/<lead_inbox>/<instance_id>-submit\.md")
LAYER_OK = re.compile(r"\b(?:never|not|no|agent|lead|reviewer)\b", re.I)
def layer_warn(name, text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m: return []
    lane = (re.search(r"^default_lane:\s*(\w+)", m.group(1), re.M) or [None, ""])[1]
    if lane not in ("builder", "condenser"): return []
    out = []
    # MINTGATE (Hadi 2026-12-17 01:24 audit): body-only scan missed the real
    # writer -- a deliverable/target_files entry plans/hq/<lead_inbox>/<id>-submit.md
    # in front matter is minted into every instance and the worker writes it
    # there (PDF-ASSEMBLE-U6-ravi-REG3-submit.md landed in inbox_ravi). Flag it
    # so the type joins LAYER_MIGRATION and moves at its next bump.
    if LAYER_FM_INBOX.search(m.group(1)):
        out.append(f"W-LAYER {name}: front matter deliverable/target_files puts the submit note in plans/hq/<lead_inbox>/ — the submit record belongs in plans/job_instances/<instance_id>.files/submit.md (move at next version; readers of the old path move with it)")
    for n, line in enumerate(text[m.end():].splitlines(), 1):
        hit = LAYER_BAD.search(line)
        if hit and not LAYER_OK.search(line):
            out.append(f"W-LAYER {name}: body line {n} gives the worker another layer's step ('{hit.group(0)}') — move it to the side-chat agent (OPS-LANE-RESPOND) or the lead")
        if LAYER_CLAIM.search(line) and not LAYER_OK.search(line):
            out.append(f"W-LAYER {name}: body line {n} tells the worker to claim — lane_wake already claimed it (the picker is the only claimer); the step should verify claimed_by instead")
        if LAYER_INBOX.search(line):
            out.append(f"W-LAYER {name}: body line {n} seals with a note into a lead inbox — the submit record belongs in plans/job_instances/<instance_id>.files/submit.md; the side-chat agent posts the pointer (lead inboxes are lead-to-lead only)")
    return out

def caption_font_standard():
    """Standards caption_font value (V44), or None when unreadable (no gate, never a false warn)."""
    for rel in ("../context/STANDARDS.json", "../context/STANDARDS.draft.json"):
        try: data = json.loads((ROOT / rel).read_text())
        except Exception: continue
        rows = data.get("visual", []) if isinstance(data, dict) else []
        for r in rows if isinstance(rows, list) else []:
            if isinstance(r, dict) and r.get("key") == "caption_font" and r.get("value"):
                return str(r["value"])
    return None

def font_warn(name, text, expected):
    if not expected: return []
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if "caption_font" not in line: continue
        for got in re.findall(r"default\s+([A-Z][A-Za-z0-9-]*)", line):
            if got != expected:
                out.append(f"W-FONT {name}: line {n} caption_font default {got} != standards caption_font {expected} (stale default teaches the banned pin; A-214)")
    return out

def warn_text(name, text):
    """The shared gates; returns ['W-EST ...', 'W-NOTE ...', 'W-EQUAL ...', 'W-FILL ...']."""
    import yaml
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m: return []
    fm, body = m.group(1), text[m.end():]
    fields = dict(re.findall(r"^([a-z_]+):\s*(.*)$", fm, re.M))
    if "type_id" not in fields: return []
    out = []
    try: est = int(fields.get("estimated_minutes", "").split("#")[0])
    except ValueError: est = None
    total, steps, variable = step_minutes(body)
    if variable:
        out.append(f"W-EST {name}: a step has a variable minute target; estimate not comparable (state the assumed minutes)")
    elif est is not None and total is not None:
        none = [n for n, v in steps if v is None]
        if none: out.append(f"W-EST {name}: steps {none} carry no '(N min)'")
        if abs(total - est) > 1e-9:
            out.append(f"W-EST {name}: estimated_minutes {est} != step sum {total:g} ({'+'.join(f'{v:g}' for _, v in steps if v is not None)})")
    try: ds = yaml.safe_load(fields.get("deliverables", "")) or []
    except yaml.YAMLError: ds = []
    dl = [d for d in ds if isinstance(d, dict)] if isinstance(ds, list) else []
    for i, d in enumerate(dl):
        if d.get("kind") == "hq_note" or NOTE_PATH.search(str(d.get("path", ""))):
            if not NOTE_PROOF.search(str(d.get("check", ""))):
                out.append(f"W-NOTE {name}: deliverable {i} proves its hq note with '{str(d.get('check',''))[:40]}…', not a note-proof mode (use plans/core/jobs/note_check.py)")
    for i, d in enumerate(dl):
        chk = str(d.get("check", ""))
        if "asset_checks" in chk:
            for arg in re.findall(r"--equal\s+('[^']*'|\"[^\"]*\"|\S+)", chk):
                if re.search(r",[a-z][a-z0-9_]*=", arg.strip("'\"")):
                    out.append(f"W-EQUAL {name}: deliverable {i} asset_checks --equal pairs are comma-joined ({arg[:60]}); asset_checks splits on ';' so correct notes refuse — use 'k=v;k=v'")
    fill = fields.get("instance_fill", "")
    declared = set(re.findall(r"[a-z][a-z0-9_]*", fill.lower())) | INSTANCE_TOKENS
    used = []
    for d in dl:
        for t in re.findall(r"<([a-z][a-z0-9_]*)>", str(d.get("check", "")) + " " + str(d.get("path", ""))):
            if t not in declared and t not in used: used.append(t)
    if used:
        out.append(f"W-FILL {name}: deliverable placeholders {['<'+t+'>' for t in used]} not resolved in instance_fill (mint cannot fill them)")
    tf = re.search(r'target_files\s*=\s*\[(.*?)\]', fill)
    if tf:
        spec = tf.group(1)
        for i, d in enumerate(dl):
            pth = str(d.get("path", "")).split("#")[0].strip()
            if d.get("input") is True: continue   # input proof: the job reads this file, never writes it (FIX-1521e)
            if d.get("kind") in ("file", "asset_manifest", "standards") and pth and "job_instances/" not in pth and pth not in spec and pth.replace("plans/", "", 1) not in spec:
                out.append(f"W-FILL {name}: deliverable {i} file {pth} not in target_files: add it, or mark it an input proof (done-check and deliverables must agree)")
    return out + layer_warn(name, text) + font_warn(name, text, caption_font_standard())

def check_text(name, text):
    errs = []
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return [f"{name}: no front matter"]
    fm, body = m.group(1), text[m.end():]
    keys = re.findall(r"^([a-z_]+):", fm, re.M)
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup: errs.append(f"{name}: duplicate front-matter keys {dup} (stale line beside its replacement)")
    fields = dict(re.findall(r"^([a-z_]+):\s*(.*)$", fm, re.M))
    if "type_id" not in fields:
        return []  # proposal/draft in another shape; not a written type yet
    for f in REQUIRED:
        if f not in fields:
            errs.append(f"{name}: missing {f}")
    try:
        est, bucket, kill = (int(fields[k]) for k in
                             ("estimated_minutes","size_bucket","kill_at_minutes"))
        if bucket not in BUCKETS: errs.append(f"{name}: bucket {bucket} not in {sorted(BUCKETS)}")
        if est > bucket: errs.append(f"{name}: estimated {est} > bucket {bucket}")
        if kill != 2*bucket: errs.append(f"{name}: kill {kill} != 2x bucket {bucket}")
    except (KeyError, ValueError):
        pass  # missing-field errors above already name it
    for g in re.findall(r'"([^"]+)"', fields.get("standards_groups","").split("#")[0]):
        if g not in GROUPS: errs.append(f"{name}: standards group '{g}' not in {sorted(GROUPS)}")
    flow = fields.get("info_flow","").split("#")[0].strip().strip('"')
    if flow and flow not in FLOWS: errs.append(f"{name}: info_flow '{flow}' not in agreed list")
    comp = fields.get("compartment","").split("#")[0].strip().strip('"')
    if comp and comp not in COMPARTMENTS: errs.append(f"{name}: compartment '{comp}' not in {sorted(COMPARTMENTS)}")
    errs += deliverable_errs(name, fields.get("deliverables", ""))
    for s in SECTIONS:
        if s not in body: errs.append(f"{name}: missing section {s}")
    for f in ("instance_id","lifecycle","claimed_by","run_kind"):   # run_kind (D21) is set at mint, never in the type
        if fields.get(f, '""') not in ('""', "''", ""):
            errs.append(f"{name}: instance field {f} not empty in type")
    if fields.get("group") != "tldr":  # phase-2 TLDR types are per-lead; catalog types are team-agnostic
        lane = fields.get("default_lane","").strip().strip('"').split("#")[0].strip()
        if lane and lane not in LANE_ROLES:
            errs.append(f"{name}: default_lane '{lane}' is not a role {sorted(LANE_ROLES)}")
        bad = TEAM_LANES & set(re.findall(r"[a-z_]+", fields.get("side_chats","").lower()))
        if bad:
            errs.append(f"{name}: side_chats names team lanes {sorted(bad)}; use roles")
    kinds = [k for k in ("claim","blocked","checkpoint","submit","review","killed",
                         "reactivate","invalidate","condense")
             if re.search(rf"^\s+{k}:", fm, re.M)]
    if len(kinds) >= 4:  # one default git_schema in TEMPLATE; types list only overrides (r-676)
        errs.append(f"{name}: git_schema repeats default kinds {kinds}; overrides only")
    for pat in VIDEO_SPECIFIC:
        if re.search(pat, text, re.I):
            errs.append(f"{name}: video-specific token /{pat}/ (types are video-agnostic)")
    return errs

# WAKEUP rename (Hadi 2026-12-16 22:19-22:22, D61): legacy id -> current id; the
# legacy file stays as an unlisted draft until phase 4 so the other side's lanes keep reading it.
RENAMED = {"OPS-LANE-TLDR": "OPS-LANE-WAKEUP"}


def with_renames(reviewed):
    return set(reviewed) | {RENAMED[r] for r in reviewed if r in RENAMED}


def catalog_phrase(written, assigned, reviewed):
    """Denominator rule (Ravi 2026-12-16): a type counts only with an
    ASSIGNMENT row AND a canonical cross-review; every other written
    type file is an unlisted draft (TLDR-NOEMA), named, never counted."""
    counted = set(written) & set(assigned) & set(reviewed)
    drafts = sorted(set(written) - counted)
    phrase = f"{len(counted)} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return phrase, counted, drafts

def ledger_graduated(path=None):
    """{type: (graduated_version, round_end)} from the star ledger, same derivation as
    lane_wake._graduated_version (last star round's single version; two versions = fail
    closed). Unreadable ledger = {} (no gate, never a false defect)."""
    try: doc = json.load(open(path or ROOT / "_plan_jobs" / "star_ledger.json"))
    except Exception: return {}
    out = {}
    for j in doc.get("jobs") or []:
        if j.get("graduated") is not True: continue
        runs = {r.get("instance"): str(r.get("version")) for r in j.get("runs") or []}
        for r in reversed([r for r in j.get("rounds") or [] if r.get("result") == "star"]):
            vers = {runs[i] for i in (r.get("ravi"), r.get("noema")) if i in runs}
            if len(vers) == 1: out[j["type"]] = (vers.pop(), r.get("end") or "")
            break
    return out

def grad_mark_errs(name, text, grads):
    """C138 graduation hand-off mark (GAPS-2336, Hadi 2026-12-16 19:51: a hand-off that
    leaves no mark on the instance/type in git did not happen). A type the star ledger
    calls graduated must carry graduated_version + graduated_at in its own front matter,
    matching the ledger; a mark the ledger does not back is a fake graduation."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m: return []
    fields = dict(re.findall(r"^([a-z_]+):\s*(.*)$", m.group(1), re.M))
    tid = fields.get("type_id", "").strip().strip('"')
    if not tid: return []
    gv = fields.get("graduated_version", "").split("#")[0].strip().strip('"')
    ga = fields.get("graduated_at", "").split("#")[0].strip().strip('"')
    if tid in grads:
        want_v, want_at = grads[tid]
        if not gv:
            return [f"{name}: {tid} graduated at v{want_v} in star ledger but type file carries "
                    f"no graduated_version/graduated_at mark (add graduated_version: {want_v} + "
                    f"graduated_at: \"{want_at}\")"]
        errs = []
        if gv != want_v:
            errs.append(f"{name}: graduated_version {gv} != star-ledger graduated version {want_v} for {tid}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})", ga):
            errs.append(f"{name}: {tid} graduated_at {ga!r} missing/not an ISO timestamp (ledger round end {want_at})")
        return errs
    if gv or ga:
        return [f"{name}: {tid} carries graduated_version/at but star ledger does not call it "
                f"graduated (fake graduation mark; remove it or earn the stars)"]
    return []

def main():
    if "--test" in sys.argv:
        # denominator plants: unlisted draft + listed-but-unreviewed excluded
        ph, ct, dr = catalog_phrase({"A", "B", "TLDR-NOEMA"}, {"A", "B"}, {"A"})
        assert ph == "1 counted + 2 unlisted drafts (B, TLDR-NOEMA)" and ct == {"A"} and dr == ["B", "TLDR-NOEMA"], ph
        ph2, _, dr2 = catalog_phrase({"A"}, {"A"}, {"A"})
        assert ph2 == "1 counted" and dr2 == [], ph2
        # WAKEUP rename plant: the renamed id counts on its legacy reviews; the legacy file is an unlisted draft
        ph3, ct3, dr3 = catalog_phrase({"OPS-LANE-WAKEUP", "OPS-LANE-TLDR"}, {"OPS-LANE-WAKEUP"}, with_renames({"OPS-LANE-TLDR"}))
        assert ct3 == {"OPS-LANE-WAKEUP"} and dr3 == ["OPS-LANE-TLDR"], ph3
        good = "---\n" + "\n".join(f"{f}: x" for f in REQUIRED) + \
               "\n" + \
               'instance_id: ""\nlifecycle: ""\nclaimed_by: ""\n---\n' + \
               "\n".join(SECTIONS) + "\n"
        good = good.replace("estimated_minutes: x","estimated_minutes: 4").replace("size_bucket: x","size_bucket: 5").replace("kill_at_minutes: x","kill_at_minutes: 10").replace("default_lane: x","default_lane: builder").replace(
              "group: x","group: json")
        good = re.sub(r"^deliverables: .*$", 'deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', good, flags=re.M) if "deliverables: " in good else good.replace("group: json", 'group: json\ndeliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]')
        bad = good.replace('instance_id: ""',
              'git_schema:\n  claim: {}\n  blocked: {}\n  submit: {}\n  review: {}\ninstance_id: ""').replace("standards_groups: x\n","").replace(
              "kill_at_minutes: 10","kill_at_minutes: 15").replace(
              "default_lane: builder","default_lane: context") + "\nSection Zero B035\n"
        assert check_text("good", good) == [], check_text("good", good)
        dup = good.replace("group: json", "group: json\ngroup: pdf")
        assert any("duplicate" in e for e in check_text("dup", dup)), check_text("dup", dup)
        got = check_text("bad", bad)
        assert len(got) >= 3, got
        b2 = good.replace('deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', '').replace("group: json", 'group: json\ninfo_flow: "JSON container"\ncompartment: scenes\ndeliverables: [{kind: file, path: "x", check: "pointer resolves"}, {kind: file, path: "y", check: "test -f"}]')
        got2 = check_text("bad2", b2)
        assert sum("info_flow" in e for e in got2) == 1 and sum("compartment" in e for e in got2) == 1 and sum("prose" in e for e in got2) == 1, got2
        assert sum("no operand" in e for e in got2) == 1, got2
        b3 = good.replace('deliverables: [{kind: file, path: "a", check: "test -f plans/a.md"}]', '').replace("group: json", 'group: json\ndeliverables: [{name: output, prove: "check_types.py exit 0"}, {"kind": "file", "path": "s", "check": "grep -q abc"}, {kind: f, path: z, check: "python3 plans/job_types/check_types.py"}, {kind: f, path: ok, check: "test -f plans/x.md"}]')
        got3 = check_text("bad3", b3)
        assert sum("no check" in e for e in got3) == 1 and sum("greps no file" in e for e in got3) == 1 and sum("type file" in e for e in got3) == 1 and len(got3) == 3, got3
        w_good = good.replace("## 3. Steps", "## 3. Steps\n1. Claim (1 min).\n2. Work (3 min).")
        _lb = "---\ntype_id: X\ndefault_lane: builder\n---\n## 3\n1. post end-of-run with team_post (1 min)\n2. send the PDF to Hadi (1 min)\n"
        assert sum(x.startswith("W-LAYER") for x in layer_warn("lb", _lb)) == 2, layer_warn("lb", _lb)   # W-LAYER plant: worker posting + messaging Hadi
        assert not layer_warn("lo", _lb.replace("1. post", "1. never post").replace("2. send the PDF to Hadi", "2. the agent sends the PDF to Hadi"))   # boundary restated: clean
        assert sum("claim" in x for x in layer_warn("lc", _lb + "3. jobs.py claim <instance_id> (1 min)\n4. Seal: one-line note to the lead inbox (1 min)\n")) >= 1 and sum("lead inbox" in x for x in layer_warn("li", _lb + "4. Seal: one-line note to the lead inbox (1 min)\n")) == 1   # self-claim + inbox seal planted
        assert not layer_warn("lr", _lb.replace("builder", "reviewer"))   # agent/lead roles may communicate
        _fmi = "---\ntype_id: X\ndefault_lane: builder\ndeliverables: [{\"kind\": \"hq_note\", \"path\": \"plans/hq/<lead_inbox>/<instance_id>-submit.md\"}]\n---\n## 3\n1. build (1 min)\n"
        assert sum("front matter" in x for x in layer_warn("lfm", _fmi)) == 1, layer_warn("lfm", _fmi)   # MINTGATE plant: lead-inbox submit in deliverables flagged
        assert not layer_warn("lfm2", _fmi.replace("plans/hq/<lead_inbox>/<instance_id>-submit.md", "plans/job_instances/<instance_id>.files/submit.md"))   # .files/submit.md clean
        assert not any(x.startswith("W-EST") for x in warn_text("wg", w_good)), warn_text("wg", w_good)
        w_bad = good.replace("## 3. Steps", "## 3. Steps\n1. Claim (1 min).\n2. Work (5 min).\n3. Rule with no time.")
        we = [x for x in warn_text("wb", w_bad) if x.startswith("W-EST")]
        assert len(we) == 2 and "!= step sum 6" in we[1] and "[3]" in we[0], we
        w_sub = good.replace("## 3. Steps", "## 3. Steps\n1. Claim (1 min).\n2. Sub: (a) x (1 min); (b) y (1 min). (2 min)\n3. Seal (1 min).")
        assert not any(x.startswith("W-EST") for x in warn_text("ws", w_sub.replace("estimated_minutes: 4", "estimated_minutes: 4"))), warn_text("ws", w_sub)
        w_var = good.replace("## 3. Steps", "## 3. Steps\n1. Watch (~unit_duration_s + 2 min).")
        assert any("variable" in x for x in warn_text("wv", w_var))
        hq = 'deliverables: [{kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]'
        w_note = re.sub(r"^deliverables: .*$", hq, good, flags=re.M)
        assert sum(x.startswith("W-NOTE") for x in warn_text("wn", w_note)) == 1, warn_text("wn", w_note)
        w_note_ok = w_note.replace('check: "test -s', 'check: "python3 plans/core/jobs/note_check.py')
        assert not any(x.startswith("W-NOTE") for x in warn_text("wo", w_note_ok)), warn_text("wo", w_note_ok)
        w_f = re.sub(r"^deliverables: .*$", 'deliverables: [{kind: file, path: "<out_file>", check: "python3 plans/core/jobs/x_checks.py rec <out_file> --sha <src_sha>"}]', good, flags=re.M)
        w_f = re.sub(r"^instance_fill: .*$", 'instance_fill: ["target_files=[<other_file>]", "resolve={out_file}"]', w_f, flags=re.M)
        wf = [x for x in warn_text("wf", w_f) if x.startswith("W-FILL")]
        assert len(wf) == 2 and "<src_sha>" in wf[0] and "<out_file>" not in wf[0] and "not in target_files" in wf[1], wf
        w_f_ok = w_f.replace('"resolve={out_file}"', '"resolve={out_file, src_sha}"').replace("target_files=[<other_file>]", "target_files=[<out_file>]")
        assert not any(x.startswith("W-FILL") for x in warn_text("wk", w_f_ok)), warn_text("wk", w_f_ok)
        w_in = w_f.replace('"resolve={out_file}"', '"resolve={out_file, src_sha}"').replace('path: "<out_file>"', 'input: true, path: "<out_file>"')
        assert not any(x.startswith("W-FILL") for x in warn_text("wi", w_in)), warn_text("wi", w_in)   # marked input proof: clean
        eq = 'deliverables: [{kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,live_sha --equal live_sha=<live_sha>,live_url=<live_url>"}]'
        w_eq = re.sub(r"^deliverables: .*$", eq, good, flags=re.M)
        assert sum(x.startswith("W-EQUAL") for x in warn_text("weq", w_eq)) == 1, warn_text("weq", w_eq)
        w_eq_ok = w_eq.replace("live_sha=<live_sha>,live_url", "live_sha=<live_sha>;live_url")
        assert not any(x.startswith("W-EQUAL") for x in warn_text("weqo", w_eq_ok)), warn_text("weqo", w_eq_ok)
        w_eq_val = w_eq.replace("--equal live_sha=<live_sha>,live_url=<live_url>", "--equal 'ids=a,b,c'")
        assert not any(x.startswith("W-EQUAL") for x in warn_text("weqv", w_eq_val)), warn_text("weqv", w_eq_val)
        rk = good.replace('claimed_by: ""', 'claimed_by: ""\nrun_kind: production')
        assert sum("run_kind" in e for e in check_text("rk", rk)) == 1 and not any("run_kind" in e for e in check_text("rk0", good.replace('claimed_by: ""', 'claimed_by: ""\nrun_kind: ""'))), check_text("rk", rk)   # D21: run_kind is an instance field, never set in a type
        _g = {"PDF-X": ("9", "2026-12-16T08:13:55+00:00")}
        _gx = good.replace("group: json", "type_id: PDF-X\ngroup: json")
        assert sum("no graduated_version" in e for e in grad_mark_errs("gx", _gx, _g)) == 1  # graduated, no mark
        _gok = _gx.replace("status: x", 'status: x\ngraduated_version: 9\ngraduated_at: "2026-12-16T08:13:55+00:00"')
        assert grad_mark_errs("gx", _gok, _g) == [], grad_mark_errs("gx", _gok, _g)  # matching mark clean
        assert sum("!=" in e for e in grad_mark_errs("gx", _gok.replace("graduated_version: 9", "graduated_version: 10"), _g)) == 1  # post-grad bump claimed as graduated
        assert sum("graduated_at" in e for e in grad_mark_errs("gx", _gok.replace('graduated_at: "2026-12-16T08:13:55+00:00"', "graduated_at: yesterday"), _g)) == 1
        assert sum("fake graduation" in e for e in grad_mark_errs("gx", _gok, {})) == 1  # mark without ledger
        assert grad_mark_errs("gx", _gx, {}) == []  # ungraduated, no mark: clean
        _fw = "---\ntype_id: X\n---\nuses caption_font (same pin both sides, default DejaVuSans)\n"
        assert len(font_warn("fw", _fw, "PatrickHand-Regular")) == 1  # A-214 stale default named
        assert not font_warn("fw", _fw.replace("DejaVuSans", "PatrickHand-Regular"), "PatrickHand-Regular")  # standards default clean
        assert not font_warn("fw", _fw, None)  # unreadable standards: no false warn
        print(f"check_types --test PASS (good clean, bad refused x{len(got)}; gates W-EST/W-NOTE/W-EQUAL/W-FILL planted 12/12; W-FONT plant 3/3; run_kind plant 2/2; C138 graduated-mark plant 6/6)")
        return 0
    files = sorted(p for p in ROOT.rglob("*.md") if not any(part.startswith("_") for part in p.relative_to(ROOT).parts[:-1]))  # skip _writer, _retired_drafts, _reviews, _claims (2026-12-15: retired drafts were counted)
    errs, warns, checked, written = [], [], 0, set()
    grads = ledger_graduated()
    for p in files:
        text = p.read_text(errors="replace")
        if re.search(r"^written_by:", text, re.M):  # template-shape written types only; older drafts are starting material
            checked += 1
            m = re.search(r"^type_id:\s*(\S+)", text, re.M)
            if m: written.add(m.group(1))
            errs += check_text(str(p.relative_to(ROOT)), text)
            errs += grad_mark_errs(str(p.relative_to(ROOT)), text, grads)
            warns += warn_text(str(p.relative_to(ROOT)), text)
    strict = "--strict" in sys.argv
    for e in errs: print("DEFECT", e)
    for w in warns: print(("DEFECT " if strict else "WARN ") + w)
    by = {k: len({w.split(":")[0].split(" ", 1)[1] for w in warns if w.startswith(k)}) for k in ("W-EST", "W-NOTE", "W-EQUAL", "W-FILL", "W-LAYER", "W-FONT")}
    assigned = set(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9-]+)\s*\|", (ROOT / "ASSIGNMENT.md").read_text(), re.M))
    reviewed = {m.group(1) for p in (ROOT / "_reviews").glob("*.md")
                if (m := re.match(r"(.+)-(?:ravi|noema)-r\d+\.md$", p.name))}
    reviewed = with_renames(reviewed)  # WAKEUP rename: legacy-id reviews keep the renamed type counted
    phrase, _, _ = catalog_phrase(written, assigned, reviewed)
    print(f"check_types: {phrase} ({checked} written type files checked), {len(errs)} defects; gates (types flagged) "
          + " ".join(f"{k}={v}" for k, v in by.items()) + (" [STRICT]" if strict else " [warn mode; --strict refuses]"))
    return 1 if errs or (strict and warns) else 0

if __name__ == "__main__":
    sys.exit(main())
