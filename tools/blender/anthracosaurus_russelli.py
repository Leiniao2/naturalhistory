"""
Procedural Anthracosaurus russelli (Late Carboniferous coal swamps of Scotland and England, a
large embolomere about 3 m long) for map colonies (Swim style): a big, deep, broad skull armed
with huge fangs, a long eel-like trunk on small legs and a tall, flattened swimming tail;
dark olive-brown with blackish blotches and a pale belly. Pivot at the body centre.
Built with nh_car_tetrapod. Faces -Y.

Usage:
  blender --background --python tools/blender/anthracosaurus_russelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Anthracosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_car_tetrapod as tp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

# Skull ~40 cm on a ~3 m animal (0.13 L), triangular from above (width at the back ~0.85 of
# its length, Anthracosaurus_Russelli.jpg skull roof), deep (depth ~0.45 of length at the jaw
# joint, as in Pholiderpeton), small dorsolateral orbits about mid-skull. The base kit's
# rounded salamander head is replaced locally by this wedge.


class Spine(tp.Spine):
    def rx(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.92), 1.0)
            return p.head_w * (0.2 + 0.8 * u)          # straight-sided triangle from above
        if s < p.head_len + p.neck_len:                # short step in to the neck behind the skull table
            u = (s - p.head_len) / p.neck_len
            return p.head_w + (p.neck_r - p.head_w) * u * u * (3 - 2 * u)
        return super().rx(s)

    def rz(self, s):
        p = self.sp
        if s < p.head_len:
            u = min(s / (p.head_len * 0.92), 1.0)
            return p.head_h * (0.42 + 0.58 * u ** 1.2)
        return super().rz(s)


tp.Spine = Spine


def fin_folds(sp, spine):
    """Low fleshy fin folds along the top and bottom of the deep swimming tail."""
    out = []
    FIN = (0.36, 0.35, 0.22)
    for up, h_max, a0 in ((1, 0.030, 0.12), (-1, 0.022, 0.35)):
        bm = bmesh.new()
        rows = []
        n = 50
        for i in range(n + 1):
            u = a0 + (0.995 - a0) * i / n
            s = spine.s_trunk + sp.tail_len * u
            q = spine.at(s)
            base = q + Vector((0, 0, up * spine.rz(s) * 0.75))
            h = h_max * nh.smoothstep(a0, a0 + 0.25, u) * (1.0 - nh.smoothstep(0.85, 1.0, u)) + 0.002
            tip = base + Vector((0, 0.3 * h, up * (h + spine.rz(s) * 0.25)))
            t = 0.006
            rows.append([bm.verts.new(base - Vector((t / 2, 0, 0))), bm.verts.new(tip - Vector((t * 0.12, 0, 0))),
                         bm.verts.new(tip + Vector((t * 0.12, 0, 0))), bm.verts.new(base + Vector((t / 2, 0, 0)))])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                j = (k + 1) % 4
                bm.faces.new([a[k], a[j], b[j], b[k]])
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

        def col(co, n_, FIN=FIN):
            k = 0.85 + 0.3 * (0.5 + 0.5 * noise.noise(co * 30.0))
            return (FIN[0] * k, FIN[1] * k, FIN[2] * k)
        out.append((bm, col))
    return out


SPEC = tp.Spec(
    name="Anthracosaurus",
    head_len=0.19, head_w=0.088, head_h=0.05, snout=0.3,
    neck_len=0.05, neck_r=0.066,
    trunk_len=0.58, trunk_r=0.060, trunk_h=1.12,
    tail_len=0.62, tail_r=0.034, tail_fin=1.7, tail_curve=0.0,
    leg_r=0.012, front=(0.04, 0.034), hind=(0.05, 0.042), foot=0.03, swim=True,
    back=(0.30, 0.31, 0.19), flank=(0.48, 0.46, 0.30), belly=(0.72, 0.66, 0.48),
    pattern="blotches", pattern_col=(0.14, 0.14, 0.08),
    head_col=(0.34, 0.32, 0.20), iris=(0.85, 0.60, 0.12), eye_r=0.010, eye_at=0.56, eye_up=0.62,
    teeth=11, tooth_len=0.013,
    lateral_line=True, voxel=0.0085, max_tris=None,
    extra=[fin_folds],
)

if __name__ == "__main__":
    tp.run(SPEC)
