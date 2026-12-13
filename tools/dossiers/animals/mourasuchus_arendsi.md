# Mourasuchus arendsi - dossier

## 1. Identity
- *Mourasuchus arendsi* Bocquentin-Villanueva 1984; "duck-faced caiman". Crocodylia, Alligatoridae, Caimaninae.
- A giant caimanine with an extremely long, broad, dorsoventrally flattened skull, ~40 small conical teeth a side, weak slender U-shaped mandible; inferred gulp/filter feeder.
- Closest living look-alike: broad-snouted caiman (*Caiman latirostris*) / yacare caiman for body, skin and colour.

## 2. Age
- Genus: Middle-Late Miocene, ~16-5.3 Ma (Wikipedia; PBDB genus range Aquitanian-Piacenzian 23-2.6 Ma incl. doubtful records). M. arendsi: Urumaco Fm (Venezuela), Solimoes Fm (Brazil), Late Miocene.
- Game: firstAge/lastAge Neogene - OK.

## 3. Size
- Skull of M. arendsi 90 cm (Wikipedia, Cidade et al.).
- Body length: 2020 estimate ~6.3 m for M. atopus (skull 74 cm) and up to 9.5 m for M. amazonensis, which scales to ~7.5 m for arendsi; 2022 revision (Paiva et al.) gives only 3.8-4.8 m for arendsi.
- Game sizeCm 900: at the top of the older estimates, about 2x the 2022 one. **Uncertain, not changed** - see section 11.

## 4. Sexes and life stages
- Not known; modelled as a large adult. Crocodylians: males larger, otherwise alike.

## 5. Body plan and proportions
Measured on the skeletal reconstructions "Mourasuchus specimens" (Wikimedia, CIAAP-1297 holotype and IVIC-P-2907) and Armin Reindl's size charts (2021 Pebas crocodilians, 2022 M. atopus):
- skull length : total ~0.20-0.24 (CIAAP-1297 0.24, IVIC-P-2907 0.22, Reindl 0.20). Model 0.22.
- forelimb at 0.30, hip at 0.51 of total from snout tip; tail ~0.49. Model: 0.30 / 0.53 / 0.48.
- skull in dorsal view (M. pattersoni holotype, Cidade et al. 2017): a long trapezoid, width/length ~0.27 near the broadly rounded tip, ~0.33 mid-snout, ~0.45 across the flared quadratojugal corners. Model 0.26 / 0.30 / 0.46.
- side view: snout very thin (depth ~0.07 of skull length at the tip), deepening to ~0.17 at the skull table; flat dorsal skull line. Small orbits close together on the skull table near its back.
- body: typical caiman, wide, resting height/length ~0.09 (model 0.091). Sprawling, plantigrade, 5 fingers / 4 toes, short limbs.
- tail long, laterally flattened, with a double then single crest of scutes.

## 6. Surface
- Osteoderm rows on neck, back and tail (geometry: keeled scutes, nuchal pairs, tail crests); pebbly flank scales and rectangular belly scales (normal map / small displacement). Smooth bony bill.

## 7. Colour (inferred from living caimans)
- Dark olive-grey above with darker cross-bands, paler olive flanks, cream-yellow belly and lower jaw; yellowish iris with slit pupil; pale teeth; dark claws.

## 8. Posture and movement
- Sprawling crocodylian; rests on belly, swims with tail. Map: mapStyle Ground, mapLegs 2, mapHip 0.18 (unchanged, same as the old model).

## 9. Physiology and ecology
- Freshwater rivers, lakes and swamps of the Pebas/Urumaco wetlands. Probable gulp-feeder of small prey; a gular pouch is speculative (modelled as a soft throat between the jaws only).

## 10. References
- side, skeletal: https://commons.wikimedia.org/wiki/File:Mourasuchus_specimens.png (several specimens, lateral + skull dorsal)
- side, silhouette: https://commons.wikimedia.org/wiki/File:Mourasuchus_atopus_size.jpg (Reindl 2022)
- side, silhouette: https://commons.wikimedia.org/wiki/File:Pebas_Crocodilians.jpg (Reindl 2021)
- top (skull): https://commons.wikimedia.org/wiki/File:Mourasuchus_pattersoni_-_skull_-dorsal_view_-_Urumaco_Formation_-_Venezuela.jpg
- front/head-on: no Mourasuchus front view found; Caiman yacare head-on photo (https://commons.wikimedia.org/wiki/File:056_Yacare_caiman_in_Encontro_das_%C3%81guas_State_Park_Photo_by_G.jpg) for the body, front of skull inferred from the dorsal skull + lateral skeletal.
- three-quarter: Caiman yacare (https://commons.wikimedia.org/wiki/File:Brillenkaiman_Caiman_yacare.jpg); no three-quarter restoration of Mourasuchus found.
- text: https://en.wikipedia.org/wiki/Mourasuchus ; PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Mourasuchus&show=app
- second dorsal skull source: CIAAP-1297 / pattersoni dorsal outlines in "Mourasuchus specimens" agree with the photo (trapezoid, flared back).

## 11. Data problems
- sizeCm 900 and description "perhaps 8 to 10 m": older estimates (~7.5 m for arendsi by skull scaling, 9.5 m for M. amazonensis) vs 2022 revision 3.8-4.8 m. Left unchanged; flagged for the user.
- ages, habitats, map fields: OK.

## Model notes (2026-12-12)
- Rebuilt tools/blender/mourasuchus_arendsi.py as a lofted single-tube croc (helpers adapted from american_alligator.py; no shared builder used): duck-bill skull per section 5, fused sprawling legs, sculpted osteoderms, ~80 small teeth, dorsal eyes, tip naris. LOD0 18.0k tris (hero).
