# Hadi 2026-12-19 23:08 EST — A/B testing UX (in the video), verbatim

scope: general
"Okay the AB testing is not as I'm expecting AB testing should be part of the video. I play it and then five second before the start of a AB test area which is usually a scene packet so if one single bit changes you can probably package it for the scene so when it when it's five second before the scene it starts to drop down five, four, three, two with two options to watch the A version or the B version if it is not selected, A version plays. If B selected B plays and after the play out the circles come again one to jump back to the A again so and all everything is in the three circles at the bottom corner of the video. Three circles, one for the timing and two for A and B and after ending the AB testing region scene the timer appears again and this time under five second if we choose the other version we jump back and continue from that before the five second before the AB test and then continue with the other version or we just continue. That is the user experience for AB. So make sure that the AB testing workers are making their ABs exactly in that style and they continue to make it right now I'm not going to make any choices on the ABs until they are designed the way that I'm asking."

## Spec (Ravi's restatement)
- A/B lives inside the main live video, not separate links.
- A/B region = a scene packet (even a one-bit change is packaged at scene level).
- 5 s before the region: bottom-corner control of THREE circles — one countdown timer (5,4,3,2,1) + A + B.
- No choice → A plays. B chosen → B plays.
- After the region ends: the three circles appear again with a 5 s countdown; choosing the other version jumps back to 5 s before the region and plays the other version; otherwise playback just continues.
- Hadi makes no A/B choices until A/Bs are built this way. AB-U2-1 (separate links) is superseded as a delivery format; its content can be re-packaged.

# Hadi 2026-12-19 23:11 EST — A/B region size, verbatim
"The smallest unit of A/B testing is seen even if one beat is updated it's seen becomes a new A/B test. But if multiple scene changes then the whole unit becomes A/B test. But usually A/B tests are in the boundaries of the scene so we want to improve every scene. individually through A/B testing."
Spec: smallest A/B region = one scene (a one-beat change is packaged as its whole scene). A change spanning multiple scenes = the whole unit is the region. Default: A/Bs stay within one scene, improving every scene individually.
