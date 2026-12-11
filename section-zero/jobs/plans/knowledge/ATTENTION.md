# ATTENTION — explaining attention + end screens / cards

HQ-asked topic (hq-20261211-1736-arcend, Hadi 2026-12-11 17:29 ARC-END): standards for explaining attention to a nontechnical audience and for YouTube end-screen/card timing. OBS: `plans/knowledge/obs/OBS_attention_2026-12-11.md`, census `plans/knowledge/obs/attention_census.py`.

## Rules (number + band + how to measure from JSON)

| # | Rule | Band (min / target / max) | Measure |
|---|---|---|---|
| std.attention.one_idea | One idea per beat | 1–2 narration sentences / beat; flag ≥4 for a split review | Count sentences in `written.narration` per beat (attention_census.py). Film: median 2, max 5 (B032). |
| std.attention.multi_idea | Multi-idea breach | ≥3 sentences AND ≥2 new labels in one beat = BREACH | Sentences + new `written.on_screen_text` items per beat. Film: 1 breach — B009 (3 sentences, 6 new labels; B001–B010 DONE, informational). |
| std.attention.new_labels | New labels per beat | ≤2 new labels / beat (target 1) | New `on_screen_text` items vs previous beats. Film: B031 8 new labels in 2.77 s = BREACH (already P143). |
| std.attention.one_head | One head, one layer, one row | 1 attention head + 1 layer per view; ≤8 tokens per view; read one query row at a time | Count heads/layers/tokens in the beat's visual layers. Full n×n matrix or all heads at once = BREACH (CLUTTER ≤8 chunks agrees). |
| std.attention.weights_sum | Weights sum to 1 | Every query row's weights sum to 1.00 (softmax) — show as brightness, one row at a time | Check the beat's attention values add to 1 per row; a row that doesn't = wrong numbers. |
| std.attention.learned | Attention is learned | Narration names "learned" (weights are learned, not fixed) in the attention beat | Checklist in PLAN: the word "learned" (or "learnt") appears in the beat's narration. |
| std.attention.one_pass | One visible change per pass | 1 pass = 1 beat; ≥0.5 s at rest between passes; never all passes in one frame | Count passes shown per beat; gap between pass beats (MOTION/DENSITY ≥0.5 s agrees). |
| std.attention.endscreen_window | End-screen window | Last 5–20 s only (YouTube hard rule); target 15 s | End-screen start ≥ (duration − 20 s) and duration 5–20 s. Film: no end-screen zone exists yet. |
| std.attention.endscreen_elements | End-screen elements | 2 elements (1 specific next video + subscribe); hard cap 4, ≥1 video/playlist | Count end-screen elements in the outro beat. 4 = clutter, 1 video missing = BREACH. |
| std.attention.endscreen_plate | Clean plate + voice | Clean background plate under the elements; voice keeps delivering value through the first 10 s of the 15 s; no silent outro | Outro beat: no competing labels/visuals under the plate; narration spans ≥10 s of the end-screen window. |
| std.attention.cards_max | Cards per video | ≤5 hard (YouTube); target ≤2 | Count card firings in the whole video. |
| std.attention.card_timing | Card timing | Fire within 5 s of the spoken mention; teaser ~5 s then icon | Card start − mention time in narration; teaser length. |
| std.attention.card_never | Never card here | No card in the hook, mid-payoff, or final 20 s (teaser suppressed there) | Card start vs hook/payoff beats and vs (duration − 20 s). |
| std.attention.callback_card | Callback card | Fires at the Attention beat, when narration names the 2017 paper — not at the B007 setup | Card start within 5 s of the paper's naming in the Attention beat (ARC-17 per ARC file v2 draft). B007 (23.9 s) is the setup; it stays uncarded. |

## Sources
- Mayer (2020) Clinical Anatomy 33:2–11 — segmenting 10/10 comparisons; coherence 18/19, median d=0.86; signaling d=0.38 (meta, 29 exp.) / 0.70 (Mayer median); redundancy d=1.00, 18/19. Mayer, Fiorella & Stull (2020) — dynamic drawing, gaze guidance, generative activity. Guo, Kim & Rubin (2014) — edX median engagement ≤6 min.
- Vaswani et al. (2017) "Attention Is All You Need" — softmax(QKᵀ/√d)V, rows sum to 1. Heat-map practice: one head + one layer at a time (KodeKloud; code4tomorrow bank/river worked example; mathtomachine visualizer).
- YouTube Help (via 2026 guides): end screen last 5–20 s, video ≥25 s, ≤4 elements, ≥1 video/playlist, no made-for-kids; cards ≤5, teaser ~5 s. Practice: 2 elements, 15 s sweet spot, cards within 5 s of mention, 1–2 cards per video.

## Film status (measured 2026-12-11 17:41)
- One idea: median 2 sentences/beat; ≥4-sentence beats B029/B032/B035 (B032 worst, 5). B009 multi-idea breach (approved B001–B010, informational). B031 8 new labels (P143).
- Attention content: zero beats in live B001–B039 — all rules are targets for ARC-16..19, not breaches of the live film.
- End screen / cards: nothing exists in the live JSON. The outro plate, the 2-element end screen and the callback card are PLAN targets for the ending beats, carried by STD-T rows.

## Load this doc
STD jobs write std.attention.* bullets into every beat file (live beats: measure sentences/labels; future beats: targets). PLAN/EXECUTE check the ending beats against the end-screen and callback-card rows before the outro is built.
