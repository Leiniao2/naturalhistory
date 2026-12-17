# Royal fern (Osmunda), plant id `osmunda`

Model target: **Osmunda regalis** (royal fern), adult clump with fertile fronds.

## 1 Identity
- Osmunda, family Osmundaceae, order Osmundales (leptosporangiate ferns). ~10 spp. (O. regalis Europe/Africa/Asia; O. spectabilis Americas).
- Look-alike: none closer; Osmundastrum (cinnamon fern) has separate whole fertile fronds. Source: en.wikipedia.org/wiki/Osmunda_regalis

## 2 Age
- PBDB Osmunda (genus as used in PBDB): first 241-237 Ma (Middle Triassic), 70 occurrences. Wikipedia: oldest fossils of Osmunda s.str. Paleocene; Osmundaceae from the Permian (Thamnopteris, Zalesskya).
- Game firstAge Permian: right for the family (description says "Osmunda and their kin"); kept.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Frond length | typically to 120 cm, exceptionally 400 cm | en.wiki O. regalis |
| Frond width | 30-40 cm | en.wiki |
| Clump | to 2 m tall (game description), about as wide as tall; old crowns build a fibrous trunk-like base to 1 m | en.wiki |
| plants.json | size 1.3, tall 1.2, wide 1.0, pose Upswept: fits a 1-2 m clump |

## 4 Life stages
- Sporophyte only. Fertile and sterile parts on the same frond: the top of many fronds is a contracted, rusty-brown panicle of sporangia (green when young, brown by summer). Modelled: adult clump, 70% with 2-3 central fertile fronds.

## 5 Body plan (measured on refs osmunda_side/04, osmunda_fert/03)
- Vase-shaped clump of 8-15 fronds from one crown; inner fronds near-erect (~65-75 deg), outer ones arching out (~45 deg) and drooping at the tip.
- Bipinnate: 5-9 pinna pairs to 30 cm, each with 7-13 pairs of oblong pinnules 2.5-6.5 x 1-2 cm, widely spaced (en.wiki). Stipe (bare stalk) ~1/4-1/3 of frond (photo fert/03: ~0.3).
- Pinna : frond length ~0.25-0.3; pinnae angled ~55-65 deg to the rachis (fert/03).
- Fertile panicle: top ~25-35% of the frond (fert/03: 0.3), pinnae reduced to clustered sporangia.

## 6 Surface
- Pinnules smooth, hairless when mature, veins prominent; young fronds golden-hairy. Geometry: pinnae as narrow blades (pinnules are normal-map scale at map size).

## 7 Colour
- Leaves pale to mid fresh green (#8DB860-ish, known), yellow-bronze in autumn. Stipe green-straw. Fertile panicle rusty brown (#A0602A-#C8742C, known; plants.json fruit #C8742C matches). Crown dark brown fibrous roots.

## 8 Growth habit
- Slow-growing, very long-lived crowns; fronds die back in winter (deciduous). Clonal clumps.

## 9 Ecology
- Wet woods, bogs, stream banks, acidic soils (en.wiki). Terrains FernPrairie/Wetland/Rainforest/Hill fine.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_side/04_OsmundaRegalis_jpg.jpg - side/three-quarter of a whole clump with fertile tips (CC BY-SA 3.0).
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_side/03_Osmunda_regalis_Royal_fern_01_jpg.jpg - side, roadside clump (CC BY-SA 4.0).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_fert/03_Osmunda_regalis_15_p_bot_osmu_rega_003_jpg.jpg - single fertile frond, flat (front view of the frond).
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_fert/01_Osmunda_regalis_fertile_leaf_jpg.jpg - fertile panicle close-up.
5. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_common/* - 1900s catalogue engravings of clumps (second independent source, side).
- No true top view found; inferred from the radial vase habit.
- Web: https://en.wikipedia.org/wiki/Osmunda_regalis ; https://paleobiodb.org/data1.2/taxa/single.json?name=Osmunda&show=app

## 11 Data problems
- None clear-cut. firstAge Permian is family-level (genus Osmunda s.str. Paleocene; PBDB Triassic); description already says "and their kin".

## Model status (2026-12-14, w00)
- Own shape AddRoyalFern (PlantShapesGround.cs): 8-11 pinnate fronds in a vase (inner steep, outer arching), stipe 0.24, 6 pinna pairs of narrow blades, 2-3 central fronds with rusty fertile tips, dark crown. Was the generic low star rosette. Draws its own spores (GroundDrawsOwn).
