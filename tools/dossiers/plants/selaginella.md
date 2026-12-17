# Spikemoss (Selaginella), plant id `selaginella`

Model target: creeping, mat-forming spikemoss (Selaginella kraussiana / S. apoda type), the commonest wild and garden form.

## 1 Identity
- Selaginella, Selaginellaceae (sole genus), Selaginellales, Lycopodiopsida. >750 spp. (en.wiki Selaginella), mostly tropical.
- Look-alikes: leafy liverworts and mosses (at a glance), Lycopodium (but spikemoss shoots are flattened, leaves in 4 rows).

## 2 Age
- Fossils assignable to the modern genus span >300 Myr, from the Late Carboniferous (en.wiki; Selaginellites). Game firstAge Carboniferous: correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Mat height | 1-5 cm (S. apoda, S. kraussiana); upright tropical species to 60 cm+ | en.wiki; Go Botany S. apoda |
| Shoot length | creeping shoots 5-30 cm, branching repeatedly | en.wiki S. kraussiana |
| Leaves | ~1-3 mm, scale-like, in 4 rows (2 large lateral, 2 small dorsal) | en.wiki |
| plants.json | size 0.9, tall 0.85, wide 1.15: low and spreading, fits |

## 4 Life stages
- Sporophyte; heterosporous (mega- and microspores) in small 4-angled strobili at shoot tips, 0.5-2 cm, hardly differing in colour from the leaves. Modelled: sterile mat, rare tip cones (6%).

## 5 Body plan (measured on refs selag_d/01-03, selag_e/04, all top/oblique views)
- Prostrate mat; shoots flattened in one plane, width ~3-6 mm, branching pinnately to alternate sides every ~1-2 cm, 2-3 orders; branches at ~45-60 deg; tips slightly ascending. Mat cover: roughly a disc, shoots radiate and overlap.
- Ratio shoot width : shoot length ~1:15-1:25.

## 6 Surface
- Leaves tiny, overlapping, glossy; texture is normal-map scale. Geometry: flat ribbons with branching.

## 7 Colour
- Bright fresh to mid green (#6FA850-#8CC060, known), new tips lighter; some species iridescent blue (S. willdenowii) or reddish when dry. tint #88C068 fits.

## 8 Growth habit
- Creeping and rooting at the forks (rhizophores); spreads in mats over damp soil and rock. Resurrection species curl when dry.

## 9 Ecology
- Moist shade, stream banks, forest floor, wet rock; some deserts (S. lepidophylla). Terrains (CoalSwamp, FernPrairie, Rainforest, Wetland, Hill) fit.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/selag_d/02_Selaginella_apoda_iN_11291436_jpg.jpg - top/oblique of a mat (CC BY 4.0).
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/selag_d/01_Selaginella_apoda_kz02_jpg.jpg - top of mat (CC BY-SA 4.0).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/selag_e/04_Selaginella_3_jpg.jpg - top, dense flattened sprays (CC BY-SA 4.0) - independent photographer.
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/selag_e/01_Selaginella_selaginoides_Niitv_lja_bog_jpg.jpg - side, upright fertile shoots of S. selaginoides.
5. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/selag_e/02_Selaginella_sp_jpg.jpg - oblique spray on moss.
- No true side view of a creeping mat (it is a few cm high; side shows a thin layer).
- Web: https://en.wikipedia.org/wiki/Selaginella

## 11 Data problems
- None clear-cut. fruitForm Strobilus fine; fruit #E8C858 (yellow) is brighter than real strobili (green-yellow) - minor, kept.

## Model status (2026-12-14, w00)
- Own shape AddSpikemossMat (PlantShapesGround.cs): 5-7 flat, twice-branched feathery sprays radiating as a low mat, bright green, rare tip cones. Was the generic "Creeping" blobs (read as cacti).
