# Hieraaetus moorei — Haast's eagle

1. **Identity**: extinct giant eagle (Accipitridae) of New Zealand's South Island; closest living relatives the little eagle and booted eagle (Bunce et al. 2005, PLoS Biol.).
2. **Age**: Pleistocene to ~1400 AD (extinct after Maori arrival, with the moa). Game firstAge Quaternary fits.
3. **Size**: females 10-15 kg, males 9-12 kg; wingspan 2.6-3 m; total length ~1.1-1.4 m (Wikipedia "Haast's eagle"). sizeCm 130 fits. Model span/length 2.95/1.28 = 2.3.
4. **Sexes**: reversed size dimorphism (females ~40% heavier) but no known plumage difference: no femaleModel. Juvenile plumage unknown.
5. **Body plan** (skull photo refs_hieraaetus_moorei/01 side, 03 skull drawings side + top; Megahan reconstruction 02 three-quarter flight; no photo of a live bird exists): short broad wings with splayed primaries for forest flight, long tail, huge feet (talons ~ tiger claws, hallux claw 9-11 cm), massive deep bill about 40% of the skull length with a strong hook; skull long and narrow from above. Eyes under a supraorbital brow.
6. **Surface**: feathers; normal map only.
7. **Colour** (inferred from relatives and reconstructions): dark brown above, paler rufous-buff streaked head and breast, barred flight feathers and tail; yellow cere and feet, horn bill, brown/amber eye.
8. **Movement**: mapStyle Soar, Dive attack: fine.
9. **Ecology**: apex predator of moa; forest and scrub.
10. **References**: w_birds2/refs_hieraaetus_moorei/01 Canterbury Museum skull (side), 03 skull drawings (side, top), 05 skulls (Canterbury Museum), 02 John Megahan reconstruction (flight, three-quarter). 04 is a fan drawing, not used. No top view of a live bird: inferred from booted/golden eagle planform.
11. **Data problems**: none.

## Model rounds (2026-12-17, worker birds2)
- **r1** (6.7k tris, nh_neo_soar): ellipsoid ball head on a neck tube, tube bill, flat rectangular panel wings.
- **r2**: rewritten on nh_birds_raptors_kit.flier: one lofted head-neck-body shell (11 stations), lofted hooked bill (kit.bill), make_wing airfoil wings, 7 splayed primaries, long barred tail, huge yellow feet with black talons tucked under it.
- **r3**: bill shortened 0.17 -> 0.125 (bill ~ skull 40%), brow widened at the eye, separate brow lumps removed, eyes 0.016; wings broadened at the secondaries (chord 0.42 -> 0.50 -> 0.24 at the hand), leading edge forward to the shoulder. LOD0 13.3k tris. Colour inferred. Unverified in-game.
