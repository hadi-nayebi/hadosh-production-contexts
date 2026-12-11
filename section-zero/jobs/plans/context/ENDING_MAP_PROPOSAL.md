---
id: ENDING-MAP-PROPOSAL
job: CTX-ARC-END-1729
status: PROPOSED for Hadi — nothing here is approved; never written to scene JSON from here
src: hadi-chat 2026-12-11 17:29 ARC-END; HADI_ARC_20261211-1635.md v1.2; SECTION_ONE_SOURCES.md
pace: final_script.json (P062, 124 beats, 850.6 s = 14:10.6) — mean beat 6.86 s, new beats 6.06 s at ~4.45 syl/s (estimate; approved voice band 4.8–5.4 syl/s means real takes may run ~10% shorter)
updated: "2026-12-11 17:48"
---

# Section Zero ending map: ARC-12 to ARC-19 (PROPOSED)

Hadi at 17:29: land language space, then attention with a callback to the 2017 paper, then prediction, then "birth of transformers," then a teaser for the next episode. Below, each step lists its beats and estimated seconds, and says which existing beats stay, move, change or are new.

Beat IDs stay stable. New lines get suffix beats. Each new line is its own beat with its own story, visual, animation and metadata. The draft wording below is for a Ravi-voice test only. The fal clone is used only after Hadi approves the wording.

| ARC | Step | Beats | Est. s | Existing → proposal |
|---|---|---|---|---|
| 12 | **Language space**: translation is the text calculator's first job; dictionaries go in circles; the container counter-example. Close on "we solved language a bit." | B080–B086d, B087–B094 (23) + **B086f new** | 142.5 + 6 | Keep. Add B086f after B094 as a closing line (draft: "With enough translations and definitions, the directions settle. That's how a model comes to understand language, a little."). Note: Hadi's ARC-12 order puts circular definitions inside language space; B087–B094 already do that. |
| 13 | **Back to the sphere, clusters, token space** | B094a–B094d (4) + **B086e moved** | 22.3 + 6.1 | MOVE B086e ("…let's call this token space") from before B087 to just before B094a, so the name lands when the sphere bursts (Hadi 17:29: "when we explode it then we call it a token space"). Secondary quadrillion-token nod optional here. |
| 14 | **Boatness computed: reverse highway to -ness** | B094e–B094j (6) | 39.0 | Keep. |
| 15 | **Directions keep producing**: sentence → story → book; a prompt is a direction | B095–B102 (6) | 50.7 | Keep. |
| 16a | **Same word, different direction: the bank** | B105–B107 (3) | 20.0 | Keep the question. B107 "here by the river" needs an inside-the-computer version (river as a word/arrow in the context) if Hadi chooses stay-inside. OPEN #4. |
| 16b | **Callback: 2017 paper + link card to the previous video** | **B107a, B107b new** (2) | 12 | NEW. Pays off B007 ("…the language model that researchers at Google built", with the Transformer lettering on the CRT). Draft: "Remember where we started: in 2017, researchers at Google published a paper called Attention Is All You Need." / "We followed that paper in our last video. The link is right here." Visual: the paper plus attention arcs from 3.2 Quadrillion Tokens (Unit 3 library scene), restyled into our void. On-screen card to https://youtu.be/rINiJm8GbmI (link not yet verified). |
| 16c | **How attention works** (Hadi's mechanics) | B108 (changed) + **B108a–B108d new** (5) | 8.4 + 24 | B108 keeps "attention space: how much of every earlier word each new word should carry." New, one idea per beat: (a) every word starts with its own direction; (b) before the next word is predicted, each word's direction is adjusted by the words before it; (c) one pass of looking back can still point the wrong way; (d) look back again, layer after layer, and the directions settle. Attention is learned parameters for how much and how deep to look back. Visual: the 13-arrow sentence object with arrows nudging pass by pass (depth = stacked passes). |
| 17 | **Prediction** | B109 (changed) + **B109a, B109b new** (3) | 8.4 + 12 | B109 drops "let's step back out of the computer" (conflicts with stay-inside) and keeps "a little better, again and again, at predicting the next word." New: (a) the adjusted directions combine into one that points near the next word; (b) that is a probability: close to some words, far from others, given everything before. The better attention gets, the better the prediction fits its training text. |
| 18 | **Birth of the transformer** | **B109c, B109d new** (2) | 12 | NEW. Draft: "That was the birth of the transformer." / "From here on, we'll just call them language models: text calculators that continue whatever context they're given." (Hadi, 2026-12-10 15:15: name transformers once, then call them language models.) |
| 19 | **Next-episode teaser (Section One)** | **B109e, B109f new** (2) | 12 | NEW, from the outline plan's Section 1 promise. Draft: "But a model that only continues text isn't an assistant yet." / "Next: how autocomplete, trained on the internet, learned to take turns with us, from 2017 to ChatGPT." End card: previous video and next episode. |

## Size
- New beats: 13 (B086f, B107a–b, B108a–d, B109a–f) ≈ **78 s** at the 6.0 s new-beat mean. Changed: B108, B109. Moved: B086e.
- The ending from B105 grows from about 37 s to about 109 s.
- Script total ≈ 850.6 → **≈ 928 s (15:28)**. This conflicts with the locked ≈ 13:18 target, and the current script is already 14:10. OPEN #7.
- Sub-units, proposed: U08a Language space (ARC-12), U08b Token space (ARC-13–14), U08c Directions grow (ARC-15), **U09 Attention** (16a–c, 10 beats ≈ 64 s), **U10 Prediction + close** (17–19, 7 beats ≈ 45 s). Check unit IDs against live root JSON U01–U10 before naming.

## OPEN for Hadi (one at a time; never resolved by a worker)
1. Stay inside versus the locked river/bank ending. This decides B107 and B109 wording (ARC open #4).
2. Order: language space (with circular definitions) → token-space burst → reverse highway, which needs B086e moved. Confirm.
3. Callback placement: at the start of 16b (after the bank question), or in place of B105 as the way into Attention?
4. A second callback ("token space" / quadrillions of tokens at ARC-13), or just one?
5. Overlap with Section 1: the outline plan puts attention and next-token prediction in Section 1. With Hadi's 17:29 ending they land here, so Section 1 starts from "a model that continues text."
6. Teaser wording and end card: link the previous video only, or also a "next episode" placeholder?
7. Runtime: ≈ 15:28 versus the 13:18 lock. Where to trim, if anywhere (memory: around the 15-minute mark, A/B versions are allowed).

## Context jobs created (OBSERVE, pending)
See HQ message and rows in plans/jobs/ctx: Section One deep read, 2017 callback placement and visual, attention-depth visual, teaser and end card, and an ending-lines Ravi-voice draft check.
