"""
Procedural western gorilla (Gorilla gorilla, equatorial Africa): an adult silverback
knuckle-walking on all fours.

This script also holds the great-ape body used by the other ape species scripts
(pan_paniscus, dryopithecus_fontani, oreopithecus_bambolii, gigantopithecus_blacki), which
import it and call run_ape() with their own proportions, head shape and colours:

  * body: one fused surface - a deep barrel chest, a pot belly, a rump lower than the
    shoulders (the back slopes down from the withers), a trapezius hump that rises into the
    back of the head, long thick nearly vertical arms on knuckle-walking hands (four curled
    fingers, the weight on the backs of the middle phalanges, a short thumb), short bent legs
    on flat plantigrade feet with a splayed, opposable big toe;
  * head: its own fine metaball surface in the units of a real head (metres; x right, -y
    forward, z up, origin between the ear canals): a braincase with an optional sagittal
    crest, a continuous brow torus over deep forward-facing orbits, a nose (flat, or the
    gorilla's raised ridge with big flared nostrils), a prognathic muzzle with long upper and
    lower lips, a wide mouth slit, cheeks, a chinless jaw and ears (big and round on Pan,
    small and close on Gorilla);
  * eyes set into the sockets (nh.eye), nails, and a shaggy coat displaced into the surface,
    with colour regions (silver saddle, auburn crown, bare face/hands/feet/chest).

Gorilla after Wikipedia, ADW, Smithsonian NZP and Commons photos (see
tools/dossiers/animals/gorilla_gorilla.md). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gorilla_gorilla.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/Gorilla.fbx (--female: GorillaFemale.fbx, the
species' femaleModel: smaller, no silver saddle, low crest)
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Euler, Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

META_K = 0.684     # visible semi-axis / (radius * size) of a lone ellipsoid metaball, stiffness 4
TH, TS, TL, TN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1)   # tags: hair, bare skin, lip, nostril

# A silverback (shoulder height 1.0 model unit = ~1.3 m).
GORILLA = dict(
    # ---- body (model units, shoulder height ~1)
    torso_len=1.0,      # withers -> rump, x 0.75
    chest=(0.26, 0.25, 0.28),   # chest ellipsoid radii (x, y, z)
    belly=(0.27, 0.30, 0.25),
    rump=(0.24, 0.17, 0.20),
    rump_z=0.64,        # top of the rump
    hump=1.0,           # trapezius / neck mass rising into the back of the head
    arm_r=0.105,        # upper-arm radius
    arm_x=0.24,         # shoulder joint offset from the midline
    leg_r=0.11,
    hand=1.25,          # hand / foot scale
    # ---- head (metres of the real head, scaled by hsc model units per metre)
    hsc=1.10,
    head_drop=0.0,      # lower the head (model units)
    crest=1.0,          # sagittal crest and temporal muscles (0 = round braincase)
    brow=1.0,           # brow-torus thickness
    muzzle=0.45,        # prognathism: 0 flat, 1 chimpanzee-long
    nose="gorilla",     # "gorilla" raised ridge and flared nostrils, or "flat"
    ear=0.55,           # ear size (1 = chimpanzee)
    jaw=1.0,            # jaw / cheek mass
    lips=0.8,           # lip fullness
    part=0.0,           # bonobo side-parted crown hair
    beard=0.0,          # cheek whiskers / beard
    # ---- colours (linear)
    fur=(0.035, 0.033, 0.032),
    fur_tip=(0.075, 0.068, 0.062),
    saddle=(0.40, 0.39, 0.37),     # silver back of an adult male, or None
    crown=(0.16, 0.07, 0.035),     # western lowland gorillas: auburn crown
    face=(0.022, 0.019, 0.019),
    face_dark=(0.018, 0.016, 0.016),
    lip=(0.040, 0.034, 0.034),
    iris=(0.32, 0.14, 0.04),
    nail=(0.06, 0.05, 0.05),
    chest_bare=0.8,     # bare (skin) chest of an adult male
    shag=1.0,
    eye=0.0100,         # eye radius (m of the real head) and how far it sits back in the socket
    eye_sink=-0.15,
    max_tris=10500,     # body
    head_tris=6500,
)


def _ramp(a, b, x):
    return nh.smoothstep(a, b, x)


# ---------------------------------------------------------------- metaballs

def metaball_mesh(elems, res, max_tris):
    """Polygonises metaball ellipsoids [(centre, semi-axes, rotation matrix|None, negative)]
    into one smooth bmesh, decimated to about max_tris."""
    import bpy
    md = bpy.data.metaballs.new("_head")
    md.resolution = md.render_resolution = res
    md.threshold = 0.6
    for c, ax, rot, neg in elems:
        e = md.elements.new(type="ELLIPSOID")
        r = max(ax) / META_K
        e.co = c
        e.radius = r
        e.size_x, e.size_y, e.size_z = (a / (META_K * r) for a in ax)
        e.stiffness = 4.0
        e.use_negative = neg
        if rot is not None:
            e.rotation = rot.to_quaternion()
    ob = bpy.data.objects.new("_head", md)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(md)
    mo = bpy.data.objects.new("_headm", me)
    bpy.context.scene.collection.objects.link(mo)
    sm = mo.modifiers.new("s", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 2
    dec = mo.modifiers.new("d", "DECIMATE")
    dec.ratio = min(1.0, max_tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    ev = mo.evaluated_get(dg)
    out.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bpy.data.objects.remove(mo)
    bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(out, faces=out.faces)
    return out


def tag_colours(bm, tags):
    """Copies the region tags of the proxy shells in `tags` (MeshBuilder) onto bm's vertices."""
    from mathutils.bvhtree import BVHTree
    src = tags.bm
    bmesh.ops.triangulate(src, faces=src.faces)
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    scol = tags.col
    col = bm.loops.layers.color.get("Col") or bm.loops.layers.color.new("Col")
    vc = {}
    for v in bm.verts:
        hit, _n, idx, _d = tree.find_nearest(v.co)
        if idx is None:
            vc[v] = (1, 0, 0)
            continue
        f = src.faces[idx]
        w = nh._barycentric(hit, *(l.vert.co for l in f.loops))
        vc[v] = tuple(sum(w[k] * f.loops[k][scol][i] for k in range(3)) for i in range(3))
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            c = vc[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)
    src.free()


# ---------------------------------------------------------------- head

def build_head(P, hc, neck_to):
    """The head as one metaball surface. Returns (bmesh with tags, local -> model map)."""
    k = P["hsc"]
    pitch = math.radians(P.get("head_pitch", 6))
    rp = Euler((pitch, 0, 0)).to_matrix()

    def hm(p):
        return hc + rp @ (Vector(p) * k)

    elems, tags = [], nh.MeshBuilder()

    def ell(c, ax, tag, rot=None, neg=False):
        R = rp @ rot if rot is not None else rp
        elems.append((hm(c), tuple(a * k for a in ax), R, neg))
        if tag is not None:
            bm = nh.ellipsoid((0, 0, 0), tuple(a * k for a in ax), subdivisions=2, rotation=R)
            for v in bm.verts:
                v.co += hm(c)
            tags.add(bm, tag)

    def pair(c, ax, tag, rot=None, neg=False):
        for sx in (-1, 1):
            r = None
            if rot is not None:
                r = Euler((rot[0], sx * rot[1], sx * rot[2])).to_matrix()
            ell((sx * c[0], c[1], c[2]), ax, tag, r, neg)

    cr, br, mz, jw, ea, lp = P["crest"], P["brow"], P["muzzle"], P["jaw"], P["ear"], P["lips"]
    m = 0.030 * mz          # extra forward reach of the muzzle
    # braincase: low, behind the brow; the crest raises a peaked crown in big males
    ell((0, 0.016, 0.040), (0.062, 0.070, 0.050), TH)
    ell((0, 0.060, 0.010), (0.054, 0.036, 0.046), TH)                       # occiput
    pair((0.050, -0.006, 0.012), (0.018, 0.036, 0.034), TH)                 # temples
    ell((0, -0.040, 0.050), (0.044, 0.028, 0.022), TH)                      # low frontal
    if cr > 0:
        ell((0, 0.030, 0.078 + 0.012 * cr), (0.024 + 0.012 * cr, 0.066, 0.026 + 0.022 * cr), TH)
        pair((0.030, 0.020, 0.070), (0.024, 0.058, 0.022 + 0.018 * cr), TH)   # temporalis
        ell((0, 0.080, 0.050), (0.040, 0.030, 0.034 * cr + 0.01), TH)          # nuchal crest bulk
    # brow torus: a continuous shelf over both orbits
    ell((0, -0.060, 0.036), (0.042 + 0.020 * br, 0.016 + 0.010 * br, 0.008 + 0.011 * br), TS)
    pair((0.026, -0.064 - 0.004 * br, 0.033), (0.018 + 0.008 * br, 0.012 + 0.010 * br, 0.008 + 0.010 * br), TS)
    # mid face under the brow, cheekbones
    ell((0, -0.058, -0.004), (0.050, 0.026, 0.036), TS)
    pair((0.046, -0.046, -0.004), (0.016, 0.022, 0.018), TS)
    pair((0.040, -0.040, -0.040), (0.020 + 0.006 * jw, 0.030, 0.028 + 0.006 * jw), TS)   # cheeks
    # nose
    if P["nose"] == "gorilla":
        ell((0, -0.080, 0.006), (0.010, 0.010, 0.026), TS)                   # ridge between the eyes
        ell((0, -0.090 - m * 0.4, -0.021), (0.025, 0.018, 0.018), TS)        # nose pad
        pair((0.020, -0.090 - m * 0.4, -0.030), (0.013, 0.016, 0.013), TS)   # flared alae
        pair((0.0125, -0.112 - m * 0.4, -0.034), (0.0100, 0.020, 0.0085), TN, rot=(math.radians(-30), 0, math.radians(15)), neg=True)
    else:
        ell((0, -0.072, 0.004), (0.010, 0.008, 0.020), TS)
        ell((0, -0.080 - m * 0.5, -0.016), (0.016, 0.010, 0.011), TS)
        pair((0.009, -0.088 - m * 0.5, -0.019), (0.0045, 0.006, 0.0040), TN, neg=True)
    # prognathic muzzle: long convex upper lip, lower lip, jaw
    mw = P.get("muzzle_w", 1.0)
    ell((0, -0.072 - m, -0.050), ((0.042 + 0.004 * jw) * mw, 0.032, 0.026), TS)
    ell((0, -0.090 - m * 1.3, -0.052), (0.030 * mw, 0.020, 0.018), TS)
    ell((0, -0.076 - m, -0.080), ((0.038 + 0.006 * jw) * mw, 0.030, 0.020 + 0.006 * jw), TS)   # chin / lower lip
    ell((0, -0.040, -0.074), (0.050 + 0.012 * jw, 0.044, 0.030 + 0.010 * jw), TS)        # mandible
    pair((0.050, -0.010, -0.050), (0.016, 0.036, 0.034 + 0.008 * jw), TH)                 # jaw angle
    ell((0, -0.004, -0.086), (0.040, 0.040, 0.024), TH)                                   # under the jaw
    # lips (a band round the mouth, fuller lower lip)
    ell((0, -0.102 - m * 1.3, -0.064), (0.030 * mw, 0.010 * lp + 0.003, 0.0065), TL)
    ell((0, -0.098 - m * 1.25, -0.074), (0.030 * mw, 0.010 * lp + 0.003, 0.0075), TL)
    pair((0.030 * mw, -0.088 - m, -0.068), (0.012, 0.008, 0.008), TL)
    # mouth slit
    for x in (0.0, 0.016, 0.030):
        pair((x * mw, -0.106 - m * 1.3 + x * 0.55, -0.069 + 0.0001 * x), (0.012 * mw, 0.010, 0.0020), None, neg=True)
    # ears: a rim with a hollow bowl, level with the eyes
    es = 0.55 + 0.45 * ea
    erot = (math.radians(-8), 0, math.radians(18 + 22 * ea))
    pair((0.068 + 0.004 * ea, 0.012, 0.012), (0.0060, 0.024 * es, 0.030 * es), TS, rot=erot)
    pair((0.071 + 0.004 * ea, 0.010, 0.010), (0.0040, 0.016 * es, 0.021 * es), None, rot=erot, neg=True)
    # crown hair: the bonobo's side-parted long hair, cheek whiskers
    if P["part"] > 0:
        pair((0.040, 0.010, 0.050), (0.032, 0.060, 0.026 * P["part"]), TH)
        pair((0.068, 0.020, 0.010), (0.014 * P["part"], 0.040, 0.034), TH)
    if P.get("flange", 0) > 0:   # orangutan-style cheek pads framing the face
        pair((0.066, -0.032, -0.012), (0.014 * P["flange"] + 0.008, 0.026, 0.044 * P["flange"]), TS,
             rot=(0, 0, math.radians(-25)))
    if P["beard"] > 0:
        pair((0.058, -0.020, -0.052), (0.020 * P["beard"], 0.040, 0.044), TH)
        ell((0, -0.050, -0.100), (0.045, 0.040, 0.014 + 0.012 * P["beard"]), TH)
    # neck into the body
    ell((0, 0.040, -0.050), (0.054, 0.050, 0.044), TH)
    loc = (rp.inverted() @ (neck_to - hc)) / k
    ell(tuple(loc * 0.6), (0.060, 0.060, 0.050), TH)
    # eye sockets under the brow
    pair((0.026, -0.080, 0.016), (0.015, 0.012, 0.0115), None, neg=True)

    head = metaball_mesh(elems, 0.0032 * k * P.get("head_res", 1.0), P["head_tris"])
    tag_colours(head, tags)
    return head, hm


# ---------------------------------------------------------------- body

def palm_hand(b, wrist, sx, P):
    """Palmigrade hand of the Miocene apes and the fist-walking orangutan line: the palm flat on
    the ground, long fingers forward and slightly spread, the thumb in toward the midline."""
    s = P["hand"]
    palm = Vector((wrist.x, wrist.y - 0.050 * s, 0.024 * s))
    b.add(nh.tube([tuple(wrist), tuple(palm + Vector((0, 0.01, 0.02)) * s)], [0.040 * s, 0.040 * s], sides=10), TS)
    b.add(nh.ellipsoid(tuple(palm), (0.045 * s, 0.060 * s, 0.024 * s)), TS)
    fl = P.get("finger", 1.0)
    for i in range(4):
        t = (i - 1.5) / 1.5
        p0 = Vector((palm.x + sx * t * 0.032 * s, palm.y - 0.045 * s, 0.020 * s))
        p1 = p0 + Vector((sx * t * 0.010, -0.050 * fl, -0.004)) * s
        p2 = p1 + Vector((sx * t * 0.004, -0.032 * fl, -0.006)) * s
        b.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [0.013 * s, 0.012 * s, 0.009 * s], sides=8), TS)
    t0 = palm + Vector((-sx * 0.042, -0.010, 0.002)) * s
    b.add(nh.tube([tuple(t0), tuple(t0 + Vector((-sx * 0.020, -0.035, -0.006)) * s)], [0.013 * s, 0.010 * s], sides=8), TS)


def hand(b, wrist, sx, P):
    """Knuckle-walking hand: the palm runs down from the wrist to the knuckles, the four fingers
    fold under so the backs of the middle phalanges carry the weight; the thumb sits high."""
    s = P["hand"] * 0.95
    palm_c = wrist + Vector((0, -0.020, -0.050)) * s
    b.add(nh.ellipsoid(tuple(palm_c), (0.060 * s, 0.040 * s, 0.065 * s)), TS)
    for i in range(4):
        t = (i - 1.5) / 1.5
        x = palm_c.x + sx * t * 0.040 * s
        mcp = Vector((x, palm_c.y - 0.030 * s, 0.070 * s))
        pip = Vector((x, palm_c.y - 0.050 * s, 0.026 * s))
        tip = Vector((x, palm_c.y - 0.010 * s, 0.018 * s))
        r = (0.017 if abs(t) < 0.5 else 0.015) * s
        b.add(nh.tube([tuple(mcp), tuple(pip), tuple(tip)], [r, r * 1.05, r * 0.85], sides=8), TS)
        b.add(nh.ellipsoid(tuple(pip + Vector((0, 0.008, -0.006)) * s), (r * 1.1, r * 1.5, r * 0.9)), TS)
    th0 = palm_c + Vector((-sx * 0.045, -0.010, -0.010)) * s
    th1 = th0 + Vector((-sx * 0.008, -0.030, -0.030)) * s
    b.add(nh.tube([tuple(th0), tuple(th1)], [0.016 * s, 0.012 * s], sides=8), TS)


def foot(b, ankle, sx, P):
    """Flat plantigrade foot pointing forward, the big toe splayed toward the midline."""
    s = P["hand"]
    heel = Vector((ankle.x, ankle.y + 0.050 * s, 0.030 * s))
    b.add(nh.ellipsoid(tuple(heel), (0.045 * s, 0.050 * s, 0.032 * s)), TS)
    sole = Vector((ankle.x + sx * 0.008, ankle.y - 0.040 * s, 0.034 * s))
    b.add(nh.ellipsoid(tuple(sole), (0.058 * s, 0.092 * s, 0.038 * s)), TS)
    b.add(nh.tube([tuple(ankle + Vector((0, 0, 0.03))), tuple(sole.lerp(heel, 0.4) + Vector((0, 0, 0.02 * s)))],
                  [0.050 * s, 0.050 * s], sides=12), TS)   # ankle into the foot
    for i in range(4):
        t = i / 3.0
        p0 = Vector((ankle.x + sx * (0.000 + t * 0.042) * s, ankle.y - (0.115 - t * 0.012) * s, 0.024 * s))
        p1 = p0 + Vector((sx * 0.004, -0.036 + t * 0.008, -0.008)) * s
        b.add(nh.tube([tuple(p0), tuple(p1)], [0.015 * s, 0.012 * s], sides=8), TS)
    h0 = Vector((ankle.x - sx * 0.040 * s, ankle.y - 0.075 * s, 0.028 * s))
    h1 = h0 + Vector((-sx * 0.040, -0.040, -0.010)) * s
    b.add(nh.tube([tuple(h0), tuple(h1)], [0.020 * s, 0.016 * s], sides=8), TS)


def body_parts(b, P):
    tl = P["torso_len"]
    rz = P["rump_z"]
    # spine: neck base, withers, mid-back, loins, rump
    sp = [Vector((0, -0.38, 0.97)), Vector((0, -0.20, 1.00)), Vector((0, 0.10 * tl, 0.92 - 0.08 * (0.7 - rz) / 0.1 * 0)),
          Vector((0, 0.36 * tl, rz + 0.08)), Vector((0, 0.56 * tl, rz - 0.02)), Vector((0, 0.66 * tl, rz - 0.12))]
    rad = [r * P.get("trunk", 1.0) for r in (0.17, 0.25, 0.25, 0.22, 0.19, 0.06)]
    # the trunk as a chain of overlapping rounded sections (egg-shaped, never a box)
    for i in range(len(sp) - 1):
        for j in range(4):
            t = j / 4.0
            c = sp[i].lerp(sp[i + 1], t)
            r = rad[i] + (rad[i + 1] - rad[i]) * t
            b.add(nh.ellipsoid(tuple(c), (r * 1.06, r * 0.9, r * 0.96), subdivisions=3), TH)
    cx, cy, cz = P["chest"]
    b.add(nh.ellipsoid((0, -0.20, 0.80), (cx, cy, cz), subdivisions=4), TH)
    bx, by, bz = P["belly"]
    b.add(nh.ellipsoid((0, 0.10 * tl, P.get("belly_z", 0.66)), (bx, by, bz), subdivisions=4), TH)
    rx, ry, rzz = P["rump"]
    b.add(nh.ellipsoid((0, 0.47 * tl, rz - 0.06), (rx, ry, rzz), subdivisions=4), TH)
    hp = P["hump"]
    if hp > 0:   # trapezius: a slope of muscle from the shoulders up into the back of the head
        b.add(nh.ellipsoid((0, -0.34, 1.00 + 0.03 * hp), (0.20, 0.17, 0.10 + 0.05 * hp), subdivisions=3), TH)
    ax = P["arm_x"]
    ar = P["arm_r"]
    for sx in (-1, 1):
        sh = Vector((sx * ax, -0.27, 0.86))
        b.add(nh.ellipsoid(tuple(sh + Vector((-sx * 0.01, 0, 0.03))), (ar * 1.05, ar * 1.25, ar * 1.2), subdivisions=3), TH)  # deltoid
        el = Vector((sx * (ax + 0.035), -0.25, 0.50))
        wr = Vector((sx * (ax + 0.025), -0.32, (0.075 if P.get("hand_style") == "palm" else 0.15) * P["hand"]))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.5)), tuple(el)], [ar, ar * 0.95, ar * 0.78], sides=14), TH)
        b.add(nh.tube([tuple(el), tuple(el.lerp(wr, 0.4)), tuple(wr)], [ar * 0.80, ar * 0.86, ar * 0.58], sides=14), TH)
        b.add(nh.ellipsoid(tuple(el.lerp(wr, 0.35) + Vector((sx * 0.006, -0.006, 0))), (ar * 0.95, ar * 1.0, ar * 1.6), subdivisions=3), TH)
        (palm_hand if P.get("hand_style") == "palm" else hand)(b, wr, sx, P)
        # legs: thigh forward and out, knee bent, shin back to a flat foot
        lr = P["leg_r"]
        hipj = Vector((sx * 0.17, 0.48 * tl, rz - 0.10))
        kn = Vector((sx * 0.27, 0.30 * tl, 0.36))
        an = Vector((sx * 0.22, 0.47 * tl, 0.075 * P["hand"]))
        b.add(nh.ellipsoid(tuple(hipj.lerp(kn, 0.35)), (lr * 1.25, lr * 1.6, lr * 1.35), subdivisions=3), TH)   # thigh
        b.add(nh.tube([tuple(hipj), tuple(hipj.lerp(kn, 0.5)), tuple(kn)], [lr * 1.1, lr, lr * 0.78], sides=14), TH)
        b.add(nh.tube([tuple(kn), tuple(kn.lerp(an, 0.35) + Vector((0, 0.02, 0))), tuple(an)], [lr * 0.76, lr * 0.78, lr * 0.48], sides=14), TH)
        foot(b, an, sx, P)
    neck_to = Vector((0, -0.38, 0.95))
    return neck_to


def body_parts_rest(b, P):
    """Seated rest pose (opt-in, P["rest"]): the pelvis sits on the ground instead of being held
    up by four legs, so the spine rises up from it through the chest to the shoulders (instead of
    sloping forward from high withers down to a lower rump); the knees are pulled up in front with
    the feet flat on the ground, and the arms hang down to rest with the knuckles near the knees or
    the ground between them, echoing the knuckle-walker's own hand. Returns neck_to like
    body_parts(), so build_ape()'s neck tube / head placement (relative to it) need no change."""
    tl = P["torso_len"]
    rz = P["rump_z"]
    sit = 0.16 * rz / 0.64   # buttock height off the ground, scaled to the species' own proportions
    # spine: rump (on the ground) -> lower back -> chest -> shoulders/neck base, rising up instead
    # of sloping forward
    sp = [Vector((0, 0.30 * tl, sit)), Vector((0, 0.22 * tl, sit + 0.30)),
          Vector((0, 0.08 * tl, sit + 0.62)), Vector((0, -0.04 * tl, sit + 0.88)),
          Vector((0, -0.10 * tl, sit + 1.04)), Vector((0, -0.12 * tl, sit + 1.12))]
    rad = [r * P.get("trunk", 1.0) for r in (0.19, 0.22, 0.25, 0.25, 0.19, 0.08)]
    for i in range(len(sp) - 1):
        for j in range(4):
            t = j / 4.0
            c = sp[i].lerp(sp[i + 1], t)
            r = rad[i] + (rad[i + 1] - rad[i]) * t
            b.add(nh.ellipsoid(tuple(c), (r * 1.06, r * 0.9, r * 0.96), subdivisions=3), TH)
    cx, cy, cz = P["chest"]
    b.add(nh.ellipsoid((0, -0.04 * tl, sit + 0.86), (cx, cy, cz), subdivisions=4), TH)
    bx, by, bz = P["belly"]
    b.add(nh.ellipsoid((0, 0.10 * tl, sit + 0.54), (bx, by, bz), subdivisions=4), TH)
    rx, ry, rzz = P["rump"]
    b.add(nh.ellipsoid((0, 0.34 * tl, sit - 0.01), (rx * 1.15, ry * 1.25, rzz * 0.85), subdivisions=4), TH)
    hp = P["hump"]
    if hp > 0:   # trapezius: a slope of muscle from the shoulders up into the back of the head
        b.add(nh.ellipsoid((0, -0.14 * tl, sit + 1.12 + 0.03 * hp), (0.20, 0.17, 0.10 + 0.05 * hp), subdivisions=3), TH)
    ax = P["arm_x"]
    ar = P["arm_r"]
    for sx in (-1, 1):
        sh = Vector((sx * ax, -0.07 * tl, sit + 0.96))
        b.add(nh.ellipsoid(tuple(sh + Vector((-sx * 0.01, 0, 0.02))), (ar * 1.05, ar * 1.25, ar * 1.2), subdivisions=3), TH)  # deltoid
        el = Vector((sx * (ax + 0.03), 0.00 * tl, sit + 0.56))
        wr = Vector((sx * (ax - 0.02), 0.08 * tl, sit + 0.26))   # knuckles resting near the knee / in the lap
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.5)), tuple(el)], [ar, ar * 0.95, ar * 0.78], sides=14), TH)
        b.add(nh.tube([tuple(el), tuple(el.lerp(wr, 0.4)), tuple(wr)], [ar * 0.80, ar * 0.86, ar * 0.58], sides=14), TH)
        b.add(nh.ellipsoid(tuple(el.lerp(wr, 0.35) + Vector((sx * 0.006, 0.006, 0))), (ar * 0.95, ar * 1.0, ar * 1.6), subdivisions=3), TH)
        (palm_hand if P.get("hand_style") == "palm" else hand)(b, wr, sx, P)
        # legs: haunch on the ground, thigh out, knee pulled up high in front, shin down to a flat
        # foot in front of the pelvis (a squatting / cross-legged sit)
        lr = P["leg_r"]
        hipj = Vector((sx * 0.18, 0.22 * tl, sit + 0.10))
        kn = Vector((sx * 0.25, -0.06 * tl, sit + 0.40))
        an = Vector((sx * 0.21, -0.17 * tl, 0.075 * P["hand"]))
        b.add(nh.ellipsoid(tuple(hipj.lerp(kn, 0.4)), (lr * 1.3, lr * 1.7, lr * 1.4), subdivisions=3), TH)   # thigh
        b.add(nh.tube([tuple(hipj), tuple(hipj.lerp(kn, 0.5)), tuple(kn)], [lr * 1.15, lr * 1.05, lr * 0.82], sides=14), TH)
        b.add(nh.tube([tuple(kn), tuple(kn.lerp(an, 0.4) + Vector((0, 0.0, -0.02))), tuple(an)],
                      [lr * 0.80, lr * 0.70, lr * 0.5], sides=14), TH)
        foot(b, an, sx, P)
    neck_to = Vector((0, -0.12 * tl, sit + 1.10))
    return neck_to


# ---------------------------------------------------------------- surface

def shag(bm, P, hairy):
    """Coarse hair: streaky displacement on the coat, longer on the shoulders and forearms."""
    bm.normal_update()
    moves = []
    for v in bm.verts:
        w = hairy(v)
        if w <= 0 or v.co.z < 0.05:
            moves.append(0.0)
            continue
        co = v.co
        streak = noise.noise(Vector((co.x * 34.0, co.y * 26.0, co.z * 16.0)))
        clump = noise.noise(co * 70.0)
        moves.append(w * P["shag"] * (0.004 + 0.010 * max(0.0, streak) + 0.004 * clump))
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d
    bm.normal_update()


def paint(bm, P, hc, region):
    """Colours from the tags (hair / skin / lip / nostril) plus the coat regions."""
    cl = bm.loops.layers.color.get("Col")
    for f in bm.faces:
        for l in f.loops:
            t = l[cl]
            p = l.vert.co
            n = l.vert.normal
            hair_w = t[0] / max(t[0] + t[1] + t[2], 1e-6)
            if t[2] > 0.4 and t[1] > 0.4:
                c = (0.01, 0.008, 0.008)
            else:
                hair = nh.lerp(P["fur"], P["fur_tip"], max(0.0, noise.noise(Vector((p.x * 50, p.y * 50, p.z * 14)))) * 0.9)
                hair = nh.lerp(hair, P["fur_tip"], 0.25 * max(0.0, n.z))
                rw = region(p)
                for key, w in rw.items():
                    if P.get(key) is not None and w > 0:
                        tone = nh.lerp(P[key], tuple(c * 0.7 for c in P[key]), max(0.0, noise.noise(p * 45)))
                        hair = nh.lerp(hair, tone, w)
                skin = nh.lerp(P["face"], P["face_dark"], 0.3 + 0.4 * max(0.0, noise.noise(p * 60)))
                if t[2] > 0.4:
                    skin = P["lip"]
                rel = p - hc
                if rel.length < 0.25 and rel.z > -0.01 and rel.y < -0.05:   # darker around the eyes and brow
                    skin = nh.lerp(skin, P["face_dark"], 0.5)
                c = nh.lerp(skin, hair, min(1.0, max(0.0, (hair_w - 0.35) / 0.3)))
            l[cl] = (c[0], c[1], c[2], 1.0)


def build_ape(name, P):
    P = {**GORILLA, **P}
    b = nh.MeshBuilder()
    neck_to = (body_parts_rest if P.get("rest") else body_parts)(b, P)
    # hc relative to neck_to (walking: neck_to is always (0,-0.38,0.95), so this is the same
    # (0,-0.60,0.93-head_drop) as before); REST's neck_to sits higher and further back, carrying
    # the head with it with no separate adjustment needed.
    hc = neck_to + Vector((0, -0.22, -0.02 - P["head_drop"]))
    for x in P.get("extra_parts", lambda P: [])(P):
        b.add(*x)
    # neck: short and thick, the head slung low in front of the shoulders
    b.add(nh.tube([tuple(neck_to + Vector((0, 0.06, 0.0))), tuple(neck_to.lerp(hc, 0.6))], [0.17, 0.13], sides=16), TH)
    if P["chest_bare"] > 0:   # bare upper chest of adult males: a skin-tagged plate under the hair
        chest_c = (0, -0.04 * P["torso_len"], neck_to.z - 0.24) if P.get("rest") else (0, -0.40, 0.74)
        b.add(nh.ellipsoid(chest_c, (0.17, 0.06, 0.12), subdivisions=3), (0.5 - 0.5 * P["chest_bare"], 0.5 + 0.5 * P["chest_bare"], 0))
    fused = b.fuse(voxel=P.get("voxel", 0.014), smooth=8, smooth_factor=0.5, max_tris=P["max_tris"])
    fused.normal_update()
    head, hm = build_head(P, hc, neck_to)

    def region(p):
        r = {}
        # silver saddle: from behind the shoulders over the back, rump and thighs
        r["saddle"] = _ramp(-0.16, 0.05, p.y) * _ramp(0.55, 0.75, p.z) * (1 - _ramp(0.72, 0.90, p.y))
        q = (p - hc) / P["hsc"]
        r["crown"] = _ramp(0.03, 0.07, q.z) * (1 - _ramp(0.06, 0.10, q.y)) if q.length < 0.16 else 0.0
        return r

    col = fused.loops.layers.color.get("Col")

    def hairy_of(bm):
        cl = bm.loops.layers.color.get("Col")
        w = {}
        for f in bm.faces:
            for l in f.loops:
                t = l[cl]
                w[l.vert] = t[0] / max(t[0] + t[1] + t[2], 1e-6)
        return lambda v: _ramp(0.5, 0.9, w.get(v, 0.0))

    shag(fused, P, hairy_of(fused))
    paint(fused, P, hc, region)
    hp = dict(P, shag=P["shag"] * 0.6)
    shag(head, hp, hairy_of(head))
    paint(head, P, hc, region)
    from mathutils.bvhtree import BVHTree
    head_tree = BVHTree.FromBMesh(head)
    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(head)
    for sx in (-1, 1):   # deep-set eyes under the brow
        e = hm((sx * 0.026, -0.0715 - 0.0060 * P["brow"], 0.016))
        out = (hm((sx * 0.30, -1.0, 0.05)) - hm((0, 0, 0))).normalized()
        hit, _n, _i, _d = head_tree.find_nearest(e)   # seat the eye in its socket
        r_eye = P["eye"] * P["hsc"]
        e = hit - out * r_eye * P["eye_sink"]
        nh.eye(mb, e, out, r_eye, P["face"], iris=P["iris"], forward=(0, -1, 0), socket=P["face_dark"])
    # nostrils: dark openings flush with the nose pad (big and flared on Gorilla, small on Pan)
    from mathutils.bvhtree import BVHTree
    m = 0.030 * P["muzzle"]
    for sx in (-1, 1):
        if P["nose"] == "gorilla":
            c, r = hm((sx * 0.0125, -0.104 - m * 0.4, -0.034)), (0.0070, 0.0050)
        else:
            c, r = hm((sx * 0.0085, -0.100 - m * 0.5, -0.020)), (0.0040, 0.0032)
        hit, n, _i, _d = head_tree.find_nearest(c)
        rot = n.to_track_quat("Z", "Y").to_matrix()
        mb.add(nh.ellipsoid(tuple(hit - n * 0.0025 * P["hsc"]), (r[0] * P["hsc"], r[1] * P["hsc"], 0.0022 * P["hsc"]),
                            subdivisions=2, rotation=rot), (0.002, 0.0015, 0.0015))
    obj = mb.to_object(name, roughness=0.8)
    if P.get("scale", 1.0) != 1.0:   # a smaller form (female) drawn at the main model's scale
        obj.data.transform(Matrix.Scale(P["scale"], 4))
    nh.ground_to_zero(obj)
    return obj


def run_ape(name, female=None, **params):
    """Builds and exports <name>, or with --female (and a `female` dict of overrides) the
    species' female model <name>Female (species.json femaleModel); with --rest, the seated rest
    pose <name>Rest.fbx / <name>FemaleRest.fbx (species.json restModel / femaleRestModel; see
    body_parts_rest, an opt-in alternative to body_parts in build_ape)."""
    if female is not None and "--female" in sys.argv:
        name, params = name + "Female", {**params, **female}
    if "--rest" in sys.argv:
        name, params = name + "Rest", {**params, "rest": True}
    nh.run(lambda: build_ape(name, params), name, ground=(0.40, 0.48, 0.28),
           views=((35, 20), (-90, 8), (10, 10), (20, 60)))


# Adult female: about half the male's mass (70-90 vs 140-180 kg wild), shorter, no silver saddle,
# only a low crest, a smaller jaw and canines.
GORILLA_FEMALE = dict(scale=0.80, crest=0.25, hump=0.35, jaw=0.45, brow=0.75, saddle=None, chest_bare=0.0,
                      chest=(0.24, 0.23, 0.26), belly=(0.25, 0.28, 0.23), arm_r=0.092, leg_r=0.10,
                      fur=(0.045, 0.036, 0.030), fur_tip=(0.10, 0.075, 0.058), max_tris=9000, head_tris=5500)

if __name__ == "__main__":
    run_ape("Gorilla", female=GORILLA_FEMALE)
