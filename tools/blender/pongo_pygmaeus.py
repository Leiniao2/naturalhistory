"""
Procedural Bornean orangutan (Pongo pygmaeus, Pleistocene to today; orangutans
once ranged across mainland Southeast Asia and southern China) for map colonies.

The largest tree-living animal, adult males about 1.4 m tall and 80-100 kg:
extremely long arms (spanning over 2 m), short bowed legs, no tail, a pot belly
and long, shaggy rust-red hair hanging from the arms and flanks. Shown on the
ground as orangutans move there: on fists and on the curled edges of the feet,
the trunk sloping up to heavy shoulders. The flanged male's ape face: flat and
dished, small close-set eyes under a brow, a small flat nose, a jutting mouth
with thick lips, broad cheek pads (flanges) framing it and a big throat sac.
Own geometry (helpers from nh_neo_hominin.py). Faces -Y, pivot on the ground.

--female: the adult female (PongoPygmaeusFemale.fbx, species.json femaleModel), also how
unflanged males look: about half the male's weight (x0.82 linear), a bare, narrow face with no
cheek pads and no throat sac.

Usage:
  blender --background --python tools/blender/pongo_pygmaeus.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/PongoPygmaeus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
from nh_neo_hominin import _frame_ellipsoid, _ik  # noqa: E402

FEMALE = "--female" in sys.argv
NAME = "PongoPygmaeusFemale" if FEMALE else "PongoPygmaeus"
COAT = (0.48, 0.17, 0.05)       # rust-orange hair (linear; photos read brighter than the old 0.38,0.12,0.03)
COAT_DARK = (0.26, 0.08, 0.02)
FACE = (0.17, 0.15, 0.14)     # dark grey-black bare skin
HAIR, SKIN, SAC = (1, 0, 0), (0, 1, 0), (0, 0, 1)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def axis_loft(p0, p1, rows, sides=28):
    """Tube along p0->p1 with egg sections: rows of (t, half-width, belly depth, back depth)."""
    ax = (p1 - p0).normalized()
    back = (Z - ax * Z.dot(ax)).normalized()     # the back side of the trunk (up, away from the belly)
    bm = bmesh.new()
    rings = []
    for t, a, dbelly, dback in rows:
        c = p0.lerp(p1, t)
        ring = []
        for k in range(sides):
            u = k / sides * math.tau
            sn = math.sin(u)
            ring.append(bm.verts.new(c + X * a * math.cos(u) + back * (dback if sn > 0 else dbelly) * sn))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, back


def lock(b, top, down, ln, r, out=Vector((0, 0, 0))):
    """A hank of long hair hanging from `top`: a flattened, tapering lobe (thin through the curtain,
    broad along it), length and sway varied. Neighbouring hanks overlap into one shaggy curtain with a
    ragged lower edge - the old round tubes read as a comb of spikes."""
    h = noise.noise(top * 37.0)
    ln *= 0.75 + 0.6 * abs(h)
    r *= 0.85 + 0.4 * abs(noise.noise(top * 53.0))
    out = out + Vector((h * 0.4, noise.noise(top * 29.0) * 0.4, 0))
    d = (down + out * 0.2).normalized()
    o = out - d * out.dot(d)
    o = o.normalized() if o.length > 1e-4 else (X if abs(d.x) < 0.9 else Y)
    w = d.cross(o).normalized()
    o = w.cross(d).normalized()
    c = top + d * ln * 0.45
    # broad upper part, then a narrower ragged tip
    b.add(_frame_ellipsoid(c, (r * 1.6, r * 0.32, ln * 0.5), w, o, d, subdivisions=3), HAIR)
    b.add(_frame_ellipsoid(c + d * ln * 0.35 + w * r * 0.5 * h, (r * 0.8, r * 0.28, ln * 0.3), w, o, d,
                           subdivisions=2), HAIR)


def shag(bm):
    """Coarse long hair: streaky displacement along the hanging direction on the hair (not on the face)."""
    bm.normal_update()
    col = bm.loops.layers.color.get("Col")
    hairy = {}
    for f in bm.faces:
        for l in f.loops:
            hairy[l.vert] = l[col][0] > 0.5
    for v in bm.verts:
        if not hairy.get(v) or v.co.z < 0.04:
            continue
        co = v.co
        streak = noise.noise(Vector((co.x * 70.0, co.y * 70.0, co.z * 9.0)))
        v.co += v.normal * (0.004 + 0.005 * streak)
    bm.normal_update()


def head(b, hc, flanged):
    """Ape face toward -Y: flat dished face, forward orbits under a brow, small flat nose, jutting
    mouth with thick lips; the flanged male adds cheek pads and a throat sac."""
    def P(x, y, z):
        return hc + Vector((x, y, z))
    k = 1.0 if flanged else 0.9
    b.add(nh.ellipsoid(tuple(P(0, 0.03, 0.035 * k)), (0.080 * k, 0.090, 0.085 * k)), HAIR)        # cranium (high crown)
    b.add(nh.ellipsoid(tuple(P(0, -0.045, -0.005)), (0.068 * k, 0.050, 0.080 * k)), SKIN)          # face: broad and flat
    b.add(nh.tube([tuple(P(-0.058 * k, -0.082, 0.032)), tuple(P(0, -0.095, 0.040)), tuple(P(0.058 * k, -0.082, 0.032))],
                  [0.014, 0.015, 0.014], sides=10), SKIN)                                               # brow over the orbits
    b.add(nh.ellipsoid(tuple(P(0, -0.088, -0.010)), (0.022, 0.016, 0.040)), SKIN)                  # low flat nose bridge
    b.add(nh.ellipsoid(tuple(P(0, -0.100, -0.036)), (0.026, 0.016, 0.016)), SKIN)                  # nose pad
    b.add(nh.ellipsoid(tuple(P(0, -0.088, -0.080)), (0.058 * k, 0.055, 0.046)), SKIN)              # muzzle: jutting jaws
    b.add(nh.ellipsoid(tuple(P(0, -0.130, -0.062)), (0.048 * k, 0.022, 0.020)), SKIN)              # upper lip (long, thick)
    b.add(nh.ellipsoid(tuple(P(0, -0.124, -0.102)), (0.042 * k, 0.024, 0.022)), SKIN)              # lower lip, pouting
    b.add(nh.ellipsoid(tuple(P(0, -0.080, -0.125)), (0.050 * k, 0.045, 0.030)), SKIN)              # chin and jaw
    if flanged:
        for sx in (-1, 1):   # cheek pads: tall flat ovals standing out either side, facing forward
            yaw = Matrix.Rotation(math.radians(-sx * 4), 3, 'Z')
            b.add(_frame_ellipsoid(P(sx * 0.094, -0.052, -0.020), (0.070, 0.022, 0.098), yaw @ X, yaw @ Y, Z), SKIN)
        # throat sac: a broad bag draped from the chin over the chest, not a ball
        b.add(_frame_ellipsoid(P(0, -0.035, -0.175), (0.125, 0.075, 0.095), X, Vector((0, 1, 0.5)).normalized(),
                               Vector((0, -0.5, 1)).normalized()), SAC)
        b.add(nh.ellipsoid(tuple(P(0, -0.110, -0.160)), (0.050, 0.030, 0.050)), HAIR)             # beard
    else:
        for sx in (-1, 1):
            b.add(nh.ellipsoid(tuple(P(sx * 0.065, -0.040, -0.030)), (0.022, 0.030, 0.040)), SKIN)  # cheeks
    return [P(sx * 0.026 * k, -0.098, 0.012) for sx in (-1, 1)]


def build():
    b = nh.MeshBuilder()
    flanged = not FEMALE
    m = 1.0 if flanged else 0.85            # the male's heavier shoulders and trunk
    p0, p1 = Vector((0, 0.26, 0.50)), Vector((0, -0.14, 0.84))
    rows = [(-0.10, 0.10, 0.09, 0.09), (0.08, 0.15, 0.13, 0.10), (0.33, 0.19, 0.19, 0.11),
            (0.58, 0.21 * m, 0.17, 0.12), (0.80, 0.23 * m, 0.14, 0.14 * m), (1.00, 0.22 * m, 0.11, 0.16 * m),
            (1.10, 0.13, 0.08, 0.12 * m)]
    trunk, back = axis_loft(p0, p1, rows)
    b.add(trunk, HAIR)
    ax = (p1 - p0).normalized()
    # short thick neck, the head hanging forward and low between the shoulders
    hc = Vector((0, -0.31, 0.93))
    b.add(nh.tube([tuple(p1 + back * 0.04), tuple(hc + Vector((0, 0.06, -0.03)))], [0.11 * m, 0.08], sides=14), HAIR)
    eyes = head(b, hc, flanged)
    # arms: very long, nearly straight, coming down to fists on the ground
    lu, lf = 0.40, 0.39
    for sx in (-1, 1):
        J = p1 + X * sx * 0.20 * m - back * 0.02
        b.add(nh.ellipsoid(tuple(J + Z * 0.02), (0.085 * m, 0.10 * m, 0.09 * m)), HAIR)   # shoulder mass
        G = Vector((sx * 0.32, -0.27, 0.055))
        W = G + Vector((0, 0.01, 0.075))
        E = _ik(J, W, lu, lf, Vector((sx * 0.6, 0.8, 0)).normalized())
        b.add(nh.tube([tuple(J), tuple(J.lerp(E, 0.5)), tuple(E), tuple(E.lerp(W, 0.5)), tuple(W)],
                      [0.085 * m, 0.078 * m, 0.068 * m, 0.062 * m, 0.046], sides=14), HAIR)   # with its hair sleeve
        # fist: long fingers curled under, walked on the backs of the knuckles
        b.add(_frame_ellipsoid(G + Vector((0, -0.01, 0.02)), (0.050, 0.065, 0.052), X, Y, Z), SKIN)
        for i in range(4):
            kx = sx * (-0.030 + 0.020 * i)
            b.add(nh.ellipsoid(tuple(G + Vector((kx, -0.055, -0.012))), (0.014, 0.018, 0.016)), SKIN)
        b.add(nh.tube([tuple(G + Vector((-sx * 0.035, -0.02, 0.03))), tuple(G + Vector((-sx * 0.045, -0.05, 0.0)))],
                      [0.014, 0.010], sides=8), SKIN)                                              # short thumb
        # long hair hanging from the arm like a curtain
        for f in (0.08, 0.17, 0.26, 0.35, 0.44, 0.53, 0.62, 0.71, 0.80, 0.88):
            top = J.lerp(E, f / 0.5) if f < 0.5 else E.lerp(W, (f - 0.5) / 0.5)
            for side in (Vector((sx * 0.8, 0.6, 0)), Vector((sx * 0.1, 1.0, 0)), Vector((sx * 0.5, 0.85, -0.2))):   # outer, back
                out = side.normalized()
                lock(b, top + out * 0.03, Vector((0, 0.25, -1)).normalized(), 0.23 - 0.10 * f, 0.03, out)
    # legs: short and bowed, knees out, feet hooked on their curled edges
    lt, ls = 0.27, 0.25
    for sx in (-1, 1):
        H = p0 + X * sx * 0.12 - Z * 0.02
        F = Vector((sx * 0.25, 0.30, 0.06))
        K = _ik(H, F, lt, ls, Vector((sx, -0.6, 0.2)).normalized())
        b.add(nh.tube([tuple(H), tuple(K), tuple(F)], [0.075, 0.058, 0.042], sides=14), HAIR)
        fw = Vector((-sx * 0.25, -1, 0)).normalized()
        b.add(_frame_ellipsoid(F + fw * 0.05 + Vector((0, 0, -0.015)), (0.045, 0.095, 0.035),
                               fw.cross(Z).normalized(), fw, Z), SKIN)                             # long foot
        for i in range(4):   # toes curled down and back: a hooked foot
            base = F + fw * 0.13 + fw.cross(Z).normalized() * (0.025 - 0.016 * i) * -sx + Vector((0, 0, -0.01))
            b.add(nh.tube([tuple(base), tuple(base + fw * 0.025 - Z * 0.025), tuple(base - Z * 0.04 - fw * 0.005)],
                          [0.012, 0.011, 0.009], sides=8), SKIN)
        b.add(nh.tube([tuple(F + fw * 0.02 - fw.cross(Z).normalized() * sx * 0.04), tuple(F + fw * 0.06 + Vector((-sx * 0.07, 0, -0.03)))],
                      [0.014, 0.010], sides=8), SKIN)                                              # short big toe
        lock(b, H.lerp(K, 0.5) + Vector((sx * 0.05, 0.03, 0)), -Z, 0.13, 0.03, Vector((sx, 0, 0)))
    # shaggy fringe hanging from the flanks and belly
    for i in range(12):
        t = 0.10 + 0.07 * i
        c = p0.lerp(p1, t)
        for sx in (-1, 1):
            lock(b, c + X * sx * 0.17 - back * 0.06, Vector((sx * 0.25, 0, -1)).normalized(), 0.16, 0.04, X * sx)
        if 2 <= i <= 6:
            lock(b, c - back * 0.16, -Z, 0.10, 0.045)
    fused = b.fuse(voxel=0.0075, smooth=10, smooth_factor=0.5, max_tris=17000)
    shag(fused)
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p = l.vert.co
            hair = nh.lerp(COAT, COAT_DARK, 0.6 * max(0.0, noise.noise(p * 14)) + 0.25 * nh.smoothstep(0.5, 0.1, p.z))
            c = nh.lerp(FACE, hair, min(1.0, t[0]))
            if t[2] > 0.5:   # throat sac: under the rust beard (photos), darker toward the skin
                c = nh.lerp(COAT, COAT_DARK, 0.45)
            c = nh.lerp(c, nh.lerp(c, (0, 0, 0), 0.3), 0.3 * max(0.0, noise.noise(p * 40)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(fused)
    for e in eyes:   # small, close-set, forward-facing eyes sunk under the brow
        hit, nrm, _i, _d = tree.ray_cast(e + Vector((0, -0.2, 0)), Vector((0, 1, 0)))
        at = (hit + Vector((0, 0.006, 0))) if hit is not None else e
        nh.eye(mb, at, Vector((0, -1, 0)), 0.0135, FACE, iris=(0.16, 0.08, 0.03))
    for sx in (-1, 1):   # nostrils
        hit, _n, _i, _d = tree.ray_cast(hc + Vector((sx * 0.010, -0.3, -0.040)), Vector((0, 1, 0)))
        if hit is not None:
            mb.add(nh.ellipsoid(tuple(hit + Vector((0, 0.002, 0))), (0.006, 0.004, 0.004), subdivisions=2), (0.02, 0.015, 0.015))
    mb.add(fused)
    obj = mb.to_object(NAME)
    if FEMALE:
        obj.data.transform(Matrix.Scale(0.82, 4))
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: height {top:.3f}, hip ~ {0.48 * (0.82 if FEMALE else 1) / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
