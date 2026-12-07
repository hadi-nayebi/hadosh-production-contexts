"""Transcript v2 (structure fixed: 1 hook, 2 new era, 3 origin, 4 invitation). spoken = what the voice says, display = on-screen spelling."""
import json
S = [
 # id, unit, status, spoken, display (None = same as spoken)
 ("A1", 1, "keep", "Forty page contract red.", "40-page contract read."),
 ("A2", 1, "keep", "Translating the shelter notice into Spanish.", None),
 ("A3", 1, "keep", "Both bids compared.", None),
 ("A4", 1, "keep", "I read what comes before.", None),
 ("N01", 1, "keep L01", "Did you know three point two quadrillion tokens are processed every month?", "Did you know 3.2 quadrillion tokens are processed every month?"),
 ("N02", 1, "new", "A token is a small piece of text: a short word, or part of a longer one.", None),
 ("N03", 1, "edit L02", "And that number is Google alone, by Google's own count.", None),
 ("N04", 1, "new", "That's more than a billion tokens, every single second.", None),
 ("N05", 1, "edit L03", "And its monthly total grew more than three hundred times in just two years.", "And its monthly total grew more than 300× in just two years."),
 ("N06", 1, "edit L04", "To grasp the scale, take all the usable public text people have ever written: books, articles, websites.", None),
 ("N07", 1, "edit L04", "Researchers estimate it at about three hundred trillion tokens.", "Researchers estimate it at about 300 trillion tokens."),
 ("N08", 1, "keep L05", "That's about a tenth of Google's monthly volume.", None),
 ("N09", 1, "keep L06", "Let me say that again.", None),
 ("N10", 1, "keep L07", "Every month, Google alone processes more than ten times that whole estimate. The same words, passing through again and again.", None),
 ("N11", 2, "new", "This isn't just a big number. It's the sign of a new era.", None),
 ("N12", 2, "edit L08", "Because every one of those tokens goes to work.", None),
 ("N13", 2, "keep L09", "A search comes back as a written answer.", None),
 ("N14", 2, "edit L10", "A voice becomes text. A long document becomes a summary.", None),
 ("N15", 2, "keep L13", "Words written in one language are red in another.", "Words written in one language are read in another."),
 ("N16", 2, "edit L11+L12", "Millions of hours of speech become text. Billions of searches are answered in written words.", None),
 ("N17", 2, "new", "More and more, tokens do whole tasks, like the voices you heard at the start: a contract read, two bids compared.", "More and more, tokens do whole tasks, like the voices you heard at the start: a contract read, two bids compared."),
 ("N18", 2, "keep L14", "If the electron stream was a general form of energy, the token stream is a general form of intelligence.", None),
 ("N19", 2, "new", "Electricity never did just one job; it powered whatever we plugged in. Tokens are becoming that kind of power for anything that runs on language.", None),
 ("N20", 2, "keep L15", "So humanity, with its machines, is now processing language at this scale.", None),
 ("N21", 2, "keep L16", "Think about it.", None),
 ("N22", 2, "keep L17", "If industrialization multiplied humanity's physical power, this could be the start of an era that multiplies humanity's cognitive power.", None),
 ("N23", 3, "keep L18", "What set this in motion? The trail leads back to a paper from twenty seventeen: Attention Is All You Need.", "What set this in motion? The trail leads back to a paper from 2017: Attention Is All You Need."),
 ("N24", 3, "keep L19", "By then, building AI models that could understand and translate language had long been a holy grail.", None),
 ("N25", 3, "new", "One simple idea kept coming back: predict the next word. Your phone's keyboard does a tiny version of it every time it suggests what you'll type.", None),
 ("N26", 3, "edit L20", "Predicting the next word well, across all kinds of text, offered a way into the patterns of language.", None),
 ("N27", 3, "keep L21", "So, a team at Google built a new architecture around attention.", None),
 ("N28", 3, "keep L22", "It could weigh which earlier words mattered and pay more attention to them when predicting the next word.", None),
 ("N29", 3, "new", "Finish the sentence: I tied my boat at the... The word boat points to dock. Change boat to horse, and it points to post.", "Finish the sentence: “I tied my boat at the …” The word boat points to dock. Change boat to horse, and it points to post."),
 ("N30", 3, "new", "The team tested it on translation, English into German and French, and it set new records.", None),
 ("N31", 3, "keep L23", "The Transformer was born: a model of language built from vast collections of text.", None),
 ("N32", 4, "new", "That design is still inside the AI you hear about today. The T in ChatGPT stands for Transformer.", None),
 ("N33", 4, "keep L24", "In this series, we will learn how one ability grew into another: how predicting the next word became agentic systems doing jobs.", None),
 ("N34", 4, "keep L25", "We will trace how it matured, from twenty seventeen to today, and build an intuitive understanding of it: how to use it, and how to live through it.", "We will trace how it matured, from 2017 to today, and build an intuitive understanding of it: how to use it, and how to live through it."),
 ("N35", 4, "new", "Let's start at the beginning.", None),
]
WPM = 165
out = []; tot = 0
for i, (k, u, st, sp, dp) in enumerate(S):
    n = len(sp.split()); d = n / WPM * 60
    out.append({"id": k, "unit": u, "status": st, "spoken": sp, "display": dp or sp, "words": n, "est_s": round(d, 2)})
    if not k.startswith('A'): tot += n
json.dump({"target_wpm": WPM, "lines": out}, open('script-v2.json', 'w'), indent=1, ensure_ascii=False)
narr = sum(o['est_s'] for o in out if o['id'].startswith('N'))
print('narration words', tot, 'speech', round(narr, 1), 's; with ~0.45 s line gaps and 4 unit gaps of 1.0 s + 12 s radio opening ≈', round(narr + 0.45 * 34 + 4 + 12 + 3, 1), 's')
