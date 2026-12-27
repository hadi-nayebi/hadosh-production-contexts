"""OPS-CLERK-QUERY-TIMEOUT-2 probe: the documented primary in
chat_scan.py header is the two-query IN form measured fast on short
AND day windows. Known-bad: round-1 CTE-join header (.before here),
flat-join header (round 1 .before), lowercase join plant, CTE name in
comment + flat join under alias plant -- all refused by name."""
import pathlib, re, sys
OPS = pathlib.Path.home() / "workspace/goals/section-zero-blender-film/hidden_files/ops"
HERE = pathlib.Path(__file__).parent
R1 = HERE.parent / "ops-clerk-query-timeout" / "chat_scan.py.before"

def query_region(text):
    a = text.find("Query 1")
    b = text.find("(Two queries")
    if a != -1 and b != -1 and b > a:
        return text[a:b]
    return text[:text.find('"""', 3)]  # old headers: whole docstring

def check(text):
    q = query_region(text)
    low = q.lower()
    problems = []
    if "event_seq in (select event_seq from runtime.events" not in low:
        problems.append("no IN-subquery primary: bodies not fetched by IN form")
    if re.search(r"\bjoin\s+runtime\.messages\b", low):
        problems.append("join to runtime.messages in documented query: join forms timed out under load")
    if "from runtime.events e join" in low or "hatch_cte_ev h join" in low:
        problems.append("known-bad join shape present (flat or CTE-join)")
    if low.count("limit 200") < 2:
        problems.append("LIMIT 200 missing from one of the two queries")
    return problems

new = (OPS / "chat_scan.py").read_text()
cte_join = (HERE / "chat_scan.py.before").read_text()
flat = R1.read_text()
plants = {
    "lowercase join": new.replace("ORDER BY event_seq\n\n(Two queries",
        "JOIN runtime.messages m ON m.event_seq=event_seq\n\n(Two queries"),
    "cte-name comment + alias flat join": new.replace("Query 2 (bodies, same SINCE):",
        "Query 2 hatch_cte_ev (bodies): FROM runtime.events ev JOIN runtime.messages m ON m.event_seq=ev.event_seq --"),
}
print("cte-join header problems:", check(cte_join))
print("flat-join header problems:", check(flat))
for name, p in plants.items():
    print(name, "problems:", check(p))
print("new header problems:", check(new))
ok = check(cte_join) and check(flat) and all(check(p) for p in plants.values()) and not check(new)
print("PROBE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
