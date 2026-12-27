"""REV-REDO2 own plants: in-memory only, live files read-only."""
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location(
    "cpr", "unit3-build/check_photo_reexpose.py")
cpr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cpr)
f = cpr.blend_binding_problems
PRE, POST = "4d37ea4b" + "0" * 56, "1704572d" + "0" * 56
fails = []
def check(name, got, want_pass):
    ok = (got == []) if want_pass else (bool(got) and all("FAIL" in g for g in got))
    print(("PASS" if ok else "FAIL"), name, got)
    if not ok: fails.append(name)

# honest paths
check("honest-applied", f({"blend_sha256": PRE}, {"sha256_before": POST},
      {"blend_sha256_before": PRE, "blend_sha256_after": POST}), True)
check("honest-preapply", f({"blend_sha256": PRE}, {"sha256_before": PRE}, None), True)
# vacuous equalities on before side: manifest == record-before, both bad
for name, bad in [("missing", None), ("empty", ""), ("int7", 7),
                  ("list", ["x"]), ("bool", True), ("dict", {"a": 1}),
                  ("float-nan", float("nan"))]:
    m = {} if name == "missing" else {"blend_sha256": bad}
    r = {"blend_sha256_after": POST} if name == "missing" else \
        {"blend_sha256_before": bad, "blend_sha256_after": POST}
    check("both-before-" + name, f(m, {"sha256_before": POST}, r), False)
# record-side guards alone, honest manifest, each field x bad shapes
for field in ("blend_sha256_before", "blend_sha256_after"):
    for name, bad in [("missing", None), ("empty", ""), ("int", 7),
                      ("list", []), ("bool", False)]:
        r = {"blend_sha256_before": PRE, "blend_sha256_after": POST}
        if name == "missing": del r[field]
        else: r[field] = bad
        check(f"record-{field}-{name}",
              f({"blend_sha256": PRE}, {"sha256_before": POST}, r), False)
# manifest / header non-dict and bad gen sha
check("manifest-nondict", f(["x"], {"sha256_before": POST}, None), False)
check("header-nondict", f({"blend_sha256": PRE}, ["x"], None), False)
check("gen-sha-empty", f({"blend_sha256": ""}, {"sha256_before": ""}, None), False)
check("gen-sha-int-eq-manifest", f({"blend_sha256": 7}, {"sha256_before": 7}, None), False)
# wrong-but-nonempty still mismatch by name
check("wrong-before", f({"blend_sha256": PRE}, {"sha256_before": POST},
      {"blend_sha256_before": "a" * 64, "blend_sha256_after": POST}), False)
check("wrong-after", f({"blend_sha256": PRE}, {"sha256_before": POST},
      {"blend_sha256_before": PRE, "blend_sha256_after": "b" * 64}), False)
# documented boundary: whitespace-only non-empty string is within reviewer
# scope (non-empty string); record must still match manifest + real gen sha
print("NOTE whitespace-manifest+record-before:",
      f({"blend_sha256": " "}, {"sha256_before": POST},
        {"blend_sha256_before": " ", "blend_sha256_after": POST}))
# live bindings + no-redraw claim
man = json.load(open("work/u3-photo-reexpose/manifest.json"))
hdr = json.load(open("unit3-build/dump-gen-c05/gen.json"))
print("live manifest blend", man["blend_sha256"][:8],
      "gen sha_before", hdr["sha256_before"][:8])
c05 = open("draft/u3/c05/manifest.json").read()
print("check script in c05 manifest inputs:", "check_photo_reexpose" in c05)
if "check_photo_reexpose" in c05: fails.append("c05-input")
print("FAILS", fails)
sys.exit(1 if fails else 0)
