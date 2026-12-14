"""
Procedural Eoarthropleura devonica (Early-Middle Devonian arthropleurid myriapod, Germany
and New York) for map colonies (Ground style).

A small, early relative of the giant Carboniferous Arthropleura, a few centimetres long and
built the same way (nh_arthropleura.py): a short, very flat body of about a dozen rings,
each tergite spreading into broad, wing-like side lobes (paranota) whose corners point
back, so the outline is saw-toothed; a little head under a half-moon collum with short
antennae, and two pairs of short legs per ring. Proportionally broader and stubbier than
Arthropleura, with a pair of small tubercles on each tergite. Dark grey-brown with pale
lobe edges. Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/eoarthropleura_devonica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eoarthropleura.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_arthropleura as ap  # noqa: E402

# Body built with the reworked Arthropleura armata construction (continuous chevron tergites
# with rounded backswept paranota, beaded legs arching under the paranota, exposed head with
# slender antennae and small stalked eyes): arthropleura_armata.build(spec) is imported, not
# changed. Eoarthropleura is known only from cuticle fragments, so the body plan is inferred
# from Arthropleura: a smaller, relatively broader and fewer-segmented animal.
import arthropleura_armata as aa  # noqa: E402

SPEC = ap.Spec(
    name="Eoarthropleura",
    segments=16,
    length=1.5,
    half_width=0.30,
    dome=0.055,
    axial=0.40,
    lobe_sweep=0.95,
    clearance=0.05,
    cols=12,
    rows=4,
    nodes=2,
    node_size=0.016,
    leg_sides=4,
    paranota_droop=0.022,
    bend=0.05,
    axis_col=(0.24, 0.20, 0.16),
    para_col=(0.38, 0.32, 0.24),
    edge_col=(0.62, 0.54, 0.40),
    groove_col=(0.16, 0.13, 0.10),
    node_col=(0.52, 0.44, 0.32),
    leg_col=(0.44, 0.36, 0.26),
    leg_tip_col=(0.24, 0.20, 0.14),
)


if __name__ == "__main__":
    aa.HEAD_COL = (0.27, 0.22, 0.17)   # grey-brown like the tergites (only in this run)
    aa.ANT_COL = (0.42, 0.34, 0.24)
    nh.run(lambda: aa.build(SPEC), "Eoarthropleura", ground=(0.24, 0.22, 0.14),
           views=((35, 30), (0, 75), (-90, 10)))
