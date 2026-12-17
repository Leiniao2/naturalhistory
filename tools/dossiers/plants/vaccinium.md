# Bilberry (Vaccinium), plant id `vaccinium`

## 1 Identity
- Genus Vaccinium L. (Ericaceae, ~450 spp.: bilberry, blueberries, cranberry, cowberry). Entry is genus-level, drawn as the bilberry V. myrtillus L., the species the description names.
- Living look-alike: itself; lowbush blueberry (V. angustifolium) is very similar.
- Sources: en.wikipedia.org/wiki/Vaccinium_myrtillus; Ritchie 1956, Biological Flora of the British Isles: Vaccinium myrtillus, J. Ecol. 44:291-299; POWO (powo.science.kew.org) Vaccinium myrtillus.

## 2 Age
- PBDB Vaccinium: first appearance listed Rupelian (33.9 Ma), but the only Paleogene-overlapping occurrence returned is one vague "Tertiary" record (Japan); the body of the record is Neogene seeds (Europe). Isolated, so game firstAge Neogene kept; extant (lastAge "").

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | 10-60 cm (rarely ~1 m) | Wikipedia; Ritchie 1956 |
| Spread | clonal, rhizomes form carpets of many m2 | Ritchie 1956 |
| Leaf | ovate, 1-3 cm, finely serrate | Wikipedia; POWO |
| Flower | single, pendent, globose urn 4-6 mm, greenish-pink | Wikipedia |
| Berry | 5-9(10) mm, blue-black with bloom | Wikipedia |
- plants.json size 0.6, tall 0.8, wide 1.1: a low, spreading dwarf shrub: ok.

## 4 Sexes and life stages
- Hermaphrodite flowers (Apr-Jun), berries Jul-Sep. Drawn 75% fruiting, the rest in flower.

## 5 Body plan
- Many upright shoots from rhizomes; stems green, sharply angled (ribbed), branching into zig-zag twigs ascending 30-45 deg; leaves alternate, two-ranked, near-horizontal; berries single on short stalks in leaf axils, hanging under the leaves.

## 6 Surface
- Leaves thin, matt-bright; stems angled (normal-map level). Geometry: stems, leaf blades, berries.

## 7 Colour (known)
- Leaves bright yellow-green (red in autumn); stems green; berries blue-black with grey-blue bloom; flowers greenish-pink.

## 8 Posture
- Dense low tufts/carpets; twigs stiff.

## 9 Ecology
- Acid heaths, moors, conifer woods, mountains of N Eurasia; ericoid mycorrhiza. Terrains Tundra/Hill/Plain ok.

## 10 References
- refs/vaccinium_c/03 V. myrtillus L. 6382 (Commons, CC BY-SA 4.0): side view of a fruiting shoot - best side view.
- refs/vaccinium_c/02 berries close (Commons, CC0): 3/4, leaf and berry shape.
- refs/vaccinium_c/04 Blaeberry (geograph 260784): berry close-up.
- refs/vaccinium_d/04 Bilberry patch above Hey Clough (geograph 2838773): distant, carpet habit (top-ish).
- refs/vaccinium_b/01-04 winter twigs (geograph / Commons): green angled zig-zag stems.
- No true top view; inferred from patch photos.

## 11 Data problems
- None clear-cut. Age: see 2 (Paleogene record isolated).

## Model
- Own shape AddBilberry/BilberryTwig: 10-12 green zig-zag shoots in a patch, a side twig per node, 4-5 alternate ovate leaves per twig, single bloom-blue berries (or pink-green urn flowers) hanging under the leaves. ~5.5k tris/plant, tile 20k.
