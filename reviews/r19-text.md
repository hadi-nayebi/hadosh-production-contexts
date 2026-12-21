# Text check (/home/claude/q4/r19/text-r19b.json): 2214 text samples, 21 failures

Not checked: 59 samples wholly outside the frame, 0 inside a declared whip pan's blur (more than 40 px, whip windows 13.60-14.22, 57.60-58.60, 59.75-60.40, 62.55-63.15, 75.45-75.95, 91.60-92.10, 101.15-101.65, 106.20-106.70, 111.35-111.85, 115.65-116.15, 131.45-131.95, 138.90-139.40, 151.95-152.53), 159 past their read window (overlap still checked), 49 texture-flagged at 48 px or more (overlap still checked).

- texture at a readable size: None 21.00-24.25 s (49 samples)
- after the read window: None 47.50-132.50 s (159 samples)

| kind | element | from | to | detail |
|---|---|---|---|---|
| size | None:word | 7.50 | 7.50 | 61px < 63 (tile) |
| safe | None:more | 38.00 | 38.00 | outside title-safe [1066, 0, 173, 70] |
| safe | None:than | 38.00 | 38.00 | outside title-safe [1258, 0, 152, 70] |
| safe | None:10× | 38.00 | 38.00 | outside title-safe [1428, 0, 109, 70] |
| safe | None:that, | 38.00 | 38.00 | outside title-safe [1555, 0, 153, 70] |
| safe | None:how | 45.75 | 45.75 | outside title-safe [90, 287, 143, 72] |
| size | None:in French: | 101.50 | 115.50 | 46px < 48 (inkS) |
| size | None:Once upon a time | 109.00 | 113.50 | 61px < 63 (inkL) |
| size | None:there | 109.00 | 113.50 | 61px < 63 (inkL) |
| size | None:The | 109.25 | 111.75 | 62px < 63 (ink) |
| size | None:cat | 109.25 | 111.75 | 62px < 63 (ink) |
| size | None:sat | 109.25 | 111.75 | 62px < 63 (ink) |
| size | None:on | 109.25 | 111.75 | 62px < 63 (ink) |
| size | None:the | 109.25 | 111.75 | 62px < 63 (ink) |
| size | None:mat. | 109.25 | 111.75 | 62px < 63 (ink) |
| safe | None:The | 114.00 | 115.50 | outside title-safe [196, 51, 118, 65] |
| safe | None:cat | 114.00 | 115.50 | outside title-safe [330, 51, 94, 65] |
| safe | None:sat | 114.00 | 115.50 | outside title-safe [442, 51, 91, 65] |
| safe | None:on | 114.00 | 115.50 | outside title-safe [550, 51, 78, 65] |
| safe | None:the | 114.00 | 115.50 | outside title-safe [646, 51, 102, 65] |
| safe | None:mat. | 114.00 | 115.50 | outside title-safe [765, 51, 135, 65] |
