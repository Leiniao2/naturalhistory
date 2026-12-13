"""
Procedural Rhinconichthys taylori (Late Cretaceous pachycormid) for the map (Swim style).

A suspension-feeding pachycormid described in 2010 (Friedman et al., Science) from a nearly
complete, three-dimensional but toothless skull from the Cenomanian Lower Chalk of Kent,
England. Only the skull is known; relatives described later from Colorado and Japan suggest
bodies of roughly 2-4.5 m. The skull is dominated by an enormously long hyomandibula and lower
jaw that swing the mouth open into a vast gape, with a short, upturned snout above it.

The body is therefore a reconstruction after other pachycormids (Leedsichthys, Bonnerichthys):
a short, deep, fusiform body behind a very large head; long, narrow, scythe-shaped pectoral
fins; a single falcate dorsal fin; a small anal fin; and a tall, deeply forked tail. Pelvic
fins (small or absent in pachycormids) are left out. Here the jaw hinge sits far back, the
upper head is tilted up about it and the lower jaw hangs wide open, showing gill rakers across
the throat. Muted grey-brown above, pale below.

Built with the pachycormid machinery from leedsichthys_problematicus.py (lofted body and upper
head, fin slabs, fused with nh_model.MeshBuilder.fuse; a separately fused, hinged lower jaw;
crisp scythe pectorals, eyes and ray-cast gill rakers), with its own proportions in P.

Usage:
  blender --background --python tools/blender/rhinconichthys_taylori.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Rhinconichthys.fbx
Pivot at the body centre, faces -Y, dorsal fin up (+Z). About 2 units long.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import leedsichthys_problematicus as lp  # noqa: E402  (pachycormid builder, configured via lp.P)

P = dict(lp.P)
P.update(
    name="Rhinconichthys",
    voxel=0.022, jaw_voxel=0.018,
    y_tip=-1.00, y_ped=0.62, y_hinge=-0.60,
    gape=math.radians(34),
    snout_up=math.radians(12),
    palate=0.24,
    jaw_w=0.96,
    # fusiform, tuna-like body (depth ~0.2 of the length, Bonnerichthys / R. uyenoi
    # restorations); head about a fifth of the length with a huge gape
    half_w=[(-1.00, 0.035), (-0.96, 0.09), (-0.86, 0.135), (-0.70, 0.16), (-0.50, 0.165), (-0.25, 0.15),
            (0.0, 0.12), (0.25, 0.08), (0.48, 0.045), (0.62, 0.03)],
    half_top=[(-1.00, 0.035), (-0.96, 0.08), (-0.86, 0.13), (-0.70, 0.17), (-0.50, 0.19),
              (-0.25, 0.185), (0.0, 0.15), (0.25, 0.10), (0.48, 0.05), (0.62, 0.035)],
    half_bot=[(-1.00, 0.035), (-0.96, 0.08), (-0.86, 0.13), (-0.70, 0.165), (-0.50, 0.18),
              (-0.25, 0.17), (0.0, 0.135), (0.25, 0.085), (0.48, 0.045), (0.62, 0.03)],
    center_z=[(-1.00, 0.02), (-0.6, 0.0), (0.0, 0.0), (0.62, 0.01)],
    pect=dict(y_front=-0.46, chord=0.12, sweep=0.44, span=0.62, droop=16, lead=0.08, trail=0.50, th=0.030),
    dorsal=dict(y0=-0.08, y1=0.12, height=0.24, rake=0.18),
    anal=dict(y0=0.26, y1=0.36, height=0.10, rake=0.06),
    caudal=dict(y_root=0.53, up=(1.00, 0.50), lo=(0.98, -0.47), fork=(0.78, 0.01), th=0.07),
    eye=dict(y=-0.86, up=0.30, r=0.024),
    opercle=0.10,
    rakers=dict(cols=26, rows=14, r=0.0025),
    colors=dict(lp.P["colors"], back=(0.24, 0.22, 0.20), flank=(0.45, 0.43, 0.39), belly=(0.84, 0.82, 0.76),
                fin_edge=(0.16, 0.14, 0.13)),
)


def main():
    lp.P = P
    lp.main()


if __name__ == "__main__":
    main()
