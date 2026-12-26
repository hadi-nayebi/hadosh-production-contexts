# Direction

**Hadosh Academy · Section Zero · Cut 17**  
Units 1–6 · 08:38.233 · 30 fps

Times mark the start of each picture cue in the full film. Speech can start before or after the picture changes. The opening includes 26 frames of music before the first spoken strip.

The [cue index](Cues.csv) gives the frame ranges of the picture and narration. [Word timings](Words.csv) are approximate and come from the six Blender scenes. All frames start at 1. First and last frames are inclusive, and time ranges end at the start of the following frame.

Use [locate.py](locate.py) to jump from a phrase to a scene. Run `python3 Guide/locate.py --find "what makes a boat a boat"` from the package folder. The [optional subtitle file](Direction-Cut-17.srt) follows the full film using the same word timings.

## 1 · The workshop

00:00.000–00:45.200 · [Atelier.blend](../opening/workshop/Atelier.blend)

**00:00.000 · B001**  
Have you ever wondered how a language model turns words into numbers without losing their meaning?

**00:07.167 · B002**  
Suppose I gave you every word in English, and asked you to do one thing.

**00:11.467 · B003**  
Turn each word into numbers in such a way that a computer could understand what they mean.

**00:17.100 · B004**  
Where would you begin?

**00:19.633 · B005**  
At a few points, we will stop just where that idea runs into trouble.

**00:23.267 · B006**  
Before the answer appears, try to find the next move.

**00:27.833 · B007**  
Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built.

**00:37.433 · B008**  
And the picture you develop here will be one of our tools throughout the rest of the series.

**00:45.200 · B009**  
Let’s try the simplest thing.

## 2 · One number

00:45.200–02:16.800 · [Picture-02-FINAL.blend](../opening/Picture-02-FINAL.blend)

**00:45.200 · B009**  
One number for every word. Say canoe is two, yacht is four, and galleon is eight.

**00:50.767 · B010**  
Give the computer a four and this list, and it can look up the word yacht.

**00:55.533 · B011**  
So one number can serve as a name tag.

**00:59.000 · B012**  
But suppose you only had the numbers. What could they tell you about the meanings of the words?

**01:04.233 · B013**  
Look at four and eight. Eight is twice four. Was there anything in the word galleon that meant twice a yacht?

**01:12.500 · B014**  
Watch what happens if we trade two labels. Now a canoe is twice a yacht. Did we just discover something about canoes?

**01:21.167 · B015**  
We could give anything twice yacht's number by putting its name over eight. That "twice" belongs to the numbers, not to the words. The arithmetic relationship was there before we put a single word on the line.

**01:33.300 · B016**  
Maybe we could choose the numbers more carefully. Suppose we put these three vessels in order by size. Now farther right means larger.

**01:41.667 · B017**  
But a galleon also brings to mind an earlier era. Where on this size line could you move it to show that?

**01:48.833 · B018**  
Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we're saying about size.

**01:57.300 · B019**  
So one number can identify a word. And if we assign the numbers by one property, their order can express one aspect of meaning.

**02:07.167 · B020**  
We want to build a map of meaning for all words. What could we add to represent the galleon's size and era independently?

**02:16.800 · B021**  
You guessed it right.

## 3 · Plane and direction

02:16.800–04:32.933 · [Picture-03-Ravi-v2d-RETIMED.blend](../opening/Picture-03-Ravi-v2d-RETIMED.blend)

**02:16.800 · B021**  
You can add one more number to every word. With two numbers, we can now place every word at a point on a plane.

**02:23.267 · B022**  
Think about the galleon. On our line, we had a place for it among the larger boats. Where could we move it to show its history?

**02:31.300 · B023**  
Let's use the space above the line for boats whose designs go back a long way, and the space below for more recent designs.

**02:38.800 · B024**  
What about a yacht? Picture one with a modern design, about as big as the galleon. Where would it go?

**02:45.300 · B025**  
And where would you put a runabout? It's a small motorboat, so it belongs on the modern side with the yacht, over toward the smaller boats.

**02:53.133 · B026**  
On the line, we could arrange these boats by size. On the plane, we can see how they compare both size and history.

**03:00.233 · B027**  
Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value.

**03:12.233 · B028**  
Think about a canoe and a kayak. Both are small boats with long histories. Which way would their arrows point?

**03:19.967 · B029**  
They point almost the same way. Now look at the yacht. It's larger, and its design is more recent. Its arrow points a different way.

**03:29.300 · B030**  
With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history.

**03:39.800 · B031**  
Let's add a few more vessel words.

**03:42.467 · B032**  
The canoe and kayak pointed almost the same way. Their direction gave us a clue to their meaning. Now look at the canoe and the hovercraft. Their arrows point almost opposite ways. Yet both are boats.

**03:54.367 · B033**  
Let's keep that picture for later. Now, back to the tray. Can you spot another pair whose arrows point in similar directions?

**04:04.367 · B034**  
Look at houseboat and speedboat. Their arrows point almost the same way. Which one would you expect to move faster?

**04:12.133 · B035**  
They're similar in size and history, but the speedboat is faster. Where could that show on this map? Slide the speedboat across the tray. Its size or history changes.

**04:25.233 · B035.1**  
So speed needs its own direction, perpendicular to both. Can you find it?

**04:32.933 · B036**  
You guessed it again.

## 4 · A third number

04:32.933–05:37.200 · [Picture-04-Ravi-v1-RETIMED.blend](../opening/Picture-04-Ravi-v1-RETIMED.blend)

**04:32.933 · B036**  
We need a third number, pointing straight up from the tray.

**04:37.600 · B037**  
Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below.

**04:44.000 · B038**  
Watch the speedboat rise. Its mark on the tray stays put. Speed changes without touching size or history.

**04:50.167 · B039**  
What would our map look like if we gave every vessel a number for speed?

**04:55.200 · B040**  
Let's keep a picture of this pattern, too.

**04:58.567 · B041**  
Which two arrows still point almost the same way?

**05:02.667 · B042**  
Look at the houseboat and the cutter.

**05:05.433 · B043**  
This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed.

**05:10.900 · B044**  
But the houseboat was designed to be a home. Where does that purpose show up?

**05:16.900 · B045**  
Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes.

**05:23.433 · B046**  
To give purpose a direction of its own, we'd need a fourth number.

**05:26.933 · B047**  
Where could its arrow go? There's no direction left in this room that's perpendicular to all three.

**05:33.167 · B048**  
Let's step inside the computer and look at our map another way.

## 5 · Inside the computer

05:37.200–07:20.033 · [Direction-05-Ravi-v1-RETIMED.blend](../unit-05/Direction-05-Ravi-v1-RETIMED.blend)

**05:37.200 · B049**  
Remember this photograph? We gave each boat word two numbers, one for size and one for history. Together they gave each word a direction.

**05:46.100 · B049.1**  
*The arrows lift from the photograph without narration.*

**05:48.600 · B050**  
Then we gave speed its own axis. That third number lifted some arrows above the plane and sent others below it.

**05:55.233 · B051**  
Here, each boat sits at the tip of its arrow. Size, history, and speed show how one differs from the next. But what makes them all boats?

**06:03.933 · B052**  
What they share needs one more direction, perpendicular to all three. In the workshop there was no room for it. In here, there is.

**06:12.500 · B052.1**  
Look closer. Keep the tips where they are, and follow the arrows back. They don't start here. Their origin is much, much farther away.

**06:22.900 · B053**  
From the side, most of each arrow runs together.

**06:26.100 · B053.1**  
There are two ways to draw these arrows. As straight lines from the distant origin. Or bend them at the local origin. Their fourth coordinate is identical. Here we magnify the differences in the other three. We'll stay with the straight lines, and bring the local view back when we need it.

**06:43.433 · B054**  
On the tray, those tips looked far apart, as if each boat pointed its own way. From here, they point almost the same way.

**06:51.467 · B055**  
This middle arrow is their average. Here in concept space, it stands for what makes a boat a boat. Let's make up a word for it. Boatness. We usually add "ness" to adjectives. Kind becomes kindness. Dark becomes darkness. But boat is a noun. We just made up a word, and somehow you understood it. We'll come back to that.

**07:11.600 · B056**  
Now look back down that arrow, toward the local origin. As the shafts line up, the pattern from our second photograph comes back into view.

## 6 · A step toward house

07:20.033–08:38.233 · [Direction-06-Ravi-v1-RETIMED.blend](../unit-06/Direction-06-Ravi-v1-RETIMED.blend)

**07:20.033 · B057**  
Our workshop map had a limit. The houseboat and the cutter came close on size, age, and speed.

**07:25.933 · B058**  
One was designed to be a home. The other was built to patrol. Where could we put that difference on our three axes?

**07:34.000 · B059**  
We could describe these boats with many more properties. We chose three because we can picture three dimensions at once.

**07:40.600 · B059.1**  
So let's choose a different three.

**07:44.600 · B060**  
Try price, how much a boat can carry, and the time people spend on board. Together, they turn boats with similar uses toward similar directions.

**07:55.100 · B061**  
Some boats carry goods. Others are built for sport or patrol. A cruise ship and a houseboat both make room for people to stay aboard.

**08:04.600 · B062**  
Look at the houseboat. That little step from the tip of boatness sets it apart. Where does that direction come from?

**08:14.367 · B063**  
Let's take a copy of that little step back to the common origin. As the copy grows, it still points the same way.

**08:22.233 · B064**  
That step points toward the idea of a house. It is part of what makes the houseboat a boat you can live on.

**08:29.233 · B065**  
As we draw closer, the house arrow resolves into a cluster. The direction we followed was its average.
