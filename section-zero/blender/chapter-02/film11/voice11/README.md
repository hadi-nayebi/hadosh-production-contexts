# Unit 7 • Dialogue edit

The 22 speech clips in this directory are the performances for the 303-word Unit 7 script. The first spoken word is at chapter second 172.30. The files contain speech only. The chapter mixer adds the continuous score.

## Sources

The **raw** directory holds the selected unedited working takes in mono, 48 kHz, 16-bit PCM. Six takes come from the R6 narration stem. The exact source ranges, including the quiet handles, are in **raw/source.json**. The other sixteen are synthetic speech produced with fal.ai Chatterbox using the established narrator voice. The production conversion from 24 to 48 kHz precedes all pause and level edits. **raw/metadata.json** lists the performance settings, prompts and file checksums. Punctuation in the prompts guides delivery. The listening text is in **takes.json**.

## Rebuild and edit

Use Python 3.12 or later with NumPy and FFmpeg. From the package root run the following in a working copy.

```sh
python voice11/assemble.py
```

This rebuilds **01.wav** through **22.wav** and **takes.json** offline. Each start and end marks a file boundary relative to the first spoken word. Add the lead in samples divided by 48,000 to get the spoken start, and subtract the tail in seconds to get the spoken end. **timing.json** retains the writing-stage estimates. The mix uses **takes.json** for actual timing.

Change **onsets** in **assemble.py** to adjust a line or **edits** to adjust a pause within a line. For each internal pause, the pair gives the approximate quiet point in the original clip and the silence to add, both in seconds. Each cut is placed at a local energy minimum. The script keeps pitch and speaking speed unchanged. Use the chapter rebuild instructions to update the mix and recheck the picture at each changed word.

## Delivery checks

The selected takes were auditioned individually and in context. The first edit of the question about brick split the start of “from.” The delivered edit keeps those sounds together and places the pause after “house.” The mansion question ends 1.60 seconds before the answer. The final word ends 1.40 seconds before the opening of Unit 8.

The working PCM files were tested by rebuilding in a separate directory. All 22 resulting WAV files and the timing manifest matched byte for byte.
