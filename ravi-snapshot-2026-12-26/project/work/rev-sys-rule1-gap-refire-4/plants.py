#!/usr/bin/env python3
"""Reviewer unseen plants for REV-SYS-RULE1-GAP-REFIRE-4: shapes the
builder probe does not contain, through jobsdb.update temp register,
plus a live census of exemption-abuse shapes. Run from PROJ:
python3 work/rev-sys-rule1-gap-refire-4/plants.py"""
import copy, json, os, re, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS); import jobsdb
CP = dict(scope="single", boundary="in scope: plants; out of scope: rest",
          reference="live claim census", known_bad="fragment binding",
          live_shape="fraction 32/35")
REVIEW = dict(id="REV-PLANT", type="review", status="scheduled",
              reviews=["PLANT"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: plant")]
tmp = tempfile.mkdtemp()
def logfile(name, text):
    p = os.path.join(tmp, name); open(p, "w").write(text); return p
FRAG = logfile("frag.log", "parts 42 35 36 printed separately only\n")
BOUND = logfile("bound.log", "x 42nd x42 _42 42_1 42% -42 142/35 42/35/36 42.0.1\n")
HONEST = logfile("honest.log",
  "range 42\u201335 mult 42\u00d735 pipe 42|35 semi 42;35 triple 42/35/36 "
  "clock 42:35:36 dots 42..35..36 sci 1E+5 under 42_000_000 money $42 "
  "word word42word pct 42%\u201335% sup \u00b2 arab \u0664\u0662 eq =42 tilde ~42 paren (42)\n")
def ent(claim, log):
    return dict(claim=claim, source="plant", basis="all rows", cwd="PROJ",
                command="python3 work/rev-sys-rule1-gap-refire-4/plants.py", log=log)
def attempt(claim, log):
    j = dict(id="PLANT", type="build", status="running", worker="plant",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T09:22:00-05:00", kind="system")
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode()); os.close(fd)
    try:
        jobsdb.update(lambda dd: dd["jobs"][0].update(
            status="code-done", code_done=dict(derived=[ent(claim, log)],
            hostile=copy.deepcopy(HOSTILE))), path=path)
        return True
    except ValueError:
        return False
    finally:
        os.unlink(path)
fails = []
def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg}"))
    if not cond: fails.append(name)

# unseen bound shapes: fragment-only log must refuse
for claim in ["range 42\u201335", "mult 42\u00d735", "pipe 42|35",
              "semi 42;35", "triple 42/35/36", "clock 42:35:36",
              "dots 42..35..36", "sci 1E+5", "under 42_000_000",
              "money $42", "word word42word", "pct 42%\u201335%",
              "sup \u00b2", "arab \u0664\u0662", "paren (42/35)",
              "comma 42/35, done"]:
    chk(f"refuse fragment {claim!r}", attempt(claim, FRAG) is False)
# boundary: bare token inside larger log token must refuse
for claim in ["bare 42", "frac 42/35", "dec 42.0"]:
    chk(f"refuse boundary {claim!r}", attempt(claim, BOUND) is False)
# honest printed-whole unseen shapes pass
for claim in ["range 42\u201335", "mult 42\u00d735", "pipe 42|35",
              "semi 42;35", "triple 42/35/36", "clock 42:35:36",
              "dots 42..35..36", "sci 1E+5", "under 42_000_000",
              "money $42", "word word42word", "pct 42%\u201335%",
              "sup \u00b2", "arab \u0664\u0662", "eq 42", "tilde 42",
              "paren 42"]:
    chk(f"honest {claim!r}", attempt(claim, HONEST) is True)

# exemption-abuse shapes: document what reads as a name (INFO), and
# census live claims for each shape -- a shape with live count-shaped
# use would be must-fix, 0 live is the named-limit evidence.
abuse = [r"test(?:_[a-z]+)+_\d+", r"[a-z]+/\d+\.(?:json|py|log)",
         r"(?i:sha|unit|float|python|rc|mp)\d+", r"[a-z]+/[a-z]\d+",
         r"[A-Za-z]\d+/[A-Za-z]\d+", r"[0-9a-f]{8,}\.\.\.\d+",
         r"[a-z]\d+-\d+"]
d = json.load(open(os.path.join(OPS, "jobs.json")))
claims = [e["claim"] for j in d["jobs"] for e in
          (((j.get("code_done") if isinstance(j.get("code_done"), dict) else {}) or {}).get("derived") or [])
          if isinstance(e, dict) and isinstance(e.get("claim"), str)]
for pat in abuse:
    hits = sorted({t for c in claims for t in jobsdb._claim_tokens(c)
                   if re.fullmatch(pat, t)})
    print(f"CENSUS abuse {pat}: {len(hits)} distinct {hits[:8]}")
for tok in ["test_total_42", "counts/42.json", "sha42", "unit42",
            "total/f42", "C42/C43", "abcdef12...34", "f1-9999"]:
    print(f"INFO exempt {tok}: {jobsdb._claim_token_exemption(tok)}")
print(f"PLANTS {'FAIL' if fails else 'PASS'} {len(fails)} failures {fails}")
sys.exit(1 if fails else 0)
