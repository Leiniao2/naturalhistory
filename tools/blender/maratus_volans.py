"""
Procedural peacock spider (Maratus volans) for map colonies, the displaying male.

A jumping spider only 4-5 mm long from the heaths and open woodland of eastern Australia. The
male courts by raising his abdomen upright and unfolding two side flaps into a fan, and waving
his long third pair of legs, black with white tips, on either side of it. Modelled in that
display: a square, high-fronted cephalothorax with the huge, forward-facing main eyes (black
with a green sheen), short pale hairy legs I, II and IV on the ground, legs III raised high and
splayed, and the fan held up behind the head, leaning back so it shows from above. The fan's
pattern: a broad yellow-orange rim, nested rainbow arcs of red-orange and iridescent blue and
turquoise rising from its base, and a teal-green central band crossed by red bars. The
cephalothorax is striped red-orange and iridescent blue above, orange with blue stripes on the
face, with white hair low on the sides. Built with nh_ar_living_spider (body, eyes, legs).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/maratus_volans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MaratusVolans.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

NAME = "MaratusVolans"
C = q.srgb
RIM = C(0.98, 0.74, 0.10)         # yellow-orange rim of the fan
ORANGE = C(0.93, 0.38, 0.08)      # red-orange arcs
RED = C(0.80, 0.12, 0.06)
BLUE = C(0.22, 0.42, 0.95)        # iridescent blue arcs
TURQ = C(0.12, 0.74, 0.82)        # turquoise
TEAL = C(0.08, 0.55, 0.42)        # central green-teal band
FRINGE = C(0.92, 0.90, 0.85)
DARK = C(0.10, 0.07, 0.05)
HAIR = C(0.70, 0.68, 0.64)        # pale grey hairy legs
HAIR_DARK = C(0.35, 0.28, 0.22)
BLACK = C(0.05, 0.04, 0.04)
WHITE = C(0.97, 0.96, 0.94)
EYE = C(0.03, 0.03, 0.03)
EYE_SHINE = C(0.25, 0.75, 0.45)   # the green sheen of the main eyes

PARAMS = dict(
    base=0.09,
    ceph=(0.11, 0.13, 0.085), ceph_box=0.32, ceph_front_h=0.3,
    abd=(0.05, 0.06, 0.05), abd_lift=0.0, abd_tilt=0.0,
    leg_r=0.022, leg_taper=0.5,
    # legs I, II and IV on the ground; III is raised in the display (added below)
    # short, stout jumping-spider legs (photos: legs I about the cephalothorax length and a half)
    legs=((-0.8, -0.34, 0.25, 0.15), (-0.3, -0.10, 0.29, 0.15), (0.7, 0.32, 0.27, 0.16)),
    palp_len=0.10, palp_r=0.017,
    cheli=(0.028, 0.03, 0.03),
    ceph_col=DARK, ceph_dark=BLACK,
    abd_col=DARK,
    leg_col=HAIR, leg_ring=HAIR_DARK,
    gloss=0.1, hairy=0.35,
    eyes="jumping", eye_col=EYE, eye_shine=EYE_SHINE,
)


def ceph_paint(co, n, c, cx, cy):
    """Stripes on the cephalothorax: red-orange and blue above, orange and blue on the face,
    white hair low on the sides."""
    x = abs(co.x - c.x) / cx + 0.04 * noise.noise(co * 30.0)
    if co.z < c.z - 0.25 * (c.z - 0.09) and n.z < 0.3:  # low on the sides and below: white hair
        return WHITE if n.z > -0.3 else BLACK
    # lengthwise stripes over the top and down the face: blue, orange, turquoise, red, dark edge
    for edge, col in ((0.12, BLUE), (0.36, ORANGE), (0.52, TURQ), (0.74, RED), (9.0, BLACK)):
        if x < edge:
            return col


def recolour_ceph(mb, ceph_c, p):
    """Paints the cephalothorax shell of the spider builder's mesh (skipping the eyes)."""
    cx, cy, cz = p["ceph"]
    box = p["ceph_box"]
    bm = mb.bm
    bm.normal_update()
    skip = [Vector(p["eye_col"]), Vector(p["eye_shine"])]
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            u = Vector(((co.x - ceph_c.x) / cx, (co.y - ceph_c.y) / (cy * (1 + box)), (co.z - ceph_c.z) / (cz * 1.4)))
            if u.length > 1.25 or co.z < ceph_c.z - cz * 0.6:
                continue
            col = loop[mb.col]
            if any((Vector(col[:3]) - e).length < 0.02 for e in skip):
                continue
            if col[0] > 0.2:      # legs / palps (pale): leave them
                continue
            loop[mb.col] = (*ceph_paint(co, loop.vert.normal, ceph_c, cx, cy), col[3])


def fan_colour(x, y):
    """The fan's front: x -1..1 across, y 0..1 up from its base (polar about the base centre)."""
    r = math.hypot(x, y)
    a = abs(x)
    if r > 0.97:
        return FRINGE
    if r > 0.80:
        return RIM
    if a < 0.13 + 0.05 * y:                         # central teal band with red bars
        return RED if (y * 9.0) % 1.0 < 0.28 and y > 0.2 else TEAL
    bands = ((0.67, ORANGE), (0.57, BLUE), (0.46, ORANGE), (0.36, TURQ), (0.25, RED), (0.0, BLUE))
    for r0, col in bands:
        if r > r0:
            return col
    return BLUE


def fan(center, half_w, height, tilt_deg, thick=0.008, nr=22, na=40):
    """A semi-elliptical fan facing -Y, standing up from `center`, leaning back by tilt_deg."""
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    front, back, uvs = {}, {}, {}
    for i in range(nr + 1):
        r = i / nr
        for j in range(na + 1):
            th = math.pi * j / na
            x, y = math.cos(th) * r, math.sin(th) * r
            cup = 0.04 * (x * x) * half_w      # cupped slightly forward at the sides
            p = Vector((x * half_w, -cup, y * height))
            front[i, j] = bm.verts.new(p + Vector((0, -thick / 2, 0)))
            back[i, j] = bm.verts.new(p + Vector((0, thick / 2, 0)))
            uvs[i, j] = (x, y)
    faces = []
    for i in range(nr):
        for j in range(na):
            q4 = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            ff = bm.faces.new([front[k] for k in q4])
            fb = bm.faces.new([back[k] for k in reversed(q4)])
            faces.append((ff, [uvs[k] for k in q4], True))
            faces.append((fb, [uvs[k] for k in reversed(q4)], False))
    for j in range(na):        # rim
        bm.faces.new([front[nr, j], front[nr, j + 1], back[nr, j + 1], back[nr, j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f, uv, is_front in faces:
        cx = sum(u[0] for u in uv) / 4
        cy = sum(u[1] for u in uv) / 4
        c = fan_colour(cx, cy) if is_front else DARK
        for loop in f.loops:
            loop[col] = (*c, 1.0)
    for f in bm.faces:
        if not any(f is g for g, _u, _b in faces):
            for loop in f.loops:
                loop[col] = (*FRINGE, 1.0)
    nh.transform(bm, Matrix.Rotation(math.radians(tilt_deg), 4, "X"))
    nh.transform(bm, Matrix.Translation(center))
    return bm


def raised_leg(mb, hip, sx):
    """Leg III held up and out beside the fan: pale femur, black hairy tibia and metatarsus,
    a white tip."""
    knee = hip + Vector((sx * 0.20, 0.02, 0.17))
    ankle = knee + Vector((sx * 0.10, 0.03, 0.22))
    tip = ankle + Vector((sx * 0.03, 0.0, 0.09))
    sp.segment_leg(mb, [hip, knee], [0.018, 0.016], HAIR, None, 7)
    mb.add(nh.ellipsoid(knee, (0.018,) * 3, 2), HAIR_DARK)
    mb.add(nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [0.016, 0.022, 0.016], sides=8), BLACK)  # hairy brush
    mb.add(nh.tube([ankle, tip], [0.013, 0.009], sides=7), BLACK)
    mb.add(nh.uv_ellipsoid(tip + Vector((sx * 0.005, 0, 0.012)), (0.014, 0.014, 0.022), 8, 6), WHITE)


FEMALE = "--female" in sys.argv   # femaleModel: drab mottled brown-grey, no fan, all legs on the ground
FEM_BROWN = C(0.42, 0.33, 0.24)
FEM_DARK = C(0.22, 0.17, 0.12)
FEM_PALE = C(0.66, 0.58, 0.46)


def build_female():
    q.standard_view()
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    p.update(dict(abd=(0.085, 0.12, 0.075), legs=PARAMS["legs"][:2] + ((0.2, 0.10, 0.27, 0.15),) + PARAMS["legs"][2:],
                  ceph_col=FEM_BROWN, ceph_dark=FEM_DARK, abd_col=FEM_BROWN, leg_col=FEM_PALE, leg_ring=FEM_DARK))
    mb, ceph_c, abd_c = sp.build_spider(p)
    # mottle the abdomen and cephalothorax (the builder's flat browns)
    bm = mb.bm
    for f in bm.faces:
        for loop in f.loops:
            c = loop[mb.col]
            if (Vector(c[:3]) - Vector(FEM_BROWN)).length < 0.05:
                k = noise.noise(loop.vert.co * 60.0)
                loop[mb.col] = (*nh.lerp(FEM_BROWN, FEM_DARK if k < 0 else FEM_PALE, min(0.7, abs(k) * 1.2)), c[3])
    cx, cy, cz = p["ceph"]
    return sp.finish(mb, NAME + "Female", p["base"] + cz * 0.5, True, roughness=0.5)


def build():
    if FEMALE:
        return build_female()
    q.standard_view()
    p = dict(sp.DEFAULTS)
    p.update(PARAMS)
    mb, ceph_c, abd_c = sp.build_spider(p)
    recolour_ceph(mb, ceph_c, p)
    cx, cy, cz = p["ceph"]
    for sx in (1, -1):
        hip = Vector((sx * cx * 0.85, ceph_c.y + 0.2 * cy * 0.8, p["base"] + cz * 0.6))
        raised_leg(mb, hip, sx)
    base = Vector((0, ceph_c.y + cy * 1.1, p["base"] + cz * 1.2))
    mb.add(fan(base, 0.40, 0.36, -42), None)
    return sp.finish(mb, NAME, p["base"] + cz * 0.5, True, roughness=0.4)


if __name__ == "__main__":
    nh.run(build, NAME + "Female" if FEMALE else NAME, ground=(0.45, 0.40, 0.30), background=(0.55, 0.58, 0.55),
           views=((35, 30), (0, 75), (-90, 10), (0, 12)))
