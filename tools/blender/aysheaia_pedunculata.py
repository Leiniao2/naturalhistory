"""
Procedural Aysheaia pedunculata (Burgess Shale lobopodian, a few cm long).

After Whittington 1978 and Jun's diagrammatic reconstruction (dorsal + lateral, 1 cm bar): a
plump, cylindrical, finely annulated body (diameter ~0.11 of its length) with rows of small
papillae on the rings; ten pairs of long, conical, annulated lobopod legs (~0.17 L), each with a
few spines and a fan of hooked terminal claws; the last pair at the hind end angled backward
in a V; a blunt head with a terminal mouth ringed by six finger-like papillae and a pair of
frontal appendages projecting antero-laterally, each with a row of spines along its front edge
and three terminal spines. Pale greyish rose with darker ring creases (colour inferred).
Faces -Y, pivot at the body centre (Swim, like Hallucigenia).

Output: Assets/Resources/Models/Species/Aysheaia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.86, 0.64, 0.58)
RING = (0.64, 0.42, 0.38)
CLAW = (0.25, 0.16, 0.12)
SPINE = (0.94, 0.86, 0.74)
MOUTH = (0.40, 0.20, 0.20)

Y0, Y1 = -0.5, 0.5          # head front .. hind end
R = 0.058                    # body radius
Z = 0.185                    # body axis height
RING_LEN = 0.022             # annulus spacing
LEG_Y = [-0.36 + 0.088 * i for i in range(9)] + [0.455]


def mid(y):
    return Vector((0.0, y, Z + 0.012 * math.sin((y - Y0) * 3.0)))


def ring_colour(axis_pos, spacing):
    r = 0.5 + 0.5 * math.cos(axis_pos * math.tau / spacing)
    return nh.lerp(BODY, RING, 0.55 * nh.smoothstep(0.7, 1.0, r))


def leg(out, top, foot, r0, r1, s, back):
    """Conical annulated lobopod with a few spines and a fan of hooked terminal claws."""
    n = 10
    pts, rad = [], []
    for i in range(n + 1):
        t = i / n
        p = top.lerp(foot, t) + Vector((s * 0.012 * math.sin(math.pi * t), 0, 0))
        pts.append(p)
        rad.append((r0 + (r1 - r0) * t) * (1.0 + 0.06 * math.cos(i * math.pi)))
    L = (foot - top).length
    out.add(nh.tube(pts, rad, sides=8),
            lambda co, nn: ring_colour((co - top).length, L / 5.0))
    d = (foot - top).normalized()
    side = Vector((s, 0, 0))
    for t in (0.35, 0.6, 0.82):                       # spines on the outer face
        p = top.lerp(foot, t) + side * (r0 + (r1 - r0) * t) * 0.9
        out.add(ec.spike(p, p + (side * 0.8 + d * 0.5).normalized() * 0.022, r=0.004, sides=4), SPINE)
    for c in range(5):                                # terminal claw fan
        a = (c - 2) / 2.0
        fan = Vector((s * 0.35 * abs(a) + s * 0.25, a * 0.9 + back, 0.0)).normalized()
        b = foot + fan * r1 * 0.5
        tip = b + fan * 0.024 + d * 0.01
        mid_p = b + fan * 0.016 + Vector((0, 0, 0.004))
        out.add(nh.tube([b, mid_p, tip], [0.0045, 0.003, 0.0], sides=4), CLAW)


def build():
    out = nh.MeshBuilder()
    # annulated cylindrical body, blunt at both ends
    n = 90
    pts, rad = [], []
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        pts.append(mid(y))
        u = (y - Y0) / (Y1 - Y0)
        end = min(1.0, u / 0.05) ** 0.5 * min(1.0, (1 - u) / 0.07) ** 0.5
        rad.append(R * (0.35 + 0.65 * end) * (1.0 + 0.035 * math.cos((y - Y0) * math.tau / RING_LEN)))
    out.add(nh.tube(pts, rad, sides=16),
            lambda co, nn: nh.lerp(ring_colour(co.y - Y0, RING_LEN), MOUTH, 0.85 if co.y < Y0 + 0.006 else 0.0))
    # rows of small papillae on every second ring, over the back and flanks
    k = 0
    y = Y0 + 0.04
    while y < Y1 - 0.04:
        c = mid(y)
        for a in (-55, 0, 55):
            th = math.radians(a + (10 if k % 2 else 0))
            nrm = Vector((math.sin(th), 0, math.cos(th)))
            p = c + nrm * R * 0.98
            out.add(ec.spike(p, p + nrm * 0.012, r=0.0045, sides=4), SPINE)
        y += RING_LEN * 2
        k += 1
    # ten pairs of long conical legs; the last pair angled backward in a V
    for i, ly in enumerate(LEG_Y):
        last = i == len(LEG_Y) - 1
        for s in (-1, 1):
            top = mid(ly) + Vector((s * R * 0.55, 0, -R * 0.45))
            if last:
                foot = Vector((s * 0.12, ly + 0.085, 0.07))
                leg(out, top, foot, 0.034, 0.016, s, 0.6)
            else:
                foot = Vector((s * 0.16, ly + 0.012, 0.012))
                leg(out, top, foot, 0.036, 0.016, s, 0.0)
    # frontal appendages: antero-lateral, spines along the front edge, three terminal spines
    for s in (-1, 1):
        b = mid(Y0 + 0.035) + Vector((s * R * 0.75, 0, -0.005))
        tip = b + Vector((s * 0.1, -0.06, -0.015))
        pts = [b.lerp(tip, t / 6) for t in range(7)]
        out.add(nh.tube(pts, [0.017 - 0.0017 * t for t in range(7)], sides=8),
                lambda co, nn, b=b: ring_colour((co - b).length, 0.014))
        d = (tip - b).normalized()
        fwd = Vector((0, -1, 0.15)).normalized()
        for q in range(1, 6):
            p = b.lerp(tip, q / 6) + fwd * 0.012
            out.add(ec.spike(p, p + (fwd * 0.9 + d * 0.3).normalized() * 0.025, r=0.0035, sides=4), SPINE)
        for a in (-35, 0, 35):
            dd = (d + Vector((0, 0, math.sin(math.radians(a))))).normalized()
            out.add(ec.spike(tip, tip + dd * 0.025, r=0.004, sides=4), SPINE)
    # terminal mouth ringed with six finger-like papillae
    m = mid(Y0)
    for q in range(6):
        a = q / 6 * math.tau
        rr = Vector((math.cos(a), 0, math.sin(a)))
        p = m + rr * R * 0.28 + Vector((0, 0.004, 0))
        out.add(nh.tube([p, p + rr * 0.008 + Vector((0, -0.02, 0))], [0.0045, 0.0025], sides=5), SPINE)
    return ec.centre(out.to_object("Aysheaia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Aysheaia")
