#!/usr/bin/env python3
"""GitHub REST helper using Hadi's fine-grained PAT (custom.github-pat).

Usage:
  gh_api.py get <path>                       e.g. /repos/OWNER/REPO
  gh_api.py post|patch|put|delete <path> [--json FILE]
  gh_api.py commit --repo OWNER/REPO --branch BR [--base BR_OR_SHA] -m MSG \
        --file LOCAL:REPO_PATH [--file ...] [--delete REPO_PATH ...]
     Creates BR from --base if missing, uploads files as blobs (binary ok,
     <100 MB each), makes one commit on top of BR, fast-forwards the ref.
  gh_api.py pr --repo OWNER/REPO --head BR --base BR --title T --body-file F [--draft]
The token never appears here; dynamic_credentials swaps it in.
"""
import argparse, base64, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

API = "https://api.github.com"
HOSTS = ["api.github.com", "uploads.github.com"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, body=None, ok404=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method.upper())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-pat", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=300) as r:
            if r.status == 204:
                return {}
            return read_json_response(r)
    except urllib.error.HTTPError as e:
        if ok404 and e.code == 404:
            return None
        msg = e.read().decode(errors="replace")[:800]
        raise SystemExit(f"HTTP {e.code} {method} {path}: {msg}")


def ref_sha(repo, branch):
    r = call("get", f"/repos/{repo}/git/ref/heads/{branch}", ok404=True)
    return r["object"]["sha"] if r else None


def commit(a):
    repo = a.repo
    head = ref_sha(repo, a.branch)
    if head is None:
        base = a.base or "main"
        base_sha = base if len(base) == 40 else ref_sha(repo, base)
        if not base_sha:
            raise SystemExit(f"base {base} not found")
        call("post", f"/repos/{repo}/git/refs", {"ref": f"refs/heads/{a.branch}", "sha": base_sha})
        head = base_sha
        print(f"created branch {a.branch} at {base_sha}")
    base_tree = call("get", f"/repos/{repo}/git/commits/{head}")["tree"]["sha"]
    tree = []
    for spec in a.file or []:
        local, rpath = spec.split(":", 1)
        content = base64.b64encode(open(local, "rb").read()).decode()
        blob = call("post", f"/repos/{repo}/git/blobs", {"content": content, "encoding": "base64"})
        tree.append({"path": rpath, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        print(f"blob {rpath} {blob['sha']}")
    for rpath in a.delete or []:
        tree.append({"path": rpath, "mode": "100644", "type": "blob", "sha": None})
    t = call("post", f"/repos/{repo}/git/trees", {"base_tree": base_tree, "tree": tree})
    c = call("post", f"/repos/{repo}/git/commits", {"message": a.m, "tree": t["sha"], "parents": [head]})
    call("patch", f"/repos/{repo}/git/refs/heads/{a.branch}", {"sha": c["sha"], "force": False})
    print(json.dumps({"branch": a.branch, "commit": c["sha"], "parent": head}))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    for m in ["get", "post", "patch", "put", "delete"]:
        s = sub.add_parser(m); s.add_argument("path"); s.add_argument("--json")
    c = sub.add_parser("commit")
    c.add_argument("--repo", required=True); c.add_argument("--branch", required=True)
    c.add_argument("--base"); c.add_argument("-m", required=True)
    c.add_argument("--file", action="append"); c.add_argument("--delete", action="append")
    r = sub.add_parser("pr")
    for k in ["--repo", "--head", "--base", "--title", "--body-file"]:
        r.add_argument(k, required=True)
    r.add_argument("--draft", action="store_true")
    a = p.parse_args()
    if a.cmd == "commit":
        return commit(a)
    if a.cmd == "pr":
        body = {"title": a.title, "head": a.head, "base": a.base,
                "body": open(a.body_file).read(), "draft": a.draft}
        print(json.dumps(call("post", f"/repos/{a.repo}/pulls", body), indent=1)[:4000])
        return
    body = json.load(open(a.json)) if getattr(a, "json", None) else None
    print(json.dumps(call(a.cmd, a.path, body), indent=1))


if __name__ == "__main__":
    main()
