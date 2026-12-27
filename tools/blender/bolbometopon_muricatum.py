"""Procedural green humphead parrotfish (Bolbometopon muricatum), the largest parrotfish (up to
1.3 m): a deep, heavy oblong body of big scales, a steep forehead swelling into a bulbous hump
that overhangs the snout, and the bare beak of fused teeth (pale green-white) it uses to bite off
live coral. Long low continuous dorsal fin, anal fin under its rear half, a broad tail with
pointed lobes. Dull olive to blue-green all over; the front of the hump and the face pale
yellow-green to pinkish.
Output: Assets/Resources/Models/Species/BolbometoponMuricatum.fbx (Swim: pivot at the body
centre, facing -Y)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_reef_fish as rf  # noqa: E402

BACK = (0.21, 0.37, 0.34)
BELLY = (0.38, 0.52, 0.45)
FACE = (0.72, 0.76, 0.52)
PINK = (0.78, 0.58, 0.52)
FIN = (0.14, 0.26, 0.24)
BEAK = (0.84, 0.88, 0.74)


def paint(s, t, base, co):
    col = base
    # scale rows: a slightly darker edge to each big scale
    if s > 0.16 and s < 0.85:
        u = (s / 0.045) % 1.0
        v = ((t + 1.0) / 0.22 + (int(s / 0.045) % 2) * 0.5) % 1.0
        if u > 0.80 and v > 0.55:
            col = nh.lerp(col, (0.12, 0.22, 0.20), 0.35)
    # pale face and hump front, pinkish round the mouth
    k = 1.0 - nh.smoothstep(0.08, 0.20, s)
    col = nh.lerp(col, FACE, 0.85 * k)
    if s < 0.08 and t < 0.0:
        col = nh.lerp(col, PINK, 0.6 * (1.0 - s / 0.08))
    return col


def hump_col(co, _n):
    k = nh.smoothstep(-0.33, -0.50, co.y)
    return nh.lerp(BACK, FACE, 0.85 * k)


def extras(mb, c):
    # beak: upper and lower plates of fused teeth, bare and pale
    mb.add(nh.ellipsoid((0.0, -0.488, -0.045), (0.034, 0.022, 0.020), subdivisions=2), BEAK, alpha=nh.HORN_ALPHA)
    mb.add(nh.ellipsoid((0.0, -0.482, -0.078), (0.030, 0.020, 0.017), subdivisions=2), BEAK, alpha=nh.HORN_ALPHA)
    mb.add(nh.ellipsoid((0.0, -0.488, -0.062), (0.031, 0.020, 0.004), subdivisions=1), (0.20, 0.12, 0.10))


SPEC = dict(
    tail_s=0.85,
    top=[(0, -0.040), (0.03, 0.045), (0.07, 0.125), (0.12, 0.170), (0.18, 0.186), (0.30, 0.190), (0.45, 0.175),
         (0.60, 0.140), (0.72, 0.095), (0.80, 0.065), (0.85, 0.055)],
    bot=[(0, -0.085), (0.04, -0.115), (0.10, -0.145), (0.20, -0.170), (0.32, -0.178), (0.48, -0.160),
         (0.62, -0.120), (0.74, -0.080), (0.82, -0.058), (0.85, -0.052)],
    wid=[(0, 0.030), (0.05, 0.060), (0.15, 0.085), (0.30, 0.092), (0.48, 0.082), (0.66, 0.055), (0.85, 0.022)],
    ex=0.8, grad0=-0.6, grad1=0.4, stations=56, ring=28,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.75, 0.65, 0.25)),
    paint=paint,
    dorsals=[dict(a=0.20, b=0.74, h=0.050, prof="flat", color=(FIN, (0.20, 0.35, 0.33)))],
    anals=[dict(a=0.52, b=0.76, h=0.055, prof="flat", color=(FIN, (0.20, 0.35, 0.33)))],
    caudal=dict(kind="lunate", reach=0.15, h=0.17, notch=0.30, pw=0.055, color=(FIN, (0.22, 0.38, 0.34))),
    pect=dict(s=0.24, z=0.45, len=0.10, wid=0.035, drop=0.25, out=0.35, color=(FIN, (0.25, 0.40, 0.36))),
    pelv=dict(s=0.30, z=0.06, len=0.07, wid=0.025, drop=0.4, out=0.25),
    eye=(0.135, 0.050, 0.016, 0.95),
    extras=extras,
    # the bulbous hump over the forehead, fused into the head
    lumps=[((0.0, -0.435, 0.070), (0.062, 0.070, 0.105), hump_col)],
    voxel=0.007, max_tris=7000,
)

if __name__ == "__main__":
    rf.run(SPEC, "BolbometoponMuricatum")
