"""Independent measurements of the reopened Unit 6 scene, using its local entrance record."""
import math, hashlib, json
from pathlib import Path
from mathutils import Vector as V


class Audit:
    def __init__(self, scene, spec, entrance, grids, check, report):
        self.sc, self.o, self.s, self.e = scene, scene.objects, spec, entrance
        self.check, self.report = check, report
        self.data = report['unit6'] = dict(camera_distance={}, copy={}, reel_motion=[0, 0, 0])
        self.O = V(spec['origin'])
        self.D = V(spec['direction']).normalized()
        self.H = V(spec['house_direction']).normalized()
        self.F = self.O - self.D * spec['distance']
        self.knots = {f:(x,y,r) for f,x,y,r in spec['copy']}
        self.reels = []
        self.previous = [0., 0., 0.]
        self.radius = self.length = None
        for i in range(3):
            prefix = 'Drum %d ' % (i+1)
            words = sorted((o for o in self.o if o.name.startswith(prefix+'engraved ')),
                           key=lambda o:int(o.name.split()[3]))
            self.reels.append((self.o[prefix+'reel'], words))
        assert len(grids)==3 and len(entrance['grids'])==1
        self.guide=next(g for g in grids if g.parent.get('stabilized_common_grid'))
        assert self.guide.parent.parent==self.o['Hub | common']
        assert entrance['frame']==3156
        self.grid = next(g for g in grids if g.parent==self.o['Hub | local'])
        self.house_grid=next(g for g in grids if g.parent==self.o['Hub | house map'])
        assert self.house_grid.parent['planar_house_map'] and not spec['house_grid']['z_axis']
        assert self.grid.parent == self.o['Hub | local']
        assert len(entrance['tips']) == len(spec['fleet']) == 13

    def point(self, key):
        return self.o[key].matrix_world.translation

    def opening(self):
        cam, e = self.sc.camera, self.e
        for key, obj, matrix in [('camera',cam,e['camera']), ('local',self.o['Hub | local'],e['local']),
                                 ('common',self.o['Hub | common'],e['distant']),
                                 ('grid',self.grid,next(iter(e['grids'].values())))]:
            self.check('entrance '+key, max(abs(obj.matrix_world[i][j]-matrix[i][j])
                       for i in range(4) for j in range(4)), 1, 2.5e-5)
        for key in ('lens','sensor_width'):
            self.check('entrance '+key,abs(getattr(cam.data,key)-e[key]),1,1e-5)
        for key, xyz in e['tips'].items():
            self.check('entrance tips',(self.point('Tip | '+key)-V(xyz)).length,1,1e-5)

    def projected(self, p):
        camera=self.sc.camera
        q=camera.matrix_world.inverted()@p
        assert q.z<0
        k=-1280*camera.data.lens/(q.z*camera.data.sensor_width)
        return V((640-1280*camera.data.shift_x+k*q.x,360+1280*camera.data.shift_y-k*q.y))

    def selectors(self, f):
        moving = 0
        for i, ((a,b),(reel,words)) in enumerate(zip(self.s['drums']['roll'], self.reels)):
            if 505<=f<=940:
                point=self.point('Axis end | '+self.s['drums']['map_axis'][i])
                shaft=self.projected(point)
                plate=self.projected(reel.parent.matrix_world.translation)
                self.check('axis to selector horizontal gap',abs(shaft.x-plate.x),f,3.)
                self.check('axis to selector vertical spacing',abs(shaft.y-plate.y-62),f,9.)
                self.check('missing selector axis',int(self.o['Landed axis | '+self.s['drums']['map_axis'][i]].hide_render),f,0)
            rot = reel.rotation_euler.x
            change = rot-self.previous[i]
            self.previous[i] = rot
            if abs(change)>1e-6:
                moving += 1
                self.data['reel_motion'][i] += 1
                self.check('reel off cue or reversed',int(not (a<f<=b and change>0)),f,0)
            if f<=a or f>=b:
                expected = 0. if f<=a else (len(words)-1)*math.tau/14
                self.check('reel rest',abs(rot-expected),f,1e-5)
                if 165<=f<=990:
                    label = words[0 if f<=a else -1]
                    target = (('SIZE','AGE','SPEED') if f<=a else ('PRICE','CAPACITY','TIME ABOARD'))[i]
                    actual = ' '.join(label.data.body.upper().split())
                    self.check('selector label',int(actual!=target or label.hide_render or label.color[3]<.95),f,0)
        self.check('overlapping reels',max(0,moving-1),f,0)
        if f<=865 or f==1317:
            for key in self.s['fleet']:
                tip = self.point('Tip | '+key)
                for i,(a,b) in enumerate(self.s['drums']['roll']):
                    if f<=a+9 or f>=b+5:
                        target = (self.e['tips'] if f<=a+9 else self.s['chosen_tips'])[key][i]
                        self.check('inactive boat coordinate',abs(tip[i]-target),f,1e-5)

    def arrow(self, name, tail, tip, f):
        sh, hd = self.o[name+' • shaft'], self.o[name+' • head']
        self.check(name+' visibility',int(sh.hide_render!=hd.hide_render),f,0)
        if sh.hide_render:
            return
        a,b = sh.matrix_world,hd.matrix_world
        self.check(name+' endpoints',max((a.translation-tail).length, (b.translation-tip).length,
                   (a@V((0,0,1))-b@V((0,0,-1))).length),f,2.5e-5)
        self.report['tested_shafts'] += 1

    def frame(self, f):
        if f==1:
            self.opening()
        self.check('boat grid visibility',int(self.grid.hide_render!=(f>self.grid['window'][1])),f,0)
        if f==580:
            self.fixed = self.sc.camera.matrix_world.copy()
        if 580<=f<=1010 or 1262<=f<=1317:
            self.check('fixed framing',(self.projected(self.O)-V((640.,407.))).length,f,.05)
            self.check('selector camera shift',max(abs(a-b) for x,y in zip(self.sc.camera.matrix_world,self.fixed) for a,b in zip(x,y)),f,1e-5)
            self.check('selector lens shift',abs(self.sc.camera.data.lens-35),f,1e-5)
        if f<=1340:
            self.selectors(f)
            self.group_view(f)
        if 2065<=f<=2252:
            self.approach(f)
        if 864<=f<=2065:
            for name in self.s['fleet']:
                tip=self.point('Tip | '+name)
                line=self.o['Shaft | '+name]
                self.check('stable boat tips',(tip-V(self.s['chosen_tips'][name])).length,f,1e-5)
                self.check('complete fleet',int(line.hide_render or line.color[3]<.1),f,0)
                if f>=1338:
                    self.check('all tails at common origin',(line.matrix_world.translation-self.F).length,f,1e-5)
                    self.check('fleet angle degrees',math.degrees((tip-self.F).angle(self.D)),f,5.)
        guide=self.guide
        self.check('common guide anchored',(guide.matrix_world.translation-self.F).length,f,1.e-5)
        if 1892<=f<=2065:
            self.check('guide in world XY',max(abs(guide.parent.matrix_world[i][j]-(i==j)) for i in range(3) for j in range(3)),f,1.e-5)
        if 1702<=f<=guide['window'][1]:
            cam=self.sc.camera
            local=cam.matrix_world.inverted()@guide.matrix_world
            R=local.to_3x3().normalized()
            extent=cam.data.lens*local.col[0].xyz.length/(-local.translation.z)
            if f==1702:self.reference=R,extent
            ref,start=self.reference
            self.check('stable grid orientation',max(abs(R[i][j]-ref[i][j]) for i in range(3) for j in range(3)),f,.0002)
            self.check('stable grid size',abs(extent/start-1),f,.0005)
        if 2065<=f<=2252:
            a=0 if guide.hide_render else guide['grid_alpha']
            b=0 if self.house_grid.hide_render else self.house_grid['grid_alpha']
            # Two different origins must never project competing axis sets.
            first=self.s['house_grid']['window'][0]
            self.check('overlapping grid exposures',int(not guide.hide_render and not self.house_grid.hide_render),f,0)
            if not first-10<=f<=first+16:
                self.check('grid gap outside handoff',int(a+b<.025),f,0)
            else:
                lead=self.o['House mean • head']
                self.check('unbroken gold lead',int(lead.hide_render or lead.color[3]<.72),f,0)
            if not self.house_grid.hide_render:
                axis=self.projected(self.house_grid.matrix_world.translation)
                self.check('house axis registration px',(axis-self.projected(self.point('Tip | copy'))).length,f,.05)
            view=self.sc.camera.matrix_world.col[2].xyz.normalized()
            if f>2065:
                self.check('house turn degrees per frame',math.degrees(view.angle(self.previous_aim)),f,1.30)
            self.previous_aim=view
            if f in (2065,2071,2141,2196,2216,2236,2252):
                self.data.setdefault('grid_alpha',{})[f]=[a,b]
            sep=(self.projected(self.point('Tip | copy'))-self.projected(self.F)).length
            if self.radius is not None:
                self.check('house approach reversal',max(0.,sep-self.radius),f,.2)
            self.radius=sep
            if f in (2065,2120,2180,2252):
                self.data['camera_distance'][f]=sep
            for point in (self.point('Tip | copy'),self.F):
                x,y=self.projected(point)
                self.check('approach margin',max(0.,46-x,x-1234,28-y,y-684),f,0)
        self.arrow('Mean',self.F,self.O,f)
        original=self.point('Tip | houseboat')
        if f>=1444:
            self.arrow('Step • original',self.O,original,f)
        if 1338<=f<=1892:
            loc,hub=self.projected(self.O),self.projected(self.F)
            line=loc-hub
            gap=line.length
            if gap>20:
                self.check('boatness bearing drift',abs(math.degrees(math.atan2(-line.y,line.x))-19.34),f,.15)
            if f>1338:
                last,near,far=self.prev_view
                self.check('reveal reversal',max(0.,last-gap,hub.x-far.x,far.y-hub.y,near.x-loc.x,near.y-loc.y),f,.04)
                self.check('reveal speed px per frame',gap-last,f,1.8)
                if f>1339:
                    self.check('reveal acceleration',abs(gap-last-self.dg),f,.06)
                self.dg=gap-last
            self.prev_view=gap,loc,hub
            if f in (1351,1396,1441,1481,1561,1651,1686,1716,1743,1816,1892):
                self.data.setdefault('reveal',{})[f]=dict(length=gap,boatness=list(loc),common=list(hub))
            if f>=1441:
                for k in ('Mean • shaft','Mean • head'):
                    self.check('boatness visible at step '+k,int(self.o[k].hide_render or self.o[k].color[3]<.98),f,0)
            if f==1481:
                self.check('boatness before travel',max(0.,100.-gap),f,0.)
        if 1338<=f<=1651:
            for k in ('Destination | common','Common origin','House mean • shaft'):
                self.check('premature reveal '+k,int(not self.o[k].hide_render),f,0)
            self.check('premature common grid',int(not self.guide.hide_render),f,0)
        if 1478<=f<=1651:
            delta=self.projected(original)-self.projected(self.O)
            self.check('legible difference',max(0.,150-delta.length),f,0)
            self.check('visible step during question',int(self.o['Step • original • shaft'].hide_render or self.o['Step • original • shaft'].color[3]<.98),f,0)
            if f in (1481,1561,1651):
                self.data.setdefault('local_step_px',{})[f]=delta.length
            self.data['houseboat_step_pixels']=delta.length
        if 1892<=f<=2065:
            rays=[self.projected(self.point('Tip | '+key))-self.projected(self.F) for key in self.s['fleet']]
            angles=[math.degrees(math.atan2(-v.y,v.x)) for v in rays]
            spread=max(angles)-min(angles)
            self.check('fleet fan degrees',spread,f,10.)
            self.check('collapsed fleet',max(0.,5.-spread),f,0.)
            if f in (1892,1961,2056):self.data.setdefault('fan_degrees',{})[f]=spread
        if 1706<=f<=2045:
            point=self.o['Destination | common']
            self.check('actual common marker',(point.matrix_world.translation-self.F).length,f,1e-5)
            self.check('common marker on approach',int(point.hide_render or point.color[3]<.95),f,0)
        if f<min(self.knots):
            return
        tail, tip = self.point('Tail | copy'), self.point('Tip | copy')
        self.arrow('House mean',tail,tip,f)
        self.check('copy tail leaves boatness',(tail-self.O).cross(self.D).length,f,1e-5)
        if 1686<=f<=1892:
            x,y=self.projected(self.F)
            self.check('destination visible',max(0.,55-x,x-1225,35-y,y-662),f,0)
            if 1706<=f<=1844:
                self.check('destination marker',int(self.o['Destination | common'].hide_render),f,0)
            if 1718<=f<=1892:
                self.check('common origin text',int(self.o['Common origin'].hide_render),f,0)
        if f in (1716,1754,1826,1892):
            self.data.setdefault('return_progress',{})[f]=(tail-self.O).length/self.s['distance']
        if 1651<=f<=2065:
            a,b,c,d=[self.projected(v) for v in (self.O,original,tail,tip)]
            if f<=1892:
                spread=(a-self.projected(self.F)).length
                travel=(tail-self.O).length/self.s['distance']
                if f==1651:
                    self.check('equal at copy cue',max((a-c).length,(b-d).length),f,.05)
                if f>=1656:
                    self.check('coincident camera and copy start',int(spread<.4 or travel<.00025 or self.o['House mean • shaft'].hide_render),f,0)
                if f==1686:
                    self.check('pullback on back',int(spread<160 or (a-c).length<9),f,0)
                if f==1716:
                    self.check('common origin during trip',int(spread<415 or travel>.25 or self.guide.hide_render),f,0)
                if f in (1651,1656,1666,1686,1706,1716,1743,1776,1816,1831,1892):
                    self.data.setdefault('camera_and_copy',{})[f]=dict(origin_gap_px=spread,travel=travel,
                        original_px=(a-b).length,copy_px=(c-d).length,tail_px=list(c),tip_px=list(d))
                if f>1651:
                    self.check('projected copy shrink',max(0.,self.last_projected-(d-c).length),f,.05)
                    self.check('projected return reversal',max(0.,c.x-self.last_x),f,.05)
                    self.check('growth speed px per frame',(d-c).length-self.last_projected,f,2.5)
                    self.check('step reversal',max(0.,self.last_y-c.y,d.y-self.last_tip),f,.05)
                self.last_y,self.last_tip=c.y,d.y
                self.last_projected=(d-c).length
                self.last_x=c.x
                for point in (a,b,c,d):
                    self.check('follow margin',max(0.,55-point.x,point.x-1225,32-point.y,point.y-675),f,0)
            self.check('original vs copy degrees',math.degrees((b-a).angle(d-c)),f,1.5)
            self.check('visible original',max(0.,21.-(b-a).length),f,0.)
            if f>=1892:
                axis=self.projected(self.F+V((0,0,.15)))-self.projected(self.F)
                z_gap=math.degrees(axis.angle(d-c))
                self.check('house clear of vertical',max(0.,12.-z_gap),f,0.)
                self.data['axis_gap_degrees']=z_gap
        if 1766<=f<=1834:
            # Identical world angles can look unrelated in perspective. Check what lands on screen.
            cam = self.sc.camera
            view = cam.matrix_world.inverted()
            def screen(p):
                q=view@p
                assert q.z<0
                return V((640-1280*cam.data.shift_x,360-1280*cam.data.shift_y))+q.xy*(-1280*cam.data.lens/(cam.data.sensor_width*q.z))
            a,b,c,d = [screen(t) for t in (self.O,original,tail,tip)]
            self.check('screen angle degrees',math.degrees((b-a).angle(d-c)),f,1.5)
            self.check('step too short',max(0.,12-(b-a).length),f,0.)
            self.check('copy too short',max(0.,190-(d-c).length),f,0.)
            for p in (a,b,c,d):
                self.check('comparison margin',max(0.,64-p.x,p.x-1216,36-p.y,p.y-684),f,0.)
            if f in (1766,1816,1830,1834):
                self.data.setdefault('comparison_px',{})[f] = [(b-a).length,(d-c).length]
        if 1892<=f<=2065:
            vcam=self.sc.camera.matrix_world.inverted()
            x,y=vcam@tail,vcam@tip
            axis=vcam@self.O
            boat=axis.xy/(-axis.z)-x.xy/(-x.z)
            house=y.xy/(-y.z)-x.xy/(-x.z)
            angle=math.degrees(boat.angle(house))
            self.check('projected separation error',abs(angle-60.),f,4.)
            self.data['projected_separation_degrees']=angle
            self.check('up and right',int(y.x/(-y.z)<=x.x/(-x.z) or y.y/(-y.z)<=x.y/(-x.z)),f,0)
        v = tip-tail
        self.check('copy direction',(v.normalized()-self.H).length,f,5e-5)
        if self.length is not None:
            self.check('copy shrink',max(0,self.length-v.length),f,2e-6)
        self.length = v.length
        if f in self.knots:
            x,y,r = self.knots[f]
            expected = self.O-self.D*x+V((1,1,2)).normalized()*y
            self.check('copy path',(tail-expected).length,f,1e-5)
            self.check('copy growth',(v-self.H*r).length,f,1e-5)
            self.data['copy'][f] = dict(travel=(tail-self.O).length,length=v.length)
            if f==min(self.knots):
                self.check('copy of original',(tip-original).length,f,1e-5)
            elif f<max(self.knots):
                self.check('growth during travel',int(v.length<=self.s['step'] or
                           (tail-self.O).length<1e-5 or (tail-self.F).length<1e-5),f,0)
        if f>=max(self.knots):
            self.check('landed copy',max((tail-self.F).length,abs(v.length-self.s['distance'])),f,1e-5)
        if f>=2085:
            self.houses(f,tip)

    def houses(self, f, mean):
        offsets = []
        right = self.house_grid.parent.matrix_world.col[0].xyz.normalized()
        plane=self.house_grid.matrix_world
        self.check('planar hub',(plane.translation-mean).length,f,1e-5)
        self.check('house normal',(plane.col[2].xyz.normalized()-self.H).length,f,1e-5)
        if f>=2252:
            cam=self.sc.camera.matrix_world
            self.check('house head-on',(cam.col[2].xyz-self.H).length,f,1e-5)
            self.check('era increases to the right',(cam.col[0].xyz-right).length,f,1e-5)
        up = self.H.cross(right).normalized()
        for i,(x,y) in enumerate(self.s['home_spread']):
            end = self.point('Tip | Home %02d'%i)
            self.arrow('House %02d'%i,self.F,end,f)
            self.check('house depth',abs((end-mean).dot(self.H)),f,1e-5)
            if f>=2236:
                offsets.append(end-mean)
                self.check('home placement',(end-mean-right*x-up*y).length,f,1e-5)
        if f>=2150:
            origin=self.projected(self.F)
            tips=[self.projected(self.point('Tip | Home %02d'%i)) for i in range(12)]
            tips.append(self.projected(mean))
            count=0
            for i in range(12):
                name='Home %02d | rim'%i
                o=self.o[name]
                if o.hide_render:continue
                count+=int(o.color[3]>=.98)
                # Include windows, chimneys, trim and depth lines in the envelope.
                parts=[self.box('Home %02d | '%i+suffix) for suffix in ['rim','line','detail','gold']]
                x0,x1,y0,y1=[op(col) for op,col in zip((min,max,min,max),zip(*parts))]
                self.check('word art in frame',max(0.,35-x0,x1-1245,24-y0,y1-696),f,0)
                if f<2216:
                    tips2=tips+[self.projected(self.O)]
                else:tips2=tips
                for j,tip in enumerate(tips2):
                    # Clip each projected shaft to the actual frame of the drawing.
                    low,high=0.,1.
                    for x,dx,a,b in [(origin.x,tip.x-origin.x,x0,x1),(origin.y,tip.y-origin.y,y0,y1)]:
                        if abs(dx)<1.e-7:
                            if x<a or x>b:high=low
                            continue
                        first,last=sorted([(a-x)/dx,(b-x)/dx])
                        low,high=max(low,first),min(high,last)
                    self.check('shaft crossing drawing',int(high>low),f,0)
            if f in (2157,2185,2220,2246,2346):
                self.data.setdefault('fully_lit_houses',{})[f]=count
            if f>=2185:self.check('recognizable cluster',int(count<8),f,0)
            if f>=2246:self.check('complete cluster',int(count!=12),f,0)
        if f==self.s['frames']:
            self.check('house centers overlap',(self.projected(mean)-self.projected(self.F)).length,f,.05)
            self.check('close pair',(offsets[0]-offsets[2]).length,f,.005)
            self.check('house plane visible',int(self.house_grid.hide_render),f,0)
            n = len(offsets)
            self.check('house vector mean',(sum(offsets,V())/n).length,f,1e-5)
            x = [v.dot(right) for v in offsets]
            y = [v.dot(up) for v in offsets]
            det = (sum(a*a for a in x)*sum(b*b for b in y)-sum(a*b for a,b in zip(x,y))**2)/(n*n)
            self.data['home_covariance_determinant'] = det
            self.verify_words(f)
            self.check('two dimensional spread',int(n!=12 or det<1e-10),f,0)

    def verify_words(self, f):
        # Test the rendered geometry and word identity. A correct hidden data
        # anchor would not catch a copied drawing, wrong word or offset cone.
        root=Path(__file__).resolve().parent
        spec=root/'unit6-build/spec'
        positions=json.loads((spec/'word-seats.json').read_text())
        entries=json.loads((spec/'house-examples.json').read_text())
        assert len(positions)==len(entries['rows'])==12
        bank=hashlib.sha256((root/'sources/dwellings05.blend').read_bytes()).hexdigest()
        self.check('word bank identity',int(self.sc['dwellings_source_sha256']!=bank),f,0)
        self.data['word_bank_sha256']=bank
        self.data['word_seats']=[]
        envelopes=[]
        for i,(seat,row) in enumerate(zip(positions,entries['rows'])):
            name='Home %02d'%i
            pivot=self.o[name+' | building']
            tip=self.o['Tip | '+name]
            cone=self.o['House %02d • head'%i]
            word=seat['word']
            assert pivot['word']==row['word']==tip['word']==word
            assert tip['era']==row['era'] and tip['size']==row['size']
            # The shared cap mesh ends in a 24-vertex ring of radius 0.002.
            # Its optical center is the centroid of that ring.
            front=max(v.co.z for v in cone.data.vertices)
            ring=[v.co for v in cone.data.vertices if abs(v.co.z-front)<1.e-6]
            assert len(ring)==24 and max(abs(v.xy.length-.002) for v in ring)<1.e-6
            apex=sum(ring,V())/len(ring)
            assert abs(apex.z)<1.e-6 and apex.xy.length<1.e-6
            p=self.projected(cone.matrix_world@apex)
            q=self.projected(pivot.matrix_world.translation)
            self.check('visible word tip error px',(p-V(seat['tip_px'])).length,f,.02)
            self.check('drawing base error px',(q-V(seat['drawing_base_px'])).length,f,.02)
            parts=[]
            for suffix in ['rim','line','detail','gold']:
                part=self.o[name+' | '+suffix]
                assert not part.hide_render and part.parent==pivot and part.color[3]>.999
                assert part['headword']==part.data['headword']==word
                assert part.data['stroke']==suffix and len(part.data.splines)>0
                parts.append(self.box(part.name))
            box=[op(col) for op,col in zip((min,max,min,max),zip(*parts))]
            for other in envelopes:
                x0,x1,y0,y1=other
                gap=max(box[0]-x1,x0-box[1],box[2]-y1,y0-box[3])
                self.check('word art separation deficit px',max(0.,12-gap),f,0)
            envelopes.append(box)
            self.data['word_seats'].append(dict(word=word,tip=list(p),base=list(q),bounds=box))
        projected=[V(s['tip']) for s in self.data['word_seats']]
        minimum=min((a-b).length for n,a in enumerate(projected)
                    for m,b in enumerate(projected[:n]) if (m,n)!=(0,2))
        self.check('nonpaired word spacing deficit px',max(0.,42-minimum),f,0)
        self.data['minimum_word_tip_spacing_px']=minimum

    def box(self, name):
        obj=self.o[name]
        points=[self.projected(obj.matrix_world@V(pt)) for pt in obj.bound_box]
        x,y=zip(*points)
        return min(x),max(x),min(y),max(y)

    def typography(self, name):
        face=self.o[name]
        # Only paired captions sit on one baseline. The two moving leader
        # labels retain their distinct attachment heights from the selector shot.
        if not name.startswith('Follow '):
            assert face.data.align_y=='TOP_BASELINE' and face.data.offset_y==0
        else:
            assert face.data.font==self.o['Follow houseboat'].data.font
        baseline=self.projected(face.matrix_world.translation)
        top=self.projected(face.matrix_world@V((0,face.data.size,0)))
        return (baseline-top).length,baseline.y

    def group_view(self, f):
        # Observe the actual projected em and baseline, including every mount.
        # Heights of whole words vary with descenders and ascenders.
        if 304<=f<=382:
            for kind,px,baseline in [('Role ',62,467),('ID ',41,589)]:
                for key in ('houseboat','cutter'):
                    name=kind+key
                    em,y=self.typography(name)
                    self.check('paired '+kind+'em error px',abs(em-px),f,.08)
                    self.check('paired '+kind+'baseline error px',abs(y-baseline),f,.08)
                    if f==310:self.data.setdefault('typography_px',{})[name]=dict(em=em,baseline=y)

        if 1080<=f<=1322:
            for name in ('Follow houseboat','Follow cutter'):
                em,y=self.typography(name)
                self.check('fleet leader type size error px',abs(em-44),f,.08)
        if 1065<=f<=1324:
            for key,cue,name in [('carrack',1084,'Use 0'),('kayak',1140,'Use 1'),
                                 ('cutter',1176,'Use 2'),('houseboat',1301,'Use 3'),('liner',1241,'Voyage')]:
                label=self.o[name]
                hull='Illustration | '+key+' '+str(cue)+' rim'
                if self.o[hull].hide_render or label.hide_render:continue
                hull_bottom=self.box(hull)[3]
                x0,x1,y0,y1=self.box(name)
                gap=y0-hull_bottom
                self.check('plate lettering clearance deficit px',max(0,9.-gap),f,0)
                self.check('plate text in frame',max(0.,56-x0,x1-1224,30-y0,y1-688),f,0)
                if f in (1201,1311) and name!='Use 3':
                    em,y=self.typography(name)
                    self.check('group em error px',abs(em-31),f,.08)
                if f in (1201,1311):
                    self.data.setdefault('caption_gap_px',{}).setdefault(f,{})[key]=gap
        if 1010<=f<=1262:
            def ease(v):
                v=min(1.,max(0.,v))
                return v**3*(10-15*v+6*v*v)
            u=ease((f-1010)/70)*ease((1262-f)/53)
            n=self.sc.camera.matrix_world.col[2].xyz.normalized()
            azi=math.degrees(math.atan2(n.x,-n.y))
            elev=math.degrees(math.asin(n.z))
            self.check('fleet camera azimuth',abs(azi-(-45-5*u)),f,.001)
            self.check('fleet camera elevation',abs(elev-(35.26438968+(13.5-35.26438968)*u)),f,.001)
            self.check('fleet camera distance',abs((self.sc.camera.matrix_world.translation-self.O).length-(.274-.039*u)),f,.00001)
            self.check('fleet camera registration',(self.projected(self.O)-V((640,407-52*u))).length,f,.05)
            self.check('fleet lens',abs(self.sc.camera.data.lens-35),f,1e-5)
            if 1080<=f<=1209:
                groups={}
                for key,names in self.s['groups'].items():
                    pts=[self.projected(self.point('Tip | '+name)) for name in names]
                    mean=sum(pts,V((0,0)))/len(pts)-self.projected(self.O)
                    groups[key]=math.degrees(math.atan2(mean.y,mean.x))
                self.check('transport and sport reflection mismatch degrees',
                           abs(groups['transport']+groups['sport']),f,3.)
                if f==1201:self.data['group_bearings_degrees']=groups

    def approach(self, f):
        # The gold house tip travels on a straight, eased path through the turn.
        house=self.projected(self.point('Tip | copy'))
        if f==2065:self.entry_house=house
        x=(f-2065)/187
        ideal=self.entry_house.lerp(V((640,360)),x*x*(3-2*x))
        self.check('house target drift px',(ideal-house).length,f,.03)
        origin=self.projected(self.F)
        if f<=2185:
            for name in ('Mean • shaft','Boatness'):
                o=self.o[name]
                self.check('boat reference through house reveal',int(o.hide_render or o.color[3]<.4),f,0)
        for name in ('Boatness','House'):
            if self.o[name].hide_render:continue
            a,b,c,d=self.box(name)
            self.check('approach label margins',max(0.,42-a,b-1238,28-c,d-688),f,0)
            if name=='Boatness':
                for k in [None]+list(self.s['fleet']):
                    if k and self.o['Shaft | '+k].hide_render:continue
                    tip=self.projected(self.point('Tip | '+k) if k else self.O)
                    if tip.x<a-6:continue
                    v=tip-origin
                    across=[origin.y+v.y*(z-origin.x)/v.x for z in (a-6,min(b+6,tip.x))]
                    gap=max(c-max(across),min(across)-d)
                    self.check('boatness text versus fleet clearance deficit px',max(0.,6.-gap),f,0)
            elif f>=2100:
                tips=[self.projected(self.point('Tip | Home %02d'%i)) for i in range(12)]
                self.check('house label clearance deficit px',max(0,b+10-min(z.x for z in tips)),f,0)
