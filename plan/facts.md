# Fact check: every claim in the narration and on screen

| Claim | Source | Status |
|---|---|---|
| Google processes 3.2 quadrillion tokens per month | Sundar Pichai, keynote, Google I/O, May 2026 ("...jumped seven times to 3.2 quadrillion tokens per month") | correct |
| "by Google's own count" | the same: Google's CEO reporting Google's own figure | correct |
| grew more than 300× in two years | the same keynote: 9.7 trillion tokens/month two years earlier (I/O May 2024); 3.2e15 / 9.7e12 ≈ 330 | correct |
| usable public human text ≈ 300 trillion tokens (estimate); on screen "usable public text written by people" | Epoch AI, "Will we run out of data?" (Villalobos et al.): effective stock ≈ 300T tokens, 90% CI 100T–1Q | correct, shown as an estimate |
| about a tenth / more than ten times | 3.2e15 / 3.0e14 ≈ 10.7 | correct |
| "Much of it is the same text, passing through again and again." | Google's Gemini API documentation, Context caching: "In a typical AI workflow, you might pass the same input tokens over and over to a model" (and implicit caching is on by default for Gemini 2.5 and newer, because repeats are common). Chat models are sent the whole conversation again on every turn. Google does not publish what share of the 3.2 quadrillion is repeated, so the narration says "much", never a number | supported, no figure claimed |
| a token is a short word or part of a longer one; 'hamburger' → 'ham' + 'bur' + 'ger' | OpenAI help centre, "What are tokens and how to count them": "the word 'hamburger' gets broken up into the tokens 'ham', 'bur' and 'ger', while a short and common word like 'pear' is a single token"; repeated in Microsoft Learn, Azure Cosmos DB, "Tokens" ("the word hamburger would be divided into tokens such as ham, bur, and ger"). Where a word is cut differs between tokenizers, so the film names whose example it is | correct; labelled "split as in OpenAI's own example" (round 7: replaced 'longer' → 'long' + 'er', which could not be checked) |
| "The Moon is about 384,400 km from Earth, on average." (search answer on screen) | NASA: mean Earth–Moon distance 384,400 km | correct |
| "Lease: 12 months / Rent due on the 1st / 60 days' notice" (summary on screen) | an invented example document; no claim | illustrative |
| "Where is the train station?" → "¿Dónde está la estación de tren?" (language job on screen) | standard Spanish | correct |
| 2017 paper "Attention Is All You Need" by a team at Google | Vaswani et al., NeurIPS 2017, arXiv 1706.03762 (Google Brain, Google Research, University of Toronto) | correct |
| attention arc thickness ("Once upon a time", "I tied my boat/horse at the") | invented weights chosen for each sentence's meaning, not measured from a model | the glass says "illustration · a thicker line means that word counts more" |
| "Die Katze saß auf der Matte." / "Le chat était assis sur le tapis." | German and French for "The cat sat on the mat." (the sentence written on the glass when translation is first named, and translated when the paper's results are named) | correct |
| German: 28.4 BLEU, shown as "translation score 28.4 · a new record" | arXiv 1706.03762 abstract: 28.4 BLEU on WMT 2014 English-to-German, improving on the best existing results by over 2 BLEU | correct |
| French: 41.8 BLEU, shown as "translation score 41.8 · a new single-model record" | arXiv 1706.03762 abstract: "a new single-model state-of-the-art BLEU score of 41.8" on WMT 2014 English-to-French | correct |
| the Transformer drawn as two towers of six layers, labelled "two stacks of six layers, as in the 2017 paper" | arXiv 1706.03762, section 3.1: "The encoder is composed of a stack of N = 6 identical layers" and "The decoder is also composed of a stack of N = 6 identical layers" | correct |
| "The T in ChatGPT stands for Transformer" | GPT = Generative Pre-trained Transformer (OpenAI) | correct |
| "a model of a language" | grammar slip in the published take | fixed: "a model of language" |

Visual scale: 1 token = one 1 cm³ tile. Month cube side = (3.2e15 cm³)^(1/3) = 147,360 cm = 1,473.6 m;
May 2024 cube (9.7e12) = 213.4 m; public text (3.0e14) = 669.4 m. Month cube ÷ public-text cube = 10.7,
shown as two cubes with the same 3 m mote spacing (6,000 and 562 motes); then the cream cube's motes leave it and wrap the month cube as a
band of the same volume (full width and depth, height = side/10.7), which steps up the cube 10 times and a last 0.7 ("more than ten
times", "the same text passing through again and again"). The month's motes keep their colour; volume stays true to the count.

Series path stage names (u4, review r4 blocker 8): "predicting the next word" (2017 Transformer, GPT-1 2018) → "writing"
(GPT-2 2019, GPT-3 2020 generate long text) → "conversation" (ChatGPT, Nov 2022) → "using tools" (function calling and
plugins, 2023) → "agentic systems doing jobs" (today). A general public sequence of what the models were used for, shown
as an illustration of "one ability grew into another"; no dates or model names are put on screen for the middle stages.
On-screen comparison wording (review r4 blocker 1): the Epoch AI figure is the *usable* stock of public human text
(estimate), so the label reads "usable public text (estimate)" and the caption "more than 10 × that estimate".

Round 6 (Dec 15): rows checked against the film after the round 5 review (B6); rows that described earlier versions were corrected.
