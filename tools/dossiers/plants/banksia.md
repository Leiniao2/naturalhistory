# Banksia, plant id `banksia`

## 1 Identity
- Genus Banksia (Proteaceae, Grevilleoideae), ~170 spp. (incl. former Dryandra), almost all Australia. Model target: a shrubby east-coast banksia, **B. serrata** (saw banksia) with B. integrifolia cones; habit of a gnarled shrub/small tree.
- Sources: en.wikipedia.org/wiki/Banksia ; en.wikipedia.org/wiki/Banksia_serrata ; en.wikipedia.org/wiki/Banksia_integrifolia ; ANBG.

## 2 Age
- PBDB Banksia: Ypresian (56-41 Ma) - Late Pleistocene, 57 occ. B. archaeocarpa fossil cones from the Middle Eocene of Western Australia (McNamara & Scott 1983); Banksieaephyllum leaves Paleocene-Eocene.
- Game firstAge Neogene -> **fixed to Paleogene** (AGE RULE, genus entry). Description states no age: no text change.

## 3 Size
| Part | Value | Source |
|---|---|---|
| B. serrata | gnarled shrub 1-3 m on heath, tree to 15 m in forest | en.wiki |
| Leaves (B. serrata) | 7-20 cm x 1-4 cm, serrate, leathery | en.wiki |
| Flower spike | 7-15 cm tall, 4-8 cm wide, cylindrical; cream-yellow (serrata), yellow-orange in many spp. | en.wiki; ref 01 |
| Old cone | grey woody axis with lipped follicles, persists years | refs 02, w3_banksia2/02 |
- plants.json size 1.0 (Shrub): ok for shrub habit.

## 4 Sexes / stages
- Bisexual flowers; spikes open bottom-up; spent spikes become follicle-studded cones (drawn: 55% spikes, 20% old cones per tip). Lignotuber resprouting after fire (ref 02 regrowth).

## 5 Body plan
- Few crooked trunks with thick rough bark; stout forking branches; leaves crowded in whorl-like clusters at branch tips; erect terminal spikes on the tips.

## 6 Surface
- Bark rough, warty grey (normal map); leaf teeth in geometry (W3Lance teeth).

## 7 Colour (known)
- Leaves dark olive above, paler below; bark grey; spikes golden/orange (blossom #F2A020); old cones grey-brown with dark follicle lips.

## 8 Posture
- Stiff shrub.

## 9 Ecology
- Heath, woodland, coastal dunes, sandy soils; fire-adapted (serotinous cones). Terrains Savanna/Hill/Steppe ok.

## 10 References
- refs/w3_banksia/02 B. serrata regrowth shrub, side (Commons) - habit side view.
- 01 B. serrata flower spike, front; 03 serrate leaves from above (top view of leaf whorl).
- refs/w3_banksia2/02 B. integrifolia old cone, front; 01 MHNT cone; 03 B. integrifolia foliage.

## 11 Data problems
- firstAge Neogene -> Paleogene (fixed, PBDB/B. archaeocarpa).

## Model
- AddBanksia/BanksiaBranch: 1-2 crooked trunks, two forking orders, leaf whorls (mid + tip, tip toothed), erect cylindrical golden spikes or grey follicle cones on the tips. 5210 tris/plant, tile 17.3k.
