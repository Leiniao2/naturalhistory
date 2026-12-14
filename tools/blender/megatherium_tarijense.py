"""
Procedural Megatherium tarijense (Pleistocene ground sloth of Tarija, Bolivia) for
map colonies.

A smaller relative of M. americanum (subgenus Pseudomegatherium), described from the
Pleistocene deposits of the Tarija valley in southern Bolivia. Known from several
fairly complete skeletons (Field Museum; Museo Nacional de Paleontologia, Tarija);
Pujos & Salas (2004) and Brandoni et al. separate it from M. americanum mainly by its
much smaller size, shorter and less robust premaxillae, a shallower mandibular body,
a smaller deltopectoral crest of the humerus, a less twisted femur and a shorter,
stockier calcaneum. Model-iterate dossier: tools/dossiers/animals/megatherium_tarijense.md.

Like megatherium_americanum.py this uses the helpers of the shared recipe
(nh_megatherium.py) but builds its own trunk, head, hind legs and hands here:

- head carried at shoulder level on a thick neck, narrow skull, SHORT snout and a
  shallower lower jaw than M. americanum (only a modest ventral flange);
- pear-shaped trunk: narrow chest, barrel, broad pelvis (flaring ilia) as the highest,
  widest point, a little slimmer than M. americanum;
- hind legs one continuous massive column (no stacked thigh/knee/calf balls), long foot
  on its outer edge with a short stocky heel and the big curled claw of digit III;
- forelimbs a little longer and slimmer; the hand stands on its outer edge, a flattened
  paddle with knuckles and three claws folded inward (not a round fist);
- thick conical tail; dense fine coat, a cooler greyer brown (hair inferred).

Usage:
  blender --background --python tools/blender/megatherium_tarijense.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegatheriumTarijense.fbx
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
    name="MegatheriumTarijense",
    voxel=0.011, max_tris=18000,
    bulk=0.92, hip_w=1.02, fore_len=1.04, hind_thick=0.96,
    head_k=0.92, snout_len=0.95, tail_k=0.95, hair_len=0.85, claw_k=0.95,
    coat=(0.34, 0.27, 0.19), coat_tip=(0.54, 0.46, 0.34), underfur=(0.18, 0.14, 0.10),
    face=(0.26, 0.21, 0.16),
)

HEAD = Vector((0, -0.85, 0.75))


def head_c(s):
    return HEAD.copy()


def strand(co):
    """Fine, dense hair locks (long downward, thin across)."""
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
    # pelvis: flaring ilia make it much wider than the chest (egg-shaped, not lobed)
    b.add(oriented((0, 0.26, 0.69), (0.35 * k * w, 0.30, 0.28 * k), segments=28, rings=20), TAG_COAT)
    b.add(oriented((0, 0.44, 0.67), (0.30 * k * w, 0.21, 0.24 * k)), TAG_COAT)             # rump
    b.add(oriented((0, -0.02, 0.47), (0.20 * k, 0.36, 0.10)), TAG_COAT)                     # belly
    for sx in (-1, 1):
        b.add(oriented((sx * 0.20 * k, -0.02, 0.55), (0.06, 0.32, 0.12)), TAG_COAT)          # flank
        b.add(oriented((sx * 0.15 * k, -0.44, 0.69), (0.10, 0.14, 0.13)), TAG_COAT)          # shoulders
    h = head_c(s)
    b.add(smooth_tube([(0, -0.48, 0.70), (0, -0.62, 0.73), (0, h.y + 0.05, h.z + 0.01)],
                      [0.15 * k, 0.115, 0.08 * s.head_k], sides=18), TAG_COAT)                # thick neck


def head(b, s):
    """Narrow skull, short snout (short premaxillae), moderately deep lower jaw."""
    h, hk, sl = head_c(s), s.head_k, s.snout_len

    def p(x, y, z):
        return h + Vector((x, y * (sl if y < -0.06 else 1.0), z)) * hk

    b.add(oriented(p(0, 0, 0.015), (0.068 * hk, 0.11 * hk, 0.07 * hk), pitch=-6), TAG_COAT)  # cranium
    b.add(smooth_tube([p(0, -0.05, 0.02), p(0, -0.12, 0.005), p(0, -0.17, -0.018)],
                      [0.054 * hk, 0.044 * hk, 0.034 * hk], sides=16, scale_xy=(0.82, 1.0)), TAG_COAT)
    b.add(oriented(p(0, -0.185, -0.032), (0.030 * hk, 0.028 * hk, 0.028 * hk)), TAG_SKIN)  # upper lip
    # lower jaw: shallower than in M. americanum, a modest flange under the tooth row
    b.add(oriented(p(0, -0.07, -0.06), (0.05 * hk, 0.095 * hk, 0.058 * hk), pitch=4), TAG_COAT)
    b.add(oriented(p(0, -0.06, -0.095), (0.036 * hk, 0.05 * hk, 0.03 * hk)), TAG_COAT)    # jaw flange
    b.add(oriented(p(0, -0.155, -0.055), (0.025 * hk, 0.035 * hk, 0.018 * hk)), TAG_SKIN)  # lower lip
    for sx in (-1, 1):
        b.add(oriented(p(sx * 0.048, -0.02, -0.025), (0.034 * hk, 0.06 * hk, 0.042 * hk)), TAG_COAT)  # cheeks
        b.add(oriented(p(sx * 0.053, 0.06, 0.07), (0.018 * hk, 0.012 * hk, 0.022 * hk), roll=sx * 30),
              TAG_COAT)                                                                      # small ears


def fore_limb(b, out, s, sx):
    """Long arm; the hand is a flattened paddle standing on its outer edge, claws folded in."""
    L = s.fore_len
    st = STRIDE["lf" if sx < 0 else "rf"]
    x = sx * 0.19 * s.bulk
    sh = Vector((x, -0.42, 0.66))
    el = Vector((x * 1.2, -0.38, 0.62 - 0.27 * L))
    wr = Vector((x * 1.2, -0.47 + st, 0.11))
    b.add(smooth_tube([tuple(sh), tuple(el)], [0.10, 0.08], sides=16), TAG_COAT)            # upper arm
    b.add(oriented((x * 1.05, -0.40, 0.52), (0.09, 0.11, 0.16), roll=sx * 12), TAG_COAT)   # deltoid/triceps
    b.add(smooth_tube([tuple(el), tuple((el + wr) * 0.5 + Vector((0, -0.01, 0))), tuple(wr)],
                      [0.075, 0.064, 0.05], sides=16, scale_xy=(0.8, 1.0)), TAG_COAT)        # forearm
    b.add(oriented((x * 1.2, -0.40 + st * 0.4, 0.30), (0.06, 0.07, 0.10)), TAG_COAT)       # forearm muscles
    # hand: narrow across (it stands on edge), long fore-aft, tall; outer edge on the ground
    hc = Vector((wr.x + sx * 0.012, wr.y - 0.035, 0.062))
    b.add(smooth_tube([tuple(wr + Vector((0, 0, 0.03))), tuple(wr), tuple(hc + Vector((0, 0.02, 0.0)))],
                      [0.05, 0.05, 0.045], sides=14, scale_xy=(0.8, 1.0)), TAG_COAT)       # wrist into hand
    b.add(oriented(tuple(hc), (0.04, 0.085, 0.062), roll=sx * -10, pitch=-8), TAG_COAT)
    b.add(oriented((hc.x + sx * 0.012, hc.y + 0.01, 0.018), (0.024, 0.085, 0.018)), TAG_SKIN)  # outer pad
    # knuckles of digits II-IV curled under the inner side, then the claws
    ck = s.claw_k
    for i, (dy, ln, r) in enumerate(((-0.07, 0.15, 0.021), (-0.035, 0.18, 0.024), (0.0, 0.13, 0.019))):
        kn = Vector((hc.x - sx * 0.03, hc.y + dy - 0.02, 0.085 - i * 0.006))
        b.add(oriented(tuple(kn), (0.026, 0.03, 0.028)), TAG_COAT)
        base = kn + Vector((-sx * 0.01, -0.012, -0.004))
        out.append((claw(base, (-sx * 0.4, -0.8, -0.3), ln * ck, r * ck, 160, (1.0, 0.0, 0.0)), s))


def hind_limb(b, out, s, sx):
    """Short, massive column growing out of the flank; long foot on its outer edge."""
    t = s.hind_thick
    st = STRIDE["lh" if sx < 0 else "rh"]
    x = sx * 0.29 * s.bulk * s.hip_w
    hip = Vector((x * 0.80, 0.26, 0.66))
    knee = Vector((x * 0.95, 0.22 + st * 0.3, 0.36))
    ank = Vector((x * 0.98, 0.30 + st, 0.11))
    b.add(smooth_tube([tuple(hip), tuple(knee), tuple(ank)], [0.165 * t, 0.13 * t, 0.09 * t],
                      steps=6, sides=18, scale_xy=(0.85, 1.0)), TAG_COAT)
    b.add(oriented((x * 0.86, 0.27, 0.52), (0.125 * t, 0.19, 0.19 * t), pitch=-8), TAG_COAT)  # thigh mass
    # long foot on its outer edge; the heel (calcaneus) is short and stocky in this species
    fc = Vector((x * 1.0 + sx * 0.01, 0.22 + st, 0.05))
    b.add(oriented(tuple(fc), (0.07 * t, 0.16, 0.055), roll=sx * -14), TAG_COAT)
    b.add(oriented((fc.x, fc.y + 0.13, 0.07), (0.06 * t, 0.055, 0.065)), TAG_COAT)         # heel
    b.add(oriented((fc.x + sx * 0.03, fc.y + 0.02, 0.02), (0.035, 0.16, 0.02)), TAG_SKIN)  # outer sole
    ck = s.claw_k
    base = Vector((fc.x - sx * 0.03, fc.y - 0.12, 0.055))
    out.append((claw(base, (-sx * 0.35, -0.75, -0.3), 0.18 * ck, 0.025 * ck, 130, (0.0, 0.0, -sx * 1.0)), s))
    base = Vector((fc.x - sx * 0.005, fc.y - 0.14, 0.05))
    out.append((claw(base, (-sx * 0.1, -0.9, -0.3), 0.07 * ck, 0.012 * ck, 90, (sx * 1.0, 0.0, 0.0)), s))


def build():
    s = SPEC
    b = nh.MeshBuilder()
    claws = []
    torso(b, s)
    head(b, s)
    for sx in (-1, 1):
        fore_limb(b, claws, s, sx)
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
    nh.run(build, "MegatheriumTarijense", ground=(0.50, 0.48, 0.34),
           views=((35, 20), (-90, 6), (0, 8), (20, 60)))
