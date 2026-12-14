"""
Procedural Euproops danae (Late Carboniferous of Mazon Creek, Illinois, a small horseshoe
crab about 3-5 cm long with its tail spine) for map colonies (Swim style).

A little belinurid xiphosurid (proportions from Haug et al. 2012 / Mazon Creek specimens:
prosoma about 2.4x as wide as long; opisthosoma about as long as the prosoma and two-thirds
as wide; telson a little longer than the opisthosoma). A broad horseshoe-shaped head shield
whose flat brim sweeps back into long, flat, blade-like genal spines reaching the rear of the
body (they resembled lycopsid twigs); a raised median ridge and two ophthalmic ridges ending
in short spines, small eyes on the ridges; a fused, rounded hind shield (thoracetron) with an
annulated axis bearing knobs on the 1st and 3rd segments and a short spine on the last, raised
pleural ridges crossing the flat rim and continuing as long marginal spines; and a long,
straight tail spine. Dark olive-brown with paler ridges (inferred). Faces -Y, pivot at the
body centre.

Usage:
  blender --background --python tools/blender/euproops_danae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Euproops.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402

NAME = "Euproops"
SHELL = (0.26, 0.22, 0.13)
RIM = (0.40, 0.33, 0.20)
RIDGE = (0.46, 0.40, 0.25)
SPINE = (0.30, 0.24, 0.14)
EYE = (0.05, 0.04, 0.03)
LEG = (0.40, 0.32, 0.20)

# units: prosoma width 0.84
PW, PL = 0.42, 0.35          # prosoma half-width, length
OW, OL = 0.27, 0.34          # opisthosoma half-width (front), length
TELSON = 0.42
N_SEG = 7                    # opisthosomal segments / marginal spines per side


def shell_col(cy, rx, ry):
    def fn(co, n):
        r = math.hypot(co.x / rx, (co.y - cy) / ry)
        c = nh.lerp(SHELL, RIM, nh.smoothstep(0.72, 0.98, r))
        return nh.lerp(c, RIDGE, 0.5 * nh.smoothstep(0.004, 0.012, co.z - 0.05) if r < 0.7 else 0.0)
    return fn


def prosoma():
    """Horseshoe head shield: low dome, flat brim, straight rear margin, a median ridge and two
    ophthalmic ridges."""
    bm = nh.ellipsoid((0, 0, 0), (PW, PL, 0.075), subdivisions=4)
    for v in bm.verts:
        if v.co.y > 0:
            v.co.y *= 0.08
            if v.co.z > 0:
                v.co.z *= 0.6
        if v.co.z < 0:
            v.co.z *= 0.15
        x = abs(v.co.x)
        if v.co.z > 0:
            # broad median (cardiac) lobe and high ophthalmic ridges, as in the Mazon Creek specimens
            ridge = (0.032 * math.exp(-(x / 0.065) ** 2) * nh.smoothstep(-PL * 1.0, -PL * 0.7, v.co.y)
                     + 0.026 * math.exp(-((x - PW * 0.36) / 0.024) ** 2) * nh.smoothstep(-PL * 0.95, -PL * 0.6, v.co.y))
            v.co.z += ridge
            v.co.z *= 1.0 - 0.6 * nh.smoothstep(0.5, 0.95, math.hypot(x / PW, v.co.y / PL))   # flat brim
    return bm


def genal_spine(sx):
    """Flat blade continuing the shield margin back past the thoracetron, curving gently in."""
    pts, rs = [], []
    for k in range(15):
        t = k / 14
        x = sx * (PW - 0.03 - 0.11 * t ** 1.5)
        y = -0.03 + (OL + 0.04) * t
        pts.append(Vector((x, y, 0.004 - 0.008 * t)))
        rs.append(0.065 * (1.0 - t) ** 0.85 + 0.002)
    return nh.tube(pts, rs, sides=10, scale_xy=(1.0, 0.22))


def opisthosoma():
    """Rounded fused hind shield, narrowing backward, with a raised axis."""
    bm = nh.ellipsoid((0, 0, 0), (OW, OL * 0.5, 0.045), subdivisions=4)
    for v in bm.verts:
        t = min(1.0, max(0.0, (v.co.y + OL * 0.5) / OL))
        v.co.x *= 1.0 - 0.30 * t ** 1.5
        if v.co.z < 0:
            v.co.z *= 0.2
        else:
            v.co.z += 0.014 * math.exp(-(v.co.x / 0.045) ** 2)
            v.co.z *= 1.0 - 0.6 * nh.smoothstep(0.55, 0.95, abs(v.co.x) / (OW * (1.0 - 0.3 * t ** 1.5)))
        v.co.y += 0.006 + OL * 0.5
    return bm


def opi_edge(t):
    """Half-width of the opisthosoma at fraction t of its length."""
    return OW * (1.0 - 0.30 * t ** 1.5) * math.sqrt(max(0.0, 1.0 - (2 * t - 1) ** 2))


def build():
    mb = nh.MeshBuilder()
    for sx in (1, -1):
        mb.add(genal_spine(sx), lambda co, n: nh.lerp(RIM, SPINE, nh.smoothstep(0.05, 0.3, co.y)))
    pbase = shell_col(-PL * 0.5, PW, PL * 0.6)

    def pro_col(co, n):
        c = pbase(co, n)
        x = abs(co.x)
        front = nh.smoothstep(-PL * 0.95, -PL * 0.7, co.y)
        k = max(math.exp(-(x / 0.05) ** 2), math.exp(-((x - PW * 0.36) / 0.018) ** 2)) * front
        return nh.lerp(c, RIDGE, 0.7 * k)
    mb.add(prosoma(), pro_col)
    base = shell_col(OL * 0.5, OW, OL * 0.55)

    def opi_col(co, n):
        # raised pleural ridges: pale lines between darker furrows, one per segment
        c = base(co, n)
        u = ((co.y - 0.006) / OL * (N_SEG + 0.4) - 0.7) % 1.0
        if abs(co.x) > 0.05:
            c = nh.lerp(c, RIDGE, 0.55 * (1 - nh.smoothstep(0.0, 0.18, min(u, 1 - u))))
            c = nh.lerp(c, SHELL, 0.4 * nh.smoothstep(0.3, 0.5, min(u, 1 - u)))
        return c
    mb.add(opisthosoma(), opi_col)
    # ophthalmic spines at the rear of the ophthalmic ridges, and the eyes on the ridges
    for sx in (1, -1):
        b = Vector((sx * PW * 0.36, -0.03, 0.04))
        mb.add(kit.cone(b, b + Vector((sx * 0.01, 0.07, -0.01)), 0.012, sides=6), RIDGE)
        mb.add(nh.ellipsoid((sx * PW * 0.36, -PL * 0.52, 0.066), (0.009, 0.016, 0.006), subdivisions=2), EYE)
    # pleural ridges across the flat rim, each prolonged as a long marginal spine
    for i in range(N_SEG):
        t = (i + 0.7) / (N_SEG + 0.4)
        y = 0.006 + t * OL
        e = opi_edge(t)
        for sx in (1, -1):
            b = Vector((sx * e * 0.97, y + 0.012, 0.012))
            ang = math.radians(15 + 60 * t)          # spines sweep further back toward the rear
            d = Vector((sx * math.cos(ang), math.sin(ang), -0.05)).normalized()
            ln = 0.075 + 0.02 * math.sin(math.pi * t)
            mb.add(nh.tube([b - d * 0.015, b + d * ln * 0.5, b + d * ln], [0.012, 0.007, 0.0], sides=6,
                           scale_xy=(1.0, 0.45)), SPINE)
    # axial nodes: knobs on the 1st and 3rd segments, a short spine on the last
    for i in (0, 2):
        y = 0.006 + (i + 0.7) / (N_SEG + 0.4) * OL
        mb.add(nh.ellipsoid((0, y, 0.066), (0.016, 0.016, 0.012), subdivisions=2), RIDGE)
    yb = 0.006 + 0.86 * OL
    mb.add(kit.cone(Vector((0, yb, 0.05)), Vector((0, yb + 0.035, 0.08)), 0.012, sides=6), RIDGE)
    # long, straight telson, triangular-ish in section
    y0 = OL - 0.01
    mb.add(nh.tube([(0, y0, 0.01), (0, y0 + TELSON * 0.5, 0.004), (0, y0 + TELSON, -0.006)],
                   [0.016, 0.010, 0.0], sides=6, scale_xy=(1.0, 0.8)), SPINE)
    # walking legs tucked under the head shield (only tips show)
    for i in range(5):
        for sx in (1, -1):
            b = Vector((sx * 0.04, -0.20 + i * 0.035, -0.004))
            mb.add(nh.tube([b, b + Vector((sx * 0.09, -0.01, -0.012)), b + Vector((sx * 0.15, 0.0, -0.016))],
                           [0.010, 0.008, 0.004], sides=5), LEG)
    return kit.finish(mb, NAME, pivot="center", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.10, 0.20, 0.20), views=((35, 35), (-90, 8), (0, 85)))
