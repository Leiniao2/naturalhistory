"""
Procedural Docofossor brachydactylus (Middle-Late Jurassic docodont, Tiaojishan
Formation, Hebei, China) for map colonies.

A tiny, mole-like digging mammal relative about 9 cm long and weighing about 15 g: a
tubular, short-legged body, a long pointed snout, tiny eyes, no visible ears, a short
tail, and broad, spade-like front feet with shortened fingers and big flat claws for
scratching through soil after worms and insect grubs, like a modern golden mole.
Painted dark grey-brown fur with a paler belly and a pink nose. Built with nh_jur_kit
(the Castorocauda recipe). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/docofossor_brachydactylus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Docofossor.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FUR = (0.22, 0.19, 0.16)
BELLY = (0.52, 0.46, 0.40)
NOSE = (0.78, 0.52, 0.48)
CLAW = (0.74, 0.66, 0.52)
PALM = (0.62, 0.50, 0.44)


def fur(co, n):
    c = nh.lerp(BELLY, FUR, nh.smoothstep(-0.5, 0.2, n.z))
    m = noise.noise((co.x * 60, co.y * 120, co.z * 60))
    c = tuple(v * (1 + 0.14 * m) for v in c)
    c = nh.lerp(c, PALM, nh.smoothstep(0.03, 0.018, co.z) * nh.smoothstep(0.1, 0.13, abs(co.x)))   # naked hands/feet
    return nh.lerp(c, NOSE, nh.smoothstep(-0.49, -0.515, co.y))


def build():
    """Golden-mole body plan: a thick cylinder from rump to shoulders (no neck), the head
    tapering quickly into a slender, mobile snout; a short thin tail; short sprawling limbs with
    broad spade hands (five short fingers, 2-2-2-2-2 phalanges, big flat digging claws)."""
    H = 0.09
    # short thin tail hangs from the rump, drooping toward the ground and turned a little to one side
    rows = [(0.016, 0.495, H - 0.046, 0.0, 0.0), (0.013, 0.482, H - 0.036, 0.006, 0.006),
            (0.005, 0.425, H - 0.01, 0.011, 0.011), (0, 0.345, H + 0.012, 0.02, 0.019),
            (0, 0.29, H + 0.02, 0.062, 0.058), (0, 0.22, H + 0.022, 0.098, 0.085),
            (0, 0.10, H + 0.024, 0.114, 0.094), (0, -0.04, H + 0.022, 0.117, 0.094), (0, -0.17, H + 0.016, 0.11, 0.088),
            (0, -0.25, H + 0.008, 0.098, 0.08), (0, -0.32, H - 0.002, 0.078, 0.066), (0, -0.38, H - 0.01, 0.05, 0.045),
            (0, -0.425, H - 0.015, 0.028, 0.026), (0, -0.47, H - 0.018, 0.019, 0.018), (0, -0.505, H - 0.02, 0.013, 0.012),
            (0, -0.525, H - 0.02, 0.009, 0.0085), (0, -0.535, H - 0.02, 0.0, 0.0)]
    spine = kit.Spine(rows)
    fused = [spine.mesh(sides=20)]
    claws = []
    for sx in (1, -1):
        for y, front in ((-0.19, True), (0.19, False)):
            top = Vector((sx * 0.075, y, H))
            el = Vector((sx * 0.135, y + (0.0 if front else 0.02), H * 0.55))
            ft = Vector((sx * 0.15, y - (0.04 if front else 0.0), 0.012))
            fused.append(kit.limb([top, el, ft], [0.04, 0.027, 0.018], sides=8))
            if front:
                # broad spade hand, palm turned outward and back
                hc = Vector((ft.x + sx * 0.016, ft.y - 0.03, 0.014))
                fused.append(nh.ellipsoid(tuple(hc), (0.042, 0.034, 0.011), subdivisions=2))
                for k in range(5):
                    a = (k - 2) * 0.27
                    d = Vector((math.sin(a) * sx + sx * 0.3, -math.cos(a), -0.12)).normalized()
                    b = hc + d * 0.03
                    L = (0.026, 0.036, 0.04, 0.034, 0.024)[k]
                    claws.append((b, b + d * L, 0.0075))
            else:
                fused.append(nh.ellipsoid((ft.x, ft.y - 0.02, 0.008), (0.022, 0.03, 0.008), subdivisions=2))
                for k in range(5):
                    a = (k - 2) * 0.3
                    d = Vector((math.sin(a) * sx * 0.6, -math.cos(a), 0)).normalized()
                    b = Vector((ft.x, ft.y - 0.02, 0.01)) + d * 0.026
                    claws.append((b, b + d * 0.012, 0.0032))
    body = kit.fuse_parts(fused, 0.006, 9000)
    kit.pebble(body, 0.0015, 90.0)
    mb = nh.MeshBuilder()
    mb.add(body, fur)
    kit.claws(mb, claws, CLAW)     # eyes, nose pad, mouth and whiskers: FACE (nh_face_post) below
    return kit.finish(mb, "Docofossor")


# Face (nh_face_post), model units after the build (snout tip y -0.529, z 0.072). The closest
# living look-alikes are golden moles and true moles: no external ears, tiny eyes nearly hidden
# in the fur, a slender mobile snout ending in a naked pink nose pad with forward nostrils, a
# short mouth line set well back under the snout, and fine whiskers.
FACE = dict(
    eye=dict(at=(0.042, -0.37, 0.104), out=(1, -0.2, 0.6), r=0.0042, sink=0.5, lid=0.25, brow=0.2,
             iris=(0.03, 0.025, 0.02), skin=FUR),
    sculpt=[((0.012, -0.49, 0.068), (0.01, 0.025, 0.01), 0.0018, (1, 0, 0))],      # whisker pads
    nostrils=dict(at=(0.0035, -0.529, 0.074), out=(0.3, -1, 0.15), r=0.0028, depth=0.8),
    lip=dict(path=[(-0.523, 0.0645), (-0.503, 0.0615), (-0.475, 0.059), (-0.445, 0.0565)], width=0.0015,
             depth=0.0012, x_min=0.003, col=(0.30, 0.18, 0.16)),
    paint=[((0.0, -0.527, 0.072), (0.011, 0.009, 0.011), NOSE)],
    whiskers=[dict(at=(0.011, -0.497, 0.07), n=5, length=0.04, r=0.0006, col=(0.55, 0.50, 0.44), fan=0.7, droop=0.1)],
)
fp.hook(FACE)


if __name__ == "__main__":
    nh.run(build, "Docofossor", ground=(0.40, 0.33, 0.24), views=((35, 22), (-90, 6), (25, 65)))
