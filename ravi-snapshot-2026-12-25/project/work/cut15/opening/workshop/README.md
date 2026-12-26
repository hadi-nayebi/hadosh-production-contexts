# Direction · Section Zero · Workshop revision R3

Open [Atelier.blend](Atelier.blend) in Blender 4.3.2 to edit the candidate. This is a separate revision of the locked Unit 1 V3. This file includes the four fonts and nine narration markers. The recordings are separate. Its 43 seconds run from frames 1 through 1290 at 30 fps. Speech starts at frame 27, and the overhead move continues across the Unit 2 cut. The opening camera, spoken clips and cut timing are unchanged.

## Finding an edit

The native scene's **START HERE** text lists all nine beats and approximate word cues. The timeline markers are recording starts. Use the Dope Sheet for movement and the Shader Editor for timed color. For source-driven revisions, edit the files below before rebuilding. The code times in choreography.py precede the 26-frame editorial offset from cues.py.

| Local frame | What to select | Source |
| --- | --- | --- |
| 76–133 | B001 Words and Numbers | choreography.py, entrance.py |
| 242–358 | B002 English | choreography.py, lettering.py |
| 355–405 | B003 Curl and First numbers | choreography.py |
| 518–717 | B004 Pencil, B005 Junction and alternatives | choreography.py |
| 710–850 | Glaze seafoam, B006 Two possibilities | choreography.py |
| 866–886 | B007 Numeral glint | choreography.py |
| 932–1083 | B007 On the back bench | lettering.py, choreography.py |

## Rebuild the picture

Run `blender -b --factory-startup --python-exit-code 1 -P build.py` in a working copy of this directory. Keep the fonts directory one level up. The builder writes a fresh Atelier.blend, replacing any manual edits to the working copy. To preview frames 710 through 760 run the command below.

```sh
FIRST=710 LAST=760 blender -b Atelier.blend --python-exit-code 1 -P render.py
```

The optional sound scripts use separate WAV files. The silent picture opens independently.
