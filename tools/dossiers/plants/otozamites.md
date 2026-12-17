# Otozamites, plant id `otozamites`

## 1 Identity
- Bennettitales, Williamsoniaceae; form genus for pinnate leaves (Braun 1843; type O. brevifolius). Genus-level entry.
  Name "ear zamia": leaflets attached by a narrow point, with a rounded auricle at the base. Whole plant not reconstructed;
  drawn as a low Williamsonia-type bennettite (closest documented habit, cf. williamsonia/ptilophyllum dossiers).
- Look-alike: a small branched cycad / Zamia with crowded oval leaflets.
- Sources: en.wikipedia.org/wiki/Otozamites; Plazi (Otozamites douglasii Drinnan, Victoria, Early Cretaceous); Harris 1969 (Yorkshire Jurassic Flora III, archive.org).

## 2 Age
- Wikipedia: Upper Triassic-Lower Cretaceous. PBDB genus: 426 occs, 53 Triassic (Carnian 237 Ma on; one Induan record ignored as isolated), 351 Jurassic, 22 Cretaceous (last Albian ~110 Ma).
- FIXED (AGE RULE): firstAge Jurassic -> Triassic; description "latest Triassic" -> "Late Triassic" + 9 translations.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Leaf | pinnate, ~5-25 cm, oblong to lanceolate, leaflets about equal except at ends | Wikipedia; refs 02-04 |
| Leaflets | ovate to ovate-lanceolate, ~0.5-3 cm x 0.3-1.5 cm (O. douglasii avg 4 x 1 cm), at ~45-90 deg, crowded/overlapping | Plazi; refs 04 |
| Plant | unknown; Williamsonia-type plants ~0.5-2 m | williamsonia.md |
- plants.json size 0.9 ok.

## 4 Sexes / stages
- Associated flowers Williamsonia-type (ovulate cups); modelled 60% of plants with 1-2.

## 5 Body plan
- Model: short leaf-base-armoured stem forked into 2-3 heads, each a rosette of 7-9 short oblong leaves; 8-9 pairs of
  crowded ovate, obtuse leaflets per leaf, almost square to the rachis, with a forward basal ear; 1-2 bract-cup flowers.

## 6 Surface
- Leaflets with fanning, forked veins and thick cuticle (normal map); stem cushions in geometry (CushionTrunk).

## 7 Colour
- Leaves dark green (inferred), stem brown, bracts buff-orange (looks blossom #F0C080).

## 8 Posture
- Low upright shrublet, leaves ascending to spreading.

## 9 Ecology
- Coastal/deltaic and open floras, Europe, India, Asia, Gondwana. Terrains FernPrairie/Rainforest kept.

## 10 References
- refs/otozamites_a/04 O. bunburyanus slab (Commons): leaf from above, round crowded leaflets - best leaf view.
- refs/otozamites_a/02 O. gramineus (Commons): leaf, narrower leaflets. 03 O. molinianus slab. 01 O. sewardi (NMNS Japan), poor.
- Only flattened fossil leaves (top view); no whole-plant photo or restoration found; side/3-4 views inferred.

## 11 Data problems
- Fixed firstAge (above). None else.

## Model
- Own shape AddOtozamites + W16OtozamitesLeaf (PlantShapesGround.cs, w16). ~2.5k tris/plant, tile 15.7k.
