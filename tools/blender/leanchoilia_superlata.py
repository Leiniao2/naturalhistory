"""
Procedural Leanchoilia superlata (Burgess Shale "great-appendage" arthropod, ~5 cm).

After the 3D reconstruction of Haug et al. 2012 (BMC Evol Biol 12:162, fig. dorsal/front/
lateral) and Jun's restoration: a short head shield ending in a downturned rostrum, eleven
tergites arched like a roof whose broad pleurae droop steeply over the limbs and end in
short backward points; two pairs of small eyes under the shield; a lanceolate telson fringed with spines; a dense fringe of setose
exopod flaps hanging down and back below the body; and the signature great appendages -
a long peduncle reaching forward from under the head, an elbow, and three distal podomeres
each drawn out into a long whip-like flagellum (about as long as the body).
Reddish tan with darker tergite margins (colour inferred). Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Leanchoilia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.74, 0.46, 0.30)
SHELL_DARK = (0.48, 0.26, 0.15)
FLAP = (0.88, 0.66, 0.48)
APP = (0.66, 0.38, 0.24)
WHIP = (0.90, 0.74, 0.56)
EYE = (0.05, 0.03, 0.03)

NSEG = 11
Y_HEAD, Y0, Y1 = -0.44, -0.30, 0.30


def tw(t):
    """Half-width of tergite t (0 = first, 1 = eleventh): widest about a third back."""
    return 0.155 * (0.82 + 0.18 * math.sin(math.pi * min(1.0, t * 1.6))) * (1 - 0.62 * t ** 1.8)


def arch(y):
    """Dorsal midline height: highest over the front trunk, sloping down to the telson."""
    u = (y - Y_HEAD) / (0.5 - Y_HEAD)
    return 0.05 * math.sin(math.pi * min(1.0, max(0.0, u * 1.25))) - 0.02 * u


def build():
    mb = nh.MeshBuilder()
    seg = (Y1 - Y0) / NSEG
    # soft body core under the tergites, so the roof never shows daylight
    mb.add(ec.segmented_trunk(Y_HEAD + 0.05, Y1 + 0.02, NSEG, lambda t: 0.07 * (1 - 0.6 * t), flat=0.75,
                              sides=12, z_fn=lambda y: arch(y) - 0.045), APP)
    # head shield: a domed cap, its front drawn down into a short rostrum
    mb.add(ec.plate(Y_HEAD + 0.075, 0.125, 0.10, 0.05, z=arch(Y_HEAD + 0.07) + 0.01, segments=18, rings=9,
                    edge_droop=2.8), SHELL)
    mb.add(nh.tube([(0, Y_HEAD + 0.02, arch(Y_HEAD) + 0.04), (0, Y_HEAD - 0.03, arch(Y_HEAD) + 0.01),
                    (0, Y_HEAD - 0.05, arch(Y_HEAD) - 0.035)], [0.03, 0.016, 0.0], sides=8), SHELL)
    # eleven roof-like tergites with steeply drooping pleurae ending in backward points
    for i in range(NSEG):
        t = i / (NSEG - 1)
        y = Y0 + (i + 0.5) * seg
        w = tw(t)
        h = 0.042 * (1 - 0.3 * t)
        tg = ec.plate(0.0, w, seg * 1.3, h, segments=20, rings=8, edge_droop=3.4)
        # imbricate: rear edge raised so each tergite's front tucks under the one before
        nh.transform(tg, Matrix.Translation((0, y, arch(y) - 0.004 * i)) @ Matrix.Rotation(math.radians(13), 4, "X"))
        mb.add(tg,
               lambda co, n, w=w: nh.lerp(SHELL, SHELL_DARK, nh.smoothstep(0.55, 1.0, abs(co.x) / w)))
        for s in (-1, 1):
            base = Vector((s * w * 0.9, y + seg * 0.3, arch(y) + h - h * 3.4 * 0.81 - 0.01))
            tip = base + Vector((s * 0.03, 0.045 + 0.02 * t, -0.012))
            mb.add(ec.spike(base, tip, r=0.014, sides=5), SHELL_DARK)
    for s in (-1, 1):
        for i in range(NSEG):
            t = i / (NSEG - 1)
            y = Y0 + (i + 0.35) * seg
            w = tw(t)
            z = arch(y) - 0.07
            # setose exopod flap hanging down and back, parallel to the body side
            f = ec.paddle(0.21 * (1 - 0.35 * t), 0.03, n=12, taper=0.45, thickness=0.004, comb=1)
            nh.transform(f, Matrix.Rotation(math.radians(28), 4, "X") @ Matrix.Rotation(math.radians(64), 4, "Y"))
            ec.mirror(f, s)
            nh.transform(f, Matrix.Translation((s * w * 0.5, y, z)))
            mb.add(f, FLAP)
            # short jointed endopod
            r0 = Vector((s * 0.03, y, z + 0.01))
            ft = Vector((s * w * 0.5, y + 0.01, z - 0.08 * (1 - 0.3 * t)))
            mb.add(ec.jointed_leg([r0, r0.lerp(ft, 0.5) + Vector((s * 0.015, 0, 0.012)), ft], 0.008, 0.003,
                                  sides=5), APP)
        # two pairs of small eyes under the front corners of the head shield
        for ex, ey, ez in ((0.055, 0.035, -0.015), (0.075, 0.06, -0.03)):
            mb.add(nh.uv_ellipsoid((s * ex, Y_HEAD + ey, arch(Y_HEAD) + ez), (0.015, 0.017, 0.014),
                                   segments=10, rings=6), EYE)
        # great appendage: peduncle forward and a little down, elbow, distal part rising
        b = Vector((s * 0.035, Y_HEAD + 0.06, arch(Y_HEAD) - 0.06))
        p1 = b + Vector((s * 0.035, -0.09, -0.035))
        p2 = p1 + Vector((s * 0.01, -0.10, -0.005))
        p3 = p2 + Vector((s * 0.005, -0.025, 0.035))
        mb.add(nh.tube([b, p1, p2], [0.022, 0.019, 0.017], sides=8), APP)
        mb.add(nh.uv_ellipsoid(p2, (0.019, 0.019, 0.019), segments=8, rings=5), APP)
        mb.add(nh.tube([p2, p3], [0.016, 0.013], sides=8), APP)
        for j in range(3):
            root = p2.lerp(p3, 0.35 + 0.32 * j)
            yaw = s * math.radians(-10 + 16 * j)
            lift = math.radians(42 - 14 * j)
            L = 0.58 + 0.06 * j
            pts, rad = [root], [0.010]
            p = root
            for q in range(1, 9):
                u = q / 8
                pitch = lift * (1 - 2.0 * u)          # rising, then curving down and outward
                yy = yaw + s * math.radians(14) * u * u
                d = Vector((math.sin(yy) * math.cos(pitch), -math.cos(yy) * math.cos(pitch), math.sin(pitch)))
                p = p + d * (L / 8)
                pts.append(p.copy())
                rad.append(0.009 * (1 - u) + 0.0012)
            rad[-1] = 0.0
            mb.add(nh.tube(pts, rad, sides=5), WHIP)
    # lanceolate telson fringed with marginal spines, slightly upturned
    ty = Y1 + 0.005
    tz = arch(ty) - 0.01
    out = [(0, ty, 0), (0.035, ty + 0.03, 0), (0.042, ty + 0.08, 0), (0.028, ty + 0.15, 0), (0.0, ty + 0.21, 0),
           (-0.028, ty + 0.15, 0), (-0.042, ty + 0.08, 0), (-0.035, ty + 0.03, 0)]
    tel = nh.flat_panel(out, thickness=0.014)
    nh.transform(tel, Matrix.Translation((0, 0, tz)) @ Matrix.Rotation(math.radians(-6), 4, "X"))
    mb.add(tel, SHELL_DARK)
    for k in range(5):
        u = (k + 1) / 6
        yk = ty + 0.03 + 0.15 * u
        xk = 0.042 * math.sin(math.pi * (0.25 + 0.75 * u)) + 0.002
        for s in (-1, 1):
            b = Vector((s * xk, yk, tz + 0.01 * u))
            mb.add(ec.spike(b, b + Vector((s * 0.022, 0.02, 0.0)), r=0.004, sides=4), SHELL_DARK)
    return ec.centre(mb.to_object("Leanchoilia", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Leanchoilia")
