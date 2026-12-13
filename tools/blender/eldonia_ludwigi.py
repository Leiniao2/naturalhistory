"""
Procedural low-poly Eldonia ludwigi (Burgess Shale eldonid).

A flat, round, jellyfish-like disc with a gently domed top and a scalloped
margin of fine radial lobes; inside, the dark, coiled, C-shaped gut sac shows
through the translucent body; on one side (here the front) a tuft of branching
feeding tentacles around the mouth. Pale bluish cream disc with a brown gut,
radial lines and rosy tentacles. Not a jellyfish: probably a distant relative
of echinoderms and hemichordates. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Eldonia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

DISC = (0.74, 0.78, 0.80)
DISC_EDGE = (0.60, 0.66, 0.70)
RADIAL = (0.60, 0.54, 0.46)
GUT = (0.30, 0.18, 0.24)
TENT = (0.88, 0.58, 0.52)

R = 0.5


def _gut_pts():
    """C-shaped coiled gut sac in plan view (Burgess fossils, Caron et al.): the wide
    stomach sweeps round from the front-right, narrowing into the intestine that coils
    inward; returns [(x, y, half_width)]."""
    out = []
    for i in range(49):
        t = i / 48
        a = math.radians(-60 - 290 * t)
        rr = 0.29 - 0.11 * t
        hw = 0.035 + 0.055 * math.sin(math.pi * min(1.0, t * 1.4)) ** 0.8 * (1 - 0.5 * t)
        out.append((rr * math.cos(a), rr * math.sin(a), hw))
    return out


GUT_PTS = _gut_pts()


def _gut_dist(x, y):
    best = 9.0
    for gx, gy, hw in GUT_PTS:
        d = math.hypot(x - gx, y - gy) / hw
        best = min(best, d)
    return best


def build():
    mb = nh.MeshBuilder()
    H = 0.17      # dome height (life restorations: a low dome ~0.2 of the diameter incl. underside)

    def deform(n):
        a = math.atan2(n.y, n.x)
        rr = math.hypot(n.x, n.y)
        # subtle radial lobes/canals toward the margin (fossils show radial lines)
        return 1.0 + 0.006 * math.cos(a * 36) * rr ** 6

    disc = nh.uv_ellipsoid((0, 0, 0), (R, R, H), segments=72, rings=22, deform=deform)
    for v in disc.verts:
        rr = math.hypot(v.co.x, v.co.y) / R
        rr = min(rr, 1.0)
        if v.co.z < 0:
            v.co.z = -0.03 * (1 - rr ** 3) ** 0.5   # nearly flat underside
        else:
            # cushion dome: flattish top, rounded shoulder dropping to a thin margin
            v.co.z = 0.012 + (H - 0.012) * (1 - rr ** 3.2) ** 0.6
            g = _gut_dist(v.co.x, v.co.y)
            v.co.z += 0.012 * max(0.0, 1 - g) ** 0.7   # gut sac shows as a low ridge

    def disc_col(co, n):
        a = math.atan2(co.y, co.x)
        rr = math.hypot(co.x, co.y) / R
        c = nh.lerp(DISC, DISC_EDGE, nh.smoothstep(0.55, 1.0, rr))
        line = nh.smoothstep(0.8, 1.0, 0.5 + 0.5 * math.cos(a * 36))
        c = nh.lerp(c, RADIAL, 0.45 * line * nh.smoothstep(0.5, 0.75, rr))
        if co.z > 0:
            g = _gut_dist(co.x, co.y)
            c = nh.lerp(c, GUT, 0.92 * (1 - nh.smoothstep(0.75, 1.2, g)))
        return c

    mb.add(disc, disc_col)
    # paired, branched feeding tentacles under the disc near the mouth (between the gut ends),
    # just peeping out below the margin-free centre
    base = Vector((0.08, -0.12, -0.03))
    for k in range(6):
        a = math.radians(-70 + 28 * k)
        d = Vector((math.sin(a) * 0.9, -math.cos(a) * 0.5, -0.5)).normalized()
        p1 = base + d * 0.09
        mb.add(nh.tube([base, p1], [0.014, 0.01], sides=5), TENT)
        for b in (-1, 1):
            d2 = (d + Vector((b * 0.6, 0, -0.1))).normalized()
            mb.add(nh.tube([p1, p1 + d2 * 0.06], [0.009, 0.0], sides=4), TENT)
    return ec.centre(mb.to_object("Eldonia", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Eldonia")
