#!/usr/bin/env python3
"""live_verify.py — C478 gate (Hadi 2026-12-19 17:29): "We already have
a live page. Build into it." After a publish commit to
muse/section-zero-polish, prove the LIVE page actually serves the new
part; fail loudly if not. Video-agnostic; never pushes anything.

  live_verify.py --expect B001,B002,U1 [--commit <publish_sha>]
                 [--url https://hadi-nayebi.github.io/section-zero/]
                 [--video <context/video.json> | --no-video]
                 [--early --status <STATUS.json>] [--retries N] [--wait S]
  live_verify.py --selftest

The expected live root is resolved from context/video.json (C050:
the muse-scene/2 root it points at IS the video level), default
../../context/video.json beside this script; --video overrides,
--no-video skips the cross-check. The served launcher CONFIG must
match video.json live {repo, branch, root, scene} exactly, and the
default --url is video.json live.url. Fetches the live page. The page is a launcher: its CONFIG names
repo/branch/root/scene and the scene JSON loads live from
raw.githubusercontent.com at the branch head — the gate parses CONFIG
from the served page (never hardcodes it), fetches that scene JSON,
follows its $include fragments, and requires every expected beat/unit
id as a whole token in the page or that JSON. A page without CONFIG
falls back to JSON referenced relative to the page. With --commit,
the GitHub API must show the publish commit contained in the branch
head (compare status ahead/identical); diverged/behind refuses. Any expected id missing, the page
unreachable, or referenced JSON unfetchable = REFUSED, exit 1, each
fault named. --retries/--wait cover GitHub Pages propagation delay.

Early-watch (Hadi 17:22: tell him the first time the early part is
ready): with --early, a PASS writes "early_review_ready": true,
"early_review_link": <url>, "early_review_commit", "early_review_est"
into --status JSON — only if not already true, so the first early
publish is the one recorded. Exit 0 pass, 1 refuse, 2 usage.
"""
import datetime, json, os, re, sys, time, urllib.parse, urllib.request

DEFAULT_URL = "https://hadi-nayebi.github.io/section-zero/"
JSON_REF = re.compile(r"""["'(]([^"')\s]+\.json(?:\?[^"')\s]*)?)["')]""")
INCLUDE = re.compile(r'"\$include"\s*:\s*"([^"]+)"')


def _fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "sz-live-verify"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


CONFIG_RE = re.compile(r"const CONFIG\s*=\s*\{(.*?)\}", re.S)


def scene_url_from_page(page_text):
    """Launcher page -> the scene JSON URL it will load, or None."""
    m = CONFIG_RE.search(page_text)
    if not m:
        return None
    cfg = dict(re.findall(r"(\w+)\s*:\s*'([^']*)'", m.group(1)))
    if not all(k in cfg for k in ("repo", "branch", "root", "scene")):
        return None
    return ("https://raw.githubusercontent.com/{repo}/{branch}/"
            "{root}/scenes/{scene}").format(**cfg), cfg


def collect(url, fetch=_fetch, depth=3):
    """Return (texts {url: text}, errors [str], cfg or None).
    Breadth-first, each level fetched in parallel (scene JSON plus its
    fragments is megabytes; sequential fetch took minutes)."""
    from concurrent.futures import ThreadPoolExecutor
    texts, errors, cfg = {}, [], None
    level = [url]
    for d in range(depth + 1):
        todo = [u for u in level if u not in texts]
        if not todo:
            break
        def one(u):
            try:
                return u, fetch(u), None
            except Exception as e:
                return u, None, e
        with ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(one, todo))
        level = []
        for u, got, err in results:
            if err is not None:
                errors.append(f"fetch failed {u}: {err}")
                continue
            status, text = got
            if status != 200:
                errors.append(f"fetch {u} returned HTTP {status}")
                continue
            texts[u] = text
            if u == url:
                found = scene_url_from_page(text)
                if found:
                    scene_url, cfg = found
                    level.append(scene_url)
                    continue  # launcher: only its CONFIG scene is the film
            if d >= depth:
                continue
            # Inside JSON only $include is a load; other .json strings
            # are data (asset-intake paths 404 on live — planted by
            # reality 2026-12-19). Generic refs: HTML page only.
            refs = set(INCLUDE.findall(text))
            if u == url:
                refs |= set(JSON_REF.findall(text))
            for ref in refs:
                nxt = urllib.parse.urljoin(u, ref)
                if nxt not in texts and nxt not in level:
                    level.append(nxt)
    return texts, errors, cfg


def commit_contained(cfg, commit, fetch=_fetch):
    """None if contained, error string if definitively not, 'warn:..'
    if the API cannot answer (ids in served JSON still decide)."""
    api = (f"https://api.github.com/repos/{cfg['repo']}/compare/"
           f"{commit}...{urllib.parse.quote(cfg['branch'], safe='')}")
    try:
        status, text = fetch(api)
        state = json.loads(text).get("status")
    except Exception as e:
        return f"warn: cannot confirm commit {commit[:12]} in branch head: {e}"
    if state in ("ahead", "identical"):
        return None
    return (f"publish commit {commit[:12]} is NOT in live branch "
            f"{cfg['branch']} head (compare status {state})")


def load_video_root(path):
    """context/video.json -> expected live {url, repo, branch, root,
    scene}, or raise ValueError naming the fault."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    live = doc.get("live") if isinstance(doc, dict) else None
    if not isinstance(live, dict):
        raise ValueError(f"{path}: no live {{}} root (C050 video.json)")
    missing = [k for k in ("url", "repo", "branch", "root", "scene")
               if not live.get(k)]
    if missing:
        raise ValueError(f"{path}: live root missing {missing}")
    return {k: live[k] for k in ("url", "repo", "branch", "root", "scene")}


def verify(url, expect, fetch=_fetch, commit=None, video=None):
    texts, errors, cfg = collect(url, fetch)
    if video is not None:
        if cfg is None:
            errors.append("live page has no launcher CONFIG to match "
                          "against context/video.json live root "
                          f"({video['branch']}:{video['root']}/scenes/"
                          f"{video['scene']})")
        else:
            for k in ("repo", "branch", "root", "scene"):
                if cfg.get(k) != video[k]:
                    errors.append(
                        f"live launcher CONFIG {k}={cfg.get(k)!r} != "
                        f"context/video.json live.{k}={video[k]!r} "
                        "(served root is not the C050 root)")
    if commit and cfg:
        verdict = commit_contained(cfg, commit, fetch)
        if verdict and not verdict.startswith("warn:"):
            errors.append(verdict)
        elif verdict:
            print(f"live_verify {verdict}")
    if url not in texts:
        return errors or [f"live page {url} not fetched"]
    blob = "\n".join(texts.values())
    for eid in expect:
        if not re.search(r"(?<![A-Za-z0-9_.\-])" + re.escape(eid) +
                         r"(?![A-Za-z0-9_\-])", blob):
            errors.append(f"expected id {eid} NOT served by live page "
                          f"{url} or its {len(texts) - 1} referenced JSON file(s)")
    return errors


def early_watch(status_path, url, commit=None):
    """Write early_review_ready once. Returns True if this call wrote it."""
    doc = {}
    if os.path.isfile(status_path):
        with open(status_path, encoding="utf-8") as f:
            doc = json.load(f)
    if doc.get("early_review_ready") is True:
        return False
    doc["early_review_ready"] = True
    doc["early_review_link"] = url
    if commit:
        doc["early_review_commit"] = commit
    doc["early_review_est"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    tmp = status_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    os.replace(tmp, status_path)
    return True


def _selftest():
    import http.server, tempfile, threading
    site = {
        "/": '<html><script>fetch("scenes/root.json")</script></html>',
        "/scenes/root.json": '{"beats":[{"id":"B001"},{"id":"B002"}],'
                             '"$include":"unit-01.json"}',
        "/scenes/unit-01.json": '{"unit":{"id":"U1","beats":[{"id":"B003"}]}}',
    }
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = site.get(self.path)
            if body is None:
                self.send_response(404); self.end_headers(); return
            self.send_response(200); self.end_headers()
            self.wfile.write(body.encode())
        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    cases = []
    cases.append(("published ids served (page+JSON+$include) passes",
                  verify(base, ["B001", "B003", "U1"]) == []))
    cases.append(("unpublished id fails loudly",
                  any("B099" in e for e in verify(base, ["B001", "B099"]))))
    cases.append(("substring of a longer id does not count",
                  verify(base, ["B00"]) != []))
    cases.append(("unreachable page fails",
                  verify(base + "nope/", ["B001"]) != []))
    with tempfile.TemporaryDirectory() as td:
        st = os.path.join(td, "STATUS.json")
        json.dump({"units": {}}, open(st, "w"))
        wrote = early_watch(st, base, "abc123")
        doc = json.load(open(st))
        cases.append(("early-watch writes ready+link+commit once",
                      wrote and doc["early_review_ready"] is True
                      and doc["early_review_link"] == base
                      and doc["early_review_commit"] == "abc123"
                      and doc["units"] == {}))
        cases.append(("early-watch second publish does not rewrite",
                      early_watch(st, "http://other/", "def456") is False
                      and json.load(open(st))["early_review_link"] == base))
    launcher = ("<script>const CONFIG = { repo: 'o/r', branch: 'live',"
                " root: 'sys', scene: 'root.json' };</script>")
    raw = "https://raw.githubusercontent.com/o/r/live/sys/scenes/"
    fake = {base: (200, launcher),
            raw + "root.json": (200, '{"beats":[{"id":"B001"}],'
                                     '"$include":"frag.json"}'),
            raw + "frag.json": (200, '{"unit":{"id":"U1"}}'),
            "https://api.github.com/repos/o/r/compare/abc...live":
                (200, '{"status":"ahead"}'),
            "https://api.github.com/repos/o/r/compare/xyz...live":
                (200, '{"status":"diverged"}')}
    def fake_fetch(u, timeout=30):
        if u not in fake:
            raise OSError(f"404 {u}")
        return fake[u]
    cases.append(("launcher CONFIG scene+$include served passes",
                  verify(base, ["B001", "U1"], fake_fetch, commit="abc") == []))
    cases.append(("publish commit not in live branch fails",
                  verify(base, ["B001"], fake_fetch, commit="xyz") != []))
    # C050: expected live root resolved from context/video.json.
    video = {"url": base, "repo": "o/r", "branch": "live",
             "root": "sys", "scene": "root.json"}
    cases.append(("launcher CONFIG matching video.json root passes",
                  verify(base, ["B001"], fake_fetch, video=video) == []))
    bad = dict(video, scene="other.json")
    cases.append(("launcher CONFIG != video.json root fails",
                  any("video.json" in e
                      for e in verify(base, ["B001"], fake_fetch, video=bad))))
    with tempfile.TemporaryDirectory() as td:
        vp = os.path.join(td, "video.json")
        json.dump({"schema": "video-root/1", "live": video}, open(vp, "w"))
        cases.append(("load_video_root reads live root",
                      load_video_root(vp) == video))
        json.dump({"live": {"url": base}}, open(vp, "w"))
        try:
            load_video_root(vp)
            cases.append(("load_video_root refuses incomplete root", False))
        except ValueError:
            cases.append(("load_video_root refuses incomplete root", True))
    srv.shutdown()
    failed = 0
    for name, ok in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
        failed += 0 if ok else 1
    print(f"live_verify selftest: {len(cases) - failed}/{len(cases)}")
    return 1 if failed else 0


def main(argv):
    if "--selftest" in argv:
        return _selftest()
    opts, flags = {}, set()
    it = iter(argv[1:])
    for a in it:
        if a in ("--early", "--no-video"):
            flags.add(a[2:])
        elif a.startswith("--"):
            opts[a[2:]] = next(it, None)
    if not opts.get("expect"):
        print(__doc__)
        return 2
    video = None
    if "no-video" not in flags:
        vpath = opts.get("video") or os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..", "..", "context", "video.json")
        try:
            video = load_video_root(vpath)
        except (OSError, ValueError) as e:
            print(f"live_verify REFUSED: cannot resolve live root from "
                  f"context/video.json: {e} (pass --no-video to skip)")
            return 1
    url = opts.get("url") or (video or {}).get("url") or DEFAULT_URL
    expect = [e.strip() for e in opts["expect"].split(",") if e.strip()]
    retries, wait = int(opts.get("retries", 0)), float(opts.get("wait", 20))
    errs = verify(url, expect, commit=opts.get("commit"), video=video)
    for attempt in range(retries):
        if not errs:
            break
        print(f"live_verify: not live yet ({len(errs)} fault(s)), "
              f"retry {attempt + 1}/{retries} in {wait}s (Pages delay?)")
        time.sleep(wait)
        errs = verify(url, expect, commit=opts.get("commit"), video=video)
    if errs:
        print(f"live_verify REFUSED — live page does not serve the publish"
              + (f" (commit {opts['commit']})" if opts.get("commit") else "")
              + ":")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"live_verify PASS: {url} serves {', '.join(expect)}"
          + (f" (publish commit {opts['commit']})" if opts.get("commit") else ""))
    if "early" in flags:
        if not opts.get("status"):
            print("live_verify REFUSED: --early needs --status <STATUS.json>")
            return 1
        if early_watch(opts["status"], url, opts.get("commit")):
            print(f"EARLY-WATCH: first early part is live — wrote "
                  f"early_review_ready + link into {opts['status']}; "
                  f"tell Hadi now: {url}")
        else:
            print("early-watch: already recorded, first publish stands")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
