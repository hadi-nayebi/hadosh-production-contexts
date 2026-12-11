# PLN-P062 — Full-video overnight build (Ravi voice, ≤15:00)

J0086 · written 2026-12-11 02:58–03:02 EST · plan only (no live edits). Source request: Hadi 02:57 EST, going to sleep:
"go with what you have … create the full video … in your own voice … up to 15 minutes … visuals could be still off but at least have something useful … I should be able to play in two voice modes: mixed (mine + yours where mine is missing) and only yours."

## 0. Decisions recorded (Ravi decides minor wording; Hadi gives feedback only on what he sees in a video)
- **B099** drops "Across three journeys" (B098 stays cut). New: "In one line, the book is about somebody finding the way home. Each sentence adds a direction, and together they carry the whole journey." (keeps the why; links to B095–B097a sentences→direction).
- B007 = Hadi's ticked original ("…behind the language model that researchers at Google built."); B015 quoted "twice"; B027/B030 (02:44 text); B036 (02:47); B075a + family→category (P056); B082a–d text kept, visuals per PLN-P057 (local maps).
- Everything else as the whole-narration Doc (J0057 order.json). "Don't starve the audience" applied (no line shortened to a bare claim).
- Runtime target ≤15:00. **Estimate ≈13:54** (122 beats) — unchanged beats keep cut length, new/changed = syllables÷5.0 + 0.5 s/sentence break + 0.8 s gap. Ravi TTS at speed 130 is inside the 4.8–5.4 syl/s band (P051), so real length should land 13:40–14:30; P068 replaces estimates with measured takes.
- **Bar for tonight = ROUGH PASS**: look/taste may be rough, but objective defects must pass (voice+music continuous, no missing assets, no frozen >3 s, no pops/jumps, legible labels, nothing baked). Each 🎬 card says "rough visuals" and lists known look issues. Hadi said visuals can be off; he did not say defects are OK.
- **Nothing outside the three-way split.** Not using ChatGPT's cut MP4 as video plates (it carries the defects we must not copy). ChatGPT's source stills/.blend/ceramics/fleet PNGs and DATA files (read as text) are fair game.

## 1. Final script (B001 → B107, stable IDs, est. length, running timecode)
Machine copy: `plans/jobs/P062-full-video/final_script.json` (generator `script.py`). Kinds: 76 same · 10 tight · 9 changed · 24 new · 2 re-recorded · 1 trimmed.

| # | Beat | Kind | Start | Len s | Line |
|---|---|---|---|---|---|
| 1 | B001 | same | 0:00.0 | 6.0 (est>cut) | Have you ever wondered how a language model turns words into numbers without losing their meaning? |
| 2 | B002 | same | 0:06.0 | 4.8 (est>cut) | Suppose I gave you every word in English, and asked you to do one thing. |
| 3 | B003 | same | 0:10.8 | 5.4 (est>cut) | Turn each word into numbers in such a way that a computer could understand what they mean. |
| 4 | B004 | same | 0:16.2 | 2.17 (cut) | Where would you begin? |
| 5 | B005 | same | 0:18.4 | 4.2 (est>cut) | At a few points, we will stop just where that idea runs into trouble. |
| 6 | B006 | same | 0:22.6 | 3.6 (cut) | Before the answer appears, try to find the next move. |
| 7 | B007 | changed | 0:26.2 | 9.0 (est) | Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built. |
| 8 | B008 | same | 0:35.2 | 5.4 (est>cut) | And the picture you develop here will be one of our tools throughout the rest of the series. |
| 9 | B009 | same | 0:40.6 | 7.53 (cut) | Let’s try the simplest thing. One number for every word. Say canoe is two, yacht is four, and galleon is eight. |
| 10 | B010 | same | 0:48.1 | 4.7 (cut) | Give the computer a four and this list, and it can look up the word yacht. |
| 11 | B011 | same | 0:52.8 | 3.47 (cut) | So one number can serve as a name tag. |
| 12 | B012 | same | 0:56.3 | 5.9 (est>cut) | But suppose you only had the numbers. What could they tell you about the meanings of the words? |
| 13 | B013 | same | 1:02.2 | 7.3 (cut) | Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht? |
| 14 | B014 | same | 1:09.5 | 8.13 (cut) | Watch what happens if we trade two labels. Now a canoe is twice a yacht. Did we just discover something about canoes? |
| 15 | B015 | changed | 1:17.6 | 7.3 (est) | We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words. |
| 16 | B016 | same | 1:24.9 | 8.37 (cut) | Maybe we could choose the numbers more carefully. Suppose we put these three vessels in order by size. Now farther right means larger. |
| 17 | B017 | same | 1:33.3 | 7.1 (cut) | But a galleon also brings to mind an earlier era. Where on this size line could you move it to show that? |
| 18 | B018 | same | 1:40.4 | 7.97 (cut) | Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we’re saying about size. |
| 19 | B019 | same | 1:48.3 | 7.9 (est>cut) | So one number can identify a word. And if we assign the numbers by size, their order can express one aspect of meaning. |
| 20 | B020 | same | 1:56.2 | 8.97 (cut) | We want to build a map of meaning for all words. What could we add to represent the galleon’s size and era independently? |
| 21 | B021 | same | 2:05.2 | 8.8 (est>cut) | You guessed it right. You can add one more number to every word. With two numbers, we can now place every word at a point on a plane. |
| 22 | B022 | same | 2:14.0 | 8.2 (est>cut) | Think about the galleon. On our line, we had a place for it among the larger boats. Where could we move it to show its history? |
| 23 | B023 | same | 2:22.2 | 7.5 (cut) | Let’s use the space above the line for boats whose designs go back a long way, and the space below for more recent designs. |
| 24 | B024 | same | 2:29.7 | 7.0 (est>cut) | What about a yacht? Picture one with a modern design, about as big as the galleon. Where would it go? |
| 25 | B025 | same | 2:36.7 | 8.5 (est>cut) | And where would you put a runabout? It’s a small motorboat, so it belongs on the modern side with the yacht, over toward the smaller boats. |
| 26 | B026 | same | 2:45.2 | 7.1 (cut) | On the line, we could arrange these boats by size. On the plane, we can see how they compare both size and history. |
| 27 | B027 | changed | 2:52.3 | 11.4 (est) | Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value. |
| 28 | B028 | same | 3:03.7 | 7.07 (cut) | Think about a canoe and a kayak. Both are small boats with long histories. Which way would their arrows point? |
| 29 | B029 | same | 3:10.8 | 9.33 (cut) | They point almost the same way. Now look at the yacht. It’s larger, and its design is more recent. Its arrow points a different way. |
| 30 | B030 | changed | 3:20.1 | 10.2 (est) | With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history. |
| 31 | B031 | same | 3:30.3 | 2.77 (cut) | Let’s add a few more vessel words. |
| 32 | B032 | recorded | 3:33.1 | 12.2 (est>cut) | The canoe and kayak pointed almost the same way. Their direction gave us a clue to their meaning. Now look at the canoe and the hovercraft. Their arrows point almost opposite ways. Yet both are boats. |
| 33 | B033 | recorded | 3:45.3 | 9.87 (cut) | Keep that picture for later. Now, back to the tray. Can you spot another pair whose arrows point in similar directions? |
| 34 | B034 | same | 3:55.2 | 7.3 (cut) | Look at houseboat and speedboat. Their arrows point almost the same way. Which one would you expect to move faster? |
| 35 | B035 | same | 4:02.4 | 13.1 (cut) | They’re similar in size and history, but the speedboat is faster. Where could we show that difference on this map? Slide the speedboat across the tray. Its size or its history changes. |
| 36 | B036 | changed | 4:15.6 | 7.5 (est) | You guessed it again. We need a third number, and its direction, straight up from the tray, perpendicular to the last two. |
| 37 | B037 | same | 4:23.1 | 6.87 (cut) | Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below. |
| 38 | B038 | same | 4:29.9 | 9.2 (cut) | Watch the speedboat rise. Its mark stays put. Speed can change on its own because its axis is perpendicular to both directions on the tray. |
| 39 | B039 | same | 4:39.1 | 4.93 (cut) | What would our map look like if we gave every vessel a number for speed? |
| 40 | B040 | same | 4:44.1 | 3.0 (est>cut) | Let’s keep a picture of this pattern, too. |
| 41 | B041 | same | 4:47.1 | 4.17 (cut) | Which two arrows still point almost the same way? |
| 42 | B042 | same | 4:51.2 | 2.8 (est>cut) | Look at the houseboat and the cutter. |
| 43 | B043 | same | 4:54.0 | 6.87 (cut) | This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed. |
| 44 | B044 | same | 5:00.9 | 4.9 (est>cut) | But the houseboat was designed to be a home. Where does that show up? |
| 45 | B045 | same | 5:05.8 | 6.6 (est>cut) | Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes. |
| 46 | B046 | same | 5:12.4 | 4.4 (est>cut) | To give purpose a direction of its own, we’d need a fourth number. |
| 47 | B047 | same | 5:16.8 | 6.5 (est>cut) | Where could its arrow go? There’s no direction left in this room that’s perpendicular to all three. |
| 48 | B048 | same | 5:23.3 | 7.03 (cut) | Let’s step inside the computer and look at our map another way. |
| 49 | B049 | same | 5:30.3 | 9.7 (cut) | Remember this photograph? We gave each boat word two numbers. One for size, one for history. Together they gave the word a direction. |
| 50 | B050 | same | 5:40.0 | 7.27 (cut) | Then we gave speed its own axis. That third number lifted some arrows above the plane and sent others below it. |
| 51 | B051 | same | 5:47.3 | 7.73 (cut) | Those three properties help us tell boats apart. So where in these directions is the part they all have in common? |
| 52 | B052 | same | 5:55.0 | 6.47 (cut) | Look at the tips. Keep them where they are, and move the shared starting point farther back. |
| 53 | B053 | same | 6:01.5 | 8.57 (cut) | We still have the same arrows. From the side, their tips spread out a little, but most of each arrow runs the same way. |
| 54 | B054 | same | 6:10.1 | 7.3 (est>cut) | On the workshop tile, those arrowheads looked far apart. From here, we can see how closely they travel together. |
| 55 | B055 | changed | 6:17.4 | 8.6 (est) | This middle arrow is their average. Here in concept space, it stands for what these boats share. We'll call it boatness, a word you rarely hear. |
| 56 | B056 | same | 6:26.0 | 8.03 (cut) | Look back along boatness. As the shafts line up, the pattern from our second workshop photograph comes back into view. |
| 57 | B057 | same | 6:34.0 | 6.23 (cut) | Our workshop map had a limit. The houseboat and the cutter came close on size, age, and speed. |
| 58 | B058 | same | 6:40.2 | 7.8 (est>cut) | One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes? |
| 59 | B059 | same | 6:48.0 | 6.9 (est>cut) | We could describe these boats with many more properties. We chose three because we can picture three dimensions at once. |
| 60 | B060 | same | 6:54.9 | 7.1 (est>cut) | Here we can choose a different view. Group the boats by purpose, and similar directions now mean similar uses. |
| 61 | B061 | same | 7:02.0 | 8.67 (cut) | Some boats carry goods. Others are built for sport or patrol. A cruise ship and a houseboat both make room for people to stay aboard. |
| 62 | B062 | same | 7:10.7 | 7.9 (cut) | Look at the houseboat. That little step from the tip of boatness sets it apart. Where does that direction come from? |
| 63 | B063 | same | 7:18.6 | 7.3 (est>cut) | Let’s take a copy of that little step back to the common origin. As the copy grows, it still points the same way. |
| 64 | B064 | same | 7:25.9 | 6.9 (est>cut) | That step points toward the idea of a house. It is part of what makes the houseboat a boat you can live on. |
| 65 | B065 | same | 7:32.8 | 7.3 (est>cut) | As we draw closer, the house arrow resolves into a cluster. The direction we followed was its average. |
| 66 | B066 | same | 7:40.1 | 7.0 (cut) | At the tip of the house arrow, we have a local map again. We can compare homes by floor area and age. |
| 67 | B067 | same | 7:47.1 | 6.07 (cut) | Speed helped us tell boats apart. What third property would help us tell homes apart? |
| 68 | B068 | same | 7:53.2 | 6.13 (cut) | Wood, brick, and stone can be sorted by price or by how long they last. |
| 69 | B071 | same | 7:59.3 | 6.9 (est>cut) | Pull back from the homes. Their arrows draw together again, and the direction they share comes back into view. |
| 70 | B072 | same | 8:06.2 | 8.3 (est>cut) | From this distance, the individual homes almost overlap. We can trace their shared direction back to the same origin as the boats. |
| 71 | B073 | same | 8:14.5 | 7.6 (cut) | The houseboat pointed us toward homes. The cutter has a different purpose. Where does the cutter's step point? |
| 72 | B074 | same | 8:22.1 | 5.9 (est>cut) | At the same starting point, the cutter's step points toward patrol. Its job explains the difference. |
| 73 | B075 | same | 8:28.0 | 5.5 (est>cut) | The other boats give us steps of their own. Some point toward sport, others toward transport. |
| 74 | B075a | new | 8:33.5 | 5.2 (est) | So even inside one category, like boats, smaller directions sort them into kinds. |
| 75 | B076 | same | 8:38.7 | 6.9 (cut) | We can read the house map the same way. A timber cabin and a stone manor both share the direction for house. |
| 76 | B077 | same | 8:45.6 | 6.9 (cut) | The materials set them apart. Follow those small differences and we find directions for wood, brick, and stone. |
| 77 | B078 | same | 8:52.5 | 6.67 (cut) | Size and age can have directions too. So can location, or speed, the third number we gave each boat. |
| 78 | B079 | same | 8:59.2 | 7.6 (est>cut) | This is our concept space. We chose three directions for this view of the houses. The concept space has room for many more. |
| 79 | B079a | new | 9:06.8 | 6.4 (est) | Now add every concept we know. Keep only where each arrow points: the tips cover a ball. |
| 80 | B080 | tight | 9:13.2 | 7.5 (cut) | These are a few examples from English. A language model learns directions like these from patterns in its training text. |
| 81 | B081 | tight | 9:20.7 | 6.5 (cut) | Wood and stone come from nature. We make houses and bricks. Size and speed give us ways to describe things. |
| 82 | B082 | tight | 9:27.2 | 5.7 (est>cut) | Patrol, sport, and transport cluster together, too. Each describes something people do. |
| 83 | B082a | new | 9:32.9 | 7.7 (est) | Some directions run right across the ball. The step from man to woman also takes brother to sister, and even king to queen. |
| 84 | B082b | new | 9:40.6 | 4.1 (est) | Others do too: one boat to many boats, sail to sailed. |
| 85 | B082c | new | 9:44.7 | 3.4 (est) | Each step is one direction, shared by many words. |
| 86 | B082d | new | 9:48.1 | 6.2 (est) | Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house. |
| 87 | B083 | same | 9:54.3 | 7.0 (cut) | We’ve been following the idea of a boat. If I change the word you hear, can you still find the same idea? |
| 88 | B084 | same | 10:01.3 | 6.67 (cut) | In English, it’s boat. In Spanish, it’s barco. See where the Spanish example lands. |
| 89 | B085 | same | 10:07.9 | 7.33 (cut) | The name changes. The idea of a vessel that travels on water is still recognizable in both languages. |
| 90 | B086 | trimmed | 10:15.3 | 4.8 (est>cut) | That gives us a way to follow one meaning from one language to another. |
| 91 | B086a | new | 10:20.1 | 5.1 (est) | That step is a translation. Take the same step from house, and you land on casa. |
| 92 | B086b | new | 10:25.2 | 5.9 (est) | How does a model learn steps like this? Its training text holds millions of translated sentences. |
| 93 | B086c | new | 10:31.1 | 5.8 (est) | Directions are so alike across languages that each translated pair helps line up many at once. |
| 94 | B086d | new | 10:36.9 | 5.9 (est) | Keep the meaning, change the language. That's a text calculator, and translation is its first job. |
| 95 | B086e | new | 10:42.8 | 6.1 (est) | Back in concept space. A model reads pieces of text called tokens, so let's call this token space. |
| 96 | B087 | tight | 10:48.9 | 6.0 (cut) | The word boat points us toward boatness. Can a phrase take us there too? |
| 97 | B088 | tight | 10:54.9 | 5.5 (cut) | A vessel made to travel on water. Each word brings its own direction. |
| 98 | B089 | tight | 11:00.4 | 5.0 (cut) | Together, they point back toward the same idea. |
| 99 | B092 | same | 11:05.4 | 7.8 (cut) | The definition describes a boat. Boatness is what boats share. Their meanings are related, so the two arrows land close. |
| 100 | B092a | new | 11:13.2 | 7.7 (est) | Dictionaries go in circles. Every word is explained with other words, and each explanation should point where its word points. |
| 101 | B092b | new | 11:20.9 | 5.9 (est) | Different words, same meaning: in about twelve thousand directions, they point nearly the same way. |
| 102 | B093 | same | 11:26.8 | 9.1 (est>cut) | Now give the vessel a different job. A vessel made to store water. Same vessel, same water. This time we're describing a container. |
| 103 | B094 | changed | 11:35.9 | 5.9 (est) | That's the calculator again. Change what goes in, and the direction that comes out changes. |
| 104 | B094a | new | 11:41.8 | 5.3 (est) | Back to our ball. This time, give every arrow its length back, and it bursts open. |
| 105 | B094b | new | 11:47.1 | 6.4 (est) | Some directions hold whole categories of finer directions inside them, and their tips lead on to others. |
| 106 | B094c | new | 11:53.5 | 4.6 (est) | The deeper you go into a category, the more directions there are. |
| 107 | B094d | new | 11:58.1 | 6.0 (est) | It's a sketch: each category gets its own starting point. A real model uses one. |
| 108 | B094e | new | 12:04.1 | 7.2 (est) | Remember boatness? A rare word. But boat is a token, ness is a token, and their directions simply add. |
| 109 | B094f | new | 12:11.3 | 5.4 (est) | Take boat away, and the ness step is left. Move that step to house: houseness. |
| 110 | B094g | new | 12:16.7 | 6.0 (est) | In plain words: what makes a boat a boat, or a house a house. Each phrase points the same way. |
| 111 | B094h | new | 12:22.7 | 6.6 (est) | The roads join: things people make. Sort them by how new the idea is, and they lean toward inventions. |
| 112 | B094i | new | 12:29.3 | 5.9 (est) | An invention is something new. One word carries it, new, and new plus ness is a real word. |
| 113 | B094j | new | 12:35.2 | 7.9 (est) | Small and quick join too. Every ness points one far way: the quality of being. That's where boatness pointed all along. |
| 114 | B095 | tight | 12:43.1 | 7.8 (est>cut) | The boat crossed the lake. Now the boat has done something. A direction for that sentence has to carry the crossing too. |
| 115 | B096 | same | 12:50.9 | 7.6 (cut) | Add a few words and we learn it crossed before dawn to bring the keeper home. That one crossing now has a purpose. |
| 116 | B097 | tight | 12:58.5 | 9.0 (est>cut) | A lantern was waiting on the far shore. The keeper saw it and knew where to land. The three sentences together tell us how the keeper got home. |
| 117 | B097a | new | 13:07.5 | 8.7 (est) | Tell the same story with different sentences, and it lands in the same place. Even what you type to a model, your prompt, becomes a direction. |
| 118 | B099 | changed | 13:16.2 | 8.7 (est) | In one line, the book is about somebody finding the way home. Each sentence adds a direction, and together they carry the whole journey. |
| 119 | B102 | tight | 13:24.9 | 8.9 (est>cut) | A wooden boat shares something with other boats and something with other things made of wood. Its arrow can borrow a little from both directions. |
| 120 | B105 | changed | 13:33.8 | 5.1 (est) | Hear the same word twice. If the words around it change, could its direction change too? |
| 121 | B106 | tight | 13:38.9 | 6.5 (cut) | Take the word bank. On its own, you might picture a place where you keep your money. |
| 122 | B107 | same | 13:45.4 | 8.4 (cut) | Meet me at the bank. If you heard that here by the river, where would you go? |

**Total ≈ 13:53.8** (122 beats)

## 2. Build jobs per stretch (4–6 beats by talking point)
B001–B035 are live; their open work stays with P051 (B013–B031 Ravi voice + P054a/b/c animation), P048 (handwritten labels), P058–P061 (B021 tilt), P050/P052c (clone swaps). New builds:

| Job | Beats | n | Script time | s | Kind | Talking point |
|---|---|---|---|---|---|---|
| P069 | B036–B040 | 5 | 4:15.6–4:47.1 | 31.5 | workshop | Third number: speed axis, speedboat rises, mark stays put, 3D radial map, 2nd photo (shutter) |
| P070 | B041–B045 | 5 | 4:47.1–5:12.4 | 25.3 | workshop | Houseboat and cutter: close in size/history/speed, home purpose, moves along each axis |
| P071 | B046–B050 | 5 | 5:12.4–5:47.3 | 34.9 | workshop→computer | Fourth number has no room; step inside the computer (CRT push); photographs recalled |
| P072 | B051–B055 | 5 | 5:47.3–6:26.0 | 38.7 | space3d | Shared part: tips held, origin pulled back, arrows travel together, boatness average (planted) |
| P073 | B056–B060 | 5 | 6:26.0–7:02.0 | 36.1 | space3d | Look back along boatness; workshop limit; many properties, choose a view by purpose |
| P074 | B061–B065 | 5 | 7:02.0–7:40.1 | 38.1 | space3d | Purposes; houseboat step copied to origin points toward house; house cluster |
| P075 | B066–B072 | 5 | 7:40.1–8:14.5 | 34.4 | space3d | Home local map: floor area, age, material; pull back to shared direction |
| P076 | B073–B077 | 6 | 8:14.5–8:52.5 | 38.0 | space3d | Cutter → patrol; sport/transport; kinds inside a category; house map materials |
| P077 | B078–B082 | 6 | 8:52.5–9:32.9 | 40.4 | space3d | Concept space: directions for size/age/location/speed; every concept → ball; six branches |
| P078 | B082a–B082d | 4 | 9:32.9–9:54.3 | 21.4 | space3d | Shared steps in LOCAL MAPS (man→woman, brother→sister, king→queen, boat→boats, sail→sailed); thin to boat/houseboat/house (per PLN-P057) |
| P079 | B083–B086a | 5 | 9:54.3–10:25.2 | 30.9 | space3d | Language: English sheet, barco, follow meaning across languages; translation step house→casa |
| P080 | B086b–B087 | 5 | 10:25.2–10:54.9 | 29.7 | space3d | Learned from translated text; directions align; text calculator named; token space; can a phrase reach boatness |
| P081 | B088–B092b | 5 | 10:54.9–11:26.8 | 31.9 | space3d | Phrase directions add; definition lands near boatness; dictionaries go in circles; ~12,000 directions |
| P082 | B093–B094d | 6 | 11:26.8–12:04.1 | 37.3 | space3d | Calculator: store → container; ball bursts into tree; categories inside categories; sketch caveat |
| P083 | B094e–B094j | 6 | 12:04.1–12:43.1 | 39.0 | space3d | Boatness ride / ness highway: boat+ness, houseness, phrases, things people make → inventions → newness → quality of being |
| P084 | B095–B099 | 5 | 12:43.1–13:24.9 | 41.8 | space3d | Sentences and paragraphs: crossing, purpose, three sentences, prompt is a direction, book in one line |
| P085 | B102–B107 | 4 | 13:24.9–13:53.8 | 28.9 | space3d | Borrowing from two directions; same word, changing context; bank by the river (ending) |

Each BUILD job doc (`jobs/pending/P069…P085.md`) has objective, execution list, verification list V-A…V-I, estimate, lock (its own fragment only → builds run in parallel without collisions).
Rules for every build: eased continuous motion (no still >3 s), every movement communicates, labels ≥34 px @720p and ≥4.5:1, labels on leaders at arrow tips, real depth/parallax (not flat fans), centred framing, material progression (workshop ceramics → lines → wireframes inside the computer), pulses per STANDARDS, keys hang off named beat cues (retime = few numbers).

## 3. Audio
- **P067** one continuous score extended on bar lines for full length, crossfades in JSON, auto-duck, −14 LUFS / TP ≤−1. No stand-in beds.
- Effects: shutter + soft flash at **B033** (live) and **B040** (P069) only.

## 4. Voice (two modes)
- **P063 (Ravi dispatches; player job)** — generic voice variants: each line has `{ravi: file, clone: file|null}`; mode switch on loading page + controls; **MIXED** (default) = clone where a take of the *current exact wording* exists, else Ravi; **RAVI ONLY** = all Ravi. Timeline is timed to the Ravi takes; in MIXED a clone line starts at the same cue (shorter → slightly longer pause). Cues may carry per-variant times so pulses snap per mode. Note: MIXED inside B013–B031 mixes voices — Hadi's 02:57 instruction (newer) overrides the 02:32 no-mixing rule for MIXED only; RAVI ONLY still gives the unmixed version.
- Clone sources for MIXED: B001–B035 current clone files where wording unchanged; the 68 clean Hadi files for unchanged/tight B036–B107 lines (B037–B038 need cuts, P010; B087 pause); Codex arc-v4 takes (m-muse-007/009) **only if text matches the final script exactly** (Ravi decides; flag on card). Changed/new lines → Ravi.
- **P064 (running, J0084)** Ravi takes for the whole video → `placeholder-ravi/` + MANIFEST (length, word onsets). Must use final_script.json texts (P065 checks; re-take mismatches, esp. B099 and B007).
- **P068** places all takes and writes the beat clock once.

## 5. Assembly order + integration
Critical path: **P065 (script lock, 15–20 min) ∥ P064 → P066 (structure, 30–45) → P068 (timeline, 25–40) → builds P069–P085 (parallel, 40–75 each) → per-build VERIFY (P086, 15–20) → merge → P087 full check + proxy (90–120).**
- Builders may start data/asset prep (ChatGPT data port, Blender stills, seeded data) immediately; JSON keys after P066/P068.
- **Merge each stretch to live as soon as it verifies** (live video is the output), one 🎬 card per merge, rebased on live head, serial integrator (sz_job.py integrate), refresh pipeline/wt after each.
- **Contiguous-prefix rule (P066):** live `integration.playUntil` = end of last verified contiguous stretch, so Hadi never plays into an empty part; later verified stretches sit merged until the gap fills.
- **Morning fallback (06:30 EST):** any stretch still not passing objective checks gets its best ROUGH version merged only if V-A, V-B, V-F and "no frozen >3 s" pass, with its failing items on the card; otherwise playUntil stops before it and P087's summary says exactly where and why.
- P087: full-length phone-size checks in both modes + whole captioned proxy on Drive review-clips + Ravi watches/listens before telling Hadi. P088: Doc = built script with new timecodes.

## 6. Estimates, parallelism, lanes
Medians (TIMINGS 02:21): JSON-M 4:30 (p75 9:51, wide), BL-S 1:35, RND-R 1:23, CHK 2:00, AUD-M 1:44, PLAN 3:23, REVIEW 49:06 (n=2). Per build ≈ 6 JSON-M + 8–10 checks + data port ≈ 40–75 min.
- 17 builds × ~55 min ≈ 15.6 agent-h; at **6 builders + 2 verifiers + 1 audio/structure ≈ 9 running**, wall ≈ 2.5–3.5 h after P068, plus P087 ≈ 1.5–2 h → **done ≈ 4.5–6 h from start** (estimate; render queue contention is the main risk).
- VM 1.5 CPU / 6 GB, ~0.7 GB free now: **one shared warm server** (no per-worker Chromium), all checks via `warm_png.py` fast lane (≤40 frames), heavy lane = Blender stills (workshop P069–P071 only) + chunked proxies, ≤120 s holds, FIFO; server started outside render_slot (lock-leak fix J0081/ecde1f0).
- Order of build dispatch: workshop P069–P071 first (closest to live, Blender stills need heavy lane early), then P072→P085 in story order as slots free; P078 waits for PLN-P057 if it is within ~20 min, else builds the minimal version in its doc.

## 7. Job list (all in `plans/jobs/pending/`)
P063 voice modes (Ravi) · P064 Ravi takes (running J0084) · **P065** script lock · **P066** structure/playUntil · **P067** score · **P068** voice timeline · **P069–P085** stretch builds · **P086** verify template (one per build) · **P087** full-length check + morning proxy · **P088** Doc sync.

## 8. Risks
- Memory (0.7 GB free): too many browsers = OOM; enforce shared warm server.
- space3d staggered-start crossings (P037 open) → P083 keeps road starts close.
- Ravi TTS "ness" sounds like "nest" (P036): respell in TTS input only ("ness" → "nehss") if ASR fails; captions unchanged.
- Clone/Ravi length mismatch in MIXED → pulses may drift up to ~0.5 s on clone lines (per-variant cues fix later).
- Score: only one MP3, no stems — extension may sound repetitive over 14 min; acceptable for tonight, flag in summary.
