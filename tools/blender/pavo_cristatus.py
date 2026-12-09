"""
Procedural Indian peafowl (Pavo cristatus, Pleistocene to today; India and Sri Lanka), a
displaying peacock, for map colonies.

A large pheasant about 1 m long without the train: an iridescent royal-blue neck and breast, a
fan-shaped crest of bare-shafted feathers tipped with blue, white stripes above and below the
eye, a green, scaly-looking back, barred buff wings with chestnut flight feathers, long grey
legs, and the famous train of about 200 long upper tail coverts, raised here in display as a
shimmering green-bronze fan studded with "eyes" (deep blue centres ringed turquoise and
bronze). Built with nh_pal_bird.py (+ nh_birds_ratites_kit.py for the train and crest).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pavo_cristatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PavoCristatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

BLUE = (0.04, 0.22, 0.70)
BLUE_DEEP = (0.02, 0.10, 0.40)
GREEN = (0.12, 0.42, 0.22)
TRAIN = (0.20, 0.45, 0.16)
BRONZE = (0.62, 0.48, 0.16)
TURQ = (0.10, 0.65, 0.62)
WING = (0.62, 0.52, 0.36)
WHITE = (0.95, 0.95, 0.92)

SPEC = nb.Spec(
    name="PavoCristatus",
    body=(0.13, 0.24, 0.15), body_z=0.55, body_pitch=4,
    neck_len=0.30, neck_r=0.055, neck_lean=12, head_r=0.055,
    beak_len=0.06, beak_h=0.03, beak_w=0.025, beak_hook=0.1,
    leg_len=0.42, leg_r=0.022, thigh_r=0.06, toe_len=0.08,
    wing=0.24, tail=0.0,
    plumage=BLUE, back=GREEN, pale=BLUE_DEEP, head_col=BLUE, wing_col=WING,
    beak_col=(0.72, 0.66, 0.55), leg_col=(0.55, 0.52, 0.50), eye_r=0.012, shaggy=0.3,
    voxel=0.008, max_tris=7000, ground=(0.45, 0.42, 0.30),
)

LEAN = math.radians(18)   # the fan leans back from vertical


def panel(outline, n, thickness):
    """Thin slab from a closed outline, extruded along n (nh.flat_panel extrudes along z)."""
    import bmesh
    bm = bmesh.new()
    top = [bm.verts.new(Vector(p) + n * thickness * 0.5) for p in outline]
    bot = [bm.verts.new(Vector(p) - n * thickness * 0.5) for p in outline]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    k = len(outline)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def feather(root, d, perp, n, length, width):
    """One train feather as a thin leaf-shaped panel in the fan plane, with its eye near the tip."""
    m = Matrix((perp, d, n)).transposed()   # local x -> perp, y -> d, z -> n
    outline = []
    steps = 10
    for i in range(steps + 1):
        t = i / steps
        if t <= 0.8:
            w = 0.2 + 0.8 * (t / 0.8) ** 0.7
        else:
            w = math.sqrt(max(0.0, 1 - ((t - 0.8) / 0.2) ** 2))
        outline.append(Vector((width * max(w, 0.05), t * length, 0)))
    outline += [Vector((-p.x, p.y, 0)) for p in reversed(outline)]
    pts = [tuple(root + m @ p) for p in outline]
    bm = panel(pts, n, 0.006)
    shells = [(bm, lambda co, nrm, r=root: nh.lerp(TRAIN, (0.30, 0.50, 0.18), nh.smoothstep(0.0, length, (co - r).length)))]
    eye_c = root + d * length * 0.80 + n * 0.005
    for k, (r, col) in enumerate(((1.0, BRONZE), (0.72, TURQ), (0.42, BLUE_DEEP))):
        e = nh.ellipsoid((0, 0, 0), (width * 0.95 * r, width * 1.2 * r, 0.004), subdivisions=1, rotation=m)
        nh.transform(e, Matrix.Translation(eye_c + n * 0.0025 * k))
        shells.append((e, col))
    return shells


def build():
    obj = nb.build(SPEC)
    bx, by, bz = SPEC.body
    vs = obj.data.vertices
    ymin = min(v.co.y for v in vs)
    head_y = ymin + SPEC.beak_len + SPEC.head_r * 0.75
    near = [v.co.z for v in vs if abs(v.co.y - head_y) < 0.02]
    head = Vector((0, head_y, max(near) - SPEC.head_r))

    def paint(co, n, c):
        if abs(c[0] - SPEC.beak_col[0]) < 0.03 and abs(c[2] - SPEC.beak_col[2]) < 0.03:
            return None
        if co.z < SPEC.leg_len * 0.8:
            return None
        d = co - head
        # white stripes above and below the eye
        if abs(co.x) > SPEC.head_r * 0.5 and -SPEC.head_r * 0.6 < d.y < SPEC.head_r * 0.5:
            if abs(d.z - SPEC.head_r * 0.42) < SPEC.head_r * 0.12 or abs(d.z + SPEC.head_r * 0.12) < SPEC.head_r * 0.12:
                return WHITE
        # green scaly back behind the neck, barred buff wings, chestnut primaries
        if co.y > -by * 0.2 and n.z > 0.3 and co.z > SPEC.body_z:
            scale = noise.noise(co * 80)
            return nh.lerp(GREEN, (0.04, 0.18, 0.10), 0.5 * max(0.0, scale))
        if abs(c[0] - WING[0]) < 0.08 and abs(c[2] - WING[2]) < 0.08:
            bar = math.sin(co.y * 140) > 0.4
            col = nh.lerp(WING, (0.20, 0.16, 0.10), 0.6 if bar else 0.0)
            return nh.lerp(col, (0.55, 0.25, 0.10), nh.smoothstep(by * 0.4, by * 0.9, co.y))
        return nh.lerp(c, BLUE_DEEP, 0.3 * max(0.0, noise.noise(co * 50)))
    kit.repaint(obj, paint)

    mb = nh.MeshBuilder()
    # the train raised in a fan behind the bird
    root = Vector((0, by * 0.75, SPEC.body_z + bz * 0.2))
    n_f = 27
    for i in range(n_f):
        a = math.radians(-82 + 164 * i / (n_f - 1))
        d = Vector((math.sin(a), math.cos(a) * math.sin(LEAN), math.cos(a) * math.cos(LEAN))).normalized()
        fan_n = Vector((0, -math.cos(LEAN), math.sin(LEAN)))   # the fan's front faces forward
        perp = fan_n.cross(d).normalized()
        nn = d.cross(perp).normalized()
        length = 0.95 - 0.22 * abs(a) / math.radians(82)
        for bm, col in feather(root + fan_n * 0.002 * (i % 2), d, perp, nn, length, 0.075):
            mb.add(bm, col)
    # a second, shorter row of eyes in front
    for i in range(n_f - 4):
        a = math.radians(-74 + 148 * i / (n_f - 5))
        d = Vector((math.sin(a), math.cos(a) * math.sin(LEAN), math.cos(a) * math.cos(LEAN))).normalized()
        fan_n = Vector((0, -math.cos(LEAN), math.sin(LEAN)))
        perp = fan_n.cross(d).normalized()
        nn = d.cross(perp).normalized()
        length = 0.66 - 0.15 * abs(a) / math.radians(74)
        for bm, col in feather(root + fan_n * 0.012, d, perp, nn, length, 0.064):
            mb.add(bm, col)
    # crest: a little fan of bare shafts with blue tips
    for k in range(6):
        a = math.radians(-25 + 10 * k)
        r0 = head + Vector((0, SPEC.head_r * 0.1, SPEC.head_r * 0.8))
        tip = r0 + Vector((0.09 * math.sin(a * 1.6), 0.02, 0.09 * math.cos(a * 1.6)))
        mb.add(nh.tube([tuple(r0), tuple(tip)], [0.003, 0.002], sides=4), (0.15, 0.20, 0.30))
        mb.add(nh.ellipsoid(tuple(tip), (0.006, 0.012, 0.010), subdivisions=1), BLUE)
    return kit.attach(obj, mb)


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
