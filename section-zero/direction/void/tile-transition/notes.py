from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
D=Path(__file__).resolve().parent
rows=[
(45,7.7,40,118,'On the workshop tile, size and history gave each boat a place. An arrow from the center gave it a direction.','The saved photograph grows around the pinned graph center. Warm paper edges and the lower margin separate the print from the dark void.'),
(46,6.9,282,385,'Then we added speed. From the side, we could see how far each arrow reached above or below the grid.','On “speed” the live arrows emerge at the printed positions. The paper fades for 3.84 seconds as the grid turns.'),
(47,6.6,496,555,'The houseboat and the cutter came close on all three measures. Yet one was designed to be a home.','The camera eases toward the neighboring green tips. On “home” the houseboat shaft and nameplate brighten.'),
(48,7.8,665,865,'We measure speed in knots. What would we measure for purpose? Look again at what all these boats have in common.','The amber speed arrow brightens on “knots”. The pair holds through the question. On “look again” the full family turns back to the radial view.')]
c=canvas.Canvas(str(D/'Beats-45-48-production.pdf'),pagesize=(640,750))
for number,time,a,b,words,note in rows:
 c.setFont('Helvetica-Bold',22);c.drawString(32,700,f'Beat {number}   /   {time:g} seconds')
 for y,content in [(661,words),(110,note)]:
  c.setFont('Helvetica',14)
  for line in simpleSplit(content,'Helvetica',14,570):c.drawString(32,y,line);y-=19
 for idx,i in enumerate([a,b]):c.drawImage(str(D/f'pose{i:03}.jpg'),32,394-246*idx,width=405,height=228)
 c.showPage()
c.save()
