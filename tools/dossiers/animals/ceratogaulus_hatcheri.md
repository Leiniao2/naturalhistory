# Ceratogaulus hatcheri (horned gopher)

## 1. Identity
- *Ceratogaulus hatcheri*, horned gopher; Rodentia, Aplodontioidea, Mylagaulidae.
- A burrowing mylagaulid rodent, the only horned rodent and the smallest horned mammal.
- Closest living look-alike: mountain beaver *Aplodontia rufa* (same superfamily): low, rounded, near-neckless body, very short legs, stub tail, tiny eyes and ears.

## 2. Age
- Genus 16.3-5.3 Ma (Wikipedia); *C. hatcheri* Late Miocene - earliest Pliocene, Great Plains (Nebraska, Kansas). Game: Neogene-Neogene. OK.

## 3. Size
- About 30 cm long (Wikipedia; h2g2). Largest mylagaulid by cranial size (Hopkins 2005). Mass not published (inferred ~1-2 kg from Aplodontia-like build). sizeCm 30: OK.

## 4. Sexes and life stages
- Horns not sexually dimorphic (Hopkins 2005). One adult form modelled.

## 5. Body plan and proportions (Horsfall 1913 restoration, side; Aplodontia photos side/front/top)
- Body length : back height ~2.5 : 1 (Horsfall ~0.40, Aplodontia ~0.38). Model (without horns) ~0.41.
- Legs very short, mostly hidden in fur; belly clearance ~0.08-0.10 of height. Model 0.107.
- Neck: almost none (shortened cervical vertebrae, Wikipedia/Hopkins).
- Head: broad, robust, wedge-shaped, ~0.25 of total length; blunt muzzle.
- Horns: paired, side by side, on the posterior ends of the nasal bones (just in front of the eyes), rising dorsally, perpendicular to the palate, slightly diverging; thick and broad, flattened front-to-back (Hopkins 2005; AMNH skull photo). Height ~0.4 skull length.
- Forefeet: short forelimbs, paddle-like forepaws with long, curved, spatulate digging claws (5).
- Eyes tiny (small optic foramen, poor vision). Ears tiny (inferred from Aplodontia).
- Tail short, stubby (Horsfall; Aplodontia nearly tailless).
- Back highest at mid-back/rump, rounded.

## 6. Surface
- Dense short fur (inferred). Normal map: fur. Horns bony (sheath unknown), claws keratin.

## 7. Colour (inferred)
- Sandy/greyish brown like Aplodontia and grassland burrowers; paler belly; horns and claws dark brown.

## 8. Posture and movement
- Slow quadrupedal walk, low to the ground; scratch-digger; colonies of burrows on open plains. mapStyle Ground, mapLegs 2.
- mapHip 0.29 was for the old long-legged model; new model's hips are low: set 0.16.

## 9. Physiology and ecology
- Herbivore (roots, tubers, grasses), fossorial; horns probably for defence (Hopkins 2005), not digging.

## 10. References
- Side (+front of 2nd animal): R. Bruce Horsfall 1913 restoration, Commons "Nsthornedgopher-hlmwh-rbh13.jpg".
- Front / three-quarter: 1931 restoration "Burrowing Ceratogaulus.jpg" (Commons).
- Skull with horns, lateral-oblique: "Ceratogaulus AMNH.jpg" (Commons).
- Skeleton: "Ceratogaulus hatcheri NMNH.jpg" (Commons; download rate-limited, not viewed).
- Living relative Aplodontia rufa, iNaturalist research-grade photos: side (gravel), front (in crate), top-oblique, three-quarter.
- Hopkins 2005, Proc. R. Soc. B, https://pmc.ncbi.nlm.nih.gov/articles/PMC1559849
- https://en.wikipedia.org/wiki/Ceratogaulus
- No true dorsal view of Ceratogaulus found (searched Commons + web); top view inferred from Aplodontia.

## 11. Data problems
- mapHip 0.29 -> 0.16 (to match the low-slung model). Others OK.

## Face (face rework, 2026-12-14)
- Refs: front = Horsfall 1913 restoration (rear animal, head-on) + Aplodontia rufa iNaturalist photo (in crate, head-on); side = Horsfall 1913 (front animal, profile) + Aplodontia iNaturalist profile photo.
- Landmarks: wedge-shaped head tapering to a blunt rounded muzzle, top profile sloping gently to the nose; nose pad at the muzzle front; small eyes mid-way along the head, heavy-lidded under a low brow; small rounded ears low on the side of the head behind the eye; full cheeks and puffy whisker pads; long pale whiskers; orange upper incisors just visible under the lip; paired horns side by side in front of the eyes.
- Old model: bulbous hippo-like muzzle, no ears, bead eyes high on the head, no mouth/incisors/whiskers (front 0, side 0).
- New: snout_r 0.09x0.072 -> 0.045x0.040, head_len 0.19 -> 0.20, head_pitch 12 -> 8, jaw 0.75 -> 0.5, eye_t/u 0.42/0.45 -> 0.50/0.36, eye_r 0.010 -> 0.012; species-script face parts (whisker pads, brow ridges, cheeks, chin, nose bridge, small round ears), crisp rhinarium with nostrils, philtrum, two orange incisors, 8 whiskers. Front and side now match the references (face 2).

## Round 2026-12-28 (batch re-audit, 5 rounds)
Refs now viewed: Commons "Ceratogaulus hatcheri NMNH.jpg" (skeleton, side-3/4: big skull ~0.28 of length, horns on
the nasals ahead of the eyes, arched back), "Nsthornedgopher-hlmwh-rbh13.jpg" (Horsfall 1913, side + front),
"Ceratogaulus AMNH.jpg", "Burrowing Ceratogaulus.jpg" (fetched via the Wikipedia media list); Aplodontia rufa
iNaturalist obs (front face 4667706-series file 02, side 07).
- Face: the muzzle was a long, narrow, drooping mouse snout; Aplodontia/Horsfall faces are blunt and broad:
  snout_r (0.045, 0.040) -> (0.062, 0.055), head_r (0.125, 0.10) -> (0.13, 0.105), head pitch 8 -> 12 deg,
  head_len kept ~0.205 (skull large, NMNH).
- Horns thicker at the base (r 0.028 -> 0.035), as the broad bony horn cores.
- Body surface was lumpy (shag 0.003 + fur bake): shag 0.0012 and quality.json detail fur -> skin (smooth short coat).
- Body tris budget 3800 -> 3000 (LOD0 13812 -> 11732, most of the rest is claws and whiskers).
