"""
Procedural Borhyaena tuberata (Early-Middle Miocene of Patagonia) for map colonies:
a wolf-sized sparassodont, a marsupial-related meat-eater, about 1.3 m long.
A lean, long-bodied, short-legged predator with a deep, heavy skull and jaw (the
sparassodont's bone-cracking bite), small rounded ears, a long tail and a civet-like
low-slung gait on wide paws. Grey-brown coat, darker back, paler belly.

Rebuilt (model-iterate, 2026-12-28) on its own anatomy instead of nh_neo_quad (whose tube snout,
bead eyes and hippo-like face read as a tapir): skull after the Commons "Borhyaena tuberata" skull
photo and the La Plata / AMNH material (deep, broad skull, wide zygomatic arches and a tall sagittal
crest for huge jaw muscles, a fairly short, deep muzzle, big canines), body after C. R. Knight's
restoration and the sparassodont skeletons (Lycopsis AMNH slab): long low trunk, short, stout,
semi-digitigrade legs on broad paws, a long thick tail. Soft parts after its living marsupial
relatives (Tasmanian devil, thylacine): small eyes set forward under a low brow, short rounded ears,
broad dark nose pad. Coat grey-brown, darker back, paler belly (inferred).

`build_sparassodont(spec)` is shared with proborhyaena_gigantea.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/borhyaena_tuberata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BorhyaenaTuberata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from megantereon_cultridens import loft, _fuse_fine  # noqa: E402  (loft + fine-head remesh helpers)
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SPEC = dict(
    name="BorhyaenaTuberata",
    # trunk stations: (y, centre z, half width, half height above, half height below)
    body=[
        (-0.47, 0.37, 0.07, 0.07, 0.07),
        (-0.41, 0.36, 0.12, 0.12, 0.14),
        (-0.31, 0.355, 0.145, 0.135, 0.165),    # withers ~0.49, brisket ~0.19
        (-0.14, 0.355, 0.15, 0.13, 0.16),
        (0.04, 0.36, 0.135, 0.12, 0.13),        # loins
        (0.20, 0.365, 0.135, 0.115, 0.12),
        (0.31, 0.36, 0.12, 0.10, 0.11),         # croup
        (0.38, 0.35, 0.07, 0.06, 0.07),
        (0.405, 0.35, 0.025, 0.025, 0.025),
    ],
    shoulder=(0.105, -0.36, 0.36), elbow=(0.11, -0.29, 0.22), wrist_z=0.07,
    hip=(0.10, 0.25, 0.37), knee=(0.115, 0.18, 0.22), hock=(0.105, 0.33, 0.10),
    fore_r=(0.075, 0.062, 0.05, 0.034), hind_r=(0.095, 0.07, 0.045, 0.03), paw=0.05, stride=0.08,
    neck=[(-0.40, 0.40), (-0.47, 0.42), (-0.53, 0.425)], neck_r=[0.12, 0.095, 0.07],
    head_o=(-0.58, 0.445), head=0.46,                     # cranium centre and head scale
    muzzle=0.06,                                          # extra muzzle length (head units)
    ear=1.25, crest=1.0,
    # relaxed: leaves the rump near the line of the back and bends down progressively under its own
    # weight, swinging a little aside (same length and taper as before)
    tail=[(0, 0.400, 0.400), (0, 0.466, 0.368), (0.002, 0.529, 0.329), (0.005, 0.588, 0.285), (0.010, 0.641, 0.234),
          (0.016, 0.688, 0.177), (0.025, 0.727, 0.116), (0.034, 0.758, 0.049)],
    tail_r=[0.045, 0.041, 0.037, 0.033, 0.028, 0.024, 0.019, 0.015],
    coat=(0.42, 0.35, 0.26), dark=(0.26, 0.21, 0.15), pale=(0.66, 0.59, 0.48),
    nose=(0.12, 0.10, 0.09), eye_col=(0.14, 0.09, 0.05),
    max_tris=9000, face_voxel=0.0055, body_voxel=0.032,
)

CLAW = (0.30, 0.27, 0.22)
TOOTH = (0.92, 0.88, 0.78)
WHISKER = (0.20, 0.18, 0.16)


class _H:
    def __init__(self, s):
        self.o = Vector((0, s["head_o"][0], s["head_o"][1]))
        self.k = s["head"]

    def __call__(self, x, y, z):
        return tuple(self.o + Vector((x, y, z)) * self.k)


def _head(b, s, h, c):
    """Head-local units: cranium centre at 0, nose at y ~ -0.42 - muzzle."""
    m, cr = s["muzzle"], s["crest"]
    b.add(nh.ellipsoid(h(0, 0.04, 0.0), (0.135, 0.20, 0.105), subdivisions=4), c)        # broad, low cranium
    b.add(nh.ellipsoid(h(0, 0.06, 0.09), (0.07, 0.17, 0.07 * cr)), c)                    # sagittal crest / temporalis
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.11, 0.0, -0.06), (0.072, 0.11, 0.075)), c)        # huge cheek / masseter
        b.add(nh.ellipsoid(h(sx * 0.07, -0.12, 0.07), (0.05, 0.04, 0.026),
                           rotation=Matrix.Rotation(sx * 0.3, 3, "Y")), c)               # low brow
        b.add(nh.ellipsoid(h(sx * 0.06, -0.33 - m * 0.7, -0.07), (0.05, 0.08, 0.06)), c)  # upper lip over the canine
    # fairly short, deep muzzle with a straight top, ending in a broad nose pad
    b.add(nh.tube([h(0, -0.10, 0.06), h(0, -0.26 - m * 0.5, 0.02), h(0, -0.40 - m, -0.01)], [0.105, 0.088, 0.07],
                  sides=18, scale_xy=(1.15, 1.0)), c)
    b.add(nh.ellipsoid(h(0, -0.24 - m * 0.5, -0.05), (0.098, 0.15, 0.08)), c)           # deep muzzle body
    b.add(nh.tube([h(0, 0.0, -0.13), h(0, -0.20 - m * 0.5, -0.15), h(0, -0.37 - m, -0.12)], [0.09, 0.07, 0.05],
                  sides=16, scale_xy=(1.0, 0.85)), c)                                     # heavy lower jaw
    for sx in (-1, 1):                                                                    # short rounded ears
        e = s["ear"]
        rot = Matrix.Rotation(sx * -0.55, 3, "Z") @ Matrix.Rotation(sx * -0.3, 3, "Y")
        b.add(nh.ellipsoid(h(sx * 0.105, 0.02, 0.16), (0.07 * e, 0.025, 0.075 * e), rotation=rot,
                           deform=lambda v: 1.0 - 0.15 * max(0.0, v.z)), c)


def _leg(b, pts, radii, c, sides=16, flat=0.85):
    b.add(nh.tube([tuple(p) for p in pts], radii, sides=sides, scale_xy=(flat, 1.0)), c)


def _paw(b, at, r, c, claws, toes=5):
    b.add(nh.ellipsoid((at.x, at.y, r * 0.55), (r, r * 1.25, r * 0.55)), c)
    spread = (-0.9, -0.45, 0.0, 0.45, 0.9) if toes == 5 else (-0.75, -0.25, 0.25, 0.75)
    for a in spread:
        tx = at.x + math.sin(a) * r * 0.9
        ty = at.y - math.cos(a) * r * 1.05 - r * 0.15
        b.add(nh.ellipsoid((tx, ty, r * 0.3), (r * 0.27, r * 0.34, r * 0.3)), c)
        d = Vector((math.sin(a) * 0.3, -1.0, 0.0)).normalized()
        claws.append((Vector((tx, ty, r * 0.22)) + d * r * 0.3, d))


def build_sparassodont(s):
    c = s["coat"]
    b = nh.MeshBuilder()
    b.add(loft(s["body"], sides=30, steps=4), c)
    b.add(nh.tube([(0, y, z) for y, z in s["neck"]], s["neck_r"], sides=18, scale_xy=(0.92, 1.0)), c)
    n0, n1 = Vector((0, *s["neck"][0])), Vector((0, *s["neck"][-1]))
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.5) + Vector((0, 0, -0.06))), (s["neck_r"][1] * 0.8, 0.09, s["neck_r"][1] * 0.7)), c)
    claws = []
    sx_, sy_, sz_ = s["shoulder"]
    ex_, ey_, ez_ = s["elbow"]
    hx_, hy_, hz_ = s["hip"]
    kx_, ky_, kz_ = s["knee"]
    ox_, oy_, oz_ = s["hock"]
    fr, hr, pr, stv = s["fore_r"], s["hind_r"], s["paw"], s["stride"]
    for side, fwd in ((-1, 1), (1, -1)):          # left fore and right hind forward
        sh = Vector((side * sx_, sy_, sz_))
        el = Vector((side * ex_, ey_, ez_))
        wr = Vector((side * ex_ * 0.95, ey_ - 0.05 - fwd * stv, s["wrist_z"]))
        b.add(nh.ellipsoid(tuple(sh + Vector((side * -0.02, 0.04, 0.035))), (fr[0] * 0.75, 0.11, 0.095),
                           rotation=Matrix.Rotation(-0.4, 3, "X")), c)                       # shoulder blade
        _leg(b, [sh + Vector((0, 0, 0.03)), sh, sh.lerp(el, 0.55), el], [fr[0] * 0.6, fr[0], fr[0] * 0.92, fr[1]], c)
        _leg(b, [el, el.lerp(wr, 0.35), wr], [fr[1], fr[2], fr[3]], c)
        b.add(nh.tube([tuple(wr), tuple(wr + Vector((0, -0.035, -wr.z + pr * 0.5)))], [fr[3], pr * 0.7], sides=12), c)
        _paw(b, Vector((wr.x, wr.y - 0.06, 0)), pr, c, claws, 5)
        hp = Vector((side * hx_, hy_, hz_))
        kn = Vector((side * kx_, ky_, kz_))
        hk = Vector((side * ox_, oy_ + fwd * stv * 0.5, oz_))
        an = Vector((side * ox_ * 0.95, oy_ - 0.04 + fwd * stv, pr * 0.6))
        _leg(b, [hp + Vector((0, 0.03, 0.06)), hp, hp.lerp(kn, 0.6), kn], [hr[0] * 0.6, hr[0], hr[0] * 0.85, hr[1] * 0.85],
             c, flat=0.62)
        _leg(b, [kn, kn.lerp(hk, 0.45) + Vector((0, 0.01, 0)), hk], [hr[1] * 0.85, hr[1] * 0.78, hr[2]], c, flat=0.75)
        _leg(b, [hk, an], [hr[2], hr[3] * 1.2], c, sides=12)
        _paw(b, Vector((an.x, an.y - 0.06, 0)), pr * 0.95, c, claws, 5)
    h = _H(s)
    _head(b, s, h, c)
    b.add(nh.tube([tuple(p) for p in s["tail"]], s["tail_r"], sides=14), c)
    b.add(nh.ellipsoid(tuple(s["tail"][-1]), (s["tail_r"][-1],) * 3), c)

    k = s["head"]
    fc = h.o + Vector((0, -0.14, -0.03)) * k
    r0, r1 = 0.30 * k, 0.42 * k
    fused = _fuse_fine(b, lambda co: 1.0 - nh.smoothstep(r0, r1, (co - fc).length), s["face_voxel"], s["body_voxel"],
                       4, 0.5, s["max_tris"])
    fused.normal_update()
    for v in fused.verts:      # faint fur ripple
        if v.co.z > 0.03:
            v.co += v.normal * (0.0015 * noise.noise(v.co * 40.0))
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    m = s["muzzle"]
    ho = h.o

    eyes = []
    for sx in (-1, 1):
        hit = tree.ray_cast(Vector(h(sx * 0.062, -0.02, 0.045)), Vector((sx * 0.1, -1, 0.08)).normalized(), 2.0)
        if hit[0] is not None:
            eyes.append((hit[0].copy(), hit[1].copy(), sx))

    def colour(p, n):
        y = max(s["body"][0][0], min(s["body"][-1][0], p.y))
        zc = next((st[1] for st in s["body"] if st[0] >= y), s["body"][-1][1])
        col = nh.lerp(s["pale"], c, nh.smoothstep(-0.65, -0.05, n.z))
        col = nh.lerp(col, s["dark"], 0.7 * nh.smoothstep(0.35, 0.9, n.z) * nh.smoothstep(zc - 0.02, zc + 0.08, p.z))
        col = nh.lerp(col, s["dark"], 0.18 * max(0.0, noise.noise(p * 8.0)))
        q = (p - ho) / k
        if q.y < 0.25 and abs(q.x) < 0.3 and q.z > -0.3:
            col = nh.lerp(col, s["dark"], 0.5 * nh.smoothstep(-0.30 - m, -0.40 - m, q.y))   # dark muzzle tip
            col = nh.lerp(col, s["pale"], 0.5 * nh.smoothstep(-0.10, -0.17, q.z) * nh.smoothstep(-0.05, -0.2, q.y))
            gape = -0.115 + 0.04 * max(0.0, q.y + 0.1)       # dark lip line from the nose back to the cheek
            if -0.40 - m < q.y < -0.12 and abs(q.z - gape) < 0.01 and abs(q.x) > 0.03 and n.z < 0.3:
                col = nh.lerp(col, (0.08, 0.06, 0.05), 0.85)
            if q.z > 0.12 and abs(q.x) > 0.07 and q.y > 0.0:
                col = nh.lerp(col, s["dark"], 0.5)                                            # ear backs
            for e, _n, _sx in eyes:
                d = (p - e).length / k
                if d < 0.06:
                    col = nh.lerp(col, s["dark"], 0.6 * (1.0 - nh.smoothstep(0.035, 0.06, d)))
        if p.z < 0.06 and abs(p.y) < 0.9:
            col = nh.lerp(col, s["dark"], 0.4)                                                # dark feet
        return col

    mb = nh.MeshBuilder()
    mb.add(fused, color=colour)
    for e, n, sx in eyes:               # small, forward-set eyes, flush lens under the brow
        look = (n * 0.6 + Vector((sx * 0.25, -1, 0.05)) * 0.4).normalized()
        rot = look.to_track_quat("-Y", "Z").to_matrix()
        ec = e - look * 0.011 * k
        mb.add(nh.ellipsoid(tuple(ec), (0.038 * k, 0.013 * k, 0.03 * k), subdivisions=3, rotation=rot), s["eye_col"])
        mb.add(nh.ellipsoid(tuple(ec + look * 0.011 * k), (0.012 * k, 0.003 * k, 0.013 * k), subdivisions=2, rotation=rot),
               (0.02, 0.02, 0.02))
    # broad nose pad
    o = Vector(h(0, -0.9 - m, 0.05))
    hit = tree.ray_cast(o, (Vector(h(0, -0.40 - m, -0.01)) - o).normalized(), 2.0)
    if hit[0] is not None:
        mb.add(nh.ellipsoid(tuple(hit[0] - hit[1] * 0.012 * k), (0.05 * k, 0.026 * k, 0.034 * k), subdivisions=3,
                            deform=lambda v: 1.0 - 0.3 * max(0.0, -v.z)), s["nose"])
    # canine tips just showing below the lip; whiskers
    for sx in (-1, 1):
        o = Vector(h(sx * 0.055, -0.33 - m * 0.8, -0.12))
        mb.add(nh.tube([tuple(o + Vector((0, 0, 0.03 * k))), tuple(o + Vector((0, 0.004, -0.05 * k)))],
                       [0.014 * k, 0.0], sides=8), TOOTH, alpha=nh.IVORY_ALPHA)
        for j in range(3):
            st_, n = tree.find_nearest(Vector(h(sx * 0.08, -0.30 - m, -0.05 + j * 0.02)))[:2]
            a = math.radians(-12 + j * 12)
            end = st_ + Vector((sx * math.cos(a) * 0.16, 0.05, math.sin(a) * 0.04)) * k
            mb.add(nh.tube([tuple(st_ - n * 0.002), tuple(end)], [0.0018, 0.0], sides=3), WHISKER)
    for tip, d in claws:
        mb.add(nh.tube([tuple(tip - d * 0.01), tuple(tip + d * 0.012 + Vector((0, 0, -0.012)))], [0.006, 0.0], sides=6),
               CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s["name"])
    nh.ground_to_zero(obj)
    belly = tree.ray_cast(Vector((0, -0.1, 0.0)), Vector((0, 0, 1)), 2.0)[0]
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s['name']}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build_sparassodont(SPEC), SPEC["name"], ground=(0.55, 0.52, 0.40))
