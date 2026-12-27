"""Procedural great barracuda (Sphyraena barracuda): a long, almost round torpedo body with a long
pointed head, the lower jaw jutting past the upper, a gape full of fangs, a big eye, two small
widely separated dorsal fins, the second over the anal fin, and a big forked tail with white tips.
Steel blue-grey back with about 20 dark oblique bars on the upper flank, silver sides with a few
scattered black blotches toward the tail, white belly.
Output: Assets/Resources/Models/Species/SphyraenaBarracuda.fbx (Swim: pivot at the body centre,
facing -Y)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_vg_fish as vg  # noqa: E402

BACK = (0.27, 0.34, 0.34)
BELLY = (0.90, 0.92, 0.93)
SILVER = (0.70, 0.75, 0.78)
BAR = (0.13, 0.17, 0.21)
BLOTCH = (0.07, 0.08, 0.09)
FIN = (0.26, 0.30, 0.33)
TIP = (0.93, 0.94, 0.94)


def paint(s, t, base, co):
    col = nh.lerp(SILVER, base, nh.smoothstep(-0.1, 0.5, t)) if t > -0.45 else base
    # dark oblique bars on the upper flank, from behind the head to the tail stalk
    if 0.22 < s < 0.82 and t > -0.05:
        q = (s + 0.05 * t) / 0.032
        f = q % 1.0
        if f < 0.42:
            col = nh.lerp(col, BAR, 0.95 * nh.smoothstep(0.0, 0.3, t))
    # scattered black blotches on the lower flank of the rear half
    if 0.50 < s < 0.84 and -0.75 < t < -0.05:
        if vg.blotch(co, 34.0, 3.0) > 0.68:
            col = BLOTCH
    return col


def extras(mb, c):
    # fangs along both jaws (white cones pointing in to the gape)
    for i in range(7):
        s = 0.018 + 0.012 * i
        y = s - 0.5
        z = -0.006 - 0.004 * i / 6
        x = c.sx(y, z) * 0.85
        h = 0.010 if i in (0, 3) else 0.006
        for sx in (1, -1):
            mb.add(nh.tube([(sx * x, y, z - 0.002), (sx * x, y, z + h)], [0.0025, 0.0], sides=4), (0.95, 0.95, 0.92))
            mb.add(nh.tube([(sx * x * 0.9, y + 0.006, z + 0.005), (sx * x * 0.9, y + 0.006, z - h * 0.7)], [0.002, 0.0],
                           sides=4), (0.95, 0.95, 0.92))
    # jutting lower jaw tip
    mb.add(nh.ellipsoid((0.0, -0.497, -0.010), (0.008, 0.016, 0.006), subdivisions=2), SILVER)


SPEC = dict(
    tail_s=0.84,
    top=[(0, -0.004), (0.03, 0.007), (0.08, 0.024), (0.14, 0.041), (0.22, 0.057), (0.35, 0.067), (0.5, 0.066),
         (0.65, 0.054), (0.76, 0.036), (0.84, 0.022)],
    bot=[(0, -0.012), (0.03, -0.020), (0.08, -0.031), (0.14, -0.042), (0.22, -0.054), (0.35, -0.062), (0.5, -0.060),
         (0.65, -0.048), (0.76, -0.030), (0.84, -0.020)],
    wid=[(0, 0.004), (0.04, 0.016), (0.10, 0.031), (0.2, 0.046), (0.35, 0.052), (0.5, 0.049), (0.68, 0.035),
         (0.84, 0.014)],
    ex=0.9, grad0=-0.3, grad1=0.5, stations=64, ring=28,
    col=dict(back=BACK, belly=BELLY, fin=FIN, iris=(0.80, 0.76, 0.55)),
    paint=paint,
    dorsals=[dict(a=0.36, b=0.43, h=0.055, peak=0.15, sweep=0.6, color=(FIN, (0.18, 0.20, 0.22))),
             dict(a=0.63, b=0.69, h=0.040, peak=0.2, sweep=0.6, color=(FIN, (0.18, 0.20, 0.22)))],
    anals=[dict(a=0.645, b=0.705, h=0.036, peak=0.2, sweep=0.6, color=(SILVER, FIN))],
    caudal=dict(kind="fork", reach=0.17, h=0.13, notch=0.62, pw=0.024, color=(FIN, (0.20, 0.23, 0.26))),
    pect=dict(s=0.215, z=0.35, len=0.06, wid=0.018, drop=0.25, out=0.35, color=((0.45, 0.50, 0.52), (0.32, 0.36, 0.38))),
    pelv=dict(s=0.40, z=0.08, len=0.045, wid=0.016, drop=0.3, out=0.3, color=(SILVER, FIN)),
    eye=(0.105, 0.016, 0.013, 0.95),
    mouth=[(0.012, -0.006), (0.05, -0.008), (0.09, -0.011), (0.115, -0.014)],
    extras=extras,
)


def build():
    obj = vg.build(SPEC, "SphyraenaBarracuda")
    # white tips on the tail lobes
    col = obj.data.color_attributes["Col"]
    ys = [v.co.y for v in obj.data.vertices]
    ymax = max(ys)
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            v = obj.data.vertices[obj.data.loops[li].vertex_index].co
            if v.y > ymax - 0.06 and abs(v.z) > 0.085:
                r, g, b, a = col.data[li].color
                col.data[li].color = (*TIP, a)
    return obj


if __name__ == "__main__":
    nh.run(build, "SphyraenaBarracuda", **vg.fish.PREVIEW)
