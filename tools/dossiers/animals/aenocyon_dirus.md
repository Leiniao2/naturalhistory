# Aenocyon dirus (dire wolf), model AenocyonDirus

1. **Identity**: Canidae; a separate lineage from Canis lupus that split ~5.7 Ma (Perri et al. 2021, Nature). Look-alike: grey wolf.
2. **Age**: ~250 ka to ~13 ka, Americas (PBDB; Dundas 1999). Game: Quaternary OK.
3. **Size**: ~1.5 m head-body, shoulder ~0.8 m, 60-68 kg - about the largest grey wolves but heavier-headed (Anyonge & Roman 2006). sizeCm OK.
4. **Sexes / stages**: no reliable sexual dimorphism known from Rancho La Brea samples beyond size; no forms possible.
5. **Body plan** (refs/02 restoration skeleton side; refs/04 + refs/07 mounted skeletons; refs_head/01 skull side; refs2/01 NPS illustration side; refs2/02 Perot Museum; refs/06 Wikipedia restoration side): wolf-like but larger, broader skull with a deep, massive muzzle and big carnassials, slightly shorter distal limbs than a grey wolf, bushy tail.
6. **Surface**: fur (inferred).
7. **Colour**: unknown; Perri et al. 2021 suggest a reddish-brown look for a lineage isolated in warm America (speculative; 2025 "de-extinction" white animals are edited grey wolves, not evidence). Model: reddish brown, dark lower legs, tan muzzle (follows refs/06).
8. **Posture/movement**: cursorial pack hunter. mapHip 0.48 OK.
9. **Ecology**: hunter of horses, bison; many died in the La Brea tar pits.
10. **References** (Commons): refs/02 restoration skeleton (side, best); refs_head/01 skull (side); refs2/01 NPS illustration (side, grey); refs/06 C. dirus wiki restoration (side, red); refs2/02 Perot Museum (three-quarter); refs/04 mount (front-quarter). No top view.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 3 rounds: pale tan (coat 0.62) with a thin fox snout -> reddish-brown (0.44,0.25,0.12 linear) with dark lower legs and a tan muzzle; heavier, deeper muzzle (snout_r 0.036/0.04 -> 0.046/0.054, head_len 0.29 -> 0.32, jaw 1.25), neck ruff, bushy hanging tail (droop 0.8 -> 0.55). Round 2 was too dark and bear-headed (fixed in round 3). 30000 tris unchanged. Left: final mane colour tweak (dark crest -> brown) exported without a re-render; colour inferred. Unverified in-game.

## Rework 2026-12-28 (model-iterate)
References added (Commons thumbnails): "Canis lupus & Aenocyon dirus" (grey wolf vs dire wolf skeletons, side),
"Canis dirus skull" (lateral, dorsal, ventral), "Aenocyon dirus Page" (running mount, three-quarter),
"C. dirus wiki" (size silhouette, side), Knight 1922 "Canis dirus" (pack restoration); face reference: grey wolf
face photos (canis_lupus dossier). No top view; skull dorsal view used for head width.
Old model: generic nh_neo_quad body and ball-nosed tube head, bear-like (face 0), 30000 tris. Now built on the
canid kit in canis_lupus.py (see that dossier) with dire-wolf proportions: withers 0.80 m as in large wolves,
trunk 5% longer and 8% wider, chest floor 1.5 cm lower; limb radii x1.15, carpus 0.125 m and hock 0.19 m
(wolf 0.14 / 0.205: relatively shorter metapodials); skull 0.31 m (wolf 0.28), 10-12% broader with a higher
crest, deeper and wider muzzle and jaw; ears relatively smaller (0.31 HL); reddish-brown coat (inferred), buff
cheeks/throat, dark-tipped tail. mapHip 0.48 -> 0.47. LOD0 30000 -> ~11.6k tris. Colour remains inferred.
