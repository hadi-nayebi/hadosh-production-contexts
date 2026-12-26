"""B055. A true 3D mean and one fixed word study, timed against the speech stem."""
import stage as s
from stage import F,line,depth,label,card,inkline,tw,fontshape,mix,clamp,band,ramp,pulse

PLAN=s.read(s.R/'motion-plan.json')
CUES=PLAN['B055']['speech_cues']
MIDDLE,AVERAGE=CUES['middle'],CUES['average']
RETURN=(PLAN['B056']['first_frame']-1)/30
COINAGE=CUES['name']
TITLE=(640,237)
CREAM='FFF0C8'
GOLD='FFCA73'
MINT='83E7D6'

def _example(t,at,ending,x,root):
    # Equal baselines and point sizes on both sides of the title. A single
    # uninterrupted word with a contrasting ending, never a hyphen or divider.
    a=band(t,at-.24,at+.46,CUES['noun']+.27,CUES['noun']+1.10)
    if a<.001:
        return
    y=TITLE[1]+21
    em=41*fontshape(root,'roman')[2]
    end_h=em/fontshape('ness','roman')[2]
    w0,w1=tw(root,41,'roman'),tw('ness',end_h,'roman')
    label('Root | '+root,root,'roman',x-w1*.5-1.5,y-20.5,41,CREAM,a)
    ink=a*ramp(t,ending-.36,ending+.24)
    label('Suffix | '+root,'ness','roman',x+w0*.5+1.5,y-end_h*.5,end_h,MINT,ink,.12)

def study(t):
    alpha=band(t,COINAGE-.49,COINAGE-.017,RETURN-.17,RETURN+.29)
    if alpha<.001:
        return
    s.layer='10  /  Word study'
    x,y=TITLE
    # The final beat emphasizes the whole word once, without introducing another question.
    held=.75*pulse(t,CUES['understood']+.18,1.00)
    # The whole word is one editable ink object with a fixed camera-space pose.
    card('Keystone | amber edge',x,y,366,103,16,mix('ECB563','FFFFC6',held),alpha,.56,.954)
    card('Keystone | porcelain',x,y,358,95,12,mix(CREAM,'FFC660',held),alpha,.07,.93)
    label('Name • boatness','boatness','roman',x,y-3,51,'142835',clamp(1.20*alpha),0,.89)
    # Present the stem, then attach its ending at the spoken example.
    # No caption is needed because the word itself carries the comparison.
    a=band(t,CUES['suffix']-.48,CUES['suffix']+.21,CUES['boat']-.55,CUES['boat']+.07)
    if a:
        inkline('Ending | ness',644,y+32,644+144*ramp(t,CUES['suffix']-.46,CUES['suffix']+.26),y+32,4.6,'08776C',a,0,.88)
    _example(t,CUES['kind']-.09,CUES['kindness']+.10,241,'kind')
    _example(t,CUES['dark']-.11,CUES['darkness']+.10,1039,'dark')
    root=band(t,CUES['boat']-.39,CUES['boat']+.20,CUES['noun']+.65,CUES['noun']+1.34)
    if root:
        inkline('Root | boat',493,y+32,493+146*ramp(t,CUES['boat']-.39,CUES['boat']+.41),y+32,4.6,'C07125',root,0,.88)

def average(t,points,FAR,mean):
    """Advance along the real FAR-to-mean vector at an eased screen-space speed."""
    if t<MIDDLE:
        return
    s.layer='08  /  Mean • 13 boat vectors'
    progress=ramp(t,MIDDLE,AVERAGE+.125)
    opacity=ramp(t,MIDDLE,MIDDLE+.13)
    if opacity<=.001:
        return
    if len(points)!=13:
        raise ValueError('Expected thirteen vessel endpoints for the mean')
    z0,z1=depth(FAR),depth(mean)
    def along(k):
        return FAR.lerp(mean,k*z0/((1-k)*z1+k*z0))
    end=along(progress)
    # A fixed 3D arrowhead foreshortens naturally all the way to a disk.
    # The full length and the opacity of the arrow never shrink on return.
    head_length=min(.87,(end-FAR).length*.72)
    direction=(mean-FAR).normalized()
    foot=end-direction*head_length
    a=depth(foot)/F
    pulse_strength=.68*pulse(t,COINAGE,.58)+.52*pulse(t,AVERAGE+.21,.43)+.35*pulse(t,CUES['final_boat']+.16,.84)
    # A warm shaft stays distinguishable from its source directions. Its point
    # is the exact 3D average and never bobs, overshoots, or grows a second tip.
    # A narrow ink edge behind the arrow preserves the shaft against nearby vectors.
    def rear(p):
        return s.C+(p-s.C)*1.027
    line('Mean • shaft edge',rear(FAR),rear(foot),4.1*a,'0A1924',opacity,.0,flat=True)
    line('Mean • tip edge',rear(foot-direction*head_length*.065),rear(end+direction*head_length*.06),9.4*a,'0A1924',opacity,.0,'tip',True)
    line('Mean • shaft',FAR,foot+direction*head_length*.04,2.8*a,mix('FFBF52','FFDF93',pulse_strength),opacity,.72,flat=True)
    line('Mean • head',foot,end,8.1*a,mix('FFCD5F','FFEFAC',pulse_strength),opacity,.68,'tip',True)
    # The shared feature is named while the mean alone is highlighted.
    # The boatness title follows, leaving the final thought free of a second cue.
    start=CUES['stands']-.23
    finish=CUES['final_boat']+.57
    if start<t<finish:
        from direction import sheen
        sheen('mean',FAR,foot,2.8*a,'FFF5CE',-.2+1.42*ramp(t,start,finish),
              .26,band(t,start,start+.49,finish-.47,finish))
    study(t)
