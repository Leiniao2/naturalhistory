"""
Shared helpers for the small-to-large primates built on nh_pal_quad (video-gap batch):
two base bodies (a lemur-like strepsirrhine after Darwinius, a monkey after Aegyptopithecus)
scaled to any size, plus optional painted tail rings / tail tip.

  spec = P.make("Strep"|"Monkey", name, f, **overrides)   # f scales every linear dimension
  P.run(spec, rings=(colA, colB, n), tip=col)
"""
import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

LINEAR = ("length", "shoulder", "hip", "width", "depth", "fore_r", "hind_r", "foot_r", "stride",
          "neck_len", "neck_r", "head_len", "tail_len", "tail_r", "tail_tuft", "voxel", "mane")

BASES = {
    # lemur-like: Darwinius masillae
    "Strep": dict(
        length=0.42, shoulder=0.45, hip=0.51, width=0.1, depth=0.11,
        fore_r=0.036, hind_r=0.054, shin=0.62, foot="hand", foot_r=0.034, toes=5, hock=0.15, stride=0.06,
        neck_len=0.1, neck_angle=32, neck_r=0.062,
        head_len=0.17, head_w=0.52, head_h=0.46, snout=0.52, snout_r=(0.24, 0.11), snout_tilt=14, jaw=0.8, jaw_r=0.18,
        ear=0.2, ear_shape="round", ear_angle=35, eye=0.14, eye_pos=(0.2, -0.5, 0.06), nose_col=(0.08, 0.06, 0.06),
        tail_len=1.0, tail_r=0.036, tail_bush=0.5, tail_angle=12, tail_curl=-45,
        coat=(0.47, 0.41, 0.35), back=(0.36, 0.31, 0.26), pale=(0.82, 0.78, 0.70), pale_amt=0.9,
        muzzle_col=(0.15, 0.12, 0.10),
        voxel=0.0085, max_tris=10000, ground=(0.32, 0.40, 0.24),
        face="primate", eye_style="set", eye_fwd=0.7, eye_sink=0.5, lid=0.15, iris=(0.5, 0.3, 0.06),
        orbit_rim=0.22, brow=0.35, brow_bar=True, nose_pad=0.8, nostrils=0.2, nostril_style="side",
        lip=0.006, lip_corner=0.1, face_res=1, ear_cup=0.6, ear_turn=30,
    ),
    # monkey: Aegyptopithecus zeuxis
    "Monkey": dict(
        length=0.5, shoulder=0.6, hip=0.6, width=0.12, depth=0.13,
        fore_r=0.04, hind_r=0.05, shin=0.7, foot="hand", foot_r=0.038, toes=5, hock=0.1, stride=0.07,
        neck_len=0.1, neck_angle=30, neck_r=0.075,
        head_len=0.19, head_w=0.56, head_h=0.52, snout=0.44, snout_r=(0.3, 0.19), snout_flat=1.2, snout_tilt=18, jaw=0.9, jaw_r=0.22,
        ear=0.2, ear_shape="primate", ear_angle=12, eye=0.105, eye_pos=(0.17, -0.5, 0.12), nose_col=None,
        face="primate", eye_style="set", eye_fwd=0.85, eye_sink=0.5, lid=0.18, iris=(0.22, 0.13, 0.06),
        orbit_rim=0.3, brow=0.6, brow_bar=True, nostrils=0.13, nostril_z=0.4, nostril_spread=0.55, lip=0.012, lip_r=0.035,
        lip_corner=0.2, face_col=(0.62, 0.42, 0.38), face_res=1,
        ear_cup=0.5, ear_turn=25, ear_pos=(0.48, 0.1, 0.12),
        tail_len=0.8, tail_r=0.032, tail_angle=-60, tail_curl=45,
        coat=(0.42, 0.38, 0.34), back=(0.30, 0.27, 0.24), pale=(0.66, 0.62, 0.56), pale_amt=0.6,
        voxel=0.0095, max_tris=10000, ground=(0.32, 0.40, 0.24),
    ),
}


def make(base, name, f=1.0, **over):
    kw = dict(BASES[base])
    kw.update(over)
    for k in LINEAR:
        if k in kw:
            kw[k] = kw[k] * f
    if "eye_pos" in kw and f != 1.0:
        pass  # head-local, already relative
    kw["max_tris"] = max(kw.get("max_tris", 10000), 9000)
    return q.Spec(name=name, **kw)


_ORIG = q.Painter.__call__


def run(spec, rings=None, tip=None, tail_from=0.08, **hooks):
    """rings = (colA, colB, n_rings) painted along the tail; tip = colour of the last 12% of the tail."""
    if rings or tip:
        def call(self, co, n):
            c = _ORIG(self, co, n)
            tp = self.tail_pts
            if not tp or len(tp) < 2:
                return c
            s = self.s
            best, bt = 1e9, 0.0
            m = len(tp) - 1
            for i in range(m):
                a, b = Vector(tp[i]), Vector(tp[i + 1])
                ab = b - a
                t = max(0.0, min(1.0, (Vector(co) - a).dot(ab) / max(ab.length_squared, 1e-9)))
                d = (Vector(co) - (a + ab * t)).length
                if d < best:
                    best, bt = d, (i + t) / m
            if best < s.tail_r * 1.7 + s.voxel and bt > tail_from:
                u = (bt - tail_from) / (1 - tail_from)
                if rings:
                    ca, cb, k = rings
                    c = ca if int(u * k) % 2 == 0 else cb
                if tip and bt > 0.88:
                    c = tip
            return c
        q.Painter.__call__ = call
    q.main(spec, **hooks)
