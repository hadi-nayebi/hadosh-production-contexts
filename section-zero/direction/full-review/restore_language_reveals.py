"""Restore the shared-origin language camera path on the current speech clock."""
from pathlib import Path
import numpy as np

import approved_direction as edit
import focused_review as film

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / 'Section-Zero-Direction-Corrected-Full.mp4'
TARGET = ROOT / 'Section-Zero-Direction-Language-Restored.mp4'
START, STOP = 549.70, 580.07
ORIGIN = np.array([640., 360.])
ENGLISH_INTRO = np.array([942., 326.])
DISTANT_ORIGIN = np.array([332., 404.])

def restore(render, pr):
    from language_space import LANGUAGES, MAP, TARGET, family_labels
    from local_surface import surface
    from vector_art import GOLD, INK, MINT, arrow, blend, dot, ease, glow, mix, text
    import prior_scenes as dictionary

    # These are the projected language positions and local offsets from the
    # older computer-only cut. A single camera is applied to every branch.
    anchors = {name: np.array(MAP[name][0], float) for name in LANGUAGES}
    offsets = {name: np.array(MAP[name][1], float) for name in LANGUAGES}
    directions = np.array([TARGET[name] for name in pr.LAYOUT])
    colors = np.array([pr.COLORS[pr.LAYOUT[name][2]] for name in pr.LAYOUT])
    boat = list(pr.LAYOUT).index('boatness')

    # Reuse the final dictionary plate's geometry without leaving a baked
    # second copy of the boat arrow under the moving one.
    orig_result, orig_port = dictionary.result, dictionary.port
    try:
        dictionary.result = lambda *args, **kw: None
        dictionary.port = lambda *args, **kw: None
        empty_dictionary = dictionary.teaching_map.__wrapped__(False)
    finally:
        dictionary.result, dictionary.port = orig_result, orig_port

    def scalars(t):
        nest=ease(t,550.22,553.40)
        wide=ease(t,553.12,556.42)
        close=ease(t,558.16,561.33)*(1-ease(t,570.55,573.54))
        pan=ease(t,558.70,562.70)
        entry=ease(t,576.63,578.02)
        take=ease(t,577.62,579.35)
        return nest,wide,close,pan,entry,take

    def scene(t):
        nest,wide,close,pan,entry,take=scalars(t)
        anchor_english=blend(blend(ORIGIN,ENGLISH_INTRO,nest),anchors['English'],wide)
        common=blend(blend(ORIGIN,DISTANT_ORIGIN,nest),ORIGIN,wide)
        follow=blend(anchors['English'],anchors['Spanish'],.24+.36*pan)
        focus=blend(blend(ORIGIN,follow,close),anchors['English'],entry)
        zoom=(1+.99*close)*(1+.60*entry)
        def view(p):
            return ORIGIN+(np.asarray(p)-focus)*zoom

        graph=render.void.copy()
        apparent=1-ease(t,577.38,578.90)
        active_root=view(common)
        radius=49-37*nest
        margin=int(np.ceil(radius))+1
        if apparent>.004 and (active_root>=margin).all() and (active_root<[1280-margin,720-margin]).all():
            render.glow(graph,active_root,radius,apparent)
        elif apparent>.004:
            # Preserve the broad halo as its center passes the frame edge.
            glow(graph,active_root,radius,np.array([62,83,75]),apparent*.82)

        es_labels=[]
        english_root=english_tip=None
        for index,name in enumerate(LANGUAGES):
            key=name in ('English','Spanish')
            is_en=name=='English'
            if is_en:
                pivot=anchor_english
                grown=1.
                opened=1.
                scale=1-.87*nest
                branch=nested=ease(t,551.40,553.23)
                label_alpha=ease(t,552.36,553.00)
            else:
                delay=553.01+.145*(index-1)
                grown=ease(t,delay,delay+1.18)
                if grown<.004:
                    continue
                pivot=blend(common,anchors[name],grown)
                opened=ease(t,delay+.49,delay+1.39)
                scale=.13*opened
                branch=nested=1.
                label_alpha=ease(t,delay+.62,delay+1.59)
            near=(1 if key else 1-.57*close)
            tint=near
            center=view(pivot)
            # Branch, surface and local tips are projections of the same
            # points at every zoom level.
            tips=view(pivot+directions*scale)
            if branch*tint>.004:
                surface(graph,active_root,center,tips,(184,172,146),branch*tint*opened)
                if np.linalg.norm(center-active_root)>2:
                    render.arrow(graph,active_root,center,np.array([164,163,144])*branch*tint,2.6)
            fade_names=1-ease(t,574.86,575.52)
            selected=0.
            word='boat' if is_en else 'barco'
            if key:
                cue=558.34 if is_en else 560.51
                selected=ease(t,cue-.04,cue+.25)
            for k,(tip,color) in enumerate(zip(tips,colors)):
                if k==boat and key and selected>.004:
                    # The selected ray is drawn once below and keeps its
                    # identity when it leaves the atlas.
                    if is_en:
                        english_root,english_tip=center,tip
                    else:
                        strength=selected*tint
                        arrow(graph,center,tip,blend(color*.73,GOLD,selected)*tint,
                              1.6+zoom*.70*selected)
                        glow(graph,tip,18+zoom*4,GOLD,.13*strength)
                    continue
                tail=blend(active_root,center,nested) if is_en else center
                strength=tint*(1 if is_en else .67*opened)
                render.arrow(graph,tail,tip,color*strength,(4.5-2.8*nest) if is_en else (1.32*zoom))
            if nest>.96 and tint>.005:
                dot(graph,center,2.4*min(1.75,zoom),INK*.63*tint*opened)
            label_at=center+offsets[name]*(1-.29*close)
            if is_en and wide<1:
                label_at=blend(center+[0,-61],label_at,wide)
            # In the close shot the language name sits above its chart.
            if key:
                label_at=blend(label_at,center+[-23,-59 if is_en else -55],close)
            label_size=round(22+5*close*key)
            text(graph,name,*label_at,label_size,label_alpha*tint,INK)
            if key and selected>.004:
                wide_offset=np.array([48.,7. if is_en else 24.])
                close_offset=np.array([56.,-22.])
                word_at=tips[boat]+blend(wide_offset,close_offset,close)
                word_at[1]=max(word_at[1],label_at[1]+29.)
                es_labels.append((word,word_at,selected*fade_names*tint))
        if english_root is None:
            family_labels(graph,4,pr.COLORS,lambda q,a,b:1-ease(t,550.05,552.13))
            return graph
        for word,at,alpha in es_labels:
            text(graph,word,*at,round(22+10*close),alpha,GOLD)

        plate=ease(t,578.00,579.35)
        cleared=mix(render.void,graph,apparent)
        canvas=mix(cleared,empty_dictionary,plate)
        from_root=blend(english_root,pr.PRIOR_ROOT,take)
        from_tip=blend(english_tip,pr.PRIOR_TIP,take)
        if take<.999:
            line_width=blend(1.7+zoom*.75,4.9,take)
            english_ink=blend(colors[boat],GOLD,ease(t,558.30,558.60))
            arrow(canvas,from_root,from_tip,blend(english_ink,GOLD*.92,take),line_width)
            glow(canvas,from_tip,20,GOLD,.14*(1-take))
            dictionary.port(canvas,MINT,.78*take)
        else:
            dictionary.result(canvas,pr.PRIOR_TIP,GOLD,.999,.92,4.9)
            dictionary.port(canvas,MINT,.78)
        if t>=577.76:
            card=ease(t,577.76,579.80)
            name=ease(t,578.01,578.35)
            # The names clear on "without either name". Boat reappears
            # only when the next recorded sentence names it as the reference.
            pr.definition_card(canvas,1,0,0,show=card*name)
        glow(canvas,pr.PRIOR_TIP,38,GOLD,.21*ease(t,579.42,579.91))
        return canvas

    def at(frame,t):
        if not START<=t<STOP:
            return frame
        graphic=scene(t)
        # At the two edit points the projected rays already coincide.
        # The short blend matches only the established grade and typography.
        if t<550.04:
            return mix(frame,graphic,ease(t,START,550.04))
        if t>579.94:
            return mix(graphic,frame,ease(t,579.94,STOP))
        return graphic

    return at

if __name__=='__main__':
    render,priority=edit.load_computer()
    edit.MASTER,edit.TARGET=MASTER,TARGET
    edit.apply_patches([(START,STOP,lambda:restore(render,priority))],stem='restored-language')
