"""
Procedural Basilosaurus cetoides (late Eocene, ~41-34 Ma, warm
seas over today's south-eastern USA) for map colonies.

A fully marine archaeocete whale 15-18 m long with a very long, slender, almost
eel-like body of elongated vertebrae, a comparatively small 1.5 m head with long
jaws full of large shearing teeth, small paddle flippers, tiny but complete hind
legs useless for walking, and probably a small tail fluke. Colour: dark grey
above, pale below (unknown). Built with nh_pal_whale.py (smooth profile, 32-sided body).
Dossier: tools/dossiers/animals/basilosaurus_cetoides.md.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/basilosaurus_cetoides.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BasilosaurusCetoides.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402
import nh_face_post as fp  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = w.Spec(
    name="BasilosaurusCetoides",
    length=2.6, flat=0.85, head_end=0.085, teeth=0, tooth_len=0.024,   # teeth: heterodont_teeth() below
    # skull ~1.5 m of 17-18 m (0.085), long narrow rostrum; trunk deepest at the thorax (depth
    # ~0.085 of length, Gidley 1913 skeleton / life restorations), then a very long, slowly
    # tapering lumbar-caudal body (eel-like elongated vertebrae) to a small fluke
    profile=((0.0, 0.010), (0.03, 0.026), (0.06, 0.045), (0.085, 0.068), (0.11, 0.080), (0.20, 0.104),
             (0.30, 0.110), (0.50, 0.100), (0.70, 0.080), (0.85, 0.055), (0.95, 0.030), (1.0, 0.018)),
    flipper=(0.14, 0.17, 0.05), hind=(0.58, 0.06, 0.015), fluke=0.11, sag=0.02,
    back=(0.20, 0.22, 0.24), belly=(0.70, 0.68, 0.64), pattern=0.15, eye_r=0.012,
    voxel=0.009, max_tris=16000, sides=32, rings=100, smooth_profile=True,
)

# Face (2026-12 face rework, nh_face_post), model units (pivot at the body centre). Archaeocete
# skull (mounts and skulls; restorations): a long narrow toothed rostrum whose top rises behind
# the slit-like nostrils (set back about a third of the way to the eyes) to a broad forehead;
# eyes high on the side of the skull under a supraorbital shelf, just above the back of the long
# gape; a deep lower jaw at the back; no external ears.
FACE = dict(
    drop=[((0.043, -1.113, 0.008), 0.03)],
    eye=dict(at=(0.045, -1.10, 0.03), out=(1, -0.1, 0.45), r=0.0075, sink=0.45, lid=0.2, brow=0.55, bulge=0.1,
             iris=(0.10, 0.08, 0.06), skin=(0.30, 0.31, 0.33)),
    sculpt=[((0.0, -1.10, 0.06), (0.04, 0.07, 0.03), 0.006, (0, 0, 1)),        # forehead
            ((0.022, -1.22, 0.004), (0.015, 0.06, 0.025), -0.003, (1, 0, 0)),   # narrow rostrum
            ((0.035, -1.10, -0.055), (0.03, 0.06, 0.025), 0.005, (0.3, 0, -1))],  # deep lower jaw
    nostrils=dict(at=(0.007, -1.19, 0.032), out=(0.3, -0.2, 1), r=0.0045, depth=0.9, world=True, shape=(0.45, 1.7, 0.5)),
    lip=dict(path=[(-1.30, -0.003), (-1.245, -0.012), (-1.17, -0.02), (-1.12, -0.028), (-1.085, -0.035)],
             width=0.0035, depth=0.0035, x_min=0.004, col=(0.10, 0.10, 0.11)),
)


def _lip_z(path, y):
    pts = sorted(path)
    if y <= pts[0][0]:
        return pts[0][1]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / max(y1 - y0, 1e-9)
    return pts[-1][1]


def heterodont_teeth(obj, path, n_front=3, n_cheek=5, size=0.016, span=(0.03, 0.92), lower=True,
                     colour=(0.90, 0.87, 0.78)):
    """Archaeocete teeth along the mouth line `path` [(y, z), ...] (tip -> corner), added to the
    finished object: n_front slender, spaced, slightly procumbent conical incisors and canines,
    then n_cheek broad-based triangular shearing cheek teeth getting larger toward the back
    (Basilosaurus / Dorudon skulls). Upper teeth hang from just above the lip line, lower teeth
    (staggered half a tooth back) rise from just below it, so they interlock. Other species'
    scripts (dorudon_atrox.py, ...) import this."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    col = fp._col_layer(bm)
    tree = BVHTree.FromBMesh(bm)
    ys = sorted(y for y, _z in path)
    y_tip, y_end = ys[0], ys[-1]
    n = n_front + n_cheek

    def at(f):
        return y_tip + (y_end - y_tip) * (span[0] + (span[1] - span[0]) * f)

    teeth = []
    for i in range(n):
        front = i < n_front
        f = (i / max(1, n_front)) * 0.42 if front else 0.42 + 0.58 * (i - n_front) / max(1, n_cheek - 1)
        for up in ((True, False) if lower else (True,)):
            ff = f if up else min(1.0, f + 0.5 / n)
            y = at(ff)
            z = _lip_z(path, y)
            k = (0.75 + 0.5 * ff) if not front else 1.0
            L = size * (1.15 if front else 0.85 * k) * (1.0 if up else 0.9)
            base_r = L * (0.22 if front else 0.48)
            for sx in (-1, 1):
                q = Vector((0.0, y, z + (0.0025 if up else -0.0025)))
                loc, nrm, _i, _d = tree.ray_cast(q + Vector((sx * 1.0, 0, 0)), Vector((-sx, 0, 0)))
                if loc is None:
                    continue
                root = loc - Vector((sx, 0, 0)) * L * 0.25
                dz = -1.0 if up else 1.0
                d = Vector((sx * 0.12, (-0.45 if front else -0.05), dz)).normalized()
                tip = root + d * L
                mid = root + d * L * 0.5 + Vector((0, 0.08 * L, 0))   # slightly recurved
                teeth.append(([root, mid, tip], [base_r, base_r * 0.55, 0.0]))
    for pts, rr in teeth:
        t = nh.tube([tuple(p) for p in pts], rr, sides=7)
        vmap = {v: bm.verts.new(v.co) for v in t.verts}
        for face in t.faces:
            try:
                nf = bm.faces.new([vmap[v] for v in face.verts])
            except ValueError:
                continue
            nf.smooth = True
            for l in nf.loops:
                l[col] = (*colour, 1.0)
        t.free()
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def teeth_hook(path, **kw):
    """Wrap nh.run (after fp.hook) so the built object gets heterodont_teeth(path, **kw)."""
    orig = nh.run

    def run(build, name, **rkw):
        return orig(lambda: heterodont_teeth(build(), path, **kw), name, **rkw)
    nh.run = run


if __name__ == "__main__":
    fp.hook(FACE)   # here, not at import: other scripts import heterodont_teeth from this file
    teeth_hook(FACE["lip"]["path"], n_front=3, n_cheek=5, size=0.016)
    w.main(SPEC)
