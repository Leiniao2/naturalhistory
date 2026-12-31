"""
Procedural male lion (Panthera leo) for map colonies, high-detail version.

The body is sculpted from overlapping anatomy (ribcage, loose belly skin, shoulder
blades, haunches, leg muscles, big toed paws, a head with brow ridge, cheekbones,
broad nose bridge, whisker pads and chin) fused into one seamless surface. The
mane is part of that surface, displaced into clumped locks that flow back and
down from the face, longer and darker toward the shoulders and chest; the tail
tuft gets the same treatment. Colour is painted procedurally afterwards, then
crisp eyes, nose leather and whiskers are added on top.
Faces -Y, pivot on the ground.

--female: the lioness (LionFemale.fbx, species.json femaleModel), drawn at the lion's scale
beside him: no mane (plain tawny on the neck and chest), a slimmer neck, and the whole animal a
little smaller (FEMALE_SCALE); the tail tuft stays.

--rest: the resting pose (LionRest.fbx / LionFemaleRest.fbx, species.json restModel /
femaleRestModel; not leg-animated) - lying prone, sphinx-style: the chest and belly lowered to
the ground (DROP), front legs folded forward with the paws flat on the ground ahead of the
chest, hind legs tucked in under/beside the lowered haunch, tail curled along the ground beside
the flank, head held up as usual. This is an opt-in parameter (REST, default off): torso, head,
mane and tail are built exactly as for the walker and then lowered as a rigid group (so their
existing paint() thresholds, written for the walker, still land on the right landmarks via the
pz/pa compensation below); only the legs and tail get new, pose-specific anatomy.

Usage:
  blender --background --python tools/blender/lion.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/Lion.fbx (LionFemale.fbx, LionRest.fbx, LionFemaleRest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv       # lying prone (…Rest.fbx), opt-in: default behaviour is unchanged
FEMALE_SCALE = 0.88  # a lioness is about this much shorter than a lion (and a third lighter)
NAME = ("LionFemale" if FEMALE else "Lion") + ("Rest" if REST else "")
DROP = 0.35  # how far the torso/head/mane/tail are lowered for REST (chest and belly to the ground)

COAT = (0.70, 0.50, 0.27)       # tawny gold
COAT_DARK = (0.56, 0.38, 0.19)  # back line, ear backs
PALE = (0.86, 0.75, 0.56)       # belly, inner legs, muzzle, chin
MANE_LIGHT = (0.70, 0.49, 0.22) # golden ruff around the face
MANE_DARK = (0.34, 0.19, 0.08)  # long dark locks behind and on the chest
TUFT = (0.18, 0.09, 0.04)
NOSE = (0.24, 0.12, 0.10)
EYE = (0.62, 0.42, 0.12)
PUPIL = (0.03, 0.02, 0.01)
LIP = (0.15, 0.08, 0.05)
WHISKER = (0.95, 0.93, 0.88)

# Region tags painted on the parts before fusing; fuse() carries them to the new surface
TAG_COAT = (1.0, 0.0, 0.0)
TAG_MANE = (0.0, 1.0, 0.0)
TAG_TUFT = (0.0, 0.0, 1.0)

VOXEL = 0.011
MAX_TRIS = 21000

FACE = Vector((0, -1.06, 0.95))  # where the mane's locks start flowing from


# ---------------------------------------------------------------- lofted shells

def loft(sections, sides=28, cap=(0.6, 0.6)):
    """Closed shell through (center, half_width_x, half_depth) sections along a path in the YZ
    plane, Catmull-Rom smoothed. cap: how far each end's pole sticks out, in ring radii."""
    vals = [(Vector(c), rx, rd) for c, rx, rd in sections]
    sm = []
    for i in range(len(vals) - 1):
        ps = (vals[max(0, i - 1)], vals[i], vals[i + 1], vals[min(len(vals) - 1, i + 2)])
        for k in range(4):
            t = k / 4
            w = (-0.5 * t ** 3 + t * t - 0.5 * t, 1.5 * t ** 3 - 2.5 * t * t + 1,
                 -1.5 * t ** 3 + 2 * t * t + 0.5 * t, 0.5 * t ** 3 - 0.5 * t * t)
            sm.append((sum((pj[0] * wj for wj, pj in zip(w, ps)), Vector()),
                       sum(wj * pj[1] for wj, pj in zip(w, ps)), sum(wj * pj[2] for wj, pj in zip(w, ps))))
    sm.append(vals[-1])
    bm = bmesh.new()
    pts = [q[0] for q in sm]
    rings = []
    for i, (c, rx, rd) in enumerate(sm):
        fwd = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = Vector((1, 0, 0))
        up = side.cross(fwd).normalized()
        rings.append([bm.verts.new(c + side * math.cos(k / sides * math.tau) * rx
                                   + up * math.sin(k / sides * math.tau) * rd) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    for ring, end, prev, c in ((rings[0], pts[0], pts[1], cap[0]), (rings[-1], pts[-1], pts[-2], cap[1])):
        r = (ring[0].co - end).length
        pole = bm.verts.new(end + (end - prev).normalized() * r * c)
        for k in range(sides):
            bm.faces.new([ring[k], ring[(k + 1) % sides], pole])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------- anatomy

def front_leg(b, x, stride):
    """Shoulder blade, triceps, forearm and a big paw; stride moves the paw along y."""
    s = math.copysign(1, x)
    # shoulder blade, raised a little above the back line (lower on the lioness, where no mane
    # covers its top edge)
    top = (x * 0.8, -0.36, 0.86) if FEMALE else (x * 0.85, -0.34, 0.93)
    b.add(nh.tube([top, (x * 1.05, -0.47, 0.62)], [0.06 if FEMALE else 0.075, 0.08], sides=12,
                  scale_xy=(0.55, 1.0)), TAG_COAT)
    b.add(nh.ellipsoid((x * 1.08, -0.47, 0.55), (0.09, 0.11, 0.14)), TAG_COAT)        # triceps
    b.add(nh.tube([(x * 1.08, -0.50, 0.62), (x, -0.42, 0.38)], [0.10, 0.08], sides=12), TAG_COAT)  # upper arm
    wrist = Vector((x, -0.46 + stride, 0.13))
    b.add(nh.tube([(x, -0.42, 0.40), (x, -0.44 + stride * 0.5, 0.26), tuple(wrist)], [0.08, 0.065, 0.05],
                  sides=12), TAG_COAT)                                                  # forearm
    b.add(nh.ellipsoid((x * 1.02, -0.43 + stride * 0.3, 0.32), (0.065, 0.07, 0.09)), TAG_COAT)  # forearm muscle
    paw(b, wrist + Vector((0, -0.03, 0)), big=True)


def hind_leg(b, x, stride):
    """Powerful haunch, gaskin, hock and paw."""
    b.add(nh.ellipsoid((x * 0.9, 0.42, 0.63), (0.115, 0.19, 0.22)), TAG_COAT)          # haunch
    b.add(nh.ellipsoid((x * 1.02, 0.36, 0.44), (0.10, 0.13, 0.15)), TAG_COAT)          # thigh muscle
    knee = Vector((x * 1.02, 0.30, 0.38))
    hock = Vector((x * 1.02, 0.55 + stride * 0.5, 0.21))
    ankle = Vector((x, 0.48 + stride, 0.10))
    b.add(nh.tube([tuple(knee), tuple(hock)], [0.085, 0.05], sides=12), TAG_COAT)      # gaskin
    b.add(nh.ellipsoid((x * 1.02, 0.43 + stride * 0.2, 0.31), (0.06, 0.09, 0.09)), TAG_COAT)  # calf
    b.add(nh.tube([tuple(hock), tuple(ankle)], [0.045, 0.043], sides=10), TAG_COAT)   # metatarsus
    paw(b, ankle + Vector((0, -0.05, 0)), big=False)


def front_leg_rest(b, x):
    """Folded forward, sphinx-style: upper arm folded down from the (lowered) shoulder, the
    forearm lying forward along the ground, the paw resting flat ahead of the chest."""
    top = (x * 0.8, -0.36, 0.86 - DROP) if FEMALE else (x * 0.85, -0.34, 0.93 - DROP)
    b.add(nh.tube([top, (x * 1.05, -0.40, 0.40)], [0.06 if FEMALE else 0.075, 0.075], sides=12,
                  scale_xy=(0.55, 1.0)), TAG_COAT)                                       # shoulder blade
    b.add(nh.ellipsoid((x * 1.09, -0.40, 0.33), (0.09, 0.10, 0.11)), TAG_COAT)           # triceps
    elbow = Vector((x * 1.03, -0.42, 0.155))
    b.add(nh.tube([(x * 1.05, -0.41, 0.38), tuple(elbow)], [0.095, 0.074], sides=12), TAG_COAT)  # upper arm, folded down
    wrist = Vector((x * 0.98, -0.80, 0.072))
    b.add(nh.tube([tuple(elbow), (x, -0.60, 0.082), tuple(wrist)], [0.074, 0.063, 0.05],
                  sides=12), TAG_COAT)                                                   # forearm, forward along the ground
    b.add(nh.ellipsoid((x * 1.0, -0.55, 0.105), (0.06, 0.09, 0.055)), TAG_COAT)          # forearm muscle
    paw(b, wrist + Vector((0, -0.03, 0)), big=True)


def hind_leg_rest(b, x):
    """Tucked under/beside the lowered haunch: a big rounded haunch bridges the torso's tapered
    rear end (as the haunch does in the walker), the lower leg folding forward under the belly
    instead of trailing back."""
    haunch = Vector((x * 0.92, 0.46, 0.30))
    b.add(nh.ellipsoid(tuple(haunch), (0.125, 0.20, 0.19)), TAG_COAT)
    thigh = Vector((x * 1.05, 0.33, 0.15))
    b.add(nh.ellipsoid(tuple(thigh), (0.10, 0.12, 0.105)), TAG_COAT)
    knee = Vector((x * 1.08, 0.28, 0.085))
    hock = Vector((x * 1.10, 0.14, 0.075))
    b.add(nh.tube([tuple(thigh), tuple(knee)], [0.085, 0.062], sides=12), TAG_COAT)       # gaskin, folded down
    b.add(nh.ellipsoid(tuple(knee.lerp(hock, 0.4)), (0.055, 0.075, 0.05)), TAG_COAT)      # calf, tucked forward
    b.add(nh.tube([tuple(knee), tuple(hock)], [0.055, 0.044], sides=10), TAG_COAT)        # metatarsus, under the belly
    paw(b, hock + Vector((0, -0.02, 0)), big=False)


def tail_rest(b):
    """Trailing straight back along the ground, the same root and curve direction as the
    walker's tail() (so it blends with the torso's tapered rear end the same way) but shallower,
    since the body is already down near the ground: it settles to about paw height, not below
    it. Pre-DROP coordinates - this is built into the group that gets lowered with the torso."""
    pts = [(0, 0.56, 0.78), (0, 0.76, 0.70), (0.02, 0.95, 0.58), (0.04, 1.08, 0.48), (0.05, 1.14, 0.43)]
    b.add(nh.tube(pts, [0.055, 0.046, 0.039, 0.033, 0.028], sides=10), TAG_COAT)
    b.add(nh.ellipsoid(pts[-1], (0.040, 0.040, 0.050)), TAG_TUFT)


def paw(b, center, big):
    r = 0.085 if big else 0.075
    b.add(nh.ellipsoid((center.x, center.y, 0.055), (r, r * 1.15, 0.058)), TAG_COAT)
    # four toes in an arc across the front, slightly apart so the voxel surface keeps the gaps
    for i, a in enumerate((-0.75, -0.25, 0.25, 0.75)):
        tx = center.x + math.sin(a) * r * 1.05
        ty = center.y - math.cos(a) * r * 1.0 - 0.035
        b.add(nh.ellipsoid((tx, ty, 0.036), (0.03, 0.036, 0.036)), TAG_COAT)


def torso(b):
    # one lofted barrel, rump -> tucked loin -> deep chest, so the back line and belly are smooth
    # (no ribcage / loin / croup segments showing from above)
    b.add(loft([((0, 0.66, 0.70), 0.10, 0.10), ((0, 0.55, 0.71), 0.17, 0.19), ((0, 0.38, 0.71), 0.19, 0.21),
                ((0, 0.15, 0.68), 0.18, 0.19), ((0, -0.08, 0.67), 0.20, 0.24), ((0, -0.30, 0.69), 0.215, 0.27),
                ((0, -0.48, 0.73), 0.19, 0.25), ((0, -0.58, 0.78), 0.14, 0.18)]), TAG_COAT)
    b.add(nh.ellipsoid((0, 0.06, 0.52), (0.13, 0.25, 0.07)), TAG_COAT)                   # loose belly skin
    neck_r = [0.16, 0.14, 0.12] if FEMALE else [0.19, 0.17, 0.14]  # the lioness's slimmer, sleeker neck
    b.add(nh.tube([(0, -0.40, 0.80), (0, -0.62, 0.92), (0, -0.82, 0.97)], neck_r, sides=14),
          TAG_COAT)                                                                     # neck


def head(b):
    b.add(nh.ellipsoid((0, -0.90, 0.99), (0.155, 0.165, 0.15), subdivisions=4), TAG_COAT)  # cranium
    b.add(nh.tube([(-0.10, -1.01, 1.035), (0, -1.045, 1.055), (0.10, -1.01, 1.035)], [0.032, 0.038, 0.032],
                  sides=10), TAG_COAT)                                                  # brow ridge
    for s in (-1, 1):
        b.add(nh.ellipsoid((s * 0.090, -0.99, 0.925), (0.078, 0.088, 0.062)), TAG_COAT)  # cheekbones, blending into the broad bridge
        b.add(nh.ellipsoid((s * 0.040, -1.098, 0.855), (0.046, 0.048, 0.040)), TAG_COAT)  # whisker pads (r0's 0.058 balls read as a cartoon)
        b.add(nh.ellipsoid((s * 0.12, -0.86, 1.12), (0.055, 0.03, 0.055)), TAG_COAT)   # ears
    # (face photos: a long bridge, nose well below eye level - eye-to-nose ~1.3x the eye spacing;
    #  r0's nose sat level with the eyes, so the pads and chin hung under it like a puppet's mouth)
    b.add(nh.tube([(0, -0.99, 1.045), (0, -1.08, 0.985), (0, -1.13, 0.915)], [0.045, 0.056, 0.05], sides=12,
                  scale_xy=(1.45, 0.8)), TAG_COAT)                                      # broad nose bridge
    b.add(nh.tube([(0, -0.92, 0.85), (0, -1.05, 0.81)], [0.075, 0.048], sides=12), TAG_COAT)  # lower jaw
    b.add(nh.ellipsoid((0, -1.065, 0.795), (0.046, 0.040, 0.032)), TAG_COAT)           # chin, behind the pads


def mane_volume(b):
    """One continuous collar: from a rim around the face (cheeks, crown) back over the neck to
    behind the shoulders, hanging deepest at the chest."""
    b.add(loft([((0, -0.95, 0.95), 0.20, 0.21), ((0, -0.86, 0.93), 0.255, 0.28), ((0, -0.72, 0.85), 0.265, 0.37),
                ((0, -0.57, 0.81), 0.245, 0.35), ((0, -0.44, 0.82), 0.215, 0.26), ((0, -0.33, 0.82), 0.17, 0.17),
                ((0, -0.25, 0.82), 0.10, 0.09)],
               cap=(0.15, 0.6)), TAG_MANE)  # hangs low on the chest, thins out over the shoulders


def tail(b):
    pts = [(0, 0.56, 0.78), (0, 0.74, 0.74), (0.03, 0.92, 0.57), (0.09, 1.03, 0.38), (0.15, 1.08, 0.26)]
    b.add(nh.tube(pts, [0.055, 0.04, 0.033, 0.029, 0.026], sides=10), TAG_COAT)
    b.add(nh.ellipsoid((0.17, 1.10, 0.20), (0.05, 0.05, 0.075)), TAG_TUFT)


# ---------------------------------------------------------------- surface treatment

def vertex_tags(bm):
    """Per-vertex (coat, mane, tuft) weights from the fused colour layer."""
    col = bm.loops.layers.color["Col"]
    tags = {}
    for v in bm.verts:
        acc = Vector((0, 0, 0))
        for l in v.link_loops:
            c = l[col]
            acc += Vector((c[0], c[1], c[2]))
        s = max(acc.x + acc.y + acc.z, 1e-6)
        tags[v] = acc / s
    return tags


def lock_flow(p):
    """Direction the mane hair runs at p: away from the face, back and down."""
    away = p - FACE
    away.x *= 1.4
    return (away.normalized() * 0.7 + Vector((0, 0.55, -0.6))).normalized()


def lock_pattern(p, n):
    """0..1 clumped strand pattern: thin across the flow, long along it."""
    f = lock_flow(p)
    f = (f - n * f.dot(n)).normalized()  # keep it in the surface
    across = f.cross(n)
    u = p.dot(across) * 13.0
    w = p.dot(f) * 2.2
    clump = 0.5 + 0.5 * math.sin(u * 3.6 + 3.0 * noise.noise(Vector((u * 0.4, w, 1.7))))  # rows of locks
    fine = 0.5 + 0.5 * noise.noise(Vector((u * 2.4, w * 1.5, 9.3)))                       # strands within them
    return clump ** 1.3 * 0.8 + fine * 0.2, f


def mane_length(p):
    """How long the mane is at p: short ruff at the face, long behind the head and on the chest.
    p: in the standing (walker) frame mane_length was tuned against; REST callers pass the
    DROP-compensated position (displace's pa) since the mane was lowered as a rigid group."""
    back = nh.smoothstep(-0.95, -0.55, p.y)
    chest = nh.smoothstep(0.85, 0.45, p.z) * nh.smoothstep(-0.35, -0.6, p.y)
    return 0.012 + 0.036 * max(back, chest)


def displace(bm, tags):
    bm.normal_update()
    moves = {}
    for v in bm.verts:
        t = tags[v]
        p, n = v.co.copy(), v.normal.copy()
        pa = Vector((p.x, p.y, p.z + DROP)) if REST else p   # recover the standing frame for mane_length
        d = Vector((0, 0, 0))
        if t.y > 0.05:
            pat, f = lock_pattern(p, n)
            amt = mane_length(pa) * t.y
            # locks puff outward and droop a little along their flow
            d += n * amt * (0.2 + 0.8 * pat) + f * amt * 0.5 * pat
            d += n * amt * 0.15 * noise.noise(p * 2.5)  # gentle clumping, the locks do the rest
        if t.z > 0.05:
            spike = 1.0 - abs(noise.noise(n * 9.0 + Vector((3, 1, 2))))
            d += n * 0.03 * t.z * spike ** 2
        moves[v] = d
    for v, d in moves.items():
        v.co += d
    # relax the displaced hair so locks stay rounded instead of breaking into shards
    hair = [v for v in bm.verts if tags[v].y > 0.05 or tags[v].z > 0.05]
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=hair, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def decimate(bm, max_tris):
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    dec = obj.modifiers.new("dec", "DECIMATE")
    dec.ratio = min(1.0, max_tris / max(tris, 1))
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def paint(bm):
    """Final colours from the region tags (re-read after decimation) and position.
    pz: p.z moved back into the standing (walker) frame these thresholds were written for - for
    REST the torso/head/mane were lowered by DROP as a rigid group, so pz recovers the same
    anatomical landmark height; legs are rebuilt fresh for REST, so the one leg-specific check
    (the inner-thigh highlight) is skipped there instead of compensated."""
    tags = vertex_tags(bm)
    bm.normal_update()
    col = bm.loops.layers.color["Col"]
    vcol = {}
    for v in bm.verts:
        t, p, n = tags[v], v.co, v.normal
        pz = p.z + DROP if REST else p.z
        # coat: tawny, darker along the spine, pale underneath and on the inner legs
        c = nh.lerp(COAT, COAT_DARK, nh.smoothstep(0.6, 0.95, n.z) * nh.smoothstep(0.7, 0.85, pz))
        under = nh.smoothstep(-0.2, -0.7, n.z)
        inner = 0.0 if REST else (nh.smoothstep(0.08, 0.02, abs(p.x)) * nh.smoothstep(0.55, 0.35, p.z) if p.z < 0.55 else 0.0)
        c = nh.lerp(c, PALE, min(1.0, under * 0.9 + inner * 0.6))
        # muzzle, whisker pads and chin are pale; dark lip line under the whisker pads
        if p.y < -1.04:
            c = nh.lerp(c, PALE, 0.45 * nh.smoothstep(0.91, 0.84, pz))   # tawny bridge, pale lips and chin only
            if 0.808 < pz < 0.822 and p.y < -1.05 and abs(p.x) > 0.012:
                c = nh.lerp(c, LIP, 0.8)
        # pale fur under the eyes
        if -1.06 < p.y < -1.0 and 0.94 < pz < 0.975 and 0.04 < abs(p.x) < 0.11:
            c = nh.lerp(c, PALE, 0.6)
        # ear backs dark
        if pz > 1.07 and abs(p.x) > 0.07 and p.y > -0.9 and n.y > 0.2:
            c = nh.lerp(c, MANE_DARK, 0.7)
        c = nh.lerp(c, COAT_DARK, 0.12 * max(0.0, noise.noise(p * 9.0)))
        # mane: golden at the face to dark behind, lighter on lock crests
        if t.y > 0.02:
            pat, _ = lock_pattern(p, n)
            depth = nh.smoothstep(-0.88, -0.45, p.y) * 0.85 + nh.smoothstep(0.80, 0.50, pz) * 0.35  # light at the face
            m = nh.lerp(MANE_LIGHT, MANE_DARK, min(1.0, depth))
            m = nh.lerp(m, MANE_DARK, 0.35 * (1.0 - pat))
            m = nh.lerp(m, MANE_LIGHT, 0.25 * pat * pat)
            c = nh.lerp(c, m, nh.smoothstep(0.05, 0.6, t.y))
        if t.z > 0.02:
            c = nh.lerp(c, TUFT, nh.smoothstep(0.05, 0.5, t.z))
        vcol[v] = c
    for f in bm.faces:
        for l in f.loops:
            c = vcol[l.vert]
            l[col] = (c[0], c[1], c[2], 1.0)


def details(mb):
    for s in (-1, 1):
        # amber eyes set under the brow, with round pupils
        mb.add(nh.ellipsoid((s * 0.080, -1.042, 1.000), (0.031, 0.013, 0.019), subdivisions=2), LIP)  # dark rim
        mb.add(nh.ellipsoid((s * 0.080, -1.050, 1.000), (0.025, 0.012, 0.016), subdivisions=2), EYE)    # almond
        mb.add(nh.ellipsoid((s * 0.080, -1.060, 1.000), (0.010, 0.005, 0.011), subdivisions=1), PUPIL)
        # whiskers fanning out from the pads
        for k in range(3):
            a = math.radians(-12 + k * 12)
            start = Vector((s * 0.07, -1.12, 0.850 + k * 0.012))
            end = start + Vector((s * math.cos(a) * 0.16, 0.03, math.sin(a) * 0.05))
            mb.add(nh.tube([tuple(start), tuple(end)], [0.0025, 0.0], sides=3), WHISKER)
    # nose leather: broad, flattened, on the end of the bridge
    mb.add(nh.ellipsoid((0, -1.150, 0.905), (0.043, 0.016, 0.024), subdivisions=2,
                        deform=lambda n: 1.0 - 0.35 * max(0.0, -n.z)), NOSE)


def build():
    b = nh.MeshBuilder()
    # torso, head, mane and tail are built exactly as for the walker (so paint()'s thresholds,
    # written for that frame, still apply via its pz compensation), then - for REST - lowered as
    # one rigid group to bring the chest and belly down to the ground
    tb = nh.MeshBuilder()
    torso(tb)
    head(tb)
    if not FEMALE:
        mane_volume(tb)
    (tail_rest if REST else tail)(tb)
    if REST:
        nh.transform(tb.bm, Matrix.Translation((0, 0, -DROP)))
    b.add(tb.bm)
    if REST:
        # lying prone: legs folded, not leg-animated
        front_leg_rest(b, -0.14)
        front_leg_rest(b, 0.14)
        hind_leg_rest(b, -0.15)
        hind_leg_rest(b, 0.15)
    else:
        # walking: left-front and right-hind forward
        front_leg(b, -0.14, -0.12)
        front_leg(b, 0.14, 0.10)
        hind_leg(b, -0.15, 0.08)
        hind_leg(b, 0.15, -0.10)
    fused = b.fuse(voxel=VOXEL, smooth=8, smooth_factor=0.5)
    tags = vertex_tags(fused)
    displace(fused, tags)
    fused = decimate(fused, MAX_TRIS)
    paint(fused)

    mb = nh.MeshBuilder()
    mb.add(fused)
    if REST:
        db = nh.MeshBuilder()
        details(db)
        nh.transform(db.bm, Matrix.Translation((0, 0, -DROP)))
        mb.add(db.bm)
    else:
        details(mb)
    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    if FEMALE:
        obj.data.transform(Matrix.Scale(FEMALE_SCALE, 4))  # about the pivot on the ground
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.55, 0.50, 0.30), views=((35, 25), (-90, 8), (20, 65)))
