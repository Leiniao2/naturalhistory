# Tamarisk, plant id `tamarix`

## 1 Identity
- Genus Tamarix (Tamaricaceae), ~50-60 spp., Eurasia and Africa; model target T. ramosissima / T. chinensis / T. gallica (saltcedar). Look-alikes: Myricaria (smaller, upright), Casuarina (tree, needle-like twigs).
- Sources: en.wikipedia.org/wiki/Tamarix ; Flora of China vol. 13 (Tamarix) ; USDA FEIS Tamarix spp. review.

## 2 Age
- Tamaricaceae pollen from the Paleogene (Eocene-Oligocene, Tamaricoid pollen) and Tamarix macrofossils Miocene (PBDB: Tamarix Neogene occurrences). Game Neogene: acceptable.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | 1-6 (8) m, usually 2-5 m shrub | FoC; FEIS |
| Leaves | scale-like, 1.5-3.5 mm, on green deciduous branchlets | FoC |
| Racemes | 2-7 cm, in terminal panicles, pink to white, flowers 2-3 mm | FoC |
- plants.json size 0.9, tall 1.0, wide 1.2 on Shrub scale: fine (drawn H ~1.35-1.6 s).

## 4 Sexes / stages
- Bisexual flowers; drawn ~55% of plants in flower (pink plumes on ~60% of tip sprays).

## 5 Body plan
- 3-5 slender reddish stems from the base in a loose vase, forking into long whippy branches; foliage as feathery, drooping sprays of thin branchlets hanging from the upper half of the branches; pink racemes at branch ends.

## 6 Surface
- Bark reddish-brown to purplish, older trunks grey and furrowed (normal map); foliage as thin strands.

## 7 Colour (known)
- Foliage grey-green / glaucous green (tint #B8D0B0); stems red-brown (accent #6e4436); flowers pink (blossom #F0A0C0) to white.

## 8 Posture
- Weeping/arching sprays (pose Droop in data, kept).

## 9 Ecology
- Riverbanks, salt flats, desert washes; salt glands on leaves; phreatophyte; invasive in SW USA. Terrains Desert/Wetland/Steppe ok.

## 10 References
- refs/tamarix_a/01 T. ramosissima in flower, side (Commons) - best side view of the feathery crown.
- refs/tamarix_c/01 T. gallica shrubs on a Mediterranean shore, side (second photographer, habit); b/01 T. chinensis small tree, side; a/02 pink racemes on branchlets, 3/4; a/03 dry-season shrub, front; b/02, b/03 trunk and bark; c/02, c/03 flowers with insects (close).
- No true top view; crown from above inferred from side views.

## 11 Data problems
- None.

## Model
- AddTamarisk + TamarBranch + TamarPlume (PlantShapesGround.cs): 3-5 reddish stems forking twice, weeping feathery sprays (axis + 5 pairs of side strands, plane tilted randomly) on the upper branches and at tips, pink in flower. ~2.3-2.6k tris/plant, tile 14.9k.
