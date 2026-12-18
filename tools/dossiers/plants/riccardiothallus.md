# Riccardiothallus devonicus, plant id `riccardiothallus`

## 1 Identity
- Riccardiothallus devonicus C.Q.Guo, D.Edwards, P.C.Wu, Duckett, Hueber & C.S.Li 2012; simple thalloid liverwort, placed in Aneuraceae (Metzgeriales).
  Look-alike: living Riccardia / Aneura (greasewort). Sources: Guo et al. 2012, Rev. Palaeobot. Palynol. 176-177: 35-40 (abstract via orca.cardiff.ac.uk/id/eprint/32479);
  Söderström et al. 2014 Phytotaxa 170(2) (plazi treatment 03A88F5E875FFFDA82C2469CFD0E7644).

## 2 Age
- Posongchong Formation, Yunnan; Early Devonian, Pragian (407-411 Ma). Game Dev-Dev: matches.

## 3 Size
- Abstract: thallus flat, regularly bifurcating, ecostate (no midrib), multilayered, entire margins. Width not in the abstract;
  inferred from Riccardia: ribbons ~0.5-2 mm wide, branch systems 1-3 cm. Game: Moss form, size 0.7 (cushion radius size*0.04*m).

## 4 Sexes / stages
- No reproductive organs known on the fossil. Model the sterile thallus.

## 5 Body plan
- Prostrate, narrow, flat ribbons forking regularly (dichotomous, several orders), tips rounded, slightly notched (inferred from Riccardia).
  No leaves, no midrib. Living Riccardia forms dense overlapping mats (photos 01-03).

## 6 Surface
- Smooth, glossy (living relatives); no geometry-level texture.

## 7 Colour
- Inferred from Riccardia: bright to mid yellow-green, glossy. Tint #A8D480 kept.

## 8 Posture
- Flat on damp soil, tips lifting slightly; mats.

## 9 Ecology
- Damp river-plain soil among early vascular plants (Posongchong flora). Terrains Mossland, Wetland: fine.

## 10 References ($S/w_ground/refs_riccardiothallus_liv, Wikimedia Commons)
- No Commons image of the fossil itself (search "Riccardiothallus" returned 0).
- 02 Riccardia chamaedryfolia mat on rock (3/4 top); 03 Riccardia aequicellularis (top, dense mat); 01 R. cochleata (side, low);
  04 Riccardia herbarium/AM specimen. Side view: a prostrate mat, so the top view is the one that matters.

## 11 Data problems
- None found.

## Model log (mi-g, 2026-12-17)
- r1 generic Thalloid (EarlyPlantShapes Thallus): sparse 4-7-lobe stars, dark L(Moss) green ignoring the light tint, raised midrib. Scores: proportions 1, silhouette 1, anatomy 1, colour 0.
- r3: own shape AddRiccardiothallus (PlantShapesGround.cs): 9-11 overlapping flat ecostate ribbons forking 3 times (±0.38 rad), rounded notched tips, tint colour.
  Scores: 2/2/2, colour 2, refinement 1-2. Tile 22216 -> 26668 tris. Unverified in-game.
