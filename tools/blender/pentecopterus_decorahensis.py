"""
Procedural Pentecopterus decorahensis (Middle Ordovician, Darriwilian, about 467 million
years ago, megalograptid eurypterid from the Winneshiek Shale of Iowa; up to about
1.7 m long, the largest Ordovician eurypterid) for map colonies (Swim style).

Megalograptid plan (nh_ord_eurypterid.py): a broad, rather polygonal prosoma (the name
recalls the Greek penteconter warship), large crescent eyes; long front legs armed
with long spines (fewer and longer towards the tips); broad paddles; a long abdomen
tapering into a narrow postabdomen and a long spiky telson, without cercal blades in
the model.

model-iterate rebuild: proportions from the Lamsdell et al. 2015 reconstruction (prosoma 0.20,
preabdomen 0.32, postabdomen 0.25, xiphous telson 0.22 of body length); spiny legs II-IV
reach forward as a cage; rounded paddles; lanceolate telson. The overrides live in the
ForwardCage class below (also imported by the other megalograptid scripts).

Dark reddish-brown with paler segment margins (colour conjectural).

Usage:
  blender --background --python tools/blender/pentecopterus_decorahensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PentecopterusDecorahensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_eurypterid as eu  # noqa: E402


class ForwardCage(eu.Eury):
    """Megalograptid with the raptorial legs II-IV held forward as a cage (as in the
    Lamsdell et al. 2015 reconstructions), legs slightly lowered, rounded swimming
    paddles and a lanceolate (xiphous) telson. Extra spec knobs are read with getattr:
      leg_yaw   - angles of legs II-IV from straight forward (deg)
      leg_drop  - how far the leg tips hang below the body
      telson_blade - telson half-width at its widest (0 = old spike)
      leg_r     - thickness scale of legs II-IV (default 1)"""

    def jointed_spiny(self, mb, pts, radii, spines, spine_len, sx):
        s = self.s
        pts = [Vector(p) for p in pts]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ra, rb = radii[i], radii[i + 1]
            mb.add(nh.tube([a, a.lerp(b, 0.5), b], [ra, (ra + rb) * 0.55, rb], sides=8),
                   (s.leg, s.leg_dark)[i % 2])
            if rb > 0:
                mb.add(nh.uv_ellipsoid(b, (rb * 1.12,) * 3, segments=8, rings=5), s.under)
        # one pair of long movable spines on each podomere from the 3rd on, pointing
        # forward-inward (toward the prey cage) and a little down; longer distally
        n = len(pts) - 1
        for i in range(2, n):
            a, b = pts[i], pts[i + 1]
            d = (b - a).normalized()
            for k, side in ((0, -1), (1, 1)):
                p = a.lerp(b, 0.75)
                inward = Vector((-sx, 0, 0)) * (0.55 if side < 0 else 0.15)
                out = (d * 0.8 + inward + Vector((0, -0.25, -0.18 if side < 0 else 0.1))).normalized()
                L = spine_len * (0.65 + 0.35 * (i - 2) / max(1, n - 3))
                mb.add(nh.tube([p, p + out * L * 0.5, p + out * L], [0.009, 0.006, 0.0], sides=5), s.spine)

    def legs(self, mb):
        s = self.s
        yaws = getattr(s, "leg_yaw", (22, 42, 70))
        drop = getattr(s, "leg_drop", 0.06)
        ypro = s.y_front + (s.y_pro - s.y_front)
        bys = [s.y_front + (s.y_pro - s.y_front) * f for f in (0.30, 0.45, 0.60)]
        for sx in (-1, 1):
            for L, yaw, by in zip(s.legs, yaws, bys):
                a = math.radians(yaw)
                d = Vector((sx * math.sin(a), -math.cos(a), 0.0))
                fwd = Vector((sx * 0.15, -1.0, 0.0)).normalized()
                base = Vector((sx * 0.05, by, -0.03))
                p1 = base + d * L * 0.22 + Vector((0, 0, 0.02))
                p2 = base + d * L * 0.45 + Vector((0, 0, 0.01))
                p3 = p2 + (d * 0.6 + fwd * 0.4).normalized() * L * 0.22 + Vector((0, 0, -drop * 0.5))
                p4 = p3 + (d * 0.3 + fwd * 0.7).normalized() * L * 0.18 + Vector((0, 0, -drop * 0.4))
                p5 = p4 + (d * 0.2 + fwd * 0.8).normalized() * L * 0.13 + Vector((0, 0, -drop * 0.3))
                lr = getattr(s, "leg_r", 1.0)
                self.jointed_spiny(mb, [base, p1, p2, p3, p4, p5], [r * lr for r in (0.032, 0.029, 0.025, 0.021, 0.016, 0.008)],
                                   s.leg_spines, s.spine_len, sx)
            # appendage V: short, directed back-out
            a = math.radians(115)
            d = Vector((sx * math.sin(a), -math.cos(a), 0.0))
            base = Vector((sx * 0.07, ypro - 0.08, -0.03))
            self.jointed(mb, [base, base + d * s.leg_v * 0.5 + Vector((0, 0, 0.0)),
                              base + d * s.leg_v + Vector((0, 0, -0.05))], [0.026, 0.021, 0.006])
            # appendage VI: swimming leg with a rounded oval paddle
            base = Vector((sx * 0.09, ypro - 0.03, -0.025))
            p1 = base + Vector((sx * 0.10, 0.01, 0.0))
            p2 = p1 + Vector((sx * 0.09, 0.05, 0.005))
            self.jointed(mb, [base, p1, p2], [0.034, 0.030, 0.026])
            dd = Vector((sx * 0.75, 1.0, 0.0)).normalized()
            centre = p2 + dd * s.paddle * 0.9
            pad = nh.uv_ellipsoid((0, 0, 0), (s.paddle * 0.62, s.paddle, 0.014), segments=18, rings=8)
            nh.transform(pad, Vector((0, 1, 0)).rotation_difference(dd).to_matrix().to_4x4())
            nh.transform(pad, Matrix.Translation(centre))
            mb.add(pad, lambda co, n, c=centre: nh.lerp(s.leg, s.rim, 0.6 * nh.smoothstep(0.02, s.paddle, (co - c).length)))
            # small chelicerae
            mb.add(nh.tube([(sx * 0.03, s.y_front + 0.03, -0.015), (sx * 0.04, s.y_front - 0.03, -0.012),
                            (sx * 0.03, s.y_front - 0.05, -0.014)], [0.016, 0.012, 0.0], sides=6), s.leg_dark)

    def opisthosoma(self, mb):
        """As the builder's, but a flatter postabdomen (height ~0.5 of its half-width instead
        of 0.62, so it no longer reads as a barrel taller than the preabdomen)."""
        s = self.s
        seg = (s.y_pre - s.y_pro) / len(s.pre_w)
        prev = self.pro_half_width(s.y_pro - 0.01) * 0.98
        for i, wb in enumerate(s.pre_w):
            y0 = s.y_pro + seg * i - 0.025
            y1 = s.y_pro + seg * (i + 1)
            h = 0.07 - 0.005 * abs(i - 3)
            mb.add(eu.segment(y0, y1, prev * 0.95, wb, h * 0.9, h, 0.45, rings=5, sides=22), self.seg_color(y0, y1, i))
            prev = wb
        seg = (s.y_post - s.y_pre) / len(s.post_w)
        hp = h
        for i, wb in enumerate(s.post_w):
            y0 = s.y_pre + seg * i - 0.02
            y1 = s.y_pre + seg * (i + 1)
            hh = min(hp * 0.95, wb * 0.5)
            mb.add(eu.segment(y0, y1, prev * 0.88, wb, hp * 0.9, hh, 0.8, rings=4, sides=16),
                   self.seg_color(y0, y1, i + 7))
            prev, hp = wb, hh

    def telson(self, mb):
        s = self.s
        bw = getattr(s, "telson_blade", 0.0)
        if bw <= 0:
            return super().telson(mb)
        y0, y1 = s.y_post - 0.03, s.y_post + s.telson_len
        n = 12
        pts, radii = [], []
        for k in range(n + 1):
            t = k / n
            pts.append((0, y0 + (y1 - y0) * t, -0.01 * t))
            w = bw * (0.75 + 0.25 * math.sin(math.pi * min(1.0, t / 0.6) * 0.5)) * (1 - t ** 1.6) ** 0.7
            radii.append(max(w, 0.0))
        radii[0] = s.post_w[-1] * 0.85
        mb.add(nh.tube(pts, radii, sides=14, scale_xy=(1.0, 0.32)),
               lambda co, n_: nh.lerp(s.shell, s.shell_dark, 0.5 + 0.5 * nh.smoothstep(0.0, 0.02, abs(co.x) - 0.0)))


SPEC = eu.Spec(
    name="PentecopterusDecorahensis",
    y_front=-0.80, y_pro=-0.40, y_pre=0.23, y_post=0.72, telson_len=0.44,
    pro_w=0.21, pro_front=0.85, pro_corner=0.14, eye_x=0.13, eye_y=0.22,
    pre_w=(0.215, 0.235, 0.245, 0.24, 0.225, 0.20, 0.175),
    post_w=(0.15, 0.135, 0.12, 0.11, 0.10),
    legs=(0.62, 0.66, 0.60), leg_spines=4, spine_len=0.21, leg_v=0.22, paddle=0.13,
    cercal=0.0, telson_w=0.035,
    shell=(0.42, 0.17, 0.11), shell_dark=(0.24, 0.09, 0.06), rim=(0.76, 0.50, 0.32),
    leg=(0.55, 0.26, 0.15), leg_dark=(0.34, 0.14, 0.08), spine=(0.90, 0.74, 0.52),
)
SPEC.leg_yaw = (22, 42, 70)
SPEC.leg_drop = 0.07
SPEC.telson_blade = 0.075


def build():
    return ForwardCage(SPEC).build()


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
