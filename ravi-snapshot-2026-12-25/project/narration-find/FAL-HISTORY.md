# Fal history check — Dec 23, 2026, 16:40 EST

## Verdict

- **Credential works: NO.** fal rejected the stored Authorization header.
- **History findings: NOT CHECKED.** Blocked by the credential. Nothing downloaded or transcribed.
- **Price: $0.025 per 1,000 characters** for `fal-ai/chatterbox/text-to-speech`. This comes from fal's own public pages, not from the account API, which also returned 401. Same figure as GENERATION-PLAN.md, so the plan's ~$0.93 / under-$2 budget still stands.
- Spent nothing. Generated nothing. Submitted no model requests.

## What was called (2 GET calls, both free)

1. `GET https://api.fal.ai/v1/account/billing?expand=credits` → **401** `authorization_error`: "Invalid API key or malformed Authorization header".
2. `GET https://api.fal.ai/v1/models/pricing?endpoint_id=fal-ai/chatterbox/text-to-speech` → **401**, same message. fal documents this endpoint as needing **no key permissions** ("Any authenticated caller can use this API"), so this rules out scope. The Custom preset Hadi chose is not the problem. **The stored header value itself is being rejected.**

Second call made on purpose to separate "wrong scope" from "bad header". It was a different endpoint, not a retry of the same call. No further calls made.

## Checked on our side

- Request carried the credential: yes. The connection `custom.fal` exists with placement `custom_header: Authorization`, and the surrogate was attached.
- HTTPS to a registered host (`api.fal.ai`): yes.
- The helper adds no prefix. Whatever Hadi stored is sent as the whole header value.

## Likely causes (cannot see the stored value to confirm)

- The `Key ` prefix is missing, or has extra characters around it (quotes, two spaces, a line break).
- The key is incomplete. fal keys are `key_id:key_secret`, and the secret is shown only once when the key is created. Pasting only the ID part, or a truncated copy, gives exactly this error.
- The key was deleted or rotated after it was copied.

## Fix

- Hadi reconnects through a fresh secure link (`credentials.request_api_access`, same details, `reconnect: true`). Paste exactly `Key ` followed by the full `id:secret` string from the key-creation dialog. If the secret wasn't saved, create a new key. Same Custom preset is fine.
- Then run the pricing call once (free). If it returns 200, run the history steps below.

## History steps ready to run once the credential works

```text
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py pricing fal-ai/chatterbox/text-to-speech
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py balance
python3 ~/workspace/custom-connectors/custom.fal/bin/fal_api.py requests fal-ai/chatterbox/text-to-speech fal-ai/chatterbox --start 2026-12-13 --payloads --out ~/workspace/projects/section-zero-blender/narration-find/fal-history/requests.json
```

- Endpoint IDs to check (found in our Drive/narration notes): `fal-ai/chatterbox/text-to-speech`, `fal-ai/chatterbox`.
- Then download outputs that still exist to `narration-find/fal-history/`, transcribe them with `narration-find/venv` faster-whisper, and diff against `narration-find/locked-beats.json` for Units 7–14.
- Caveats: fal keeps outputs on its CDN for at least 7 days by default. Requests made before mid-December may have no output file left. History also covers only this key's account.
- Request IDs and output URLs stay in `fal-history/` only, never in shared docs.

---

# Fal history check, run 2: Dec 23, 2026, about 16:50 EST (key works)

## Verdict

- **Credential works: YES.** Hadi's second key entry is accepted. Pricing, usage and request-history reads all returned 200.
- **No reusable takes of locked Unit 7–14 text exist on fal.** Generate all locked Unit 7–14 beats fresh, as GENERATION-PLAN.md already planned. Beat counts to generate are unchanged: **118 spoken beats, 134 requests**. The match covered all 125 entries in locked-beats.json.
- **Price on the account: $0.025 per 1,000 characters** for `fal-ai/chatterbox/text-to-speech`. The usage records show the same unit price on every day.
- Spent nothing. Generated nothing. Submitted no model requests. Free GET calls only: usage once, then request history (paged).

## What fal holds

- **698 requests** since Dec 1, all to `fal-ai/chatterbox/text-to-speech`, all status 200. `fal-ai/chatterbox` has none. No other voice endpoint appears in usage.
- By day: Dec 1–7 = 502; Dec 10–11 = 102; Dec 13 = 57; Dec 21 = 11; Dec 22 = 26.
- About 75,200 characters in total, roughly $1.88 at the listed price.
- **94 requests after the Dec 13 lock.** Every one is Unit 1–6 narration, used for retakes. Examples: "From the side, most of each arrow runs together." / "We'll call it boatness…" / "One was designed to be a home…" None of it is Unit 7–14 text.
- All 94 used the house recipe: exaggeration 0.62, cfg 0.30, temperature 0.70, with a seed on every request. They all used the same reference, approved-unit-one-voice.mp3. Outputs are still downloadable; a 5-file sample all returned 200.
- Other references seen: approved-hadi-narration.mp3 (29 requests) and approved-reference.mp3 (2), all before the lock. The plan's single reference stays approved-unit-one-voice.mp3, used in 667 of the 698 requests.
- The most common older recipe was 0.62 / 0.35 / 0.68 (208 requests, early December).

## Match against locked Unit 7–14 text

Method: fal returns each request's exact input text, so text was matched directly. Each locked beat was compared with every request three ways: whole beat exact, whole beat at least 90% similar, and any single sentence of 3 or more words exact. Downloaded outputs were then transcribed with faster-whisper to confirm.

| Result | Beats |
|---|---|
| Whole beat exact | 0 |
| Whole beat near (≥ 90%) | 0 |
| One sentence exact, inside an older take with different surrounding wording | 6: B066, B081, B095.1, B096, B096.1, B097 |
| Nothing | 119 |

- All six sentence hits come from **Dec 6–7 takes, before the lock**. Each matched sentence sits inside a take whose other sentences use old wording. For example, B096's take says "Now give the vessel a different job…", but the locked line is "Now change one word." Splicing them would mix two deliveries inside one beat. Package item 41 (all fresh) already settled this.
- These are the same five beats FOUND.md listed, plus B097. FOUND.md counted B097 among the near ones, and fal's exact input text shows its second sentence matching word-for-word.
- The 9 still-available outputs were downloaded as reference only, to `fal-history/audio/`. ASR transcripts are in `fal-history/asr.txt`.

## Files

- `fal-history/requests-raw.json`: full history with payloads. **Private**: it holds request IDs and output URLs.
- `fal-history/private-index.json`: matched requests with ID, seed, settings, URL, availability and local file. **Private.**
- `fal-history/matches.json`: per-beat match result, with no IDs or URLs.
- `fal-history/match2.py`: the matcher, re-runnable.

## Note for the Unit 1–6 rollout

- The 94 post-lock Unit 1–6 retakes still download, with their seeds recorded. If a rollout pause change ever needs an exact Unit 1–6 take re-fetched, take it from history rather than regenerating.

## CORRECTION (Ravi, Dec 23, 2026 17:35 EST) — billing per request
Usage records (GET /v1/models/usage, saved in narration-find/fal-billing/) show Chatterbox bills a MINIMUM of 1,000 characters per request: Dec 1–22 = 698 billed units for exactly 698 requests = $17.45, not ~$1.88 from character counts. Account total since Sep 1: $29.07 across 12 endpoints (Chatterbox $18.25, ElevenLabs v4 TTS $3.69, ElevenLabs forced alignment $3.30, ElevenLabs music $3.00, rest < $1); $29.07 + current $10.93 = $40.00. Nothing billed Dec 23. Generation plan cost must be redone: 462 one-take requests ≈ $11.55 at the 1k minimum, more than the balance.
