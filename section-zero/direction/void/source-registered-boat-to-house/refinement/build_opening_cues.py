"""Authored lighting and timing decisions for existing workshop geometry."""
import json
from pathlib import Path

# The second column is the cue peak on the original workshop master.
# Coordinates are 1280 by 720. Each row is a separate, local adjustment.
data=[
("opening-book-read",2.7,431,438,100,64,"lift",5.0),
("first-words-block",3.45,366,510,114,51,"definition",5.3),
("first-number-block",4.19,671,423,119,42,"definition",4.8),
("english-page-turn",6.51,438,398,114,66,"lift",5.4),
("english-ceramic-letters",7.44,631,514,117,43,"definition",5.8),
("numbers-contact",10.52,685,422,132,38,"definition",6.1),
("turn-arrow-settles",11.20,566,494,111,60,"lift",5.2),
("repeated-numerals-hold",12.63,676,423,121,39,"definition",5.1),
("computer-meaning-cue",13.30,951,371,106,58,"warm",5.4),
("fork-before-next-move",21.56,818,573,169,55,"quiet",4.4),
("fork-stroke",22.55,804,574,158,52,"definition",5.0),
("transformer-title-read",28.91,651,220,183,43,"definition",4.7),
("google-plate",31.05,957,381,111,55,"definition",4.7),
("tray-cut-in",38.13,659,462,281,98,"lift",4.8),
("canoe-label-two",40.68,492,477,86,82,"definition",5.0),
("yacht-label-four",41.58,660,481,80,83,"definition",5.0),
("galleon-label-eight",42.88,993,473,97,88,"definition",5.4),
("four-answer-token",45.56,833,580,219,53,"definition",4.4),
("eight-and-four-left",57.65,658,505,86,72,"definition",4.5),
("eight-and-four-right",58.17,983,505,89,72,"definition",5.1),
("twice-ruler-contact",59.37,762,489,209,67,"lift",5.2),
("name-tag-swapping-reveal",67.06,893,390,175,107,"definition",4.8),
("anything-on-the-line",75.83,976,478,101,101,"definition",5.2),
("size-rail-release",87.81,692,517,297,64,"lift",4.8),
("galleon-era-mark",91.65,735,128,152,48,"definition",5.0),
("move-left-independent",95.32,656,511,236,73,"definition",4.4),
("move-right-independent",99.02,789,513,229,72,"definition",4.3),
("names-versus-sizes",108.89,681,487,299,86,"lift",4.0),
("independence-at-1d-handoff",117.56,971,500,117,75,"definition",5.3),
("single-eight-bracket",121.24,971,627,118,50,"definition",5.8),
("signed-history-coordinate",126.96,1011,557,136,57,"definition",6.0),
("size-axis-in-plane",132.30,1031,555,130,80,"definition",4.7),
("long-history-area",138.20,397,382,173,48,"definition",4.9),
("recent-designs-area",143.90,397,593,189,58,"definition",4.8),
("modern-yacht-comparison",147.56,995,549,87,64,"lift",5.0),
("runabout-small-motorboat",153.96,690,564,110,58,"definition",4.7),
("center-before-rays",166.55,699,508,89,62,"warm",5.4),
("canoe-in-neighbor-pair",170.08,504,458,93,62,"definition",5.2),
("kayak-in-neighbor-pair",170.75,365,464,91,52,"definition",5.1),
("yacht-larger-direction",179.81,992,562,105,58,"definition",4.8),
("full-plane-fan",190.28,698,506,294,145,"lift",3.7),
("hovercraft-contrast",201.70,1017,601,94,61,"definition",5.6),
("saved-plane-snapshot",209.12,124,51,129,52,"definition",4.7),
("houseboat-pair-name",214.03,824,593,118,45,"definition",5.4),
("speedboat-pair-name",215.25,657,540,112,57,"definition",5.3),
("speed-difference-hold",224.45,695,554,202,77,"lift",4.5),
("third-slot-coordinate",240.51,316,632,130,53,"definition",5.9),
("speedboat-lift",246.06,289,279,118,88,"definition",4.8),
("independent-floor-mark",249.91,483,607,71,42,"definition",6.0),
("right-angle-local",254.83,522,436,95,84,"definition",5.4),
("search-after-second-picture",265.61,495,357,164,81,"lift",4.5),
("cutter-name-answer",269.70,571,509,93,48,"definition",5.0),
("houseboat-cabin-purpose",278.94,349,499,126,98,"warm",6.8),
("three-tested-axes-card",285.44,198,621,199,52,"definition",4.8),
("purpose-fourth-slot-card",289.59,206,621,207,56,"definition",5.9),
("fourth-axis-hold",294.08,486,373,115,137,"lift",3.8),
("crt-boundary-reflection",300.62,968,486,168,111,"screen",6.3),
]
rows=[]
for i,(name,t,x,y,rx,ry,style,intensity) in enumerate(data):
    # Slower release on physical tableaux, restrained shorter light changes on labels.
    rise=.32 if style in ("definition","screen") else .46
    hold=.24 if style=="definition" else .34
    release=.63 if style in ("warm","lift") else .51
    rows.append(dict(id=f"W{i+1:02}",name=name,peak=t,center=[x,y],radius=[rx,ry],
                     treatment=style,intensity=intensity,rise=rise,hold=hold,release=release))
Path(__file__).with_name("opening-cues.json").write_text(json.dumps(rows,indent=2)+"\n")
