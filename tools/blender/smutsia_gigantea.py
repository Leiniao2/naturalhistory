"""
Procedural giant ground pangolin (Smutsia gigantea, rainforests and savannas of
equatorial Africa) for map colonies: the largest pangolin, about 1.4-1.8 m long
including the tail and up to 33 kg.

A long body whose back arches high over the loins (the highest point is above the
hind legs), tapering forward to a small, narrow, conical head carried low, and back
into a very long, broad, thick tail whose far half rests on the ground. The back,
flanks, outer limbs, crown and tail are covered in large overlapping keratin scales
like a pine cone: each a low shield, rounded in front and drawn to a blunt point
behind, laid in alternating rows with the rear edges lifted. Short, stout legs: the
forefeet carry three huge curved digging claws, folded under so it walks on its
knuckles; the hind feet are broad and flat. Olive grey-brown scales with paler worn
edges over dark grey-brown skin on the face, belly and inner legs; no ear pinnae.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/smutsia_gigantea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SmutsiaGigantea.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SCALE = (0.32, 0.24, 0.12)        # olive grey-brown keratin (linear values)
SCALE_LIGHT = (0.44, 0.36, 0.21)
SCALE_EDGE = (0.58, 0.48, 0.31)   # paler worn rear edges
SKIN = (0.28, 0.24, 0.21)         # dark grey-brown face, belly and legs
NOSE = (0.06, 0.045, 0.04)
CLAW = (0.30, 0.25, 0.18)

# body axis: (y, z, radius) from snout tip to tail tip
# the back arches high over the loins (above the hind legs), the head hangs low and the tail's far
# half lies on the ground
AXIS = [(-0.865, 0.118, 0.010), (-0.855, 0.121, 0.024), (-0.82, 0.137, 0.034), (-0.77, 0.165, 0.047),
        (-0.71, 0.20, 0.064), (-0.65, 0.237, 0.088),
        (-0.56, 0.29, 0.13), (-0.40, 0.36, 0.175), (-0.20, 0.425, 0.205), (0.02, 0.465, 0.215),
        (0.18, 0.445, 0.20), (0.32, 0.38, 0.17), (0.46, 0.29, 0.145), (0.62, 0.20, 0.125),
        (0.78, 0.13, 0.10), (0.92, 0.08, 0.065), (1.02, 0.05, 0.025)]
LEGS = (  # (x top, y top, z top, x foot, y foot, front)
    (0.10, -0.33, 0.36, 0.14, -0.37, True),
    (0.12, 0.13, 0.42, 0.15, 0.11, False),
)


def axis_at(y):
    for (y0, z0, r0), (y1, z1, r1) in zip(AXIS, AXIS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, r0 + (r1 - r0) * t
    return AXIS[-1][1], AXIS[-1][2]


def plate_mesh(w, ln, th, n=12, bend=0.0):
    """One scale: a low shield, local x across, +y toward its free (rear) edge, +z out. Rounded in
    front, drawn to a blunt point behind, domed on top with a raised mid-line, thin underneath.
    48 triangles."""
    bm = bmesh.new()
    outer, inner = [], []
    for k in range(n):
        a = k / n * math.tau
        ca, sa = math.cos(a), math.sin(a)
        rear = max(0.0, ca)
        x = w * sa * (1.0 - 0.55 * rear * rear)
        y = ln * ca * (1.0 + 0.12 * rear)
        # bent to follow the convex body, so the free tip lies on the scales behind instead of sticking up
        outer.append(bm.verts.new((x, y, -bend * ln * (y / ln) ** 2)))
        inner.append(bm.verts.new((x * 0.55, y * 0.55 - ln * 0.05, th * 0.75 - bend * ln * (0.55 * y / ln) ** 2)))
    top = bm.verts.new((0.0, -ln * 0.08, th))
    bot = bm.verts.new((0.0, -ln * 0.05, -th * 0.35))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([top, inner[j], inner[k]])
        bm.faces.new([inner[k], inner[j], outer[j], outer[k]])
        bm.faces.new([bot, outer[k], outer[j]])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def lay_plate(mb, loc, nrm, fwd, w, ln, tilt=0.16, bend=0.22):
    """Places a plate on the skin at loc (normal nrm), its free edge pointing along fwd."""
    fwd = (fwd - nrm * fwd.dot(nrm)).normalized()
    side = nrm.cross(fwd).normalized()
    up = (nrm * math.cos(tilt) - fwd * math.sin(tilt)).normalized()
    f2 = up.cross(side).normalized()
    if f2.dot(fwd) < 0:
        side, f2 = -side, -f2
    rot = Matrix((side, f2, up)).transposed()
    c = loc + up * (ln * 0.06) + fwd * ln * 0.30
    plate = plate_mesh(w, ln, max(0.005, w * 0.15), bend=bend)
    nh.transform(plate, rot.to_4x4())
    nh.transform(plate, Matrix.Translation(c))
    shade = 0.5 + 0.5 * noise.noise(c * 13.0)
    base = nh.lerp(SCALE, SCALE_LIGHT, shade * 0.7)

    def col(co, n, c=c, rot=rot, ln=ln, base=base):
        lv = rot.transposed() @ (co - c)
        return nh.lerp(base, SCALE_EDGE, nh.smoothstep(0.30, 0.95, lv.y / ln))

    mb.add(plate, col)


def build():
    b = nh.MeshBuilder()
    b.add(nh.tube([(0, y, z) for y, z, _r in AXIS], [r for _y, _z, r in AXIS], sides=20, scale_xy=(1.04, 0.92)),
          SKIN)
    claws = []
    legs = []
    for (xt, yt, zt, xf, yf, front) in LEGS:
        for sx in (-1, 1):
            top = Vector((sx * xt, yt, zt))
            foot = Vector((sx * xf, yf, 0.0))
            knee = top.lerp(foot, 0.5) + Vector((0, 0.03 if front else -0.03, 0))
            rad = [0.085, 0.064, 0.05] if front else [0.105, 0.075, 0.056]
            b.add(nh.tube([tuple(top), tuple(knee), tuple(foot + Vector((0, 0, 0.045)))], rad, sides=12), SKIN)
            legs.append((top, knee, foot, front, sx))
            if front:
                # knuckle-walking: the hand rests on the backs of the folded digits, claws curled under
                b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.02, 0.032))), (0.055, 0.058, 0.038)), SKIN)
                for a in (-0.35, 0.0, 0.35):
                    claws.append((foot + Vector((math.sin(a) * 0.032, -0.05, 0.036)), True))
            else:
                b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.035, 0.022))), (0.06, 0.09, 0.027)), SKIN)
                for a in (-0.6, -0.3, 0.0, 0.3, 0.6):
                    claws.append((foot + Vector((math.sin(a) * 0.048, -0.11 + abs(a) * 0.03, 0.012)), False))
    # small nose pad at the snout tip
    b.add(nh.ellipsoid((0, -0.858, 0.117), (0.022, 0.014, 0.019)), NOSE)  # the blunt, rounded nose pad
    fused = b.fuse(voxel=0.011, smooth=4, smooth_factor=0.5, max_tris=5000)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    # body and tail scales: rows from the crown (behind the bare snout) to the tail tip; each row covers
    # the top and sides, and the tail is scaled all round
    y = -0.75
    row = 0
    while y < 0.99:
        za, ra = axis_at(y)
        head = y < -0.5
        n_round = max(7, int(ra * (85 if head else 58)))
        sweep = math.radians(52 if y < -0.68 else (100 if y < -0.6 else (128 if y < 0.30 else 178)))
        for k in range(n_round + 1):
            a = -sweep + 2 * sweep * (k + 0.5 * (row % 2)) / n_round
            if abs(a) > sweep:
                continue
            d = Vector((math.sin(a), 0, math.cos(a)))
            o = Vector((0, y, za))
            loc, nrm, _i, _dist = tree.ray_cast(o + d * 0.5, -d)
            if loc is None:
                continue
            w = ra * 2 * sweep / n_round * 0.66 + 0.010
            mb_w = w * (0.85 if abs(a) > 1.9 else 1.0) * (0.85 if head else 1.0)
            lay_plate(mb, loc, nrm, Vector((0, 1, -0.15 if y > 0.3 else 0.0)), mb_w, mb_w * 1.35,
                      tilt=0.08 if y < -0.45 else 0.16, bend=0.28 if y < -0.45 else 0.10)
        y += ra * 0.40 + 0.022 if not head else ra * 0.30 + 0.012
        row += 1
    # outer limbs: scales point down the leg
    for top, knee, foot, front, sx in legs:
        down = (foot - top).normalized()
        for row, t in enumerate((0.40, 0.52, 0.64, 0.76) if front else (0.42, 0.54, 0.66, 0.78)):
            p = top.lerp(knee, t * 2) if t < 0.5 else knee.lerp(foot, (t - 0.5) * 2)
            for a in (-1.1, -0.55, 0.0, 0.55, 1.1):
                a += 0.27 * (row % 2)
                d = Vector((sx * math.cos(a), -math.sin(a), 0.0)).normalized()
                loc, nrm, _i, _dist = tree.ray_cast(p + d * 0.3, -d)
                if loc is None or loc.z > 0.36:
                    continue
                w = 0.040 - 0.004 * row
                lay_plate(mb, loc, nrm, down, w, w * 1.3, tilt=0.10, bend=0.0)
    # small, heavy-lidded eyes low on the side of the head, just behind the gape line
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.046, -0.752, 0.186), (sx, -0.25, 0.2), 0.012, SKIN, iris=(0.05, 0.035, 0.025))
    for p, front in claws:
        if front:
            # big curved claws folded back under the wrist
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.045, -0.02))), tuple(p + Vector((0, -0.035, -0.038))),
                            tuple(p + Vector((0, 0.0, -0.038)))], [0.015, 0.013, 0.008, 0.0], sides=6), CLAW)
        else:
            mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.03, -0.008)))], [0.009, 0.0], sides=5), CLAW)
    obj = mb.to_object("SmutsiaGigantea")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "SmutsiaGigantea", ground=(0.40, 0.42, 0.28), views=((35, 25), (-90, 5), (0, 10)))
