"""
Procedural Tulerpeton curtum for the map: a Late Devonian (Famennian, about 365 million
years ago) tetrapod from Andreyevka in the Tula region of Russia; about a metre long.

Known from a partial skeleton with well-preserved limbs: unlike the paddle-limbed
Acanthostega and Ichthyostega, its limbs were relatively slender and strong, with a sturdy
shoulder girdle, so it was probably better at moving on land. Both the hand and the foot
had six digits. It lived in a shallow coastal lagoon; here it is reconstructed with a
broad, flat skull and eyes on top, a low body and a long tail with a low fin fold.

Built with nh_car_tetrapod (six toes per foot, longer legs held higher than the
Carboniferous Pederpes) plus a low fin fold along the top and bottom of the tail.
Colours are unknown: grey-green with dark blotches and a pale belly.

Usage:
  blender --background --python tools/blender/tulerpeton_curtum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tulerpeton.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_car_tetrapod as tp  # noqa: E402

FIN = (0.30, 0.26, 0.17)
FIN_EDGE = (0.62, 0.56, 0.38)


def tail_fins(sp, spine):
    """Low fin folds above and below the tail, as thin strips."""
    out = []
    s0, s1 = spine.s_trunk + sp.tail_len * 0.15, spine.s_end * 0.995
    n = 24
    for sign, hmax in ((1, 0.036), (-1, 0.024)):
        bm = bmesh.new()
        col = bm.loops.layers.color.new("Col")
        base, edge = [], []
        for i in range(n):
            t = i / (n - 1)
            s = s0 + (s1 - s0) * t
            p = spine.at(s)
            rz = spine.rz(s)
            h = hmax * (min(1.0, t * 4.0) * (1.0 - t) ** 0.5) + 0.002
            z0 = p.z + sign * rz * 0.8
            base.append(Vector((p.x, p.y, z0)))
            edge.append(Vector((p.x, p.y + 0.006, z0 + sign * (rz * 0.2 + h))))
        th = 0.0025
        rows = []
        for pts in (base, edge):
            rows.append([(bm.verts.new(q + Vector((th, 0, 0))), bm.verts.new(q - Vector((th, 0, 0)))) for q in pts])
        for i in range(n - 1):
            for k, c in ((0, FIN), (1, FIN)):
                quad = [rows[0][i][k], rows[0][i + 1][k], rows[1][i + 1][k], rows[1][i][k]]
                f = bm.faces.new(quad if k == 0 else list(reversed(quad)))
                for lp in f.loops:
                    cc = FIN_EDGE if lp.vert in (rows[1][i][k], rows[1][i + 1][k]) else c
                    lp[col] = (cc[0], cc[1], cc[2], 1.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        out.append((bm, None))
    return out


# Proportions after the Bogdanov restoration (Commons "Tulerpeton12DB") and the
# Ichthyostega/Acanthostega-like body plan (Lebedev & Coates 1995): a stocky, round-bodied
# trunk (depth ~0.13 of the length, width ~0.15), a broad, flat, round-snouted head with
# eyes on top, short robust limbs with broad six-toed feet, and a deep tail with fin folds.
SPEC = tp.Spec(
    name="Tulerpeton",
    head_len=0.18, head_w=0.084, head_h=0.046, snout=0.62,
    neck_len=0.03, neck_r=0.078,
    trunk_len=0.42, trunk_r=0.090, trunk_h=0.84,
    tail_len=0.55, tail_r=0.052, tail_fin=1.7, tail_curve=0.12, body_z=0.098,
    leg_r=0.022, front=(0.072, 0.072), hind=(0.082, 0.076), foot=0.052, toes=6,
    back=(0.30, 0.29, 0.18), flank=(0.50, 0.48, 0.32), belly=(0.84, 0.78, 0.58),
    pattern="blotches", pattern_col=(0.10, 0.10, 0.06), pattern_scale=1.3,
    head_col=(0.33, 0.31, 0.20), iris=(0.80, 0.62, 0.18), eye_r=0.013, eye_at=0.55, eye_up=0.85,
    teeth=9, tooth_len=0.004, lateral_line=False,
    voxel=0.0055, max_tris=10000,
    extra=[tail_fins],
)

_rx0, _rz0 = tp.Spine.rx, tp.Spine.rz


def _barrel(self, s):
    """Trunk swells towards mid-body and narrows to the shoulders and hips, so the top
    view is a rounded spindle, not a parallel-sided tube (Tulerpeton only)."""
    p = self.sp
    u = (s - self.s_neck) / p.trunk_len
    if 0.0 < u < 1.0:
        return 1.0 + 0.16 * math.sin(math.pi * u) ** 1.5 - 0.05
    return 1.0


def _rx(self, s):
    return _rx0(self, s) * _barrel(self, s)


def _rz(self, s):
    return _rz0(self, s) * (1.0 + 0.6 * (_barrel(self, s) - 1.0))


if __name__ == "__main__":
    tp.Spine.rx, tp.Spine.rz = _rx, _rz  # local to this run
    tp.run(SPEC)
