#!/usr/bin/env python3
"""Chatterbox submit helper for Section Zero narration (custom.fal).

DRY-RUN IS THE DEFAULT. Nothing is sent to a paid endpoint unless BOTH
--live and --confirm-cost <USD> are given and the amount equals the cost this
script computes. Rule 0 (section_zero_standards): no generation until Hadi has
locked Units 1-6 and said go.

Usage:
  fal_submit.py plan    U07-R01 [U07-R02 ...]     dry run (default): exact request JSON,
                                                  characters, billed units, cost
  fal_submit.py estimate U07-R01 [...]            fal's FREE estimate API
                                                  (POST api.fal.ai/v1/models/pricing/estimate;
                                                  fal docs: "estimating is never billed")
  fal_submit.py submit  U07-R01 [...] --live --confirm-cost 0.225
                                                  real queue submissions (billed)

Options:
  --cands N        candidates (seeds) per request; default = plan's `cand` max per request, capped 3
  --seeds a,b,c    explicit seeds (applied to every request); default = fixed seeds derived
                   from the request id (stable, recorded)
  --allow-held     required for requests the plan marks "held" (U07-R03 waits on B078)
  --show-ref       print the real reference URL in the dry run (private; default redacted)

Request text = locked beat texts in play order joined by ONE space, exactly as in
narration-find/batch/batch-plan.json (BATCH-PIPELINE.md §1.4). House recipe:
exaggeration 0.62, cfg 0.30, temperature 0.70, approved reference clip.
Billing: $0.025 per 1,000 characters, each call rounds up to whole 1,000-char units.

The credential is read exactly as fal_api.py does (dynamic_credentials surrogate,
swapped only on registered hosts). It is never printed or logged.
"""
import argparse, hashlib, json, math, os, sys, time, urllib.error, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
PLAN = os.path.join(PROJ, "narration-find/batch/batch-plan.json")
URLS = os.path.join(PROJ, "narration-find/fal-urls/urls.txt")
LOGDIR = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/narration/fal-submits")
ENDPOINT = "fal-ai/chatterbox/text-to-speech"
QUEUE = "https://queue.fal.run/" + ENDPOINT
ESTIMATE = "https://api.fal.ai/v1/models/pricing/estimate"
HOSTS = ["queue.fal.run", "fal.run", "api.fal.ai", "rest.alpha.fal.ai", "v3.fal.media", "fal.media"]
RATE_PER_UNIT = 0.025   # USD per 1,000 characters, account-verified Dec 23, 2026
UNIT_CHARS = 1000
MAX_CHARS = 480         # 40 s silent generation cutoff -> cap (BATCH-PIPELINE)
RECIPE = {"exaggeration": 0.62, "cfg": 0.30, "temperature": 0.70}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused, verify the endpoint")


def load_requests():
    d = json.load(open(PLAN))
    out = {}
    for unit, reqs in d.items():
        for r in reqs:
            out[r["id"]] = r
    return out


def ref_url():
    for line in open(URLS):
        if "approved-unit-one-voice" in line:
            return line.strip()
    raise SystemExit("reference URL not found in fal-urls/urls.txt")


def seeds_for(rid, n, explicit):
    if explicit:
        s = [int(x) for x in explicit.split(",")]
        if len(s) < n:
            raise SystemExit(f"--seeds gives {len(s)} seeds, need {n}")
        return s[:n]
    return [int(hashlib.sha256(f"{rid}-cand{k}".encode()).hexdigest()[:8], 16) % 2**31 for k in range(1, n + 1)]


def build(r, a):
    text = " ".join(b["text"] for b in r["beats"])
    if len(text) != r["chars"]:
        raise SystemExit(f"{r['id']}: joined text {len(text)} chars != plan {r['chars']}; plan drifted, stop")
    if len(text) > MAX_CHARS:
        raise SystemExit(f"{r['id']}: {len(text)} chars over the {MAX_CHARS}-char cap")
    n = a.cands or min(3, max(b.get("cand", 3) for b in r["beats"]))
    url = ref_url()
    calls = [dict(text=text, audio_url=url, seed=s, **RECIPE) for s in seeds_for(r["id"], n, a.seeds)]
    units = math.ceil(len(text) / UNIT_CHARS)
    return text, calls, units, round(units * RATE_PER_UNIT * len(calls), 6)


def show(calls, reveal):
    for c in calls:
        c = dict(c)
        if not reveal:
            c["audio_url"] = "<approved-unit-one-voice reference, private; --show-ref to print>"
        print(json.dumps(c, ensure_ascii=False))


def post(url, body):
    from dynamic_credentials import add_surrogate_to_request, read_json_response
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    add_surrogate_to_request(req, "custom.fal", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            return read_json_response(resp)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code} POST {url.split('?')[0]}: {e.read().decode(errors='replace')[:600]}")


# ---------------------------------------------------------------- fetch (free reads only)
TAKES = os.path.join(PROJ, "narration-find/batch/takes")
QUEUE_HOSTS = ["queue.fal.run", "fal.run", "api.fal.ai", "rest.alpha.fal.ai"]
MEDIA_HOSTS = ["v3.fal.media", "fal.media", "storage.googleapis.com"]
AUDIO_EXT = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}
MOCK = None   # {url: {"json": {...}} | {"file": path} | {"seq": [...]}} when --mock is given


def _host(url):
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https":
        raise SystemExit(f"refused non-https URL ({u.scheme})")
    return u.hostname or ""


def _mock(url):
    m = MOCK.get(url)
    if m is None:
        raise SystemExit(f"mock: no fixture for {url}")
    if "seq" in m:                      # successive polls return successive entries
        cur = m["seq"][0]
        if len(m["seq"]) > 1:
            m["seq"].pop(0)
        return cur
    return m


def get_json(url):
    """GET a queue status/response URL. Free read; never POST."""
    h = _host(url)
    if not any(h == x or h.endswith("." + x) for x in QUEUE_HOSTS):
        raise SystemExit(f"refused status/response host {h}")
    if "/requests/" not in url:
        raise SystemExit("refused: not a queue request URL (fetch never calls a submit endpoint)")
    if MOCK is not None:
        return _mock(url)["json"]
    from dynamic_credentials import add_surrogate_to_request, read_json_response
    req = urllib.request.Request(url, method="GET")
    req.add_header("Accept", "application/json")
    add_surrogate_to_request(req, "custom.fal", allowed_hosts=HOSTS)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            return read_json_response(resp)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code} GET {url.split('?')[0]}: {e.read().decode(errors='replace')[:300]}")


def download(url, dest):
    """Fetch a finished media file (public fal CDN, no credential sent)."""
    h = _host(url)
    if not any(h == x or h.endswith("." + x) for x in MEDIA_HOSTS):
        raise SystemExit(f"refused media host {h}")
    tmp = dest + ".part"
    if MOCK is not None:
        import shutil
        shutil.copyfile(_mock(url)["file"], tmp)
    else:
        with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url), timeout=120) as r, \
                open(tmp, "wb") as f:
            while True:
                b = r.read(1 << 16)
                if not b:
                    break
                f.write(b)
    os.replace(tmp, dest)


def probe(path):
    import subprocess
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                          "stream=sample_rate,channels:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    st = (d.get("streams") or [{}])[0]
    return {"duration_s": round(float(d["format"]["duration"]), 3),
            "sample_rate": int(st.get("sample_rate", 0)), "channels": int(st.get("channels", 0))}


def poll(rec, max_wait, every):
    t0 = time.time()
    while True:                         # bounded: exits at COMPLETED, error, or max_wait
        st = get_json(rec["status_url"])
        s = st.get("status")
        if s == "COMPLETED":
            if st.get("error"):
                return "ERROR", st.get("error")
            return "COMPLETED", None
        if s not in ("IN_QUEUE", "IN_PROGRESS"):
            return "ERROR", f"status {s}"
        if time.time() - t0 + every > max_wait:
            return "TIMEOUT", f"still {s} after {int(time.time() - t0)} s (max {max_wait} s)"
        time.sleep(every)


def fetch_main(argv):
    global MOCK
    p = argparse.ArgumentParser(prog="fal_submit.py fetch",
                                description="Poll logged submissions (free GETs), download finished takes.")
    p.add_argument("logs", nargs="+", help="submission .jsonl log(s) in fal-submits/, or 'latest'")
    p.add_argument("--max-wait", type=int, default=300, help="hard cap per take, seconds (default 300)")
    p.add_argument("--every", type=float, default=5.0, help="poll interval, seconds")
    p.add_argument("--takes-dir", default=TAKES)
    p.add_argument("--mock", help="offline test: JSON fixture mapping URLs to responses/files")
    a = p.parse_args(argv)
    if a.max_wait > 1800:
        raise SystemExit("--max-wait capped at 1800 s")
    if a.mock:
        MOCK = json.load(open(a.mock))
    logs = []
    for l in a.logs:
        if l == "latest":
            c = sorted(f for f in os.listdir(LOGDIR) if f.endswith(".jsonl"))
            if not c:
                raise SystemExit("no submission logs")
            l = os.path.join(LOGDIR, c[-1])
        logs.append(l)
    plan = load_requests()
    counters, failed = {}, 0
    for log in logs:
        recs = [json.loads(x) for x in open(log) if x.strip()]
        for rec in recs:
            rid = rec["request"]
            counters[rid] = counters.get(rid, 0) + 1
            n = counters[rid]
            outdir = os.path.join(a.takes_dir, rid)
            os.makedirs(outdir, exist_ok=True)
            reqjson = os.path.join(outdir, "request.json")   # split.py input: locked beats in play order
            if not os.path.exists(reqjson) and rid in plan:
                json.dump({"request": rid, "beats": [{"beat": b["beat"], "text": b["text"]}
                                                     for b in plan[rid]["beats"]]},
                          open(reqjson, "w"), indent=1, ensure_ascii=False)
            existing = [f for f in os.listdir(outdir) if f.startswith(f"take-{n}.")]
            if existing:
                print(f"   {rid} take {n}: exists ({existing[0]}), refusing to overwrite; skipped")
                continue
            state, why = poll(rec, a.max_wait, a.every)
            if state != "COMPLETED":
                failed += 1
                print(f"   {rid} take {n}: {state} {why}")
                continue
            res = get_json(rec["response_url"])
            au = res.get("audio") or {}
            url = au.get("url") if isinstance(au, dict) else au
            if not url:
                failed += 1
                print(f"   {rid} take {n}: response has no audio url; keys {sorted(res)}")
                continue
            ext = os.path.splitext(url.split("?")[0])[1].lower()
            if ext not in AUDIO_EXT:
                ext = {"audio/wav": ".wav", "audio/mpeg": ".mp3"}.get(au.get("content_type", ""), ".wav")
            dest = os.path.join(outdir, f"take-{n}{ext}")
            if os.path.exists(dest):
                print(f"   {rid} take {n}: {dest} exists, refusing to overwrite")
                continue
            download(url, dest)
            meta = probe(dest)
            meta.update(request=rid, take=n, file=os.path.basename(dest), seed=rec.get("seed"),
                        request_id=rec.get("request_id"), text=rec.get("text"),
                        sha256=hashlib.sha256(open(dest, "rb").read()).hexdigest(),
                        fetched=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
            with open(os.path.join(outdir, "takes.jsonl"), "a") as f:
                f.write(json.dumps(meta, ensure_ascii=False) + "\n")
            print(f"   {rid} take {n}: {meta['file']} {meta['duration_s']} s {meta['sample_rate']} Hz "
                  f"sha256 {meta['sha256'][:12]}")
    print(f"FETCH done: {failed} not fetched" if failed else "FETCH done: all fetched or already present")
    sys.exit(1 if failed else 0)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        return fetch_main(sys.argv[2:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["plan", "estimate", "submit"])
    p.add_argument("ids", nargs="+")
    p.add_argument("--cands", type=int)
    p.add_argument("--seeds")
    p.add_argument("--allow-held", action="store_true")
    p.add_argument("--show-ref", action="store_true")
    p.add_argument("--live", action="store_true")
    p.add_argument("--confirm-cost", type=float)
    a = p.parse_args()

    reqs = load_requests()
    built, total = [], 0.0
    for rid in a.ids:
        if rid not in reqs:
            raise SystemExit(f"unknown request id {rid}")
        r = reqs[rid]
        if r.get("kind") == "held" and not a.allow_held:
            raise SystemExit(f"{rid} is HELD ({r.get('why', '')}); pass --allow-held only after Hadi answers")
        text, calls, units, cost = build(r, a)
        total += cost
        built.append((r, text, calls, units, cost))
    total = round(total, 6)

    for r, text, calls, units, cost in built:
        print(f"== {r['id']}  beats {' '.join(r['beat_ids'])}  kind={r['kind']}")
        print(f"   characters {len(text)}  est speech {r['est_s']} s  billed units/call {units}  "
              f"calls {len(calls)}  cost ${cost:.3f}")
        show(calls, a.show_ref)
    print(f"TOTAL: {sum(len(b[2]) for b in built)} calls, ${total:.3f} at ${RATE_PER_UNIT}/1,000 chars")

    if a.cmd == "plan":
        print("DRY RUN: nothing sent.")
        return

    if a.cmd == "estimate":
        items = [{"endpoint_id": ENDPOINT, "input": c} for b in built for c in b[2]]
        if len(items) > 20:
            raise SystemExit("estimate API takes at most 20 items per call; pass fewer ids")
        out = post(ESTIMATE, {"items": items})
        print(json.dumps({k: out.get(k) for k in ("status", "pricing", "cost_subtotal", "cost_total")}, indent=1))
        for it in out.get("items", []):
            print(f"   item {it.get('index')}: status={it.get('status')} cost_total={it.get('cost_total')} "
                  f"error={(it.get('error') or {}).get('type')}")
        ct = out.get("cost_total")
        if ct is None or abs(float(ct) - total) > 1e-6:
            print(f"STOP: fal estimate {ct} != computed ${total:.3f}. Re-plan before any spend.")
            sys.exit(2)
        print("ESTIMATE MATCHES computed cost.")
        return

    # submit
    if not a.live:
        print("DRY RUN: submit needs --live and --confirm-cost; nothing sent.")
        return
    if a.confirm_cost is None or abs(a.confirm_cost - total) > 1e-6:
        raise SystemExit(f"--confirm-cost {a.confirm_cost} does not match computed ${total:.3f}; nothing sent")
    os.makedirs(LOGDIR, exist_ok=True)
    log = os.path.join(LOGDIR, time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
    with open(log, "a") as f:
        for r, text, calls, units, cost in built:
            for c in calls:
                res = post(QUEUE, c)
                rec = {"request": r["id"], "beats": r["beat_ids"], "seed": c["seed"], "text": text,
                       "recipe": RECIPE, "submitted": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                       "request_id": res.get("request_id"), "status_url": res.get("status_url"),
                       "response_url": res.get("response_url")}
                f.write(json.dumps(rec) + "\n")
                print(f"   submitted {r['id']} seed {c['seed']}")
    print(f"LIVE: submissions recorded in {log} (private; keep out of shared docs)")


if __name__ == "__main__":
    main()
