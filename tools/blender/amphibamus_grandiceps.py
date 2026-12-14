"""
Procedural Amphibamus grandiceps (Late Carboniferous, Moscovian, Mazon Creek of Illinois, a
small amphibamid temnospondyl about 12 cm long) for map colonies (Ground style).

A salamander-like little amphibian close to the ancestry of frogs and salamanders: a large,
broad, flat skull with a rounded parabolic snout, about as wide as long (the name means
"big head"), with huge orbits set high on the skull roof taking up most of its middle; a
short neck, a slim trunk of about 21 vertebrae, long slender sprawling legs with four
fingers and five toes, and a tail about as long as the trunk, slightly compressed (Moodie
1916 skeleton; Milner 1982; restoration "Amphibamus BW" by N. Tamura). Brown-olive with
darker blotches and a pale belly (colour inferred from living salamanders).

Built with nh_car_tetrapod; the skull/trunk shape, the four-fingered hands and the sunk eyes
are local overrides set only while this script runs. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/amphibamus_grandiceps.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Amphibamus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_tetrapod as tp  # noqa: E402
from mathutils import Vector  # noqa: E402

EYE_R = 0.028


class Spine(tp.Spine):
    """Broad rounded skull (plan width ~ skull length), low flat skull roof, short neck, slim
    egg-section trunk fullest at mid-length, tail round at the root and gently compressed."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.8), 1.0)
            w = p.head_w * (p.snout + (1.0 - p.snout) * u ** 0.75)
            tip = min(s / (p.head_len * 0.22), 1.0)             # round nose in plan view
            return w * math.sqrt(1.0 - (1.0 - tip) ** 2)
        if s < self.s_neck:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            u = (s - self.s_neck) / p.trunk_len
            r = p.trunk_r * (0.85 + 0.18 * math.sin(math.pi * min(max(u * 0.9 + 0.05, 0.0), 1.0)))
            if u < 0.12:
                r = p.neck_r + (r - p.neck_r) * (u / 0.12) ** 0.7
            if u > 0.85:
                r0 = p.trunk_r * (0.85 + 0.18 * math.sin(math.pi * 0.815))
                k = (u - 0.85) / 0.15
                r = r0 + (p.tail_r * 1.1 - r0) * k * k * (3 - 2 * k)
            return r
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return max(0.0015, p.tail_r * 1.1 * (1.0 - u) ** 1.2)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = s / p.head_len
            tip = min(s / (p.head_len * 0.16), 1.0)
            return p.head_h * (0.6 + 0.4 * u ** 0.8) * (0.75 + 0.25 * math.sqrt(1.0 - (1.0 - tip) ** 2))
        s1 = self.s_neck + p.trunk_len * 0.2
        if s < s1:
            u = (s - p.head_len) / (s1 - p.head_len)
            return p.head_h + (self.rx(s1) * p.trunk_h - p.head_h) * u * u * (3 - 2 * u)
        if s < self.s_trunk:
            return self.rx(s) * p.trunk_h
        u = min((s - self.s_trunk) / p.tail_len, 1.0)
        return self.rx(s) * (p.trunk_h + (p.tail_fin - p.trunk_h) * min(u * 2.0, 1.0))


_details = tp.details


def details(sp, spine, tree):
    """Four fingers on the hands (drop the outer front toe) and big eyes sunk into the
    orbits, looking up and out (the builder's eyes are skipped: eye_r is tiny)."""
    out = _details(sp, spine, tree)
    n = sp.toes
    drop = set()
    for leg in (0, 1):
        k = (n - 1) if leg == 1 else 0
        i = (leg * n + k) * 2
        drop.update((i, i + 1))
    out = [x for j, x in enumerate(out) if j not in drop]
    # drop the builder's tiny eye spheres (right after the toes)
    nt = (4 * n - 2) * 2
    out = out[:nt] + out[nt + 2:]
    s_eye = sp.head_len * 0.52
    p = spine.at(s_eye)
    for sx in (-1, 1):
        z = p.z + spine.rz(s_eye) * 0.55
        loc, nrm, _i, _d = tree.ray_cast(Vector((p.x + sx * 0.5, p.y, z)), Vector((-sx, 0, 0)))
        if loc is None:
            continue
        look = Vector((sx * 0.75, -0.2, 0.62)).normalized()
        c = loc - look * EYE_R * 0.5 + Vector((-sx * EYE_R * 0.25, 0, 0))

        def eye_col(co, n_, c=c, lk=look):
            k = (co - c).normalized().dot(lk)
            return tp.PUPIL if k > 0.80 else ((0.70, 0.56, 0.24) if k > 0.30 else (0.22, 0.17, 0.10))
        out.append((nh.ellipsoid(c, (EYE_R, EYE_R * 1.15, EYE_R * 0.9), subdivisions=3), eye_col))
    return out


tp.Spine = Spine
tp.details = details

SPEC = tp.Spec(
    name="Amphibamus",
    # whole ~0.97: skull 0.16 (width 1.1 x length), trunk 0.40, tail 0.40 (Moodie 1916 skeleton)
    head_len=0.16, head_w=0.10, head_h=0.028, snout=0.30,
    neck_len=0.022, neck_r=0.042,
    trunk_len=0.39, trunk_r=0.047, trunk_h=0.82,
    tail_len=0.40, tail_r=0.034, tail_fin=1.25, tail_curve=0.08,
    leg_r=0.011, front=(0.075, 0.07), hind=(0.085, 0.078), foot=0.05, toes=5,
    back=(0.30, 0.25, 0.15), flank=(0.46, 0.38, 0.24), belly=(0.82, 0.74, 0.54),
    pattern="blotches", pattern_col=(0.17, 0.12, 0.07), pattern_scale=0.7,
    head_col=(0.34, 0.28, 0.17), eye_r=0.0005, eye_at=0.52, eye_up=0.55, teeth=0,
    voxel=0.0042, max_tris=8000,
)

if __name__ == "__main__":
    tp.run(SPEC)
