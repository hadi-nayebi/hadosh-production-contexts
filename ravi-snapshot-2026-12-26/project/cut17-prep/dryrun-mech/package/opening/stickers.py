"""Flat, hinged boat illustrations for the tray in Direction, Unit 2.

The ink and cardboard are native Blender geometry. Coordinates describe the
printed side in a local drawing plane. A sticker pivots at the middle of its
lower edge. The rolled board and printed artwork can be edited separately.
"""
from math import sin, cos, pi, hypot
from motifs import empty, mesh, m

CREAM = '#FFF7DA'
EDGE = '#AE8560'
INK = '#1A2C3C'
BROWN = '#69351F'
OCHRE = '#C67835'
GOLD = '#F1B655'
LIGHT = '#FFEDAD'
HEIGHTS = {'canoe': .41, 'yacht': .44, 'galleon': .68}


def path(*nodes):
    """Join straight and cubic segments in print coordinates."""
    points = []
    for node in nodes:
        if len(node) == 2:
            points.append(node)
            continue
        x0, y0 = points[-1]
        x1, y1, x2, y2, x3, y3 = node
        for j in range(1, 10):
            t = j/9
            s = 1-t
            points.append((s**3*x0 + 3*s*t*(s*x1+t*x2) + t**3*x3,
                           s**3*y0 + 3*s*t*(s*y1+t*y2) + t**3*y3))
    return points


def oval(x, y, rx, ry):
    return [(x+rx*cos(j*pi/8), y+ry*sin(j*pi/8)) for j in range(16)]


class Drawing:
    def __init__(self, parent, kind, width, outline):
        self.title = kind.capitalize()
        self.root = empty('Sticker | '+kind, (0, 0, 0), parent)
        self.root['thickness'] = .018
        self.root['art_width'] = width
        self.root['art_height'] = width * HEIGHTS[kind]
        self.vertices, self.faces, self.paints = [], [], []
        l = min(p[0] for p in outline)
        r = max(p[0] for p in outline)
        t = min(p[1] for p in outline)
        bottom = max(p[1] for p in outline)
        self.xy = lambda x, y: (width*((x-l)/(r-l)-.5), width*HEIGHTS[kind]*(bottom-y)/(bottom-t))
        points = [self.xy(*xy) for xy in outline]
        area = self.area(points)
        if area < 0:
            points.reverse()
        n = len(points)
        # Darker core and thin golden edge show through the paper on a turn.
        for z in (0, .012):
            self.vertices.extend([(x, y, z) for x,y in points])
        for i,(x,y) in enumerate(points):
            x0,y0 = points[i-1]
            x1,y1 = points[(i+1)%n]
            d = .0038 / hypot(x1-x0,y1-y0)
            self.vertices.append((x-(y1-y0)*d, y+(x1-x0)*d, .018))
        self.faces.extend([list(reversed(range(n))), list(range(2*n,3*n))])
        self.paints.extend([CREAM, CREAM])
        for j in range(2):
            for i in range(n):
                a, b = j*n+i, j*n+(i+1)%n
                self.faces.append((a, b, b+n, a+n))
                self.paints.append((EDGE,'#BCA582')[j])
        self.flush('Cut board')
        self.z = .0181

    @staticmethod
    def area(pts):
        return sum(x*y1-x1*y for (x,y),(x1,y1) in zip(pts,pts[1:]+pts[:1]))

    def flush(self, name):
        for x,y,z in self.vertices:
            # Keep printed paths registered to the face even after editing a curve.
            assert abs(x) <= .5*self.root['art_width']+.0001 and -.0001 <= y <= self.root['art_height']+.0001
        ob = mesh(self.title+' | '+name, self.vertices, self.faces, (0,0,0), None, self.root)
        colors = list(dict.fromkeys(self.paints))
        for c in colors:
            ob.data.materials.append(m(c))
        for poly, c in zip(ob.data.polygons, self.paints):
            poly.material_index = colors.index(c)
        self.vertices, self.faces, self.paints = [], [], []
        if name != 'Cut board':
            ob.visible_shadow = False

    def shape(self, col, pts):
        verts = [self.xy(*point) for point in pts]
        if self.area(verts)<0:
            verts.reverse()
        start = len(self.vertices)
        self.vertices.extend((x,y,self.z) for x,y in verts)
        self.faces.append(list(range(start, len(self.vertices))))
        self.paints.append(col)

    def patch(self, col, *nodes):
        self.z += .000045
        self.shape(col, path(*nodes))

    def dot(self, col, x, y, radius, h=None):
        self.z += .000045
        self.shape(col, oval(x, y, radius, h if h else radius))

    def line(self, col, width, *nodes):
        self.z += .000045
        pts = path(*nodes)
        # Offset both banks of the centreline for a single flat ribbon.
        left, right = [], []
        for i, (x,y) in enumerate(pts):
            x0,y0 = pts[max(0,i-1)]
            x1,y1 = pts[min(len(pts)-1,i+1)]
            d = width/(2*max(.0001,hypot(y1-y0,x1-x0)))
            dx, dy = (y1-y0)*d, (x0-x1)*d
            left.append((x+dx,y+dy))
            right.append((x-dx,y-dy))
        self.shape(col, left+right[::-1])


def canoe(p, w):
    s = Drawing(p,'canoe',w,path(
        (65,235),(68,203,77,188,105,194),(171,211,224,194,328,183),
        (396,177,441,130,443,185),(445,242,400,287,352,297),
        (296,311,210,318,139,316),(75,314,57,285,65,235)))
    a, l = s.patch, s.line
    a('#512A21',(74,229),(76,202,83,199,105,203),(162,218,217,201,330,191),
      (407,181,433,148,433,184),(432,228,405,273,351,286),
      (301,299,200,309,143,307),(91,306,68,288,74,229))
    a('#894128',(98,216),(139,228,191,214,253,210),(373,200,402,186,418,182),
      (384,244,223,298,98,216))
    a('#411F1E',(112,224),(236,223,380,200,411,191),
      (393,222,379,230,353,246),(233,269),(170,267))
    a('#B96432',(154,241),(232,250,335,230,375,225),(316,271),(194,271))
    for x,y in ((185,222),(295,209)):
        a('#522521',(x,y),(x+27,y-4),(x+57,y+42),(x+24,y+47),(x-3,y+8))
        a('#C87543',(x,y),(x+27,y-4),(x+57,y+36),(x+26,y+42))
        l('#FFCA79',4,(x+4,y+3),(x+26,y-1),(x+50,y+35))
        l('#F3994D',3,(x+8,y+9),(x+27,y+35))
    a('#A74B28',(80,215),(121,298,394,253,427,182),
      (418,245,398,262,354,278),(274,298,176,305,123,299),
      (78,293,71,270,80,215))
    a('#DA7339',(83,226),(119,297,393,251,424,197),
      (412,257,245,285,159,277),(113,267),(93,263))
    l('#783521',4,(93,264),(134,302,347,273,402,232))
    l('#703121',3,(97,280),(169,311,340,281,390,251))
    l('#F69E4A',7,(82,215),(111,290,391,260,426,180))
    l('#FFE5A5',3,(86,214),(133,290,390,251,423,182))
    l('#F5A253',4,(95,207),(164,224,203,207,331,195),(372,192,392,178,416,176))
    l(CREAM,4,(91,238),(95,245,98,247,103,249))
    for x,y in [(121,259),(155,268),(201,270),(255,267),(311,259),(358,247),(394,230)]:
        s.dot('#FFE498',x,y,2.5)
    s.flush('Painted cedar and thwarts')
    return s.root


def yacht(p, w):
    s = Drawing(p,'yacht',w,path(
        (79,802),(93,779),(103,771),(123,744),(132,740),(150,740),
        (169,718),(180,715),(304,726),(317,733),(327,748),
        (350,759),(372,786),(428,799),(438,806),(438,821),(416,844),
        (360,875,261,869,167,854),(120,849),(94,834),(79,813)))
    a,l = s.patch, s.line
    a(INK,(88,806),(216,808,350,827,430,808),(410,837),
      (365,860,320,866,176,848),(129,841),(106,830))
    a('#00746F',(92,809),(230,815,346,839,425,815),(407,830),
      (365,851,283,856,173,842),(121,834))
    l('#78CDBC',4,(106,820),(203,834,333,854,418,824))
    l(GOLD,4,(104,828),(197,842,339,865,411,832))
    a('#CDAE86',(88,807),(105,782),(127,772),(135,750),(156,744),(172,724),
      (306,734),(347,778),(362,792),(430,808),(357,832,196,823,88,807))
    a('#FFF8E5',(91,803),(110,781),(320,793),(426,806),(385,830,193,817,91,803))
    a('#B0CBC7',(120,794),(129,783),(339,792),(359,806))
    a(INK,(137,791),(151,767),(330,772),(363,798),(346,808))
    a('#2F7082',(149,787),(151,778),(315,788),(339,801))
    a('#619DB2',(321,788),(339,777),(357,795),(342,802))
    for x in (184,223,262,297):
        y=777+.078*(x-150)
        l(CREAM,3.2,(x,y),(x+8,y+15))
    a(CREAM,(115,773),(132,749),(287,756),(343,766),(332,790))
    a('#E4C48F',(133,774),(337,789),(328,793),(128,778))
    a(INK,(176,766),(186,745),(303,745),(326,766),(314,777))
    a('#3B758B',(187,762),(190,753),(288,759),(306,772))
    a('#649EAE',(295,758),(304,751),(321,766),(310,772))
    l(CREAM,3.5,(248,751),(252,770))
    a('#FFFEF0',(153,747),(172,725),(306,735),(309,743),(298,757))
    l('#E7BD7C',3,(171,745),(294,754))
    l('#8B6A46',3,(91,801),(108,780),(117,774),(133,750),(155,748),(174,725),(304,735),(320,755),(339,764),(363,790),(422,806))
    for i in range(7):
        x=148+26*i
        y=824+2.25*i
        s.dot(INK,x,y,5.7)
        s.dot(GOLD,x,y,4)
        s.dot(LIGHT,x-1,y-1,2)
    s.flush('Porcelain decks and glazing')
    return s.root


def galleon(p, w):
    s = Drawing(p,'galleon',w,path(
        (66,1252),(78,1243),(86,1226),(102,1216),(81,1189,90,1144,99,1121),
        (117,1119),(141,1125),(149,1100),(170,1105),(177,1078),(212,1079),
        (209,1057),(222,1034),(226,1013),(245,1010),(253,1031),(266,1052),
        (271,1065),(302,1069),(307,1103),(301,1125),(312,1122),(315,1090),
        (338,1081),(382,1100),(388,1130),(397,1149),(427,1196),(428,1210),
        (406,1224),(388,1296),(361,1344),(324,1380,155,1380,115,1347),
        (89,1324),(66,1252)))
    a,l,d = s.patch, s.line, s.dot
    a(BROWN,(85,1242),(102,1211,148,1222,175,1233),(200,1250),(263,1244),
      (294,1211),(384,1206),(394,1227),(340,1300),(157,1308))
    a('#A3582A',(101,1237),(174,1250),(274,1254),(312,1231),(364,1226),
      (342,1255),(238,1296),(145,1286))
    for x,top,bottom,dx in ((162,1112,1254,-19),(239,1020,1266,-10),(328,1096,1243,-14)):
        l('#422426',13,(x,top),(x+dx,bottom))
        l('#B46831',5,(x-2,top),(x+dx-2,bottom))
        d(BROWN,x,top+14,10,8)
        d(GOLD,x,top+12,7,4.5)
        l(BROWN,3,(x,top+13),(x+51,top+54),(x+dx,bottom))
    a('#BE3822',(330,1098),(346,1089,356,1115,376,1104),(367,1117),
      (376,1127),(352,1135,349,1109,329,1120))
    a('#E25828',(241,1025),(250,1052),(263,1057),(252,1063),(241,1051))
    for i in range(3):
        l(BROWN,2.7,(159,1141),(115+i*13,1236))
    l(BROWN,6,(372,1235),(414,1198))
    a('#DB9A58',(376,1140),(409,1198),(387,1190),(365,1178))
    for x,y,w0,h0 in [(180,1089,115,84),(171,1169,124,85),(110,1135,82,81),(318,1146,60,72)]:
        a(BROWN,(x,y),(x+w0,y+12),(x+w0-23,y+28,x+w0-14,y+h0-16,x+w0,y+h0+10),
          (x+w0*.59,y+h0-4,x+w0*.35,y+h0-7,x,y+h0),(x-24,y+h0-12,x-16,y+25,x,y))
        a('#DE9852',(x+1,y+4),(x+w0-7,y+15),(x+w0-26,y+37,x+w0-19,y+h0-20,x+w0-8,y+h0+3),
          (x+w0*.57,y+h0-12,x+w0*.32,y+h0-9,x+2,y+h0-5),(x-10,y+h0-13,x-16,y+23,x+1,y+4))
        a('#FFE8B2',(x+1,y+5),(x+w0-8,y+16),(x+w0-25,y+26,x+w0-24,y+h0-17,x+w0-12,y+h0-5),
          (x+w0*.64,y+h0-18,x+w0*.22,y+h0-21,x,y+h0-11),(x-17,y+h0-22,x-10,y+20,x+1,y+5))
        l('#BD8042',2,(x+w0*.5,y+10),(x+w0*.5-9,y+28,x+w0*.5-10,y+47,x+w0*.5-3,y+h0-9))
        l('#FFF8DD',7,(x+9,y+14),(x-1,y+29,x,y+52,x+6,y+h0-22))
        l(BROWN,9,(x-4,y-1),(x+w0+3,y+12))
        l(GOLD,3,(x-4,y-3),(x+w0+3,y+10))
    s.flush('Rigging and square sails')
    a(BROWN,(75,1251),(88,1244),(149,1261),(176,1266),(191,1281),
      (276,1278),(291,1255),(365,1233),(391,1216),(402,1215),(379,1282),(353,1333),
      (315,1362,174,1373,122,1336),(98,1310))
    a('#995327',(108,1301),(245,1347),(368,1302),(340,1334),(273,1358,165,1356,128,1332))
    a(INK,(91,1263),(168,1293,302,1304,387,1253),(373,1299),(333,1327,188,1347,115,1310))
    l('#265664',8,(120,1299),(193,1332,307,1324,370,1285))
    l(GOLD,5,(89,1261),(167,1304,311,1305,386,1256))
    l(OCHRE,5,(114,1310),(179,1342,314,1334,370,1299))
    l(GOLD,6,(87,1246),(162,1264),(183,1283),(272,1283),(298,1255),(388,1225))
    for x,y in [(122,1264),(143,1269),(160,1276),(314,1261),(335,1255),(353,1248),(372,1241)]:
        d(GOLD,x,y,8,9);d(INK,x,y,4,6)
    for x,y in [(163,1301),(190,1306),(217,1309),(244,1309),(271,1306),(299,1303),(327,1295)]:
        d(GOLD,x,y,8.5,10);d('#081E2D',x,y,5,6)
    l('#D88942',3,(136,1331),(194,1359,315,1340,345,1320))
    s.flush('Ocean enamel and brass gunports')
    return s.root


def sticker(parent, kind, width):
    """Return one independent die cut. Local +Z is the face normal."""
    return {'canoe':canoe, 'yacht':yacht, 'galleon':galleon}[kind](parent, width)
