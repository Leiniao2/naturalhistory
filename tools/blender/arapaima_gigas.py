"""Procedural arapaima (Arapaima gigas), the giant air-breathing bonytongue of the Amazon: a long,
almost cylindrical body covered in very large, thick scales, a broad flat-topped bony head with a
small eye and an upturned mouth, and the dorsal and anal fins set far back, long, low and opposite
each other, so that with the rounded tail they make one broad paddle. Grey-olive in front, the
scales of the rear half edged with red (red increasing toward the tail: "pirarucu" means red
fish), red-margined dark tail and rear fins, pale grey belly.
Output: Assets/Resources/Models/Species/ArapaimaGigas.fbx"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tl_fresh_fish as ff  # noqa: E402

BACK = (0.25, 0.27, 0.21)
FLANK = (0.46, 0.47, 0.40)
BELLY = (0.74, 0.72, 0.64)
RED = (0.62, 0.11, 0.05)
FIN = (0.14, 0.13, 0.11)
SC = 0.034   # scale size: big scales


def scale_edge(co):
    """0..1: how close a point is to the trailing (rear) rim of its scale."""
    w = co.z / (SC * 0.8)
    row = math.floor(w)
    u = co.y / SC + 0.5 * row
    fu = u - math.floor(u)
    fw = w - row
    rim = nh.smoothstep(0.55, 0.85, fu + 0.35 * (2 * fw - 1) ** 2)
    return rim


def paint(s, t, base, co):
    c = nh.lerp(BELLY, FLANK, nh.smoothstep(-0.7, -0.25, t))
    c = nh.lerp(c, BACK, nh.smoothstep(0.1, 0.8, t))
    if s > 0.17:
        rim = scale_edge(co)
        c = nh.lerp(c, tuple(x * 0.7 for x in c), 0.35 * rim)          # dark scale rims in front
        red = nh.smoothstep(0.34, 0.80, s) * (1.0 - 0.35 * nh.smoothstep(0.5, 0.95, t))
        c = nh.lerp(c, RED, red * (0.35 + 0.6 * rim))
    else:   # bony head with darker pits
        c = nh.lerp(c, tuple(x * 0.75 for x in c), 0.5 + 0.5 * ff.mottle(co, 90.0))
    return c


def red_margin(u, v, co):
    return nh.lerp(FIN, RED, nh.smoothstep(0.55, 0.95, v))


SPEC = dict(
    tail_s=0.89,
    stations=80,
    ring=28,
    # flat-topped broad head; superior mouth; body nearly cylindrical, deepest near the tail fins
    top=[(0, 0.006), (0.03, 0.020), (0.08, 0.034), (0.16, 0.046), (0.30, 0.058), (0.50, 0.064), (0.65, 0.062),
         (0.78, 0.054), (0.86, 0.044), (0.89, 0.040)],
    bot=[(0, -0.004), (0.03, -0.026), (0.08, -0.044), (0.16, -0.056), (0.30, -0.064), (0.50, -0.066),
         (0.65, -0.062), (0.78, -0.052), (0.86, -0.042), (0.89, -0.038)],
    wid=[(0, 0.014), (0.03, 0.034), (0.08, 0.048), (0.16, 0.056), (0.30, 0.062), (0.50, 0.058), (0.65, 0.050),
         (0.78, 0.036), (0.86, 0.026), (0.89, 0.022)],
    ex=0.8,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.75, 0.60, 0.25)),
    paint=paint,
    dorsals=[dict(a=0.58, b=0.885, h=0.050, prof="flat", sweep=0.6, color=(FIN, RED))],
    anals=[dict(a=0.61, b=0.885, h=0.046, prof="flat", sweep=0.6, color=(FIN, RED))],
    caudal=dict(kind="round", reach=0.13, h=0.085, pw=0.040, color=(FIN, RED)),
    pect=dict(s=0.20, z=0.20, len=0.070, wid=0.024, drop=0.3, out=0.5, color=(FIN, (0.30, 0.20, 0.15))),
    pelv=dict(s=0.47, z=0.08, len=0.050, wid=0.02, drop=0.35, out=0.35, color=(FIN, (0.30, 0.20, 0.15))),
    eye=(0.070, 0.012, 0.0095, 0.94),
    mouth=[(0.002, 0.004), (0.025, -0.004), (0.050, -0.010)],
)


def extras(mb, c):
    for sx in (1, -1):
        # gill cover: a large bony plate edge
        pts = [(sx * c.sx(-0.355, z) * 1.01, -0.355 + 0.02 * (1 - (z / 0.05) ** 2), z) for z in (0.04, 0.015, -0.015, -0.045)]
        ff.filament(mb, pts, 0.003, 0.003, (0.10, 0.11, 0.09), sides=4)


SPEC["extras"] = extras

if __name__ == "__main__":
    ff.run(SPEC, "ArapaimaGigas")
