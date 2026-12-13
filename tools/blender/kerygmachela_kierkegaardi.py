"""
Procedural Kerygmachela kierkegaardi (Sirius Passet gilled lobopodian, Cambrian Stage 3).

After Budd 1993/1998, Park et al. 2018 (Nature Comms, head and brain) and the Commons
restorations (Jun 2019 "without lobopods"; a second life restoration): a small narrow head
with slit-like sessile eyes on its sides and a median lobe; a pair of very long, slender
frontal appendages (about half the body length) reaching forward and outward, each ending
in a fan of long spines; a soft trunk of eleven segments, each with four small dorsal
tubercles; eleven pairs of very broad, rounded, overlapping swimming flaps (gill-like
wrinkling on their upper side) forming a wide lobed oval from above, widest at mid-trunk;
no walking legs (Lerosey-Aubril & Ortega-Hernandez 2022); a single long, stiff tail spine.
Ochre with paler flap margins. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Kerygmachela.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.70, 0.60, 0.44)
BODY_DARK = (0.48, 0.40, 0.28)
BELLY = (0.86, 0.78, 0.64)
FLAP = (0.76, 0.66, 0.48)
FLAP_EDGE = (0.56, 0.44, 0.30)
GILL = (0.80, 0.44, 0.36)
APP = (0.66, 0.50, 0.34)
SPINE = (0.92, 0.84, 0.66)
EYE = (0.06, 0.05, 0.05)

Y0, Y1, SEG = -0.30, 0.34, 11


def width(t):
    return 0.072 * (1 - 0.5 * t ** 1.5) + 0.01


def flap_len(t):
    return 0.13 + 0.14 * math.sin(math.pi * min(1.0, 0.15 + t * 0.85)) ** 0.8


def foil_flap(length, chord_w, thick, nu=6, nv=5, taper=0.7, sweep=0.0, droop=0.0):
    """Broad rounded flap, root at x = 0, airfoil section (see anomalocaris.py)."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(nu + 1):
        u = i / nu * 0.999
        c = chord_w * (taper + (1 - taper) * math.sin(math.pi * min(1.0, u * 1.25) * 0.5)) * max(0.0, 1 - u ** 1.9) ** 0.5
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


def flap_col(co, n):
    d = abs(co.x)
    wrinkle = 0.5 + 0.5 * math.sin(d * 140.0)
    c = nh.lerp(FLAP_EDGE, FLAP, nh.smoothstep(0.06, 0.14, d))
    c = nh.lerp(c, FLAP_EDGE, nh.smoothstep(0.24, 0.32, d) * 0.6)
    return nh.lerp(c, GILL, wrinkle * 0.25 * nh.smoothstep(0.0, 0.6, n.z))


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / SEG
    mb.add(ec.segmented_trunk(Y0, Y1, SEG, width, flat=0.6, sides=14, tip=0.012),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, seg, amount=0.5))
    # head: small and narrow, median lobe on top
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.06, 0.0), (0.055, 0.075, 0.042), segments=14, rings=8), BODY)
    mb.add(nh.uv_ellipsoid((0, Y0 - 0.1, 0.03), (0.02, 0.025, 0.014), segments=8, rings=5), BODY_DARK)
    for i in range(SEG):
        t = i / (SEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = width(t)
        for s in (-1, 1):
            f = foil_flap(flap_len(t), seg * 3.0, 0.012, sweep=0.03, droop=0.01, taper=0.85)
            nh.transform(f, Matrix.Rotation(math.radians(8 + 22 * t), 4, "Z") @ Matrix.Rotation(math.radians(6), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.8, y, -0.006)))
            mb.add(f, flap_col)
            # two dorsal tubercles per side on each segment
            for k in (0.3, 0.7):
                mb.add(nh.uv_ellipsoid((s * w * k, y, w * 0.55 * (1.05 - 0.4 * k)), (0.008, 0.009, 0.007),
                                       segments=6, rings=4), BODY_DARK)
    # single stiff tail spine, slightly upturned
    b = Vector((0, Y1 - 0.01, 0.0))
    mb.add(nh.tube([b, b + Vector((0, 0.18, 0.01)), b + Vector((0, 0.38, 0.035)), b + Vector((0, 0.58, 0.07))],
                   [0.013, 0.009, 0.005, 0.0], sides=6), BODY_DARK)
    # long frontal appendages reaching forward and out, a fan of long spines at the end
    for s in (-1, 1):
        b = Vector((s * 0.035, Y0 - 0.12, -0.005))
        pts = [b, b + Vector((s * 0.04, -0.09, 0.0)), b + Vector((s * 0.1, -0.19, 0.0)),
               b + Vector((s * 0.15, -0.29, -0.005)), b + Vector((s * 0.17, -0.37, -0.01))]
        mb.add(nh.tube(pts, [0.02, 0.017, 0.014, 0.011, 0.008], sides=8), APP)
        for q in range(5):
            p = pts[2].lerp(pts[4], q / 4)
            d = Vector((-s * (0.5 - 0.15 * q), -1.0, -0.05 + 0.02 * q)).normalized()
            L = 0.07 + 0.03 * q
            mb.add(ec.spike(p, p + d * L, r=0.005, sides=4, mid=p + d * L * 0.5 + Vector((s * 0.008, 0, 0))), SPINE, smooth=False)
        # slit-like eyes on the sides of the head, just behind the appendage bases
        e = nh.uv_ellipsoid((s * 0.05, Y0 - 0.085, 0.012), (0.008, 0.024, 0.01), segments=10, rings=6)
        mb.add(e, EYE)
    return ec.centre(mb.to_object("Kerygmachela", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Kerygmachela")
