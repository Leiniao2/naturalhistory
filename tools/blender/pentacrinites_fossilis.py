"""
Procedural Pentacrinites fossilis (Early Jurassic crinoid, Lyme Regis, Dorset) for map colonies.

A sea lily that lived not on the seabed but hanging from floating driftwood: colonies of
hundreds grew down from logs drifting in the open sea, their long, five-sided stems
bearing whorls of short tendrils (cirri), and each crown a dense bunch of many finely
branched, feathery arms (pinnules) for straining plankton. The 'Pentacrinite bed' of the Dorset
coast preserves masses of them tangled around fossil driftwood. Here a cluster of crinoids
hangs from the waterline, stems up (only the animals are modelled; the driftwood they grew
from is left out). Pivot at the waterline (Float style).

Usage:
  blender --background --python tools/blender/pentacrinites_fossilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Pentacrinites.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

STEM = (0.72, 0.58, 0.44)
ARM = (0.80, 0.42, 0.30)
ARM_TIP = (0.95, 0.75, 0.55)
import nh_cre_core as cc  # noqa: E402


def _bezier(p0, p1, p2, n):
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in (i / (n - 1) for i in range(n))]


def crinoid(mb, rng, top, length, crown_len):
    """One crinoid hanging from the waterline: a short five-sided stem with dense whorls of long
    cirri (longest toward the attachment), a small cup and a bushy bell of feathery arms."""
    sway = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0))
    bot = top + Vector((0, 0, -length)) + sway
    pts = [top, top.lerp(bot, 0.5) + sway * 0.3, bot]
    mb.add(kit.limb(pts, [0.011, 0.010, 0.009], sides=5, steps=3), STEM)
    nod = int(length / 0.035)
    for k in range(1, nod):
        t = k / nod
        p = top.lerp(bot, t) + sway * 0.3 * math.sin(t * math.pi)
        ln = 0.075 + (0.035 - 0.075) * t          # longer toward the attachment (distal)
        for j in range(5):
            a = j / 5 * math.tau + k * 0.63
            d = Vector((math.cos(a), math.sin(a), 0))
            q1 = p + d * ln * 0.55 + Vector((0, 0, -ln * 0.12))
            q2 = p + d * ln * 0.85 + Vector((0, 0, -ln * 0.45))
            mb.add(nh.tube([p, q1, q2], [0.0028, 0.0022, 0.0], sides=3), STEM, smooth=False)
    # cup
    c = bot
    mb.add(nh.ellipsoid(c + Vector((0, 0, -0.012)), (0.02, 0.02, 0.022), subdivisions=1), STEM)

    def col(co, n, c=c):
        return nh.lerp(ARM, ARM_TIP, nh.smoothstep(0.05, crown_len * 1.05, (c - co).length))
    down = Vector((0, 0, -1))
    # 5 primary arms -> 10 -> 20 feathery branches forming a bell
    for j in range(5):
        a = j / 5 * math.tau + rng.uniform(-0.1, 0.1)
        o = c + Vector((0, 0, -0.02))
        fork1 = o + Vector((math.cos(a), math.sin(a), 0)) * crown_len * 0.13 + down * crown_len * 0.10
        mb.add(kit.limb([o, o.lerp(fork1, 0.5), fork1], [0.007, 0.0065, 0.006], sides=4, steps=2), col)
        for s1 in (-1, 1):
            a1 = a + s1 * 0.32
            fork2 = fork1 + Vector((math.cos(a1), math.sin(a1), 0)) * crown_len * 0.12 + down * crown_len * 0.16
            mb.add(kit.limb([fork1, fork1.lerp(fork2, 0.5), fork2], [0.0055, 0.005, 0.0045], sides=4, steps=1), col)
            for s2 in (-1, 1):
                a2 = a1 + s2 * 0.15 + rng.uniform(-0.05, 0.05)
                r = Vector((math.cos(a2), math.sin(a2), 0))
                L = crown_len * rng.uniform(0.62, 0.78)
                mid = fork2 + r * L * 0.22 + down * L * 0.55
                tip = fork2 + r * L * 0.42 + down * L * 0.95
                path = _bezier(fork2, mid, tip, 7)
                side = r.cross(down).normalized()
                pairs_l, pairs_r = [], []
                for i, q in enumerate(path):
                    t = i / (len(path) - 1)
                    w = crown_len * 0.075 * (1 - 0.65 * t) * (1.0 if i % 2 else 0.55)
                    sag = down * w * 0.35 + r * w * 0.25
                    pairs_l.append((q, q + side * w + sag))
                    pairs_r.append((q, q - side * w + sag))
                mb.add(cc.ribbon(pairs_l, thickness=0.004, normal_hint=r), col)
                mb.add(cc.ribbon(pairs_r, thickness=0.004, normal_hint=r), col)
                mb.add(kit.limb(path[::2], [0.0042, 0.0032, 0.0022, 0.001], sides=3, steps=1), col)


def build():
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    for i in range(5):
        y = -0.44 + i * 0.22 + rng.uniform(-0.04, 0.04)
        x = rng.uniform(-0.07, 0.07)
        crinoid(mb, rng, Vector((x, y, 0.0)), rng.uniform(0.22, 0.38), rng.uniform(0.2, 0.26))
    obj = kit.finish(mb, "Pentacrinites", pivot="none", roughness=0.6)
    return obj


if __name__ == "__main__":
    nh.run(build, "Pentacrinites", background=(0.04, 0.10, 0.13), views=((35, 10), (-90, 0), (30, -40)))
