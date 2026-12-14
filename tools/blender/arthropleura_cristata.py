"""
Procedural Arthropleura cristata (a smaller Carboniferous Arthropleura, ~0.3-0.5 m) for map colonies.

Same body plan as A. armata (arthropleura_armata.py, after Lhéritier et al. 2024):
a half-moon collum shield and a long run of chevron tergites whose paranota close
into one scalloped shield, two pairs of jointed, beaded legs per ring arching out
under the paranota, and a small flattened head in front of the collum with
slender 7-article antennae and stalked eyes. Uses armata's build(); its tergite
function is wrapped only while this script builds (adding the crests), so the
A. armata model is unaffected. As the
name suggests it is modelled as the crested form: each tergite carries a sharp
transverse crest across its hind half plus a pair of longitudinal keels, so a
double dorsal ridge runs down the body, instead of A. armata's rows of nodes.
It is also proportionally a little narrower, with a higher axial ridge and
slightly fewer rings, and coloured a warmer reddish brown with pale crests.
A. cristata is known only from fragments, so these differences are plausible
rather than exact. Lighter than A. armata (fewer grid rows, three-sided legs).
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/arthropleura_cristata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArthropleuraCristata.fbx
"""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_arthropleura as ap  # noqa: E402
import arthropleura_armata as aa  # noqa: E402
import bmesh  # noqa: E402
import math  # noqa: E402

SPEC = ap.Spec(
    name="ArthropleuraCristata",
    segments=26,
    length=1.7,
    half_width=0.17,
    dome=0.060,
    axial=0.46,
    lobe_sweep=1.0,
    cols=12,
    rows=4,
    nodes=0,
    crest=0.013,
    keels=0.014,
    leg_sides=4,
    leg_reach=0.045,
    clearance=0.042,
    paranota_droop=0.020,
    antenna=0.10,
    bend=0.08,
    axis_col=(0.36, 0.15, 0.08),
    para_col=(0.50, 0.25, 0.12),
    edge_col=(0.70, 0.46, 0.26),
    groove_col=(0.24, 0.12, 0.06),
    crest_col=(0.64, 0.38, 0.18),
    leg_col=(0.52, 0.30, 0.16),
    leg_tip_col=(0.30, 0.16, 0.08),
)


def _crested(tergite):
    """Wrap armata's tergite: add a transverse crest across the hind half rising into paired
    keel peaks (as nh_arthropleura's crested form), merged into the plate, painted crest_col."""
    def t(s, y0, L, W, H, front_low=0.82, collum=False):
        res = tergite(s, y0, L, W, H, front_low, collum)
        if collum or not s.crest:
            return res
        bm, color, height, front, back = res
        pts, radii = [], []
        for k in range(9):
            u = -0.62 + 1.24 * k / 8
            v = 0.66
            py = front(u) + (back(u) - front(u)) * v
            peak = s.keels * math.exp(-((abs(u) - s.axial * 0.55) / 0.12) ** 2)
            pts.append(Vector((u * W, py, height(u, v) + peak * 0.6 - 0.003)))
            radii.append(s.crest * (W / s.half_width) * (0.55 + 0.45 * (1.0 - abs(u) / 0.62)) + peak * 0.5)
        radii[0] = radii[-1] = 0.0
        crest = nh.tube(pts, radii, sides=6, scale_xy=(0.45, 1.0))
        me = bmesh.new()
        for src in (bm, crest):
            m = {v: me.verts.new(v.co) for v in src.verts}
            for f in src.faces:
                me.faces.new([m[v] for v in f.verts])
        cy = [(p.y, p.z) for p in pts]

        def col(co, n):
            c = color(co, n)
            v = (co.y - front(co.x / W)) / max(back(co.x / W) - front(co.x / W), 1e-4)
            u = co.x / W
            if abs(u) < 0.62 and abs(v - 0.66) < 0.12 and co.z > height(u, v) + 0.002:
                return s.crest_col
            return c
        return me, col, height, front, back
    return t


def build():
    old = aa.tergite
    aa.tergite = _crested(old)
    try:
        return aa.build(SPEC)
    finally:
        aa.tergite = old


if __name__ == "__main__":
    nh.run(build, "ArthropleuraCristata", ground=(0.24, 0.22, 0.14),
           views=((35, 30), (0, 75), (-90, 10)))
