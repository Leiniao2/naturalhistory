# Chloranthus, plant id `early_flowers`

Model target: **Chloranthus spicatus** (pearl orchid, 金粟兰), the yellow-flowered species (plants.json blossom #E0C83A); the white-spiked C. japonicus is the genus's other familiar face.

## 1 Identity
- Chloranthus, Chloranthaceae, Chloranthales (an early-diverging angiosperm lineage). 14 spp. (en.wiki), E and SE Asia.
- Look-alikes: Sarcandra glabra (same family, red berries), C. japonicus (4 whorled leaves, one white spike).

## 2 Age
- Chloranthaceae-type pollen (Asteropollis, Clavatipollenites) from the Early Cretaceous (~130 Ma, Barremian-Aptian); fossil flowers (Asteropollis plant) from Portugal and North America (description). Game firstAge Cretaceous: correct for the family. Genus Chloranthus itself has no secure fossil before the Cenozoic - the entry stands for the family, which the description states.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | 30-60 cm subshrub | Flora of China via zhiwutong / Flora Malesiana portal |
| Leaves | elliptic to obovate-elliptic, 5-11 x 2.5-5.5 cm, crenate-serrate, 6-8 vein pairs | FoC |
| Inflorescence | terminal panicle of 10-20 ascending spikes 2-5 cm | FoC |
| Flowers | tiny, yellowish-green, fragrant, no petals | FoC; en.wiki |
| Fruit | 4 x 2 mm, green-yellowish | FoC |
| plants.json | size 1.0 (Flower form) |

## 4 Life stages
- Bisexual flowers; fruit tiny drupes. Modelled: flowering plant.

## 5 Body plan
- 2-4 erect jointed stems (nodes swollen), leaves opposite and decussate on short petioles, held near horizontal; terminal panicle of bead-like flower spikes.
- Leaf length : plant height ~0.15-0.2 (FoC); model ~0.3 (enlarged so the leaves read at map scale).
- C. japonicus (refs, genus comparison): unbranched reddish stems, 4 leaves in a whorl at the top, one white bottlebrush spike.

## 6 Surface
- Leaves glossy, toothed (teeth normal-map scale).

## 7 Colour
- Leaves mid-dark glossy green (#3A6A2A); stems green; flowers yellow to yellow-green (#E0C83A blossom, known). C. japonicus: purple-red stems, white stamens.

## 8 Growth habit
- Evergreen subshrub, cultivated for its fragrant flowers (tea scenting).

## 9 Ecology
- Moist forest understorey, valleys, E Asia. Terrains (FernPrairie, Plain, Hill, Rainforest) acceptable.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/chlor_d/03_Chloranthus_japonicus_kz03_jpg.jpg - side, clump of C. japonicus (genus; white spikes).
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/chlor_d/02_Chloranthus_japonicus_kz01_jpg.jpg - side (same photographer).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/chlor_d/01_Chloranthus_japonicus_JPG.jpg - oblique-top, flowering clump (second source).
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/chlor_d/04 - single emerging shoot, close.
- No Commons photos of C. spicatus found by the fetch tool; C. spicatus measurements from FoC text. Missing: C. spicatus side/top photos.
- Web: https://en.wikipedia.org/wiki/Chloranthus ; https://zhiwutong.com/latin/Chloranthaceae/Chloranthus-spicatus-Thunb-Makino.htm ; https://portal.cybertaxonomy.org/flora-malesiana/cdm_dataportal/taxon/906306b5-88f0-49d8-ad35-8de8c7281a7d

## 11 Data problems
- id "early_flowers" is a legacy id for Chloranthus; not renamed (id renames are structural). Otherwise none.

## Model status (2026-12-14, w00)
- Own shape AddChloranthus (PlantShapesGround.cs): the old herb (lanceolate leaves) reworked - swollen joints, 4 decussate pairs of broad elliptic (ovate-cut) leaves held flat, 3-4 bead spikes of yellow flowers per stem. The shared HerbChloranthus (PlantFlowers.cs, not editable) is unchanged.
