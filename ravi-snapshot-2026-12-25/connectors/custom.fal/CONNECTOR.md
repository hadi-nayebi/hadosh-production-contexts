# Fal

- `custom.fal` connects Muse to fal's REST APIs. It authenticates with the registered `api_key` credential, placed whole in the `Authorization` header, and calls only `queue.fal.run`, `fal.run`, `api.fal.ai`, `rest.alpha.fal.ai`, `v3.fal.media`, `fal.media`.

- The helper `~/workspace/custom-connectors/custom.fal/bin/fal_api.py` is read-only. It does GET calls on the Platform API at `https://api.fal.ai/v1` for balance, pricing, request history and usage. It cannot submit model requests; `fal_submit.py` (below) does, dry-run by default.

- Section Zero rule. Generate nothing on fal until Hadi has locked Units 1 to 6 and said go. Then reuse first, using request history, and generate only final locked text. See `~/workspace/custom-skills/section_zero_standards/SKILL.md`.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "fal",
  "auth_scheme": "api_key",
  "placement": "custom_header:Authorization",
  "api_hosts": ["queue.fal.run", "fal.run", "api.fal.ai", "rest.alpha.fal.ai", "v3.fal.media", "fal.media"]
}
```

- The stored value must be the full header value, the word `Key`, one space, then the key as `key_id:key_secret`. The helper adds no prefix.

- Prove access with a harmless read. Pricing needs no key permissions, so a 401 here means the stored header value itself is wrong:

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py pricing fal-ai/chatterbox/text-to-speech
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Read the credit balance

- Tested Dec 23, 2026, about 16:47 EST: returned the balance. It reads `GET /v1/account/billing?expand=credits` and needs the billing read permission. Hadi's key is a Custom preset: the default API permissions plus every read permission.

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py balance
```

## Read model pricing

- Tested Dec 23, 2026: $0.025 per 1,000 characters for Chatterbox TTS. Reads `GET /v1/models/pricing`. Any authenticated key can call it. It returns `prices[]` with `endpoint_id`, `unit_price`, `unit` and `currency`.

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py pricing fal-ai/chatterbox/text-to-speech
```

## List past requests for an endpoint

- Tested Dec 23, 2026: 698 requests returned since Dec 1, in about 40 s across all pages. `json_input` and `json_output` come back as JSON objects, not strings. Reads `GET /v1/models/requests/by-endpoint`. It needs `models:requests:read`. Without `--start` it covers only the last 24 hours. Pages of 100 are followed through `next_cursor`. `--payloads` adds the input and output payloads, which hold the output audio URLs.

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py requests fal-ai/chatterbox/text-to-speech --start 2026-12-13 --payloads --out /tmp/fal-requests.json
```

- Request IDs and output URLs are private. Keep them in `hidden_files` or local working folders, never in shared docs.

## Read usage

- Tested Dec 23, 2026: daily buckets with quantity in 1,000s of characters and cost. Reads `GET /v1/models/usage` for one or more endpoints and a date range.

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py usage fal-ai/chatterbox/text-to-speech --start 2026-12-01
```

## Submit Chatterbox narration (fal_submit.py)

- Built Dec 23, 2026 for Section Zero. `bin/fal_submit.py` reads request texts from `narration-find/batch/batch-plan.json` (locked beats joined by one space), applies the house recipe (exaggeration 0.62, cfg 0.30, temperature 0.70, approved reference clip) and fixed seeds derived from the request id. It reads the credential exactly as `fal_api.py` does and never prints it. The reference URL is redacted in output unless `--show-ref`.

- **Dry run is the default.** `plan` prints the exact request JSON, characters, billed 1,000-char units and cost:

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_submit.py plan U07-R01 U07-R02 U07-R04
```

- **Free estimate check.** `estimate` calls `POST https://api.fal.ai/v1/models/pricing/estimate` (fal docs: "estimating is never billed"; up to 20 items). It exits 2 with STOP if fal's total differs from the computed cost. Tested Dec 23, 2026 ~22:40 EST on U07-R01: 3 items complete, $0.025 each, $0.075 total, matches; balance unchanged at $10.93 and no Chatterbox usage that day.

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_submit.py estimate U07-R01
```

- **Real submission (billed)** needs `submit ... --live --confirm-cost <USD>` with the amount equal to the computed cost, e.g. `--confirm-cost 0.225` for R01+R02+R04. Requests marked `held` (U07-R03, waiting on Hadi's B078 answer) also need `--allow-held`. Each submission's request id, seed, exact text and status/response URLs are logged privately in `~/workspace/goals/section-zero-blender-film/hidden_files/narration/fal-submits/`. Rule 0 still applies: never run `--live` before Hadi has locked Units 1–6 and said go. It only queues; `fetch` (below) collects the results.

- **Fetch finished takes (free reads):** `python3 ~/workspace/custom-connectors/custom.fal/bin/fal_submit.py fetch latest` (or a log path from `fal-submits/`). For each logged call it polls the status URL with GET only (default every 5 s, hard cap `--max-wait` 300 s per take, never above 1800 s; it stops at COMPLETED, error or the cap, no endless loop), reads the response URL, and downloads the audio from the fal CDN (no credential sent there) to `narration-find/batch/takes/<request>/take-<n>.<ext>`, n = order of that request's calls in the log. It appends sha256, duration, sample rate, channels, seed, request id and text to `takes.jsonl`, writes `request.json` (locked beats in play order, the input `split.py` needs), and refuses to overwrite an existing take. Refuses non-https, unknown hosts and any URL that is not a queue `/requests/` URL, so it can never hit a submit endpoint. Exit 1 if any take was not fetched (re-run later; fetched takes are skipped). Offline selftest: `test/test_fetch.sh` (mock fixtures, PASS Dec 23, 2026).
- Guards tested: held request refused without `--allow-held`; `submit` without `--live` sends nothing; a wrong `--confirm-cost` sends nothing; joined text must equal the plan's character count and stay under 480 characters.

## Recover from errors

- A 401 with `Invalid API key or malformed Authorization header` means fal rejected the header value. Check that the stored value starts with `Key ` and holds the whole `key_id:key_secret`. Do not repeat the call unchanged. Ask the user to reconnect through a fresh secure link.

- A 403 means the key lacks the permission for that endpoint. Name the missing permission to the user.

- A 429 is a hard stop for fal in the current task.

## Limits

- `fal_api.py` only reads. `fal_submit.py` can submit, but only with `--live --confirm-cost`, and only after the user's go.

- Output files on fal's CDN are kept at least 7 days by default, per fal's docs. In practice, outputs from Dec 6 were still downloadable on Dec 23. Output URLs (`v3b.fal.media`) download with a plain GET and need no key.

## Related skills

- [Section Zero standards](~/workspace/custom-skills/section_zero_standards/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
