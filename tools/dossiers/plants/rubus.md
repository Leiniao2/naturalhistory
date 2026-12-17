# Bramble (Rubus), plant id `rubus`

## 1 Identity
- Rosaceae, Rosoideae, genus Rubus (blackberries, raspberries, dewberries, cloudberry). Genus-level entry; modelled as the commonest form, the blackberry (R. fruticosus agg.).
- Sources: en.wikipedia.org/wiki/Rubus, /wiki/Rubus_fruticosus, /wiki/Blackberry.

## 2 Age
- PBDB Rubus: Ypresian (56 Ma) - Recent. Game Paleogene-: correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Mound | 1-3 m tall, wider; canes to 5-7 m long, arching, tip-rooting | Wikipedia Blackberry/Rubus fruticosus |
| Leaves | palmately compound, 3-5 leaflets, each 5-10 cm, serrate | Wikipedia; herbarium ref 08 |
| Flowers | 2-3 cm, 5 white to pale pink petals | Wikipedia (ref 12 "pale pink blossom") |
| Fruit | aggregate of drupelets, 1-2 cm, green -> red -> black, all stages together | refs 01, 04 |
- plants.json size 0.75 Shrub; drawn at 1.9x the old shrub factor so the mound reads at bramble size beside other shrubs (old shape was a tiny blob).

## 4 Sexes and life stages
- Bisexual flowers. First-year primocanes leafy only; second-year floricanes flower and fruit (ref 07). Modelled: mixed, some plants flowering, most fruiting.

## 5 Body plan
- Several angled prickly canes from the crown arching up and over to the ground; alternate stalked palmate leaves; short side shoots with terminal panicles of flowers/berries.

## 6 Surface
- Hooked prickles on canes and leaf stalks (small sheets in geometry); leaf texture/serration = normal map.

## 7 Colour
- Leaves mid to dark green, paler beneath; canes reddish-purple to green; petals white/pale pink; berries glossy black, unripe red. Known.

## 8 Posture
- Sprawling mound/thicket; tips root, forming dense patches.

## 9 Ecology
- Hedges, woodland edges, scrub, waste ground; berries eaten by birds and mammals. Terrains Plain/Hill/Tundra (cloudberry) ok.

## 10 References
- refs/rubus_wp2/07 Wikipedia "Rubus primocanes and floricanes": whole plant, side/three-quarter - best habit view.
- refs/rubus_wp/04 Wikipedia "Blackberries at Hatfield Broad Oak": fruiting cane, three-quarter, all ripeness stages.
- refs/rubus_wp2/12 Wikipedia "Blackberry flower (2)": flower, front.
- refs/rubus_wp2/08 Wikipedia herbarium leaf (5 leaflets), flat = top view of a leaf.
- refs/rubus_a/01-04 Commons (R. fruticosus berry, berries, leaves/buds): close-ups.
- No whole-mound top view; inferred from the habit (radial arching canes).

## 11 Data problems
- None. Description consistent.

## Model
- Own shape AddBramble/BramLeaf: 5-7 prickly reddish canes arching up and back to the ground, 10-12 palmate 3/5-leaflet leaves per cane, side shoots with white flowers or berries (black, some red, few green). 2524 tris/plant, tile 12.3k.
