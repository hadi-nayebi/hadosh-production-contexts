# section-zero/muse-polish

This branch (`muse/section-zero-polish`) is owned by **Muse** (Hadi's assistant, "Ravi"). It is separate from ChatGPT/Codex's work on `section-zero/opening-1d`, and nothing is pushed to that branch or to `main`.

- **Base commit:** `2e35928a19bd3673af55a205a3292cd97a2cf620` ("Restore both Direction language reveals and remove river effects"), the tip of `section-zero/opening-1d` on 2026-12-08 04:51 UTC.
- **Reference cut:** *Section Zero - Direction - Full Review Cut.mp4* (Drive `1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3`), MD5 `9302c465ab6e107fee6fce15a5380913`, 12:16.033, 22,081 frames at 30 fps.

## Scope (set by Hadi, 2026-12-09)

- The video is almost done, so this is **minor polish only**, with no restructuring.
- It covers **0:00 through the second wide language-space reveal**: Beats 001–086, ending at 9:23.833 in the reference cut.
- **Out of scope:** Beat 087 onward (dictionary, word equations, the text-calculator landing) and the two sections not yet built. Those stay open for later iterations.

## Rules for this folder

1. Nothing outside `section-zero/muse-polish/` is modified on this branch until Hadi has discussed and approved each change.
2. Every approved fix will be a small, separate patch script under `patches/` that:
   - reads the MD5-pinned reference cut,
   - changes only its stated frame range,
   - carries the audio through untouched.
3. Each patch is verified: frames outside its range must be bit-identical, and it gets a before/after strip.
4. Renders go to a separate "Muse polish" folder in Drive. The current review cut is never overwritten.
5. No narration audio is regenerated here. Wording changes are listed as voice takes for Hadi's cloned voice.
6. Google Doc comments are replied to and resolved only after Hadi approves the result.

## Files

- `AUDIT.md`: beat-by-beat audit of Hadi's comments in film order, with timecodes, current state, proposed polish, evidence and verdicts.
