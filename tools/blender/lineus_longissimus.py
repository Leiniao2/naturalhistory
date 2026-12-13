"""
Bootlace worm (Lineus longissimus), a ribbon worm (nemertean): an immensely long, soft,
slightly flattened, glossy chocolate-brown to blackish worm with fine paler lengthwise lines,
lying in the loose, tangled heap it forms under stones. The front end rises from the pile:
a slightly widened, spatulate head with a long groove (cephalic slit) on each side and the
pore of the proboscis at its tip. Swim style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/BootlaceWorm.fbx
"""

import math

import bmesh
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

BROWN = (0.13, 0.075, 0.055)     # live animals: blackish chocolate-brown (Erik Jacobsson photo; MarLIN)
DARK = (0.07, 0.04, 0.035)
LINE = (0.30, 0.20, 0.15)        # faint paler lengthwise lines
PURPLE = (0.16, 0.08, 0.12)      # purplish iridescent sheen
HEAD = (0.20, 0.11, 0.08)
TIP = (0.62, 0.50, 0.40)         # pale snout tip (MarLIN)
SLIT = (0.05, 0.03, 0.03)
R = 0.026
FLAT = (1.35, 0.70)              # ribbon section: wider than tall


def path():
    """Head raised and reaching out of a loose, irregular tangle of loops (a contracted worm
    lies 'coiled in writhing knots'), built as a smooth random walk kept inside a low heap."""
    rng = random.Random(7)
    pts = []
    # head and neck: up and forwards out of the pile, a gentle S
    for p in ((0.02, -0.92, 0.17), (-0.03, -0.82, 0.15), (0.02, -0.70, 0.10), (0.06, -0.56, 0.06)):
        pts.append(Vector(p))
    pos = Vector((0.06, -0.44, 0.045))
    head = math.radians(80)
    step = 0.03
    centre = Vector((0.0, 0.05, 0.0))
    for i in range(300):
        turn = 0.22 * noise.noise(Vector((i * 0.045, 1.3, 7.7))) + 0.09 * math.sin(i * 0.021)
        d = Vector((pos.x - centre.x, (pos.y - centre.y) / 0.85, 0))
        if d.length > 0.40:  # steer back into the heap
            want = math.atan2(-d.y, -d.x)
            diff = (want - head + math.pi) % math.tau - math.pi
            turn += 0.16 * diff
        head += turn
        pos = pos + Vector((math.cos(head), math.sin(head), 0)) * step
        z = 0.03 + 0.075 * (0.5 + 0.5 * math.sin(i * 0.083 + rng.uniform(0, 0.2))) \
            + 0.025 * noise.noise(Vector((i * 0.06, 4.0, 2.0)))
        pts.append(Vector((pos.x, pos.y, max(z, 0.022))))
    return pts


def ribbon(pts, radii, sides):
    """Tube with a flattened elliptical section whose flat faces stay level (side = tangent x Z),
    so the ribbon lies flat on the seabed instead of twisting onto its edge."""
    bm = bmesh.new()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        fwd = (b - a).normalized()
        side = fwd.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(fwd).normalized()
        if i == 0 or i == len(pts) - 1:
            rings.append([bm.verts.new(p)])
            continue
        rings.append([bm.verts.new(p + side * math.cos(k / sides * math.tau) * r * FLAT[0]
                                   + up * math.sin(k / sides * math.tau) * r * FLAT[1]) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[k], b[(k + 1) % sides]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()
    rings, sides = 640, 9
    pts, total = wm.resample(wm.catmull(path(), 6), rings)

    def rad(t):
        r = R * (0.85 + 0.3 * (0.5 + 0.5 * noise.noise(Vector((t * 40.0, 2.0, 5.0)))))  # contracted / stretched stretches
        if t < 0.02:
            r *= 0.75 + 0.45 * math.sin(t / 0.02 * math.pi / 2)   # spatulate head
        return r * (1 - 0.85 * nh.smoothstep(0.8, 1.0, t))      # tail drawn out to a thread
    radii = [rad(k / rings) for k in range(rings + 1)]
    bm = ribbon(pts, radii, sides)
    kd = KDTree(len(pts))
    for k, p in enumerate(pts):
        kd.insert(p, k)
    kd.balance()

    def col(co, n):
        _p, k, _d = kd.find(co)
        t = k / rings
        c = nh.lerp(BROWN, DARK, 0.5 + 0.5 * noise.noise(co * 7))
        c = nh.lerp(c, PURPLE, 0.35 * max(0.0, noise.noise(co * 3 + Vector((3, 1, 0)))))
        if k % 3 == 0:  # fine transverse wrinkles
            c = tuple(x * 0.8 for x in c)
        a = (co - pts[k])
        if a.length > 1e-6 and abs(math.sin(math.atan2(a.z, a.x) * 4)) < 0.1:
            c = nh.lerp(c, LINE, 0.45)
        if t < 0.03:
            c = nh.lerp(TIP, HEAD, nh.smoothstep(0.0, 0.012, t))
        return c
    mb.add(bm, col)
    # cephalic slits: a deep groove along each side of the head
    tan = (pts[6] - pts[0]).normalized()
    side = tan.cross(Vector((0, 0, 1))).normalized()
    for sx in (-1, 1):
        p0 = pts[1] + side * sx * R * FLAT[0] * 0.78
        p1 = pts[9] + side * sx * R * FLAT[0] * 0.78
        mb.add(nh.tube([p0, p1], [R * 0.1, R * 0.1], sides=4), SLIT, smooth=False)
    return ec.centre(mb.to_object("BootlaceWorm", roughness=0.22))


if __name__ == "__main__":
    ec.export(build, "BootlaceWorm")
