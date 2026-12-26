# Morelia viridis — green tree python

1. **Identity**: *Morelia viridis* (Schlegel, 1872), green tree python; Pythonidae (game group Python, exact). Arboreal python of New Guinea, nearby islands and Cape York. Look-alike: emerald tree boa (*Corallus caninus*, convergent).
2. **Age**: genus *Morelia* in the Miocene of Riversleigh (PBDB, *M. riversleighensis*, Burdigalian-Serravallian 20.5-11.6 Ma). PBDB also lists a Chattian (27.3-23.0 Ma) record of the same species, but Scanlon (2001) placed it in its own genus *Montypythonoides*, so a Paleogene *Morelia* is disputed. Game Neogene → kept.
3. **Size**: total length usually 150-180 cm, up to ~2 m; females slightly larger; mass 1.1-1.6 kg (Wikipedia; Reptile Database). Game sizeCm 170 OK. Mid-body diameter ~5-6 cm → d/l ≈ 0.03 (from head-on photo 06: head width ≈ body width).
4. **Sexes / stages**: sexes alike (female a little larger). **Juveniles look completely different**: hatchlings (~30-40 cm) are lemon yellow (or brick red/maroon), with white spots edged in dark maroon along the spine and scattered on the flanks, and a dark stripe through the eye; they turn green at ~6-12 months (~55 cm). Modelled as form `MoreliaViridisJuvenile` (yellow morph, 0.30 of adult length).
5. **Body plan**: head length ~4-5% of total length, broad and triangular from above, clearly wider than a thin neck; eyes medium, lateral, vertical pupil; heat-sensing pits in the labial scales (upper and lower lips); body muscular, slightly laterally compressed; prehensile tail ~15% of length.
6. **Surface**: small smooth scales (normal map: scales); pits as small dark slits.
7. **Colour** (known): emerald green above, yellowish-green flanks, pale yellow-white belly and lips; a broken vertebral line of white scales and scattered white flecks; some populations with blue-green tint. Iris pale grey-green.
8. **Posture/movement**: rests coiled saddle-wise over a branch, head in the centre; moves slowly, concertina climbing; game Slither, colonySize 1 (solitary) OK.
9. **Ecology**: ambush predator of small mammals, birds, lizards (juveniles take more lizards/insects). Diet in game OK.
10. **References** (Wikimedia Commons, refs_mv): 07/08 Morelia_viridis_9/8 (side, coiled, adult; head 3/4); 06 Morelia_viridis_-_Green_tree_python (head-on front, straight body); 02/03 (top-ish, coiled); 05 Green_Tree_Python_juvenile (yellow juvenile, top/side); 01 juvenile turning green (top). No pure dorsal straight-body view: inferred from 06 and 02.
11. **Data problems**: none fixed. Possible Paleogene first age disputed (see 2).

## Model log
- r0: 15.7k tris. Body diameter 6.5% of length (2x too thick), head 7.7% of length, eyes bulging grey balls, heat pits large black dots. No juvenile.
- r1-r2: girth 0.072→0.036 (d/l 0.033), head_len 0.17→0.105, head_w 0.072→0.040 (head ~1.1x body width, neck 0.52), eye_r 0.0145→0.0068, pits 1/3 size and dark green; new `--juvenile` form (yellow, maroon-edged white dorsal spots, eye stripe). 21.5k tris (adult), 23.5k (juvenile).
