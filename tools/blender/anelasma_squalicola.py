"""
Procedural Anelasma squalicola (parasitic goose barnacle of deep-sea sharks): a pair of
shell-less, purple-black fleshy sacs about 2.5 cm long poking out of the dark skin of a
lanternshark, each with a small slit opening and a stalk that sends root-like threads into
the shark's flesh.
Usage: blender --background --python tools/blender/anelasma_squalicola.py -- [--render out.png]
Output: Assets/Resources/Models/Species/AnelasmaSqualicola.fbx
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_barnacle as nb  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

SKIN = (0.10, 0.10, 0.12)
SAC = (0.30, 0.10, 0.28)


def build():
    mb = nh.MeshBuilder()
    skin, _ = nb.lumpy_patch((0, 0, -0.10), (0.95, 0.8, 0.14), SKIN, seed=7.0, amp=0.03)

    def scol(co, n):   # rough shark skin: faint denticle speckle, glowing pale spots (photophores)
        k = math.sin(co.x * 90) * math.sin(co.y * 85)
        c = nh.lerp(SKIN, (0.17, 0.17, 0.20), 0.5 * (k > 0.5))
        if math.sin(co.x * 21 + 1) * math.sin(co.y * 17) > 0.93:
            c = (0.35, 0.55, 0.55)
        return c
    mb.add(skin, scol)
    for x, y, h, lean in [(-0.25, 0.0, 0.62, -0.08), (0.28, 0.05, 0.50, 0.10)]:
        pts = [Vector((x, y, 0.0)), Vector((x + lean * 0.3, y, h * 0.4)), Vector((x + lean * 0.7, y, h * 0.75)),
               Vector((x + lean, y, h))]
        sac = kit.limb(pts, [0.12, 0.17, 0.15, 0.04], sides=14, steps=4)

        def sacol(co, n):
            return nh.lerp(SAC, (0.12, 0.05, 0.12), 0.5 * (0.5 + 0.5 * math.sin(co.z * 55)))
        mb.add(sac, sacol)
        # the small slit opening with tiny, unbranched cirri at the tip
        tip = pts[-1]
        mb.add(nh.tube([tip + Vector((0, -0.02, -0.03)), tip + Vector((0, -0.05, 0.0))], [0.03, 0.02], sides=8),
               (0.75, 0.40, 0.55))
        for k in range(5):
            a = (k - 2) * 0.35
            mb.add(nh.tube([tip + Vector((0, -0.04, 0)), tip + Vector((math.sin(a) * 0.05, -0.08, 0.02))],
                           [0.006, 0.002], sides=4), (0.8, 0.6, 0.7))
        # root-like threads going into the shark through the skin patch
        for k in range(5):
            a = k / 5 * math.tau
            mb.add(nh.tube([Vector((x, y, 0.0)), Vector((x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, -0.07)),
                            Vector((x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, -0.11))],
                           [0.02, 0.012, 0.0], sides=4), (0.55, 0.20, 0.30))
    return nb.finish(mb, "AnelasmaSqualicola", pivot="ground", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "AnelasmaSqualicola", background=(0.02, 0.05, 0.10), views=((35, 25), (-90, 5)))
