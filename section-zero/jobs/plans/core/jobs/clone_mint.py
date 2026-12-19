#!/usr/bin/env python3
"""clone_mint.py -- remint a test round from a live sibling instance through jobs.py mint.

MINTCRIT (Hadi 2026-12-17 01:30 create -> criticize -> update): critique passes
find rounds pinned to dead/stale inputs; the fix is a new instance minted
through the engine (never a hand edit of lifecycle/source).  This takes the
fill of an existing instance (instance-level keys only: type-file keys and
runtime/lifecycle keys are dropped, mint re-derives them), applies literal
text substitutions and key overrides, re-hashes every `source` path that
exists, and calls `jobs.py mint <TYPE> --fill`.

  clone_mint.py <template_id> <new_id> [--sub OLD=>NEW ...] [--set key=json ...] [--apply]

Substitutions run over the JSON text of the fill (so paths, ids and objective
move together); --set overrides afterwards.  Dry run prints the fill path.
"""
import argparse, glob, json, os, re, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from pin_pairs import PIN_PAIRS, pair_form, hash_pin   # A-1269 shared with mint_critique C1e/C54
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.dirname(PLANS)
INST = os.path.join(PLANS, "job_instances")
FILLS = os.path.expanduser("~/workspace/scratch/mintcrit/fills")

RUNTIME = {"lifecycle", "held_on", "held_since", "held_minutes", "held_count", "history", "attempt_history",
           "changes", "claimed_by", "claimed_at", "kill_at", "done_at", "own_minutes", "attempts", "maker_run",
           "side_review", "side_reviews", "review", "reviewed_at", "reviewed_by_fallback", "review_wait_minutes",
           "reassigned_from", "reassigned_to", "reassign_reason", "reassigned_at", "seal_output", "input_sha",
           "chain_strikes", "skill_sha", "style_sha", "critique", "minted_by", "run_by_other_side", "paired_makers",
           "type_version", "redo_of", "deadline", "reassign_check_evidence", "check_evidence", "review_deadline_at", "claim_deadline_at"}

def fm_of(path):
    t = open(path, encoding="utf-8").read()
    return yaml.safe_load(t.split("\n---\n")[0][4:]) or {}

def type_fm(tid):
    for p in glob.glob(os.path.join(PLANS, "job_types", "*", tid + ".md")):
        if "/_later/" in p or "/_reviews/" in p:
            continue
        return fm_of(p)
    raise SystemExit(f"type file for {tid} not found")

def gitsha(p):
    return subprocess.run(["git", "hash-object", p], capture_output=True, text=True, cwd=ROOT).stdout.strip()

# Instance-owned keys that also appear as placeholders in type front matter:
# the template's value is the instance's, never the type's.
INSTANCE_KEYS = {"instance_id", "may_create_paths", "depends_on_instances",
                 "parent_instance", "held_on", "objective", "source", "scope",
                 "target_files", "target_paths"}

def normalize_fill(fill, tf, set_keys, new_id):
    # r-1799/A-330 family: mint clean, critique verifies. lead_inbox is a
    # declared instance_fill key, so the template's inbox survived a
    # cross-side clone (ravi template -> noema copy carried inbox_ravi,
    # C49); held_minutes/held_since are RUNTIME-dropped and hadi_verdict
    # is absent when the template never carried it, so the clone minted
    # without the C32/C38/C43 defaults and critique had to fill-fix both
    # copies (LEGIBILITY U9 R14). Derive/default them here instead.
    # Explicit --set wins; otherwise the new_id side token is identity
    # and wins over a stale template side.
    if "side" not in set_keys:
        m = re.search(r"-(noema|ravi)(?:-|$)", new_id)
        if m:
            fill["side"] = m.group(1)
    # n-3095: minted_by is the physical minter of THIS copy; a template's
    # stamp is never inherited (declared instance_fill could keep it past
    # RUNTIME). jobs.py mint restamps from SZ_AUTHOR / explicit --set.
    if "minted_by" not in set_keys:
        fill.pop("minted_by", None)
    side = fill.get("side")
    if "lead_inbox" not in set_keys and side in ("noema", "ravi"):
        fill["lead_inbox"] = f"inbox_{side}"
    if not isinstance(fill.get("hadi_verdict"), bool):
        # A type-file bool is mint-derived; only default when neither the
        # template nor the type carries a readable verdict.
        if isinstance(tf.get("hadi_verdict"), bool):
            fill.pop("hadi_verdict", None)
        else:
            fill["hadi_verdict"] = False
    hm = fill.get("held_minutes")
    if isinstance(hm, bool) or not isinstance(hm, (int, float)) or hm < 0:
        fill["held_minutes"] = 0
    if not isinstance(fill.get("held_since"), str):
        fill["held_since"] = ""
    return fill

def synthesize_pins(fill):
    # TLDR-0519a: REG19/REG20 SEG-CONTEXT pairs minted with standards_file
    # present but standards_sha absent (mint_critique C54 half-pair), because
    # the template carried no pin and clone only re-hashed existing pins.
    # The same path already sits in `source` with its sha; copy that pin so
    # the embedded pair is whole at mint, never critique-fixed afterwards.
    src_sha = {s["path"]: s["sha"] for s in fill.get("source") or []
               if isinstance(s, dict) and s.get("path") and s.get("sha")}
    for k, v in list(fill.items()):
        if k.endswith("_file") and isinstance(v, str) and v in src_sha \
                and not fill.get(k[:-5] + "_sha"):
            fill[k[:-5] + "_sha"] = src_sha[v]
    return fill

def repin_pins(fill, tid, root=ROOT):
    """A-1269 (n-3112): re-hash every PIN_PAIRS pair present in the fill, in
    the form the type's checks compare (40-hex git oid / 64-hex sha256).
    Before, only a *_sha whose stem is itself a fill key was re-pinned, so
    panel_list/segments_sha (stem `segments`) carried the template's stale
    U11 oid into a U13 clone (REG14). A pair whose path is an output target
    (pdf_file in target_files, C54 exemption) is never re-pinned. Generic
    stem pairs outside the table keep the old re-hash. Returns {old: new}
    for pins that moved, so copied checks carrying the old pin move too."""
    remap = {}
    targets = {str(x.get("path", "") if isinstance(x, dict) else x).strip()
               for x in fill.get("target_files") or []}
    handled = set()
    for pk, sk, form in PIN_PAIRS:
        handled.add(sk)
        pp = fill.get(pk)
        if not isinstance(pp, str) or not pp.strip() or pp.strip() in targets:
            continue
        p = os.path.join(root, pp.strip())
        if not os.path.exists(p):
            continue
        new = hash_pin(p, pair_form(tid, pk, sk, form))
        if not new:
            continue
        old = str(fill.get(sk) or "")
        if old and not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", old):
            continue   # a truncated/other-convention pin (16-hex ASSET transcript_sha) is not ours to rewrite
        if old and old != new:
            remap[old] = new
        fill[sk] = new
    for k in [k for k in fill if k.endswith("_sha") and k not in handled
              and k[:-4] in fill and isinstance(fill[k[:-4]], str)]:
        p = os.path.join(root, fill[k[:-4]])
        if os.path.exists(p) and len(str(fill[k])) == 40:
            if fill[k] != gitsha(p): remap[str(fill[k])] = gitsha(p)
            fill[k] = gitsha(p)
        elif os.path.exists(p) and len(str(fill[k])) == 64:
            import hashlib
            _new = hashlib.sha256(open(p, "rb").read()).hexdigest()
            if fill[k] != _new: remap[str(fill[k])] = _new
            fill[k] = _new
    return remap

def build(template, new_id, subs, sets):
    fm = fm_of(os.path.join(INST, template + ".md"))
    tid = fm["type_id"]
    tf = type_fm(tid)
    # Keep instance values; drop every type-owned key (mint re-derives them
    # from the CURRENT type file). A-282: the old filter kept a type key when
    # the template's value differed from the current type file -- exactly the
    # stale case -- so LEGIBILITY CAL7 cloned version:13/estimated_minutes:10
    # into a type_version:16 mint and cross-review rejected the skew.
    # instance_fill entries may be "source=[...]" / "scope.unit" forms: the
    # declared key is the head token (FRESH-CHECK source dropped otherwise).
    declared = {re.split(r"[=.(\s]", k if isinstance(k, str) else list(k)[0])[0]
                for k in (tf.get("instance_fill") or [])}
    fill = {k: v for k, v in fm.items() if k in declared or k in INSTANCE_KEYS or
            (k not in RUNTIME and k not in tf)}
    # pass-2 lesson (Production/Context lane critiques 07:06-07:10 on LEGIBILITY CAL5): deliverables are
    # resolved at mint from the template's own field values, so a --set override (min_caption_px 36->9,
    # rule_ids V22->V43) left the old values inside the copied checks. With any --set, drop the copied
    # deliverables/review_method so mint re-derives them from the current type file (mint refuses on
    # any unresolved <token>, so a type that cannot re-derive fails closed, never runs stale checks).
    if sets:
        for k in ("deliverables", "review_method"):
            fill.pop(k, None)
    txt = json.dumps(fill, default=str)
    txt = txt.replace(template, new_id)
    for old, new in subs:
        txt = txt.replace(old, new)
    fill = json.loads(txt)
    for k, v in sets:
        fill[k] = v
    fill["instance_id"] = new_id
    normalize_fill(fill, tf, {k for k, _ in sets}, new_id)
    # Deliverables re-derive from the current type file, whose <token>s
    # resolve from fill.resolve + declared fills. The template instance
    # carries those values top-level (resolve itself is not stored), so
    # synthesise resolve from the fill's scalar/list values (A-282:
    # FRESH-CHECK R11 clone refused unresolved placeholders without it).
    fill["resolve"] = {k: v for k, v in fill.items()
                       if isinstance(v, (str, int, float, list)) and k != "resolve"}
    # re-hash sources that exist; a missing source refuses (mint-on-unrunnable-input, Hadi 01:24 audit)
    missing = []; remap = {}
    for s in fill.get("source") or []:
        if isinstance(s, dict) and s.get("path"):
            p = os.path.join(ROOT, s["path"])
            if os.path.exists(p):
                _new = gitsha(p)
                if s.get("sha") and s["sha"] != _new: remap[s["sha"]] = _new
                s["sha"] = _new
            else:
                prod = re.search(r"job_instances/([^/]+)/", s["path"])
                if not (prod and os.path.exists(os.path.join(INST, prod.group(1) + ".md"))):
                    missing.append(s["path"])
    remap.update(repin_pins(fill, tid))
    # MINTCRIT pass2 (SEGMENT U12/U14 REG5/6 carried U13's transcript sha inside the copied check): a
    # re-pinned sha must move everywhere the old one was written, deliverable checks included.
    if remap:
        txt = json.dumps(fill, default=str)
        for o, n in remap.items():
            if len(o) >= 12: txt = txt.replace(o, n)
        fill = json.loads(txt)
    synthesize_pins(fill)
    for _pk, _sk, _form in PIN_PAIRS:
        if fill.get(_sk):
            fill.setdefault("resolve", {})[_sk] = fill[_sk]
    return tid, fill, missing

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template"); ap.add_argument("new_id")
    ap.add_argument("--sub", action="append", default=[])
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    subs = [tuple(s.split("=>", 1)) for s in a.sub]
    sets = [(s.split("=", 1)[0], json.loads(s.split("=", 1)[1])) for s in a.set]
    if os.path.exists(os.path.join(INST, a.new_id + ".md")):
        print("EXISTS", a.new_id); return 0
    tid, fill, missing = build(a.template, a.new_id, subs, sets)
    if missing:
        print("REFUSE missing inputs with no producer:", missing); return 3
    os.makedirs(FILLS, exist_ok=True)
    fp = os.path.join(FILLS, a.new_id + ".json")
    json.dump(fill, open(fp, "w"), indent=1)
    if not a.apply:
        print("DRY", tid, a.new_id, fp); return 0
    r = subprocess.run([sys.executable, "plans/core/jobs/jobs.py", "mint", tid, "--fill", fp],
                       capture_output=True, text=True, cwd=ROOT)
    print("MINT", a.new_id, "exit", r.returncode, (r.stdout + r.stderr).strip()[-600:])
    return r.returncode

def selftest():
    # r-1799 plants: cross-side clone mints clean (pure, no live files).
    cases = []
    f = normalize_fill({"side": "noema", "lead_inbox": "inbox_ravi"}, {}, {"side"},
                       "PDF-LEGIBILITY-U9-noema-R15")
    cases.append(("cross-side inbox", f["lead_inbox"] == "inbox_noema"
                  and f["hadi_verdict"] is False and f["held_minutes"] == 0
                  and f["held_since"] == ""))
    f = normalize_fill({"side": "ravi", "lead_inbox": "inbox_ravi"}, {}, set(),
                       "PDF-LEGIBILITY-U9-noema-R15")
    cases.append(("new-id side wins", f["side"] == "noema"
                  and f["lead_inbox"] == "inbox_noema"))
    f = normalize_fill({"side": "noema", "lead_inbox": "inbox_custom"}, {},
                       {"lead_inbox"}, "X-noema-R1")
    cases.append(("explicit set wins", f["lead_inbox"] == "inbox_custom"))
    f = normalize_fill({"side": "ravi", "hadi_verdict": "yes",
                        "held_minutes": -3, "held_since": 7}, {}, set(), "X-ravi-R1")
    cases.append(("garbage defaults", f["hadi_verdict"] is False
                  and f["held_minutes"] == 0 and f["held_since"] == ""
                  and f["lead_inbox"] == "inbox_ravi"))
    f = normalize_fill({"side": "noema", "hadi_verdict": True,
                        "held_minutes": 5, "held_since": "t"}, {}, set(), "X-noema-R1")
    cases.append(("honest kept", f["hadi_verdict"] is True
                  and f["held_minutes"] == 5 and f["held_since"] == "t"))
    f = normalize_fill({"side": "noema"}, {"hadi_verdict": True}, set(), "X-noema-R1")
    cases.append(("type verdict mint-derived", "hadi_verdict" not in f))
    f = normalize_fill({"side": "ravi", "minted_by": "ravi"}, {}, set(),
                       "PDF-LEGIBILITY-U9-noema-R15")
    cases.append(("template minted_by stripped", "minted_by" not in f
                  and f["side"] == "noema"))
    f = normalize_fill({"side": "noema", "minted_by": "ravi"}, {}, {"minted_by"},
                       "PDF-LEGIBILITY-U9-noema-R15")
    cases.append(("explicit minted_by kept", f["minted_by"] == "ravi"))
    f = synthesize_pins({"standards_file": "plans/context/STANDARDS.draft.json",
                         "source": [{"path": "plans/context/STANDARDS.draft.json",
                                     "sha": "02ed877b55a3918d22303713c825040800d81cb2"}]})
    cases.append(("missing standards pin synthesized from source (C54)",
                  f.get("standards_sha") == "02ed877b55a3918d22303713c825040800d81cb2"))
    f = synthesize_pins({"standards_file": "x.json", "standards_sha": "keep",
                         "source": [{"path": "x.json", "sha": "other"}]})
    cases.append(("existing pin never overwritten", f["standards_sha"] == "keep"))
    # A-1269 plants (REG14/n-3112): panel_list at U13 segments with
    # segments_sha at the U11 git oid re-pins to U13 (40-hex git form on
    # PDF-SEG-DRAFT); the same pair on PDF-FRESH-CHECK re-pins sha256-form.
    # Live-layout only; sparse checkouts skip instead of crashing.
    _u13seg = "plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json"
    if os.path.exists(os.path.join(ROOT, _u13seg)):
        _f = {"panel_list": _u13seg,
              "segments_sha": "633a678c2d3675007b9d3210df0af5bfeb294a02"}  # U11 oid
        _remap = repin_pins(_f, "PDF-SEG-DRAFT")
        cases.append(("A-1269 REG14 segments_sha re-pinned to U13 git oid",
                      _f["segments_sha"] == "5f9da1b0a8e0fc9a0fc1d3086920c393e1fc03ae"
                      and _remap.get("633a678c2d3675007b9d3210df0af5bfeb294a02")
                          == "5f9da1b0a8e0fc9a0fc1d3086920c393e1fc03ae"))
        import hashlib as _hl
        _f = {"panel_list": _u13seg, "segments_sha": "0" * 64}
        repin_pins(_f, "PDF-FRESH-CHECK")
        cases.append(("A-1269 segments_sha re-pinned sha256-form",
                      _f["segments_sha"] == _hl.sha256(
                          open(os.path.join(ROOT, _u13seg), "rb").read()).hexdigest()))
        _f = {"pdf_file": _u13seg, "pdf_sha256": "0" * 64,
              "target_files": [_u13seg]}
        repin_pins(_f, "PDF-ASSEMBLE")
        cases.append(("A-1269 output pdf_file never re-pinned",
                      _f["pdf_sha256"] == "0" * 64))
    bad = [name for name, ok in cases if not ok]
    # A-282 plant: cloning the skewed LEGIBILITY CAL7 template (embedded
    # version 13, type v16) must not carry any type-owned key into the fill.
    # Live-layout only; sparse checkouts skip it instead of crashing.
    if os.path.exists(os.path.join(INST, "PDF-LEGIBILITY-U2-noema-CAL7.md")):
        tid, fill, missing = build("PDF-LEGIBILITY-U2-noema-CAL7",
                                   "PDF-LEGIBILITY-U2-noema-CAL8",
                                   [("CAL7", "CAL8")], [])
        bad += [k for k in ("version", "estimated_minutes", "deliverables",
                            "review_method", "ready_when", "title") if k in fill]
        if not (fill.get("objective") and fill.get("source")):
            bad.append("objective/source")
    print("clone_mint selftest", "PASS" if not bad else f"FAIL {bad}",
          f"({len(cases)} normalize plants)")
    return 0 if not bad else 1

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        sys.exit(selftest())
    sys.exit(main())
