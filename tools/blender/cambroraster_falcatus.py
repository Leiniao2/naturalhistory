"""
Procedural Cambroraster falcatus (Burgess Shale hurdiid radiodont, up to ~30 cm).

After Moysiuk & Caron 2019 and the Commons restorations (Jun, @ni075): the head is covered
by a huge U-shaped (horseshoe) dorsal carapace, the H-element, about 0.8 as wide as long,
rounded in front, with nearly parallel sides ending behind in a pair of long, pointed
posterolateral processes; between them the rear margin has a rounded median lobe and two
notches in which the small eyes look out. In side view it is a helmet: a deep dome whose
margin drops below the body. A short trunk with about ten pairs of overlapping flaps, dorsal
setal blades and a small tail fan sticks out behind the median lobe. Under the front of the
shield a pair of short frontal appendages carry five long, inward-curving endites with dense
comb-like auxiliary spines (a rake). Brown carapace with a pale rim. Faces -Y, pivot at the
body centre (Swim).

Output: Assets/Resources/Models/Species/Cambroraster.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.44, 0.30, 0.18)
SHELL_HI = (0.56, 0.40, 0.25)
RIM = (0.80, 0.64, 0.44)
BODY = (0.58, 0.40, 0.26)
DARK = (0.30, 0.18, 0.10)
BELLY = (0.82, 0.66, 0.50)
FLAP = (0.66, 0.48, 0.32)
FLAP_EDGE = (0.84, 0.70, 0.52)
SPINE = (0.94, 0.86, 0.70)
EYE = (0.05, 0.04, 0.03)

W = 0.30          # carapace half-width
YF = -0.40        # front of the carapace
YC = -0.08        # where the front semicircle meets the parallel sides
RIM_Z = -0.07     # height of the carapace margin
H = 0.19          # dome height above the margin
T = 0.012         # shell thickness


def yback(x):
    """Rear margin of the carapace at x: median lobe, eye notches, long posterolateral prongs."""
    a = abs(x) / W
    return (0.16 + 0.08 * math.exp(-(a / 0.22) ** 2)
            + 0.19 * math.exp(-((a - 0.9) / 0.09) ** 2) - 0.03 * math.exp(-((a - 0.55) / 0.1) ** 2))


def yfront(x):
    a = min(abs(x) / W, 1.0)
    return YC - (YC - YF) * math.sqrt(max(0.0, 1 - a ** 2.2))


def shell_z(x, v):
    """Top of the carapace: highest a third of the way back, falling to the margin all round."""
    a = min(abs(x) / W, 1.0)
    across = max(0.0, 1 - a ** 2) ** 0.55
    along = math.sin(math.pi * min(v / 0.36, 1.0) * 0.5) ** 0.7 if v < 0.36 else 1 - 0.55 * ((v - 0.36) / 0.64) ** 1.6
    return RIM_Z + H * across * along


def carapace():
    bm = bmesh.new()
    nx, ny = 44, 26
    top, bot = [], []
    for i in range(nx + 1):
        x = -W + 2 * W * i / nx
        x = math.copysign(W * (abs(x) / W) ** 0.85, x)     # more columns near the sides
        y0, y1 = yfront(x), yback(x)
        ct, cb = [], []
        for j in range(ny + 1):
            v = j / ny
            y = y0 + (y1 - y0) * v
            z = shell_z(x, v)
            ct.append(bm.verts.new((x, y, z)))
            cb.append(bm.verts.new((x * 0.985, y, z - T - 0.01 * (1 - abs(x) / W))))
        top.append(ct)
        bot.append(cb)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    # close the margin
    ring = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + \
           [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        try:
            bm.faces.new((top[a[0]][a[1]], bot[a[0]][a[1]], bot[b[0]][b[1]], top[b[0]][b[1]]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def shell_col(co, n):
    a = min(abs(co.x) / W, 1.0)
    edge = max(nh.smoothstep(0.82, 1.0, a), nh.smoothstep(-0.05, 0.02, -(co.z - RIM_Z - 0.035)))
    c = nh.lerp(SHELL, SHELL_HI, nh.smoothstep(0.0, 0.12, co.z - RIM_Z) * 0.6)
    c = nh.lerp(c, RIM, edge * 0.8)
    return nh.lerp(nh.lerp(SHELL, BELLY, 0.3), c, nh.smoothstep(-0.3, 0.2, n.z))


def foil_flap(length, chord_w, thick, nu=5, nv=4, taper=0.7, sweep=0.0, droop=0.0):
    """Lobe-shaped flap, root at x = 0, airfoil section, rounded tip (see anomalocaris.py)."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(nu + 1):
        u = i / nu * 0.999
        c = chord_w * (taper + (1 - taper) * math.sin(math.pi * min(1.0, u * 1.25) * 0.5)) * max(0.0, 1 - u ** 2.2) ** 0.5
        rt, rb = [], []
        for j in range(nv + 1):
            s = j / nv
            x, y, z0 = u * length, (s - 0.4) * c + sweep * u * u, -droop * u * u
            h = thick * 2.6 * math.sqrt(s) * (1 - s) ** 1.1 * (1 - 0.7 * u) * 0.5
            if j in (0, nv):
                vv = bm.verts.new((x, y, z0))
                rt.append(vv)
                rb.append(vv)
            else:
                rt.append(bm.verts.new((x, y, z0 + h)))
                rb.append(bm.verts.new((x, y, z0 - h * 0.8)))
        top.append(rt)
        bot.append(rb)
    tipv = bm.verts.new((length, sweep, -droop))
    for i in range(nu):
        for j in range(nv):
            for g, flip in ((top, False), (bot, True)):
                q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                q = [vv for k, vv in enumerate(q) if vv not in q[:k]]
                if len(q) >= 3:
                    try:
                        bm.faces.new(list(reversed(q)) if flip else q)
                    except ValueError:
                        pass
    for j in range(nv):
        for g, flip in ((top, False), (bot, True)):
            tri = [g[nu][j], tipv, g[nu][j + 1]]
            if len(set(tri)) == 3:
                try:
                    bm.faces.new(list(reversed(tri)) if flip else tri)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def rake(mb, s):
    """Short frontal appendage under the shield front with five long inward-curving endites."""
    b = Vector((s * 0.07, YF + 0.12, RIM_Z + 0.03))
    pts = [b, b + Vector((s * 0.02, -0.04, -0.02)), b + Vector((s * 0.03, -0.09, -0.05)),
           b + Vector((s * 0.025, -0.13, -0.09)), b + Vector((s * 0.01, -0.155, -0.13)),
           b + Vector((-s * 0.005, -0.16, -0.16))]
    rad = [0.026, 0.024, 0.021, 0.017, 0.012, 0.0]
    mb.add(nh.tube(pts, rad, sides=10), lambda co, n: nh.lerp(DARK, BODY, nh.smoothstep(-0.3, 0.6, n.z)))
    for k in range(5):
        p = pts[min(k, 4)].lerp(pts[min(k + 1, 5)], 0.5)
        L = 0.15 - 0.012 * k
        d0 = Vector((-s * 0.75, 0.25, -0.62)).normalized()
        e = [p, p + d0 * L * 0.4 + Vector((0, 0, -0.01)), p + d0 * L * 0.75 + Vector((0, 0.02, -0.03)),
             p + d0 * L + Vector((0, 0.05, -0.02))]
        mb.add(nh.tube(e, [0.008, 0.006, 0.004, 0.0], sides=5), SPINE, smooth=False)
        for q in range(6):
            c = e[0].lerp(e[2], 0.15 + q * 0.15)
            mb.add(ec.spike(c, c + Vector((0, 0.035, -0.02)) * (1 - 0.06 * q), r=0.0022, sides=3), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    # trunk: head region under the shield, then a short tapering flapped trunk out the back
    Y0, Y1, SEG = 0.02, 0.62, 10
    seg = (Y1 - Y0) / SEG

    def wid(t):
        return 0.10 * (1 - 0.6 * t ** 1.2) + 0.012
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, wid, flat=0.6, sides=14, tip=0.015, pinch=0.9),
           ec.banded(BODY, DARK, BELLY, Y0, seg, amount=0.5))
    mb.add(nh.uv_ellipsoid((0, -0.15, -0.03), (0.13, 0.2, 0.07), segments=14, rings=8), BELLY)
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        ln = 0.15 * (1 - 0.55 * t) + 0.04
        for s in (-1, 1):
            f = foil_flap(ln, seg * 2.0, 0.014, sweep=0.03, droop=0.01)
            nh.transform(f, Matrix.Rotation(math.radians(20 + 18 * t), 4, "Z") @ Matrix.Rotation(math.radians(10), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * wid(t) * 0.8, y, -0.015)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.08, 0.2, abs(co.x))))
            if y > 0.2:
                b = foil_flap(ln * 0.3, 0.018, 0.005, nu=3, nv=3, sweep=0.03)
                nh.transform(b, Matrix.Rotation(math.radians(52), 4, "Z") @ Matrix.Rotation(math.radians(-30), 4, "Y"))
                ec.mirror(b, s)
                nh.transform(b, Matrix.Translation((s * wid(t) * 0.4, y, wid(t) * 0.4)))
                mb.add(b, FLAP)
    for s in (-1, 1):
        for k in range(2):
            b = foil_flap(0.11 - 0.015 * k, 0.04, 0.008, taper=0.45)
            nh.transform(b, Matrix.Rotation(math.radians(40 + 25 * k), 4, "Z") @ Matrix.Rotation(math.radians(-20), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.012, Y1 - 0.03 + 0.015 * k, 0.0)))
            mb.add(b, FLAP)

    mb.add(carapace(), shell_col)
    # small ventral P-elements and oral cone behind the rakes
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.07, YF + 0.2, RIM_Z + 0.0), (0.04, 0.09, 0.015), segments=10, rings=6), BODY)
    mb.add(nh.uv_ellipsoid((0, YF + 0.26, RIM_Z - 0.005), (0.045, 0.045, 0.012), segments=12, rings=5), RIM)

    for s in (-1, 1):
        rake(mb, s)
        # eyes peeking out of the rear notches, on short stalks
        x = s * 0.55 * W
        e0 = Vector((x * 0.85, yback(x) - 0.04, shell_z(x, 0.95) - 0.03))
        e1 = Vector((x, yback(x) + 0.015, shell_z(x, 0.95) - 0.005))
        mb.add(nh.tube([e0, e1], [0.016, 0.014], sides=8), BODY)
        mb.add(nh.uv_ellipsoid(e1 + Vector((s * 0.004, 0.012, 0.004)), (0.024, 0.03, 0.022), segments=12, rings=8), EYE)
    return ec.centre(mb.to_object("Cambroraster", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Cambroraster")
