# Contrast on quadrillion-claude-scale.mp4: 149 elements, 7 failures

| t | id | text | tier | ratio | need | result |
|---|---|---|---|---|---|---|
| 2.75 | l01-count | 10 | number | 13.7 | 3.0 | pass |
| 3.00 | l01-count | 255.5 thousand | number | 13.8 | 3.0 | pass |
| 3.25 | l01-count | 8.5 trillion | number | 13.7 | 3.0 | pass |
| 3.50 | l01-count | 1.5 quadrillion | number | 13.8 | 3.0 | pass |
| 3.75 | l01-count | 3.1 quadrillion | number | 13.8 | 3.0 | pass |
| 5.25 | l01-count | 3.2 quadrillion | number | 13.8 | 3.0 | pass |
| 5.50 | l01-cap | tokens | must | 16.2 | 4.5 | pass |
| 6.00 | l01-cap | processed | must | 16.2 | 4.5 | pass |
| 6.25 | l01-cap | every | must | 16.2 | 4.5 | pass |
| 6.50 | l01-cap | month | must | 16.2 | 4.5 | pass |
| 10.25 | n02-sentence | token | tile | 3.7 | 4.5 | FAIL |
| 10.25 | n02-sentence | is | tile | 4.6 | 4.5 | pass |
| 10.75 | n02-sentence | small | tile | 4.5 | 4.5 | FAIL |
| 10.75 | n02-sentence | piece | tile | 4.5 | 4.5 | FAIL |
| 11.00 | n02-sentence | of | tile | 4.6 | 4.5 | pass |
| 11.00 | n02-sentence | text | tile | 3.9 | 4.5 | FAIL |
| 11.75 | n02-cat | cat | tile | 3.8 | 4.5 | FAIL |
| 12.00 | n02-cat-l | 1 word, 1 token | source | 10.1 | 4.5 | pass |
| 11.75 | n02-long | tokenization | tile | 4.5 | 4.5 | FAIL |
| 12.75 | n02-split | token | tile | 4.5 | 4.5 | pass |
| 12.75 | n02-split | ization | tile | 4.5 | 4.5 | pass |
| 13.00 | n02-split-l | 1 word, 2 tokens (illustrative) | source | 9.9 | 4.5 | pass |
| 17.50 | n03-month | Google: 3.2 quadrillion tokens a month | amber | 14.0 | 4.5 | pass |
| 17.75 | n03-src | Google's own count, Google I/O keynote,  | source | 11.0 | 4.5 | pass |
| 21.00 | l03-2024 | May 2024 | source | 9.7 | 4.5 | pass |
| 21.00 | l03-2024v | 9.7 trillion | amber | 11.4 | 4.5 | pass |
| 21.25 | l03-2026 | May 2026: 3.2 quadrillion | amber | 3.6 | 4.5 | FAIL |
| 19.75 | l03-times | ×1 | number | 13.5 | 3.0 | pass |
| 20.00 | l03-times | ×2 | number | 13.5 | 3.0 | pass |
| 20.25 | l03-times | ×35 | number | 13.5 | 3.0 | pass |
| 20.50 | l03-times | ×246 | number | 13.5 | 3.0 | pass |
| 20.75 | l03-times | ×327 | number | 13.6 | 3.0 | pass |
| 22.00 | l03-times | ×330 | number | 13.6 | 3.0 | pass |
| 27.50 | l04-what | All | must | 16.8 | 4.5 | pass |
| 29.75 | l04-google | Google, one month | source | 8.3 | 4.5 | pass |
| 29.00 | l04-what | usable | must | 16.8 | 4.5 | pass |
| 29.25 | l04-what | public | must | 16.7 | 4.5 | pass |
| 29.25 | l04-what | text | must | 16.7 | 4.5 | pass |
| 29.50 | l04-what | written | must | 16.7 | 4.5 | pass |
| 29.75 | l04-what | by | must | 16.8 | 4.5 | pass |
| 29.75 | l04-what | people | must | 16.8 | 4.5 | pass |
| 31.50 | l04-tag | all public text | source | 9.5 | 4.5 | pass |
| 30.00 | l04-src | Epoch AI estimate (Villalobos et al.) | source | 10.9 | 4.5 | pass |
| 30.50 | l04-value | ≈ 300 trillion tokens | amber | 13.7 | 4.5 | pass |
| 33.25 | l05-tenth | about | amber | 14.0 | 4.5 | pass |
| 33.50 | l05-tenth | tenth | amber | 13.9 | 4.5 | pass |
| 33.75 | l05-tenth | of | amber | 13.8 | 4.5 | pass |
| 33.75 | l05-tenth | Google's | amber | 13.9 | 4.5 | pass |
| 33.75 | l05-tenth | month | amber | 14.0 | 4.5 | pass |
| 41.00 | n10-ten | more than 10 × all public text, every mo | amber | 12.2 | 4.5 | pass |
| 52.50 | p-search-q | how fa | inkL | 12.8 | 4.5 | pass |
| 52.75 | p-search-q | how far awa | inkL | 13.5 | 4.5 | pass |
| 53.00 | p-search-q | how far away is  | inkL | 13.8 | 4.5 | pass |
| 53.25 | p-search-q | how far away is the m | inkL | 14.5 | 4.5 | pass |
| 53.25 | p-search-a | The M | mustL | 15.0 | 4.5 | pass |
| 54.25 | p-search-q | how far away is the moon? | inkL | 14.6 | 4.5 | pass |
| 53.50 | p-search-a | The Moon is about | mustL | 14.7 | 4.5 | pass |
| 53.75 | p-search-a | The Moon is about 384,400 km  | mustL | 14.7 | 4.5 | pass |
| 54.50 | p-search-a | The Moon is about 384,400 km from | mustL | 14.7 | 4.5 | pass |
| 54.00 | p-search-a | Earth,  | mustL | 14.7 | 4.5 | pass |
| 54.75 | p-search-a | Earth, on average. | mustL | 14.6 | 4.5 | pass |
| 57.00 | l12-cap | billions | must | 16.8 | 4.5 | pass |
| 57.25 | l12-cap | of | must | 16.7 | 4.5 | pass |
| 57.25 | l12-cap | searches, | must | 16.7 | 4.5 | pass |
| 57.75 | l12-cap | answered | must | 16.7 | 4.5 | pass |
| 58.00 | l12-cap | in | must | 16.7 | 4.5 | pass |
| 58.00 | l12-cap | written | must | 16.7 | 4.5 | pass |
| 58.00 | l12-cap | words | must | 16.8 | 4.5 | pass |
| 59.25 | pv-text | See  | mustL | 15.2 | 4.5 | pass |
| 59.50 | pv-text | See you at | mustL | 15.0 | 4.5 | pass |
| 60.75 | pv-label | a voice becomes text | sourceL | 9.9 | 4.5 | pass |
| 61.00 | pv-text | See you at noon. | mustL | 14.8 | 4.5 | pass |
| 61.75 | pd-sum1 | Lease: 12 months | mustL | 14.7 | 4.5 | pass |
| 61.75 | pd-label | a long document, a summary | sourceL | 9.8 | 4.5 | pass |
| 62.00 | pd-sum2 | Rent due on the 1st | mustL | 14.7 | 4.5 | pass |
| 62.00 | pd-sum3 | 60 days' notice | mustL | 14.7 | 4.5 | pass |
| 63.50 | pt-en | English | source | 9.8 | 4.5 | pass |
| 65.25 | pt-es | Spanish | source | 9.8 | 4.5 | pass |
| 72.00 | l14-e | electricity: a general form of energy | cold | 9.8 | 4.5 | pass |
| 74.00 | l14-t | tokens: a general form of intelligence | amber | 11.4 | 4.5 | pass |
| 78.00 | l15-cap | humanity, | must | 13.8 | 4.5 | pass |
| 78.25 | l15-cap | with | must | 14.9 | 4.5 | pass |
| 78.50 | l15-cap | its | must | 15.6 | 4.5 | pass |
| 78.50 | l15-cap | machines, | must | 15.7 | 4.5 | pass |
| 79.00 | l15-cap | processing | must | 15.3 | 4.5 | pass |
| 79.25 | l15-cap | language | must | 10.4 | 4.5 | pass |
| 79.50 | l15-cap | at | must | 15.2 | 4.5 | pass |
| 79.75 | l15-cap | this | must | 16.0 | 4.5 | pass |
| 79.75 | l15-cap | scale | must | 15.9 | 4.5 | pass |
| 87.25 | c-phys | physical power | cold | 7.4 | 4.5 | pass |
| 90.75 | c-cog | cognitive power | amber | 13.0 | 4.5 | pass |
| 93.75 | l18-year | 2026 | number | 13.2 | 3.0 | pass |
| 94.75 | l18-year | 2023 | number | 13.4 | 3.0 | pass |
| 95.50 | l18-year | 2017 | number | 10.4 | 3.0 | pass |
| 99.25 | l18-t1 | Attention | ink | 11.1 | 4.5 | pass |
| 99.75 | l18-t1 | Is | ink | 10.9 | 4.5 | pass |
| 100.00 | l18-t2 | All | ink | 11.2 | 4.5 | pass |
| 100.25 | l18-t2 | You | ink | 11.2 | 4.5 | pass |
| 100.25 | l18-t2 | Need | ink | 11.2 | 4.5 | pass |
| 100.50 | l18-a1 | Vaswani et al. | inkS | 6.9 | 4.5 | pass |
| 100.50 | l18-a2 | Google, 2017 | inkS | 7.0 | 4.5 | pass |
| 102.50 | l19-en | I tied my | ink | 8.7 | 4.5 | pass |
| 104.50 | l19-en-l | English | source | 6.1 | 4.5 | pass |
| 104.50 | l19-en | I tied my boat | ink | 9.0 | 4.5 | pass |
| 102.75 | l19-en | at | ink | 8.7 | 4.5 | pass |
| 103.00 | l19-en | at the do | ink | 9.2 | 4.5 | pass |
| 104.75 | l19-en | at the dock. | ink | 9.3 | 4.5 | pass |
| 109.25 | l20-tiles | Once | tile | 7.6 | 4.5 | pass |
| 109.25 | l20-tiles | upon | tile | 7.6 | 4.5 | pass |
| 110.00 | l20-bars | time | ink | 12.8 | 4.5 | pass |
| 110.00 | l20-bars | dream | ink | 12.5 | 4.5 | pass |
| 110.00 | l20-bars | hill | ink | 13.4 | 4.5 | pass |
| 110.25 | l20-ill | likely next words (illustrative) | inkS | 7.3 | 4.5 | pass |
| 110.75 | l20-tiles | time | tile | 7.6 | 4.5 | pass |
| 115.25 | l21-cap | a new architecture, built around attenti | must | 15.6 | 4.5 | pass |
| 124.00 | l22-tiles | tied | tile | 7.5 | 4.5 | pass |
| 124.00 | l22-tiles | my | tile | 7.6 | 4.5 | pass |
| 123.00 | l22-tiles | boat | tile | 7.5 | 4.5 | pass |
| 124.25 | l22-tiles | at | tile | 7.6 | 4.5 | pass |
| 124.25 | l22-tiles | the | tile | 7.5 | 4.5 | pass |
| 120.25 | l22-cap | which earlier words matter for the next  | must | 11.7 | 4.5 | pass |
| 125.75 | n29-ill | line thickness: how much attention (illu | inkS | 6.8 | 4.5 | pass |
| 128.25 | l22-tiles | dock | tile | 7.5 | 4.5 | pass |
| 130.50 | l22-tiles | horse | tile | 7.4 | 4.5 | pass |
| 131.25 | l22-tiles | post | tile | 7.6 | 4.5 | pass |
| 135.50 | n30-en-l | English | source | 6.2 | 4.5 | pass |
| 135.75 | n30-en | I tied my boat | ink | 9.0 | 4.5 | pass |
| 132.50 | n30-en | at the do | ink | 9.2 | 4.5 | pass |
| 135.75 | n30-en | at the dock. | ink | 9.3 | 4.5 | pass |
| 136.25 | n30-de | German: 28.4 BLEU | amberS | 13.5 | 4.5 | pass |
| 136.50 | n30-de2 | a new record | source | 5.6 | 4.5 | pass |
| 137.50 | n30-src | WMT 2014 test scores (BLEU) · Vaswani et | source | 7.7 | 4.5 | pass |
| 138.25 | n30-fr | French: 41.8 BLEU | amberS | 13.5 | 4.5 | pass |
| 138.25 | n30-fr2 | best single model | source | 5.6 | 4.5 | pass |
| 144.25 | l23-title | Transformer | title | 16.0 | 3.0 | pass |
| 151.25 | n32-chat | ChatGP | title | 8.9 | 3.0 | pass |
| 152.00 | n32-gen | Generative Pre-trained  | must | 8.4 | 4.5 | pass |
| 152.25 | n32-tr | Transformer | amber | 6.2 | 4.5 | pass |
| 159.25 | l24-first | predicting the next word | amber | 12.4 | 4.5 | pass |
| 166.00 | l24-last | agentic systems doing jobs | amber | 13.8 | 4.5 | pass |
| 167.50 | l24-first-wide | predicting the next word | amber | 12.5 | 4.5 | pass |
| 168.25 | l25-2017 | 2017 | cold | 9.3 | 4.5 | pass |
| 168.75 | l25-today | today | cold | 9.1 | 4.5 | pass |
| 170.25 | l25-u | understand | must | 13.9 | 4.5 | pass |
| 171.25 | l25-use | use | must | 14.3 | 4.5 | pass |
| 172.00 | l25-live | live through | must | 14.1 | 4.5 | pass |
| 175.50 | end-num | 3.2 quadrillion | number | 13.8 | 3.0 | pass |
| 175.75 | end-cap | tokens processed every month | must | 16.2 | 4.5 | pass |
| 176.00 | end-series | An explainer series | source | 10.1 | 4.5 | pass |
