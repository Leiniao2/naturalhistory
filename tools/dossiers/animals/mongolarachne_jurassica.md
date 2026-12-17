# Mongolarachne jurassica - dossier

1. **Identity**: Mongolarachne jurassica (Selden, Shih & Ren 2011, as Nephila jurassica; own genus/family Mongolarachnidae, Selden et al. 2013). Araneae, Araneoidea; an extinct web-spinner. Living look-alike: Nephila / Trichonephila golden orb-weavers. Game id was formerly nephila_jurassica; model file still NephilaJurassica.
2. **Age**: Jiulongshan Fm., Daohugou, Inner Mongolia, ~165 Ma (Middle Jurassic). Game Jurassic-Jurassic OK.
3. **Size** (holotype female; Wikipedia "Mongolarachne" from Selden et al. 2011): body 24.6 mm; carapace 9.31 x 6.83 mm; opisthosoma 15.36 x 9.5 mm; leg I ~56.5 mm; leg span ~15 cm. Male allotype body 16.5 mm with elongated palps. Game sizeCm 2.5: OK.
4. **Sexes**: female larger; male smaller, long palps. Model = adult female.
5. **Body plan**: carapace L/W 1.36, low; abdomen long oval L/W 1.62 (not a cigar), held level; 8 eyes; leg I = 2.3 x body; leg order I > II > IV > III (Nephila-like); 7 podomeres per leg; "gaiters" = tufts of setae on tibiae, best on leg III; spinnerets at the rear.
6. **Surface**: setose legs (spines + gaiter brushes in geometry); smooth cuticle elsewhere.
7. **Colour**: unknown (compression fossil, dark); inferred from Nephila: dark brown carapace with pale margin, dark mottled abdomen with a paler dorsal band, dark legs with tan rings.
8. **Posture/movement**: modelled standing (Ground, mapLegs 4); mapHip 0.23 matches the new build (printed 0.23).
9. **Ecology**: web-spinner catching insects; habitats fine.
10. **References**:
    - Wikipedia "Mongolarachne" (measurements; page image File:Mongolarachne.jpg, male + female fossils, dorsal) - image fetch hit HTTP 429, not viewed.
    - Selden, Shih & Ren 2011 Biol. Lett.; Selden et al. 2013 Naturwissenschaften (cited via Wikipedia).
    - Living relatives (Commons): Nephila clavipes "sky" x2 (dorsal/side on web), Nephila inaurata (three-quarter), ventral golden orb-weaver (front/ventral).
    - no side or front view of the fossil (flattened compression); inferred from Nephila.
11. **Data problems**: none.

## Model log
- r0 (nh_orbweaver): 1628 tris; abdomen a thin cigar L/W 3.3 (real 1.62); 3-segment 5-sided stick legs; tufts as cylinders; bead eyes.
- r2 (final, standalone script on nh_ar_fossil_spider + new opt-in fine_legs): carapace 9.3:6.8 and abdomen 15.4:9.5 proportions; seven podomeres per leg, leg I 2.3 x body, gaiter setae brushes on tibiae II-IV, spines, two-row eye group, chelicerae, palps, spinnerets; mottled abdomen with pale band. Tris 1628 -> 6228.
