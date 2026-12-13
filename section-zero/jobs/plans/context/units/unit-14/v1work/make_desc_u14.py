"""Unit 14 v1 description. Same clock rule as unit-12/v1work/make_desc_u12.py (STANDARDS.md min beat = syl/5.1/0.75)
+ end-card hold on B107.4 (+2.2 s, STANDARDS §2). No audio yet (TX-U14-LOCK row 12840)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..')
sys.path.insert(0, os.path.join(U, '..', 'unit-12', 'v1work')); import make_desc_u12 as M
M.TL = os.path.join(U, 'TRANSCRIPT_LOCKED.md')
PAN = [
 (1, 'B106', ["We started with one question.", "How does a language model turn words into numbers without losing their meaning?"], 'Back at the workshop, the opening room: the WORDS and NUMBERS props from B001 on the table, the open book, the LLM computer; the tray from the journey now rests on the table, faintly glowing.'),
 (2, 'B106.1', ["One number could name a word, but it couldn't hold what the word means."], 'Glimpse of Unit 2: the tray card with canoe, yacht and galleon on their one number line (the c. 1600 tag).'),
 (3, 'B106.2', ["A direction could.", "Two words can point alike in more than one way."], 'Down into the tray: two glowing 3D arrows, teal and amber, point almost the same way (canoe and kayak from Unit 3), close but not identical.'),
 (4, 'B106.3', ["And every number we added gave directions more ways to differ,"], 'The tray lifts off the table and tilts up; a third arrow rises straight out of it into the air (the tray goes 3D).'),
 (5, 'B106.3', ["until they could tell apart almost anything we say."], 'Inside the computer for a flash: the token space rushes past as hundreds of coloured 3D arrows in every depth.'),
 (6, 'B106.4', ["So a language model doesn't give a word one number.", "It gives it a direction, and lets the words before it adjust that direction."], 'One word\'s arrow (bank, in the river sentence): threads arrive from the words before it, thickest from river, and its arrow turns teal toward its meaning.'),
 (7, 'B106.5', ["That's how meaning survives the trip into numbers."], 'Hold in the workshop: the computer screen shows one glowing arrow where the letters used to be. Key-idea hold.'),
 (8, 'B107', ["That design was the birth of transformers, the language models behind today's chatbots."], 'The 2017 paper, Attention Is All You Need, fills the computer screen under the LANGUAGE MODELS sign; the name transformers is lettered once.'),
 (9, 'B107.1', ["In the next episodes, we'll follow that one paper all the way to ChatGPT,"], 'A timeline track runs across the table: the little paper page starts sliding from its left end toward a glowing chat window at the right end.'),
 (10, 'B107.1', ["and see how language models grew so far, so fast, in less than ten years."], 'The page has slid most of the way along the track, a warm trail behind it, and nears the chat window (fast: under ten years).'),
 (11, 'B107.2', ["What changed along the way, and what stayed the same."], 'Markers along the timeline light one by one, unlabelled.'),
 (12, 'B107.3', ["That journey starts in Chapter One.", "Subscribe and follow along, so you don't miss it."], 'CHAPTER ONE title card on the computer screen; a small subscribe card stands beside it.'),
 (13, 'B107.4', ["And the picture you developed here comes with us."], 'The tray, small, glowing on the workshop table with three arrows standing in it; the frame darkens toward an end card (≥3 s settled hold).'),
]
M.build(PAN, {'B107.4': 2.2}, 'unit-14', os.path.join(U, 'desc_v1.json'))
