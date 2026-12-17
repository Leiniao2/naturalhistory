# Ptilophyllum, plant id `ptilophyllum`

## 1 Identity
- Bennettitales (Williamsoniaceae); form genus for leaves (Morris 1840). Genus-level entry. Cones of Williamsonia type; whole plant after Sahni's (1932) Williamsonia sewardiana (Rajmahal Hills): Bucklandia indica trunk + Ptilophyllum cutchense leaves + Williamsonia flowers.
- Look-alike: a small cycad with a columnar trunk (Zamia/Dioon-like crown).
- Sources: en.wikipedia.org/wiki/Ptilophyllum; Sahni 1932 (Palaeont. Indica 20); Bose 1974; plants.py description.

## 2 Age
- Wikipedia: Norian-Cenomanian (possible Oligocene record). PBDB genus Norian (227 Ma) - Rupelian; 8 Late Triassic occurrences (237-206 Ma), bulk Early Jurassic-Early Cretaceous.
- FIXED (AGE RULE, genus-level): firstAge Jurassic -> Triassic; description "from the Jurassic to the Cretaceous" -> "from the Late Triassic to the Cretaceous" + 9 translations. lastAge Cretaceous kept (Oligocene record doubtful).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Plant | W. sewardiana: slender unbranched trunk ~1-2 m (reconstruction) | Sahni 1932 |
| Leaf | pinnate, ~10-30 cm (P. cutchense), leaflets linear, close-set, attached by whole base on upper rachis | Wikipedia/description; refs 01, 02 |
| Flowers | Williamsonia, bract cup few cm | Sahni 1932 |
- plants.json size 1.0 (Bennettitalean): ok; trunk drawn shorter than Sahni's (0.17-0.23 s) so it stays a ground plant.

## 4 Sexes and life stages
- Williamsonia flowers ovulate; pollen organs separate (Weltrichia); unknown whether same plant. Modelled 60% with 1-2 flowers.

## 5 Body plan
- Columnar trunk clad in leaf-base cushions; dense crown of 13-15 stiff, ascending, narrow pinnate leaves, leaflets narrow and close, angled forward; flowers on short stalks among leaves.

## 6 Surface
- Leaf-base cushions (CushionTrunk geometry); thick cuticle, sunken stomata (normal map).

## 7 Colour
- Leaves dark green (inferred), trunk brown; bracts orange-buff (looks blossom #E8A868).

## 8 Posture
- Upright single-stemmed rosette.

## 9 Ecology
- Sunny, dry or saline coastal sites (thick cuticles). Terrains FernPrairie/Desert/Hill ok.

## 10 References
- refs/ptilophyllum_a/01 P. cutchense, National Museum of Nature and Science Japan (Commons): leaves, flat (top) view.
- refs/ptilophyllum_a/02 P. caucasicum, same museum (Commons): single leaf, flat.
- refs/ptilophyllum_a/04 Commons "Fossil of Ptilophyllum plant leaf" (India): slab.
- (refs/ptilophyllum_a/03 is a Trichomanes fern plate - a wrong search hit, ignored.)
- No whole-plant photo; habit from Sahni's W. sewardiana reconstruction (not on Commons). Side/top inferred.

## 11 Data problems
- Fixed firstAge Jurassic -> Triassic (above). Description otherwise consistent.

## Model
- Own shape AddPtilophyllum (reuses CushionTrunk, W4ZamitesLeaf): columnar cushioned trunk, 13-15 stiff narrow pinnate leaves, 1-2 small Williamsonia bract-cup flowers. 2414 tris/plant, tile 24.2k.
