"""
Procedural Icarosaurus siefkeri (Late Triassic kuehneosaurid, ~9.5 cm snout to hip, ~33 cm
with the long tail, Colbert 1970) for map colonies, gliding with its wings spread.
Rework 2026-12-13: tail ~1.9x snout-vent length, wider head and trunk, longer slender limbs,
broad squarish rib-wings with the root chord from shoulder to hip (span/length ~0.63, between
the Commons size chart ~19/31 cm and Colbert's 27.2/33.1 cm).

A small lizard-like gliding reptile from New Jersey, about 220 million years ago. Like the
living flying lizard Draco, its "wings" were skin membranes stretched over very long,
thin ribs sticking out sideways from its trunk, giving a wingspan of about 20-27 cm; it
glided from tree to tree and ate insects. Small pointed head, slender limbs and a long
tail. Built with the Jurassic flier/glider recipe (nh_jur_flyer.py): lizard body loft,
four short legs and a rounded rib-wing on each side, painted with dark rib struts.
Olive-brown body with pale speckles, orange-amber wings with dark ribs (speculative).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/icarosaurus_siefkeri.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Icarosaurus.fbx
--walk: IcarosaurusWalk.fbx, the same animal (same body, same units) standing on the ground in
a sprawling lizard stance, wings folded: the long ribs swept back along the flanks so the
membrane furls into a narrow pleated band (nh_folded_wing), like a Draco at rest. Pivot on the
ground; only the legs reach below the belly.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_flyer as fl  # noqa: E402
import nh_folded_wing as fw  # noqa: E402
from mathutils import Vector  # noqa: E402

MEM = (0.86, 0.52, 0.16)
MEM_EDGE = (0.95, 0.78, 0.40)
RIB = (0.22, 0.14, 0.08)
WING_ROOT_Y = -0.03    # centre of the rib fan on the body
WING_R = 0.68          # rib-fan radius: span/length ~0.62 (Commons size chart ~19/31 cm; Colbert 1970 27.2/33.1)
CHORD = 0.62 * 0.44 / WING_R   # keeps the membrane chord shoulder-to-hip while the span grows


def wing_color(co, n):
    ax = abs(co.x)
    a = math.atan2(co.y - WING_ROOT_Y, max(ax, 1e-4))
    k = abs(math.sin(a * 9.0))
    c = nh.lerp(MEM, MEM_EDGE, nh.smoothstep(0.68 * WING_R, 1.05 * WING_R, math.hypot(ax, co.y - WING_ROOT_Y)))
    return nh.lerp(c, RIB, 0.25 * (1.0 - nh.smoothstep(0.0, 0.25, k)) * nh.smoothstep(0.04, 0.08, ax))


def wing_outline():
    pts = [(0.05, -0.22)]   # root chord ~shoulder to hip, as in the restorations
    for i in range(13):
        t = i / 12
        a = math.radians(-58 + 112 * t)
        r = WING_R * (0.86 + 0.06 * math.sin(math.pi * t)) * (1.0 + 0.16 * math.sin(a) ** 2)   # squarish tips, as restored
        pts.append((0.05 + r * math.cos(a), WING_ROOT_Y + r * math.sin(a) * CHORD))
    pts.append((0.05, 0.15))
    return pts


def extras(spine):
    fused = []
    crisp = []
    for sx in (1, -1):
        # forelegs reaching forward under the wing, hind legs back
        fused.append((kit.limb([(sx * 0.030, -0.24, -0.008), (sx * 0.105, -0.27, -0.016), (sx * 0.14, -0.37, -0.02)],
                               [0.012, 0.008, 0.006], sides=8), (0.5,) * 3))
        fused.append((kit.limb([(sx * 0.030, 0.16, -0.008), (sx * 0.120, 0.18, -0.018), (sx * 0.15, 0.30, -0.022)],
                               [0.015, 0.010, 0.006], sides=8), (0.5,) * 3))
        for tip in ((sx * 0.14, -0.37, -0.02), (sx * 0.15, 0.30, -0.022)):
            t = Vector(tip)
            for k in (-1, 0, 1):
                crisp.append((kit.cone(t, t + Vector((sx * 0.012 + k * 0.006, 0.004 if tip[1] > 0 else -0.014, -0.002)),
                                       0.0028, sides=4), kit.CLAW))
    # the elongated ribs that carry the membrane
    outline = wing_outline()[1:-1]
    for sx in (1, -1):
        for i in range(1, len(outline) - 1):
            ex, ey = outline[i]
            root = Vector((0.045, -0.19 + 0.31 * (i - 1) / (len(outline) - 3), 0.0))
            tip = Vector((ex * 0.97, ey * 0.97 + WING_ROOT_Y * 0.03, 0.0))
            pts = [root.lerp(tip, t) for t in (0.0, 0.5, 1.0)]
            pts = [Vector((sx * p.x, p.y, 0.004 + abs(p.x) * 0.05 + 0.0035)) for p in pts]
            crisp.append((nh.tube(pts, [0.0045, 0.003, 0.0012], sides=5), RIB))
    return fused, crisp


# ---------------------------------------------------------------- walking (--walk)

WALK_H = 0.072        # body axis height above the ground when standing


def _spine_at(rows, y):
    """(z, half width, half height) of the spine rings at y (linear)."""
    rs = sorted(rows, key=lambda r: r[1])
    if y <= rs[0][1]:
        return rs[0][2], rs[0][3], rs[0][4]
    for a, b in zip(rs, rs[1:]):
        if a[1] <= y <= b[1]:
            k = (y - a[1]) / max(b[1] - a[1], 1e-9)
            return tuple(a[j] + (b[j] - a[j]) * k for j in (2, 3, 4))
    return rs[-1][2], rs[-1][3], rs[-1][4]


def _flank_x(rows, y, z):
    """x of the (raised) body surface at y, height z."""
    cz, hw, hh = _spine_at(rows, y)
    dz = (z - cz) / max(hh, 1e-6)
    return hw * math.sqrt(max(0.0, 1.0 - min(1.0, dz * dz)))


def _walk_rows(sp):
    rows = []
    for x, y, z, hw, hh in sp.rows:
        # the tail sinks a little toward its tip, as a resting lizard's does
        sag = 0.014 * nh.smoothstep(0.30, 0.95, y)
        rows.append((x, y, z + WALK_H - sag, hw, hh))
    return rows


def _walk_ribs(rows):
    """Spread (root, tip) and folded polylines of the right-side ribs, front -> rear."""
    outline = wing_outline()[1:-1]
    n = len(outline) - 2
    spread, folded = [], []
    for i in range(1, len(outline) - 1):
        ex, ey = outline[i]
        j = (i - 1) / (n - 1)                        # 0 = front rib, 1 = rear rib
        root = Vector((0.045, -0.19 + 0.31 * j, 0.0))
        tip = Vector((ex * 0.97, ey * 0.97 + WING_ROOT_Y * 0.03, 0.0))
        spread.append((root, tip))
        length = (tip - root).length * 0.80 * 0.44 / WING_R          # the furled membrane pulls the ribs in a little
        y0 = root.y
        pts = []
        for k in range(9):
            t = k / 8
            y = y0 + length * t
            # stacked like a closed fan: front ribs on top and outside, rear ribs below
            z = WALK_H + 0.003 + 0.026 * (0.5 - j) * min(1.0, 0.3 + t * 2.5) - 0.004 * t
            gap = -0.002 + 0.006 * min(1.0, t * 4.0)  # roots tucked into the flank
            x = _flank_x(rows, y, z) + gap + 0.003 * (1 - j) * t + 0.004 * math.sin(math.pi * t) * (1 - t * 0.5)
            pts.append(Vector((x, y, z)))
        folded.append(pts)
    return spread, folded


def build_walk(sp):
    rows = _walk_rows(sp)
    spine = kit.Spine(rows, steps=4)
    fused = [(spine.mesh(sides=16), (0.5,) * 3)]
    claws = []
    H = WALK_H
    for sx in (1, -1):
        # sprawling legs: upper limb out sideways, lower limb down to the ground
        legs = (
            ([(0.028, -0.22, H - 0.010), (0.095, -0.215, H + 0.004), (0.112, -0.250, 0.010)], [0.012, 0.008, 0.006], -1),
            ([(0.028, 0.16, H - 0.012), (0.118, 0.140, H + 0.006), (0.130, 0.200, 0.010)], [0.015, 0.010, 0.006], 1),
        )
        for pts, radii, fb in legs:
            fused.append((kit.limb([(sx * x, y, z) for x, y, z in pts], radii, sides=8), (0.5,) * 3))
            foot = Vector((sx * pts[-1][0], pts[-1][1], 0.004))
            # five short toes splayed forward and outward, flat on the ground
            for k in range(5):
                a = math.radians(-50 + 25 * k + (25 if fb > 0 else 5))
                d = Vector((sx * math.sin(a), -math.cos(a), 0.0))
                ln = 0.016 + 0.006 * math.sin(math.pi * k / 4) + (0.006 if fb > 0 and k == 3 else 0.0)
                tip = foot + d * ln
                fused.append((nh.tube([foot + Vector((0, 0, 0.002)), foot.lerp(tip, 0.5) + Vector((0, 0, 0.0005)), tip],
                                      [0.0032, 0.0026, 0.0018], sides=6), (0.5,) * 3))
                claws.append((kit.cone(tip - d * 0.001, tip + d * 0.005 + Vector((0, 0, -0.0012)), 0.0018, sides=4), kit.CLAW))
    body = kit.fuse_parts(fused, sp.voxel, sp.max_tris, smooth=4)
    mb = nh.MeshBuilder()
    # paint as on the gliding model (same pattern), so the two read as one animal
    mb.add(body, lambda co, n: sp.paint(co - Vector((0, 0, H)), n))
    spread, folded = _walk_ribs(rows)
    for sx in (1, -1):
        mb.add(fw.folded_fan(spread, folded, sp.wing_color, sx=sx, thickness=0.003, pleat=0.0035), None, smooth=False)
        # the dark ribs, just proud of the membrane
        for pts in folded:
            rib = [Vector((sx * (p.x + 0.0016), p.y, p.z)) for p in pts[1::2]]
            mb.add(nh.tube(rib, [0.0026, 0.0022, 0.0016, 0.0008], sides=5), RIB, smooth=False)
    ex, ey, ez = sp.eye
    kit.eyes(mb, (ex, ey, ez + H), sp.eye_r, iris=sp.eye_color)
    for bm, col in claws:
        mb.add(bm, col, smooth=False)
    obj = kit.finish(mb, sp.name + "Walk", pivot="ground")
    zs = [v.co.z for v in obj.data.vertices]
    print(f"  walk model height {max(zs):.4f}, belly at {H - 0.030:.4f}")
    return obj


SPEC = fl.Spec(
    name="Icarosaurus",
    rows=[(0, 1.55, 0.0, 0, 0), (0, 1.25, 0.0, 0.004, 0.004), (0, 0.85, 0.0, 0.009, 0.008), (0, 0.42, 0.0, 0.017, 0.015),
          (0, 0.16, 0.0, 0.036, 0.026), (0, 0.02, 0.002, 0.060, 0.032), (0, -0.12, 0.004, 0.058, 0.032),
          (0, -0.24, 0.006, 0.040, 0.027), (0, -0.31, 0.010, 0.033, 0.024), (0, -0.37, 0.012, 0.046, 0.028),
          (0, -0.44, 0.010, 0.040, 0.022), (0, -0.51, 0.006, 0.026, 0.014), (0, -0.57, 0.003, 0.008, 0.006),
          (0, -0.585, 0.002, 0, 0)],
    paint=kit.paint(back=(0.28, 0.30, 0.16), flank=(0.42, 0.42, 0.24), belly=(0.82, 0.80, 0.62),
                    spots=(0.80, 0.78, 0.55), spot_scale=26.0, spot_amt=0.5),
    wing=wing_outline(),
    wing_color=wing_color,
    wing_z=0.004, wing_thick=0.006, dihedral=0.05,
    eye=(0.035, -0.425, 0.024), eye_r=0.012,
    voxel=0.005, max_tris=7000,
    extras=extras,
)

if __name__ == "__main__":
    if "--walk" in sys.argv:
        nh.run(lambda: build_walk(SPEC), "IcarosaurusWalk", ground=(0.42, 0.36, 0.26),
               views=((35, 22), (-90, 6), (25, 65), (0, 8)))
    else:
        nh.run(lambda: fl.build(SPEC), "Icarosaurus", **fl.PREVIEW)
