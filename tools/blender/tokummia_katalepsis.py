"""
Procedural Tokummia katalepsis (Burgess Shale mandibulate arthropod, ~10 cm).

A broad, domed, two-halved (bivalved) carapace covers the front third; behind it a long,
narrow trunk of many short segments tapers to a small tail, with a row of many slender
legs beneath. At the front, below short antennae, a pair of large, robust pincer-like claws
(subchelate maxillipeds) reach forward. Rust-orange carapace with a paler hinge line,
darker trunk bands, pale legs. Swim style: pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/tokummia_katalepsis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tokummia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.78, 0.40, 0.20)
SHELL_DARK = (0.52, 0.24, 0.12)
HINGE = (0.92, 0.70, 0.46)
TRUNK = (0.70, 0.38, 0.22)
TRUNK_DARK = (0.44, 0.22, 0.12)
LEG = (0.92, 0.74, 0.56)
CLAW = (0.66, 0.28, 0.14)
CLAW_TIP = (0.25, 0.12, 0.08)


def _carapace():
    """Bivalved carapace as ONE closed, laterally compressed shell (two separate valves
    break the normal-map bake): length 0.68, depth 0.36 (Aria & Caron 2017: 8.8 cm valves
    over the front ~60% of a >10 cm body), a creased dorsal hinge, convex ventral margins
    that splay apart a little, and a shallow ventral gape where the legs come out."""
    L, H, Wd = 0.34, 0.19, 0.13
    sh = nh.uv_ellipsoid((0, 0, 0), (Wd, L, H), segments=36, rings=20)
    for v in sh.verts:
        u = v.co.y / L
        r = math.sqrt(max(1e-6, 1 - u * u))
        pw = 3.2 if u < 0 else 2.5                           # blunt front, rounder rear
        k = (1 - abs(u) ** pw) ** (1 / pw) / r if r > 0.02 else 1.0
        v.co.x *= k
        v.co.z *= k
        ax = abs(v.co.x) / Wd
        z = v.co.z
        if z > 0:
            z *= 0.80 * (1.0 - 0.10 * u)
            z -= 0.012 * math.exp(-(ax / 0.12) ** 2)       # hinge crease
        else:
            z *= 1.0 - 0.06 * u
            if ax < 0.55:                                    # ventral gape between the valves
                z *= 0.55 + 0.45 * (ax / 0.55) ** 2
        x = v.co.x * (1.0 + 0.18 * max(0.0, -z / H))         # valves splay below
        v.co.x, v.co.z = x, z
    nh.transform(sh, Matrix.Translation((0, -0.15, -0.01)))
    return sh


def _ringed_tube(pts, r0, r1, n_seg, sides=8, pinch=0.8):
    """Tube through a smooth curve with joints pinched every segment (podomeres)."""
    out_p, out_r = [], []
    n = n_seg * 3
    for i in range(n + 1):
        t = i / n
        k = t * (len(pts) - 1)
        a = min(int(k), len(pts) - 2)
        p = pts[a].lerp(pts[a + 1], k - a)
        r = r0 + (r1 - r0) * t
        out_p.append(p)
        out_r.append(r * (pinch if i % 3 == 0 else 1.0))
    return nh.tube(out_p, out_r, sides=sides)


def build():
    mb = nh.MeshBuilder()
    shell_col = lambda co, n: nh.lerp(HINGE, nh.lerp(SHELL, SHELL_DARK, nh.smoothstep(0.0, 0.2, -co.z + 0.02)),
                                      nh.smoothstep(0.004, 0.03, abs(co.x)))
    mb.add(_carapace(), shell_col)
    # cylindrical trunk of ~50 short segments; the hind 40% sticks out behind the carapace
    # and curves down a little to a telson with a pair of caudal rami
    zf = lambda y: -0.02 - 0.55 * max(0.0, y - 0.05) ** 2
    y0, y1, nseg = -0.30, 0.50, 40
    mb.add(ec.segmented_trunk(y0, y1, nseg, lambda t: 0.072 * (1 - 0.45 * t), z_fn=zf, flat=0.95,
                              sides=12, tip=0.02),
           ec.banded(TRUNK, TRUNK_DARK, LEG, y0, (y1 - y0) / nseg, amount=0.55))
    tail = Vector((0, y1, zf(y1)))
    for s in (-1, 1):
        r = [tail, tail + Vector((s * 0.025, 0.04, -0.008)), tail + Vector((s * 0.045, 0.085, -0.02))]
        mb.add(nh.tube(r, [0.012, 0.009, 0.0], sides=6, scale_xy=(1.0, 0.6)), TRUNK_DARK)
    # wide flap-like exopods fringing the exposed hind trunk (pale), slanting back and down
    for i in range(18):
        y = 0.08 + i * 0.022
        if y > 0.47:
            break
        tt = (y - 0.08) / 0.4
        L = 0.095 * (1 - 0.5 * tt)
        for s in (-1, 1):
            f = ec.paddle(L, 0.024 * (1 - 0.4 * tt), n=8, taper=0.5, thickness=0.004)
            nh.transform(f, Matrix.Rotation(math.radians(90 - s * 22), 4, "Y"))  # hang down, splay out
            nh.transform(f, Matrix.Rotation(math.radians(-28), 4, "X"))      # sweep back
            nh.transform(f, Matrix.Translation((s * 0.03, y, zf(y) - 0.045 * (1 - 0.45 * (y + 0.3) / 0.8))))
            mb.add(f, LEG)
    # slender walking legs (endopods) peeping out below the carapace's ventral gap
    for i in range(16):
        y = -0.40 + i * 0.03
        tt = i / 15
        for s in (-1, 1):
            p0 = Vector((s * 0.03, y, -0.12))
            mb.add(ec.jointed_leg([p0, p0 + Vector((s * 0.05, 0.0, -0.06)),
                                   p0 + Vector((s * 0.06, 0.02 + 0.02 * tt, -0.13 + 0.02 * tt))],
                                  r0=0.009, r1=0.004, sides=5), LEG)
    # head inside the carapace front: short stout antennae and the big subchelate maxillipeds
    for s in (-1, 1):
        a0 = Vector((s * 0.025, -0.47, 0.0))
        mb.add(_ringed_tube(kit.curve(a0, a0 + Vector((s * 0.04, -0.07, 0.05)), a0 + Vector((s * 0.09, -0.12, 0.09)), 4),
                            0.011, 0.004, 9, sides=6, pinch=0.75), TRUNK_DARK)
        b = Vector((s * 0.035, -0.44, -0.07))
        arm = kit.curve(b, b + Vector((s * 0.07, -0.12, -0.05)), b + Vector((s * 0.06, -0.24, -0.03)), 6)
        mb.add(_ringed_tube(arm, 0.026, 0.024, 6, sides=10, pinch=0.82), CLAW)
        hand0 = arm[-1]
        hand1 = hand0 + Vector((-s * 0.005, -0.07, 0.0))
        mb.add(nh.tube([hand0, hand0.lerp(hand1, 0.5), hand1], [0.026, 0.03, 0.022], sides=10), CLAW)
        # two curved fingers (fixed + movable dactyl) forming the pincer
        for zz, c in ((0.014, 1), (-0.014, -1)):
            f0 = hand1 + Vector((0, 0.005, zz))
            fing = kit.curve(f0, f0 + Vector((0, -0.05, c * 0.02)), f0 + Vector((-s * 0.01, -0.085, -c * 0.006)), 4)
            mb.add(nh.tube(fing, [0.013, 0.011, 0.008, 0.005, 0.0], sides=6), CLAW_TIP)
        # endite spines along the inner face of the arm
        for q in range(5):
            p = arm[1 + q]
            mb.add(ec.spike(p, p + Vector((-s * 0.035, -0.005, -0.012)), r=0.006, sides=4), CLAW_TIP, smooth=False)
    return ec.centre(mb.to_object("Tokummia", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Tokummia")
