"""
Procedural Osedax rubiplumus (a bone-eating worm, a living siboglinid that grows only on
the bones of dead whales on the deep sea floor; females a few centimetres long) for map
colonies (Fixed).

A small lawn of worms: each a short, pinkish, translucent trunk (in life rising from a whale
bone, its green 'roots' hidden inside, dissolving the bone) crowned with four bright red,
feathery palps. Only the worms are modelled (no bone): the trunks rise from the ground.
Fixed style: pivot on the seabed (z = 0).

Usage:
  blender --background --python tools/blender/osedax_rubiplumus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OsedaxRubiplumus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "OsedaxRubiplumus"
TRUNK = (0.92, 0.70, 0.66)
PALP = (0.86, 0.10, 0.12)
PALP_TIP = (0.98, 0.42, 0.38)
SHEATH = (0.80, 0.78, 0.72)


def feather_palp(mb, base, d, length, curl, rng):
    """A feathery palp: a tapered red axis densely fringed on both sides (and a little up/down)
    with fine pinnules, so it reads as a soft red feather, not a toothed stick."""
    d = d.normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(d).normalized()
    pts = [base + d * length * i / 5 + curl * (i / 5) ** 2 * length for i in range(6)]
    r = 0.0055
    mb.add(nh.tube(pts, [r, r * 0.9, r * 0.8, r * 0.65, r * 0.45, 0.0], sides=5),
           lambda co, n: nh.lerp(PALP, PALP_TIP, min(1.0, (Vector(co) - base).length / length)))
    n = 16
    for k in range(n):
        t = 0.12 + 0.85 * k / (n - 1)
        i = min(int(t * 5), 4)
        p = pts[i].lerp(pts[i + 1], t * 5 - i)
        pl = length * 0.26 * (1.15 - t * 0.75)
        for sg in (-1, 1):
            for tilt in (-0.35, 0.35):
                q = p + (side * sg + d * 0.45 + up * tilt).normalized() * pl
                mb.add(aw.spike(p, q, r=0.0018, sides=3), nh.lerp(PALP, PALP_TIP, t * 0.8), smooth=False)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    # a small lawn of worms, trunks rising from the ground (the whale bone they grow in is not
    # modelled: only the animals), leaning a little outward from the middle
    spots = []
    for i in range(12):
        x = rng.uniform(-0.26, 0.26)
        a = rng.uniform(-1.1, 1.1)
        n = Vector((0, 0.5 * math.sin(a), 1.0)).normalized()
        spots.append((Vector((x, 0.26 * math.sin(a), 0.0)), n))
    for base, n in spots:
        # trunk ~3.8 cm long and ~2 mm wide, plumes ~2.1 cm (Rouse et al. 2004): a slender
        # trunk about 1.8x the plume length, slightly bent, in a clear mucus sheath at the base
        h = rng.uniform(0.17, 0.24)
        top = base + n * h
        mid = base.lerp(top, 0.5) + Vector((rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012), 0))
        mb.add(nh.tube([base - n * 0.01, base.lerp(top, 0.25), mid, top], [0.0075, 0.007, 0.0068, 0.0072], sides=8), TRUNK)
        mb.add(nh.tube([base - n * 0.01, base + n * h * 0.35], [0.0115, 0.009], sides=8), SHEATH)
        up = n
        side = up.cross(Vector((1, 0, 0))).normalized()
        for k in range(4):
            ang = k / 4 * math.tau + rng.random()
            o = side * math.cos(ang) + up.cross(side) * math.sin(ang)
            d = (up * 1.0 + o * 0.75).normalized()
            feather_palp(mb, top, d, rng.uniform(0.11, 0.14), o * 0.45 - up * 0.15, rng)
    return aw.ground(mb.to_object(NAME, roughness=0.5))


if __name__ == "__main__":
    aw.export(build, NAME, fixed=True)
