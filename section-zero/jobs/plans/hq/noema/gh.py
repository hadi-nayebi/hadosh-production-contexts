#!/usr/bin/env python3
"""Direct-token GitHub access for main-1015 cycle. Counts calls in gh_calls.txt."""
import json, sys, urllib.request, pathlib
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HERE = pathlib.Path(__file__).resolve().parent
OWNER, REPO, BRANCH = "hadi-nayebi", "hadosh-production-contexts", "muse/sz-jobs"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

def call(method, url, payload=None):
    counter = HERE / "gh_calls.txt"
    n = int(counter.read_text()) if counter.exists() else 0
    counter.write_text(str(n + 1))
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
        headers={"Accept": "application/vnd.github+json", "Content-Type": "application/json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "noema-learning-0317"})
    add_surrogate_to_request(req, "custom.github-actions", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")

def error_messages(body):
    """ESC-GH-ERRPRINT-0510 (row 40611): every error message field, untruncated.

    GraphQL errors carry the cause in errors[].message, often AFTER long
    data/extensions payloads, so printing str(body)[:N] cut the cause off
    (40291 commit FAILED twice, cause unnamed). Extract messages first.
    """
    msgs = []
    if isinstance(body, dict):
        for e in body.get("errors") or []:
            if isinstance(e, dict) and e.get("message"):
                msgs.append(str(e["message"]))
            elif e:
                msgs.append(str(e))
        if body.get("message"):
            msgs.append(str(body["message"]))
    return msgs

def format_error(status, body):
    """One line naming the cause: status + full error message(s)."""
    msgs = error_messages(body)
    if msgs:
        return f"status={status} error: " + " | ".join(m.replace(chr(10), " ") for m in msgs)
    return f"status={status} error: no message field; body={str(body)[:500]}"

def selftest_errprint():
    # Planted: cause sits past char 800, where the old [:800]/[:500] print cut it.
    pad = "x" * 900
    body = {"data": {"pad": pad},
            "errors": [{"message": "Expected head oid 8f142d3f but branch moved",
                        "type": "UNPROCESSABLE", "path": ["createCommitOnBranch"]}]}
    line = format_error(200, body)
    rest = {"message": "Bad credentials", "documentation_url": "https://docs.github.com"}
    cases = [("planted GraphQL message past 800 shown in full",
              "Expected head oid 8f142d3f but branch moved" in line),
             ("planted line is one line, no truncated body dump",
              "\n" not in line and pad not in line and len(line) < 200),
             ("REST top-level message shown", "Bad credentials" in format_error(401, rest)),
             ("no-message fallback still prints status+body",
              format_error(500, {"weird": 1}).startswith("status=500 error: no message field"))]
    for name, ok in cases: print(("PASS" if ok else "FAIL"), name)
    print("planted line:", line)
    print("ALL PASS" if all(ok for _, ok in cases) else "FAILURES")
    return 0 if all(ok for _, ok in cases) else 1

def graphql(query):
    status, body = call("POST", "https://api.github.com/graphql", {"query": query})
    if status != 200 or body.get("errors"):
        raise SystemExit("graphql " + format_error(status, body))
    return body["data"]


# --- future-stamp gate (learn0317-1214, row 35201/35241, L-724) ---
# Mirrors jobcommit.py thresholds: front-matter updated >2min future refused,
# body done-stamp >5min future refused, America/New_York. Runs BEFORE any
# GitHub call in commit, so direct-token commits cannot bypass the gate.
import re as _re, datetime as _dt, zoneinfo as _zi
def future_stamp_gate(text, now=None):
    now = now or _dt.datetime.now(_zi.ZoneInfo("America/New_York")).replace(tzinfo=None)
    for m in _re.finditer(r'(?m)^updated:\s*"?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', text):
        ts=_dt.datetime.strptime(m.group(1),"%Y-%m-%d %H:%M")
        if (ts-now).total_seconds()>120: return f"REFUSED future updated stamp {m.group(1)} now {now:%Y-%m-%d %H:%M}"
    for m in _re.finditer(r'(?m)^done(?:-partial|-unreviewed)?\b[^\n]*?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', text):
        ts=_dt.datetime.strptime(m.group(1),"%Y-%m-%d %H:%M")
        if (ts-now).total_seconds()>300: return f"REFUSED future body stamp {m.group(1)} now {now:%Y-%m-%d %H:%M}"
    return None
def selftest_future_stamp():
    now=_dt.datetime(2026,12,14,3,17)
    cases=[("planted updated +10min refused", future_stamp_gate('updated: "2026-12-14 03:27 EST"',now) is not None),
           ("planted body +10min refused", future_stamp_gate('done-unreviewed 2026-12-14 03:27 EST X',now) is not None),
           ("clean updated passes", future_stamp_gate('updated: "2026-12-14 03:17 EST"',now) is None),
           ("clean body passes", future_stamp_gate('done-unreviewed 2026-12-14 03:17 EST X',now) is None)]
    for name,ok in cases: print(("PASS" if ok else "FAIL"),name)
    print("ALL PASS" if all(ok for _,ok in cases) else "FAILURES")
    return 0 if all(ok for _,ok in cases) else 1

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "selftest-future-stamp": raise SystemExit(selftest_future_stamp())
    if cmd == "selftest-errprint": raise SystemExit(selftest_errprint())
    if cmd == "fetch":
        paths = sys.argv[2:]
        frags = []
        for i, p in enumerate(paths):
            frags.append(f'f{i}: object(expression: "{BRANCH}:{p}") {{ ... on Blob {{ text byteSize oid }} }}')
        q = ('query { repository(owner:"%s", name:"%s") { ref(qualifiedName:"refs/heads/%s") '
             '{ target { oid } } %s } }') % (OWNER, REPO, BRANCH, " ".join(frags))
        data = graphql(q)["repository"]
        print("HEAD", data["ref"]["target"]["oid"])
        for i, p in enumerate(paths):
            blob = data.get(f"f{i}")
            out = HERE / "verify2" / p
            out.parent.mkdir(parents=True, exist_ok=True)
            if blob is None:
                print("MISSING", p)
                continue
            out.write_text(blob["text"] or "")
            print("OK", p, blob["byteSize"], blob["oid"][:12], "truncated" if blob["byteSize"] > len((blob["text"] or "").encode()) else "")
    elif cmd == "commit":
        # commit <expected_head> <headline> <manifest.json>  manifest: {repo_path: local_file}
        import base64
        expected, headline = sys.argv[2], sys.argv[3]
        manifest = json.loads(pathlib.Path(sys.argv[4]).read_text())
        for _p,_f in manifest.items():
            _bad=future_stamp_gate(pathlib.Path(_f).read_text(errors="ignore"))
            if _bad: print("423",_bad,_p); raise SystemExit(1)
        additions = [{"path": p, "contents": base64.b64encode(pathlib.Path(f).read_bytes()).decode()}
                     for p, f in manifest.items()]
        mutation = """
        mutation($input: CreateCommitOnBranchInput!) {
          createCommitOnBranch(input: $input) { commit { oid url } }
        }"""
        variables = {"input": {
            "branch": {"repositoryNameWithOwner": f"{OWNER}/{REPO}", "branchName": BRANCH},
            "message": {"headline": headline},
            "expectedHeadOid": expected,
            "fileChanges": {"additions": additions}}}
        status, body = call("POST", "https://api.github.com/graphql",
                            {"query": mutation, "variables": variables})
        if status != 200 or body.get("errors"):
            print("commit FAILED " + format_error(status, body)); raise SystemExit(1)
        _commit = ((body.get("data") or {}).get("createCommitOnBranch") or {}).get("commit") or {}
        print(status, "commit", _commit.get("oid"), _commit.get("url", ""))
    elif cmd == "fetchb":
        branch, paths = sys.argv[2], sys.argv[3:]
        frags=[]
        for i,p_ in enumerate(paths):
            frags.append(f'f{i}: object(expression: "{branch}:{p_}") {{ ... on Blob {{ text byteSize oid }} }}')
        q=('query { repository(owner:"%s", name:"%s") { ref(qualifiedName:"refs/heads/%s") { target { oid } } %s } }')%(OWNER,REPO,branch," ".join(frags))
        data=graphql(q)["repository"]; print("HEAD",branch,data["ref"]["target"]["oid"])
        for i,p_ in enumerate(paths):
            blob=data.get(f"f{i}"); out=HERE/"srcb"/p_; out.parent.mkdir(parents=True,exist_ok=True)
            if blob is None: print("MISSING",p_); continue
            out.write_text(blob["text"] or ""); print("OK",p_,blob["byteSize"],blob["oid"])
    elif cmd == "head":
        status, body = call("GET", f"https://api.github.com/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
        print(status, body.get("object", {}).get("sha"), body.get("message", ""))
