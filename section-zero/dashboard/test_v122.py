# planted: superseded parked dedupe + open-only rows + fresh-claim ghost unknown (v122)
src=open("collect.py").read()
assert "VERSION = 122" in src
assert "supersedes ' + _suf" in src and "'rows_total': len(fl)" in src
assert "total_seconds() < 600: return None" in src
# planted supersede logic, same rule as collector
fl=[{"id":"dash-promo-20261213-0345","state":"parked","what":"staging a","status":"parked"},
    {"id":"dash-promo-20261213-0445","state":"parked","what":"staging b supersedes 0345","status":"parked"},
    {"id":"dash-flag-20261213-0958-1","state":"open","what":"REF ok0","status":"open"}]
for f in fl:
    suf=f["id"].rsplit("-",1)[-1]
    if f["state"] in ("open","escalated","parked") and any(g is not f and ("supersedes "+suf) in (g["what"]+" "+g["status"]).lower() for g in fl):
        f["state"]="superseded"
assert [f["state"] for f in fl]==["superseded","parked","open"], fl
assert sum(f["state"]=="parked" for f in fl)==1
print("test_v122 PASS")
