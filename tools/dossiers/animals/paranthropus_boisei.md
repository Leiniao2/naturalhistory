# Paranthropus boisei (Nutcracker Man), model ParanthropusBoisei

1. **Identity**: Hominidae, Paranthropus boisei (OH 5 "Zinj", KNM-ER 406, KNM-ER 732), the hyper-robust East African australopith. Look-alike: P. robustus (smaller), P. aethiopicus.
2. **Age**: ~2.3-1.34 Ma (Wood & Constantino 2007; Domínguez-Rodrigo et al. 2013). Game Neogene-Quaternary: only the earliest specimens approach the Gelasian boundary (2.58 Ma, Quaternary) - all known boisei are Quaternary; firstAge Neogene is strictly wrong but kept (the game likely treats Pliocene-Pleistocene transition loosely) - flagged for the user.
3. **Size**: males ~137 cm 49 kg, females ~124 cm 34 kg (McHenry 1992). sizeCm 135 OK.
4. **Sexes / stages**: strong dimorphism (crest mainly in males). Model = adult male; female not modelled (no femaleModel) - noted.
5. **Body plan** (Wikipedia "Paranthropus boisei"; OH 5 / KNM-ER 406 casts; OH 80 and KNM-ER 47000 postcrania, Domínguez-Rodrigo 2013; Kennis/Gurche restorations from memory of published photos - no image downloaded): small braincase ~500-550 cc with a sagittal crest; the widest flattest face of any hominin, cheekbones flaring forward and out ("dished"), flat nose sunk between them, very deep massive mandible, huge molars, no chin; robust forearms, long arms, short legs (hip ~0.44 S).
6. **Surface / 7. Colour**: hair coat over the body (inferred, all restorations), dark brown; bare dark face, hands and feet. Inferred.
8. **Posture/movement**: biped with some climbing ability. mapHip 0.47 -> 0.44 (the new body's hip-joint fraction).
9. **Ecology**: C4 grass/sedge diet (isotopes, Cerling et al. 2011); game Herbivore, habitats Wetland/Savanna OK.
10. **References**: no Commons images obtained (Commons fetches rate-limited and hung). Missing: all photo views (noted); built from skull literature.
11. **Data**: mapHip 0.47 -> 0.44 (fixed). firstAge Neogene doubtful (flagged).

## Model review 2026-12-28 (b06), 4 rounds
- r0: nh_hominin_aus on the afarensis body: a horn-like crest spike, two ball cheeks, a ball jaw, pop-out eyes; boxy dark "suit" body; 13360 tris. Face 0, silhouette 1, anatomy 1.
- New script: nh_neo_hominin human_body with australopith proportions (leg 0.44, arm 0.49, forearm 0.92, shin 0.86, wide hips 0.13, belly 1.18, no wrap) + homo_erectus.hominin_head with params vault 0.74, crest 1.0 (low ridge + temporalis), cheek 2.0 (flared forward), jaw 1.45, prog 1.2, flat nose with nostril plugs, brown sclera, fur down to the brow, jaw/side face hair; full-body hair coat (install fur: displaced, mottled dark brown, bare hands and soles).
- r4: 20919 tris (budget ~20k). Scores: proportions 2, silhouette 2, anatomy 2, face 2 (broad dished face, low crest, flat nose, massive jaw, deep eyes), posture 2, surface 1 (coat reads as smooth suit, no shag), colour 2. Unverified in-game; no photo comparison possible.
