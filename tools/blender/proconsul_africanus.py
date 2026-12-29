"""
Procedural Proconsul africanus (Early Miocene of East Africa, ~20-17 Ma) for map
colonies: an early ape, close to the split between apes and Old World monkeys.

A baboon-sized (~10-18 kg), tailless primate. The skeleton (KNM-RU 2036, P.
heseloni; Walker & Pickford, Ward 1993) shows a monkey-like, pronograde
above-branch quadruped: a long flexible back, a narrow chest, arms a little
shorter than the legs (intermembral index ~87-89), palms flat on the branch
(palmigrade), grasping feet with a big toe set apart, and no tail. The skull
is ape-like: a rounded vault without a brow ridge, a moderately projecting
muzzle and big canines in males. So it is shown walking on all fours with a
nearly level back rising a little to the hips, slender limbs, a small round
head carried forward at shoulder level, small ears and no tail.
Dark grey-brown fur and a bare dark-grey face are inferred (as in most
restorations, after chimpanzees and large monkeys).

One seamless fused body (custom geometry, after sivapithecus_indicus.py) with
fur displaced into the surface, repainted by region tags; crisp eyes,
nostrils, mouth line and nails on top. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proconsul_africanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProconsulAfricanus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "ProconsulAfricanus"

FUR = (0.25, 0.18, 0.12)          # dark grey-brown fur (inferred)
FUR_DARK = (0.14, 0.10, 0.07)
FUR_SHEEN = (0.38, 0.29, 0.20)
SKIN = (0.25, 0.22, 0.21)         # bare dark grey face, palms and soles
SKIN_DARK = (0.15, 0.13, 0.12)
LIP = (0.32, 0.27, 0.25)
EYE = (0.22, 0.13, 0.06)
PUPIL = (0.02, 0.015, 0.01)
NOSTRIL = (0.05, 0.04, 0.04)
NAIL = (0.28, 0.24, 0.20)

TAG_FUR = (0.0, 0.0, 0.0)
TAG_SKIN = (1.0, 0.0, 0.0)

VOXEL = 0.0095        # body resolution (smoothing is matched to it)
FACE_VOXEL = 0.0042   # remesh resolution; the head keeps it, the body is decimated harder
MAX_TRIS = 15500
FACE_KEEP = 0.17      # share of the fine remesh kept on the face

HEAD_C = Vector((0.0, -0.51, 0.565))
HEAD_S = 1.05
SH_Z = 0.49    # shoulder height of the trunk axis
HIP_Z = 0.51   # hips a touch higher: legs longer than arms


def h(x, y, z):
    return HEAD_C + Vector((x, y, z)) * HEAD_S


def hr(*r):
    return tuple(v * HEAD_S for v in r)


# ---------------------------------------------------------------- fused body parts

def body_parts():
    parts = []
    # long, slim, flexible monkey-like trunk: narrow chest, long loins, rounded rump
    torso = [(0, -0.37, SH_Z + 0.01), (0, -0.28, SH_Z + 0.02), (0, -0.10, SH_Z + 0.01),
             (0, 0.06, HIP_Z + 0.0), (0, 0.20, HIP_Z + 0.02), (0, 0.29, HIP_Z - 0.01)]
    parts.append((nh.tube(torso, [0.10, 0.13, 0.12, 0.105, 0.115, 0.06], sides=22,
                          scale_xy=(0.86, 1.15)), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.25, SH_Z - 0.02), (0.12, 0.14, 0.16), subdivisions=3), TAG_FUR))  # deep chest
    parts.append((nh.ellipsoid((0, 0.21, HIP_Z + 0.0), (0.095, 0.10, 0.12), subdivisions=3), TAG_FUR))  # rump
    parts.append((nh.ellipsoid((0, 0.255, HIP_Z - 0.015), (0.088, 0.075, 0.1), subdivisions=3), TAG_FUR))  # rounded buttocks (no flat tube cap)
    parts.append((nh.ellipsoid((0, 0.02, HIP_Z - 0.04), (0.09, 0.17, 0.115), subdivisions=3), TAG_FUR))  # belly
    for sx in (-1, 1):
        parts.append((nh.ellipsoid((sx * 0.085, -0.29, SH_Z + 0.02), (0.065, 0.09, 0.09), subdivisions=3), TAG_FUR))
    # short neck, head carried forward at shoulder level
    parts.append((nh.tube([(0, -0.32, SH_Z + 0.05), (0, -0.40, SH_Z + 0.08), h(0, 0.05, -0.01)],
                          [0.092, 0.08, 0.068], sides=14), TAG_FUR))
    parts += head_parts()
    for sx in (-1, 1):
        parts += arm(sx)
        parts += leg(sx)
    return parts


def head_parts():
    """Chimp-like early-ape face after the Zurich/Tubingen skulls (KNM-RU 7290 casts) and the
    restorations: rounded vault, a wide flat upper face with big forward-facing orbits under a
    thin continuous brow bar (no torus), narrow nasal bridge, a moderately projecting muzzle
    with a convex upper lip, a flat nose at the top of the muzzle, a deep jaw, and round ears
    at eye level on the side of the head."""
    p = []
    rx = lambda d: Matrix.Rotation(math.radians(d), 4, "X")  # noqa: E731
    # rounded cranial vault, low behind
    p.append((nh.ellipsoid(h(0, 0.035, 0.028), hr(0.068, 0.084, 0.07), subdivisions=4), TAG_FUR))
    p.append((nh.ellipsoid(h(0, -0.012, 0.042), hr(0.06, 0.062, 0.052), subdivisions=3), TAG_FUR))  # forehead dome
    # wide, flattish upper face carrying the orbits
    p.append((nh.ellipsoid(h(0, -0.046, 0.006), hr(0.063, 0.036, 0.042), subdivisions=4), TAG_SKIN))
    # thin continuous supraorbital bar
    p.append((nh.tube([h(-0.056, -0.05, 0.024), h(-0.042, -0.067, 0.037), h(-0.02, -0.076, 0.041),
                       h(0, -0.074, 0.037), h(0.02, -0.076, 0.041), h(0.042, -0.067, 0.037),
                       h(0.056, -0.05, 0.024)],
                      [0.004, 0.008, 0.0095, 0.008, 0.0095, 0.008, 0.004], sides=10, scale_xy=(1.0, 0.65)), TAG_SKIN))
    # cheekbones under and outside the orbits
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.04, -0.058, -0.016), hr(0.015, 0.017, 0.011), subdivisions=3), TAG_SKIN))
    # narrow nasal bridge sloping down to the nose
    p.append((nh.tube([h(0, -0.081, 0.02), h(0, -0.098, -0.004), h(0, -0.118, -0.026)],
                      [0.011, 0.013, 0.017], sides=10, scale_xy=(1.15, 0.9)), TAG_SKIN))
    # moderately projecting muzzle, rounded, narrower than the upper face
    p.append((nh.ellipsoid(h(0, -0.096, -0.046), hr(0.045, 0.05, 0.036), subdivisions=4, rotation=rx(-6)), TAG_SKIN))
    # convex upper lip (chimp-like), meeting the lower lip at the mouth line
    p.append((nh.ellipsoid(h(0, -0.124, -0.06), hr(0.04, 0.03, 0.019), subdivisions=3), TAG_SKIN))
    # lower lip and receding chin
    p.append((nh.ellipsoid(h(0, -0.112, -0.083), hr(0.034, 0.03, 0.015), subdivisions=3), TAG_SKIN))
    # deep mandible
    p.append((nh.ellipsoid(h(0, -0.078, -0.072), hr(0.04, 0.045, 0.026), subdivisions=3), TAG_SKIN))
    for sx in (-1, 1):  # mandible body back to the jaw angle, then the ramus up under the ear
        p.append((nh.tube([h(sx * 0.02, -0.098, -0.082), h(sx * 0.036, -0.055, -0.072),
                           h(sx * 0.041, -0.018, -0.058), h(sx * 0.045, 0.0, -0.022)],
                          [0.014, 0.016, 0.017, 0.015], sides=10, scale_xy=(0.8, 1.0)), TAG_SKIN))
        # the side of the face between cheekbone, jaw and ear (bare, as in the restorations)
        p.append((nh.ellipsoid(h(sx * 0.026, -0.036, -0.042), hr(0.027, 0.052, 0.04), subdivisions=3), TAG_SKIN))
    # flat catarrhine nose pad at the top front of the muzzle
    p.append((nh.ellipsoid(h(0, -0.128, -0.025), hr(0.017, 0.011, 0.013), subdivisions=3), TAG_SKIN))
    for sx in (-1, 1):
        # round ears: a thin cupped plate with a rolled rim, at eye level behind the face
        c = h(sx * 0.071, 0.004, 0.022)
        rot = Matrix.Rotation(math.radians(sx * -28), 4, "Z") @ Matrix.Rotation(math.radians(sx * 8), 4, "Y")
        ear = nh.ellipsoid((0, 0, 0), hr(0.005, 0.019, 0.023), subdivisions=3)
        nh.transform(ear, rot)
        nh.transform(ear, Matrix.Translation(c))
        p.append((ear, TAG_SKIN))
        rim = []
        for k in range(11):
            a = math.radians(-60 + k * 30)  # from the lower front, over the top, to the lower back
            rim.append(Vector((0.005 * sx, -math.cos(a) * 0.018, math.sin(a) * 0.021)) * HEAD_S)
        rim = [c + (rot @ v) for v in rim]
        p.append((nh.tube(rim, [0.0035] + [0.0055] * 9 + [0.0035], sides=6), TAG_SKIN))
    return p


def arm(sx):
    """Slender arm under the shoulder; palmigrade hand flat, fingers forward."""
    x = sx * 0.11
    pts = [(x * 0.95, -0.30, SH_Z), (x * 1.06, -0.27, 0.30), (x * 1.08, -0.31, 0.17), (x * 1.06, -0.36, 0.045)]
    p = [(nh.tube(pts, [0.052, 0.042, 0.034, 0.027], sides=12), TAG_FUR),
         (nh.ellipsoid((x * 1.0, -0.285, 0.40), (0.05, 0.055, 0.10), subdivisions=2,
                       rotation=Matrix.Rotation(math.radians(8), 4, "X")), TAG_FUR),
         (nh.ellipsoid((x * 1.07, -0.30, 0.20), (0.036, 0.04, 0.085), subdivisions=2,
                       rotation=Matrix.Rotation(math.radians(-18), 4, "X")), TAG_FUR)]
    hx, hy = x * 1.06, -0.38
    p.append((nh.ellipsoid((hx, hy, 0.02), (0.034, 0.048, 0.018), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        p.append((nh.tube([(hx + t * 0.021, hy - 0.035, 0.016), (hx + t * 0.025, hy - 0.078, 0.01)],
                          [0.009, 0.0075], sides=6), TAG_SKIN))
    p.append((nh.tube([(hx - sx * 0.028, hy - 0.008, 0.016), (hx - sx * 0.05, hy - 0.04, 0.01)],
                      [0.010, 0.0075], sides=6), TAG_SKIN))
    return p


def leg(sx):
    """Bent hind leg, a little longer than the arm; flat grasping foot."""
    x = sx * 0.088
    pts = [(x, 0.21, HIP_Z - 0.02), (x * 1.25, 0.10, 0.27), (x * 1.3, 0.22, 0.11), (x * 1.3, 0.21, 0.04)]
    p = [(nh.ellipsoid((x * 0.95, 0.16, 0.39), (0.058, 0.095, 0.13), subdivisions=3,
                       rotation=Matrix.Rotation(math.radians(-25), 4, "X")), TAG_FUR),
         (nh.tube(pts, [0.058, 0.045, 0.035, 0.03], sides=12), TAG_FUR)]
    fx, fy = x * 1.32, 0.15
    p.append((nh.ellipsoid((fx, fy, 0.02), (0.035, 0.085, 0.021), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.ellipsoid((fx + sx * (0.004 + t * 0.022), fy - 0.085 + t * 0.01, 0.012),
                               (0.009, 0.021, 0.011), subdivisions=2), TAG_SKIN))
    # opposable big toe, set apart
    p.append((nh.tube([(fx - sx * 0.026, fy - 0.025, 0.016), (fx - sx * 0.058, fy - 0.068, 0.011)],
                      [0.013, 0.009], sides=6), TAG_SKIN))
    return p


# ---------------------------------------------------------------- sculpt + paint

def skin_weight(bm):
    col = bm.loops.layers.color["Col"]
    w = {}
    for f in bm.faces:
        for l in f.loops:
            w[l.vert] = l[col][0]
    return w


def furry(bm, w):
    """Medium-length fur: streaky displacement, a little longer on the shoulders and flanks."""
    bm.normal_update()
    moves = []
    for v in bm.verts:
        fur = 1.0 - nh.smoothstep(0.2, 0.6, w[v])
        if fur <= 0 or v.co.z < 0.035:
            moves.append(0.0)
            continue
        co, n = v.co, v.normal
        long = 1.0 + 0.5 * nh.smoothstep(0.42, 0.56, co.z) * nh.smoothstep(0.0, -0.3, co.y)
        long += 0.4 * max(0.0, -n.z)
        streak = noise.noise(Vector((co.x * 60.0, co.y * 32.0, co.z * 15.0)))
        moves.append(fur * long * (0.0025 + 0.003 * streak + 0.0015 * noise.noise(co * 95.0)))
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d
    bm.normal_update()


def paint(bm, w):
    col = bm.loops.layers.color["Col"]
    for f in bm.faces:
        for l in f.loops:
            co, n = l.vert.co, l.vert.normal
            s = nh.smoothstep(0.35, 0.65, w[l.vert])
            hair = nh.lerp(FUR, FUR_SHEEN, max(0.0, noise.noise(Vector((co.x * 60, co.y * 60, co.z * 18)))) * 0.6)
            hair = nh.lerp(hair, FUR_SHEEN, 0.25 * max(0.0, n.z))
            hair = nh.lerp(hair, FUR_DARK, 0.5 * max(0.0, -n.z) + 0.4 * nh.smoothstep(0.28, 0.06, co.z))
            skin = nh.lerp(SKIN, SKIN_DARK, 0.25 + 0.25 * noise.noise(co * 40.0))
            rel = co - HEAD_C
            if rel.length < 0.18 and rel.z < -0.035 and rel.y < -0.07:
                skin = nh.lerp(skin, LIP, 0.4)  # paler muzzle
            c = nh.lerp(hair, skin, s)
            l[col] = (c[0], c[1], c[2], 1.0)


# ---------------------------------------------------------------- crisp details

EYE_R = 0.0115 * HEAD_S


def eye_spot(sx):
    return h(sx * 0.0285, -0.076, 0.02)


def head_weight(co):
    """1 on the head and face, fading to 0 down the neck: where the fine mesh is kept. Also 1 on
    the hands and feet (below z 0.035) so the fingers and toes are not smoothed into slabs."""
    head = 1.0 - nh.smoothstep(0.13, 0.19, (co - (HEAD_C + Vector((0, -0.04, 0)))).length)
    return max(head, 1.0 - nh.smoothstep(0.035, 0.06, co.z))


def fuse_fine(builder, voxel, coarse, smooth=5, smooth_factor=0.5, max_tris=None):
    """nh MeshBuilder.fuse adapted: remesh everything at the fine (face) voxel, smooth the body
    more than the face, and decimate the body harder than the head (vertex-group weighted), so
    the face keeps its detail within the triangle budget."""
    import bmesh
    import bpy
    src = builder.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    col = builder.col
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="remesh")
    vg = obj.vertex_groups.new(name="head")
    body = obj.vertex_groups.new(name="body")
    for v in obj.data.vertices:
        w = head_weight(v.co)
        vg.add([v.index], w, "REPLACE")
        body.add([v.index], 1.0 - w, "REPLACE")
    # body: as smooth as the old coarse fuse (scaled to the finer voxel); face: light smoothing
    sm = obj.modifiers.new("smooth_body", "SMOOTH")
    sm.factor, sm.iterations, sm.vertex_group = smooth_factor, int(smooth * (coarse / voxel) ** 2 * 0.45), "body"
    sm2 = obj.modifiers.new("smooth_all", "SMOOTH")
    sm2.factor, sm2.iterations = smooth_factor, smooth
    for m in ("smooth_body", "smooth_all"):
        bpy.ops.object.modifier_apply(modifier=m)
    if max_tris:
        # 1) uniform pass: the face keeps about FACE_KEEP of the fine remesh
        d1 = obj.modifiers.new("dec_all", "DECIMATE")
        d1.decimate_type, d1.ratio = "COLLAPSE", FACE_KEEP
        bpy.ops.object.modifier_apply(modifier="dec_all")
        n = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        # 2) body-only pass (the head group is protected) down to the budget
        dec = obj.modifiers.new("decimate", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.vertex_group = "head"
        dec.invert_vertex_group = True
        lo, hi = 0.05, 1.0
        dg = bpy.context.evaluated_depsgraph_get()
        for _ in range(10):
            dec.ratio = (lo + hi) / 2
            dg.update()
            m = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
            lo, hi = (dec.ratio, hi) if m < max_tris else (lo, dec.ratio)
        dec.ratio = lo
        dg.update()
        print("fuse_fine:", n, "->", sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons))
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    vert_col = {}
    for v in out.verts:
        hit, _n, idx, _d = tree.find_nearest(v.co)
        if idx is None:
            vert_col[v] = (0.5, 0.5, 0.5)
            continue
        f = src.faces[idx]
        ls = f.loops
        w = nh._barycentric(hit, *(l.vert.co for l in ls))
        vert_col[v] = tuple(sum(w[k] * ls[k][col][i] for k in range(3)) for i in range(3))
    out_col = out.loops.layers.color.new("Col")
    for f in out.faces:
        f.smooth = True
        for l in f.loops:
            c = vert_col[l.vert]
            l[out_col] = (c[0], c[1], c[2], 1.0)
    src.free()
    return out


def sculpt_face(bm):
    """Carves what a voxel union cannot: deep orbits under the brow bar and the mouth slit."""
    for v in bm.verts:
        co = v.co
        d = 0.0
        for sx in (-1, 1):
            e = eye_spot(sx)
            rel = co - e
            if rel.y > 0.02 * HEAD_S:
                continue
            rxo = 1.35 if rel.x * sx > 0 else 1.0  # the orbit opens to the side, so the eye shows in profile
            r = math.sqrt((rel.x / rxo) ** 2 + (rel.z / 0.85) ** 2)
            d += 0.0072 * HEAD_S * (1.0 - nh.smoothstep(0.005, 0.019, r / HEAD_S))
        # mouth slit between the lips: a shallow groove along the lip seam
        m = co - h(0, -0.13, -0.072)
        if m.y < 0.03 * HEAD_S and abs(m.x) < 0.04 * HEAD_S:
            seam = h(0, -0.13, -0.072).z + 0.0
            d += 0.003 * HEAD_S * (1.0 - nh.smoothstep(0.0, 0.005 * HEAD_S, abs(co.z - seam)))
        if d:
            v.co += Vector((0, d, 0))
    bm.normal_update()


def details(tree):
    out = []

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    def ray(p):
        hit, normal, _i, _d = tree.ray_cast(Vector(p) + Vector((0, -0.2, 0)), Vector((0, 1, 0)))
        return hit, normal

    for sx in (-1, 1):
        e = eye_spot(sx)
        hit, n = ray(e)
        # the eyeball sits in the carved orbit, its front just proud of the socket floor
        c = Vector((e.x, hit.y + EYE_R - 0.0045, e.z))
        look = Vector((sx * 0.3, -1.0, 0.0)).normalized()
        out.append((nh.ellipsoid(c, (EYE_R, EYE_R, EYE_R), subdivisions=3), EYE))
        out.append((nh.ellipsoid(c + look * EYE_R * 0.72, (EYE_R * 0.42,) * 3, subdivisions=2), PUPIL))
        out.append((nh.ellipsoid(c + (look + Vector((0.25 * sx, 0, 0.55))).normalized() * EYE_R * 0.97,
                                 (EYE_R * 0.13,) * 3, subdivisions=1), (0.85, 0.85, 0.82)))
        # nostrils: short forward-down slits on the flat nose pad
        hit, n = ray(h(sx * 0.0075, -0.13, -0.03))
        out.append((nh.ellipsoid(hit + n * 0.0008, hr(0.0045, 0.003, 0.0032), subdivisions=1,
                                 rotation=Matrix.Rotation(math.radians(sx * 25), 4, "Y")), NOSTRIL))
    line = []
    for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1):
        x = t * 0.035
        hit, n = ray(h(x, 0, -0.072 + 0.006 * t * t))
        line.append(hit + n * 0.0006)
    out.append((nh.tube(line, [0.0016, 0.0022, 0.0026, 0.0026, 0.0026, 0.0022, 0.0016], sides=5),
                (0.07, 0.055, 0.05)))
    return out


def build():
    body = nh.MeshBuilder()
    for bm, tag in body_parts():
        body.add(bm, tag)
    fused = fuse_fine(body, voxel=FACE_VOXEL, coarse=VOXEL, smooth=5, smooth_factor=0.5, max_tris=MAX_TRIS)
    sculpt_face(fused)
    w = skin_weight(fused)
    furry(fused, w)
    paint(fused, w)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for bm, c in details(tree):
        mb.add(bm, c)
    obj = mb.to_object(NAME, roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.40, 0.48, 0.28), views=((35, 20), (-90, 8), (10, 10), (20, 60)))
