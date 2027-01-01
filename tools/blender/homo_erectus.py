"""
Procedural Homo erectus (Pleistocene, ~1.9 Ma - ~110 ka, Africa and Asia): a tall, long-legged,
lean walker (Turkana Boy / KNM-WT 15000, KNM-ER 3733) with a long, low braincase (~900 cc), a
continuous straight brow torus, a flat receding forehead, a sagittal keel and an angular occipital
torus, a broad, moderately projecting face with a projecting external nose, no chin, short dark
hair and dark skin (inferred), with a hide wrap.

The body is the anatomical human body of nh_neo_hominin.py (human_body). The head is built here
(hominin_head): one smooth metaball surface sculpted from the skull casts and the Kennis (NHM
London) and Moraes forensic restorations, with eyes set in carved orbits under the brow, lids,
a fleshy nose with nostrils, lips and a mouth line, ears and a painted hairline and beard. The
other Homo scripts (habilis, floresiensis, naledi, heidelbergensis) import hominin_head and
install() with their own head parameters. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/homo_erectus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HomoErectus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Euler, Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

STIFF = 1.6     # metaball stiffness: low, so neighbouring parts blend into soft transitions
META_K = math.sqrt(1 - (0.6 / STIFF) ** (1 / 3))   # visible semi-axis / (radius * size) of a lone element

# Head parameters (local units: metres of a real head of a 1.70 m person; x right, -y forward,
# z up, origin at the ear canals).
HEAD = dict(
    scale=1.0,      # head size relative to a 1.70 m human's, times stature / 1.70
    vault=1.0,      # braincase height (sapiens ~1.3, erectus 1.0, australopith ~0.75)
    length=1.0,     # braincase length
    breadth=1.0,    # braincase breadth
    brow=1.0,       # supraorbital torus
    prog=1.0,       # lower-face projection (0 flat sapiens face, 1 erectus, 2 ape)
    nose=1.0,       # external nose projection (0 = flat ape nose)
    nose_w=1.0,     # nose width
    chin=0.0,       # 0 = receding, 1 = sapiens chin
    cheek=1.0,      # cheekbone flare
    jaw=1.0,        # mandible depth and width
    keel=0.6,       # sagittal keel
    crest=0.0,      # sagittal crest (Paranthropus)
    occ=1.0,        # occipital torus
    ear=1.0,
    lips=1.0,       # lip fullness
    pitch=0.0,      # head tilt (deg, + = chin down)
    hair=(0.07, 0.05, 0.04), skin=(0.40, 0.27, 0.20), lip=(0.30, 0.18, 0.15),
    iris=(0.12, 0.07, 0.04), sclera=(0.80, 0.75, 0.68),
    hair_len=0.006,  # thickness of the hair cap (m, local)
    hairline=1.0,    # 1 = forehead hairline; lower values recede it
    beard=0.6,       # 0 none, 1 full beard
    res=0.0014, tris=6000,
)


def metaball_mesh(elems, res, max_tris):
    """Polygonises metaball ellipsoids [(centre, semi-axes, rotation|None, negative)] into one
    smooth bmesh, decimated to about max_tris (as australopithecus_afarensis.metaball_mesh)."""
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
        e.stiffness = STIFF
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


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def head_elements(H):
    """The head as metaball ellipsoids in local units. Returns (elements, lips, nostrils, eye points)."""
    v, L, B = H["vault"], H["length"], H["breadth"]
    br, pg, ns, nw = H["brow"], H["prog"], H["nose"], H["nose_w"]
    ck, jw = H["cheek"], H["jaw"]
    E = []

    def ell(c, ax, rot=None, neg=False):
        E.append((Vector(c), tuple(ax), rot, neg))

    def pair(c, ax, rot=None, neg=False):
        for sx in (-1, 1):
            r = None
            if rot is not None:
                r = Euler((rot[0], sx * rot[1], sx * rot[2])).to_matrix()
            ell((sx * c[0], c[1], c[2]), ax, r, neg)

    # ---- braincase: long and low, broadest low down (the pentagonal back view of erectus)
    top = 0.025 + 0.072 * v
    ell((0, 0.005 * L, 0.025), (0.068 * B, 0.100 * L, 0.072 * v))
    ell((0, 0.025 * L, 0.000), (0.073 * B, 0.085 * L, 0.050))                          # wide low vault
    ell((0, 0.085 * L, -0.008), (0.050 * B, 0.030, 0.028 * H["occ"] + 0.006))           # occipital torus
    if H["keel"] > 0:
        ell((0, 0.000, top - 0.022), (0.010, 0.070 * L, 0.012 + 0.006 * H["keel"]))     # sagittal keel
    if H["crest"] > 0:   # Paranthropus: a low fin of bone and temporalis along the top
        c = H["crest"]
        ell((0, 0.004, top - 0.012 + 0.004 * c), (0.005 + 0.002 * c, 0.055 * L, 0.010 + 0.005 * c))
        pair((0.030 * B, 0.000, top - 0.024), (0.026, 0.055 * L, 0.024))                 # temporalis bulge
    # ---- brow torus: a continuous bar over both orbits, the lateral ends sweeping back
    by = -0.090 * L - 0.004 * pg
    bz = 0.028
    ell((0, by + 0.004, bz), (0.046, 0.014, 0.008 + 0.004 * br))
    pair((0.040, by + 0.014, bz - 0.002), (0.018, 0.016, 0.008 + 0.004 * br))
    # ---- face mass: the whole face as one block set into the skull, then the details on it
    fy = -0.058 - 0.006 * pg
    ell((0, fy, -0.028), (0.047, 0.036, 0.046))
    pair((0.044 + 0.005 * ck, fy + 0.002 - 0.009 * max(0.0, ck - 1.0), -0.008), (0.016 + 0.004 * ck, 0.022, 0.014 + 0.003 * max(0.0, ck - 1.0)))   # cheekbones
    pair((0.055 + 0.004 * ck, -0.026, -0.006), (0.011, 0.028, 0.009))                    # zygomatic arch to the ear
    pair((0.034, fy - 0.020, -0.030), (0.015, 0.013, 0.018))                             # cheek over the canine root
    # ---- nose: bridge from between the eyes to a broad fleshy tip with wings
    nb = by - 0.006
    ell((0, nb + 0.002, 0.010), (0.008 * nw, 0.008, 0.012))                              # nasion
    tip = Vector((0, nb - 0.012 - 0.016 * ns - 0.012 * max(0.0, pg - 1.0), -0.024))
    ell((0, 0.5 * (nb + tip.y) + 0.002, -0.006), (0.007 * nw + 0.001, 0.009, 0.016),
        Euler((math.radians(-28), 0, 0)).to_matrix())                                   # dorsum
    ell(tuple(tip), (0.008 * nw + 0.002, 0.008, 0.008))                                 # tip
    pair((0.013 * nw, tip.y + 0.009, -0.028), (0.007 * nw, 0.007, 0.0065))             # alae
    nostrils = [Vector((sx * 0.007 * nw, tip.y + 0.006 - 0.004 * (1 - min(ns, 1)), -0.0325 + 0.004 * (1 - min(ns, 1)))) for sx in (-1, 1)]
    for n in nostrils:
        ell(tuple(n), (0.0050 * nw, 0.006, 0.0034), neg=True)
    # ---- muzzle: the upper lip region projecting with prognathism, lips, mouth
    my = -0.098 - 0.010 * pg
    ell((0, my + 0.004, -0.046), (0.030, 0.018, 0.020))
    front = my - 0.016
    lips = []
    lf = H["lips"]
    for c, ax in (((0, front + 0.002, -0.0490), (0.019, 0.0065 * lf, 0.0048 * lf)),
                  ((0, front + 0.004, -0.0595), (0.017, 0.0075 * lf, 0.0060 * lf))):
        ell(c, ax)
        lips.append((Vector(c), ax))
    for x in (0.0, 0.008, 0.015):                                                      # mouth line
        pair((x, front + x * 0.4, -0.0542), (0.010, 0.009, 0.0022), neg=True)
    # ---- mandible: receding (or chin), jaw angles
    ell((0, -0.060 - 0.006 * pg, -0.070), (0.044 * jw, 0.048, 0.019 * jw + 0.002))
    ell((0, front + 0.016 - 0.008 * H["chin"], -0.078), (0.020 + 0.004 * H["chin"], 0.013 + 0.004 * H["chin"], 0.013))
    pair((0.048 * jw, -0.018, -0.045), (0.012, 0.026, 0.028 * jw))                    # ramus / masseter
    # ---- ears: rimmed ovals tilted back, with a bowl
    e = H["ear"]
    ex = 0.030 * max(0.0, e - 1.0)   # big ape ears stand further out
    pair((0.074 * B + ex, 0.008, -0.004), (0.0065, 0.016 * e, 0.027 * e), rot=(math.radians(-14), 0, math.radians(22 + 40 * ex / 0.03)))
    pair((0.078 * B + ex, 0.004, -0.006), (0.0040, 0.010 * e, 0.017 * e), rot=(math.radians(-14), 0, math.radians(22 + 40 * ex / 0.03)), neg=True)
    # ---- orbits, carved under the brow
    eyes = [Vector((sx * 0.032, by - 0.002, 0.010)) for sx in (-1, 1)]
    for c in eyes:
        ell(tuple(c), (0.016, 0.012, 0.0115), neg=True)
    # ---- neck
    ell((0, 0.010, -0.065), (0.048, 0.050, 0.050))
    return E, lips, nostrils, eyes, tip


def make_head(H, S, O, neck_world, extra_rot=None):
    """Builds the head mesh and its eyes, mapped by world = O + R @ (local * k).
    extra_rot: an additional 3x3 applied before the intrinsic pitch (the posed body's own
    rotation, e.g. sit_knap's trunk lean + head bow), so the head tilts with the body under REST.
    Returns (list of (bmesh, colour or None))."""
    from mathutils.bvhtree import BVHTree
    k = S / 1.70 * H["scale"]
    R = Euler((math.radians(H["pitch"]), 0, 0)).to_matrix()
    if extra_rot is not None:
        R = extra_rot @ R

    def W(p):
        return O + R @ (Vector(p) * k)

    E, lips, nostrils, eyes, tip = head_elements(H)
    # neck reaching down into the body's neck
    loc = (R.inverted() @ (neck_world - O)) / k
    E.append((Vector((0, 0.5 * (0.020 + loc.y), 0.5 * (-0.060 + loc.z))), (0.042, 0.042, 0.040), None, False))
    E.append((loc, (0.040, 0.040, 0.030), None, False))
    elems = [(W(c), tuple(a * k for a in ax), (R @ rot) if rot is not None else R, neg) for c, ax, rot, neg in E]
    head = metaball_mesh(elems, H["res"] * k, H["tris"])
    # ---- paint by position in local units
    Ri = R.inverted()
    col = head.loops.layers.color.new("Col")
    head.normal_update()
    shag = H["hair_len"]
    hairw = {}
    for vtx in head.verts:
        p = (Ri @ (vtx.co - O)) / k
        x, y, z = abs(p.x), p.y, p.z
        # hairline: across the forehead, up over the ears, low at the nape
        zl = 0.052 + 0.020 * (1 - H["hairline"]) - 0.100 * _smooth(-0.045, 0.075, y)
        if x > 0.050 and -0.020 < y < 0.035:
            zl = max(zl, 0.028)
        w = _smooth(zl - 0.004, zl + 0.006, z)
        bd = H["beard"]
        if bd > 0 and y < 0.010:
            jawline = _smooth(-0.020, -0.040, z) * _smooth(0.020, -0.010, y)
            side = _smooth(0.052, 0.064, x) * _smooth(0.030, -0.030, z) * _smooth(-0.035, -0.020, y) * _smooth(0.030, 0.010, y)   # sideburns
            w = max(w, min(1.0, 1.3 * bd) * max(jawline, side))
        if any((p - c).x ** 2 / (a[0] * 1.1) ** 2 + (p - c).y ** 2 / (a[1] * 1.5) ** 2 + (p - c).z ** 2 / (a[2] * 1.2) ** 2 < 1
               for c, a in lips):
            w = -1.0                                                     # lips
        hairw[vtx] = w
    for vtx, w in hairw.items():
        if w > 0.3:
            n = noise.noise(vtx.co / k * 260.0)
            vtx.co += vtx.normal * k * shag * w * (0.55 + 0.45 * n)
    head.normal_update()
    for f in head.faces:
        f.smooth = True
        for lp in f.loops:
            w = hairw[lp.vert]
            p = lp.vert.co
            if w < 0:
                c = H["lip"]
            else:
                hc = nh.lerp(H["hair"], tuple(min(1, x * 1.6) for x in H["hair"]), 0.5 + 0.5 * noise.noise(p / k * 300.0))
                c = nh.lerp(H["skin"], hc, min(1.0, w))
            pl = (Ri @ (p - O)) / k
            for n in nostrils:
                if (pl - n).length < 0.0042 * H["nose_w"]:
                    c = (0.05, 0.03, 0.025)
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.25), 0.3 * max(0.0, noise.noise(p / k * 40)))
            lp[col] = (c[0], c[1], c[2], 1.0)
    out = [(head, None)]
    tree = BVHTree.FromBMesh(head)
    # ---- nostrils: dark ovals pressed into the surface where the nose actually is (a flat ape
    # nose is easily swallowed by the muzzle in the metaball field)
    for n in nostrils:
        hit, nrm, _i, _d = tree.ray_cast(W(n) + R @ Vector((0, -0.08 * k, 0.012 * k)), (R @ Vector((0, 1, -0.15))).normalized())
        if hit is not None:
            nw = H["nose_w"]
            out.append((nh.ellipsoid(tuple(hit - nrm * 0.0012 * k), (0.0042 * nw * k, 0.0030 * k, 0.0030 * k), subdivisions=2),
                        (0.05, 0.03, 0.025)))
    # ---- eyes in the carved orbits: a white ball, iris and pupil, upper and lower lids
    for e in eyes:
        aim = W(e)
        hit, _n, _i, _d = tree.ray_cast(aim + R @ Vector((0, -0.08 * k, 0)), R @ Vector((0, 1, 0)))
        if hit is None:
            continue
        r = 0.0115 * k
        fwd = (R @ Vector((0.10 if e.x > 0 else -0.10, -1, 0))).normalized()
        up = R @ Vector((0, 0, 1))
        c = hit - fwd * (r - 0.004 * k)    # ball centre: the front of the ball 4 mm proud of the socket floor
        out.append((nh.ellipsoid(tuple(c), (r, r, r), subdivisions=2), H["sclera"]))
        out.append((nh.ellipsoid(tuple(c + fwd * r * 0.80), (r * 0.52, r * 0.52, r * 0.52), subdivisions=2), H["iris"]))
        out.append((nh.ellipsoid(tuple(c + fwd * r * 0.93), (r * 0.24, r * 0.24, r * 0.24), subdivisions=2), (0.01, 0.01, 0.01)))
        out.append((nh.ellipsoid(tuple(c + fwd * r * 0.98 + up * r * 0.28 + Vector((0.3 * r, 0, 0))), (r * 0.10,) * 3, subdivisions=1),
                    (0.95, 0.95, 0.92)))
        lid = tuple(x * 0.82 for x in H["skin"])
        out.append((nh.ellipsoid(tuple(c + up * r * 0.70 + fwd * r * 0.10), (r * 1.18, r * 1.08, r * 0.62), subdivisions=2), lid))
        out.append((nh.ellipsoid(tuple(c - up * r * 0.72 + fwd * r * 0.05), (r * 1.12, r * 1.04, r * 0.48), subdivisions=2), H["skin"]))
    return out


def shape_torso(b, s, SKIN):
    """Rounds the builder's torso: a sloping trapezius from the neck to the shoulders (the
    builder's shoulder line is flat and square), full deltoids that blend into the arm, an
    egg-shaped rib cage that tapers to the waist, and the latissimus wedges under the arms."""
    S = s.stature
    zh = S * s.leg
    z_sh = S * 0.812 - (s.head - 0.062) * S * 0.5
    lean = math.radians(s.stoop)
    ws, wc = s.shoulder / 0.145, s.chest / 0.10

    def C(u, cy=0.0, x=0.0):
        z = zh + (z_sh - zh) * u
        return Vector((x, S * cy - math.sin(lean) * (z - zh), z))
    b.add(nh.ellipsoid(tuple(C(1.12, 0.016)), (S * 0.035, S * 0.034, S * 0.050)), SKIN)               # neck: muscular, not a stalk
    rib = C(0.70, 0.002)
    b.add(nh.ellipsoid(tuple(rib), (S * 0.092 * ws, S * 0.060 * wc, S * 0.125)), SKIN)
    for sx in (-1, 1):
        tr = C(0.98, 0.010, sx * S * 0.052)
        b.add(nh.ellipsoid(tuple(tr), (S * 0.060, S * 0.034, S * 0.024),
                           rotation=Euler((0, math.radians(sx * 24), 0)).to_matrix()), SKIN)          # trapezius
        nk = C(1.08, 0.014, sx * S * 0.028)
        ac = C(0.93, 0.006, sx * S * 0.098 * ws)
        b.add(nh.tube([tuple(nk), tuple(nk.lerp(ac, 0.5) + Vector((0, 0, S * 0.006))), tuple(ac)],
                      [S * 0.028, S * 0.026 * s.bulk, S * 0.024 * s.bulk], sides=12), SKIN)              # trapezius slope
        J = C(0.90, 0.004, sx * S * 0.106 * ws)
        b.add(nh.ellipsoid(tuple(J + Vector((sx * S * 0.004, 0, -S * 0.022))), (S * 0.032 * s.bulk, S * 0.037 * s.bulk, S * 0.052)),
              SKIN)                                                                                     # deltoid
        b.add(nh.ellipsoid(tuple(C(0.62, 0.016, sx * S * 0.070 * ws)), (S * 0.030, S * 0.040, S * 0.090),
                           rotation=Euler((0, math.radians(-sx * 12), 0)).to_matrix()), SKIN)             # latissimus


def coat(bm, col, H, S, wrists):
    """A hair coat over the whole body (australopith grade): every vertex away from the hands
    and the soles is pushed out a little and painted with the coat colour, darker at the roots."""
    fur, ln = H["fur"], H.get("fur_len", 0.006) * S
    tip = tuple(min(1.0, c * 1.7) for c in fur)
    bm.normal_update()
    w = {}
    for v in bm.verts:
        bare = v.co.z < S * 0.035 or any((v.co - c).length < S * 0.055 for c in wrists)
        w[v] = 0.0 if bare else 1.0
    for v in bm.verts:
        if w[v] > 0:
            v.co += v.normal * ln * (0.5 + 0.5 * noise.noise(v.co * (90.0 / S)))
    for f in bm.faces:
        for lp in f.loops:
            if w[lp.vert] > 0:
                p = lp.vert.co
                c = nh.lerp(fur, tip, 0.35 + 0.35 * noise.noise(p * (140.0 / S)))
                c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.35), max(0.0, noise.noise(p * (35.0 / S))))
                lp[col] = (c[0], c[1], c[2], 1.0)


def install(spec, head):
    """Builds `spec` with nh_neo_hominin's human body and this module's head instead of the
    builder's head, hair cap and eyes."""
    st = {}

    def no_head(b, s, hc, hr, HAIR, SKIN):
        st["hc"], st["hr"] = hc, hr
        if s.pose == "sit_knap":
            # The caller wraps this whole hook's b.add in Mh (trunk lean + the EXTRA head bow,
            # since it is normally genuine head geometry that should bow with it); shape_torso's
            # output is torso/shoulder anatomy though (trapezius, deltoid, lats, buttock, neck),
            # which must follow the trunk's lean (M) only, like the main body's own shoulder bits
            # (added via add_trunk in nh_neo_hominin.build_human) - so pre-undo the head bow about
            # the same pivot (nb, the neck-base point) nh_neo_hominin uses for Mh, here rebuilt
            # from the Spec the same way (it isn't passed to this hook).
            S = s.stature
            zh = S * s.leg
            z_sh = S * 0.812 - (s.head - 0.062) * S * 0.5
            lean = math.radians(s.stoop)
            nb = Vector((0, S * 0.012 - math.sin(lean) * (z_sh - zh), z_sh))
            undo_bow = (Matrix.Translation(nb) @ Matrix.Rotation(math.radians(-q.SIT_BOW), 4, 'X')
                        @ Matrix.Translation(-nb))
            tb = nh.MeshBuilder()
            shape_torso(tb, s, SKIN)
            b.add(nh.transform(tb.bm, undo_bow))
        else:
            shape_torso(b, s, SKIN)

    q.human_head = no_head
    wrists = []
    orig_hand = q._hand

    def hand(b, fine, s, S, W, d, sx, SKIN):
        wrists.append(W + d * S * 0.045)
        return orig_hand(b, fine, s, S, W, d, sx, SKIN)
    q._hand = hand
    q._hair = lambda *a, **kw: None
    q.human_eyes = lambda *a, **kw: None
    orig_to = nh.MeshBuilder.to_object
    orig_finish = q._finish

    def finish(b, s, S, zh, hc, hr, fine=None, head_rot=None, props=()):
        H = dict(HEAD, **head)
        k = S / 1.70 * H["scale"]
        top = 0.088 * H["vault"] + 0.010 + H["hair_len"]
        # O and neck are placed by a small, fixed LOCAL offset from hc (tuned once for the
        # standing pose, where hc.z happens to sit near S - top*k already); under REST, hc
        # arrives already posed (translated + rotated by the body's sit_knap frame) and
        # head_rot carries that rotation alone, so the same local offset is rotated by it
        # instead of being re-derived from the (now irrelevant) standing stature S directly -
        # otherwise the head would stay pinned near standing height while the body sits down.
        Rh = head_rot if head_rot is not None else Matrix.Identity(3)
        hc_stand_z = S - (0.67 + 0.28 * s.vault) * hr - S * 0.01   # nh_neo_hominin.build_human()'s own hc.z formula
        off = Vector((0, 0.004 * k, (S - (top - 0.002) * k) - hc_stand_z))
        O = hc + Rh @ off
        neck = hc + Rh @ Vector((0, hr * 0.25, -hr * 0.70))
        parts = make_head(H, S, O, neck, extra_rot=head_rot)

        def to_object(self, name):
            if H.get("fur"):
                coat(self.bm, self.col, H, S, wrists)
            for bm, c in parts:
                self.add(bm, c)
            return orig_to(self, name)
        nh.MeshBuilder.to_object = to_object
        try:
            return orig_finish(b, s, S, zh, hc, hr, fine, head_rot=head_rot, props=props)
        finally:
            nh.MeshBuilder.to_object = orig_to
    q._finish = finish


REST = "--rest" in sys.argv   # seated, knapping a stone (HomoErectusRest.fbx); the same generic
                              # sit_knap pose nh_neo_hominin.py built for homo_sapiens.py, made to
                              # work with this module's sculpted head via install()'s finish() above

SPEC = q.Spec(
    name="HomoErectus",
    stature=1.65, leg=0.485, arm=0.42, shoulder=0.148, hip=0.110, chest=0.108, belly=0.95, bulk=1.08, waist=0.95,
    head=0.066, muzzle=0.2, brow=1.0, forehead=0.0, stoop=2, toe_splay=0.0, fur=0.0,
    hair=(0.13, 0.08, 0.05), skin=(0.44, 0.29, 0.21), wrap=(0.42, 0.30, 0.18), shag=0.0,
    sclera=(0.86, 0.82, 0.76), eye=0.15, eye_sink=0.03, nose=1.1,
    chin=0.0, midface=0.6, vault=0.5, bun=0.4, beard=0.0, long_hair=0.0,
    human_face=True, human_body=True, muscles=True, max_tris=4200, voxel=0.010, fine_tris=3000,
)
if REST:
    SPEC.name += "Rest"
    SPEC.pose = "sit_knap"

HEAD_ERECTUS = dict(pitch=5, vault=1.0, length=1.04, breadth=1.0, brow=1.0, prog=1.0, nose=1.0, chin=0.0, cheek=1.0,
                    jaw=1.05, keel=0.0, occ=1.0, hair=(0.07, 0.05, 0.04), skin=(0.40, 0.27, 0.20),
                    lip=(0.31, 0.19, 0.16), beard=0.5)

if __name__ == "__main__":
    install(SPEC, HEAD_ERECTUS)
    q.main(SPEC)
