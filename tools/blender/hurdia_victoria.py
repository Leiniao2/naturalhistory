"""
Procedural Hurdia victoria (Burgess Shale hurdiid radiodont, ~18-30 cm).

After the Commons restoration by Jun (@ni075, 2021) and Daley et al. 2009 / Moysiuk &
Caron 2022: the front of the animal is hidden in a deep, bulbous head carapace of three
sclerites - a narrow dorsal H-element that rises from the trunk and runs forward into a
pointed prow, and two large, rounded lateral P-elements that cover the sides of the head
like cheeks. Large stalked eyes look out of the notch behind them. Under the front a pair
of short frontal appendages (9 podomeres) curl down and back, each podomere with a long,
forward-curved endite carrying a comb of auxiliary spines; a ring-shaped oral cone sits
between them. The trunk is deep and robust, 9 segments with overlapping swimming flaps that
hang down along the lower sides, rows of dorsal setal blades (gills) along the back, and a
small fan of blades at the end. Dusky purple-brown with paler flap and plate margins.
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Hurdia.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.40, 0.26, 0.32)
SHELL_RIM = (0.66, 0.50, 0.56)
BODY = (0.50, 0.34, 0.40)
DARK = (0.28, 0.18, 0.24)
BELLY = (0.72, 0.58, 0.62)
FLAP = (0.56, 0.42, 0.50)
FLAP_EDGE = (0.78, 0.68, 0.74)
SPINE = (0.88, 0.80, 0.76)
EYE = (0.05, 0.04, 0.05)

Y0, Y1, SEG = -0.06, 0.56, 9      # trunk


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


def h_element():
    """Dorsal sclerite: a narrow, high-arched shield tapering forward into a pointed prow."""
    cy, ry = -0.30, 0.36
    bm = nh.uv_ellipsoid((0, 0, 0), (0.12, ry, 0.17), segments=28, rings=16)
    for v in bm.verts:
        u = max(0.0, -v.co.y / ry)          # 0 at the centre, 1 at the prow
        f = 1 - 0.85 * u ** 1.5
        v.co.x *= f
        v.co.z = v.co.z * f + 0.06 * u * u - 0.02 * u
        if v.co.z < 0:
            v.co.z *= 0.25
        w = max(0.0, v.co.y / ry)           # back end blends into the trunk
        v.co.z -= 0.05 * w * w
    nh.transform(bm, Matrix.Translation((0, cy, 0.05)))
    return bm


def p_element(s):
    """Lateral sclerite: a large, rounded, cheek-like plate covering the side of the head."""
    bm = nh.uv_ellipsoid((0, 0, 0), (0.09, 0.25, 0.19), segments=22, rings=14)
    for v in bm.verts:
        u = max(0.0, -v.co.y / 0.25)
        v.co.z *= 1 - 0.35 * u ** 2
        v.co.z += 0.03 * u
        if v.co.x * s < 0:
            v.co.x *= 0.3          # flat inner face, bulging outer cheek
        # the lower edge curls in under the head
        v.co.x -= s * 0.04 * max(0.0, -v.co.z / 0.19) ** 2
    nh.transform(bm, Matrix.Rotation(math.radians(-s * 8), 4, "Y"))
    nh.transform(bm, Matrix.Translation((s * 0.105, -0.24, -0.05)))
    return bm


def appendage(mb, s):
    """Short frontal appendage: 9 podomeres curling down and back, a long comb-fringed
    endite on each of the middle podomeres."""
    p = Vector((s * 0.045, -0.44, -0.17))
    pts, rad, segs = [p.copy()], [0.022], []
    for k in range(9):
        u = (k + 1) / 9
        a = math.radians(-35 - 175 * u ** 1.4)
        d = Vector((s * 0.06 * (1 - 2 * u), -math.cos(a), math.sin(a))).normalized()
        ln = 0.034 - 0.012 * u
        q = p + d * ln
        segs.append((p.lerp(q, 0.5), d, a, k))
        pts.append(q)
        rad.append(0.02 * (1 - 0.6 * u) + 0.004)
        p = q
    rad[-1] = 0.0
    mb.add(nh.tube(pts, rad, sides=8), lambda co, n: nh.lerp(DARK, BODY, nh.smoothstep(-0.3, 0.6, n.z)))
    for c, d, a, k in segs[1:8]:
        L = 0.085 * (1 - 0.35 * abs(k - 3.5) / 3.5)
        inner = Vector((0, -math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)))
        dd = (inner * 0.8 + d * 0.35 + Vector((-s * 0.25, 0, 0))).normalized()
        e = [c, c + dd * L * 0.5, c + dd * L * 0.9 + d * 0.012, c + dd * L + d * 0.025]
        mb.add(nh.tube(e, [0.0055, 0.0045, 0.003, 0.0], sides=5), SPINE, smooth=False)
        for q in range(5):
            b = e[0].lerp(e[2], 0.2 + q * 0.17)
            mb.add(ec.spike(b, b + (d * 0.8 + dd * 0.2).normalized() * L * 0.22, r=0.0018, sides=3), SPINE, smooth=False)


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG

    def wid(t):
        return 0.12 * (1 - 0.55 * t ** 1.3) + 0.02

    # deep, robust trunk (almost round in section)
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, wid, flat=0.95, sides=16, tip=0.02, pinch=0.9),
           ec.banded(BODY, DARK, BELLY, Y0, seg, amount=0.55))
    # head body inside the carapace
    mb.add(nh.uv_ellipsoid((0, -0.22, -0.05), (0.12, 0.24, 0.13), segments=14, rings=8), BELLY)

    mb.add(h_element(), lambda co, n: nh.lerp(SHELL, SHELL_RIM, nh.smoothstep(0.6, 0.95, abs(n.x)) * 0.6))
    for s in (-1, 1):
        mb.add(p_element(s), lambda co, n, s=s: nh.lerp(SHELL, SHELL_RIM, nh.smoothstep(-0.2, -0.6, n.z) * 0.7))

    # oral cone ring under the head
    mb.add(nh.uv_ellipsoid((0, -0.28, -0.19), (0.05, 0.05, 0.015), segments=14, rings=5),
           lambda co, n: nh.lerp(SPINE, DARK, nh.smoothstep(0.02, 0.045, Vector((co.x, co.y + 0.28, 0)).length)))

    # 3 small head flaps + 9 trunk flaps hanging down along the lower sides, dorsal setal blades
    flaps = [(-0.17, 0.07, 0.05), (-0.12, 0.08, 0.05), (-0.07, 0.09, 0.05)]
    for i in range(SEG):
        t = i / (SEG - 1)
        flaps.append((Y0 + (i + 0.5) * seg, 0.17 * (1 - 0.5 * t) + 0.04, seg * 1.9))
    for k, (y, ln, ch) in enumerate(flaps):
        t = max(0.0, (y - Y0) / (Y1 - Y0))
        w = wid(t) if y > Y0 else 0.12
        for s in (-1, 1):
            f = foil_flap(ln, ch, 0.014, sweep=0.03, droop=0.015)
            nh.transform(f, Matrix.Rotation(math.radians(22 + 14 * t), 4, "Z") @ Matrix.Rotation(math.radians(38), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.8, y, -w * 0.45)))
            mb.add(f, lambda co, n: nh.lerp(FLAP, FLAP_EDGE, nh.smoothstep(0.1, 0.26, abs(co.x))))
            if y > Y0:
                b = foil_flap(ln * 0.55, ch * 0.75, 0.008, nu=4, nv=3, sweep=0.03)
                nh.transform(b, Matrix.Rotation(math.radians(28), 4, "Z") @ Matrix.Rotation(math.radians(-48), 4, "Y"))
                ec.mirror(b, s)
                nh.transform(b, Matrix.Translation((s * w * 0.35, y, w * 0.8)))
                mb.add(b, lambda co, n: nh.lerp(BODY, FLAP_EDGE, 0.55))
    # small tail fan
    for s in (-1, 1):
        for k in range(2):
            b = foil_flap(0.09 - 0.015 * k, 0.04, 0.008, taper=0.45)
            nh.transform(b, Matrix.Rotation(math.radians(45 + 25 * k), 4, "Z") @ Matrix.Rotation(math.radians(-15), 4, "Y"))
            ec.mirror(b, s)
            nh.transform(b, Matrix.Translation((s * 0.015, Y1 - 0.02 + 0.015 * k, 0.0)))
            mb.add(b, FLAP)

    for s in (-1, 1):
        appendage(mb, s)
        # large eyes on short stalks in the notch behind the carapace
        e0 = Vector((s * 0.1, -0.03, 0.07))
        e1 = Vector((s * 0.19, -0.02, 0.1))
        mb.add(nh.tube([e0, e0.lerp(e1, 0.5) + Vector((0, 0, 0.01)), e1], [0.022, 0.019, 0.018], sides=8), BODY)
        c = e1 + Vector((s * 0.03, -0.005, 0.005))
        mb.add(nh.uv_ellipsoid(c, (0.045, 0.052, 0.05), segments=14, rings=10), EYE)
    return ec.centre(mb.to_object("Hurdia", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Hurdia")
