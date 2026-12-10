"""
Irregular wing venation for the insect models: the veins a real wing has, not a ruled grid.

veins(pos, ...) lays out, in a wing's own (u, v) space (u 0 at the root .. 1 at the tip, v 0 on
the leading edge .. 1 on the trailing edge; pos(u, v) -> 2D or 3D point in wing space, used to
measure real distances):
  - longitudinal veins starting bunched together near the front of the root, running out side by
    side and curving away to end round the margin (the front ones on the leading edge and tip, the
    back ones on the trailing edge), each wobbling a little, some forking once or twice on the way;
  - crossveins between neighbouring veins at uneven spacing and slant; where two veins are far
    apart an extra (intercalary) vein of its own wobble is run between them first, and that again,
    so wide fields fill with small irregular polygonal cells as in dragonflies, lacewings and the
    fan of a grasshopper's hindwing, while narrow strips get a simple uneven ladder.
Returns [(points [(u, v)], width factor)]: 1 for the main veins, less for branches, intercalaries
and crossveins. Callers draw them as thin ribbons (nh_b3_insects_living_kit.wing,
meganeura_monyi.build_wing).

Presets (PRESETS) for the usual wing kinds; pass preset="odonata" or the keywords directly.

The membrane between them: nh_model.WING_ALPHA marks it for the MapFeature shader, which draws it
see-through (a screen-door dither: the shader is opaque), while the veins stay solid.
"""

import math
import random

from mathutils import Vector, noise

PRESETS = {
    # griffinflies and dragonflies: many long veins, a dense net of small cells
    "odonata":   dict(n_long=10, forks=0.6, cross=0.022, open_cells=2.6, depth=2, wobble=0.010),
    # lacewings, mayflies, snakeflies: fewer veins, many crossveins, some forks at the margin
    "net":       dict(n_long=8, forks=0.8, cross=0.030, open_cells=3.0, depth=1, wobble=0.012),
    # grasshoppers' and roaches' fan-shaped hindwings: many radiating veins, crossveins across the fan
    "fan":       dict(n_long=13, forks=0.4, cross=0.040, open_cells=3.2, depth=1, wobble=0.014, fan=True),
    # leathery forewings (tegmina): long veins and a fine irregular net between
    "tegmen":    dict(n_long=7, forks=0.7, cross=0.026, open_cells=2.4, depth=2, wobble=0.010),
    # bees, wasps, flies: few veins, few crossveins closing a handful of big cells
    "sparse":    dict(n_long=5, forks=0.3, cross=0.16, open_cells=99.0, depth=0, wobble=0.008),
}


def veins(pos, seed=1, preset=None, n_long=8, forks=0.5, cross=0.03, open_cells=3.0, depth=1,
          wobble=0.012, fan=False, samples=72, max_cross=380):
    if preset:
        kw = dict(PRESETS[preset])
        n_long, forks, cross = kw.get("n_long", n_long), kw.get("forks", forks), kw.get("cross", cross)
        open_cells, depth = kw.get("open_cells", open_cells), kw.get("depth", depth)
        wobble, fan = kw.get("wobble", wobble), kw.get("fan", fan)
    rnd = random.Random(seed)
    U = [0.02 + 0.98 * i / samples for i in range(samples + 1)]

    def P(u, v):
        p = pos(u, v)
        return Vector((p[0], p[1]))

    span = (P(1.0, 0.5) - P(0.02, 0.5)).length
    step = cross * span  # crossvein spacing in wing units

    def smooth(x):
        return x * x * (3 - 2 * x)

    # Every vein is a curve v(u) over the whole wing: from where it starts at the root it runs out
    # and bends to its end on the margin, then follows the margin (v 0 or 1) - so the fields
    # between neighbours are always defined, and the stretch along the margin is never drawn.
    def curve(v0, u_end, v_end, k, u0=0.02):
        vs = []
        for u in U:
            s = max(0.0, min(1.0, (u - u0) / max(u_end - u0, 1e-4)))
            bend = s ** (1.2 if fan else 1.7)
            v = v0 + (v_end - v0) * bend
            v += (noise.noise(Vector((u * 4.0, k * 1.7, seed * 0.37))) * wobble
                  + noise.noise(Vector((u * 1.3, k * 2.9 + 5.1, seed * 0.53))) * wobble * 1.8) * math.sin(math.pi * s)
            vs.append(max(0.0, min(1.0, v if u <= u_end else v_end)))
        return vs

    rails = []  # (v(u) list, drawn from u, drawn to u, width)
    # uneven fields: each vein's place at the root and its end on the margin jittered by up to a
    # third of the gap to its neighbours, so no two fields are the same width
    jit = [rnd.uniform(-0.35, 0.35) for _ in range(n_long)]
    for k in range(n_long):
        f = (k + 1 + jit[k]) / (n_long + 1)
        v0 = (0.04 + 0.30 * f ** 1.2) if fan else (0.03 + 0.55 * f ** 1.3)
        # where it ends: the front ones near the tip, the back ones along the trailing edge
        if f < 0.55:
            u_end, v_end = 1.0, min(1.0, f * 1.25 + rnd.uniform(-0.06, 0.06))
        else:
            u_end, v_end = 1.0 - (f - 0.55) / 0.45 * (0.55 if fan else 0.72) + rnd.uniform(-0.07, 0.07), 1.0
        vs = curve(v0, u_end, v_end, k)
        rails.append((vs, 0.02, u_end, 1.0 if k < 3 else 0.8))
        if rnd.random() < forks and k > 0:  # a fork toward the margin: a branch behind it
            uf = 0.02 + (u_end - 0.02) * rnd.uniform(0.40, 0.70)
            i0 = min(range(len(U)), key=lambda i: abs(U[i] - uf))
            if v_end >= 1.0:
                ue2, ve2 = u_end - rnd.uniform(0.05, 0.10), 1.0
            else:
                ue2, ve2 = 1.0, min(1.0, v_end + rnd.uniform(0.05, 0.09))
            vs2 = list(vs[:i0 + 1]) + curve(vs[i0], ue2, ve2, k + 0.5, U[i0])[i0 + 1:]
            rails.append((vs2, U[i0], ue2, 0.6))
    rails.append(([0.0] * len(U), 0.02, 1.0, 1.25))  # the costa: the leading edge
    rails.append(([1.0] * len(U), 0.02, 1.0, 0.45))  # round the back
    rails.sort(key=lambda r: sum(r[0]) / len(r[0]))
    # neighbours never cross
    for a, b in zip(rails, rails[1:]):
        for i in range(len(U)):
            if b[0][i] < a[0][i]:
                b[0][i] = a[0][i]

    out = []
    for vs, u0, u1, w in rails:
        pts = [(u, v) for u, v in zip(U, vs) if u0 - 1e-6 <= u <= u1 + 1e-6]
        if len(pts) > 1:
            out.append((pts, w))

    budget = [max_cross]
    ends = {}  # crossveins' ends on each vein (by id of its v list), for the stagger

    def gap(a, b, i):
        return (P(U[i], b[i]) - P(U[i], a[i])).length

    def ladder(a, b, level, where):
        """Crossveins between curves a and b (v lists over U) over the stretch where(i) is true,
        leaving fields too wide for one crossvein to a vein run down their middle."""
        wide = lambda i: where(i) and level < depth and gap(a, b, i) > open_cells * step
        if any(wide(i) for i in range(len(U))):
            t0 = rnd.uniform(0.36, 0.64)
            mid = [a[i] + (b[i] - a[i]) * (t0 + noise.noise(Vector((U[i] * 3.0, level * 2.3 + t0 * 7, seed))) * 0.22)
                   for i in range(len(U))]
            run = [(U[i], mid[i]) for i in range(len(U)) if wide(i)]
            if len(run) > 2:
                out.append((run, 0.45))
            ladder(a, mid, level + 1, wide)
            ladder(mid, b, level + 1, wide)
        # Not a ruled ladder: each field has its own density and lean, the spacing drifts along it,
        # every crossvein slants and bows its own way, now and then one is missing, and they keep
        # clear of the crossveins on the other side of the shared vein, so the cells are staggered
        # like bricks and read as uneven polygons rather than a screen.
        dens = rnd.uniform(0.75, 1.3)
        lean = rnd.uniform(-0.35, 0.35)
        ua = [u for u, _ in ends.get(id(a), [])]
        mine = ends.setdefault(id(b), [])

        def spacing(i):
            return step * dens * rnd.uniform(0.55, 1.6) * (1.0 + 0.35 * noise.noise(Vector((U[i] * 2.2, level * 3.1 + dens * 5, seed * 0.71))))
        travelled, next_at = 0.0, spacing(0) * rnd.uniform(0.3, 1.0)
        for i in range(1, len(U)):
            travelled += (P(U[i], a[i]) - P(U[i - 1], a[i - 1])).length
            if travelled < next_at:
                continue
            next_at = travelled + spacing(i)
            if not where(i) or wide(i) or U[i] < 0.04 or rnd.random() < 0.07:
                continue
            g = gap(a, b, i)
            if g < step * 0.3:
                continue
            # stagger: off a crossvein just across vein a
            near = [u for u in ua if abs(u - U[i]) * span < step * 0.3]
            if near:
                i = max(1, min(len(U) - 1, i + (1 if U[i] >= near[0] else -1)))
            # slant: the far end shifted along the wing by up to ~35 degrees, plus the field's lean
            du_end = (lean + rnd.uniform(-0.45, 0.45)) * g / span
            uj = max(U[0], min(U[-1], U[i] + du_end))
            j = min(range(len(U)), key=lambda q: abs(U[q] - uj))
            if not where(j):
                j = i
            bow = rnd.uniform(-0.3, 0.3) * g / span
            m = ((U[i] + U[j]) / 2 + bow, a[i] + (b[j] - a[i]) * rnd.uniform(0.35, 0.65))
            out.append(([(U[i], a[i]), m, (U[j], b[j])], 0.3 * rnd.uniform(0.8, 1.2)))
            mine.append((U[j], b[j]))
            budget[0] -= 1
            if budget[0] <= 0:
                return

    for (a, _, _, _), (b, _, _, _) in zip(rails, rails[1:]):
        ladder(a, b, 0, lambda i: True)
    return out
