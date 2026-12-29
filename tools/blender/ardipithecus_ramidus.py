"""
Procedural Ardipithecus ramidus (Early Pliocene, about 4.4 million years ago,
Middle Awash, Ethiopia) for map colonies, after the "Ardi" skeleton.

A chimp-sized early hominin (about 120 cm, 50 kg) that walked upright on the
ground but still climbed well: long arms with long curved fingers (fingertips
near the knees), a deep, pot-bellied ape trunk on short legs, a small head with
a projecting muzzle and a small brow, and flat feet with a splayed, grasping big
toe. Shown walking, covered in dark brown hair with a bare grey-brown face,
hands and feet and a thinly haired chest.

Custom body (elliptical lofted trunk, muscled limbs, real hands and feet); the
head, eye and paint scheme follow nh_neo_hominin.py, which is shared with the
other hominins and is not changed here.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ardipithecus_ramidus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArdipithecusRamidus.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_hominin as q  # noqa: E402

SPEC = q.Spec(
    name="ArdipithecusRamidus",
    stature=1.20, leg=0.44, arm=0.53, shoulder=0.112, hip=0.095, chest=0.085,
    head=0.088, muzzle=0.6, brow=0.8, stoop=17, toe_splay=1.0, fur=1.0,
    hair=(0.19, 0.135, 0.095), skin=(0.42, 0.34, 0.29), shag=0.0, stride=0.12,
    voxel=0.012, max_tris=3800,
)
HEAD = {}
CHEST_SKIN = 0.45   # the chest is thinly haired: skin shows through (Uchytel, Matternes)
PALM = (0.24, 0.19, 0.16)
FINE_VOXEL = 0.0032   # remesh voxel (m): fine enough for lips, nose wings and ear rims
MAX_TRIS = 12500      # LOD0 budget for the fused skin (eyes extra): ~6k body, ~6.5k head


def loft(rings, sides=24):
    """Closed tube through elliptical rings: [(center, half_width_x, half_depth_y), ...]; the rings
    stay horizontal-ish (they follow the path direction), so the cross-section is a true ellipse."""
    bm = bmesh.new()
    pts = [Vector(c) for c, _, _ in rings]
    loops = []
    for i, (c, rx, ry) in enumerate(rings):
        fwd = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((1, 0, 0))
        depth = fwd.cross(side).normalized()   # points to -Y (front) for an upward path
        loop = []
        for k in range(sides):
            a = k / sides * math.tau
            loop.append(bm.verts.new(pts[i] + side * math.cos(a) * rx + depth * math.sin(a) * ry))
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


EAR = (1, 1, 0)   # tag: ear skin (painted with a dark concha)


def add_head(b, hc, hr, HAIR, SKIN):
    """Ardi's head as separate landmark parts (all in head radii, face to -Y), after the ARA-VP-6/500
    skull (small low vault, small continuous brow, orbits under it, moderate prognathism: less than a
    chimpanzee) and chimpanzee / bonobo faces for the soft parts (flat nose high on the muzzle, long
    convex upper lip, protrusible lower lip, no chin, big round ears at eye level)."""
    def P(x, y, z):
        return tuple(hc + Vector((x * hr, y * hr, z * hr)))

    def R(*r):
        return tuple(v * hr for v in r)
    # cranium: small and low, widest behind the ears, the forehead sloping back from the brow
    b.add(nh.ellipsoid(P(0, 0.14, 0.04), R(0.80, 0.92, 0.72)), HAIR)
    b.add(nh.ellipsoid(P(0, -0.42, 0.10), R(0.62, 0.45, 0.42)), HAIR)      # frontal: fills the brow's back
    # brow: a small, continuous bar over both orbits, swept back at the sides, dipping at the glabella
    # (an arch over each orbit, curving down round its outer corner; not a straight band)
    brow = [(-0.64, -0.52, -0.04), (-0.56, -0.70, 0.12), (-0.40, -0.80, 0.20), (-0.20, -0.85, 0.21),
            (0, -0.83, 0.16), (0.20, -0.85, 0.21), (0.40, -0.80, 0.20), (0.56, -0.70, 0.12), (0.64, -0.52, -0.04)]
    b.add(nh.tube([P(*p) for p in brow], [hr * r for r in (0.06, 0.085, 0.10, 0.10, 0.085, 0.10, 0.10, 0.085, 0.06)],
                  sides=12), SKIN)
    # mid face: the plate the orbits sit in, a flat nasal bridge between them, cheekbones below-outside
    b.add(nh.ellipsoid(P(0, -0.50, -0.12), R(0.56, 0.30, 0.40)), SKIN)
    b.add(nh.tube([P(0, -0.76, 0.10), P(0, -0.78, -0.06), P(0, -0.86, -0.22)], [hr * 0.07, hr * 0.075, hr * 0.10], sides=10), SKIN)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.43, -0.60, -0.16), R(0.20, 0.16, 0.15)), SKIN)          # cheekbone under the orbit
        b.add(nh.ellipsoid(P(sx * 0.62, -0.50, 0.02), R(0.10, 0.14, 0.18)), SKIN)           # lateral orbit rim
        b.add(nh.ellipsoid(P(sx * 0.40, -0.52, -0.46), R(0.20, 0.24, 0.22)), SKIN)          # jowl / cheek pad
        # jaw: the mandible from the chin back and up to under the ear
        b.add(nh.tube([P(sx * 0.30, -0.70, -0.74), P(sx * 0.46, -0.36, -0.66), P(sx * 0.54, -0.04, -0.42)],
                      [hr * 0.13, hr * 0.15, hr * 0.14], sides=12), SKIN)
    # muzzle: broad, rounded-fronted, projecting moderately below the nose
    b.add(nh.ellipsoid(P(0, -0.84, -0.48), R(0.42, 0.30, 0.28)), SKIN)
    # flat nose high on the muzzle, with flaring wings
    b.add(nh.ellipsoid(P(0, -1.00, -0.29), R(0.16, 0.09, 0.10)), SKIN)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(P(sx * 0.11, -0.98, -0.34), R(0.08, 0.08, 0.065)), SKIN)
    # long, convex upper lip down to the mouth line; protrusible lower lip; jaw receding below (no chin)
    b.add(nh.ellipsoid(P(0, -1.02, -0.53), R(0.34, 0.14, 0.17)), SKIN)
    b.add(nh.ellipsoid(P(0, -0.96, -0.78), R(0.28, 0.12, 0.07)), SKIN)
    b.add(nh.ellipsoid(P(0, -0.70, -0.84), R(0.36, 0.24, 0.13)), SKIN)
    # ears: large, round, standing out from the head at eye level, opening forward-outward
    for sx in (-1, 1):
        rot = Matrix.Rotation(sx * math.radians(-28), 3, "Z") @ Matrix.Rotation(math.radians(-8), 3, "X")
        ec = hc + Vector((sx * 0.86 * hr, 0.16 * hr, 0.04 * hr))
        b.add(nh.ellipsoid(tuple(ec), R(0.045, 0.23, 0.28), rotation=rot), EAR)
        rim = [rot @ Vector((sx * 0.02, 0.23 * math.cos(a), 0.28 * math.sin(a))) * hr + ec
               for a in (math.radians(d) for d in (-110, -60, -10, 40, 90, 140, 190))]
        b.add(nh.tube([tuple(p) for p in rim], [hr * 0.05] * len(rim), sides=8), EAR)   # the rolled rim (helix)
        b.add(nh.ellipsoid(tuple(ec + Vector((-sx * 0.12 * hr, 0.02 * hr, -0.04 * hr))), R(0.10, 0.10, 0.12)), EAR)  # root


def fuse_head_fine(b, hc, hr, voxel, max_tris, body_tris=6000, body_smooth=46, head_smooth=7):
    """nh MeshBuilder.fuse(), but with a fine voxel and the detail kept in the face: the body gets the
    same heavy smoothing as before (more passes at the finer voxel), the head only a light one, and the
    decimation is steered away from the head so the face keeps its triangles."""
    import bpy
    from mathutils.bvhtree import BVHTree
    src = b.bm
    src.normal_update()
    bmesh.ops.triangulate(src, faces=src.faces)
    col = b.col
    src.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(src)
    mesh = bpy.data.meshes.new("_fuse_src")
    src.to_mesh(mesh)
    obj = bpy.data.objects.new("_fuse_src", mesh)
    bpy.context.scene.collection.objects.link(obj)
    rem = obj.modifiers.new("remesh", "REMESH")
    rem.mode, rem.voxel_size, rem.adaptivity = "VOXEL", voxel, 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.remove(rem)
    obj.data = m2
    # weights: 1 on the body, 0 on the head (soft edge over the neck); "head" is the inverse
    body = obj.vertex_groups.new(name="body")
    head = obj.vertex_groups.new(name="head")
    in_head = 0
    for v in m2.vertices:
        d = (v.co - hc).length / hr
        w = min(1.0, max(0.0, (d - 1.25) / 0.5))
        body.add([v.index], w, "REPLACE")
        head.add([v.index], 1.0 - w, "REPLACE")
        in_head += w < 0.5
    sm = obj.modifiers.new("smooth_body", "SMOOTH")
    sm.factor, sm.iterations, sm.vertex_group = 0.6, body_smooth, "body"
    sm2 = obj.modifiers.new("smooth_all", "SMOOTH")
    sm2.factor, sm2.iterations = 0.5, head_smooth
    # two collapse passes, each holding one region (weight 0 = held): 1) the body down to body_tris
    # with the head held, 2) the head down to the rest of the budget with the body held
    n = sum(len(p.vertices) - 2 for p in m2.polygons)
    nh_tris = n * in_head / max(len(m2.vertices), 1)
    dec = obj.modifiers.new("decimate", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.vertex_group, dec.vertex_group_factor = "body", 2.0
    dec.ratio = min(1.0, (body_tris + nh_tris) / n)
    dec2 = obj.modifiers.new("decimate2", "DECIMATE")
    dec2.decimate_type = "COLLAPSE"
    dec2.vertex_group, dec2.vertex_group_factor = "head", 2.0
    dec2.show_viewport = False
    dg.update()
    n1 = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
    dec2.ratio = min(1.0, max_tris / max(n1, 1))
    dec2.show_viewport = True
    dg.update()
    n2 = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
    print("FUSE remeshed", n, "head ~", int(nh_tris), "after body pass", n1, "final", n2)
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(m2)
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


def build(s):
    S = s.stature
    b = nh.MeshBuilder()
    HAIR, SKIN, CHEST = (1, 0, 0), (0, 1, 0), (0, 0, 1)   # tags, painted after fusing
    zh = S * s.leg
    lean = math.radians(s.stoop)
    up = Vector((0, -math.sin(lean), math.cos(lean)))
    fw = Vector((0, -math.cos(lean), -math.sin(lean)))      # trunk's forward (belly side)
    torso_len = S * 0.30
    pelvis = Vector((0, S * 0.01, zh + S * 0.035))
    shoulder = pelvis + up * torso_len

    def at(t, f=0.0):
        return pelvis + up * (torso_len * t) + fw * (S * f)

    # trunk: an ape's deep, pot-bellied barrel, widest across the lower ribs, egg-shaped in section
    rows = [(-0.14, 0.0, 0.060, 0.055), (-0.04, 0.0, 0.086, 0.070), (0.12, 0.014, 0.084, 0.080),
            (0.32, 0.022, 0.086, 0.088), (0.52, 0.016, 0.096, 0.090), (0.70, 0.008, 0.102, 0.085),
            (0.86, 0.0, 0.098, 0.074), (0.97, -0.006, 0.080, 0.060), (1.04, -0.008, 0.050, 0.045)]
    b.add(loft([(at(t, f), S * rx, S * ry) for t, f, rx, ry in rows]), HAIR)
    # thinly haired chest and belly front
    b.add(nh.ellipsoid(tuple(at(0.62, 0.05)), (S * 0.085, S * 0.045, S * 0.13)), CHEST)
    # buttocks
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(at(-0.04, -0.030) + Vector((sx * S * 0.045, 0, 0))), (S * 0.05, S * 0.036, S * 0.058)), HAIR)  # flatter: an ape's buttocks, not a bustle
    # shoulders: high and broad, the trapezius rising straight into the short neck
    for sx in (-1, 1):
        b.add(nh.ellipsoid(tuple(shoulder + Vector((sx * S * 0.085, 0, -S * 0.025))), (S * 0.06, S * 0.055, S * 0.05)), HAIR)
    b.add(nh.ellipsoid(tuple(shoulder + Vector((0, S * 0.02, -S * 0.015))), (S * 0.085, S * 0.045, S * 0.035)), HAIR)
    # neck + head (as in nh_neo_hominin, carried forward on the short neck)
    neck_top = shoulder + up * S * 0.045 + Vector((0, -S * 0.05, 0))
    b.add(nh.tube([tuple(shoulder - up * S * 0.02), tuple(neck_top)], [S * 0.065, S * 0.058], sides=12), HAIR)
    b.add(nh.ellipsoid(tuple(neck_top.lerp(shoulder, 0.5) + Vector((0, S * 0.03, 0))), (S * 0.05, S * 0.04, S * 0.05)), HAIR)  # nape
    hr = S * s.head
    hc = neck_top + Vector((0, -hr * 0.3, hr * 0.55))
    HEAD["c"], HEAD["r"] = hc.copy(), hr
    add_head(b, hc, hr, HAIR, SKIN)
    # arms (right arm forward), long: fingertips at the knees
    L = S * s.arm
    for sx, sw in ((-1, -1), (1, 1)):
        sh = shoulder + Vector((sx * S * s.shoulder, 0, -S * 0.035))
        elbow = sh + Vector((sx * S * 0.02, -sw * L * 0.06, -L * 0.36))
        wrist = elbow + Vector((sx * S * 0.012, -sw * L * 0.10 - L * 0.03, -L * 0.33))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(elbow, 0.45)), tuple(elbow)],
                      [S * 0.046, S * 0.043, S * 0.032], sides=14), HAIR)
        b.add(nh.tube([tuple(elbow), tuple(elbow.lerp(wrist, 0.3)), tuple(wrist)],
                      [S * 0.032, S * 0.036, S * 0.022], sides=14), HAIR)
        # hand: a long palm (palm turned to the thigh) and long fingers loosely curled toward it
        d = (wrist - elbow).normalized()
        palm_c = wrist + d * S * 0.035
        b.add(nh.ellipsoid(tuple(palm_c), (S * 0.016, S * 0.027, S * 0.042)), SKIN)
        f0 = wrist + d * S * 0.06
        for oy in (-0.009, 0.009):
            o = Vector((0, S * oy, 0))
            b.add(nh.tube([tuple(f0 + o), tuple(f0 + o + d * S * 0.03), tuple(f0 + o + d * S * 0.05 + Vector((-sx * S * 0.012, 0, 0))),
                           tuple(f0 + o + d * S * 0.055 + Vector((-sx * S * 0.026, 0, 0)))],
                          [S * 0.012, S * 0.012, S * 0.011, S * 0.009], sides=10), SKIN)
        th = wrist + d * S * 0.02 + Vector((-sx * S * 0.006, -S * 0.02, 0))
        b.add(nh.tube([tuple(th), tuple(th + d * S * 0.03 + Vector((-sx * S * 0.008, -S * 0.008, 0)))],
                      [S * 0.01, S * 0.008], sides=8), SKIN)
    # legs (left leg forward): short, with knees a little bent
    for sx, sw in ((-1, 1), (1, -1)):
        hp = pelvis + Vector((sx * S * 0.062, 0, -S * 0.025))
        st = s.stride * S * sw
        ankle = Vector((sx * S * 0.07, -st, S * 0.045))
        knee = hp.lerp(ankle, 0.52) + Vector((sx * S * 0.004, -S * 0.042, 0))
        b.add(nh.tube([tuple(hp + Vector((0, 0, S * 0.03))), tuple(hp.lerp(knee, 0.4)), tuple(knee)],
                      [S * 0.07, S * 0.062, S * 0.042], sides=14), HAIR)
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.3) + Vector((0, S * 0.008, 0))), tuple(ankle)],
                      [S * 0.042, S * 0.046, S * 0.026], sides=14), HAIR)
        b.add(nh.ellipsoid(tuple(knee + Vector((0, -S * 0.004, 0))), (S * 0.042, S * 0.044, S * 0.055)), HAIR)
        # foot: flat, no arch; four toes together, the big toe splayed inward like a thumb
        heel = ankle + Vector((0, S * 0.022, -S * 0.022))
        ball = ankle + Vector((sx * S * 0.006, -S * 0.075, -S * 0.033))
        b.add(nh.tube([tuple(heel), tuple(ankle + Vector((0, -S * 0.02, -S * 0.016))), tuple(ball)],
                      [S * 0.024, S * 0.03, S * 0.028], sides=12, scale_xy=(1.0, 0.6)), SKIN)
        for ox in (-0.010, 0.010):
            t0 = ball + Vector((sx * S * (ox + 0.006), 0, 0))
            b.add(nh.tube([tuple(t0), tuple(t0 + Vector((sx * S * ox * 0.4, -S * 0.04, -S * 0.004)))],
                          [S * 0.014, S * 0.010], sides=10, scale_xy=(1.0, 0.75)), SKIN)
        if s.toe_splay > 0:
            hb = ankle + Vector((-sx * S * 0.022, -S * 0.045, -S * 0.03))
            ht = hb + Vector((-sx * S * 0.04 * s.toe_splay, -S * 0.038, -S * 0.002))
            b.add(nh.tube([tuple(hb), tuple(hb.lerp(ht, 0.5)), tuple(ht)], [S * 0.017, S * 0.016, S * 0.012],
                          sides=10), SKIN)

    fused = fuse_head_fine(b, hc, hr, voxel=FINE_VOXEL, max_tris=MAX_TRIS)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p = l.vert.co
            qv = (p - hc) / hr   # head-local, in head radii
            ear = t[0] > 0.4 and t[1] > 0.4
            hair_w = 0.0 if ear else t[0] * s.fur + t[2] * (1.0 - CHEST_SKIN)
            if not ear and qv.length < 1.4 and qv.z > -0.95:
                # the face is bare from the brow to the lips; hair frames it at the sides (cheek
                # whiskers back from the jowls) and covers the crown, nape and throat
                bare = min(1.0, max(0.0, (-qv.y - 0.40) / 0.15)) * min(1.0, max(0.0, (0.34 - qv.z) / 0.08))
                side = min(1.0, max(0.0, (abs(qv.x) - 0.55) / 0.10)) * min(1.0, max(0.0, (qv.y + 0.45) / 0.12))
                hair_w = max(hair_w, 1.0 - bare, side)
            c = nh.lerp(s.skin, s.hair, min(1.0, hair_w))
            if ear:   # ear skin; the hollow (concha) darker
                inner = 1.0 - min(1.0, (abs(qv.x) - 0.80) / 0.12) if abs(qv.x) > 0.80 else 1.0
                c = nh.lerp(s.skin, (0.0, 0.0, 0.0), 0.18 + 0.3 * max(0.0, inner) * (abs(qv.z - 0.04) < 0.16))
            if qv.length < 1.4 and qv.y < -0.90:
                if abs(qv.z + 0.69) < 0.03 and abs(qv.x) < 0.30:              # mouth line
                    c = nh.lerp(c, (0.05, 0.035, 0.03), 0.8)
                for sx in (-1, 1):                                              # nostrils
                    if (Vector((qv.x - sx * 0.075, 0, qv.z + 0.34))).length < 0.055:
                        c = nh.lerp(c, (0.03, 0.02, 0.02), 0.9)
            if t[1] > 0.5 and p.z < zh * 0.8 and qv.length > 2:   # hands and feet: darker, greyer
                c = nh.lerp(c, PALM, 0.6)
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 25)))
            l[col] = (c[0], c[1], c[2], 1.0)
    from mathutils.bvhtree import BVHTree
    skin_tree = BVHTree.FromBMesh(fused)   # before mb.add() frees the fused mesh
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):   # forward-facing eyes, deep under the brow, about one eye-width apart
        e = hc + Vector((sx * hr * 0.25, -hr * 0.77, hr * 0.0))
        out = Vector((sx * 0.22, -1, 0.04)).normalized()
        nh.eye(mb, e, out, hr * 0.105, s.skin, forward=(0, -1, 0))
    # nostrils and the mouth line as small dark inlays (crisp at any vertex density), set onto the
    # fused skin by casting rays at the face from the front

    def on_face(x, z, sink=0.01):
        hit = skin_tree.ray_cast(hc + Vector((x * hr, -3 * hr, z * hr)), Vector((0, 1, 0)))[0]
        return hit + Vector((0, sink * hr, 0)) if hit is not None else None
    dark = (0.035, 0.025, 0.022)
    for sx in (-1, 1):
        n_at = on_face(sx * 0.085, -0.36)
        if n_at is not None:   # broad, flaring nostrils, angled outward-down
            mb.add(nh.ellipsoid(tuple(n_at), (0.068 * hr, 0.026 * hr, 0.04 * hr), subdivisions=2,
                                rotation=Matrix.Rotation(sx * math.radians(-25), 3, "Y")), dark)
    mouth = [on_face(x, -0.69 - 0.1 * x * x, 0.0) for x in (-0.26, -0.13, 0, 0.13, 0.26)]
    if all(m is not None for m in mouth):
        mb.add(nh.tube([tuple(m) for m in mouth], [hr * 0.012, hr * 0.016, hr * 0.018, hr * 0.016, hr * 0.012], sides=6), dark)
    obj = mb.to_object(s.name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s.name}: hip at {zh:.3f}, height {top:.3f}, mapHip ~ {zh / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
    if "--headshot" in sys.argv:  # a close-up of the face, for checking against photos
        import bpy
        nh.render_preview(bpy.data.objects[SPEC.name], sys.argv[sys.argv.index("--headshot") + 1],
                          focus=(HEAD["c"] + Vector((0, -HEAD["r"] * 0.3, -HEAD["r"] * 0.2)), HEAD["r"] * 1.8),
                          views=((-90, 5), (0, 5), (-40, 10)))
