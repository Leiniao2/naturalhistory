# Horsetail (Equisetum), plant id `equisetum`

Model target: **Equisetum arvense** (field horsetail), the commonest and most recognisable species; sterile shoots with branch whorls, plus spring fertile stems.

## 1 Identity
- Equisetum, Equisetaceae, Equisetales (Polypodiopsida s.l.). 18 accepted spp. (POWO, via en.wiki), ~25 by some authors.
- Look-alikes: other Equisetum (E. telmateia larger; E. hyemale unbranched evergreen "scouring rush").

## 2 Age
- Oldest remains of modern Equisetum: Early Jurassic (en.wiki Equisetum). Game firstAge Jurassic: correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | most spp. 20-150 cm; E. arvense sterile shoots 10-60 cm | en.wiki Equisetum; en.wiki E. arvense |
| Giants | E. giganteum ~5 m, E. myriochaetum >8 m | en.wiki |
| Stem | hollow, 6-40 ridges; E. arvense 3-5 mm thick | en.wiki |
| plants.json | size 1.0, tall 1.0, wide 1.0 |

## 4 Life stages
- E. arvense: fertile shoots in early spring, unbranched, pale brown, non-green, with a terminal cone 1-4 cm; then green sterile shoots. Modelled: sterile shoots always, 1-2 fertile stems in half of the clumps when cones are shown.

## 5 Body plan (measured on equis_c/04, equis_d/02)
- Sterile shoot: straight jointed stem, ~8-12 internodes; whorls of 6-18 slender, 4-angled, unbranched branches from about the 3rd node up; branches longest low (~0.3-0.4 x shoot height), shortening upward, ascending ~30-45 deg from the stem: a narrow pyramid / bottlebrush ("horse's tail").
- Fertile shoot: thicker, succulent, 10-25 cm, with loose dark-toothed sheaths and a blunt ovoid cone ~0.15-0.2 x stem height.
- Clump: shoots scattered from creeping rhizomes, not a dense tuft.

## 6 Surface
- Ridged, silica-rough stems; sheaths with dark teeth at every node (geometry: dark band at each joint); ridges normal-map scale.

## 7 Colour
- Sterile shoots bright mid-green (#6AA040-#8CC060, known); sheath teeth black-brown. Fertile stems pale buff/flesh (#D8C0A0) with dark sheath teeth; cone grey-brown to tan.

## 8 Growth habit
- Perennial, deciduous shoots; spreads by deep rhizomes; forms loose colonies.

## 9 Ecology
- Damp meadows, ditches, banks, disturbed ground, arctic tundra. Terrains Wetland/FernPrairie/Plain/Tundra fit.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_c/04_Equisetum_arvense_126536963_jpg.jpg - side, sterile shoot with whorls.
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_d/02_Equisetum_telmateia_Fall_tsche_20200526_2_jpg.jpg - side, large sterile shoot (second photographer, related sp.).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_d/04_Equisetum_telmateia_Fall_tsche_20200507_jpg.jpg - oblique-top of a colony.
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_c/02_Equisetum_arvense_271_JPG.jpg - fertile stem with cone, side.
5. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_b/02-04 - E. hyemale stands (unbranched type).
- No strict top view; colony view (3) is oblique from above.
- Web: https://en.wikipedia.org/wiki/Equisetum

## 11 Data problems
- None.

## Model status (2026-12-14, w00)
- Own shape AddFieldHorsetail (PlantShapesGround.cs): 4-5 jointed sterile shoots (6 nodes, dark joint bands) with 7-branch ascending whorls from the 3rd node; sometimes 1-2 pale fertile stems with a cone. Was the generic Jointed (smooth green cones with a cone on top).
