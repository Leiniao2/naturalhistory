"""
Procedural Orthrozanclus reburrus (Burgess Shale stem mollusc, ~1 cm).

An elongate oval body (L/W ~2.3) covered in rows of small scale-like sclerites, a broad
shield-like shell over the front quarter, ~17 very long curved spines per side arching up,
out and back, and a skirt of short marginal sclerites. Greenish ochre
scales, pale spines, brown shell. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Orthrozanclus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SCALE = (0.62, 0.58, 0.34)
SCALE_DARK = (0.42, 0.40, 0.22)
SPINE = (0.90, 0.86, 0.70)
SPINE_BASE = (0.66, 0.60, 0.40)
SHELL = (0.50, 0.34, 0.20)
SHELL_RIM = (0.70, 0.56, 0.38)
FOOT = (0.80, 0.70, 0.56)

# Conway Morris & Caron 2007 (reconstruction, Wikimedia "Orthrozanclus reburrus E.jpg"):
# body elongate oval L/W ~2.3; a broad shield-like shell over the front quarter, as wide as the
# body; dorsum of small imbricated sclerites; ~16-20 very long curved spines per side (up to
# ~1.2x body length) rising from the margin, arching up, out and back; a fringe of short
# marginal sclerites below them.
W, L, H = 0.20, 0.46, 0.11
SPINES = 13


def outline(t):
    """Body half-width at t in [-1 (front), 1 (back)], with the rear a little narrower."""
    return W * max(0.0, 1 - abs(t) ** 2.2) ** 0.5 * (1 - 0.12 * max(0.0, t))


def curve(ctrl, n=6):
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


def build():
    mb = nh.MeshBuilder()
    b = nh.uv_ellipsoid((0, 0, 0), (W, L, H), segments=32, rings=16)
    for v in b.verts:
        t = v.co.y / L
        v.co.x *= (1 - 0.12 * max(0.0, t))
        if v.co.z < 0:
            v.co.z *= 0.3

    def col(co, n):
        # rows of imbricated scales: offset rows across and along
        row = math.floor(co.y * 60)
        k = 0.5 + 0.5 * math.sin(co.y * 60 * math.pi) * math.sin(co.x * 70 + row * 1.6)
        return nh.lerp(FOOT, nh.lerp(SCALE, SCALE_DARK, 0.55 * k), nh.smoothstep(-0.5, 0.1, n.z))
    mb.add(b, col)

    # anterior shell: a broad, low shield over the front quarter, apex toward the back
    cap = nh.uv_ellipsoid((0, 0, 0), (W * 1.04, 0.16, 0.05), segments=24, rings=10)
    for v in cap.verts:
        if v.co.z < 0:
            v.co.z *= 0.15
        # apex (highest point) shifted back, front edge rounded-truncate
        v.co.z *= 1 + 0.35 * (v.co.y / 0.15)
    nh.transform(cap, Matrix.Translation((0, -L + 0.18, 0.06)))
    mb.add(cap, lambda co, n: nh.lerp(SHELL, SHELL_RIM, 0.35 + 0.35 * math.sin(math.hypot(co.x, co.y + L - 0.26) * 110)))

    # long curved spines behind the shell, both sides
    for s in (-1, 1):
        for k in range(SPINES):
            u = k / (SPINES - 1)                 # 0 just behind the shell .. 1 at the rear
            t = -0.45 + 1.38 * u
            y = t * L
            x = s * outline(min(t, 0.97)) * 0.92
            base = Vector((x, y, 0.03))
            ln = 0.42 + 0.22 * math.sin(math.pi * min(1.0, u * 1.2))
            if u > 0.9:
                ln *= 0.8
            # radiating fan: front spines point out and a little forward, rear ones out-back
            ang = math.radians(-25 + 115 * u + 6 * math.sin(k * 2.3))
            out = Vector((s * math.cos(ang), math.sin(ang), 0)).normalized()
            back = Vector((0, 1, 0)) * (0.3 + 0.7 * u)
            pts = curve([base, base + out * ln * 0.18 + Vector((0, 0, ln * 0.25)),
                         base + out * ln * 0.45 + back * ln * 0.2 + Vector((0, 0, ln * 0.42)),
                         base + out * ln * 0.75 + back * ln * 0.5 + Vector((0, 0, ln * 0.40))], 4)
            n = len(pts) - 1
            mb.add(nh.tube(pts, [0.014 * (1 - 0.85 * (i / n)) for i in range(n)] + [0.0], sides=5),
                   lambda co, nn, b=base, l=ln: nh.lerp(SPINE_BASE, SPINE, nh.smoothstep(0.0, 0.4 * l, (co - b).length)))
        # short marginal sclerites, a skirt all along the side
        for k in range(30):
            t = -0.9 + 1.82 * k / 29
            y = t * L
            x = s * outline(t) * 0.98
            base = Vector((x, y, 0.0))
            d = Vector((s, 0.35, -0.15)).normalized()
            mb.add(ec.spike(base, base + d * 0.07, r=0.008, sides=3), SCALE_DARK, smooth=False)
    return ec.centre(mb.to_object("Orthrozanclus", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Orthrozanclus")
