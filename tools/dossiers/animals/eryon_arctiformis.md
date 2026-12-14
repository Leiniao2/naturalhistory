# Eryon arctiformis - model Eryon

1. **Identity**: Eryon arctiformis (Schlotheim 1820), Eryonidae, Polychelida (Decapoda); group Lobster. Flat, broad-bodied Solnhofen lobster; closest living look-alikes: deep-sea polychelid lobsters (Polycheles, Willemoesia).
2. **Age**: Late Jurassic, Tithonian (~150 Ma), Solnhofen/Eichstätt Plattenkalk. Game Jurassic-Jurassic: OK.
3. **Size**: genus "around 10 cm" total (Wikipedia Eryon); sold/museum specimens 6-11.5 cm (FossilEra listings 2.4-4.5 in). Game sizeCm 12 and text "10-15 cm" too high -> **sizeCm 12 -> 10**, text "about 10 cm".
4. **Sexes**: no reliable dimorphism figured; generic adult.
5. **Body plan** (measured on refs/01, 03, 07, 08, dorsal fossils): carapace subrectangular-subcircular, length ~= width (Treatise Online: "length about equal to width"), median carina + two narrow carinae; front margin concave with small eyes in orbital notches at the corners; lateral margins cut by deep notches with forward-pointing spines; hind margin concave. Abdomen + tail fan ~= carapace length, root ~0.5 carapace width, tapering, 6 tergites with pointed pleura; tail fan: pointed telson + 2 pairs of oval uropods with spiny margins. First pereiopods long, slender, chelate, about carapace length, curving forward along the carapace sides with fingers curved inward; pereiopods 2-4(5) small, chelate, mostly hidden under the carapace. Short antennae with broad scales.
6. **Surface**: granular cuticle, marginal and carinal spines (geometry); granulation in the normal map.
7. **Colour**: unknown (fossils); inferred sandy orange-brown like living polychelids.
8. **Posture/movement**: benthic crawler on lagoon floor, trackways (Mortichnia) end at bodies. mapStyle Swim (seabed crustacean convention), pivot centre: OK.
9. **Ecology**: scavenger / particle feeder.
10. **References** (Commons): refs/01 Eryon cuvieri Solnhofen (dorsal, best overall outline); refs/03 Solnhofen Titoniano (dorsal); refs/07 WDC (dorsal, oblique claws); refs/08 3783 (dorsal, oblique light); refs/04 ROM DSC09989 (museum, dorsal); refs/02 20170301 (crushed, lateral-ish limbs); refs/06 Tithonian (legs spread). Sources: several museums/collectors (WDC, ROM, private). No side or front view possible from flat fossils: inferred from living Polycheles (low dome, flat underside). Treatise Online Polychelida (journals.ku.edu) for carapace.
11. **Data problems**: sizeCm 12 -> 10 and "10-15 cm" -> "about 10 cm" (fixed in species.json, 9 translations, prompts.json, existing_species.txt copies). tools/newspecies/batch2/jurassic.json (generation source) still says 10-15 cm.

## Model notes (2026-12-13)
r0: superelliptic slab (box from front/top), triangle teeth stuck on, abdomen a tapering tube. Rebuilt: carapace as a low domed shield over a polar outline (concave front, 5 forward spines a side, concave rear) with median/lateral carinae; flattened 6-segment abdomen with pleural lobes and tergal spines; telson + 4 oval uropods; sickle first chelipeds with two curved fingers; 4 short leg pairs; antennae with scales. 6864 -> 12596 tris.
