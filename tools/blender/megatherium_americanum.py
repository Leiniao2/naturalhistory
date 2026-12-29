"""
Procedural Megatherium americanum (giant ground sloth, Pleistocene South America)
for map colonies.

The largest of the ground sloths, about 6 m long and as heavy as an elephant, from
the Pleistocene pampas and open country of South America. Uses the helpers of the
shared Megatherium recipe (nh_megatherium.py) but builds its own trunk, head and hind
legs here (model-iterate dossier tools/dossiers/animals/megatherium_americanum.md):

- the head is carried at shoulder level on a thick neck (as in the quadrupedal mounts
  and life restorations), not hung below the chest; the skull is narrow with a short
  snout, a prehensile upper lip and the very deep lower jaw with its ventral flange;
- the trunk is pear-shaped: narrow chest, deep barrel, and an enormous pelvis whose
  flaring ilia make the hips about twice as wide as the chest and the highest point;
- the hind legs are short, massive columns that grow out of the flanks (no separate
  thigh, knee and calf balls), standing on long feet turned onto their outer edges with
  a projecting heel and the big claw of digit III curled inward;
- the forelimbs are long; the hands walk on their outer edges with claws folded in;
- a thick conical tail; a dense, fine coat (hair is inferred) rather than coarse lumps.

Usage:
  blender --background --python tools/blender/megatherium_americanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegatheriumAmericanum.fbx
Faces -Y, pivot on the ground. About 2 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_megatherium as meg  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

oriented, smooth_tube, claw = meg.oriented, meg.smooth_tube, meg.claw
TAG_COAT, TAG_SKIN = meg.TAG_COAT, meg.TAG_SKIN
STRIDE = meg.STRIDE

SPEC = meg.MegatheriumSpec(
    name="MegatheriumAmericanum",
    voxel=0.0085, max_tris=20000,
    bulk=1.0, hip_w=1.06, fore_len=1.0, hind_thick=1.05,
    head_k=0.95, snout_len=1.0, tail_k=1.05, hair_len=0.75, claw_k=1.0,
    # warmer, lighter brown with pale tips (sphenaphinae / Knight / Heureka restorations; inferred)
    coat=(0.40, 0.28, 0.17), coat_tip=(0.60, 0.47, 0.31), underfur=(0.21, 0.14, 0.09),
    face=(0.27, 0.20, 0.14), claw=(0.40, 0.35, 0.29), claw_tip=(0.14, 0.12, 0.10),
)

HEAD = Vector((0, -0.86, 0.76))


def head_c(s):
    return HEAD.copy()


def strand(co):
    """Fine hanging hair locks: narrow across, long downward; a broad low-frequency term
    only shades them, so the coat reads as combed hair, not as lumps."""
    u = noise.noise(Vector((co.x * 180.0, co.y * 180.0, co.z * 5.0)))
    f = noise.noise(Vector((co.x * 420.0, co.y * 420.0, co.z * 14.0)))
    return max(0.0, min(1.0, 0.5 + 0.45 * u + 0.3 * f))


_hair_amount = meg.hair_amount


def hair_amount(s, co, n):
    """The shared coat lengths, but short and smooth on the muzzle, lips and round the eyes
    (long locks broke them into cracks); cheeks, jaw and throat keep a full coat."""
    h = head_c(s)
    d = (co - (h + Vector((0, -0.16, -0.025)) * s.head_k)).length
    k = 0.1 + 0.9 * nh.smoothstep(0.05, 0.10, d)
    for sx in (-1, 1):
        k *= 0.3 + 0.7 * nh.smoothstep(0.02, 0.045, (co - (h + Vector((sx * 0.058, -0.025, 0.036)) * s.head_k)).length)
    face = 1.0 - nh.smoothstep(0.10, 0.22, (co - h).length)
    return _hair_amount(s, co, n) / (1.0 - 0.8 * face) * k * (1.0 - 0.45 * face)


# the shared sculpt/paint/detail helpers look these up at call time
meg.head_c = head_c
meg.strand = strand
meg.hair_amount = hair_amount


# trunk cross-sections (y, half-width, half-depth, centre z), chest to rump: a narrow deep chest,
# the barrel, and the enormous pelvis (ilia ~1.9x the rear rib cage, MNHN rear view) as the
# widest and highest part, rounding off into the tail root
TRUNK = [(-0.52, 0.15, 0.17, 0.69), (-0.42, 0.19, 0.22, 0.67), (-0.28, 0.225, 0.26, 0.65),
         (-0.12, 0.265, 0.28, 0.645), (0.04, 0.30, 0.29, 0.66), (0.18, 0.345, 0.295, 0.685),
         (0.31, 0.355, 0.285, 0.70), (0.43, 0.31, 0.25, 0.685), (0.53, 0.23, 0.20, 0.655)]


def torso(b, s):
    """The trunk as a dense run of overlapping ellipsoids interpolated through TRUNK, so the
    fused surface is one smooth loft (separate chest/barrel/pelvis balls read as segments
    from above)."""
    k, w = s.bulk, s.hip_w
    rows = meg.catmull([(y, hw, hd, z) for y, hw, hd, z in TRUNK], 4)
    for y, hw, hd, z in rows:
        hipk = w if y > 0.05 else 1.0 + (w - 1.0) * max(0.0, (y + 0.15) / 0.2)
        b.add(oriented((0, y, z), (hw * k * hipk, 0.07, hd * k), segments=28, rings=16), TAG_COAT)
    b.add(oriented((0, -0.02, 0.43), (0.20 * k, 0.34, 0.09)), TAG_COAT)                     # belly fringe
    # thick neck rising forward so the head is carried at shoulder level
    h = head_c(s)
    b.add(smooth_tube([(0, -0.48, 0.70), (0, -0.62, 0.74), (0, h.y + 0.06, h.z + 0.005)],
                      [0.16 * k, 0.125, 0.098 * s.head_k], sides=18), TAG_COAT)
    # nape and throat fill the step behind the skull, so the head grows out of the neck
    b.add(oriented((0, h.y + 0.10, h.z + 0.005), (0.085, 0.07, 0.092), segments=24, rings=16), TAG_COAT)
    b.add(oriented((0, h.y + 0.07, h.z - 0.055), (0.065, 0.08, 0.06)), TAG_COAT)


def head(b, s):
    """Sloth face on a Megatherium skull (skull casts NHM/MNHN, Heureka life model, sphenaphinae
    restoration): a long low cranium, a tapering snout ending in a blunt bare nose pad with a
    prehensile upper lip that overhangs the shorter lower lip, the zygomatic arch (its
    descending process under the masseter) giving a long flat cheek below the eye, the very deep lower jaw with a
    convex ventral margin under the tooth row, small eyes high on the side under the low
    cranial roof, and small rounded ears."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len

    def p(x, y, z):
        return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk

    def r(*v):
        return tuple(c * hk for c in v)

    b.add(oriented(p(0, 0.03, 0.02), r(0.056, 0.10, 0.060), pitch=-4, segments=28, rings=20), TAG_COAT)  # cranium
    b.add(oriented(p(0, 0.075, 0.035), r(0.05, 0.05, 0.05)), TAG_COAT)                                   # occiput
    # snout: tapers in width more than in depth; top line runs straight down to the nose
    b.add(smooth_tube([p(0, -0.03, 0.025), p(0, -0.11, 0.008), p(0, -0.175, -0.012)],
                      [0.050 * hk, 0.039 * hk, 0.027 * hk], sides=20, scale_xy=(0.74, 1.0)), TAG_COAT)
    b.add(oriented(p(0, -0.075, 0.000), r(0.044, 0.07, 0.042)), TAG_COAT)                   # snout base into the cheeks
    b.add(oriented(p(0, -0.190, 0.000), r(0.016, 0.020, 0.014), pitch=18), TAG_SKIN)                 # bare nose pad
    b.add(oriented(p(0, -0.184, -0.031), r(0.020, 0.026, 0.018), pitch=-10), TAG_SKIN)      # prehensile upper lip
    # lower jaw: deep, with the convex ventral flange under the tooth row (below the eye)
    b.add(oriented(p(0, -0.065, -0.055), r(0.040, 0.105, 0.045), pitch=6, segments=24, rings=16), TAG_COAT)
    b.add(oriented(p(0, -0.035, -0.090), r(0.034, 0.070, 0.038)), TAG_COAT)                 # flange
    b.add(oriented(p(0, -0.148, -0.055), r(0.018, 0.034, 0.015), pitch=8), TAG_SKIN)       # lower lip (short)
    b.add(oriented(p(0, 0.03, -0.045), r(0.050, 0.045, 0.050)), TAG_COAT)                   # jaw angle to throat
    for sx in (-1, 1):
        b.add(oriented(p(sx * 0.040, -0.030, -0.012), r(0.020, 0.075, 0.034), pitch=-8), TAG_COAT)    # zygomatic arch + masseter
        b.add(oriented(p(sx * 0.062, 0.088, 0.050), r(0.012, 0.027, 0.030), roll=sx * 35, yaw=sx * 20),
              TAG_COAT)                                                                      # small rounded ears


def head_details(tree, s):
    """Crisp face parts on the fused head: eyes in sockets under the brow, nostrils on the
    bare pad, and the mouth line between the overhanging upper lip and the lower lip."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len

    def p(x, y, z):
        return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk

    def snap(q):
        hit, n, _i, _d = tree.find_nearest(q)
        return hit, n

    out, eyes = [], []
    for sx in (-1, 1):
        hit, n = snap(p(sx * 0.060, -0.025, 0.036))
        eyes.append((hit, n))
        hit, n = snap(p(sx * 0.012, -0.207, 0.004))   # comma-slit nostril, opening forward and out
        bm = nh.ellipsoid((0, 0, 0), (0.0026 * hk, 0.0035 * hk, 0.0068 * hk), subdivisions=2)
        nh.transform(bm, Matrix.Translation(hit - n * 0.0015) @ Matrix.Rotation(sx * -0.5, 4, "Y"))
        out.append((bm, (0.04, 0.03, 0.03)))
    return out, eyes


def small_eye(mb, at, out, r, skin, iris=(0.07, 0.04, 0.025)):
    """A small glossy eye at a low polygon count, sitting in the socket carved by sculpt_face:
    near-black iris, pupil looking out and forward, and a catchlight (the lid is the carved
    brow above it)."""
    out, fwd, up = out.normalized(), Vector((0, -1, 0)), Vector((0, 0, 1))
    at = at - out * r * 0.1                            # bulge just out of the socket
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3), (r, r, r * 0.9), subdivisions=2), iris)
    look = (out * 0.75 + fwd * 0.45).normalized()
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + look * r * 0.6), (r * 0.5,) * 3, subdivisions=1),
           (0.01, 0.01, 0.01))
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.3 + (look + up * 0.55 + fwd * 0.2).normalized() * r * 0.93),
                        (r * 0.14,) * 3, subdivisions=1), (0.9, 0.9, 0.86))


def gape_z(fy):
    """Height of the mouth line (head-local, / head_k) at fy = distance forward of the head centre."""
    return -0.044 - 0.006 * nh.smoothstep(0.14, 0.19, fy)


def sculpt_face(bm, s):
    """Carves what primitives can't give on the fused head: eye sockets under the brow and the
    mouth line, a crease where the prehensile upper lip overhangs the lower lip, which is set
    back a little."""
    h, hk = head_c(s), s.head_k
    bm.normal_update()
    moves = []
    for v in bm.verts:
        d = (v.co - h) / hk
        if d.length > 0.28:
            continue
        m = 0.0
        for sx in (-1, 1):
            e = Vector((sx * 0.058, -0.025, 0.036))
            q = (d - e).length / 0.024
            if q < 1.0:
                m += 0.007 * (1.0 - q * q) ** 2
        fy = -d.y
        if 0.115 < fy < 0.215:
            g = d.z - gape_z(fy)
            fade = nh.smoothstep(0.115, 0.135, fy)
            if abs(g) < 0.006:
                m += 0.006 * fade * (1.0 - (g / 0.006) ** 2)
            elif -0.016 < g < 0:                       # lower lip just under the gape sits back
                m += 0.002 * fade * (1.0 + g / 0.016)
        if m > 0.0:
            moves.append((v, v.normal * (-m * hk)))
    for v, dv in moves:
        v.co += dv
    # soften the carved creases so they read as lips and lids, not torn edges
    region = [v for v, _dv in moves]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=region, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def face_paint(bm, s):
    """Sloth face colouring: bare grey muzzle and lips, a dark mask round the small eyes, the
    rest of the face a little darker than the coat."""
    col = bm.loops.layers.color["Col"]
    h, hk, sl = head_c(s), s.head_k, s.snout_len
    muzzle = (0.30, 0.27, 0.25)
    mask = (0.10, 0.07, 0.05)
    nose = (0.09, 0.08, 0.08)
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            d = co - h
            if d.length > 0.3:
                continue
            c = Vector(l[col][:3])
            fy = -d.y / (hk * sl)                     # how far forward along the snout
            bare = nh.smoothstep(0.16, 0.19, fy) + nh.smoothstep(0.12, 0.15, fy) * nh.smoothstep(-0.025, -0.04, d.z / hk) * nh.smoothstep(-0.085, -0.068, d.z / hk)
            c = c.lerp(Vector(muzzle), 0.85 * min(1.0, bare))
            c = c.lerp(Vector(nose), 0.8 * nh.smoothstep(0.185, 0.20, fy) * nh.smoothstep(-0.03, -0.01, d.z))
            for sx in (-1, 1):
                e = Vector((sx * 0.058, -0.025, 0.036)) * hk
                q = d - e
                q.y *= 0.7 if q.y > 0 else 1.0                 # the mask trails back a little
                k = 1.0 - nh.smoothstep(0.02, 0.05, q.length)
                c = c.lerp(Vector(mask), 0.85 * k)
            # mouth line: the gape under the overhanging upper lip, from the lip corner forward
            g = abs(d.z / hk - gape_z(fy))
            if 0.12 < fy < 0.22:
                c = c.lerp(Vector((0.06, 0.045, 0.04)), 0.7 * (1.0 - nh.smoothstep(0.002, 0.007, g)))
            l[col] = (c.x, c.y, c.z, l[col][3])


def paint(bm, s):
    """Coat colour: an even warm brown with pale hair tips on the back and flanks, darker belly
    shading, lower legs and face; only fine, vertically streaked variation (the shared paint's
    coarse mottling read as blotches)."""
    col = bm.loops.layers.color["Col"]
    w = meg.skin_weight(bm)
    h = head_c(s)
    vc = {}
    for v in bm.verts:
        co, n = v.co, v.normal
        st = noise.noise(Vector((co.x * 240.0, co.y * 240.0, co.z * 8.0)))
        c = nh.lerp(s.coat, s.coat_tip, max(0.0, 0.35 * st + 0.25) * (0.5 + 0.5 * max(0.0, n.z)))
        c = nh.lerp(c, s.underfur, max(0.0, -0.35 * st))
        c = nh.lerp(c, s.underfur, 0.45 * nh.smoothstep(-0.1, -0.8, n.z))          # shaded belly
        c = nh.lerp(c, s.underfur, 0.5 * (1.0 - nh.smoothstep(0.06, 0.30, co.z)))  # dark lower legs
        c = nh.lerp(c, s.face, 0.6 * (1.0 - nh.smoothstep(0.12, 0.22, (co - h).length)))
        c = nh.lerp(c, s.coat_tip, 0.08 * noise.noise(co * 3.0))
        c = nh.lerp(c, s.skin, nh.smoothstep(0.35, 0.65, w[v]))
        vc[v] = c
    for f in bm.faces:
        for l in f.loops:
            c = vc[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)


def decimate_face(bm, max_tris):
    """Decimates the body more than the face (the head keeps its finer remesh)."""
    import bpy
    h = head_c(SPEC)
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    g = obj.vertex_groups.new(name="keep")
    nf = 0
    for v in mesh.vertices:
        keep = 1.0 - nh.smoothstep(0.16, 0.24, (v.co - (h + Vector((0, -0.05, 0)))).length)
        nf += keep > 0.5
        g.add([v.index], 1.0 - 0.85 * keep, "REPLACE")
    mod = obj.modifiers.new("dec", "DECIMATE")
    # the face (~2 tris per vertex) is kept at about 1/1.3 of its density; the body takes the rest
    face_t = 2 * nf * 0.75
    mod.ratio = min(1.0, max(0.02, (max_tris - face_t) / max(n - 2 * nf, 1)))
    mod.vertex_group = "keep"
    mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh_from(obj.evaluated_get(dg))
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def bmesh_from(ev):
    import bmesh
    out = bmesh.new()
    out.from_mesh(ev.to_mesh())
    return out


def fore_limb(b, out, s, sx):
    """Long arm tapering to a narrow hand that rests on its outer (fifth-digit) edge; the three
    big claws of digits II-IV hang from the front of the hand and hook back under it, clear of
    the ground (manus of the MNHN/NHM mounts; Knight's restoration)."""
    L = s.fore_len
    st = STRIDE["lf" if sx < 0 else "rf"]
    x = sx * 0.19 * s.bulk
    sh = Vector((x, -0.42, 0.66))
    el = Vector((x * 1.18, -0.37, 0.62 - 0.27 * L))
    wr = Vector((x * 1.22, -0.46 + st, 0.13))
    b.add(smooth_tube([tuple(sh), tuple((sh + el) * 0.5 + Vector((sx * 0.01, 0.01, 0))), tuple(el)],
                      [0.115, 0.10, 0.085], sides=16), TAG_COAT)                            # upper arm
    # rounded shoulder cap: the arm tube's end would otherwise stand out as a flat-topped post
    b.add(oriented((x * 0.92, -0.43, 0.68), (0.11, 0.13, 0.12)), TAG_COAT)
    b.add(oriented((x * 1.04, -0.40, 0.52), (0.09, 0.11, 0.16), roll=sx * 10), TAG_COAT)   # deltoid/triceps
    mid = (el + wr) * 0.5 + Vector((0, -0.012, 0))
    b.add(smooth_tube([tuple(el), tuple(mid), tuple(wr)], [0.085, 0.072, 0.052], sides=16), TAG_COAT)  # forearm
    b.add(oriented(tuple(el.lerp(wr, 0.3) + Vector((0, -0.01, 0))), (0.065, 0.07, 0.10)), TAG_COAT)  # forearm flexors
    # the hand: long and narrow, rolled onto its outer edge
    hc = Vector((wr.x + sx * 0.010, wr.y - 0.065, 0.058))
    b.add(smooth_tube([tuple(wr), tuple(hc), tuple(hc + Vector((-sx * 0.006, -0.065, -0.006)))],
                      [0.052, 0.050, 0.040], sides=16, scale_xy=(0.75, 1.0)), TAG_COAT)
    b.add(oriented((hc.x + sx * 0.026, hc.y - 0.01, 0.024), (0.026, 0.10, 0.024), roll=sx * -10), TAG_SKIN)  # outer-edge pad
    ck = s.claw_k
    for i, (dx, ln, r) in enumerate(((-0.020, 0.15, 0.020), (0.0, 0.19, 0.024), (0.020, 0.16, 0.021))):
        base = Vector((hc.x - sx * (0.012 + dx * 0.6), hc.y - 0.10 + abs(dx) * 0.6, 0.068 - 0.004 * i))
        # out and down from the knuckles, then hooked back under the palm
        out.append((claw(base, (-sx * 0.25, -0.75, -0.6), ln * ck, r * ck, 150, (-1.0, 0.0, 0.0)), s))


def hind_limb(b, out, s, sx):
    """Short, massive column growing out of the flank; long foot on its outer edge."""
    t = s.hind_thick
    st = STRIDE["lh" if sx < 0 else "rh"]
    x = sx * 0.29 * s.bulk * s.hip_w
    hip = Vector((x * 0.72, 0.26, 0.68))  # inside the pelvis contour (thighs were side slabs from the front)
    knee = Vector((x * 0.95, 0.22 + st * 0.3, 0.36))
    ank = Vector((x * 0.98, 0.30 + st, 0.11))
    # one continuous, broad thigh-to-shank column (flattened side to side like the real femur)
    b.add(smooth_tube([tuple(hip), tuple(knee), tuple(ank)], [0.17 * t, 0.135 * t, 0.095 * t],
                      steps=6, sides=18, scale_xy=(0.92, 1.0)), TAG_COAT)
    b.add(oriented((x * 0.80, 0.27, 0.54), (0.13 * t, 0.20, 0.21 * t), pitch=-8), TAG_COAT)  # thigh mass
    # long foot on its outer edge, with the heel (calcaneus) projecting behind the ankle
    fc = Vector((x * 1.0 + sx * 0.01, 0.22 + st, 0.05))
    b.add(oriented(tuple(fc), (0.07 * t, 0.17, 0.055), roll=sx * -14), TAG_COAT)
    b.add(oriented((fc.x, fc.y + 0.15, 0.07), (0.055 * t, 0.06, 0.06)), TAG_COAT)          # heel
    b.add(oriented((fc.x + sx * 0.03, fc.y + 0.02, 0.02), (0.035, 0.17, 0.02)), TAG_SKIN)  # outer sole
    ck = s.claw_k
    base = Vector((fc.x - sx * 0.03, fc.y - 0.13, 0.055))
    out.append((claw(base, (-sx * 0.35, -0.75, -0.3), 0.19 * ck, 0.026 * ck, 130, (0.0, 0.0, -sx * 1.0)), s))
    base = Vector((fc.x - sx * 0.005, fc.y - 0.15, 0.05))
    out.append((claw(base, (-sx * 0.1, -0.9, -0.3), 0.07 * ck, 0.012 * ck, 90, (sx * 1.0, 0.0, 0.0)), s))


def build():
    s = SPEC
    b = nh.MeshBuilder()
    claws = []
    torso(b, s)
    head(b, s)
    for sx in (-1, 1):
        fore_limb(b, claws, s, sx)
        hind_limb(b, claws, s, sx)
    meg.tail(b, s)
    fused = b.fuse(voxel=s.voxel, smooth=6, smooth_factor=0.5)
    w = meg.skin_weight(fused)
    meg.shaggy(fused, w, s)
    sculpt_face(fused, s)
    fused = decimate_face(fused, s.max_tris + 2200)  # the estimate undershoots by ~4k
    paint(fused, s)
    face_paint(fused, s)
    tree = BVHTree.FromBMesh(fused)
    extra, eyes = head_details(tree, s)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for bm, c in extra:
        mb.add(bm, c)
    for at, n in eyes:
        small_eye(mb, at, n, 0.012 * s.head_k, (0.10, 0.07, 0.05))
    for bm, _s in claws:
        bm.verts.ensure_lookup_table()
        base = bm.verts[0].co.copy()
        mb.add(bm, meg.paint_claw(bm, s, base), alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s.name, roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MegatheriumAmericanum", ground=(0.52, 0.48, 0.30),
           views=((35, 20), (-90, 6), (0, 8), (20, 60)))
