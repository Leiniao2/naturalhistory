# Cycadeoidea, plant id `cycadeoidea`

## 1 Identity
- Bennettitales, Cycadeoideaceae; form genus for silicified trunks (Buckland 1828). Genus-level entry. Famous from the Black Hills (Fossil Cycad National Monument, dissolved 1957) and Maryland (C. marylandica).
- Look-alike: a squat cycad (Cycas/Encephalartos juvenile, Zamia) - but cones sunk in the trunk armour.
- Sources: en.wikipedia.org/wiki/Cycadeoidea; Osborn & Taylor 2010 (Cycadeoidea pollen); Crepet 1974; earthmagazine.org (Fossil Cycad NM).

## 2 Age
- PBDB Cycadeoidea: Ladinian (241 Ma, a doubtful Triassic record) - Cenomanian (94 Ma). Standard literature: Jurassic-Cretaceous. Game Jurassic-Cretaceous kept (Triassic record uncertain).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Trunk | 30-50 cm high, 30-50 cm across; barrel/dome, sometimes branched into 2-3 domes | Wikipedia; refs 01, 04 |
| Leaves | pinnate, crown; ~1 m, some fossils 3 m | Wikipedia |
| Cones | many, small (~5 cm), sunk among leaf bases, bisporangiate, apparently never opened | Wikipedia; Crepet 1974 |
- plants.json size 1.0 (Bennettitalean): ok. looks tall 0.75/wide 1.3 squashed the new barrel - set to 1.0/1.0 (the shape draws the squat proportions itself).

## 4 Sexes and life stages
- Bisporangiate cones (pollen + ovules in one), probably selfing. No sexes.

## 5 Body plan
- Short barrel trunk wider near mid-height, domed top; surface a diamond mesh of persistent leaf bases with ramentum; round cone knobs in the mesh; crown of stiff, ascending-arching pinnate leaves with narrow close-set leaflets.

## 6 Surface
- Diamond leaf-base mesh: vertex-colour checker on a 10x14 lathe (geometry-level knobs only for cones).

## 7 Colour
- Trunk brown (fossil tan in refs = silicified, living colour inferred brown); leaves green; cones buff/orange (looks blossom #F0B070). Inferred.

## 8 Posture
- Upright squat rosette.

## 9 Ecology
- Seasonally dry floodplains and coastal lowlands. Terrains FernPrairie/Hill/Desert ok.

## 10 References
- refs/cycadeoidea_a/01 C. marylandica trunk, NMNH (Commons), side - best side view.
- refs/cycadeoidea_a/02 C. ezoana, National Museum of Nature and Science Japan (Commons), top/three-quarter.
- refs/cycadeoidea_a/04 branched trunk (Commons "Cycadeoidea.JPG"), three-quarter, two domes.
- refs/cycadeoidea_a/03 trunk fossil cropped (Commons), side.
- No photo of leaves in life (none preserved attached in these); crown inferred from Wikipedia and cycad relatives.

## 11 Data problems
- Fixed looks.json tall/wide 0.75/1.3 -> 1.0/1.0 (it squashed the drawn barrel; plants.json regenerated).
- Description OK.

## Model
- Own shape AddCycadeoidea/CycBarrel (reuses W4ZamitesLeaf): barrel trunk H 0.36-0.44 s, R 0.4-0.48 H, diamond-checker armour, 4-8 cone knobs, 11-14 ascending pinnate leaves 2-2.5 H; 40% with a smaller second dome. 3070 tris/plant, tile 12.7k.
