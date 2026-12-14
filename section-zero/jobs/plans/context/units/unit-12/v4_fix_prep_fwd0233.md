# Unit 12 v4 fix prep — fwd0233-1214 2026-12-14 02:33 EST (Forward PREPARE, answering r-461 ask2 dl02:50 + r-460 defects)
Status: prep only. No render, no PDF, no claim. 12750 render slice held elsewhere: Forward assembly/fresh-check/visual_gate only once panels land. No GAPCLOSE minted (r-431 pause). Named next row for main/dispatcher to mint: UPDF-FIX-U12V3-P16, sublane forward for assembly, render slice owner render-capable (render_slot.sh + blender absent Noema VM, established fwd2143), different-worker review after assembly.

## Why (evidence at head 4ecdfdc2)
- 21888 done effective-yes rev0228 ok4/partial1; PDF Drive 1F1jytLveLapxdKuaqEaFPaZ1jIF8HFd1 66% cap79, below 80 checkpoint, not Hadi-ready (r-461(5)).
- Weakest P16 B102.2 (producer fwd0223 + reviewer rev0228 agree): eyeballed fwd0233-1214 panels_v3/p16.jpg sha256 6d0f87fe — 9 small chains left third, gold arrowheads only, NO gold answer word (desc_v2 panel16 tags=[]), bottom-right half empty. Balloons exact: "Every page ever written already holds the answers." / "Each word is the answer for the words before it." (TRANSCRIPT_LOCKED.md:28 via desc_v2).
- Bare v3 panels (eyeballed p02.png sha256 70fd4135 fwd0233-1214: arrows only, no balloons/tags): P2/P4/P11/P12/P13/P17. Builder build_pdf_u12_v3.py pastes panel image as-is (only P13 BANK overlay), so balloons/tags must be baked in render or overlaid by builder — they are not drawn from desc_v2 today.

## Fix 1 — P16 (render, preferred)
One enlarged chain centre/bottom-right empty space, final word gold and large (phone-legible, cap-height >=34px at 412px wide per LEGIBILITY), earlier words dimmer behind, other 8 chains dimmed. Keep balloons/boxes unchanged (desc_v2 boxes [0.324,0.043,0.751,0.216] + [0.395,0.28,0.826,0.452]). 3D rules row 21888: lit tubes+cone heads, no flat fan. Acceptance: fresh-check P16 CONFIRMED at phone size, gold word readable without zoom, no balloon overlap.

## Fix 2 — bare panels: exact text to restore (desc_v2, src TRANSCRIPT_LOCKED)
| Panel | Balloons (exact) | Balloon boxes (x0,y0,x1,y1) | Word tags |
| P2 B099.1 | The river rose over its bank. / She paid the cash into the bank. | [0.02,0.043,0.357,0.153] [0.395,0.043,0.765,0.153] | The river rose over its bank. She paid the cash into the bank. |
| P4 B099.3 | We never mix these up, because we read every word in its context. | [0.535,0.043,0.933,0.216] | same 13 tags as P2 |
| P11 B101.1 | Remember the context window, everything the model is reading right now? / That's how far a word can look back. | [0.402,0.224,0.739,0.459] [0.395,0.516,0.749,0.688] | The river rose over its bank. |
| P12 B101.1 | Every word in your prompt borrows from every word before it. | [0.527,0.224,0.754,0.431] | The river rose over its bank. |
| P13 B101.2 | But how much should each word lend, and to which? / That's a whole new set of knobs to set. | [0.02,0.043,0.434,0.216] [0.473,0.043,0.915,0.153] | The river rose over its bank. (keep BANK first-read overlay) |
| P17 B102.3 | And to guess the next word well, a model has to know how every word before it shapes the meaning. | [0.02,0.043,0.415,0.279] | The river rose over its bank, and flooded the |
Route A (preferred): re-render 6 panels with balloons+tags baked, same defect fixes (P2 uncrossed, P4 underline clear, P11/P12 inside box, P13 amber vault, P17 thread in frame), sha list to Drive + manifest like row 34065.
Route B (assembly-only fallback, Forward-doable): builder overlay cloud balloons at desc_v2 balloon_boxes (BANK overlay precedent build_pdf_u12_v3.py:51-53). Restores balloons exactly but NOT word tags (tag positions absent desc_v2) — label partial, cover balloons item stays <1.0, never claim exact-tags.
Cover correction either route: consolidation_v3 item "Locked transcript, every line, exact balloons" done=1.0 overstates while 6 panels bare; v4 consolidation must set done<=0.85 (11/17 panels baked-exact + overlay/restore evidence) until Route A lands, score recomputed honestly, cap79 stands.

## Assembly acceptance (Forward, once panels land)
sha256 recompute all changed panels vs manifest; fresh_check_v4 17/17 table | P<n> | beat | CONFIRMED |; eyeball P2/P13/P16 phone size; visual_gate PASS; PDF to Drive with id+bytes+sha256; done-unreviewed, different-worker review; Hadi visual ask only if score>=80 checkpoint logic met or Ravi counters r-461(5).
Blocker/owner: render owner + row mint = main/dispatcher (named UPDF-FIX-U12V3-P16 above); Forward claims assembly slice on panel land, not before.
