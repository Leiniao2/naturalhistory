"""
Procedural low-poly Coronacollina acula (Ediacaran, Ediacara Member, South Australia).

A small, thimble-shaped, truncated-cone body sitting on the seafloor with a
flat top and a slight rim, propped by four very long, straight, needle-like
spicules that radiate from its sides down to the sediment like guy ropes,
each many times the body's height. One of the earliest animals with mineral
skeletal elements, possibly a sponge. Sandy pinkish body, pale ivory spicules.
Pivot on the seabed (Fixed).

Output: Assets/Resources/Models/Species/Coronacollina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.72, 0.44, 0.34)
BODY_DARK = (0.50, 0.30, 0.24)
TOP = (0.66, 0.46, 0.38)
SPICULE = (0.96, 0.92, 0.80)

H = 0.32
R0, R1 = 0.20, 0.10


def body_lathe():
    """Bell / sack-shaped body (Pennetta illustration; Clites et al. 2012: up to ~2 cm wide,
    1.5 cm high): broad rounded base, sides narrowing to a puckered, three-lobed crown rim
    (tri-radial mound) around a central depression."""
    def shape(u, v):
        th = u * math.tau
        lobe = 0.5 + 0.5 * math.cos(3 * th)
        if v <= 0.80:
            t = v / 0.80
            r = R1 + (R0 - R1) * (1 - t) ** 1.25 + 0.012 * math.sin(t * math.pi)
            return r, H * 0.88 * t
        if v <= 0.92:
            t = (v - 0.80) / 0.12                  # crown rim rising into three lobes
            return R1 * (1.0 + 0.12 * t), H * (0.88 + (0.06 + 0.16 * lobe) * t)
        t = (v - 0.92) / 0.08                      # down into the central depression
        return R1 * (1.12 - 0.80 * t), H * (0.94 + 0.16 * lobe - 0.14 * t)

    def color(u, v, co):
        if v > 0.88:
            return nh.lerp(TOP, BODY_DARK, nh.smoothstep(0.93, 1.0, v))
        ring = 0.5 + 0.5 * math.cos(co.z * math.tau / 0.04)
        return nh.lerp(BODY, BODY_DARK, 0.25 * ring + 0.25 * nh.smoothstep(0.3, 0.0, v))

    return ep.lathe(30, 36, shape, color)


def build():
    mb = nh.MeshBuilder()
    ep.add(mb, body_lathe())
    # four long spicules from the sides of the body down to the seabed
    for k in range(4):
        a = math.radians(45 + 90 * k + (8 if k % 2 else -6))
        out = Vector((math.cos(a), math.sin(a), 0.0))
        start = out * (R1 * 1.0) + Vector((0, 0, H * 0.92))
        length = 1.0 + 0.15 * (k % 2)
        end = out * length + Vector((0, 0, 0.0))
        start2 = start - (end - start).normalized() * 0.05   # tips poke out above the rim
        mb.add(nh.tube([start2, start.lerp(end, 0.5), end], [0.012, 0.009, 0.0035], sides=5), SPICULE)
    return ec.ground(mb.to_object("Coronacollina", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Coronacollina", fixed=True, views=((35, 30), (0, 75)))
