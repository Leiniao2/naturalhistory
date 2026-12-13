"""
Procedural Phorusrhacos longissimus (Early-Middle Miocene of Patagonia, ~17.5-13.8 Ma) for
map colonies: the terror bird that gave its family, the Phorusrhacidae, its name.

A flightless predator about 1.4-1.9 m tall (Degrange et al.; up to 2.4 m in older estimates):
a horizontal, deep-chested egg of a body with a short drooping tail plume, a thick S-curved
neck rising from the breast and carrying the head forward at about the height of the back,
and a huge skull (52-65 cm) - a tall, very narrow beak (rostrum ~6 cm wide) whose culmen
runs nearly straight and then curves steeply down into a big hook over the straight lower
jaw; the back of the skull broader for the jaw muscles. Tiny folded wings; long, slender
legs (tarsometatarsus ~70% of the tibiotarsus) with feathered thighs, bare scaly shanks,
three forward toes with big curved claws and a small hallux. Grey-brown with a paler, finely
barred throat and breast (colour inferred from the seriemas).

Own build() adapted from kelenken_guillermoi.py (nh_neo_bigbird's round head and banana
beak can't draw a phorusrhacid skull). Proportions from the MPEF-PV skeletal, the Wikimedia
phorusrhacid size comparisons, D. Bogdanov's life restoration and the composite skull
diagram (see tools/dossiers/animals/phorusrhacos_longissimus.md). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phorusrhacos_longissimus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhorusrhacosLongissimus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

NAME = "PhorusrhacosLongissimus"
FEATHER = (0.42, 0.35, 0.26)
DARK = (0.21, 0.17, 0.12)
PALE = (0.74, 0.68, 0.56)
HEAD_COL = (0.48, 0.43, 0.36)
BEAK_COL = (0.70, 0.58, 0.36)
BEAK_TIP = (0.30, 0.25, 0.18)
LEG_COL = (0.50, 0.42, 0.29)
CLAW = (0.13, 0.11, 0.10)
EYE = (0.82, 0.62, 0.18)

HIP = 0.95            # hip joint height (head top ~1.70)
VOXEL = 0.011
MAX_TRIS = 15000
STRIDE = 0.20         # feet apart front to back (left forward)

# skull: 0.56 long (occiput to hook), deep and narrow; beak 0.60 of the skull
SKULL_BACK = Vector((0, -0.40, 1.64))   # occiput
SKULL_LEN = 0.60
BEAK_W = 0.42         # beak half-width / half-depth


def beak_rows(base, length, depth):
    """Centre line and half-depth of the beak, base to tip: the culmen runs nearly straight with
    a slight rise, then arches steeply down over the front third; the lower jaw edge is straight,
    rising a little to its tip; the upper jaw ends in a big hook curling below the lower jaw."""
    pts, rad = [], []
    n = 16
    for i in range(n + 1):
        t = i / n
        k = nh.smoothstep(0.50, 1.0, t)
        top = depth * (0.50 + 0.05 * math.sin(math.pi * min(t / 0.6, 1.0)) - 0.42 * k ** 1.5)
        bot = -depth * (0.50 - 0.16 * t)
        pts.append(base + Vector((0, -length * t, (top + bot) / 2)))
        rad.append(max((top - bot) / 2, VOXEL))
    last, r = pts[-1], rad[-1]
    hook = [(0.40, -0.55, 0.85), (0.55, -1.25, 0.66), (0.50, -1.95, 0.46), (0.30, -2.55, 0.26), (0.10, -2.95, 0.0)]
    for fy, fz, fr in hook:
        pts.append(last + Vector((0, -r * fy, r * fz)))
        rad.append(r * fr)
    return pts, rad


def build():
    b = nh.MeshBuilder()
    FEA, LEG, BEAK, HEAD = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)
    # body: a horizontal egg, deep in the chest, narrowing to the rump
    bw, bl, bh = 0.21, 0.50, 0.29
    C = Vector((0, 0.22, 0.98))
    tilt = math.radians(6)
    rot = Matrix.Rotation(-tilt, 3, "X")
    ax = Vector((0, -math.cos(tilt), math.sin(tilt)))
    b.add(nh.ellipsoid(tuple(C), (bw, bl, bh), subdivisions=4, rotation=rot,
                       deform=lambda n: 1.0 + 0.10 * max(0.0, -n.y) - 0.08 * max(0.0, n.y) ** 2), FEA)
    # breast: fuller in front and below
    b.add(nh.ellipsoid(tuple(C + Vector((0, -bl * 0.42, -bh * 0.10))), (bw * 0.96, bl * 0.48, bh * 0.90),
                       subdivisions=3, rotation=rot), FEA)
    # drooping tail plume, broad and flat
    root = C - ax * bl * 0.72 + Vector((0, 0, bh * 0.20))
    tail = [root, root + Vector((0, 0.22, -0.08)), root + Vector((0, 0.40, -0.20)), root + Vector((0, 0.52, -0.30))]
    b.add(nh.tube([tuple(p) for p in tail], [bh * 0.62, bh * 0.52, bh * 0.36, bh * 0.10], sides=14,
                  scale_xy=(1.40, 0.42)), FEA)
    # neck: thick, from the front of the breast, rising and bowing forward, then back under the head
    neck = [C + Vector((0, -0.40, 0.02)), C + Vector((0, -0.58, 0.18)), C + Vector((0, -0.66, 0.36)),
            C + Vector((0, -0.69, 0.50)), C + Vector((0, -0.70, 0.59)), SKULL_BACK + Vector((0, -0.08, -0.03))]
    b.add(nh.tube([tuple(p) for p in neck], [0.21, 0.16, 0.125, 0.11, 0.11, 0.112], sides=16), FEA)
    # neck base: a feathered swell blending the neck into the breast
    b.add(nh.ellipsoid(tuple(C + Vector((0, -0.50, 0.08))), (0.17, 0.16, 0.20), subdivisions=3,
                       rotation=Matrix.Rotation(math.radians(-30), 3, "X")), FEA)
    # head: broad back of the skull (jaw muscles), tapering into the narrow beak
    hc = SKULL_BACK + Vector((0, -0.11, 0.0))
    b.add(nh.ellipsoid(tuple(hc), (0.115, 0.14, 0.115), subdivisions=3), HEAD)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -0.08, -0.01))), (0.085, 0.13, 0.12), subdivisions=3), HEAD)
    depth = 0.30
    beak_len = SKULL_LEN * 0.62
    base = SKULL_BACK + Vector((0, -(SKULL_LEN - beak_len), -0.035))
    bpts, br = beak_rows(base, beak_len, depth)
    b.add(nh.tube([tuple(p) for p in bpts], br, sides=16, scale_xy=(BEAK_W, 1.0)), BEAK)
    # the beak's base widens back into the cheeks
    b.add(nh.ellipsoid(tuple(base + Vector((0, 0.05, -0.02))), (depth * 0.5 * BEAK_W * 1.35, 0.09, depth * 0.47),
                       subdivisions=3), BEAK)
    # tiny wings folded high on the flanks
    for sx in (-1, 1):
        w0 = C + Vector((sx * bw * 0.90, -bl * 0.40, bh * 0.30))
        b.add(nh.tube([tuple(w0), tuple(w0 + Vector((sx * 0.03, 0.14, -0.09))), tuple(w0 + Vector((sx * 0.02, 0.27, -0.14)))],
                      [0.065, 0.048, 0.010], sides=10, scale_xy=(0.40, 1.0)), FEA)
    # legs (left forward): feathered thighs into the body, long bare shanks and tarsi
    claws = []
    for sx, sw in ((-1, 1), (1, -1)):
        hipj = Vector((sx * 0.13, C.y + 0.10, HIP))
        foot = Vector((sx * 0.11, C.y - 0.02 - sw * STRIDE, 0.0))
        knee = Vector((sx * 0.145, hipj.y - 0.20 - sw * STRIDE * 0.35, 0.64))
        ankle = foot + Vector((0, 0.14 + 0.03 * sw, 0.33))
        b.add(nh.ellipsoid(tuple(hipj.lerp(knee, 0.45)), (0.09, 0.13, 0.20),
                           rotation=Matrix.Rotation(math.atan2(knee.y - hipj.y, hipj.z - knee.z), 3, "X")), FEA)
        # feathered "trousers" over the top of the shank
        b.add(nh.tube([tuple(knee), tuple(knee.lerp(ankle, 0.35))], [0.070, 0.050], sides=12), FEA)
        b.add(nh.tube([tuple(knee.lerp(ankle, 0.2)), tuple(knee.lerp(ankle, 0.6)), tuple(ankle)],
                      [0.050, 0.039, 0.035], sides=12), LEG)
        b.add(nh.tube([tuple(ankle), tuple(ankle.lerp(foot, 0.5)), tuple(foot + Vector((0, 0, 0.03)))],
                      [0.035, 0.028, 0.032], sides=12, scale_xy=(0.85, 1.0)), LEG)
        for a, ln, big in ((-0.38 * sx, 0.17, 1.35), (0.0, 0.20, 1.0), (0.38 * sx, 0.15, 1.0)):
            d = Vector((math.sin(a), -math.cos(a), 0))
            tip = foot + d * ln + Vector((0, 0, 0.019))
            mid = foot + d * ln * 0.5 + Vector((0, 0, 0.026))
            b.add(nh.tube([tuple(foot + Vector((0, 0, 0.03))), tuple(mid), tuple(tip)], [0.026, 0.021, 0.016],
                          sides=10), LEG)
            claws.append((tip, d, big))
        # hallux: short, raised, pointing back
        hb = foot + Vector((0, 0.025, 0.045))
        ht = hb + Vector((0, 0.06, -0.022))
        b.add(nh.tube([tuple(hb), tuple(ht)], [0.016, 0.010], sides=8), LEG)
        claws.append((ht, Vector((0, 1, 0)), 0.6))
    fused = b.fuse(voxel=VOXEL, smooth=4, smooth_factor=0.5, max_tris=MAX_TRIS)
    fused.normal_update()
    # the gape: from under the eye along the beak to where the hook starts
    gape_hinge = base + Vector((0, 0.05, -depth * 0.12))
    gape_tip = Vector(bpts[14]) + Vector((0, 0, -br[14] * 0.45))
    beak_w = depth * 0.5 * BEAK_W * 1.1
    nh.cut_mouth(fused, gape_hinge, gape_tip, beak_w, reach=1.0)
    # loose feather texture on the body (not the head, beak or legs)
    for v in fused.verts:
        if v.co.z > 0.62 and v.co.y > SKULL_BACK.y + 0.05:
            v.co += v.normal * 0.010 * max(0.0, noise.noise(Vector((v.co.x * 28, v.co.y * 28, v.co.z * 11))))
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            t = l[col]
            p, nrm = l.vert.co, l.vert.normal
            if t[2] > 0.5 and t[0] < 0.5:
                along = (base.y - p.y) / beak_len
                c = nh.lerp(BEAK_COL, BEAK_TIP, 0.75 * nh.smoothstep(0.80, 1.10, along))
                c = nh.lerp(c, (0.42, 0.34, 0.24), 0.35 * nh.smoothstep(-0.05, 0.12, -along))  # darker at the base
            elif t[1] > 0.5 and t[0] < 0.5:
                c = LEG_COL
                c = nh.lerp(c, (0.31, 0.25, 0.18), 0.4 * max(0.0, noise.noise(p * 70)))  # scutes
            else:
                c = FEATHER
                c = nh.lerp(c, DARK, 0.55 * nh.smoothstep(0.3, 0.9, nrm.z))
                c = nh.lerp(c, PALE, 0.65 * nh.smoothstep(-0.1, -0.8, nrm.z))
                # pale throat, fore-neck and breast (as in seriemas)
                neck_front = nh.smoothstep(0.85, 1.25, p.z) * nh.smoothstep(0.2, -0.8, nrm.y) * nh.smoothstep(0.0, -0.40, p.y)
                c = nh.lerp(c, PALE, 0.70 * neck_front)
                if t[1] > 0.5:
                    c = HEAD_COL
                    c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(0.5, 0.95, nrm.z))
                # fine barring on the neck and breast
                if p.z > 0.92 and p.y < 0.0:
                    bar = 0.5 + 0.5 * math.sin(p.z * 85 + noise.noise(p * 14) * 2.0)
                    c = nh.lerp(c, DARK, 0.18 * bar)
                c = nh.lerp(c, DARK, 0.22 * max(0.0, noise.noise(p * 20)))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    nh.mouth_inside(mb, gape_hinge, gape_tip, beak_w, gape=depth * 0.12)
    for sx in (-1, 1):
        out = Vector((sx * 0.9, -0.30, 0.25)).normalized()
        e = SKULL_BACK + Vector((sx * 0.090, -0.185, 0.045))
        nh.eye(mb, e, out, 0.024, HEAD_COL, iris=EYE, lid=True)
    for tip, d, big in claws:  # big, curved, laterally compressed claws
        r = 0.017 * big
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
