"""
Procedural low-poly Sidneyia inexpectans (Burgess Shale artiopodan arthropod predator).

Broad, flattened body: a short semicircular head shield with a pair of stalked
eyes and short stout antennae, nine wide overlapping thoracic tergites with
backswept pointed pleural tips, a narrow three-segment abdomen without legs and
a broad tail fan (a rounded telson flanked by a pair of paddle-like uropods).
Robust walking legs with spiny bases (gnathobases for crushing shelly prey)
show beneath the thorax. Olive brown with darker segment edges.
Faces -Y, pivot at the body centre (Swim, a bottom-walking predator).

Output: Assets/Resources/Models/Species/Sidneyia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.50, 0.30, 0.20)
SHELL_DARK = (0.33, 0.18, 0.12)
SHELL_LIGHT = (0.60, 0.38, 0.25)
LEG = (0.62, 0.42, 0.28)
FAN = (0.55, 0.33, 0.21)
EYE = (0.06, 0.05, 0.04)

# Dorsal outline of the head shield + thorax: a broad oval (Bicknell et al. 2018 model,
# USNM 57487 fossil): front y0, rear y1, max half-width HW at YC.
Y0, Y1, HW, YC = -0.74, 0.22, 0.37, -0.22


def half_w(y):
    a = (Y1 - Y0) / 2
    c = (Y0 + Y1) / 2
    u = (y - c) / a
    # egg: widest a bit forward of the middle
    u = u + 0.12 * (1 - u * u)
    return HW * math.sqrt(max(0.0, 1 - min(1.0, abs(u)) ** 2.2))


def dome(y):
    """height of the shell's centre line: highest over the front thorax"""
    return 0.035 * math.sqrt(max(0.0, 1 - ((y - YC) / 0.6) ** 2))


def shell_col(w):
    return lambda co, n: nh.lerp(nh.lerp(SHELL, SHELL_LIGHT, nh.smoothstep(0.3, 1.0, n.z)),
                                 SHELL_DARK, nh.smoothstep(0.75, 1.0, abs(co.x) / w))


YH = Y0 + 0.22          # rear edge of the head shield
NT = 9                  # thoracic tergites
SEG = (Y1 - YH) / NT


def seg_frac(y):
    """0 at the front, 1 at the rear edge of the head shield or of a tergite"""
    if y < YH:
        return max(0.0, (y - Y0) / (YH - Y0)), -1
    k = min(NT - 1, int((y - YH) / SEG))
    return (y - YH - k * SEG) / SEG, k


def body_shell():
    """One continuous domed carapace (head shield + 9 shingled tergites): each plate
    rises slightly towards its rear edge and its margin flares into a short backswept
    pleural lobe, so the outline is finely serrated, the back terraced."""
    ys = []
    y = Y0
    while y < Y1:
        ys.append(y)
        f, k = seg_frac(y)
        y += 0.012 if (f > 0.7 or f < 0.12) else 0.03
    ys.append(Y1)
    pts = [(0.0, y, 0.0) for y in ys]
    radii = [1.0] * len(ys)
    radii[0] = radii[-1] = 0.0
    bm = nh.tube(pts, radii, sides=40)
    for v in bm.verts:
        y = v.co.y
        f, k = seg_frac(y)
        lobe = 0.0 if k < 0 else 0.022 * nh.smoothstep(0.3, 1.0, f) * (0.6 + 0.4 * k / NT)
        w = half_w(y) + lobe
        ht = 0.065 + 3.0 * dome(y) + (0.012 if k >= 0 else 0.006) * f
        ht *= math.sqrt(max(0.05, half_w(y) / HW))
        x, z = v.co.x, v.co.z
        v.co.x = x * w
        if z > 0:
            # broad flattened dome: sides droop to a thin margin
            v.co.z = ht * (z ** 0.8) - 0.012 * (1 - abs(z))
        else:
            v.co.z = 0.022 * z * math.sqrt(max(0.05, half_w(y) / HW))
        # pleural tips swept back: move margin verts rearwards
        v.co.y += 0.02 * nh.smoothstep(0.6, 1.0, abs(x)) * f * (1 if k >= 0 else 0)
    return bm


def shell_col2(co, n):
    f, k = seg_frac(co.y)
    c = nh.lerp(SHELL, SHELL_LIGHT, nh.smoothstep(0.4, 1.0, n.z) * 0.6)
    c = nh.lerp(c, SHELL_DARK, nh.smoothstep(0.85, 1.0, f) * 0.8)
    return nh.lerp(c, SHELL_DARK, nh.smoothstep(0.8, 1.0, abs(co.x) / max(half_w(co.y), 0.05)) * 0.6)


def build():
    mb = nh.MeshBuilder()
    mb.add(body_shell(), shell_col2)
    # abdomen: three narrow cylindrical rings without legs
    for k in range(3):
        y = 0.27 + k * 0.075
        r = 0.115 - 0.012 * k
        mb.add(nh.uv_ellipsoid((0, y, 0.0), (r, 0.064, r * 0.62), segments=20, rings=10),
               SHELL if k % 2 == 0 else SHELL_DARK)
    # tail fan: rounded median telson and a pair of broad flukes splayed sideways
    mb.add(ec.plate(0.54, 0.075, 0.07, 0.022, z=-0.005, segments=14, rings=6), FAN)
    for s in (-1, 1):
        u = ec.paddle(0.22, 0.10, n=18, taper=0.4, thickness=0.012)
        nh.transform(u, Matrix.Rotation(math.radians(62), 4, "Z"))
        ec.mirror(u, s)
        nh.transform(u, Matrix.Translation((s * 0.03, 0.47, -0.005)))
        mb.add(u, lambda co, n: nh.lerp(FAN, SHELL_DARK, nh.smoothstep(0.08, 0.2, abs(co.x))))
    # walking legs, mostly hidden under the shell; only the clawed tips show at the margin
    for i in range(11):
        y = -0.66 + i * 0.082
        w = max(half_w(y), 0.12)
        for s in (-1, 1):
            r = Vector((s * 0.06, y, -0.02))
            k = Vector((s * w * 0.7, y + 0.0, -0.03))
            f = Vector((s * (w + 0.02), y + 0.04, -0.055))
            mb.add(ec.jointed_leg([r, k, f], 0.022, 0.008, sides=6), LEG)
    # stalked eyes in the lateral notches of the head shield
    for s in (-1, 1):
        e0 = Vector((s * 0.17, -0.70, 0.0))
        e1 = e0 + Vector((s * 0.06, -0.05, 0.005))
        mb.add(nh.tube([e0, e1], [0.016, 0.013], sides=7), SHELL)
        mb.add(nh.ellipsoid(e1 + Vector((s * 0.012, -0.01, 0.0)), (0.022, 0.02, 0.018), subdivisions=2), EYE)
    # antennae: annulated, from under the front, sweeping out and back
    for s in (-1, 1):
        a0 = Vector((s * 0.05, -0.74, -0.01))
        pts = [a0, a0 + Vector((s * 0.05, -0.10, 0.0)), a0 + Vector((s * 0.12, -0.20, -0.005)),
               a0 + Vector((s * 0.21, -0.27, -0.01)), a0 + Vector((s * 0.31, -0.30, -0.015))]
        mb.add(nh.tube(pts, [0.013, 0.011, 0.009, 0.006, 0.0], sides=6), LEG)
    return ec.centre(mb.to_object("Sidneyia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Sidneyia")
