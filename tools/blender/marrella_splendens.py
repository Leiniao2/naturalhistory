"""
Procedural low-poly Marrella splendens (Burgess Shale marrellomorph arthropod).

Small, slender segmented trunk (26 segments) with a fringe of feathery legs and
gill branches down each side, a tiny button telson; a small wedge-shaped head
shield from which two pairs of long spines sweep back over the body (the outer
pair curving out and back, the inner pair arching up and back); a pair of long,
thin first antennae and a pair of stout, bristled swimming antennae. Pale
silvery-lilac body with darker spines (fossils show traces of iridescence).
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Marrella.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.78, 0.74, 0.82)
BODY_DARK = (0.52, 0.48, 0.62)
BELLY = (0.90, 0.86, 0.86)
SPINE = (0.46, 0.30, 0.52)
SPINE_TIP = (0.80, 0.62, 0.80)
LEG = (0.84, 0.70, 0.70)
GILL = (0.86, 0.52, 0.56)
HEAD = (0.64, 0.56, 0.72)
EYE = (0.08, 0.06, 0.08)

Y0, Y1, SEG = -0.22, 0.42, 26


def width(t):
    return 0.075 * (1 - 0.72 * t ** 1.3)


def curve(ctrl, n=12):
    """Catmull-Rom through control points -> smooth polyline."""
    c = [Vector(p) for p in ctrl]
    c = [c[0] * 2 - c[1]] + c + [c[-1] * 2 - c[-2]]
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(c[-2])
    return out


def horn(ctrl, r0, sides=10):
    """Thick tapering curved spine (marrellomorph cephalic spines are broad horns)."""
    pts = curve(ctrl, 8)
    n = len(pts) - 1
    return nh.tube(pts, [r0 * (1 - (i / n) ** 1.4) + 0.002 for i in range(n)] + [0.0], sides=sides)


def build():
    mb = nh.MeshBuilder()
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, width, flat=0.55, sides=10),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, (Y1 - Y0) / SEG, amount=0.5))
    # head shield: a wedge, narrow in front, broad behind where the spines rise
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.06, 0.02), (0.085, 0.11, 0.045), segments=16, rings=9), HEAD)
    # trunk limbs: long feathery biramous limbs splayed sideways -> fusiform fringe from above
    for i in range(SEG):
        t = (i + 0.5) / SEG
        y = Y0 + (Y1 - Y0) * t
        w = width(t)
        ln = 0.07 + 0.08 * (1 - t) ** 0.8
        for s in (-1, 1):
            root = Vector((s * w * 0.8, y, -0.01))
            foot = root + Vector((s * ln * 0.85, ln * 0.25, -ln * 0.45))
            mb.add(ec.jointed_leg([root, root.lerp(foot, 0.5) + Vector((s * 0.01, 0, 0.012)), foot],
                                  0.007, 0.003, sides=4), LEG, smooth=False)
            g = ec.paddle(ln * 1.1, 0.014, n=8, thickness=0.004)
            nh.transform(g, nh.Matrix.Rotation(math.radians(-10), 4, "Y") @
                         nh.Matrix.Rotation(math.radians(-35), 4, "Z"))
            ec.mirror(g, s)
            nh.transform(g, nh.Matrix.Translation((s * w * 0.7, y, 0.004)))
            mb.add(g, GILL, smooth=False)

    def spine_col(base, d, length):
        def c(co, n):
            t = max(0.0, min(1.0, (co - base).dot(d) / length))
            return nh.lerp(SPINE, SPINE_TIP, nh.smoothstep(0.55, 1.0, t))
        return c

    hy = Y0 - 0.03
    for s in (-1, 1):
        # outer (anterior) spines: broad horns, out sideways then curving back beside the trunk
        base = Vector((s * 0.06, hy, 0.03))
        mb.add(horn([base, base + Vector((s * 0.13, 0.02, 0.01)), base + Vector((s * 0.22, 0.16, -0.0)),
                     base + Vector((s * 0.21, 0.34, -0.01)), base + Vector((s * 0.15, 0.48, -0.01))], 0.026),
               spine_col(base, Vector((0, 1, 0)), 0.5))
        # inner (posterior) spines: rise up and back in an arch over the trunk, tips curving out
        base = Vector((s * 0.035, hy + 0.04, 0.05))
        mb.add(horn([base, base + Vector((s * 0.04, 0.06, 0.08)), base + Vector((s * 0.08, 0.22, 0.15)),
                     base + Vector((s * 0.12, 0.42, 0.15)), base + Vector((s * 0.17, 0.56, 0.10))], 0.028),
               spine_col(base, Vector((0, 1, 0)), 0.58))
        # long thin first antennae, forward
        a0 = Vector((s * 0.02, Y0 - 0.15, 0.0))
        mb.add(nh.tube(curve([a0, a0 + Vector((s * 0.04, -0.15, 0.01)), a0 + Vector((s * 0.12, -0.3, -0.01)),
                              a0 + Vector((s * 0.22, -0.40, -0.03))], 4), [0.007] * 3 + [0.006] * 4 +
                       [0.005] * 3 + [0.003] * 2 + [0.0], sides=4), LEG)
        # long swimming antennae: out and back along the flanks, densely bristled
        b = curve([Vector((s * 0.05, Y0 - 0.1, -0.01)), Vector((s * 0.2, Y0 - 0.1, -0.02)),
                   Vector((s * 0.32, Y0 + 0.06, -0.04)), Vector((s * 0.36, Y0 + 0.30, -0.05)),
                   Vector((s * 0.33, Y0 + 0.50, -0.05))], 5)
        n = len(b) - 1
        mb.add(nh.tube(b, [0.014 * (1 - 0.6 * i / n) for i in range(n)] + [0.003], sides=5), LEG)
        for k in range(3, n):
            p = b[k]
            d = (b[k + 1] - b[k - 1]).normalized()
            out = Vector((s, 0, 0)) - d * d.x * s
            mb.add(ec.spike(p, p + out.normalized() * 0.03 + d * 0.025, r=0.003, sides=3), GILL, smooth=False)
            mb.add(ec.spike(p, p - out.normalized() * 0.02 + d * 0.03 + Vector((0, 0, -0.015)), r=0.003,
                            sides=3), GILL, smooth=False)
        mb.add(nh.ellipsoid((s * 0.04, Y0 - 0.14, 0.025), (0.011, 0.011, 0.009), subdivisions=2), EYE)
    obj = mb.to_object("Marrella", roughness=0.35)
    return ec.centre(obj)


if __name__ == "__main__":
    ec.export(build, "Marrella")
