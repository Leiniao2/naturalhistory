"""
Spinochordodes tellinii, a horsehair worm (nematomorph): a very long, wire-thin, stiff,
dark brown worm, shown as the writhing 'Gordian knot' tangle these worms form in water after
leaving their host, one end trailing free. The head end is slightly paler and rounded; the
cuticle is dark with faint ring texture. Swim style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/HorsehairWorm.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_b3_nematodes_minor_worm as wm  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BROWN = (0.30, 0.18, 0.08)
DARK = (0.16, 0.09, 0.04)
HEAD = (0.62, 0.50, 0.36)
R = 0.012


def path():
    # swimming pose for the map: one worm thrashing in loose, irregular curls and a couple of
    # loops (not a regular wave), head (pale calotte) toward -Y, the body trailing behind.
    # Built by integrating a wandering curvature along the length; crossings are lifted.
    L, n = 4.2, 300
    ds = L / n
    th = -math.pi / 2                     # heading: start going toward -Y from the head... reversed below
    p = Vector((0.0, 0.0, 0.0))
    pts = [p.copy()]
    for i in range(n):
        s_ = i * ds
        k = 5.5 * math.sin(s_ * 2.3 + 0.4) + 3.0 * math.sin(s_ * 5.1 + 1.7) + 2.0 * math.sin(s_ * 0.7)
        k += 9.0 * math.exp(-((s_ - 1.6) / 0.18) ** 2) - 8.0 * math.exp(-((s_ - 3.0) / 0.16) ** 2)  # two loops
        k -= 1.2 * math.sin(th + math.pi / 2)      # steer back so the worm keeps trailing along +Y
        th += k * ds
        p = p + Vector((math.cos(th), math.sin(th), 0.0)) * ds
        pts.append(p.copy())
    # head at the start; make the overall direction head -> tail = +Y
    d = (pts[-1] - pts[0]).normalized()
    ang = math.atan2(d.y, d.x) - math.pi / 2
    ca, sa = math.cos(-ang), math.sin(-ang)
    pts = [Vector((q.x * ca - q.y * sa, q.x * sa + q.y * ca, 0.0)) for q in pts]
    # lift later passes over earlier ones where they cross
    for i, q in enumerate(pts):
        z = 0.02
        for j in range(0, i - 12):
            if (pts[j].xy - q.xy).length < 0.05:
                z = max(z, pts[j].z + 0.03)
        q.z = z
    # smooth the lift
    zs = [q.z for q in pts]
    for _ in range(40):
        zs = [zs[0]] + [(zs[i - 1] + 2 * zs[i] + zs[i + 1]) / 4 for i in range(1, len(zs) - 1)] + [zs[-1]]
    for q, z in zip(pts, zs):
        q.z = z
    return pts


def build():
    mb = nh.MeshBuilder()

    def col(t, co, n, k):
        if t < 0.006:
            return HEAD
        return wm.annuli(nh.lerp(BROWN, DARK, 0.5 + 0.5 * noise.noise(co * 9)), k, 2, 0.85)
    wm.worm(mb, path(), lambda t: R * (0.85 if t < 0.004 else 1.0) * (1 - 0.4 * nh.smoothstep(0.97, 1.0, t)),
            col, rings=520, sides=6)
    return ec.centre(mb.to_object("HorsehairWorm", roughness=0.25))


if __name__ == "__main__":
    nh.run(build, "HorsehairWorm", background=(0.10, 0.16, 0.14), views=((35, 35), (0, 85)))
