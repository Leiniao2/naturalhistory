"""
Procedural Austrolimulus fletcheri (Middle Triassic freshwater horseshoe crab, ~8 cm).

A strange horseshoe crab (about 15 cm long with its tail spine; holotype 14.6 cm long,
18 cm across the spines, Riek 1955) from the Hawkesbury Sandstone near Sydney, Australia, that lived
in fresh water: the corners of its broad head shield were drawn out into enormous,
sweeping horn-like spines curving back past the body, perhaps to keep it from sinking into
soft mud or to stabilise it in the current; behind sat a small, spiny rear shield and a
spike-like tail. Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Austrolimulus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402

SHELL = (0.40, 0.30, 0.18)
RIM = (0.66, 0.52, 0.32)
DARK = (0.16, 0.12, 0.08)
EYE = (0.10, 0.08, 0.06)
LEG = (0.48, 0.38, 0.24)


def shell_col(cy, rx, ry):
    def fn(co, n):
        r = math.hypot(co.x / rx, (co.y - cy) / ry)
        c = nh.lerp(SHELL, RIM, nh.smoothstep(0.75, 0.98, r))
        if abs(co.x) < 0.02:
            c = nh.lerp(c, DARK, 0.4)
        return c
    return fn


# Proportions from the holotype (Riek 1955; Wikipedia): prosoma + thoracetron 5.7 cm, total
# length with the telson 14.6 cm, width across the genal spines 18 cm, genal spine ~5 cm.
# Units: body (prosoma + thoracetron) length 0.30.
PRO_L, PRO_W = 0.17, 0.185      # semicircular head shield: length, half-width
TH_L, TH_W = 0.13, 0.10        # small thoracetron, half-width at the front
TELSON = 0.46


def prosoma():
    """Horseshoe-shaped head shield, about twice as wide as long, with a straight rear margin,
    a low dome, the median (cardiac) ridge and the two ophthalmic ridges."""
    bm = nh.ellipsoid((0, 0, 0), (PRO_W, PRO_L, 0.06), subdivisions=4)
    for v in bm.verts:
        if v.co.y > 0:
            v.co.y *= 0.08                         # cut-off rear margin, sloping down to the hinge
            if v.co.z > 0:
                v.co.z *= 0.55
        if v.co.z < 0:
            v.co.z *= 0.15
        x = abs(v.co.x)
        if v.co.z > 0:
            ridge = 0.010 * math.exp(-(x / 0.018) ** 2) + 0.006 * math.exp(-((x - PRO_W * 0.42) / 0.014) ** 2)
            v.co.z += ridge * nh.smoothstep(-PRO_L, -PRO_L * 0.6, v.co.y)
            v.co.z *= 1.0 - 0.55 * nh.smoothstep(0.55, 1.0, x / PRO_W)   # flat brim
    return bm


def thoracetron():
    """Small, trapezoidal rear shield, narrowing backwards, with a median ridge."""
    bm = nh.ellipsoid((0, 0, 0), (TH_W, TH_L * 0.5, 0.035), subdivisions=3)
    for v in bm.verts:
        t = (v.co.y + TH_L * 0.5) / TH_L
        v.co.x *= 1.0 - 0.45 * t
        if v.co.z < 0:
            v.co.z *= 0.2
        else:
            v.co.z += 0.006 * math.exp(-(v.co.x / 0.012) ** 2)
        v.co.y += 0.004 + TH_L * 0.5
    return bm


def genal_spine(sx):
    """Long, flat blade from the rear corner of the head shield, sweeping out and back (~32 deg
    behind the transverse line), slightly bowed forward, tapering to a point."""
    base = Vector((sx * (PRO_W - 0.03), 0.005, 0.004))
    tip = Vector((sx * 0.45, 0.20, -0.006))
    pts, rs = [], []
    for k in range(13):
        t = k / 12
        p = base.lerp(tip, t)
        p.y -= 0.012 * math.sin(math.pi * t)        # nearly straight, a slight forward bow
        pts.append(p)
        rs.append(0.030 * (1.0 - t) ** 0.8 + 0.0015)
    return nh.tube(pts, rs, sides=10, scale_xy=(1.0, 0.28))


def build():
    mb = nh.MeshBuilder()
    p = prosoma()
    for sx in (1, -1):
        bm = genal_spine(sx)
        mb.add(bm, lambda co, n: nh.lerp(RIM, SHELL, nh.smoothstep(0.42, 0.2, abs(co.x))))
    mb.add(p, shell_col(-PRO_L * 0.5, PRO_W, PRO_L * 0.6))
    mb.add(thoracetron(), shell_col(0.08, TH_W, 0.07))
    # short movable spines along the thoracetron margin
    for i in range(4):
        t = (i + 0.5) / 4
        y = 0.012 + t * TH_L
        x = TH_W * (1.0 - 0.45 * t) * 0.92
        for sx in (1, -1):
            b = Vector((sx * x, y, 0.004))
            mb.add(kit.cone(b, b + Vector((sx * 0.022, 0.012, -0.002)), 0.006, sides=5), RIM, smooth=False)
    # long spike-like telson, triangular in section, longer than the body
    mb.add(nh.tube([(0, 0.13, 0.008), (0, 0.13 + TELSON * 0.5, 0.0), (0, 0.13 + TELSON, -0.012)],
                   [0.014, 0.009, 0.0], sides=6, scale_xy=(1.0, 0.8)), SHELL)
    # compound eyes on the ophthalmic ridges
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * PRO_W * 0.42, -PRO_L * 0.45, 0.052), (0.009, 0.018, 0.005), subdivisions=2), EYE)
    # walking legs tucked under the shield (only tips show)
    for i in range(5):
        for sx in (1, -1):
            b = Vector((sx * 0.03, -0.11 + i * 0.022, -0.004))
            mb.add(nh.tube([b, b + Vector((sx * 0.06, -0.01, -0.010)), b + Vector((sx * 0.10, 0.0, -0.014))],
                           [0.007, 0.0055, 0.003], sides=5), LEG)
    return kit.finish(mb, "Austrolimulus", pivot="center", roughness=0.4)


if __name__ == "__main__":
    nh.run(build, "Austrolimulus", background=(0.06, 0.12, 0.10), views=((35, 35), (-90, 5), (0, 89)))
