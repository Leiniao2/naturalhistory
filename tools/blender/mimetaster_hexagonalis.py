"""
Procedural Mimetaster hexagonalis (Early Devonian marrellomorph, Hunsrueck Slate, Germany)
for map colonies (Swim style).

A Devonian cousin of Marrella: a raised, oval head shield about 1 cm long whose corners are drawn
out into three pairs of long straight spines with spinelets (anterior pair forward, lateral pair
out to the sides, posterior pair back); a short trunk of many small segments under and behind the
shield with a fringe of setose exopods; forward antennae, two pairs of large jointed head
appendages (the first much larger), and eyes on segmented stalks (Kuehl & Rust 2010). Bluish-grey with rusty, paler-tipped rays. Reuses nh_edicam.py helpers. Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/mimetaster_hexagonalis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mimetaster.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.56, 0.60, 0.66)
BODY_DARK = (0.34, 0.38, 0.46)
BELLY = (0.80, 0.80, 0.80)
SHIELD = (0.50, 0.40, 0.36)
RAY = (0.56, 0.32, 0.20)
RAY_TIP = (0.90, 0.80, 0.62)
LEG = (0.80, 0.70, 0.64)
GILL = (0.78, 0.52, 0.48)
EYE = (0.06, 0.05, 0.06)

Y0, Y1, SEG = 0.02, 0.30, 20
CZ = 0.07  # height of the head shield


def width(t):
    return 0.045 * (1 - 0.75 * t ** 1.2)


def placed(bm, angle, origin, tilt=0.0):
    """Rotate a bmesh built along +X about Z by angle (radians), tilt it down, move it to origin."""
    import bmesh
    from mathutils import Matrix
    m = Matrix.Translation(Vector(origin)) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y")
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def ray(mb, ang, ln, r0, spin_side, n_spines):
    """One long shield spine (ang from +X, in radians) with a row of small spinelets."""
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    base = Vector((0, 0, CZ)) + d * 0.05
    pts = [base, base + d * ln * 0.35 + Vector((0, 0, 0.012)), base + d * ln * 0.7 + Vector((0, 0, 0.010)), base + d * ln]

    def col(co, n, base=base, d=d):
        t = max(0.0, min(1.0, (co - base).dot(d) / ln))
        return nh.lerp(RAY, RAY_TIP, nh.smoothstep(0.7, 1.0, t))
    mb.add(nh.tube(pts, [r0, r0 * 0.62, r0 * 0.38, 0.0], sides=8), col)
    side = Vector((-d.y, d.x, 0)) * spin_side
    for j in range(n_spines):
        f = 0.22 + 0.72 * j / max(1, n_spines - 1)
        p = base + d * ln * f + Vector((0, 0, 0.011))
        rr = r0 * (1 - f) * 0.9 + 0.002
        mb.add(ec.spike(p + side * rr * 0.6, p + side * (0.045 * (1 - 0.5 * f)) + d * 0.022, r=0.0035, sides=4), RAY, smooth=False)


def big_leg(mb, s, root, pts_rel, r0, r1):
    """Large uniramous head appendage: jointed, with a spine at each joint."""
    pts = [root]
    for q in pts_rel:
        pts.append(pts[-1] + Vector((s * q[0], q[1], q[2])))
    mb.add(ec.jointed_leg(pts, r0, r1, sides=7), LEG)
    for a, b in zip(pts[1:-1], pts[2:]):
        mb.add(ec.spike(a, a + (b - a).normalized() * 0.03 + Vector((0, 0, -0.012)), r=0.004, sides=3), LEG, smooth=False)


def build():
    mb = nh.MeshBuilder()
    # short trunk of up to 32 small segments tucked under and behind the shield (Wikipedia; Kuehl & Rust 2010)
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, width, z_fn=lambda y: 0.035 - 0.05 * (y - Y0), flat=0.5, sides=10),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, (Y1 - Y0) / SEG, amount=0.5))
    for i in range(SEG):
        t = (i + 0.5) / SEG
        y = Y0 + (Y1 - Y0) * t
        w = width(t)
        z = 0.035 - 0.05 * (y - Y0)
        for s in (-1, 1):
            # setose exopod: a combed paddle fanning out sideways and back (the feathery fringe)
            ln = 0.19 * (1 - 0.8 * t) + 0.02
            ang = (0.0 if s > 0 else math.pi) + s * (0.10 + 0.45 * t)  # sideways, sweeping back
            mb.add(placed(ec.paddle(ln, 0.010 * (1 - 0.4 * t) + 0.004, n=12, taper=0.6, thickness=0.003, comb=5),
                          ang, (s * w * 0.7, y, z + 0.004), tilt=0.12), GILL)
            # walking endopod below
            root = Vector((s * w * 0.6, y, z - 0.01))
            ln2 = 0.035 + 0.035 * (1 - t)
            foot = root + Vector((s * ln2 * 0.7, 0.005, -ln2 * 0.7))
            mb.add(ec.jointed_leg([root, root.lerp(foot, 0.5) + Vector((s * 0.008, 0, 0.008)), foot], 0.005, 0.002, sides=4), LEG, smooth=False)

    # head shield: a raised, rounded hexagonal plate, its six corners drawn out into the spines
    outline = []
    for k in range(48):
        a = k / 48 * math.tau
        r = 0.085 + 0.012 * math.cos(6 * (a - math.radians(15)))
        outline.append((math.cos(a) * r * 0.9, math.sin(a) * r, CZ))
    mb.add(nh.flat_panel(outline, thickness=0.016), SHIELD)
    mb.add(nh.uv_ellipsoid((0, 0.0, CZ + 0.008), (0.06, 0.07, 0.03), 16, 8), SHIELD)
    mb.add(nh.tube([(0, 0.0, CZ - 0.01), (0, 0.01, 0.025)], [0.05, 0.045], sides=10), BODY_DARK)

    # three pairs of long, straight spines with spinelets (dorsal reconstruction: anterior pair
    # forward and nearly parallel, lateral pair out to the sides, posterior pair back, diverging)
    for s in (1, -1):
        ray(mb, math.radians(-90 + s * 9), 0.42, 0.020, s, 9)    # anterior (-Y is forward)
        ray(mb, math.radians(90 - s * 108) if s > 0 else math.radians(180 + 18), 0.36, 0.018, -1 if s > 0 else 1, 8)  # lateral
        ray(mb, math.radians(90 - s * 14), 0.44, 0.020, s, 9)    # posterior

    # antennae: forward between the anterior spines, 10 long + 14 short articles
    for s in (-1, 1):
        a0 = Vector((s * 0.015, -0.07, 0.035))
        mb.add(nh.tube([a0, a0 + Vector((s * 0.02, -0.12, 0.01)), a0 + Vector((s * 0.04, -0.24, 0.01)),
                        a0 + Vector((s * 0.06, -0.32, 0.0))], [0.006, 0.004, 0.002, 0.0], sides=5), LEG)
        # first large appendage: out to the side under the lateral spine, then down and back
        big_leg(mb, s, Vector((s * 0.04, -0.03, 0.025)),
                [(0.12, -0.10, 0.012), (0.16, -0.03, 0.0), (0.05, 0.15, -0.025), (0.0, 0.20, -0.03), (-0.005, 0.10, -0.012)], 0.013, 0.004)
        # second, smaller appendage
        big_leg(mb, s, Vector((s * 0.04, 0.0, 0.02)),
                [(0.09, -0.03, 0.005), (0.10, 0.04, -0.008), (0.03, 0.12, -0.025), (0.0, 0.07, -0.015)], 0.010, 0.003)
        # eyes on segmented stalks on the upper surface of the shield
        e0 = Vector((s * 0.025, -0.045, CZ + 0.02))
        e = e0 + Vector((s * 0.025, -0.02, 0.02))
        mb.add(nh.tube([e0, e], [0.006, 0.005], sides=6), BODY_DARK)
        mb.add(nh.ellipsoid(e, (0.010, 0.010, 0.009), subdivisions=2), EYE)
    obj = mb.to_object("Mimetaster", roughness=0.4)
    return ec.centre(obj)


if __name__ == "__main__":
    ec.export(build, "Mimetaster")
