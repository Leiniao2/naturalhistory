"""
Philodina roseola, a bdelloid rotifer (~0.43-0.5 mm), shown feeding: a slender, translucent,
spindle-shaped body (width about a quarter of the length, cross-section a slightly flattened
ellipse, fine longitudinal cuticle folds), the bright red-orange stomach glowing through the
mid-trunk, a narrow neck carrying the two small trochal discs of the corona on short pedicels
(each disc about a third of the head width, fringed with a dense crown of cilia), a short
dorsal antenna on the neck, two orange cerebral eyespots, and a long telescoping foot of
ring-like pseudosegments ending in two acute spurs and tiny toes. References: Plewka,
plingfactory.de Philodina roseola sheet; Wikimedia Commons "Philodina sp." photos.
Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/BdelloidRotifer.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BODY = (0.86, 0.74, 0.68)      # translucent rosy cuticle
FOOT = (0.80, 0.78, 0.76)      # paler, greyer foot
FOLD = (0.70, 0.62, 0.60)      # pseudosegment joints
GUT = (0.90, 0.34, 0.12)       # red-orange stomach showing through
DISC = (0.78, 0.60, 0.48)      # brownish trochal discs
CILIA = (0.95, 0.93, 0.90)
EYE = (0.92, 0.30, 0.06)       # orange cerebral eyespots
SPUR = (0.86, 0.84, 0.80)

# (y, half-width) from the neck behind the corona (front, -Y) to the foot tip.
# max width 0.25 of the total length (Plewka ventral photo 0.26, Commons dorsal 0.22).
PROFILE = [(-0.43, 0.040), (-0.39, 0.046), (-0.34, 0.054), (-0.28, 0.070), (-0.20, 0.094),
           (-0.11, 0.116), (-0.03, 0.126), (0.05, 0.122), (0.12, 0.100), (0.17, 0.075),
           (0.21, 0.060), (0.27, 0.052), (0.33, 0.045), (0.38, 0.038), (0.42, 0.031),
           (0.45, 0.025), (0.47, 0.020)]
JOINTS = [-0.39, -0.34, 0.20, 0.26, 0.32, 0.37, 0.415, 0.448]  # pseudosegment rings
FLAT = 0.86  # cross-section height : width


def spine_z(y):
    """Gentle arch: the foot curves down, the neck lifts slightly."""
    z = 0.0
    if y > 0.12:
        z -= 0.10 * ((y - 0.12) / 0.36) ** 2
    if y < -0.25:
        z += 0.02 * ((-0.25 - y) / 0.18)
    return z


def body():
    pts, radii = [], []
    for (y0, r0), (y1, r1) in zip(PROFILE, PROFILE[1:]):
        n = 4
        for k in range(n):
            u = k / n
            y = y0 + (y1 - y0) * u
            r = r0 + (r1 - r0) * (0.5 - 0.5 * math.cos(u * math.pi))
            for j in JOINTS:  # telescoping rings: a soft pinch at each joint
                r *= 1.0 - 0.05 * math.exp(-((y - j) / 0.006) ** 2)
            pts.append(Vector((0, y, spine_z(y))))
            radii.append(r)
    pts.append(Vector((0, PROFILE[-1][0] + 0.012, spine_z(PROFILE[-1][0] + 0.012))))
    radii.append(0.012)
    bm = nh.tube(pts, radii, sides=20, scale_xy=(1.0, FLAT))
    # fine longitudinal cuticle folds on the trunk (silhouette ripple, not a box)
    for v in bm.verts:
        y = v.co.y
        if -0.25 < y < 0.17:
            a = math.atan2(v.co.z - spine_z(y), v.co.x)
            w = math.sin(math.pi * (y + 0.25) / 0.42)
            k = 1.0 + 0.025 * w * math.cos(10 * a)
            v.co.x *= k
            v.co.z = spine_z(y) + (v.co.z - spine_z(y)) * k
    return bm


def body_col(co, n):
    y = co.y
    c = BODY if y < 0.15 else nh.lerp(BODY, FOOT, min(1.0, (y - 0.15) / 0.06))
    # stomach: an oval glowing through the mid-trunk, clear cuticle round its edges
    half = 0.125
    lat = 0.8 * min(1.0, abs(co.x) / half)
    ell = ((y + 0.01) / 0.15) ** 2 + (lat / 0.95) ** 2
    g = max(0.0, min(1.0, (1.15 - ell) / 0.45))
    c = nh.lerp(c, GUT, 0.90 * g * (0.8 + 0.2 * abs(n.z)))
    c = nh.lerp(c, (0.92, 0.62, 0.46), 0.35 * math.exp(-((y + 0.27) / 0.08) ** 2))  # rosy neck glands
    for j in JOINTS:
        if abs(y - j) < 0.006:
            c = nh.lerp(c, FOLD, 0.6)
    return c


def corona(mb):
    for s in (-1, 1):
        base = Vector((s * 0.018, -0.43, 0.022))
        out = Vector((s * 0.55, -1.0, 0.18)).normalized()   # discs splay forward and outward
        cen = base + out * 0.065
        # pedicel
        mb.add(nh.tube([base, base + out * 0.03, cen], [0.026, 0.024, 0.030], sides=12,
                       cap_start=False), BODY)
        # cup-shaped disc, axis along `out`
        rot = out.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        disc = nh.uv_ellipsoid((0, 0, 0), (0.040, 0.016, 0.040), segments=20, rings=8)
        nh.transform(disc, Matrix.Translation(cen) @ rot)
        mb.add(disc, DISC)
        # dense crown of cilia round the rim, two staggered rows
        side = out.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(out).normalized()
        for row, (n, ln, rr) in enumerate(((44, 0.030, 0.038), (44, 0.022, 0.036))):
            for k in range(n):
                a = (k + 0.5 * row) / n * math.tau
                radial = side * math.cos(a) + up * math.sin(a)
                root = cen + radial * rr + out * (0.006 - 0.004 * row)
                tip = root + (radial * 0.75 + out * 0.65).normalized() * ln
                mb.add(nh.tube([root, tip], [0.0035, 0.0], sides=3, cap_start=False), CILIA, smooth=False)
    # upper lip / rostrum knob between the discs, with the orange eyespots behind it
    mb.add(nh.ellipsoid((0, -0.445, 0.030), (0.020, 0.024, 0.018), subdivisions=2), BODY)
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.013, -0.405, 0.054), (0.007, 0.011, 0.004), subdivisions=1), EYE)
    # dorsal antenna on the neck
    a0 = Vector((0, -0.36, 0.050))
    mb.add(nh.tube([a0, a0 + Vector((0, 0.010, 0.035)), a0 + Vector((0, 0.022, 0.058))],
                   [0.008, 0.006, 0.005], sides=6, cap_start=False), BODY)
    for k in range(6):  # tiny sensory tuft at its tip
        a = k / 6 * math.tau
        t = a0 + Vector((0, 0.022, 0.058))
        mb.add(nh.tube([t, t + Vector((0.008 * math.cos(a), 0.004 + 0.006 * math.sin(a), 0.012))],
                       [0.0015, 0.0], sides=3, cap_start=False), CILIA, smooth=False)


def foot_tip(mb):
    yb = 0.40
    for s in (-1, 1):
        # two acute spurs pointing back and slightly out
        r = Vector((s * 0.022, yb, spine_z(yb) + 0.004))
        tip = Vector((s * 0.050, yb + 0.085, spine_z(yb + 0.085) + 0.004))
        mid = r.lerp(tip, 0.4) + Vector((s * 0.004, 0, 0))
        mb.add(nh.tube([r, mid, tip], [0.010, 0.006, 0.0], sides=8, cap_start=False), SPUR)
    # four tiny toes at the end (two dorsal, two terminal)
    ye = 0.475
    for sx, sz, ln in ((-1, 1, 0.020), (1, 1, 0.020), (-1, -1, 0.026), (1, -1, 0.026)):
        r = Vector((sx * 0.006, ye, spine_z(ye) + sz * 0.004))
        t = r + Vector((sx * 0.006, ln, -0.006 + sz * 0.003))
        mb.add(nh.tube([r, t], [0.004, 0.0015], sides=5, cap_start=False), SPUR)


def build():
    mb = nh.MeshBuilder()
    mb.add(body(), body_col)
    corona(mb)
    foot_tip(mb)
    return ec.centre(mb.to_object("BdelloidRotifer", roughness=0.25))


if __name__ == "__main__":
    nh.run(build, "BdelloidRotifer", background=(0.08, 0.14, 0.16), views=((35, 30), (90, 5), (-30, 20)))
