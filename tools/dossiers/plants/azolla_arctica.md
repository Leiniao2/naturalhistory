# Azolla arctica, plant id `azolla_arctica`

## 1 Identity
- Azolla arctica Collinson et al. 2009 (Rev. Palaeobot. Palynol. 155: 1); Salviniales, mosquito fern of the Eocene Azolla event.
## 2 Age
- Early-Middle Eocene (~49 Ma), Lomonosov Ridge (ACEX cores). Game Pal-Pal: fine.
## 3 Size
- Floating fronds ~1-2 cm of tiny overlapping bilobed leaves, forming dense mats (as living Azolla; refs2_azolla_arctica A. filiculoides).
## 5 Body plan
- A fern: no flowers. Mats of small branched fronds.
## 6-7 Colour
- Green, reddening in sun/cold; tint #C88060 (reddish).
## 10 References
- refs2_azolla_arctica/01-04 Azolla filiculoides (top views of mats, red-green). No fossil image.
## 11 Data problems
- form was WaterLily (flowering pads): fixed to FloatingFern in tools/flora/plants.py (plants.json regenerated; validate: no new errors).
## Model log (mi-g2, 2026-12-17)
- r1 shared WaterLily form: generic notched pads, 1-2 flowers coloured with the plant's leaf tint (green petals, dark sepals) - the shared bug: AddWaterLilies (EraFloraMeshes.cs, not my file) is passed plant.Tint, not the blossom. Specimen 14574 tris. A fern drawn with water-lily flowers: wrong.
- r2 per-id case using the Azolla mat (AddAzolla) with its reddish tint. Scores 2/2/2. Specimen 9774, tile 40800 (over 30k: the shared
  AddAzolla mat; left). Unverified in-game.
