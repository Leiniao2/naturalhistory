"""
Procedural Palaeovespa florissantia (latest Eocene Florissant lake beds, Colorado, about 34
million years old; a social paper wasp) for map colonies (Swarm style).

A large paper wasp: a broad head with kidney-shaped eyes, strong mandibles and long antennae, a
compact black thorax, a short, narrow waist and a spindle-shaped gaster banded black and
yellow, legs dangling in flight and smoky amber, see-through wings (nh_model.WING_ALPHA) with
the vein plan of the Vespinae, as in the living hornets (vespa_mandarinia's, laid by hand): a
long marginal cell almost to the tip, three submarginal cells, the second taking both recurrent
veins, and a dark stigma.
Built with nh_b3_insects_fossil_kit.hymenopteran. Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Palaeovespa.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
import vespa_mandarinia as vm  # noqa: E402

P = dict(
    head_r=0.066, thorax_r=0.08, gaster_r=0.13, gaster_len=0.30, g_start=0.75, rings=6, waist=0.035,
    head=(0.14, 0.11, 0.08), thorax=(0.12, 0.09, 0.07), gaster=(0.10, 0.08, 0.06), band=(0.86, 0.66, 0.16),
    eye=(0.28, 0.16, 0.08), antenna=(0.10, 0.08, 0.06), ant_len=0.19, ant_curl=-0.9, mandibles=True,
    leg=(0.62, 0.42, 0.14), leg_r=0.009,
    fore=(0.66, 0.17, -0.06), hind=(0.52, 0.13, 0.12),
    fore_col=k.hymen_wing((0.64, 0.52, 0.32), (0.30, 0.20, 0.10), (0.18, 0.10, 0.05), smoke=0.3),
    hind_col=k.hymen_wing((0.70, 0.60, 0.40), (0.30, 0.20, 0.10), (0.70, 0.60, 0.40)),
    clear=True, vein=(0.22, 0.13, 0.06), vein_w=0.0024,
    fore_laid=dict(outline=vm.VESPID_FORE_OUTLINE, lines=vm.VESPID_FORE, stigma=vm.VESPID_STIGMA,
                   membrane=(0.62, 0.50, 0.31), vein=(0.22, 0.13, 0.06), vein_fine=(0.32, 0.22, 0.12),
                   stigma_col=(0.18, 0.10, 0.05)),
    hind_laid=dict(outline=vm.bee.APIS_HIND_OUTLINE, lines=vm.VESPID_HIND, hamuli=vm.bee.APIS_HAMULI,
                   membrane=(0.70, 0.60, 0.40), vein=(0.22, 0.13, 0.06), vein_fine=(0.32, 0.22, 0.12),
                   vein_w=0.0055),
)

if __name__ == "__main__":
    nh.run(lambda: k.hymenopteran("Palaeovespa", P), "Palaeovespa", background=(0.20, 0.28, 0.18),
           views=((35, 30), (0, 80), (-90, 8)))
