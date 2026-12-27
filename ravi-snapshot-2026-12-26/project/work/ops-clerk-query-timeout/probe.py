"""OPS-CLERK-QUERY-TIMEOUT probe: the documented header query in
chat_scan.py must filter/order/LIMIT events in a CTE before joining
messages (the flat join timed out live). Old .before copy must FAIL."""
import pathlib, sys
OPS = pathlib.Path.home() / "workspace/goals/section-zero-blender-film/hidden_files/ops"
HERE = pathlib.Path(__file__).parent

def check(text):
    problems = []
    if "hatch_cte_ev" not in text:
        problems.append("no hatch_cte_ev CTE: events not filtered before join")
    cte = text.find("hatch_cte_ev")
    join = text.find("JOIN runtime.messages")
    limit = text.find("LIMIT 200")
    if join != -1 and limit != -1 and limit > join:
        problems.append("LIMIT 200 after JOIN: join runs before limit")
    if "FROM runtime.events e JOIN runtime.messages" in text:
        problems.append("flat events-messages join present")
    return problems

new = (OPS / "chat_scan.py").read_text()
old = (HERE / "chat_scan.py.before").read_text()
print("old header problems:", check(old))
print("new header problems:", check(new))
ok = check(old) and not check(new)
print("PROBE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
