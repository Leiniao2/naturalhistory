"""
Procedural Prorastomus sirenoides (middle Eocene, Jamaica): a 1.5 m pig-like, mostly land-living early sirenian with long legs, a long snout and a long tail.

Rebuilt (model-iterate, 2026-12-28) on its own body instead of nh_pal_quad (whose stick legs, box
snout and thin trunk read as a toy): a smooth lofted, heavy-ribbed barrel that runs on into a long,
thick, tapering tail without a fluke; four short, stout, slightly bowed legs on broad feet with
small nails (Pezosiren mount, Domning 2001; N. Tamura's Prorastomus and Sobrarbesiren restorations;
the Eocene sirenian size chart); a sirenian head: rounded cranium, small eyes low on the side, a long
rostrum bending down to a fleshy bristly lip pad of two lobes, nostrils high on the snout, no
external ears. Colour: grey-brown with a paler belly (inferred from manatees).

`build_walker(spec)` is shared with sobrarbesiren_cardieli.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/prorastomus_sirenoides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProrastomusSirenoides.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from megantereon_cultridens import loft  # noqa: E402  (egg-section loft helper)
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SPEC = dict(
    name="ProrastomusSirenoides",
    # trunk + tail stations: (y, centre z, half width, half height above, half height below)
    body=[
        (-0.64, 0.37, 0.085, 0.085, 0.085),
        (-0.54, 0.36, 0.125, 0.12, 0.13),     # neck into the shoulders
        (-0.40, 0.35, 0.165, 0.145, 0.175),   # shoulder; chest floor 0.175
        (-0.18, 0.345, 0.185, 0.15, 0.185),   # deep, heavy-ribbed barrel
        (0.06, 0.345, 0.18, 0.14, 0.175),
        (0.26, 0.35, 0.15, 0.125, 0.14),      # hip
        (0.42, 0.34, 0.105, 0.09, 0.09),      # tail root, thick
        (0.62, 0.295, 0.075, 0.06, 0.06),     # heavy tail sags toward the ground
        (0.80, 0.20, 0.05, 0.04, 0.04),
        (0.94, 0.10, 0.025, 0.02, 0.02),
        (0.985, 0.08, 0.008, 0.008, 0.008),
    ],
    shoulder=(0.135, -0.40, 0.30), hip=(0.13, 0.25, 0.31),
    fore=(0.058, 0.046, 0.04), hind=(0.068, 0.05, 0.04),   # upper, lower, wrist/ankle radii
    foot_r=0.055, stride=0.07, splay=0.03,
    # head (metres): cranium centre, its radii, snout bend
    cranium=(-0.71, 0.385), cranium_r=(0.085, 0.10, 0.085),
    snout=[(-0.72, 0.40), (-0.80, 0.398), (-0.87, 0.38), (-0.935, 0.345), (-0.965, 0.30)], snout_r=[0.08, 0.075, 0.066, 0.058, 0.05],
    lip=(0.042, 0.045, 0.04), lip_dx=0.032,
    eye=(-0.755, 0.40), eye_r=0.011,
    coat=(0.42, 0.40, 0.37), back=(0.31, 0.30, 0.28), pale=(0.60, 0.57, 0.52), lip_col=(0.52, 0.49, 0.45),
    max_tris=7800, voxel=0.0075,
)

NAIL = (0.30, 0.27, 0.23)
BRISTLE = (0.86, 0.83, 0.76)


def _leg(b, top, knee, ankle, radii, col, back_knee):
    """Stout leg: upper segment, lower segment, ankle; knee bowed out a little."""
    r0, r1, r2 = radii
    b.add(nh.tube([tuple(top + Vector((0, 0, 0.05))), tuple(top), tuple(knee)], [r0 * 0.8, r0 * 1.15, r1 * 1.05],
                  sides=14), col)
    b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.5)), tuple(ankle)], [r1, r1 * 0.92, r2], sides=14), col)


def _foot(b, s, at, col, nails):
    """Broad short foot with four toe lobes and small nails."""
    r = s["foot_r"]
    b.add(nh.ellipsoid((at.x, at.y, r * 0.42), (r * 0.95, r * 1.15, r * 0.48)), col)
    for a in (-0.75, -0.25, 0.25, 0.75):
        tx = at.x + math.sin(a) * r * 0.85
        ty = at.y - math.cos(a) * r * 0.95
        b.add(nh.ellipsoid((tx, ty, r * 0.26), (r * 0.3, r * 0.34, r * 0.26)), col)
        nails.append(Vector((tx, ty - r * 0.3, r * 0.14)))


def build_walker(s):
    b = nh.MeshBuilder()
    c = s["coat"]
    b.add(loft(s["body"], sides=30, steps=4), c)
    nails = []
    sx_, sy_, sz_ = s["shoulder"]
    hx_, hy_, hz_ = s["hip"]
    st, sp = s["stride"], s["splay"]
    for side, fwd in ((-1, 1), (1, -1)):            # left fore forward, right hind forward
        top = Vector((side * sx_, sy_, sz_))
        knee = Vector((side * (sx_ + sp), sy_ + 0.03, sz_ * 0.5))           # elbow back, bowed out
        ank = Vector((side * (sx_ + sp * 0.6), sy_ - fwd * st - 0.02, s["foot_r"] * 0.7))
        _leg(b, top, knee, ank, s["fore"], c, True)
        _foot(b, s, Vector((ank.x, ank.y - s["foot_r"] * 0.4, 0)), c, nails)
        top = Vector((side * hx_, hy_, hz_))
        knee = Vector((side * (hx_ + sp), hy_ - 0.05, hz_ * 0.5))           # knee forward
        ank = Vector((side * (hx_ + sp * 0.6), hy_ + fwd * st + 0.03, s["foot_r"] * 0.7))
        _leg(b, top, knee, ank, s["hind"], c, False)
        b.add(nh.ellipsoid(tuple(top + Vector((side * -0.01, 0.0, 0.0))), (s["hind"][0] * 1.4, 0.09, 0.10)), c)  # haunch
        _foot(b, s, Vector((ank.x, ank.y - s["foot_r"] * 0.4, 0)), c, nails)
    # head
    cy, cz = s["cranium"]
    b.add(nh.ellipsoid((0, cy, cz), s["cranium_r"], subdivisions=4), c)
    pts = [(0, y, z) for y, z in s["snout"]]
    b.add(nh.tube(pts, s["snout_r"], sides=18, scale_xy=(1.15, 1.0)), c)
    ty, tz = s["snout"][-1]
    py, pz = s["snout"][-2]
    lx, ly, lz = s["lip"]
    for sx in (-1, 1):                                # fleshy two-lobed lip pad, bristly
        b.add(nh.ellipsoid((sx * s["lip_dx"], ty + 0.005, tz - 0.025), (lx, ly, lz)), c)
    b.add(nh.tube([(0, cy + 0.02, cz - 0.055), (0, (cy + ty) / 2, (cz + tz) / 2 - 0.06), (0, ty + 0.035, tz - 0.045)],
                  [0.068, 0.058, 0.04], sides=14), c)  # lower jaw / chin under the lip pad
    b.add(nh.ellipsoid((0, (cy + ty) / 2 + 0.01, (cz + tz) / 2 - 0.035), (0.062, 0.10, 0.05)), c)   # closed lips: no gap
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.055, cy - 0.06, cz - 0.035), (0.058, 0.085, 0.055)), c)   # cheeks
    fused = b.fuse(voxel=s["voxel"], smooth=6, smooth_factor=0.5, max_tris=s["max_tris"])
    fused.normal_update()
    for v in fused.verts:            # faint skin wrinkles
        v.co += v.normal * 0.0012 * noise.noise(Vector((v.co.x * 50, v.co.y * 18, v.co.z * 50)))
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)
    body = s["body"]

    def colour(p, n):
        y = max(body[0][0], min(body[-1][0], p.y))
        zc = next((st_[1] for st_ in body if st_[0] >= y), body[-1][1])
        col = nh.lerp(s["pale"], c, nh.smoothstep(-0.7, -0.1, n.z if p.z < zc else 0.5))
        col = nh.lerp(col, s["back"], nh.smoothstep(0.3, 0.9, n.z) * nh.smoothstep(zc, zc + 0.08, p.z))
        col = nh.lerp(col, s["back"], 0.2 * nh.smoothstep(0.1, 0.5, noise.noise(p * 9.0)))
        if p.y < ty + 0.06 and p.z < tz + 0.03:
            col = nh.lerp(col, s["lip_col"], 0.7)
        return col
    mb = nh.MeshBuilder()
    mb.add(fused, color=colour)
    # small eyes low on the side of the head
    ey, ez = s["eye"]
    for sx in (-1, 1):
        hit = tree.ray_cast(Vector((sx * 0.4, ey, ez)), Vector((-sx, 0, 0)), 1.0)
        if hit[0] is not None:
            nh.eye(mb, hit[0] - hit[1] * 0.002, hit[1], s["eye_r"], c, iris=(0.08, 0.06, 0.05), forward=(0, -1, 0))
    # nostrils high on the snout, near its tip
    for sx in (-1, 1):
        o = Vector((sx * 0.02, py - 0.01, pz + 0.3))
        hit = tree.ray_cast(o, Vector((0, -0.25, -1)).normalized(), 1.0)
        if hit[0] is not None:
            rot = hit[1].to_track_quat("Z", "Y").to_matrix()
            mb.add(nh.ellipsoid(tuple(hit[0] - hit[1] * 0.002), (0.009, 0.013, 0.003), subdivisions=2, rotation=rot),
                   (0.06, 0.05, 0.05))
    # bristles over the lip pad
    for sx in (-1, 1):
        for i in range(6):
            for j in range(2):
                o = Vector((sx * (0.012 + i * 0.009), ty + 0.2, tz - 0.01 - j * 0.02))
                hit = tree.ray_cast(o, Vector((0, -1, 0)), 1.0)
                if hit[0] is None or hit[0].y > ty + 0.035:   # only on the lip pad
                    continue
                d = (hit[1] + Vector((0, -0.3, -0.4))).normalized()
                mb.add(nh.tube([tuple(hit[0] - d * 0.002), tuple(hit[0] + d * 0.018)], [0.0016, 0.0], sides=3), BRISTLE)
    for at in nails:
        mb.add(nh.ellipsoid(tuple(at), (0.012, 0.014, 0.009), subdivisions=2), NAIL, alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s["name"])
    nh.ground_to_zero(obj)
    belly = tree.ray_cast(Vector((0, -0.1, 0.0)), Vector((0, 0, 1)), 2.0)[0]
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{s['name']}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build_walker(SPEC), SPEC["name"], ground=(0.55, 0.52, 0.40))
