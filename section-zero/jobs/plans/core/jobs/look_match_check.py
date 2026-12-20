#!/usr/bin/env python3
"""look_match_check.py — C483/C484 (Hadi 2026-12-19 21:11): a unit Hadi scores
95+ enters the A/B era (not lock); new assets pinned into a stable (95+) unit
must match the look of that unit's existing assets.

"they should be aesthetically similar to the rest of the assets. They are
completely different so you have added a black arrow in unit two. That looks
very different than the rest of the assets" (Hadi 21:11).

Gate (asset review path, run beside asset_checks.py before pinning):
  check --verdict F --stable F   one look-match verdict record (JSON)
  flags --flags F --registry F   the foreign-look flag sheet: every flag
                                 carries a verdict + A/B proposal, propose-only
  --selftest                     planted good/bad cases

Verdict record: {asset_id, unit, maker, reviewer, sheet_ref,
  families: {palette:{verdict:match|foreign,note}, line:{...}, lettering:{...}},
  overall: match|foreign, route: pin|refuse|ab-variant,
  ab_proposal: {variant_of, change, equal_or_better:[...],
                shown_with_without:true, main_unchanged:true}  # foreign/ab only}
Rules: unit not in stable file (or score <95) -> pass (n/a). Stable unit:
reviewer != maker (non-maker verdict), sheet_ref names the unit's existing
asset sheet, all three families judged with notes, overall=foreign iff any
family foreign; foreign may NOT route pin (refuse or ab-variant only);
ab-variant requires a complete propose-only ab_proposal (main never changed,
shown with/without, equal-or-better aspects named — C483).
Exit 0 pass, 1 finding, 2 usage/unreadable.
"""
import json, sys, tempfile, os

FAMILIES = ("palette", "line", "lettering")

def load(p):
    with open(p) as f: return json.load(f)

def check_verdict(v, stable):
    errs = []
    unit = v.get("unit")
    s = (stable.get("units") or {}).get(unit)
    if not s or int(s.get("hadi_score", 0)) < 95:
        return []  # not a stable unit: look-match gate does not apply
    if not v.get("asset_id"): errs.append("asset_id missing")
    if not v.get("maker") or not v.get("reviewer"): errs.append("maker/reviewer missing")
    elif v["maker"] == v["reviewer"]: errs.append("reviewer is the maker (non-maker verdict required)")
    if not v.get("sheet_ref"): errs.append("sheet_ref missing (existing asset sheet judged against)")
    fams = v.get("families") or {}
    foreign = []
    for fam in FAMILIES:
        f = fams.get(fam) or {}
        if f.get("verdict") not in ("match", "foreign"):
            errs.append(f"{fam}: verdict must be match|foreign")
        elif f["verdict"] == "foreign": foreign.append(fam)
        if len(str(f.get("note", "")).split()) < 3:
            errs.append(f"{fam}: note needs >=3 words")
    overall = v.get("overall")
    if overall not in ("match", "foreign"): errs.append("overall must be match|foreign")
    elif (overall == "foreign") != bool(foreign):
        errs.append(f"overall={overall} contradicts families foreign={foreign}")
    route = v.get("route")
    if route not in ("pin", "refuse", "ab-variant"): errs.append("route must be pin|refuse|ab-variant")
    if overall == "foreign" and route == "pin":
        errs.append("foreign-look asset may not pin into a stable unit (refuse or ab-variant)")
    if route == "ab-variant":
        ab = v.get("ab_proposal") or {}
        for k in ("variant_of", "change"):
            if not ab.get(k): errs.append(f"ab_proposal.{k} missing")
        if not ab.get("equal_or_better"): errs.append("ab_proposal.equal_or_better missing (C483: never worse)")
        if ab.get("shown_with_without") is not True: errs.append("ab_proposal.shown_with_without must be true")
        if ab.get("main_unchanged") is not True: errs.append("ab_proposal.main_unchanged must be true (propose only)")
    return errs

def check_flags(sheet, registry):
    errs = []
    ids = {e.get("id") for e in registry.get("entries", [])}
    stable = {"units": sheet.get("stable_units", {})}
    for fl in sheet.get("flags", []):
        aid = fl.get("asset_id", "?")
        if aid not in ids and not fl.get("unresolved_in_registry"):
            errs.append(f"{aid}: not in registry and not marked unresolved_in_registry")
        if fl.get("unresolved_in_registry") and not fl.get("locator"):
            errs.append(f"{aid}: unresolved flag needs a locator note")
        v = fl.get("verdict") or {}
        if v.get("overall") != "foreign": errs.append(f"{aid}: flag verdict overall must be foreign")
        if v.get("route") != "ab-variant": errs.append(f"{aid}: flag route must be ab-variant (propose only)")
        for e in check_verdict({**v, "asset_id": aid}, stable):
            errs.append(f"{aid}: {e}")
    if not sheet.get("flags"): errs.append("no flags")
    return errs

def selftest():
    stable = {"units": {"unit-01": {"hadi_score": 95}, "unit-02": {"hadi_score": 95},
                        "unit-09": {"hadi_score": 0}}}
    good = {"asset_id": "x", "unit": "unit-01", "maker": "w1", "reviewer": "w2",
            "sheet_ref": "context/assets/registry.json#unit-01",
            "families": {f: {"verdict": "match", "note": "same family as sheet"} for f in FAMILIES},
            "overall": "match", "route": "pin"}
    ab = {"variant_of": "x", "change": "recolour to sheet palette",
          "equal_or_better": ["palette"], "shown_with_without": True, "main_unchanged": True}
    foreign = {**good, "overall": "foreign", "route": "ab-variant", "ab_proposal": ab,
               "families": {**good["families"], "palette": {"verdict": "foreign", "note": "flat black vs sheet"}}}
    cases = [
        ("match pin passes", check_verdict(good, stable) == []),
        ("maker=reviewer refused", check_verdict({**good, "reviewer": "w1"}, stable) != []),
        ("foreign+pin refused", check_verdict({**foreign, "route": "pin"}, stable) != []),
        ("foreign+ab passes", check_verdict(foreign, stable) == []),
        ("ab without proposal refused", check_verdict({**foreign, "ab_proposal": {}}, stable) != []),
        ("missing lettering refused", check_verdict({**good, "families": {"palette": good["families"]["palette"]}}, stable) != []),
        ("overall contradiction refused", check_verdict({**good, "overall": "foreign"}, stable) != []),
        ("non-stable unit n/a", check_verdict({**good, "unit": "unit-09", "reviewer": "w1"}, stable) == []),
        ("flag sheet good", check_flags({"stable_units": stable["units"],
            "flags": [{"asset_id": "x", "verdict": foreign}]}, {"entries": [{"id": "x"}]}) == []),
        ("flag unknown asset refused", check_flags({"stable_units": stable["units"],
            "flags": [{"asset_id": "ghost", "verdict": foreign}]}, {"entries": []}) != []),
    ]
    bad = [n for n, ok in cases if not ok]
    print(f"look_match_check selftest {'PASS' if not bad else 'FAIL ' + str(bad)} ({len(cases)} cases)")
    return 0 if not bad else 1

def main(argv):
    if "--selftest" in argv: return selftest()
    def arg(name):
        return argv[argv.index(name) + 1] if name in argv else None
    try:
        if argv and argv[0] == "check":
            errs = check_verdict(load(arg("--verdict")), load(arg("--stable")))
        elif argv and argv[0] == "flags":
            errs = check_flags(load(arg("--flags")), load(arg("--registry")))
        else:
            print(__doc__); return 2
    except Exception as e:
        print(f"unreadable: {e}"); return 2
    for e in errs: print("FINDING", e)
    print("look-match PASS" if not errs else f"look-match FAIL {len(errs)}")
    return 0 if not errs else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
