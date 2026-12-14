# Fact check: every claim in the narration and on screen

| Claim | Source | Status |
|---|---|---|
| Google processes 3.2 quadrillion tokens per month | Sundar Pichai, keynote, Google I/O, May 2026 ("...jumped seven times to 3.2 quadrillion tokens per month") | correct |
| "by Google's own count" | the same: Google's CEO reporting Google's own figure | correct |
| grew more than 300× in two years | the same keynote: 9.7 trillion tokens/month two years earlier (I/O May 2024); 3.2e15 / 9.7e12 ≈ 330 | correct |
| usable public human text ≈ 300 trillion tokens (estimate) | Epoch AI, "Will we run out of data?" (Villalobos et al.): effective stock ≈ 300T tokens, 90% CI 100T–1Q | correct, shown as an estimate |
| about a tenth / more than ten times | 3.2e15 / 3.0e14 ≈ 10.7 | correct |
| a token is a short word or part of a longer one | standard sub-word tokenization; the split shown is illustrative | correct, marked illustrative |
| "The Moon is about 384,400 km from Earth, on average." (search answer on screen) | NASA: mean Earth–Moon distance 384,400 km | correct |
| "Lease: 12 months / Rent due on the 1st / 60 days' notice" (summary on screen) | an invented example document; no claim | illustrative |
| "¿Dónde está la estación?" = "Where is the station?" | standard Spanish | correct |
| 2017 paper "Attention Is All You Need" by a team at Google | Vaswani et al., NeurIPS 2017, arXiv 1706.03762 (Google Brain, Google Research, University of Toronto) | correct |
| next-word candidates for "Once upon a …" (time 0.88, dream 0.05, hill 0.03) | values invented to show the idea | marked "illustrative" on screen |
| attention line thickness | invented weights to show the idea | marked "illustrative" on screen |
| "Ich band mein Boot am Steg fest." / "J'ai attaché mon bateau au quai." | correct German and French for "I tied my boat at the dock." | correct |
| German: 28.4 BLEU, "a new record" | arXiv 1706.03762 abstract: 28.4 BLEU on WMT 2014 English-to-German, improving on the best existing results by over 2 BLEU | correct |
| French: 41.8 BLEU, "best single model" | arXiv 1706.03762 abstract: "a new single-model state-of-the-art BLEU score of 41.8" on WMT 2014 English-to-French | correct |
| "The T in ChatGPT stands for Transformer" | GPT = Generative Pre-trained Transformer (OpenAI) | correct |
| "a model of a language" | grammar slip in the published take | fixed: "a model of language" |

Visual scale: 1 token = one 1 cm³ tile. Month cube side = (3.2e15 cm³)^(1/3) = 147,360 cm = 1,473.6 m;
May 2024 cube (9.7e12) = 213.4 m; public text (3.0e14) = 669.4 m. Month cube ÷ public-text cube = 10.7,
shown as ten copies of the public-text cube, flattened into ten slabs inside the month cube ("more than ten times").

Series path stage names (u4, review r4 blocker 8): "predicting the next word" (2017 Transformer, GPT-1 2018) → "writing"
(GPT-2 2019, GPT-3 2020 generate long text) → "conversation" (ChatGPT, Nov 2022) → "using tools" (function calling and
plugins, 2023) → "agentic systems doing jobs" (today). A general public sequence of what the models were used for, shown
as an illustration of "one ability grew into another"; no dates or model names are put on screen for the middle stages.
On-screen comparison wording (review r4 blocker 1): the Epoch AI figure is the *usable* stock of public human text
(estimate), so the label reads "usable public text (estimate)" and the caption "more than 10 × that estimate".
