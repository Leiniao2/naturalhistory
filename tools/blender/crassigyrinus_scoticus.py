"""
Procedural Crassigyrinus scoticus (Early Carboniferous of Scotland, an aquatic stem tetrapod about 2 m long) for map colonies (Swim style).

A big-headed, eel-like ambush predator: a large, low, broad skull (Porro et al. 2023 CT
reconstruction) with a long gape full of large fangs and big orbits, a long body, absurdly
tiny forelimbs, small hind limbs and a long, laterally compressed swimming tail edged with
low fin folds; dark olive with mottling and a paler belly.
Built with nh_car_tetrapod (head and tail shape swapped locally). Faces -Y, pivot at the body centre.

Proportions (tools/dossiers/animals/crassigyrinus_scoticus.md): skull ~0.17 L, broad U-shaped
snout from above (width at the back ~0.6 of skull length), depth ~0.35 of skull length at the
jaw joint; trunk ~0.4 L, tail ~0.4 L tapering evenly.

Usage:
  blender --background --python tools/blender/crassigyrinus_scoticus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Crassigyrinus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_car_tetrapod as tp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402


class Spine(tp.Spine):
    """Local head and tail shape: a low, broad, U-snouted skull flowing into the neck without a
    waist, and a tail that tapers evenly from a deep, compressed root."""

    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_w * (0.38 + 0.62 * math.sqrt(u))
        if s < p.head_len + p.neck_len:
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        if s > self.s_trunk:
            u = (s - self.s_trunk) / p.tail_len
            return max(p.tail_r * (1.0 - u) ** 1.15, 0.002)
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.9), 1.0)
            return p.head_h * (0.50 + 0.50 * u ** 0.8)
        if s > self.s_trunk:
            u = (s - self.s_trunk) / p.tail_len
            ratio = p.trunk_h + (p.tail_fin - p.trunk_h) * nh.smoothstep(0.0, 0.35, u)
            return self.rx(s) * ratio
        return super().rz(s)


tp.Spine = Spine


def fin_folds(sp, spine):
    """Low fleshy fin folds along the top and bottom of the compressed tail (lens-section)."""
    out = []
    FIN = (0.30, 0.30, 0.19)
    for up, h_max, a0 in ((1, 0.024, 0.10), (-1, 0.016, 0.38)):
        bm = bmesh.new()
        rows = []
        n = 56
        for i in range(n + 1):
            u = a0 + (0.995 - a0) * i / n
            s = spine.s_trunk + sp.tail_len * u
            q = spine.at(s)
            base = q + Vector((0, 0, up * spine.rz(s) * 0.7))
            h = h_max * nh.smoothstep(a0, a0 + 0.25, u) * (1.0 - nh.smoothstep(0.8, 1.0, u)) + 0.0015
            tip = base + Vector((0, 0.25 * h, up * (h + spine.rz(s) * 0.3)))
            mid = base.lerp(tip, 0.45)
            t = 0.007
            rows.append([bm.verts.new(base - Vector((t / 2, 0, 0))), bm.verts.new(mid - Vector((t * 0.32, 0, 0))),
                         bm.verts.new(tip - Vector((t * 0.08, 0, 0))), bm.verts.new(tip + Vector((t * 0.08, 0, 0))),
                         bm.verts.new(mid + Vector((t * 0.32, 0, 0))), bm.verts.new(base + Vector((t / 2, 0, 0)))])
        m = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for k in range(m):
                j = (k + 1) % m
                bm.faces.new([a[k], a[j], b[j], b[k]])
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        def col(co, n_, FIN=FIN):
            k = 0.85 + 0.3 * (0.5 + 0.5 * noise.noise(co * 30.0))
            return (FIN[0] * k, FIN[1] * k, FIN[2] * k)
        out.append((bm, col))
    return out


def gape(sp, spine):
    """Dark lip line of the long gape, from the snout to behind the orbit (jaw joint far back)."""
    out = []
    for sx in (-1, 1):
        pts = []
        for k in range(14):
            s = sp.head_len * (0.03 + 0.95 * k / 13)
            q = spine.at(s)
            z = q.z - spine.rz(s) * 0.28
            x = q.x + sx * spine.rx(s) * 0.97
            pts.append(Vector((x, q.y, z)))
        out.append((nh.tube(pts, [0.0035] * 13 + [0.002], sides=5), tp.LIP))
    return out


SPEC = tp.Spec(
    name="Crassigyrinus",
    head_len=0.22, head_w=0.076, head_h=0.058, snout=0.5,
    neck_len=0.05, neck_r=0.068,
    trunk_len=0.51, trunk_r=0.062, trunk_h=1.08,
    tail_len=0.54, tail_r=0.05, tail_fin=1.75, tail_curve=0.05,
    leg_r=0.010, front=(0.022, 0.018), hind=(0.05, 0.042), foot=0.024, swim=True,
    back=(0.22, 0.24, 0.16), flank=(0.36, 0.37, 0.24), belly=(0.74, 0.70, 0.52),
    pattern="blotches", pattern_col=(0.12, 0.13, 0.08),
    head_col=(0.26, 0.26, 0.18), eye_r=0.0125, eye_at=0.47, eye_up=0.62, teeth=13, tooth_len=0.012,
    lateral_line=True, voxel=0.0055, max_tris=10000,
    extra=[fin_folds, gape],
)

if __name__ == "__main__":
    tp.run(SPEC)
