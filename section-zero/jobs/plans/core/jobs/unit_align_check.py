#!/usr/bin/env python3
"""unit_align_check — UNIT-ALIGN / A/B-era gate (C453 + C483).

Hadi 2026-12-17 23:53: every 100% unit gets a recurring alignment wakeup
comparing video/JSON/assets/live against its approved PDF + transcript;
the video changes only through A/B variants vs main, never directly.
Hadi 2026-12-19 21:11: U1/U2 scored 95 on live, NOT locked — they enter
the A/B era: one A/B worker per unit, ONE A/B at a time to completion,
workers only propose problems and never change main; an objectively
correct problem is fixed (with a record), a taste question becomes an
A/B variant shown with/without for Hadi to choose; a variant is equal
or better in EVERY aspect, never worse; rejection starts another.

Records: plans/context/video_build/ab_era/U<n>.json, one per 95+ unit:
  {unit, hadi_score, era:"ab", entered, source,
   alignment:{pdf, transcript, live, last_checked, drift:[...]},
   problems:[{id, what, kind:"objective"|"taste", status}],
   variants:[{id, problem, status:"open"|"shown"|"chosen"|"rejected"|"landed",
              with_artifact, without_artifact,
              scorecard:{aspect:{main, variant}}, hadi_choice}],
   main_changes:[{what, kind:"objective-fix"|"hadi-choice", ref}]}

This gate refuses (exit 3, reason printed):
  * a unit in the A/B era with hadi_score < 95 (era entry is Hadi's 95);
  * more than one open/shown variant (one A/B at a time);
  * a variant whose scorecard has any aspect worse than main;
  * a shown/chosen/landed variant missing with/without artifacts;
  * a landed taste variant with no hadi_choice record;
  * a main change with neither an objective-fix record nor a Hadi
    choice reference (main never changes silently).
Usage: unit_align_check.py check [records_dir] | --selftest
Exit 0 ok, 3 refused, 2 usage/unreadable. Cron body: ab_era/UNIT-ALIGN-CRON.md.
"""
import glob, json, os, sys, tempfile

OPEN = ("open", "shown")

def check_record(r):
    errs = []
    if r.get("era") == "ab" and (r.get("hadi_score") or 0) < 95:
        errs.append(f"{r.get('unit')}: A/B era requires Hadi score >=95, got {r.get('hadi_score')}")
    al = r.get("alignment") or {}
    for k in ("pdf", "transcript", "live"):
        if not al.get(k):
            errs.append(f"{r.get('unit')}: alignment.{k} missing (PDF+transcript+live all compared)")
    problems = {p.get("id"): p for p in r.get("problems", [])}
    open_v = [v for v in r.get("variants", []) if v.get("status") in OPEN]
    if len(open_v) > 1:
        errs.append(f"{r.get('unit')}: {len(open_v)} open A/B variants "
                    f"({', '.join(v.get('id','?') for v in open_v)}); one A/B at a time")
    for v in r.get("variants", []):
        vid = v.get("id", "?")
        for aspect, s in (v.get("scorecard") or {}).items():
            if s.get("variant") is None or s.get("main") is None:
                errs.append(f"{vid}: scorecard aspect {aspect!r} missing main/variant score")
            elif s["variant"] < s["main"]:
                errs.append(f"{vid}: aspect {aspect!r} worse than main "
                            f"({s['variant']} < {s['main']}); variant must be equal-or-better in every aspect")
        if v.get("status") in ("shown", "chosen", "landed"):
            if not v.get("with_artifact") or not v.get("without_artifact"):
                errs.append(f"{vid}: shown variant needs with_artifact and without_artifact")
            if not v.get("scorecard"):
                errs.append(f"{vid}: shown variant needs a no-aspect-worse scorecard")
        prob = problems.get(v.get("problem"))
        if v.get("status") == "landed" and prob and prob.get("kind") == "taste" \
                and not v.get("hadi_choice"):
            errs.append(f"{vid}: taste variant landed with no Hadi choice record")
    for c in r.get("main_changes", []):
        if c.get("kind") not in ("objective-fix", "hadi-choice") or not c.get("ref"):
            errs.append(f"{r.get('unit')}: main change {c.get('what','?')!r} has neither "
                        "objective-fix record nor Hadi choice ref")
    return errs

def check_dir(d):
    files = sorted(glob.glob(os.path.join(d, "U*.json")))
    if not files:
        print(f"UNIT-ALIGN REFUSED: no U*.json records in {d}"); return 3
    all_errs = []
    for f in files:
        try:
            r = json.load(open(f))
        except Exception as e:
            print(f"UNIT-ALIGN REFUSED: {f} unreadable: {e}"); return 2
        all_errs += check_record(r)
        print(f"{r.get('unit')}: score {r.get('hadi_score')} era {r.get('era')} "
              f"problems {len(r.get('problems',[]))} variants {len(r.get('variants',[]))} "
              f"open {sum(1 for v in r.get('variants',[]) if v.get('status') in OPEN)} "
              f"drift {len((r.get('alignment') or {}).get('drift',[]))}")
    if all_errs:
        for e in all_errs:
            print(f"UNIT-ALIGN REFUSED: {e}")
        return 3
    print("UNIT-ALIGN OK"); return 0

def _base():
    return {"unit": "U1", "hadi_score": 95, "era": "ab",
            "alignment": {"pdf": "p.pdf", "transcript": "locked", "live": "live", "drift": []},
            "problems": [{"id": "U1-P1", "what": "foreign arrow", "kind": "taste", "status": "open"}],
            "variants": [], "main_changes": []}

def selftest():
    clean = _base()
    clean["variants"] = [{"id": "U1-AB1", "problem": "U1-P1", "status": "shown",
                          "with_artifact": "w.png", "without_artifact": "wo.png",
                          "scorecard": {"look": {"main": 80, "variant": 90}}}]
    assert check_record(clean) == [], check_record(clean)
    two = json.loads(json.dumps(clean))
    two["variants"].append({"id": "U1-AB2", "problem": "U1-P1", "status": "open"})
    assert any("one A/B at a time" in e for e in check_record(two)), check_record(two)
    worse = json.loads(json.dumps(clean))
    worse["variants"][0]["scorecard"]["timing"] = {"main": 90, "variant": 70}
    assert any("worse than main" in e for e in check_record(worse)), check_record(worse)
    silent = _base(); silent["main_changes"] = [{"what": "swapped arrow", "kind": "", "ref": ""}]
    assert any("neither" in e for e in check_record(silent)), check_record(silent)
    taste = json.loads(json.dumps(clean))
    taste["variants"][0]["status"] = "landed"
    assert any("no Hadi choice" in e for e in check_record(taste)), check_record(taste)
    print("unit_align_check selftest PASS (clean passes; second variant, worse aspect, "
          "silent main change, unchosen taste landing all refused)")
    return 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(selftest())
    if a[:1] == ["check"]:
        d = a[1] if len(a) > 1 else os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "..",
            "context", "video_build", "ab_era")
        sys.exit(check_dir(os.path.normpath(d)))
    print(__doc__); sys.exit(2)
