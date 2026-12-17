# Clubmoss (Lycopodium), plant id `lycopodium`

Model target: **Lycopodium clavatum** (stag's-horn / running clubmoss).

## 1 Identity
- Lycopodium, Lycopodiaceae, Lycopodiales, Lycopodiopsida. ~15-40 spp. depending on genus split (Spinulum, Diphasiastrum etc.).
- Look-alikes: Spinulum annotinum, Diphasiastrum; spikemoss (flattened shoots, heterosporous).

## 2 Age
- Lycopodiaceae-like fossils (Lycopodites) from the Devonian/Carboniferous; game firstAge Carboniferous with the description "lineage goes back to the Carboniferous": acceptable. PBDB has few genus-level records.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Creeping stem | to 1 m+, rooting at intervals | en.wiki L. clavatum |
| Upright shoots | 5-15 cm, much branched | en.wiki |
| Leaves | 3-5 x 0.7-1 mm, hair-tipped | en.wiki |
| Strobili | 2-3 cm x 5 mm, yellow-green, 1-3 (often 2) on a peduncle ~5-12 cm | en.wiki; refs lyco_c/04 |
| plants.json | size 1.0, tall 1.0, wide 1.0 |

## 4 Life stages
- Homosporous sporophyte; gametophyte subterranean (not shown). Fertile shoots carry stalked cones (Jun-Aug, yellow when shedding spores). Modelled: ~45% of shoots fertile when cones are shown.

## 5 Body plan (measured on lyco_c/01-02, lyco_d/04)
- Runners on the ground; upright shoots every ~5-15 cm along them; each shoot forks low (~1/3) into 2-3 ascending branches (~20-30 deg from vertical). Shoot thickness with leaves ~8-12 mm on 10-15 cm height (ratio ~0.08). Peduncle ~= shoot height, cones paired.

## 6 Surface
- Dense spiral needle-leaves with white hair tips: a bristly bottlebrush outline (geometry: jagged half-twisted sleeve); hairs normal-map scale.

## 7 Colour
- Bright yellow-green to mid green (#7FA848-#98C878, known); cones pale yellow-green turning yellow (#E8D060); peduncles pale yellowish-green.

## 8 Growth habit
- Evergreen, clonal, slowly spreading along runners in heath, open woods, moorland.

## 9 Ecology
- Acid, nutrient-poor soils; heath, conifer woods, montane grassland; tundra edges. Terrains (FernPrairie, Hill, Tundra, Rainforest) fine (tropical montane varieties exist).

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/lyco_c/02_Lycopodium_clavatum_kz06_jpg.jpg - side, upright fertile shoots with cones on peduncles.
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/lyco_c/01_Lycopodium_clavatum_151207_jpg.jpg - side/three-quarter, bushy sterile shoots.
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/lyco_c/04_Strobili_of_Lycopodium_clavatum_jpg.jpg - paired cones close-up.
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/lyco_d/04_Spinulum_annotinum_creeping_shoot_jpg.jpg - creeping runner with shoots (related sp., second source, oblique-top).
5. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/lyco_d/01..03 - L. (Spinulum) annotinum, side views.
- No strict top view; runner layout inferred from lyco_d/04.
- Web: https://en.wikipedia.org/wiki/Lycopodium_clavatum

## 11 Data problems
- None clear-cut.

## Model status (2026-12-14, w00)
- Own shape AddStaghornClubmoss (PlantShapesGround.cs): 2-3 runners with 4-5 upright bristly shoots each, forking low into ascending branches; fertile shoots carry a peduncle with 1-2 slim yellow cones. Was the generic "Creeping" blobs.
