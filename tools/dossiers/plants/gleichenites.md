# Gleichenites, plant id `gleichenites`

## 1 Identity
- Gleichenites Göppert, form genus for fossil fronds of Gleicheniaceae (forking ferns; Gleicheniales). Living look-alikes: Gleichenia, Dicranopteris (false staghorn fern, uluhe), Sticherus.
- Sources: en.wikipedia.org/wiki/Gleicheniaceae ; PBDB taxon 278113 ; Taylor, Taylor & Krings, Paleobotany (2009) ch. ferns ; Kew POWO Dicranopteris linearis.

## 2 Age
- PBDB Gleichenites: 131 occurrences, Artinskian (290-274 Ma, one record: G. indicus, India) to Thanetian (59-56 Ma, one record: G. gracilis); bulk Jurassic-Cretaceous, most abundant Early Cretaceous. Game had Triassic-Cretaceous -> briefly widened to Permian-Paleogene, then reverted (see Age revert below).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Living thickets (Dicranopteris, Gleichenia) | 0.5-2 m high (scrambling to 6 m), spreading many metres | en.wiki Dicranopteris; POWO |
| Frond branches | each fork 10-50 cm; ultimate segments 5-20 cm, pectinate, pinnules 2-5 mm, rounded | Taylor et al.; refs |
| Fossil Gleichenites | fronds with ≥2 orders of pseudodichotomy, pinnules small, rounded, 1 sorus of 2-6 sporangia | Taylor et al. |
- plants.json size 0.9, tall 0.85, wide 1.25: a low wide thicket - fine.

## 4 Sexes / stages
- Homosporous fern. Drawn: mature fronds, ~20% crozier tips.

## 5 Body plan
- Wiry brown stipes rising from creeping rhizomes, forking pseudo-dichotomously with a dormant bud in each fork, each fork pair spreading nearly flat (tiers); a pair of accessory comb pinnae flanking forks (Dicranopteris); ultimate branches comb-like (pectinate) with small rounded pinnules.

## 6 Surface
- Glabrous to hairy rachises; pinnules glossy above, glaucous below in some species.

## 7 Colour
- Living relatives yellow-green to mid green (inferred for the fossil); stipes red-brown; sori orange (fruit #E09838, underside, not drawn).

## 8 Posture
- Arching, scrambling, tiered; fronds sway little.

## 9 Ecology
- Open disturbed ground, landslips, burnt ground (inferred from living relatives and fossil assemblages); terrains FernPrairie/Hill/Desert as set (Desert questionable but not clear-cut).

## 10 References
- refs/gleichenites_a/02 G. dicarpa forking frond with croziers, top/3-4 (Commons kz) - best fork-pattern view.
- refs/gleichenites_e/03 G. japonica thicket, side (second source); e/01 G. microphylla mat, top; b/02 Dicranopteris linearis scrambling fronds on a bank, side; b/01 Dicranopteris (Starr) 3/4; a/01, a/03 G. dicarpa detail.
- No fossil photo fetched (Commons search returned none); fossil morphology from Taylor et al.

## 11 Data problems
- Ages fixed (see 2). Terrain "Desert" doubtful (needs moist open ground) - left, flagged.

## Model
- AddGleichenites + GleichFork (PlantShapesGround.cs): 3-5 brown stipes forking into Y pairs with buds, flanking comb pinnae, terminal pectinate combs (GPinna oblong), croziers; scale x1.3. 1386 tris/plant, tile 28.9k.

**Age revert (2026-12-14, coordinator):** range restored to Triassic–Cretaceous (well-supported Gleichenites/Gleicheniaceae frond record). Outlying PBDB records noted but not used, each being a single record: Artinskian (Early Permian) *G. indicus*, India; Thanetian (Paleocene). Rule: no widening on a single isolated record. Description restored to "known from the Triassic to the Cretaceous" in English and all 9 translations.
