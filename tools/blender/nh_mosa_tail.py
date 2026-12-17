"""
Hypocercal mosasaur tail fluke (used by the mosasaur species scripts only).

Lindgren et al. 2013 (Nature Communications 4:2423, Prognathodon specimen with soft tissue) and
Lindgren et al. 2010 (Platecarpus): the tail bends down at the end of the vertebral column, the
vertebrae run along the leading edge of a large LOWER lobe, and a fleshy, unsupported UPPER lobe
rises above the bend, giving a crescent (shark-like but reversed) fluke.

fluke(mb, bend, lower_tip, upper_tip, root_chord, color, th)
  bend:       (y, z) of the tail where it turns down (root of both lobes)
  lower_tip:  (y, z) tip of the lower (vertebral) lobe
  upper_tip:  (y, z) tip of the upper (fleshy) lobe
  root_chord: fin chord at the bend
The fin is one aerofoil loft (nh_foil): thick rounded leading edge, thin trailing edge, swept
back and tapering to a rounded tip, so the fin is not a flat slab.
"""

import math

from mathutils import Vector

import nh_foil as nf


def fluke(mb, bend, lower_tip, upper_tip, root_chord, color, th=0.03, n=28):
    """One aerofoil loft in the x = 0 plane, sampled bottom tip -> top tip: at each height z the
    fin spans y in [le(z), te(z)]. Leading edges sweep back from the bend to each tip; chords
    taper and round off at the tips, so the trailing edge is a concave crescent."""
    by, bz = bend
    ly, lz = lower_tip
    uy, uz = upper_tip
    st = []
    for i in range(n + 1):
        z = lz + (uz - lz) * i / n
        if z <= bz:
            t = (bz - z) / (bz - lz)
            le = by + (ly - by) * t ** 1.15
            c = root_chord * 1.1
        else:
            t = (z - bz) / (uz - bz)
            le = by + root_chord * 0.12 + (uy - by - root_chord * 0.12) * t ** 1.1
            c = root_chord * 0.95
        t = min(max(t, 0.0), 1.0)
        c *= (0.10 + 0.90 * (1.0 - t) ** 0.9) * math.sqrt(max(0.0, 1.0 - t ** 4))
        st.append((z, le, le + max(c, 0.004)))
    mb.add(nf.foil((0, 0, 0), (0, 1, 0), (0, 0, 1), st, th, rows=n, nc=10), color)
