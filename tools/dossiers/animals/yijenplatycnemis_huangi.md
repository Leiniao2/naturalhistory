# Yijenplatycnemis huangi

1. **Identity**: *Yijenplatycnemis huangi* Zheng et al. 2017 (Sci. Rep. 7:44932), Platycnemididae (Zygoptera); group Damselfly. Mid-Cretaceous featherleg damselfly with all six tibiae of males expanded into flags. Closest living look-alike: *Platycnemis pennipes* (white-legged damselfly).
2. **Age**: Burmese amber, 98.79 +- 0.62 Ma (earliest Cenomanian). Game Cretaceous-Cretaceous: OK.
3. **Size**: complete wing length about 11-14 mm (Zheng et al. 2017; NovaTaxa summary), so wingspan ~2.4-3.0 cm; body length not given (by Platycnemis proportions ~2.5 cm). Modelled with wings spread, so sizeCm = wingspan: **4 -> 3**.
4. **Sexes**: tibial pods known in males (holotype/paratypes); modelled male.
5. **Body plan**: small damselfly; head transverse with widely separated hemispherical eyes; small thorax; long slender abdomen ~1.6x wing length; four similar petiolate (stalked) narrow wings, small pterostigma (< half the surrounding cells), 5 postnodals; all tibiae expanded, pod-like sclerites with two brown bands, metatibiae semicircular with a dark eye-spot (amber photo, refs/01).
6. **Surface**: smooth; venation in geometry (kit).
7. **Colour**: tibial pods hyaline/whitish with two brown bands (known); body colour inferred from Platycnemis: dark with pale rings/stripes.
8. **Posture**: flying (Swarm, wingBeat 8); courtship display by waving flagged legs (inferred, paper).
9. **Ecology**: predator of small insects over forest streams.
10. **References** ($S/yijenplatycnemis_huangi/refs): 01 holotype in amber, NMNS (only fossil image: hind pod with eye-spot); 02-04 *Platycnemis pennipes* male/female/immature, side (living relative). Paper Fig. 5 reconstruction (not downloaded). No top, front or three-quarter view found for the fossil; top/front inferred from Platycnemis.
11. **Data problems**: sizeCm 4 -> 3 (wing length 11-14 mm). Fixed in species.json, tools/portraits/prompts.json ("about 3 cm across the wings"), tools/newspecies/batch4/hemimetabola.json. Description does not state size; unchanged.

## Rounds
- r0 12172 tris: wings broad-based ellipses (no real petiole).
- r1 12108 tris: species-local `petiolate_chord` (stalk to 14% of span, then a narrow 0.17 blade). Pass.
