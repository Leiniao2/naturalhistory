"""
Procedural low-poly mosquito (Culex pipiens) in flight, for swarms over wetland tiles.

Round head with big dark compound eyes, long straight proboscis, bushy antennae,
humped thorax, slender banded abdomen, two narrow glassy wings in a shallow V (see-through
membranes, nh_model.WING_ALPHA, with a mosquito's fine dark scaly veins: the costa all round
the margin, the forked second radial and medial veins and the cubitus and anal vein reaching
the trailing edge, only two crossveins; laid out with apis_mellifera.vein_parts),
tiny halteres and six long jointed legs (hind pair raised). Faces -Y, pivot at
the body centre.

Usage:
  blender --background --python tools/blender/mosquito.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mosquito.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import apis_mellifera as bee  # noqa: E402  (the shared few-celled wing veins)

# Palette
# Culex pipiens: light/grey-brown, golden-brown scutum, abdomen dark with pale
# yellowish basal bands on each tergite, pale belly, legs dark and unbanded.
BODY_DARK = (0.24, 0.17, 0.10)
BODY_MID = (0.34, 0.25, 0.16)
THORAX = (0.58, 0.40, 0.22)
SCALE_WHITE = (0.80, 0.72, 0.52)  # pale buff basal bands
EYE = (0.05, 0.05, 0.06)
EYE_SHEEN = (0.22, 0.20, 0.24)
WING_EDGE = (0.50, 0.52, 0.55)
WING = (0.72, 0.74, 0.76)        # glassy grey: see-through (nh_model.WING_ALPHA)
VEIN = (0.12, 0.11, 0.11)        # dark-scaled veins
VEIN_PALE = (0.28, 0.27, 0.27)

# Culicid wing veins in (u, v): u root 0 .. tip 1, v leading edge 0 .. trailing edge 1.
WING_VEINS = [
    ([(0.0, 0.0), (0.50, 0.0), (0.90, 0.0)], 1.2),                                # costa ...
    ([(0.90, 0.0), (0.975, 0.2), (0.985, 0.6), (0.95, 1.0), (0.80, 1.0)], 0.45),   # ... round the tip
    ([(0.01, 0.06), (0.25, 0.07), (0.50, 0.0)], 0.6),                             # Sc
    ([(0.02, 0.10), (0.40, 0.12), (0.75, 0.06), (0.88, 0.0)], 0.9),               # R1
    ([(0.30, 0.14), (0.52, 0.22), (0.66, 0.25)], 0.7),                            # Rs, R2+3
    ([(0.66, 0.25), (0.84, 0.16), (0.94, 0.05)], 0.6),                            # R2
    ([(0.66, 0.25), (0.86, 0.30), (0.97, 0.32)], 0.6),                            # R3
    ([(0.52, 0.22), (0.78, 0.42), (0.975, 0.62)], 0.6),                           # R4+5
    ([(0.02, 0.16), (0.30, 0.38), (0.58, 0.52), (0.68, 0.56)], 0.7),              # M
    ([(0.68, 0.56), (0.84, 0.70), (0.93, 0.92)], 0.55),                           # M1+2
    ([(0.68, 0.56), (0.78, 0.80), (0.84, 1.0)], 0.55),                            # M3+4
    ([(0.565, 0.235), (0.58, 0.515)], 0.4),                                       # r-m
    ([(0.02, 0.22), (0.30, 0.55), (0.52, 0.80), (0.62, 1.0)], 0.6),               # CuA
    ([(0.48, 0.48), (0.50, 0.74)], 0.4),                                          # m-cu
    ([(0.03, 0.30), (0.26, 0.72), (0.40, 1.0)], 0.5),                             # anal vein
]
LEG = (0.33, 0.26, 0.18)
LEG_PALE = (0.50, 0.40, 0.28)
HALTERE = (0.70, 0.62, 0.45)

# Key positions (Y is the body axis, head toward -Y)
HEAD = Vector((0.0, -0.36, 0.06))
THORAX_C = Vector((0.0, -0.13, 0.08))
ABDOMEN_START = Vector((0.0, 0.04, 0.04))


def build_head(mb):
    # one rounded head; the big compound eyes are part of its surface (kidney-shaped,
    # wrapping the front and sides, almost meeting above), not separate beads.
    def bulge(n):
        return 1.0 + 0.10 * max(0.0, abs(n.x) * 0.8 - 0.1 + max(0.0, -n.y) * 0.3)

    def col(co, n):
        eye = abs(n.x) > 0.30 or (n.y < -0.35 and n.z > -0.35)
        if n.y < -0.75 and n.z < 0.15:  # clypeus between the eyes, proboscis base
            eye = False
        if n.y > 0.35 or (n.z > 0.75 and n.y > -0.2):
            eye = False  # occiput: brown with pale scales
        if eye:
            return nh.lerp(EYE, EYE_SHEEN, max(0.0, n.z) * 0.8)
        return nh.lerp(BODY_MID, SCALE_WHITE, 0.35 * max(0.0, n.z))

    mb.add(nh.uv_ellipsoid(HEAD, (0.078, 0.072, 0.074), segments=18, rings=12, deform=bulge), col)

    # proboscis: long, straight, angled slightly down
    tip = HEAD + Vector((0.0, -0.46, -0.10))
    mb.add(nh.tube([HEAD + Vector((0, -0.06, -0.02)), HEAD.lerp(tip, 0.5) + Vector((0, -0.03, -0.01)), tip],
                   [0.012, 0.008, 0.0], sides=4), BODY_DARK)
    # palps either side of the proboscis, short
    for sx in (-1, 1):
        mb.add(nh.tube([HEAD + Vector((sx * 0.015, -0.06, -0.02)),
                        HEAD + Vector((sx * 0.022, -0.17, -0.05))],
                       [0.008, 0.0], sides=3), nh.lerp(BODY_DARK, SCALE_WHITE, 0.35))

    # antennae: thin shafts with whorls of short bristles (plumose look)
    for sx in (-1, 1):
        base = HEAD + Vector((sx * 0.02, -0.06, 0.04))
        tip = HEAD + Vector((sx * 0.11, -0.27, 0.13))
        mb.add(nh.tube([base, base.lerp(tip, 0.5), tip], [0.006, 0.005, 0.0], sides=3), BODY_MID)
        axis = (tip - base).normalized()
        side = axis.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(axis).normalized()
        for i in range(1, 6):
            t = i / 6.0
            p = base.lerp(tip, t)
            length = 0.055 * (1.0 - t * 0.6)
            for k in range(4):
                a = k / 4 * math.tau + i * 0.4
                d = (side * math.cos(a) + up * math.sin(a) + axis * 0.5).normalized()
                mb.add(nh.tube([p, p + d * length], [0.003, 0.0], sides=3, cap_start=False),
                       nh.lerp(BODY_MID, (0.55, 0.5, 0.45), 0.5))


def build_thorax(mb):
    # humped thorax: taller toward the front
    def hump(n):
        return 1.0 + 0.18 * max(0.0, n.z) * max(0.0, 1.0 - abs(n.y + 0.2))

    def col(co, n):
        c = nh.lerp(THORAX, BODY_MID, max(0.0, -n.z) * 0.9)
        # paler prescutellar area at the back of the scutum
        if n.z > 0.5 and n.y > 0.35:
            c = nh.lerp(c, SCALE_WHITE, 0.4)
        return c

    mb.add(nh.uv_ellipsoid(THORAX_C, (0.085, 0.16, 0.105), segments=16, rings=12, deform=hump), col)
    # scutellum / neck joint
    mb.add(nh.uv_ellipsoid(HEAD.lerp(THORAX_C, 0.55), (0.04, 0.05, 0.04), segments=8, rings=6), BODY_MID)


def build_abdomen(mb):
    # One continuous tapering tube, curving gently down; 8 segments painted as dark
    # tergites with pale basal bands, and a faint pinch at each segment boundary.
    n_seg = 8
    length = 0.68
    steps = n_seg * 3
    pts, radii = [], []
    for i in range(steps + 1):
        t = i / steps
        pts.append(ABDOMEN_START + Vector((0.0, t * length, -0.07 * t * t)))
        seg_phase = (t * n_seg) % 1.0
        pinch = 1.0 - 0.12 * (1.0 - min(seg_phase, 1.0 - seg_phase) * 2.0) ** 4
        radii.append(0.052 * (1.0 - 0.5 * t ** 2) * (0.82 + 0.18 * math.sin(math.pi * t)) * pinch)
    radii[0] *= 0.7
    radii[-1] = 0.0

    def col(co, n):
        t = max(0.0, min(0.999, (co.y - ABDOMEN_START.y) / length))
        phase = (t * n_seg) % 1.0
        if n.z < -0.35:
            return nh.lerp(BODY_MID, SCALE_WHITE, 0.55)  # pale, unbanded sternites
        c = BODY_DARK
        if phase < 0.22 and t > 0.05:
            c = nh.lerp(c, SCALE_WHITE, 0.85)
        return c

    mb.add(nh.tube(pts, radii, sides=10, scale_xy=(1.0, 0.85)), col)
    # cerci at the tip
    end = pts[-1]
    for sx in (-1, 1):
        mb.add(nh.tube([end + Vector((0, -0.02, 0)), end + Vector((sx * 0.018, 0.05, -0.012))],
                       [0.007, 0.0], sides=3), BODY_MID)


def wing_outline(sx):
    """Narrow, rounded wing in the XY plane; root at origin, pointing outward and back."""
    pts = []
    length, width = 0.70, 0.10
    n = 14
    for i in range(n + 1):  # leading edge root -> tip
        t = i / n
        x = t * length
        y = -width * 0.35 * math.sin(math.pi * min(1.0, t * 1.05)) * (1.0 - 0.3 * t)
        pts.append((x, y, 0.0))
    for i in range(n, -1, -1):  # trailing edge tip -> root
        t = i / n
        x = t * length
        y = width * 0.65 * math.sin(math.pi * min(1.0, t)) ** 0.8 * (0.6 + 0.4 * t)
        pts.append((x, y, 0.0))
    # drop duplicate tip/root points
    clean = []
    for p in pts:
        if not clean or (Vector(p) - Vector(clean[-1])).length > 1e-5:
            clean.append(p)
    if (Vector(clean[0]) - Vector(clean[-1])).length < 1e-5:
        clean.pop()
    return [(x * sx, y, z) for x, y, z in clean]


def build_wings(mb):
    root_y = THORAX_C.y - 0.02
    for sx in (-1, 1):
        bm = nh.flat_panel(wing_outline(sx), thickness=0.006)
        # sweep back ~48°, lift into a shallow V (~18°)
        sweep = Matrix.Rotation(math.radians(48 * sx), 4, "Z")
        dihedral = Matrix.Rotation(math.radians(18 * sx), 4, "Y")
        root = Vector((sx * 0.06, root_y, THORAX_C.z + 0.09))
        place = Matrix.Translation(root) @ sweep @ dihedral
        nh.transform(bm, place)

        def col(co, n, root=root):
            d = (co - root).length / 0.72
            # a little darker at the root, glassy toward the edge
            return nh.lerp(WING_EDGE, WING, nh.smoothstep(0.0, 0.3, d))

        mb.add(bm, col, smooth=False, alpha=nh.WING_ALPHA)

        def pos(u, v, sx=sx, place=place):
            length, width = 0.70, 0.10
            t = u * 0.985
            f = -width * 0.35 * math.sin(math.pi * min(1.0, t * 1.05)) * (1.0 - 0.3 * t)
            b = width * 0.65 * math.sin(math.pi * min(1.0, t)) ** 0.8 * (0.6 + 0.4 * t)
            return place @ Vector((sx * t * length, f + (b - f) * v, 0.0))
        normal = (sweep @ dihedral).to_3x3() @ Vector((0, 0, 1))
        for vbm, vcol in bee.vein_parts(pos, WING_VEINS, 51 + sx, 0.0019, VEIN, VEIN_PALE, thickness=0.008,
                                        normal=normal, amp=(0.015, 0.025)):
            mb.add(vbm, vcol, smooth=False)

    # halteres: tiny knobbed stalks behind the wings
    for sx in (-1, 1):
        base = Vector((sx * 0.07, THORAX_C.y + 0.10, THORAX_C.z + 0.03))
        tip = base + Vector((sx * 0.07, 0.03, 0.03))
        mb.add(nh.tube([base, tip], [0.006, 0.004], sides=3), HALTERE)
        mb.add(nh.uv_ellipsoid(tip, (0.014, 0.014, 0.014), segments=6, rings=4), HALTERE)


def leg_path(sx, pair):
    """Coxa at the thorax underside -> femur up/out -> knee -> tibia down -> long tarsus.
    pair: 0 front, 1 middle, 2 hind (hind legs raised behind, typical in flight)."""
    hip = Vector((sx * 0.05, THORAX_C.y - 0.06 + pair * 0.07, THORAX_C.z - 0.08))
    if pair == 0:    # forward and down
        knee = hip + Vector((sx * 0.20, -0.22, -0.02))
        ankle = knee + Vector((sx * 0.10, -0.25, -0.30))
        toe = ankle + Vector((sx * 0.05, -0.12, -0.28))
    elif pair == 1:  # straight out and down
        knee = hip + Vector((sx * 0.30, -0.02, 0.02))
        ankle = knee + Vector((sx * 0.20, 0.02, -0.36))
        toe = ankle + Vector((sx * 0.08, 0.05, -0.32))
    else:            # backward, tarsi curving up
        knee = hip + Vector((sx * 0.24, 0.28, 0.02))
        ankle = knee + Vector((sx * 0.16, 0.32, -0.18))
        toe = ankle + Vector((sx * 0.04, 0.30, 0.10))
    return hip, knee, ankle, toe


def build_legs(mb):
    for pair in range(3):
        for sx in (-1, 1):
            hip, knee, ankle, toe = leg_path(sx, pair)
            # femur, tibia, tarsus as separate thin tubes so the joints read
            mb.add(nh.tube([hip, knee], [0.014, 0.011], sides=4), LEG)
            mb.add(nh.tube([knee, ankle], [0.011, 0.008], sides=4), LEG)
            mid = ankle.lerp(toe, 0.5)
            mb.add(nh.tube([ankle, mid, toe], [0.007, 0.005, 0.0], sides=3), LEG)
            # Culex legs are unbanded: only the knee tips are a little paler
            mb.add(nh.uv_ellipsoid(knee, (0.012, 0.012, 0.012), segments=6, rings=4), LEG_PALE)


def build():
    mb = nh.MeshBuilder()
    build_head(mb)
    build_thorax(mb)
    build_abdomen(mb)
    build_wings(mb)
    build_legs(mb)
    obj = mb.to_object("Mosquito", roughness=0.45)
    # pivot at the body centre (between thorax and abdomen)
    centre = THORAX_C.lerp(ABDOMEN_START, 0.5)
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "Mosquito", views=((35, 25), (-90, 8), (150, 55)))
