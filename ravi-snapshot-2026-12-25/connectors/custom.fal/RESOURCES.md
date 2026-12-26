# fal resources for Section Zero narration (compiled 2026-12-23; re-verify live before relying)
Auth everywhere: header `Authorization: Key <key>` (stored in custom.fal; never in files/logs).

## Hosts
- fal.run — synchronous inference `POST https://fal.run/<endpoint_id>`
- queue.fal.run — queue: `POST /<endpoint_id>` → request_id; `GET /<endpoint_id>/requests/<id>/status`; `GET /<endpoint_id>/requests/<id>` (result); `PUT …/requests/<id>/cancel`. Do not resubmit to check progress (each submit is billable).
- api.fal.ai/v1 — Platform API (read; free):
  - `GET /models?category=text-to-speech` catalogue (cursor paging)
  - `GET /models/pricing?endpoint_id=a,b` (up to 50) · `POST /models/pricing/estimate`
  - `GET /models/usage?expand=time_series` · `GET /models/billing-events`
  - `GET /account/billing?expand=credits` (balance) — good free credential check
  - `GET /models/requests/by-endpoint?endpoint_id=…` request history (timestamps, status, payloads; no cost) — use to find earlier ChatGPT-era takes
  - `DELETE /models/requests/{id}/payloads` (do not use without Hadi)
- File storage/CDN: v3.fal.media / fal.media outputs; upload route via SDK (rest.alpha.fal.ai historically) — confirm on first upload.
- Docs index: https://fal.ai/docs (platform API pages under /docs/platform-apis/v1/…)

## Chatterbox (house voice, Resemble AI)
- Endpoint `fal-ai/chatterbox/text-to-speech`; price $0.025 per 1,000 characters (fal's own TTS guide, 2026; re-check with /models/pricing).
- Input: `text` (≤5000 chars; supports emotive tags — never use them, narration is word-for-word), `audio_url` (5–15 s clean dry reference), `exaggeration` 0–1 (default 0.25), `cfg` 0.1–1 (default 0.5), `temperature` 0.05–2 (default 0.7), `seed`.
- House recipe (GENERATION-PLAN.md): exaggeration 0.62, cfg 0.30, temperature 0.70, fixed seed per candidate. Output 24 kHz WAV → resample to 48 kHz for the film.
- Variants: `fal-ai/chatterbox/text-to-speech/turbo`; `…/multilingual` (23 langs, `custom_audio_language`, `cfg_scale`; 300-char limit, ~$0.0325/1k per a third-party listing) — candidate for Unit 9 foreign words only with Hadi's ear-check.
- Run `submit_job`-style through queue.fal.run; store request_id, seed, settings, hash in manifest (private).

## Other TTS on fal (alternatives, not approved)
Gemini 3.1 Flash TTS, Inworld TTS-1.5, Qwen3 TTS (`fal-ai/qwen-3-tts/clone-voice/1.7b` makes a speaker embedding). House voice stays Chatterbox unless Hadi decides otherwise.

## fal MCP server
Remote OAuth relay; not installed (see ~/workspace/tools/fal-mcp/REPORT.md). REST above covers all its tools plus history/usage.
Sources: fal.ai/learn/tools/best-text-to-speech-apis; fal.ai/learn/tools/ai-voice-generators; dlthub.com/context/source/fal-ai; github okou-ai/okou issue 10378; install.sh read locally.
