"""
Parametric snake for the colourful batch, set "land" (micrurus_fulvius.py, morelia_viridis.py).

Like nh_pal_snake: a straight body along Y (the game bends it into the slither wave and coils
it at rest), slightly flattened underneath, and a head shaped per species (small and blunt, or
big and wedge-shaped on a thin neck), fused into one surface. Then the species' paint(co, n, u)
colours it, u being the position along the animal from the snout tip (0) to the tail tip (1),
with the edges across colour boundaries split so rings and flecks stay crisp. Crisp eyes (round
or vertical-slit pupils), nostrils and a forked tongue on top. Faces -Y, pivot on the ground.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402


@dataclass
class Spec:
    name: str
    length: float = 2.4
    girth: float = 0.05          # max body radius
    neck: float = 0.8            # neck radius as a fraction of the girth
    neck_at: float = 0.10        # where the neck is thinnest (fraction of the length)
    tail: float = 0.13           # tail fraction of the length (vent -> tip)
    tail_tip: float = 0.08       # tail radius at the tip as a fraction of the girth
    head_len: float = 0.10
    head_w: float = 0.05         # half width of the head at the jaws
    head_h: float = 0.032        # half height of the head
    snout: float = 0.6           # snout half width as a fraction of head_w (1 = blunt)
    flat: float = 0.85           # body height / width
    eye_r: float = 0.012
    eye_at: float = 0.30         # eye position back from the snout tip (fraction of head_len)
    eye_col: tuple = (0.02, 0.02, 0.02)
    iris_col: tuple = None       # set for a visible iris round a pupil
    slit: bool = False           # vertical slit pupil
    tongue_col: tuple = (0.12, 0.05, 0.08)
    voxel: float = 0.012
    sides: int = 18


def head_y0(s):
    return -s.length / 2


def u_of(s, y):
    """0 at the snout tip, 1 at the tail tip."""
    return (y - head_y0(s)) / s.length


def radius(s, u):
    """Body radius at u (0 snout .. 1 tail tip)."""
    h = s.head_len / s.length
    r = s.girth * (s.neck + (1 - s.neck) * nh.smoothstep(s.neck_at, s.neck_at + 0.2, u))
    tail0 = 1.0 - s.tail
    k = nh.smoothstep(tail0 - 0.06, 1.0, u)
    r *= 1.0 - k * (1.0 - s.tail_tip)
    if u < h:
        r = s.girth * s.neck
    return r


def body_parts(s):
    parts = []
    n = 70
    y0 = head_y0(s)
    pts, rr = [], []
    for i in range(n + 1):
        u = (s.head_len * 0.7 / s.length) + (1 - s.head_len * 0.7 / s.length) * i / n
        r = max(radius(s, u), s.voxel * 0.9)
        pts.append((0, y0 + u * s.length, r * s.flat))
        rr.append(r)
    rr[-1] = 0.0
    parts.append(nh.tube(pts, rr, sides=s.sides, scale_xy=(1.0, s.flat)))
    # head: jaws, skull and snout
    hz = s.girth * s.neck * s.flat
    hy = y0 + s.head_len * 0.5
    parts.append(nh.uv_ellipsoid((0, hy + s.head_len * 0.08, hz), (s.head_w, s.head_len * 0.45, s.head_h), 20, 12,
                                 deform=lambda v: 1.0 - 0.12 * max(0.0, v.z) ** 2))
    parts.append(nh.uv_ellipsoid((0, y0 + s.head_len * 0.22, hz + s.head_h * 0.05),
                                 (s.head_w * s.snout, s.head_len * 0.24, s.head_h * 0.82), 16, 10))
    parts.append(nh.uv_ellipsoid((0, y0 + s.head_len * 0.85, hz),
                                 (s.girth * s.neck * 1.05, s.head_len * 0.3, s.girth * s.neck * s.flat), 14, 10))
    return parts, hz


def build(s, paint, extras=None, contrast=0.2, passes=1, roughness=0.4):
    """paint(co, n, u) -> rgb; extras(surface, hz) -> [(bm, col)] for species-only details."""
    parts, hz = body_parts(s)
    y0 = head_y0(s)

    def col(co, n):
        return paint(co, n, u_of(s, co.y))

    def details(surf):
        out = []
        ey = y0 + s.head_len * s.eye_at + s.eye_r
        for sx in (1, -1):
            hit, nrm = surf.ray((sx * s.head_w * 3, ey, hz + s.head_h * 0.35), (-sx, 0, -0.15))
            if hit is None:
                continue
            c = hit - nrm * s.eye_r * 0.35
            look = (nrm + Vector((0, -0.35, 0.25))).normalized()
            if s.iris_col is None:
                out.append((nh.ellipsoid(c, (s.eye_r,) * 3, 2),
                            lambda co, n, cc=c, lk=look: (0.8, 0.8, 0.78) if (co - cc).normalized().dot(
                                (lk + Vector((0, 0, 0.6))).normalized()) > 0.93 else s.eye_col))
            else:
                out.append((nh.ellipsoid(c, (s.eye_r,) * 3, 3), s.iris_col))
                pr = (s.eye_r * 0.22, s.eye_r * 0.22, s.eye_r * 0.75) if s.slit else (s.eye_r * 0.5,) * 3
                pup = nh.ellipsoid((0, 0, 0), pr, 2)
                side = Vector((0, 0, 1)).cross(nrm).normalized()
                up = nrm.cross(side).normalized()
                from mathutils import Matrix
                nh.transform(pup, Matrix((side, up, nrm)).transposed().to_4x4())
                nh.transform(pup, Matrix.Translation(c + nrm * s.eye_r * 0.82))
                out.append((pup, s.eye_col))
            hit2, nrm2 = surf.ray((sx * s.head_w * 3, y0 + s.head_len * 0.06, hz + s.head_h * 0.25), (-sx, 0, 0))
            if hit2 is not None:
                out.append((nh.ellipsoid(hit2, (s.head_w * 0.07, s.head_w * 0.06, s.head_w * 0.05), 1), (0.02, 0.02, 0.02)))
        out += q.fork_tongue((0, y0 + s.head_len * 0.05, hz - s.head_h * 0.35), s.head_len * 0.55,
                             s.head_w * 0.07, s.tongue_col, droop=s.head_h * 0.2)
        if extras:
            out += extras(surf, hz)
        return out

    return q.build(s.name, parts, col, details, voxel=s.voxel, smooth=4, max_tris=None,
                   contrast=contrast, passes=passes, roughness=roughness)


def main(spec, paint, extras=None, ground=(0.30, 0.38, 0.24), **kw):
    nh.run(lambda: build(spec, paint, extras, **kw), spec.name, ground=ground,
           background=(0.55, 0.60, 0.58), views=((35, 30), (-90, 8), (0, 75)))
