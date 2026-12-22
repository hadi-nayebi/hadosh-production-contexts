"""Resolve intersecting outlines for Blender FONT geometry. Requires fonttools and skia-pathops."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
base=Path(__file__).resolve().parent/'assets/fonts/fraunces'
font=TTFont(base/'Fraunces_700Bold.ttf',recalcTimestamp=False)
removeOverlaps(font)
names={1:'Workshop Serif',2:'Bold',3:'WorkshopSerif-Bold 1.0',4:'Workshop Serif Bold',6:'WorkshopSerif-Bold',16:'Workshop Serif',17:'Bold'}
for tag in font['name'].names:
 if tag.nameID in names:tag.string=names[tag.nameID].encode(tag.getEncoding())
font.save(base/'WorkshopSerif-Bold.ttf')
