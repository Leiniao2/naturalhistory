"""
Procedural Kelenken guillermoi (Middle Miocene of Patagonia) for map colonies:
the terror bird with the largest known bird skull, about 71 cm long.

A tall, long-legged flightless predator: a horizontal, deep-chested body with a
drooping tail plume, a thick S-curved neck rising from the breast and carrying
the head forward, and a huge, long, low skull - broad and triangular from above
at the back (31 cm wide), narrowing into a tall, laterally compressed beak with a
nearly straight culmen and a sharp hook only at the very tip. Tiny folded
wings; long legs with feathered thighs, long bare shanks and tarsi, three
forward toes with big curved claws (the inner one largest) and a small hallux.
Grey-brown with a paler, finely barred neck and breast (colour inferred from
the seriemas, the closest living relatives).

Own build() adapted from nh_neo_bigbird.py (whose round head and banana beak
can't draw the long, low phorusrhacid skull). Proportions from the Fukui mount,
the Wikimedia size-comparison silhouette, N. Tamura's life restoration and the
holotype skull photo and drawings (see tools/dossiers/animals/kelenken_guillermoi.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kelenken_guillermoi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KelenkenGuillermoi.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "KelenkenGuillermoi"
FEATHER = (0.40, 0.35, 0.28)
DARK = (0.20, 0.17, 0.13)
PALE = (0.74, 0.69, 0.58)
HEAD_COL = (0.50, 0.46, 0.40)
BEAK_COL = (0.66, 0.54, 0.34)
BEAK_TIP = (0.30, 0.25, 0.19)
LEG_COL = (0.46, 0.39, 0.29)
CLAW = (0.13, 0.11, 0.10)
EYE = (0.80, 0.62, 0.20)

HIP = 1.16            # hip joint height
VOXEL = 0.014
MAX_TRIS = 16000
STRIDE = 0.26         # feet apart front to back (left forward)

# skull: 0.72 long (occiput to hook), 0.31 wide at the back, beak 0.56 of the skull
SKULL_BACK = Vector((0, -0.62, 2.20))   # occiput
SKULL_LEN = 0.72
BEAK_W = 0.50         # beak half-width / half-depth


def beak_rows(base, length, depth):
    """Centre line and half-depth of the beak, base to tip: the culmen runs nearly straight,
    sloping a little down; the gape line is straight; at the tip the upper jaw curls down into a
    sharp hook below the lower jaw."""
    pts, rad = [], []
    n = 14
    for i in range(n + 1):
        t = i / n
        k = nh.smoothstep(0.62, 1.0, t)
        top = depth * (0.50 - 0.06 * t - 0.30 * k ** 1.4)         # culmen: straight, then arching down
        bot = -depth * (0.50 - 0.10 * t)                          # lower jaw edge: straight
        pts.append(base + Vector((0, -length * t, (top + bot) / 2)))
        rad.append(max((top - bot) / 2, VOXEL))
    # the hook: the upper jaw's tip curls down past the lower jaw to a sharp point
    last, r = pts[-1], rad[-1]
    hook = [(0.45, -0.45, 0.80), (0.70, -1.10, 0.58), (0.72, -1.75, 0.36), (0.60, -2.30, 0.14), (0.48, -2.55, 0.0)]
    for fy, fz, fr in hook:
        pts.append(last + Vector((0, -r * fy, r * fz)))
        rad.append(r * fr)
    return pts, rad


def build():
    b = nh.MeshBuilder()
    FEA, LEG, BEAK, HEAD = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)
    # body: a horizontal egg, deep in the chest, narrowing to the rump
    bw, bl, bh = 0.25, 0.70, 0.34
    C = Vector((0, 0.24, 1.26))
    tilt = math.radians(7)
    rot = Matrix.Rotation(-tilt, 3, "X")
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    b.add(nh.ellipsoid(tuple(C), (bw, bl, bh), subdivisions=4, rotation=rot,
                       deform=lambda n: 1.0 + 0.10 * max(0.0, -n.y) - 0.08 * max(0.0, n.y) ** 2), FEA)
    # breast: fuller in front and below
    b.add(nh.ellipsoid(tuple(C + Vector((0, -bl * 0.42, -bh * 0.12))), (bw * 0.95, bl * 0.45, bh * 0.88),
                       subdivisions=3, rotation=rot), FEA)
    # drooping tail plume, broad and flat
    root = C - ax * bl * 0.70 + Vector((0, 0, bh * 0.15))
    tail = [root, root + Vector((0, 0.28, -0.12)), root + Vector((0, 0.52, -0.28)), root + Vector((0, 0.66, -0.38))]
    b.add(nh.tube([tuple(p) for p in tail], [bh * 0.62, bh * 0.52, bh * 0.36, bh * 0.12], sides=14,
                  scale_xy=(1.45, 0.42)), FEA)
    # neck: from the front of the breast, rising nearly upright, then bending forward under the head
    neck = [C + Vector((0, -0.46, 0.06)), C + Vector((0, -0.68, 0.32)), C + Vector((0, -0.75, 0.56)),
            C + Vector((0, -0.73, 0.76)), C + Vector((0, -0.75, 0.88)), SKULL_BACK + Vector((0, -0.04, -0.05))]
    b.add(nh.tube([tuple(p) for p in neck], [0.25, 0.19, 0.16, 0.145, 0.135, 0.125], sides=16), FEA)
    # head: broad back of the skull (jaw muscles), triangular from above, tapering into the beak
    hc = SKULL_BACK + Vector((0, -0.14, 0.0))
    b.add(nh.ellipsoid(tuple(hc), (0.15, 0.17, 0.11), subdivisions=3), HEAD)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -0.12, -0.005))), (0.10, 0.15, 0.108), subdivisions=3), HEAD)
    depth = 0.235
    beak_len = SKULL_LEN * 0.56
    base = SKULL_BACK + Vector((0, -(SKULL_LEN - beak_len), -0.0))
    bpts, br = beak_rows(base, beak_len, depth)
    b.add(nh.tube([tuple(p) for p in bpts], br, sides=16, scale_xy=(BEAK_W, 1.0)), BEAK)
    # the beak's base widens back into the cheeks
    b.add(nh.ellipsoid(tuple(base + Vector((0, 0.06, -0.02))), (depth * 0.5 * BEAK_W * 1.35, 0.11, depth * 0.47),
                       subdivisions=3), BEAK)
    # tiny wings folded high on the flanks
    for sx in (-1, 1):
        w0 = C + Vector((sx * bw * 0.90, -bl * 0.40, bh * 0.30))
        b.add(nh.tube([tuple(w0), tuple(w0 + Vector((sx * 0.03, 0.17, -0.10))), tuple(w0 + Vector((sx * 0.02, 0.32, -0.16)))],
                      [0.075, 0.055, 0.012], sides=10, scale_xy=(0.40, 1.0)), FEA)
    # legs (left forward): feathered thighs into the body, long bare shanks and tarsi
    claws = []
    for sx, sw in ((-1, 1), (1, -1)):
        hipj = Vector((sx * 0.15, C.y + 0.10, HIP))
        foot = Vector((sx * 0.13, C.y - 0.02 - sw * STRIDE, 0.0))
        knee = Vector((sx * 0.17, hipj.y - 0.24 - sw * STRIDE * 0.35, 0.80))
        ankle = foot + Vector((0, 0.17 + 0.04 * sw, 0.42))
        b.add(nh.ellipsoid(tuple(hipj.lerp(knee, 0.45)), (0.12, 0.17, 0.25),
                           rotation=Matrix.Rotation(math.atan2(knee.y - hipj.y, hipj.z - knee.z), 3, "X")), FEA)
        # feathered "trousers" over the top of the shank
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.35))], [0.095, 0.065], sides=12), FEA)
        b.add(nh.tube([tuple(knee.lerp(ankle, 0.2)), tuple(knee.lerp(ankle, 0.6)), tuple(ankle)],
                      [0.060, 0.047, 0.042], sides=12), LEG)
        b.add(nh.tube([tuple(ankle), tuple(ankle.lerp(foot, 0.5)), tuple(foot + Vector((0, 0, 0.035)))],
                      [0.042, 0.034, 0.038], sides=12, scale_xy=(0.85, 1.0)), LEG)
        for a, ln, big in ((-0.38 * sx, 0.20, 1.35), (0.0, 0.23, 1.0), (0.38 * sx, 0.18, 1.0)):
            d = Vector((math.sin(a), -math.cos(a), 0))
            tip = foot + d * ln + Vector((0, 0, 0.022))
            mid = foot + d * ln * 0.5 + Vector((0, 0, 0.030))
            b.add(nh.tube([tuple(foot + Vector((0, 0, 0.035))), tuple(mid), tuple(tip)], [0.030, 0.024, 0.018],
                          sides=10), LEG)
            claws.append((tip, d, big))
        # hallux: short, raised, pointing back
        hb = foot + Vector((0, 0.03, 0.05))
        ht = hb + Vector((0, 0.07, -0.025))
        b.add(nh.tube([tuple(hb), tuple(ht)], [0.018, 0.012], sides=8), LEG)
        claws.append((ht, Vector((0, 1, 0)), 0.6))
    fused = b.fuse(voxel=VOXEL, smooth=4, smooth_factor=0.5, max_tris=MAX_TRIS)
    fused.normal_update()
    # the gape: from under the eye along the beak to where the hook starts
    gape_hinge = base + Vector((0, 0.05, -depth * 0.10))
    gape_tip = Vector(bpts[13]) + Vector((0, 0, -br[13] * 0.35))
    beak_w = depth * 0.5 * BEAK_W * 1.1
    nh.cut_mouth(fused, gape_hinge, gape_tip, beak_w, reach=1.0)
    # loose feather texture on the body (not the head, beak or legs)
    for v in fused.verts:
        if v.co.z > 0.85 and v.co.y > SKULL_BACK.y + 0.05:
            v.co += v.normal * 0.012 * max(0.0, noise.noise(Vector((v.co.x * 25, v.co.y * 25, v.co.z * 10))))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p, nrm = l.vert.co, l.vert.normal
            if t[2] > 0.5 and t[0] < 0.5:
                along = (base.y - p.y) / beak_len
                c = nh.lerp(BEAK_COL, BEAK_TIP, 0.75 * nh.smoothstep(0.75, 1.05, along))
                c = nh.lerp(c, (0.40, 0.33, 0.24), 0.35 * nh.smoothstep(-0.05, 0.12, -along))  # darker at the base
            elif t[1] > 0.5 and t[0] < 0.5:
                c = LEG_COL
                c = nh.lerp(c, (0.30, 0.25, 0.19), 0.4 * max(0.0, noise.noise(p * 60)))  # scutes
            else:
                c = FEATHER
                c = nh.lerp(c, DARK, 0.55 * nh.smoothstep(0.3, 0.9, nrm.z))
                c = nh.lerp(c, PALE, 0.65 * nh.smoothstep(-0.1, -0.8, nrm.z))
                # pale throat, fore-neck and breast (as in seriemas)
                neck_front = nh.smoothstep(1.15, 1.45, p.z) * nh.smoothstep(-0.1, -0.7, nrm.y) * nh.smoothstep(-0.2, -0.45, p.y)
                c = nh.lerp(c, PALE, 0.75 * neck_front)
                if t[1] > 0.5:
                    c = HEAD_COL
                    c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(0.5, 0.95, nrm.z))
                # fine barring on the neck and breast
                if p.z > 1.2 and p.y < 0.0:
                    bar = 0.5 + 0.5 * math.sin(p.z * 70 + noise.noise(p * 12) * 2.0)
                    c = nh.lerp(c, DARK, 0.18 * bar)
                c = nh.lerp(c, DARK, 0.22 * max(0.0, noise.noise(p * 18)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    nh.mouth_inside(mb, gape_hinge, gape_tip, beak_w, gape=depth * 0.12)
    for sx in (-1, 1):
        out = Vector((sx * 0.9, -0.30, 0.25)).normalized()
        e = SKULL_BACK + Vector((sx * 0.112, -0.24, 0.045))
        nh.eye(mb, e, out, 0.028, HEAD_COL, iris=EYE, lid=True)
    for tip, d, big in claws:  # big, curved, laterally compressed claws
        r = 0.020 * big
        c0 = tip - d * r * 0.4
        c1 = tip + d * r * 1.4 + Vector((0, 0, -r * 0.1))
        c2 = tip + d * r * 2.4 + Vector((0, 0, -r * 1.0))
        mb.add(nh.tube([tuple(c0), tuple(c1), tuple(c2)], [r * 0.9, r * 0.6, 0.0], sides=8, scale_xy=(0.6, 1.0)), CLAW)
    obj = mb.to_object(NAME)
    nh.mark_jaw(obj, gape_hinge, gape_tip, beak_w, depth=depth * 0.5, reach=1.0)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly = C.z - bh * 0.95
    print(f"{NAME}: hip at {HIP:.3f}, height {top:.3f}, mapHip ~ {belly / top:.2f} (legs leave the body; hip joint {HIP / top:.2f})")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
