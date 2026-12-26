#!/usr/bin/env python3
"""Read-only fal Platform API helper (custom.fal).

Usage:
  fal_api.py balance                         GET /v1/account/billing?expand=credits
  fal_api.py pricing ENDPOINT_ID [...]       GET /v1/models/pricing
  fal_api.py requests ENDPOINT_ID [--start YYYY-MM-DD] [--end ...] [--status success]
                      [--payloads] [--out FILE]   all pages of /v1/models/requests/by-endpoint
  fal_api.py usage ENDPOINT_ID [--start ...] [--end ...]   GET /v1/models/usage
  fal_api.py get PATH?QUERY                  any GET under https://api.fal.ai/v1

The stored credential is the full Authorization value ("Key ..."); the helper
never adds a prefix and never sees the real key (dynamic_credentials swaps a
surrogate). This helper only does GET. It cannot submit model requests.
"""
import argparse, json, sys, urllib.parse, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

API = "https://api.fal.ai/v1"
HOSTS = ["queue.fal.run", "fal.run", "api.fal.ai", "rest.alpha.fal.ai", "v3.fal.media", "fal.media"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused, verify the endpoint")


def get(path, params=None):
    url = API + path
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, method="GET")
    req.add_header("Accept", "application/json")
    add_surrogate_to_request(req, "custom.fal", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as r:
            return read_json_response(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:600]
        raise SystemExit(f"HTTP {e.code} GET {path}: {msg}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("balance")
    pr = sub.add_parser("pricing"); pr.add_argument("endpoint", nargs="+")
    rq = sub.add_parser("requests"); rq.add_argument("endpoint", nargs="+")
    for s in (rq,):
        s.add_argument("--start"); s.add_argument("--end"); s.add_argument("--status")
        s.add_argument("--payloads", action="store_true"); s.add_argument("--out")
        s.add_argument("--max-pages", type=int, default=50)
    us = sub.add_parser("usage"); us.add_argument("endpoint", nargs="+")
    us.add_argument("--start"); us.add_argument("--end")
    g = sub.add_parser("get"); g.add_argument("path")
    a = p.parse_args()

    if a.cmd == "balance":
        out = get("/account/billing", {"expand": "credits"})
    elif a.cmd == "pricing":
        out = get("/models/pricing", {"endpoint_id": a.endpoint})
    elif a.cmd == "usage":
        q = {"endpoint_id": a.endpoint}
        if a.start: q["start"] = a.start
        if a.end: q["end"] = a.end
        out = get("/models/usage", q)
    elif a.cmd == "requests":
        q = {"endpoint_id": a.endpoint, "limit": 100}
        for k in ("start", "end", "status"):
            if getattr(a, k): q[k] = getattr(a, k)
        if a.payloads: q["expand"] = "payloads"
        items, cursor = [], None
        for _ in range(a.max_pages):
            page = get("/models/requests/by-endpoint", dict(q, **({"cursor": cursor} if cursor else {})))
            items += page.get("items", [])
            cursor = page.get("next_cursor")
            if not cursor:
                break
        out = {"count": len(items), "items": items}
        if a.out:
            with open(a.out, "w") as f:
                json.dump(out, f, indent=1)
            out = {"count": len(items), "saved": a.out}
    else:
        out = get(a.path if a.path.startswith("/") else "/" + a.path)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
