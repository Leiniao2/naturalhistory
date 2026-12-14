"""
Procedural Megatherium americanum (giant ground sloth, Pleistocene South America)
for map colonies.

The largest of the ground sloths, about 6 m long and as heavy as an elephant, from
the Pleistocene pampas and open country of South America. Uses the helpers of the
shared Megatherium recipe (nh_megatherium.py) but builds its own trunk, head and hind
legs here (model-iterate dossier tools/dossiers/animals/megatherium_americanum.md):

- the head is carried at shoulder level on a thick neck (as in the quadrupedal mounts
  and life restorations), not hung below the chest; the skull is narrow with a short
  snout, a prehensile upper lip and the very deep lower jaw with its ventral flange;
- the trunk is pear-shaped: narrow chest, deep barrel, and an enormous pelvis whose
  flaring ilia make the hips about twice as wide as the chest and the highest point;
- the hind legs are short, massive columns that grow out of the flanks (no separate
  thigh, knee and calf balls), standing on long feet turned onto their outer edges with
  a projecting heel and the big claw of digit III curled inward;
- the forelimbs are long; the hands walk on their outer edges with claws folded in;
- a thick conical tail; a dense, fine coat (hair is inferred) rather than coarse lumps.

Usage:
  blender --background --python tools/blender/megatherium_americanum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegatheriumAmericanum.fbx
Faces -Y, pivot on the ground. About 2 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_megatherium as meg  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

oriented, smooth_tube, claw = meg.oriented, meg.smooth_tube, meg.claw
TAG_COAT, TAG_SKIN = meg.TAG_COAT, meg.TAG_SKIN
STRIDE = meg.STRIDE

SPEC = meg.MegatheriumSpec(
    name="MegatheriumAmericanum",
    voxel=0.011, max_tris=20000,
    bulk=1.0, hip_w=1.06, fore_len=1.0, hind_thick=1.05,
    head_k=0.95, snout_len=1.1, tail_k=1.05, hair_len=0.8, claw_k=1.0,
    coat=(0.33, 0.23, 0.14), coat_tip=(0.50, 0.38, 0.24), underfur=(0.17, 0.11, 0.07),
    face=(0.24, 0.18, 0.12),
)

HEAD = Vector((0, -0.86, 0.76))


def head_c(s):
    return HEAD.copy()


def strand(co):
    """Finer, denser hair locks than the shared recipe (long downward, thin across)."""
    u = noise.noise(Vector((co.x * 120.0, co.y * 120.0, co.z * 9.0)))
    f = noise.noise(Vector((co.x * 260.0, co.y * 260.0, co.z * 22.0)))
    return max(0.0, min(1.0, 0.5 + 0.55 * u + 0.3 * f))


# the shared sculpt/paint/detail helpers look these up at call time
meg.head_c = head_c
meg.strand = strand


def torso(b, s):
    k, w = s.bulk, s.hip_w
    b.add(oriented((0, -0.42, 0.66), (0.19 * k, 0.24, 0.22 * k), pitch=-10), TAG_COAT)   # narrow chest
    b.add(oriented((0, -0.10, 0.65), (0.25 * k, 0.38, 0.27 * k), segments=28, rings=20), TAG_COAT)  # barrel
    # pelvis: the flaring ilia make it far wider than the chest (egg-shaped, not lobed)
    b.add(oriented((0, 0.26, 0.69), (0.37 * k * w, 0.30, 0.29 * k), segments=28, rings=20), TAG_COAT)
    b.add(oriented((0, 0.44, 0.67), (0.31 * k * w, 0.21, 0.25 * k)), TAG_COAT)             # rump
    b.add(oriented((0, -0.02, 0.46), (0.21 * k, 0.38, 0.10)), TAG_COAT)                     # belly
    for sx in (-1, 1):
        b.add(oriented((sx * 0.21 * k, -0.02, 0.54), (0.06, 0.32, 0.12)), TAG_COAT)          # flank
        b.add(oriented((sx * 0.15 * k, -0.44, 0.69), (0.10, 0.14, 0.13)), TAG_COAT)          # shoulders
    # thick neck rising forward so the head is carried at shoulder level
    h = head_c(s)
    b.add(smooth_tube([(0, -0.48, 0.70), (0, -0.62, 0.74), (0, h.y + 0.05, h.z + 0.01)],
                      [0.16 * k, 0.12, 0.085 * s.head_k], sides=18), TAG_COAT)


def head(b, s):
    """Narrow skull, short deep snout, prehensile upper lip, very deep lower jaw."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len

    def p(x, y, z):
        return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk

    b.add(oriented(p(0, 0, 0.015), (0.07 * hk, 0.11 * hk, 0.072 * hk), pitch=-6), TAG_COAT)  # cranium
    b.add(smooth_tube([p(0, -0.05, 0.02), p(0, -0.13, 0.005), p(0, -0.185, -0.02)],
                      [0.056 * hk, 0.046 * hk, 0.036 * hk], sides=16, scale_xy=(0.82, 1.0)), TAG_COAT)
    b.add(oriented(p(0, -0.20, -0.035), (0.032 * hk, 0.030 * hk, 0.030 * hk)), TAG_SKIN)  # upper lip
    # deep mandible: the ventral flange under the tooth row hangs well below the skull
    b.add(oriented(p(0, -0.07, -0.07), (0.052 * hk, 0.10 * hk, 0.07 * hk), pitch=4), TAG_COAT)
    b.add(oriented(p(0, -0.06, -0.115), (0.04 * hk, 0.06 * hk, 0.04 * hk)), TAG_COAT)    # jaw flange
    b.add(oriented(p(0, -0.165, -0.06), (0.026 * hk, 0.04 * hk, 0.02 * hk)), TAG_SKIN)   # lower lip
    for sx in (-1, 1):
        b.add(oriented(p(sx * 0.05, -0.02, -0.03), (0.035 * hk, 0.06 * hk, 0.045 * hk)), TAG_COAT)  # cheeks
        b.add(oriented(p(sx * 0.055, 0.06, 0.07), (0.018 * hk, 0.012 * hk, 0.022 * hk), roll=sx * 30),
              TAG_COAT)                                                                      # small ears


def hind_limb(b, out, s, sx):
    """Short, massive column growing out of the flank; long foot on its outer edge."""
    t = s.hind_thick
    st = STRIDE["lh" if sx < 0 else "rh"]
    x = sx * 0.29 * s.bulk * s.hip_w
    hip = Vector((x * 0.80, 0.26, 0.66))
    knee = Vector((x * 0.95, 0.22 + st * 0.3, 0.36))
    ank = Vector((x * 0.98, 0.30 + st, 0.11))
    # one continuous, broad thigh-to-shank column (flattened side to side like the real femur)
    b.add(smooth_tube([tuple(hip), tuple(knee), tuple(ank)], [0.17 * t, 0.135 * t, 0.095 * t],
                      steps=6, sides=18, scale_xy=(0.85, 1.0)), TAG_COAT)
    b.add(oriented((x * 0.86, 0.27, 0.52), (0.13 * t, 0.20, 0.20 * t), pitch=-8), TAG_COAT)  # thigh mass
    # long foot on its outer edge, with the heel (calcaneus) projecting behind the ankle
    fc = Vector((x * 1.0 + sx * 0.01, 0.22 + st, 0.05))
    b.add(oriented(tuple(fc), (0.07 * t, 0.17, 0.055), roll=sx * -14), TAG_COAT)
    b.add(oriented((fc.x, fc.y + 0.15, 0.07), (0.055 * t, 0.06, 0.06)), TAG_COAT)          # heel
    b.add(oriented((fc.x + sx * 0.03, fc.y + 0.02, 0.02), (0.035, 0.17, 0.02)), TAG_SKIN)  # outer sole
    ck = s.claw_k
    base = Vector((fc.x - sx * 0.03, fc.y - 0.13, 0.055))
    out.append((claw(base, (-sx * 0.35, -0.75, -0.3), 0.19 * ck, 0.026 * ck, 130, (0.0, 0.0, -sx * 1.0)), s))
    base = Vector((fc.x - sx * 0.005, fc.y - 0.15, 0.05))
    out.append((claw(base, (-sx * 0.1, -0.9, -0.3), 0.07 * ck, 0.012 * ck, 90, (sx * 1.0, 0.0, 0.0)), s))


def build():
    s = SPEC
    b = nh.MeshBuilder()
    claws = []
    torso(b, s)
    head(b, s)
    for sx in (-1, 1):
        meg.fore_limb(b, claws, s, sx)
        hind_limb(b, claws, s, sx)
    meg.tail(b, s)
    fused = b.fuse(voxel=s.voxel, smooth=6, smooth_factor=0.5)
    w = meg.skin_weight(fused)
    meg.shaggy(fused, w, s)
    fused = meg.decimate(fused, s.max_tris)
    meg.paint(fused, s)
    tree = BVHTree.FromBMesh(fused)
    extra = meg.details(tree, s)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for bm, c in extra:
        mb.add(bm, c)
    for bm, _s in claws:
        bm.verts.ensure_lookup_table()
        base = bm.verts[0].co.copy()
        mb.add(bm, meg.paint_claw(bm, s, base), alpha=nh.HORN_ALPHA)
    obj = mb.to_object(s.name, roughness=0.85)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "MegatheriumAmericanum", ground=(0.52, 0.48, 0.30),
           views=((35, 20), (-90, 6), (0, 8), (20, 60)))
