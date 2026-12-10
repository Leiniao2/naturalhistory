"""
Generates the ground a wildfire leaves: Assets/Resources/TerrainSurfaces/Charred.png (BurntLand lays it
over every tile the fire burnt, HexCell.SetCharred, until the plants grow back).

Black char and charcoal, drifts of grey and white ash, burnt stubble and twigs, a little scorched
rust-brown soil and pin-point embers (pure orange-red specks: the terrain shader makes them glow
while the tile still smoulders, HexTerrain _Embers). 1024 x 1024, tiles seamlessly (periodic noise).

Uses the noise helpers of surfaces.py; needs numpy (Blender's bundled Python has it):
  /Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 tools/terrain/charred.py
"""

import os

import numpy as np

import surfaces as S

S.N = 1024
S.Y, S.X = np.mgrid[0:S.N, 0:S.N].astype(np.float64) / S.N
S.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Resources", "TerrainSurfaces")
N = S.N


def strokes(rng, count, length, width, where, angle_bias=None):
    """Short straight strokes (stubble, twigs) as a coverage mask, wrapping; drawn only where `where` > 0.5."""
    mask = np.zeros((N, N))
    for _ in range(count):
        x, y = rng.random(2) * N
        if where[int(y) % N, int(x) % N] < 0.5:
            continue
        a = rng.random() * np.pi * 2 if angle_bias is None else angle_bias + (rng.random() - 0.5) * 1.2
        ln = length * (0.5 + rng.random())
        w = max(1, int(width * (0.6 + 0.8 * rng.random())))
        for k in range(int(ln)):
            px, py = int(x + np.cos(a) * k) % N, int(y + np.sin(a) * k) % N
            mask[py:py + w, px:px + w] = np.maximum(mask[py:py + w, px:px + w], 1.0 - 0.5 * k / ln)
    return mask


def charred():
    rng = np.random.default_rng(31)
    soil = S.fbm(rng, 4, 6)                       # the burnt soil under it all
    patch = S.fbm(rng, 3, 5)                      # where the ash lies thick
    fine = S.fbm(rng, 24, 3)
    mottle = S.fbm(rng, 10, 4)                    # burnt grass and litter: dark and grey flecks
    ash = S.smoothstep(0.56, 0.74, patch + (fine - 0.5) * 0.35)
    whiteash = S.smoothstep(0.72, 0.84, patch + (fine - 0.5) * 0.3)
    rust = S.smoothstep(0.62, 0.74, S.fbm(rng, 3, 4)) * (1 - ash)   # scorched, oxidised soil

    # charcoal: a scatter of broken chunks of burnt wood with cracked faces
    f1, f2, nid = S.cellular(70, rng, 0.9, warp=0.5)
    chunk = S.smoothstep(0.0, 0.1, f2 - f1) * (nid > 0.86) * (1 - ash)
    crack = S.smoothstep(0.03, 0.0, f2 - f1) * (nid > 0.86) * (1 - ash)
    # burnt stubble and a few twigs lying about, where there is little ash
    bare = ((1 - ash) > 0.5).astype(float)
    stubble = strokes(rng, 3800, 6, 1, bare)
    twigs = strokes(rng, 140, 30, 2, bare)

    h = soil * 0.5 + ash * 0.2 + mottle * 0.2 + chunk * 0.3 - crack * 0.15 + stubble * 0.1 + twigs * 0.25
    lit = S.shade(h, 2.0)

    base = S.palette(soil, [(0, (0.03, 0.028, 0.026)), (0.55, (0.075, 0.068, 0.06)), (1, (0.14, 0.12, 0.10))])
    base = S.mix(base, (0.17, 0.16, 0.15), S.smoothstep(0.55, 0.75, mottle) * 0.6)   # grey flecks of burnt grass
    col = S.mix(base, (0.21, 0.12, 0.07), rust * 0.5)
    col = S.mix(col, S.palette(fine, [(0, (0.22, 0.21, 0.20)), (1, (0.40, 0.38, 0.36))]), ash)
    col = S.mix(col, (0.66, 0.64, 0.60), whiteash * 0.75)
    col = S.mix(col, (0.02, 0.018, 0.017), np.clip(stubble * 0.8 + twigs * 0.9, 0, 1))
    col = S.mix(col, (0.045, 0.04, 0.04), chunk * 0.8)

    # embers: specks of glowing orange-red among the char (not under the ash)
    ember = np.zeros((N, N))
    for _ in range(900):
        x, y = rng.integers(0, N, 2)
        if ash[y, x] > 0.2:
            continue
        r = 1 if rng.random() < 0.8 else 2
        ember[max(0, y - r):y + r, max(0, x - r):x + r] = 1
    ember = np.maximum(ember, (twigs > 0.85) * (S.fbm(rng, 40, 2) > 0.66))   # the glowing ends of some twigs
    out = col * lit[..., None] * S.grain(rng, 0.14)[..., None]
    out = S.mix(out, (0.78, 0.24, 0.04), ember * 0.95)
    S.save("Charred", out)


if __name__ == "__main__":
    charred()
