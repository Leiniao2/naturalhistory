"""
Procedural Australopithecus afarensis (Pliocene, 3.9-2.9 million years ago, East
Africa) for map colonies, the species of "Lucy" and the Laetoli footprints.

A small, fully bipedal hominin about 1.05-1.5 m tall, modelled on the Lucy
skeleton (AL 288-1) and museum restorations (Daynes / Prague, Gurche / Smithsonian):
  * short legs (hip joint at ~0.47 of stature) with knees angled inward
    (valgus) and human-like feet: arched, the big toe in line with the others;
  * long arms, fingertips just above the knee, with long curved fingers;
  * a bell- / funnel-shaped trunk: narrow, high, shrugged shoulders over a
    rib cage that widens down to very broad, flaring hips (Lucy's pelvis is
    ~27 cm across at 1.1 m tall), and a rounded belly;
  * a small low cranium on a short forward neck, a strongly projecting lower
    face (prognathic muzzle, protruding lips, no chin), flat nose, light brow,
    flaring cheekbones;
  * brown hair over the body (a reconstruction choice); bare dark face, ears,
    palms and feet.
Custom geometry in this script (lofted elliptical trunk, two-bone legs, hands
with fingers); shares only nh_model helpers. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/australopithecus_afarensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AustralopithecusAfarensis.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Euler, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "AustralopithecusAfarensis"
S = 1.2                       # stature (m); only proportions matter in game
HAIR = (0.17, 0.11, 0.068)    # dark reddish brown (NHM Vienna / Neanderthal Museum restorations: tawny, not black)
HAIR_TIP = (0.26, 0.17, 0.10)
SKIN = (0.50, 0.37, 0.29)     # bare face / hands / feet, lighter than the hair
LIP = (0.30, 0.19, 0.16)
VOXEL = 0.0075  # coarser remesh decimated less: round trunk sections (0.0055 decimated to flat facets)
HIP = 0.455                   # hip-joint height / stature (short legs)
MAX_TRIS = 9000                # body; the head has its own HEAD_TRIS


def V(x, y, z):
    return Vector((x * S, y * S, z * S))


def loft(rings, sides=28):
    """Closed tube through elliptical rings [(centre, rx, ry_front, ry_back)], ring planes
    horizontal; the front (-Y) and back halves can bulge differently (egg sections)."""
    bm = bmesh.new()
    vr = []
    for c, rx, ryf, ryb in rings:
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            cx, cy = math.cos(a), math.sin(a)
            ry = ryb if cy > 0 else ryf
            ring.append(bm.verts.new(c + Vector((cx * rx, cy * ry, 0))))
        vr.append(ring)
    for i in range(len(vr) - 1):
        a, b = vr[i], vr[i + 1]
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    for ring, flip in ((vr[0], True), (vr[-1], False)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], c)
            bm.faces.new(f[::-1] if flip else f)
    bm.normal_update()
    return bm


def two_bone(a, c, la, lb, bend):
    """Joint between a and c for segment lengths la, lb, bending toward `bend`."""
    d = c - a
    L = d.length
    if L >= la + lb - 1e-6:
        return a.lerp(c, la / (la + lb))
    x = (la * la - lb * lb + L * L) / (2 * L)
    h = math.sqrt(max(la * la - x * x, 0.0))
    n = d.normalized()
    perp = (bend - n * bend.dot(n)).normalized()
    return a + n * x + perp * h


def hand(b, wrist, sx, fwd, tag):
    """Palm and four long, curled fingers plus a short thumb, hanging from the wrist."""
    down = Vector((0, 0, -1))
    palm_c = wrist + down * S * 0.035 + fwd * S * 0.004
    b.add(nh.ellipsoid(tuple(palm_c), (S * 0.012, S * 0.026, S * 0.038)), tag)
    base_z = palm_c.z - S * 0.032
    for i, oy in enumerate((-0.017, -0.006, 0.005, 0.015)):
        ln = S * (0.050, 0.056, 0.052, 0.042)[i]
        p0 = Vector((palm_c.x, palm_c.y + oy * S, base_z))
        p1 = p0 + down * ln * 0.5 + fwd * ln * 0.06
        p2 = p0 + down * ln * 0.88 + fwd * ln * 0.28   # curved fingers (climbing)
        b.add(nh.tube([tuple(p0), tuple(p1), tuple(p2)], [S * 0.0072, S * 0.0064, S * 0.0052], sides=8), tag)
    t0 = palm_c + Vector((-sx * S * 0.004, -S * 0.022, -S * 0.012))
    t1 = t0 + Vector((-sx * S * 0.004, -S * 0.010, -S * 0.028))
    b.add(nh.tube([tuple(t0), tuple(t1)], [S * 0.0075, S * 0.0058], sides=8), tag)


def foot(b, ankle, sx, pitch, tag):
    """Arched human-like foot: heel, sole, ball, big toe in line with the others."""
    fwd = Vector((0, -math.cos(pitch), -math.sin(pitch)))
    up = Vector((0, -math.sin(pitch), math.cos(pitch)))
    heel = ankle + fwd * -S * 0.020 + up * -S * 0.024
    b.add(nh.ellipsoid(tuple(heel), (S * 0.020, S * 0.024, S * 0.020)), tag)
    mid = ankle + fwd * S * 0.028 + up * -S * 0.024
    b.add(nh.ellipsoid(tuple(mid), (S * 0.024, S * 0.044, S * 0.017)), tag)
    ball = ankle + fwd * S * 0.072 + up * -S * 0.034
    b.add(nh.ellipsoid(tuple(ball), (S * 0.027, S * 0.020, S * 0.011)), tag)
    for i, ox in enumerate((-0.015, -0.003, 0.006, 0.013, 0.019)):   # medial -> lateral
        r = S * (0.0078, 0.0058, 0.0054, 0.005, 0.0046)[i]
        ln = S * (0.024, 0.021, 0.019, 0.016, 0.014)[i]
        p0 = ball + Vector((sx * ox * S, 0, 0)) + fwd * S * 0.012
        p1 = p0 + fwd * ln + up * -S * 0.004
        b.add(nh.tube([tuple(p0), tuple(p1)], [r, r * 0.85], sides=8), tag)


FACE = (0.44, 0.32, 0.25)     # bare face skin: dark brown (Moraes, Neanderthal Museum restorations)
NOSTRIL = (0.05, 0.03, 0.025)
HSC = 1.35                    # head scale: local head units are metres of a real Lucy-sized head
HEAD_RES = 0.0018
HEAD_TRIS = 5200
TH, TS, TL, TN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1)   # tags: hair, skin, lip, nostril


META_K = 0.684                # visible semi-axis / (radius * size) of a lone ellipsoid metaball, stiffness 4


def metaball_mesh(elems, res, max_tris):
    """Polygonises metaball ellipsoids [(centre, semi-axes, rotation matrix|None, negative)]
    (semi-axes = the visible size of each lone element) into one smooth, blended bmesh,
    decimated to about max_tris."""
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
    n = len(me.polygons)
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
    print(f"head: metaball {n} faces -> {len(out.faces)} tris")
    return out


def build_head(hc, neck_base):
    """The head as one smooth metaball surface (an australopith face: small low braincase,
    a straight brow bar over deep, forward-facing orbits, a flat broad nose with flared
    nostrils, a long convex prognathic upper lip, a wide thin-lipped mouth, a chinless jaw,
    broad flaring cheekbones, large ears). Local units are metres of a real Lucy-sized head
    (x right, -y forward, z up, origin near the ear canals), after the A.L. 444-2 / A.L. 288-1
    skull casts and the Moraes and Neanderthal Museum restorations; mapped onto the body by HSC
    around hc. Returns (coloured bmesh, map local -> world)."""
    from mathutils.bvhtree import BVHTree
    O = hc - Vector((0, 0.012, 0.035)) * HSC + Vector((0, 0, 0.016))
    pitch = math.radians(4)
    rp = Euler((pitch, 0, 0)).to_matrix()

    def hm(p):
        return O + rp @ (Vector(p) * HSC)

    elems, tags = [], nh.MeshBuilder()

    def ell(c, ax, tag, rot=None, neg=False):
        R = rp @ rot if rot is not None else rp
        elems.append((hm(c), tuple(a * HSC for a in ax), R, neg))
        if tag is not None:  # a proxy shell carrying the colour tag
            bm = nh.ellipsoid((0, 0, 0), tuple(a * HSC for a in ax), subdivisions=2, rotation=R)
            for v in bm.verts:
                v.co += hm(c)
            tags.add(bm, tag)

    def pair(c, ax, tag, rot=None, neg=False):
        for sx in (-1, 1):
            r = None
            if rot is not None:
                r = Euler((rot[0], sx * rot[1], sx * rot[2])).to_matrix()
            ell((sx * c[0], c[1], c[2]), ax, tag, r, neg)

    # braincase: small and low, the forehead sloping back from the brow
    ell((0, 0.014, 0.034), (0.049, 0.062, 0.041), TH)
    ell((0, 0.048, 0.004), (0.042, 0.030, 0.034), TH)                    # occiput
    pair((0.040, -0.004, 0.010), (0.014, 0.028, 0.028), TH)              # temples behind the orbits
    ell((0, -0.034, 0.040), (0.034, 0.024, 0.018), TH)                   # low frontal
    # brow bar: one straight torus over both orbits
    ell((0, -0.040, 0.032), (0.045, 0.023, 0.011), TS)
    # mid face: core behind the eyes, nasal bridge, flaring cheekbones, cheeks, jowls
    ell((0, -0.040, -0.008), (0.044, 0.024, 0.034), TS)
    ell((0, -0.057, 0.002), (0.014, 0.009, 0.022), TS)
    pair((0.042, -0.043, -0.006), (0.012, 0.016, 0.012), TS)
    pair((0.027, -0.050, -0.014), (0.013, 0.010, 0.013), TS)
    pair((0.033, -0.030, -0.046), (0.012, 0.020, 0.020), TS)
    # nose: flat and broad, flared alae
    ell((0, -0.072, -0.018), (0.012, 0.0065, 0.008), TS)
    pair((0.0150, -0.068, -0.0225), (0.0095, 0.0085, 0.0075), TS)
    # prognathic muzzle: a long convex upper lip well ahead of the nose, no chin
    ell((0, -0.060, -0.043), (0.035, 0.028, 0.021), TS)
    ell((0, -0.076, -0.043), (0.024, 0.014, 0.010), TS)
    ell((0, -0.056, -0.064), (0.030, 0.026, 0.016), TS)                  # mandible
    ell((0, -0.028, -0.072), (0.028, 0.028, 0.016), TH)                  # under the jaw
    # lips: wide and thin, the lower one fuller
    ell((0, -0.091, -0.047), (0.011, 0.005, 0.0045), TL)
    pair((0.016, -0.085, -0.048), (0.009, 0.0045, 0.004), TL)
    pair((0.026, -0.074, -0.050), (0.007, 0.004, 0.0035), TL)
    ell((0, -0.088, -0.058), (0.011, 0.0075, 0.007), TL)
    pair((0.015, -0.083, -0.0575), (0.009, 0.007, 0.0065), TL)
    pair((0.025, -0.073, -0.056), (0.007, 0.005, 0.005), TL)
    # ears: large, oval, tilted back, with a hollow bowl
    pair((0.058, 0.016, 0.004), (0.0055, 0.017, 0.025), TS, rot=(math.radians(-12), 0, math.radians(30)))
    pair((0.060, 0.012, 0.000), (0.004, 0.011, 0.016), None, rot=(math.radians(-12), 0, math.radians(30)), neg=True)
    # neck down into the body's neck
    ell((0, 0.012, -0.040), (0.040, 0.040, 0.030), TH)
    ell((0, 0.010, -0.080), (0.042, 0.042, 0.030), TH)
    loc = (rp.inverted() @ (neck_base - O)) / HSC
    ell(tuple(loc), (0.044, 0.044, 0.034), TH)
    # carved: eye sockets, the mouth slit, nostrils
    pair((0.0225, -0.066, 0.0175), (0.013, 0.010, 0.010), None, neg=True)
    for x in (0.0, 0.012, 0.022):
        pair((x, -0.093 + x * 0.6, -0.0525), (0.010, 0.006, 0.0016), None, neg=True)
    pair((0.0090, -0.078, -0.0270), (0.0060, 0.0060, 0.0040), TN, neg=True)

    head = metaball_mesh(elems, HEAD_RES, HEAD_TRIS)
    src = tags.bm
    bmesh.ops.triangulate(src, faces=src.faces)
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    scol = tags.col
    hcol = head.loops.layers.color.new("Col")
    vc = {}
    for v in head.verts:
        hit, _n, idx, _d = tree.find_nearest(v.co)
        vc[v] = src.faces[idx].loops[0][scol] if idx is not None else (1, 0, 0, 1)
    for f in head.faces:
        f.smooth = True
        for l in f.loops:
            c = vc[l.vert]
            l[hcol] = (c[0], c[1], c[2], 1.0)
    src.free()
    return head, hm


def build():
    b = nh.MeshBuilder()
    lean = math.radians(6)
    # ---------------- trunk: bell-shaped, widest at the flaring hips, egg sections
    rows = [  # z, rx, ry front, ry back, y offset   (fractions of stature)
        (0.415, 0.088, 0.055, 0.060, 0.010),
        (0.465, 0.118, 0.064, 0.074, 0.010),   # buttocks
        (0.510, 0.134, 0.068, 0.072, 0.004),
        (0.555, 0.142, 0.088, 0.064, -0.002),  # iliac flare (widest)
        (0.600, 0.134, 0.098, 0.058, -0.006),  # rounded pot belly, lumbar hollow
        (0.645, 0.124, 0.094, 0.060, -0.006),  # lower ribs, wide (funnel chest)
        (0.690, 0.106, 0.084, 0.064, -0.003),
        (0.735, 0.088, 0.072, 0.064, 0.000),   # conical upper chest
        (0.770, 0.072, 0.060, 0.060, 0.002),
        (0.800, 0.064, 0.046, 0.050, 0.004),   # high, shrugged shoulder line / neck base
    ]
    base = 0.415
    rings = []
    for z, rx, ryf, ryb, oy in rows:
        dz = z - base
        rings.append((V(0, oy - math.sin(lean) * dz, base + math.cos(lean) * dz), rx * S, ryf * S, ryb * S))
    b.add(loft(rings), TH)
    sh_y = -math.sin(lean) * (0.775 - base)
    # trapezius slope and rounded deltoids (narrow shoulders, narrower than the hips)
    for sx in (-1, 1):
        b.add(nh.tube([tuple(V(0, sh_y + 0.012, 0.835)), tuple(V(sx * 0.050, sh_y + 0.008, 0.805)),
                       tuple(V(sx * 0.086, sh_y, 0.748))], [S * 0.040, S * 0.034, S * 0.026], sides=12), TH)
        b.add(nh.ellipsoid(tuple(V(sx * 0.090, sh_y, 0.730)), (S * 0.026, S * 0.032, S * 0.040)), TH)
        b.add(nh.ellipsoid(tuple(V(sx * 0.060, 0.050, 0.450)), (S * 0.058, S * 0.040, S * 0.055)), TH)  # buttock
    # ---------------- neck (short, forward) and head
    n0 = V(0, sh_y + 0.012, 0.785)
    n1 = V(0, sh_y - 0.018, 0.862)
    b.add(nh.tube([tuple(n0), tuple(n0.lerp(n1, 0.5)), tuple(n1)], [S * 0.050, S * 0.047, S * 0.044], sides=14), TH)
    hc = V(0, sh_y + 0.000, 0.895)        # cranium centre (the body's reference for the head)
    b.add(nh.ellipsoid(tuple(hc + V(0, -0.005, -0.030)), (S * 0.040, S * 0.045, S * 0.045)), TH)  # neck cap, hidden in the head
    head_bm, hmap = build_head(hc, n0)
    # ---------------- arms: long, fingertips just above the knee; right arm swings forward
    for sx, sw in ((-1, -1), (1, 1)):
        sh = V(sx * 0.092, sh_y, 0.736)
        # the arms hang clear of the broad hips (they fused into the flanks like a cape)
        el = sh + V(sx * 0.082, -0.040 * sw - 0.010, -0.196)
        wr = el + V(sx * 0.016, -0.075 * sw - 0.030, -0.168)
        fwd = Vector((0, -1, 0))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.45)), tuple(el), tuple(el.lerp(wr, 0.35)), tuple(wr)],
                      [S * 0.042, S * 0.037, S * 0.029, S * 0.030, S * 0.020], sides=12), TH)
        hand(b, wr, sx, fwd, TS)
    # ---------------- legs: short, knees in (valgus), left leg forward
    for sx, sw in ((-1, 1), (1, -1)):
        hp = V(sx * 0.074, 0.000, HIP)
        st = 0.13 * sw
        ank = V(sx * 0.050, -st, 0.048 + (0.012 if sw < 0 else 0.0))
        kn = two_bone(hp, ank, S * 0.232, S * 0.198, Vector((-sx * 0.25, -1, 0)))
        b.add(nh.tube([tuple(hp + V(0, 0, 0.02)), tuple(hp.lerp(kn, 0.45)), tuple(kn)],
                      [S * 0.078, S * 0.060, S * 0.040], sides=14), TH)
        b.add(nh.ellipsoid(tuple(kn + V(0, -0.006, 0)), (S * 0.036, S * 0.036, S * 0.042)), TH)  # knee
        calf = kn.lerp(ank, 0.32) + V(0, 0.010, 0)
        b.add(nh.tube([tuple(kn), tuple(calf), tuple(kn.lerp(ank, 0.75)), tuple(ank)],
                      [S * 0.039, S * 0.044, S * 0.028, S * 0.022], sides=12), TH)
        foot(b, ank, sx, math.radians(14) if sw < 0 else 0.0, TS)
    fused = b.fuse(voxel=VOXEL, smooth=14, smooth_factor=0.6, max_tris=MAX_TRIS)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # a little shag on the hair only
    for v in fused.verts:
        if v.co.z < 0.09 * S:
            continue
        a = 0.007 * max(0.0, noise.noise(Vector((v.co.x * 60, v.co.y * 60, v.co.z * 20))))
        v.co += v.normal * a
    fused.normal_update()

    def paint(bm, skin):
        cl = bm.loops.layers.color.get("Col")
        for f in bm.faces:
            for l in f.loops:
                t = l[cl]
                p = l.vert.co
                hair_w = t[0] / max(t[0] + t[1] + t[2], 1e-6)
                if t[2] > 0.4 and t[1] > 0.4:
                    c = NOSTRIL
                elif t[2] > 0.4:
                    c = LIP
                else:
                    h = nh.lerp(HAIR, HAIR_TIP, 0.5 + 0.5 * noise.noise(p * 40))
                    c = nh.lerp(skin, h, min(1.0, max(0.0, (hair_w - 0.3) / 0.4)))
                c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
                l[cl] = (c[0], c[1], c[2], 1.0)
    paint(fused, SKIN)
    # hair on the head gets a lighter shag (the face stays smooth)
    head_bm.normal_update()
    hcol = head_bm.loops.layers.color.get("Col")
    hair_v = set()
    for f in head_bm.faces:
        for l in f.loops:
            t = l[hcol]
            if t[0] > 0.8 and t[1] < 0.1 and t[2] < 0.1:
                hair_v.add(l.vert)
    for v in hair_v:
        a = 0.004 * max(0.0, noise.noise(Vector((v.co.x * 70, v.co.y * 70, v.co.z * 30))))
        v.co += v.normal * a
    head_bm.normal_update()
    paint(head_bm, FACE)
    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(head_bm)
    for sx in (-1, 1):   # deep-set, forward-facing eyes under the brow bar
        e = hmap((sx * 0.0225, -0.0590, 0.0175))
        out = Vector((sx * 0.22, -1, 0.02)).normalized()
        nh.eye(mb, e, out, 0.0071 * HSC, FACE, iris=(0.24, 0.13, 0.06), forward=(0, -1, 0))
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: hip at {HIP * S:.3f}, height {top:.3f}, mapHip ~ {HIP * S / top:.2f}")
    return obj


if __name__ == "__main__":
    kw = dict(ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
    if "--face" in sys.argv:  # a close-up of the head for comparing with restorations
        kw["focus"] = (V(0, -0.05, 0.86), S * 0.13)
    nh.run(build, NAME, **kw)
