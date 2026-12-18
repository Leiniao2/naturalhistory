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

--female: the peahen (PavoCristatusFemale.fbx, species.json femaleModel), drawn at the peacock's
scale beside him: a little smaller, brown-grey with fine pale scalloping above, a whitish face
and throat with a dark stripe through the eye, a metallic green lower neck, a whitish belly, a
short brown tail with no train and a small brown crest edged green.

Usage:
  blender --background --python tools/blender/pavo_cristatus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/PavoCristatus.fbx (PavoCristatusFemale.fbx)
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

BLUE = (0.04, 0.22, 0.70)
BLUE_DEEP = (0.02, 0.10, 0.40)
GREEN = (0.12, 0.42, 0.22)
TRAIN = (0.20, 0.45, 0.16)
BRONZE = (0.62, 0.48, 0.16)
TURQ = (0.10, 0.65, 0.62)
WING = (0.62, 0.52, 0.36)
WHITE = (0.95, 0.95, 0.92)

# a slim, small head lofted into the slim neck (no ball head): (dy, dz, half width, up, down) from
# the head centre, bill base to nape
HEAD = (
    (-0.050, -0.006, 0.012, 0.014, 0.013),
    (-0.040, -0.004, 0.021, 0.023, 0.021),
    (-0.022, 0.000, 0.030, 0.032, 0.028),
    (0.000, 0.000, 0.034, 0.035, 0.032),
    (0.024, -0.008, 0.034, 0.032, 0.034),
    (0.042, -0.024, 0.034, 0.029, 0.035),
    (0.052, -0.044, 0.036, 0.028, 0.036),
)


def beak(b, s, bb):
    """Slender, slightly arched pale bill lofted from the face."""
    b.add(qk.bill(bb + Vector((0, 0.004, 0.0)), s.beak_len, s.beak_h * 1.1, s.beak_w, hook=0.35, droop=0.006,
                  ridge=0.3, keel=0.2, taper=0.8), s.beak_col)


SPEC = nb.Spec(
    name="PavoCristatus",
    body=(0.13, 0.24, 0.15), body_z=0.41, body_pitch=4,
    neck_len=0.23, neck_r=0.040, neck_lean=16, head_r=0.057,
    beak_len=0.06, beak_h=0.03, beak_w=0.025, beak_hook=0.1,
    leg_len=0.28, leg_r=0.024, thigh_r=0.07, toe_len=0.08,
    wing=0.24, tail=0.0,
    plumage=BLUE, back=GREEN, pale=BLUE_DEEP, head_col=BLUE, wing_col=WING,
    beak_col=(0.72, 0.66, 0.55), leg_col=(0.55, 0.52, 0.50), eye_r=0.009, shaggy=0.3,
    head_stations=HEAD, eye_at=(-0.25, 0.15), eye_ring=WHITE, beak_fn=beak,
    voxel=0.008, max_tris=7000, ground=(0.45, 0.42, 0.30),
)

# the peahen: brown-grey, whitish below and on the face, a metallic green lower neck
HEN_BROWN = (0.40, 0.33, 0.25)
HEN_DARK = (0.24, 0.19, 0.14)
HEN_PALE = (0.86, 0.82, 0.74)
HEN_GREEN = (0.10, 0.40, 0.30)
HEN_WING = (0.46, 0.38, 0.28)

HEN = replace(
    SPEC, name="PavoCristatusFemale",
    body=(0.13, 0.215, 0.145), body_z=0.38, body_pitch=2,
    neck_len=0.21, neck_r=0.038, neck_lean=16, head_r=0.054, eye_ring=(0.20, 0.16, 0.12), beak_len=0.055, beak_h=0.028, beak_w=0.023,
    leg_len=0.26, leg_r=0.022, thigh_r=0.065, toe_len=0.075,
    wing=0.22, tail=0.08,
    plumage=HEN_BROWN, back=HEN_DARK, pale=HEN_PALE, head_col=HEN_GREEN, wing_col=HEN_WING,
    shaggy=0.3,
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


def head_of(obj, spec):
    """The head centre of a finished nb.build() bird."""
    vs = obj.data.vertices
    head_y = min(v.co.y for v in vs) + spec.beak_len + spec.head_r * 0.75
    near = [v.co.z for v in vs if abs(v.co.y - head_y) < 0.02]
    return Vector((0, head_y, max(near) - spec.head_r))


def crest(mb, head, r, length, shaft, tip):
    """The crest: a narrow fan of bare shafts, spread across, each with a small flat tip."""
    for k in range(11):
        a = math.radians(-32 + 64 * k / 10)
        r0 = head + Vector((0, r * 0.1, r * 0.55))
        end = r0 + Vector((length * math.sin(a), 0.02 * length / 0.09, length * math.cos(a)))
        mb.add(nh.tube([tuple(r0), tuple(end)], [0.0022, 0.0015], sides=4), shaft)
        mb.add(nh.ellipsoid(tuple(end), (0.0065, 0.0025, 0.009), subdivisions=1), tip)


def build_hen():
    s = HEN
    obj = nb.build(s)
    bx, by, bz = s.body
    head = head_of(obj, s)
    neck_base = s.body_z + bz * 0.35

    def paint(co, n, c):
        if abs(c[0] - s.beak_col[0]) < 0.03 and abs(c[2] - s.beak_col[2]) < 0.03:
            return None
        if co.z < s.leg_len * 0.8:
            return None
        d = co - head
        on_head = d.length < s.head_r * 1.5
        if on_head:
            # brown crown and nape; whitish face and throat with a dark stripe through the eye
            if d.z > s.head_r * 0.45 or d.y > s.head_r * 0.6:
                return HEN_BROWN
            if abs(co.x) > s.head_r * 0.45 and abs(d.z - s.head_r * 0.15) < s.head_r * 0.13 and d.y > -s.head_r * 0.7:
                return HEN_DARK
            return HEN_PALE
        if co.z > neck_base + bz * 0.25 and co.y < -by * 0.55:
            # the neck: pale throat running down into metallic green, browner at the nape
            green = nh.lerp(HEN_GREEN, (0.05, 0.25, 0.20), 0.5 * max(0.0, noise.noise(co * 70)))
            green = nh.lerp(green, HEN_BROWN, nh.smoothstep(0.3, 0.8, n.y))
            return nh.lerp(green, HEN_PALE, nh.smoothstep(head.z - s.head_r * 2.2, head.z - s.head_r * 0.8, co.z))
        # whitish belly and breast below; brown-grey above, finely scalloped paler
        if n.z < -0.25 and co.y < by * 0.5:
            return nh.lerp(HEN_PALE, HEN_BROWN, 0.25 * max(0.0, noise.noise(co * 60)))
        if abs(c[0] - HEN_WING[0]) < 0.06 and abs(c[2] - HEN_WING[2]) < 0.06:
            bar = math.sin(co.y * 120) > 0.5
            col = nh.lerp(HEN_WING, HEN_DARK, 0.45 if bar else 0.0)
            return nh.lerp(col, (0.30, 0.22, 0.14), nh.smoothstep(by * 0.4, by * 0.9, co.y))
        scallop = math.sin(co.y * 150 + math.sin(co.x * 120) * 2.0) > 0.6
        base = nh.lerp(HEN_BROWN, (0.20, 0.24, 0.18), nh.smoothstep(-by * 0.2, -by * 0.7, co.y) * 0.6)  # a green-glossed dark breast
        col = nh.lerp(base, (0.62, 0.55, 0.44), 0.35 if scallop else 0.0)
        return nh.lerp(col, HEN_DARK, 0.25 * max(0.0, noise.noise(co * 50)))
    kit.repaint(obj, paint)

    mb = nh.MeshBuilder()
    # the short, broad, rounded brown tail (no train), a third of the body's length, held level
    tail = nh.ellipsoid((0, 0, 0), (0.06, 0.08, 0.016), subdivisions=3, rotation=Matrix.Rotation(-0.08, 3, "X"))
    nh.transform(tail, Matrix.Translation((0, by * 0.85 + 0.05, s.body_z + bz * 0.2)))
    mb.add(tail, lambda co, n: nh.lerp(HEN_DARK, HEN_BROWN, 0.4 * max(0.0, noise.noise(co * 60))))
    # a small crest of chestnut plumes
    crest(mb, head, s.head_r, 0.06, (0.30, 0.24, 0.18), (0.42, 0.28, 0.16))
    return kit.attach(obj, mb)


def build():
    obj = nb.build(SPEC)
    bx, by, bz = SPEC.body
    head = head_of(obj, SPEC)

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
        # the folded wings along the flanks: barred buff coverts, chestnut primaries behind
        if co.y > -by * 0.35 and abs(n.x) > 0.45 and co.z > SPEC.body_z - bz * 0.35:
            bar = math.sin(co.y * 140 + co.z * 40) > 0.4
            col = nh.lerp(WING, (0.20, 0.16, 0.10), 0.6 if bar else 0.0)
            return nh.lerp(col, (0.55, 0.25, 0.10), nh.smoothstep(by * 0.3, by * 0.8, co.y))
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
    crest(mb, head, SPEC.head_r, 0.09, (0.15, 0.20, 0.30), BLUE)
    return kit.attach(obj, mb)


if __name__ == "__main__":
    if "--female" in sys.argv:
        nh.run(build_hen, HEN.name, ground=HEN.ground, views=((35, 20), (-90, 5), (150, 35)))
    else:
        nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
