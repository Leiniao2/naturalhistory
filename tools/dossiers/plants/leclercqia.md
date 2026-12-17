# Leclercqia, plant id `leclercqia`

## 1 Identity
- Leclercqia complexa Banks, Bonamo & Grierson 1972, Protolepidodendrales, herbaceous ligulate lycopsid (earliest known ligule). Other species L. scolopendra, L. uncinata, L. andrewsii.
- Look-alike: living Lycopodium/Huperzia-type clubmoss shoots.
- Sources: en.wikipedia.org/wiki/Leclercqia_(plant); Banks, Bonamo & Grierson 1972, Rev. Palaeobot. Palynol. 14; Grierson & Bonamo 1979; Gensel & Albright 2006 (L. complexa ligule).

## 2 Age
- PBDB L. complexa: Emsian (US), Early Devonian (China), Eifelian-Givetian (US, Venezuela, Germany). Game Devonian-Devonian ok.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Stem | ~2-5 mm wide, creeping and ascending, a few dm long | Banks et al. 1972 |
| Branching | isotomous (equal) dichotomies | Banks et al. 1972 |
| Leaf | ~4-6 mm, helical, dense, tip split into 5 (one central + 2 pairs of lateral points), upcurved | Banks et al. 1972; description |
| Sporangia | single, on the adaxial side of fertile leaves, in fertile zones (no compact cone) | Banks et al. 1972 |
- plants.json size 1.0: ok.

## 4 Sexes and life stages
- Homosporous; none.

## 5 Body plan
- Creeping start turning up; 1-2 equal forks; stems densely leafy (bottlebrush); fertile zones with sporangia among the upper leaves.

## 6 Surface
- 5-pronged leaf tips: below geometry scale; leaves drawn as small pointed blades.

## 7 Colour (inferred)
- Clubmoss green; sporangia yellow-ochre (#E8BC48).

## 8 Posture
- Low sprawling-ascending tufts.

## 9 Ecology
- Coastal plain/delta, Gilboa forest floor; terrains Mossland/Wetland/Hill ok.

## 10 References
- refs/leclercqia_a/02 Leclercqia, NMNH (Commons): compression of leafy forking axes - best side view.
- refs/leclercqia_a/01 L. complexa, NYSM (Commons): compressions.
- refs/leclercqia_a/04 L. complexa museum display (Commons): leafy shoots.
- (refs/leclercqia_a/03 is a wasp of the same genus name - ignored.)
- No top/3/4 view (fossil); habit inferred from living clubmosses.

## 11 Data problems
- Fixed: fruitForm Strobilus -> Sporangia (Leclercqia has no cones; single sporangia on fertile leaves, Banks et al. 1972). plants.py fruit table; plants.json regenerated.

## Model
- Own shape AddLeclercqia/LeclFork/LeclStem: 3-4 shoots, creeping then ascending, 1-2 isotomous forks, each piece a green axis sleeve with helical rows of 3 upcurved pointed leaves; fertile tips dotted with sporangia. ~1.6k tris/plant, tile 29k (was 42.7k).
