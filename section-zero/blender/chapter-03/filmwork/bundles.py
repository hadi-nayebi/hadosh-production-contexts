"""Native cross sections transported along the editable word map.

All authoring coordinates are the atlas's (+boat, up, observer) axes.
The nine colored bundles share the same survey origin. A word owns one
spline all the way from the root into its linked cone, in both directions.
"""
import json
from pathlib import Path
from math import sqrt, pi, sin, cos
from collections import defaultdict
import numpy as np

DATA = json.loads(Path(__file__).with_name("word_paths.json").read_text())
N = DATA["nodes"]
FAMILY = "neighborhood:nouns/idea/invention/boat"
G = "grammar:nouns"
TINT = dict(nouns="#ffbd69", verbs="#64d7ff", adjectives="#69e7c0",
            adverbs="#b59cf5", pronouns="#f88ca8", determiners="#9be6ae",
            prepositions="#71b6ff", conjunctions="#f39b76", interjections="#ffe184")
# The selected close-up projection is reversible. 1.0 restores the old 8.8°.
PAIR_SCALE = .49
THICKNESS = .0046
SPACING = .052
STEPS = 28

def unit(a):
    return a / np.linalg.norm(a)

def local(key):
    p = np.array(N[key]["xyz"])
    if key in ("word:canoe", "word:kayak"):
        midpoint = (np.array(N["word:canoe"]["xyz"])+N["word:kayak"]["xyz"])*.5
        p = np.linalg.norm(p)*unit(midpoint + PAIR_SCALE*(p-midpoint))
    return p

def basis():
    from mathutils import Vector, Matrix
    import space09 as s
    x = (Vector(s.E["active"]["boat"]["tip"])-s.O).normalized()
    y = Vector((-.673408,.078320,.735111))
    z = x.cross(y).normalized()
    return Matrix((x,z.cross(x),z)).transposed()

def world(p):
    import space09 as s
    from mathutils import Vector
    return s.O + basis() @ Vector(p)

def node(key):
    return world(local(key))

def route(word):
    key = "word:" + word
    path = [key]
    # The original semantic parent of boat is invention. Its physical
    # strand passes through the fleet waypoint on that edge.
    if word == "boat":
        path.append(FAMILY)
    while path[-1] != "origin":
        path.append(N[path[-1]]["parent"])
    return tuple(reversed(path))

def ease(t):
    u = np.clip(t, 0, 1)
    return u*u*(3-2*u)

def spine(a, b, key, t):
    if N[key]["parent"] == "origin":
        return t*b
    if "control" in N[key]:
        h, k = np.array(N[key]["control"])
        # Keep the authored local reversals, but ease on to each fork
        # on the radial tangent of the common incoming branch.
        start = a + unit(a)*np.linalg.norm(h-a)
        h = start + (h-start)*ease(t/.26)
        k = b-unit(b)*np.linalg.norm(k-N[key]["xyz"])
        return (1-t)**3*a + 3*t*(1-t)**2*h + 3*t*t*(1-t)*k + t**3*b
    u, v = unit(a), unit(b)
    angle = np.arccos(np.clip(u@v,-1.,1.))
    s = ease(t)
    d = (np.sin((1-s)*angle)*u+np.sin(s*angle)*v)/sin(angle)
    return d*((1-t)*np.linalg.norm(a)+t*np.linalg.norm(b))

def transport(pts, first):
    """Parallel transport. Both sides of a fork share the radial tangent."""
    tangents = np.gradient(pts, axis=0)
    tangents[0] = pts[0] if np.linalg.norm(pts[0]) > 0 else pts[-1]
    tangents[-1] = pts[-1]
    tangents /= np.linalg.norm(tangents, axis=1, keepdims=True)
    u = unit(np.cross(tangents[0],[0,0,1])) if first is None else first
    frames = [u]
    for x,y in zip(tangents,tangents[1:]):
        u = unit(u-(x+y)*(u@y)/(1+x@y))
        frames.append(u)
    return np.stack([frames, np.cross(tangents,frames)],axis=1)

def geometry():
    paths = {w:route(w) for w in DATA["words"]}
    members = defaultdict(list)
    for w,path in paths.items():
        for key in path[1:]:
            members[key].append(w)
    assert len(paths)==500 and all(len(members[k])==n for k,n in DATA["classes"].items())
    # A fixed packing address per word and fork, never dependent on visibility.
    slots = {}
    for key,words in members.items():
        for i,w in enumerate(sorted(words,key=lambda w:N["word:"+w]["address"])):
            a = i*pi*(3-sqrt(5))
            r = SPACING*sqrt(i)
            slots[key,w] = np.array([r*cos(a),r*sin(a)])
    edges = {}
    t = np.linspace(0.,1.,STEPS+1)[:,None]
    u = ease(t)
    for w,path in paths.items():
        points,slide = [],[]
        prev = None
        for left,right in zip(path,path[1:]):
            if right not in edges:
                ctr = spine(local(left),local(right),right,t)
                edges[right] = ctr, transport(ctr,prev)
            ctr,frame = edges[right]
            prev = frame[-1,0]
            at = slots.get((left,w), np.zeros(2))
            end = slots[right,w]
            weight = ease(t/.61) if left=="origin" else u
            coords = at+(end-at)*weight
            pts = ctr+np.einsum("ij,ijk->ik",coords,frame)
            move = u if right==G else 1-u if left==G else 0*u
            keep = 0 if left=="origin" else 1
            points.extend(pts[keep:])
            slide.extend(move[keep:])
        # Preserve an exact common tangent at each physical fork after
        # sampling. The neighboring points also share its key displacement.
        for i in range(len(path)-2,0,-1):
            j = i * STEPS
            axis = unit(local(path[i]))
            for k in (j+1,j-1):
                loc = points[j] + .022 * (k-j) * axis
                idx = j+(k>j)
                points.insert(idx,loc)
                slide.insert(idx,slide[j])
        # Seat the last part of the tube inside the cone. Keep one exact
        # endpoint on the map and point every linked head outwards.
        tip = points[-1]
        dz = unit(tip)
        scale = .134 if w in ("canoe","kayak","boat") else .083
        height = .792*scale
        while np.linalg.norm(points[-2]-tip) < .94*height:
            del points[-2],slide[-2]
        points[-1] = tip-.84*height*dz
        yield w,path,np.array(points),np.array(slide),tip,scale

def build(start, end, unfold=0):
    """One native rig. Inclusive chapter frames. No index marker dependency."""
    from mathutils import Vector
    import space09 as s
    if not 1 < start < end or not 0 <= unfold < end-start:
        raise ValueError("Invalid chapter interval for word routes")
    parent = s.obj("Word Sphere | Common origin", None, "57 • Continuous word map", s.hub)
    parent.rotation_quaternion = basis().to_quaternion()
    parent["word_count"] = 500
    parent["pair_scale"] = PAIR_SCALE
    parent["survey_hash"] = DATA["sources"]["R5-Word-Sphere.json"]
    paths,heads = {},{}
    approach = np.array([4.68,0,0])-local(G)
    def sec(f):
        return (f-1)/30.
    fade = min(18,(end-start)//2)
    def show(o,alpha):
        s.vis(o,[(sec(start),sec(end+1))])
        s.opacity(o, [(sec(start),0.),(sec(start+fade),alpha),
                      (sec(end-fade),alpha),(sec(end),alpha)])
    for word,route_ids,points,slide,tip,scale in geometry():
        role = route_ids[1].split(":")[1]
        hero = word in ("canoe","kayak","boat")
        tracer = N[route_ids[-1]]["address"] % 13 == 0
        group = "58 • Strands • "+role
        color = s.color(TINT[role], .88 if tracer else .57)
        radius = THICKNESS*(1.28 if tracer else 1.)
        alpha = .90 if tracer else .70
        if hero:
            color = s.color(dict(boat="#fff6d9",canoe="#ffca72",kayak="#73e9d5")[word],1.04)
            radius = .011 if word=="canoe" else .008
            alpha = 1.
        obj = s.arc("Strand | "+word,group,parent,points,color,radius)
        obj.data.bevel_resolution = 0
        obj["word_id"] = route_ids[-1]
        obj["physical_route"] = " > ".join(route_ids)
        obj["address"] = N[route_ids[-1]]["address"]
        if unfold and role=="nouns":
            obj.shape_key_add(name="Collected map", from_mix=False)
            flat = obj.shape_key_add(name="Approach along boat", from_mix=False)
            for pt,loc in zip(flat.data,points+slide*approach):
                pt.co = loc
            flat.value = 1.
            flat.keyframe_insert(data_path="value",frame=start)
            flat.value = 0.
            flat.keyframe_insert(data_path="value",frame=start+unfold)
        v = Vector(tip).normalized()
        h,r = .792*scale,.271*scale
        head = s.item("Leaf | "+word, "Shared head", group, parent, Vector(tip)-v*h, color)
        s.quat(head,v)
        head.scale = (r,r,h)
        head["word_id"] = route_ids[-1]
        show(obj,alpha)
        show(head,alpha if hero else alpha*.83)
        # Let the canoe stand apart when its definition reappears.
        for part,weight in ((obj,alpha),(head,alpha if hero else alpha*.83)):
            for f,ratio in [(6130,1),(6260,1 if hero else .35),(6390,1 if word=='canoe' else .20 if word=='kayak' else .12),(6520,.70 if word=='canoe' else .06),(end,.70 if word=='canoe' else .06)]:
                if start<f<=end:
                    part.color[3]=ratio*weight;part.keyframe_insert(data_path='color',index=3,frame=f)
        paths[word],heads[word] = obj,head
    return dict(root=parent, paths=paths, heads=heads, point=node)
