# Water lily (Nymphaea), plant id `nymphaea`

## 1 Identity
- Nymphaea L., Nymphaeaceae, Nymphaeales (ANA grade); ~50 species, still fresh water worldwide. Sources: en.wikipedia.org/wiki/Nymphaea; Kew POWO.

## 2 Age
- Nymphaeales flowers from the Early Cretaceous (Monetianthus ~125 Ma); crown Nymphaea later (Cenozoic fossil seeds/leaves). Game Cre-present:
  kept as the order's representative (uncertain for the genus itself; left for the user).

## 3 Size
- Pads round, 10-30 cm (N. alba up to 30 cm), deep narrow sinus to the petiole; flowers 5-20 cm across, held at or just above the water.

## 4-5 Stages, body plan
- Rhizome in mud (not drawn); floating pads; flowers: 4 green sepals, 12-30 pointed petals in whorls grading inward to many yellow stamens;
  the outer petals spread flat, the inner ones stand up (photos 01-04).

## 6-7 Surface, colour
- Pads mid green (often reddish beneath, not seen). Petals white (N. alba), pink, blue or red by species; stamens golden yellow. Tint #FFFFFF
  = mixed white/pink in the model; blossom #F2A0C4 in plants.py now unused by this shape (GroundDrawsOwn).

## 8-9 Posture, ecology
- Still fresh water, Wetland terrain: fine. Flowers open by day.

## 10 References ($S/w_ground/refs_nymphaea, Wikimedia Commons)
- 01 Nymphaea alba, Duisburg (top-3/4, white flower among pads), 02 'Peach Glow' (top), 03 blue lotus N. sp. (top, pink form), 04 Nymphaea sp.
  (side-3/4: inner petals erect, stamens). Side view of pads: flat on water (01, 04).

## 11 Data problems
- Age: genus Nymphaea from the Cretaceous is generous (order is Early Cretaceous; genus fossils mostly Cenozoic). Left as is; noted for the user.

## Model log (mi-g, 2026-12-17)
- r1 generic WaterLily (AddWaterLilies + shared WaterLilyFlower): pads fine, but the flowers render dark grey (the outer petal whorls' lit face
  points down) with pink generic blossom specks on top; tile 50364 tris. Scores: proportions 2, silhouette 1, anatomy 1 (flower), colour 0.
- r3 own shape AddNymphaea: 4-6 notched pads with lifted rims, 1-3 flowers (r 0.02-0.027 size) of 4 sepals + 14/12/8 pointed petals rising
  0.3/0.62/1.0 rad, two-sided Sheets so the upper side is lit, golden heart and 12 stamens; white (60%) or pink. Scores 2/2/2, colour 2.
  Tile 50364 -> 6704. Unverified in-game.
- Note for the shared code owner: PlantFlowers.WaterLilyFlower's outer petals shade dark in the preview (Petal() normal); other WaterLily
  species using it still show this.
