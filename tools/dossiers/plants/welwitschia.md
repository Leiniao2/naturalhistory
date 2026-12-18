# Welwitschia mirabilis, plant id `welwitschia`

## 1 Identity
- Welwitschia mirabilis Hook.f., Welwitschiaceae, Gnetales; Namib Desert (Namibia, S Angola). Sources: en.wikipedia.org/wiki/Welwitschia; Kew POWO.

## 2 Age
- Welwitschiaceae fossils (Welwitschiophyllum, Cratonia) from the Early Cretaceous; the living species Neogene-present. Game Neo-present: fine.

## 3 Size
- Crown (stem top) 0.5-1.5 m long, usually < 50 cm high; the two leaves up to 4 m long, ~as wide as the crown, split into many ribbons;
  plants 1-2 m across typically. Game Succulent size 1.2 (drawn at size*0.18*m*1.3 spread).

## 4 Sexes / stages
- Dioecious. Female cones blue-green turning reddish-brown, ~5 cm, on branched stalks from the crown rim; male cones smaller, salmon.
  Modelled: cones of the plants.py fruit colour (#D0503A), reading for both sexes at map size.

## 5 Body plan
- Woody, cracked, concave, two-lobed crown, elongated (about 2:1); exactly two leaves from the long rims, strap-shaped, lying on the ground,
  torn lengthwise into ribbons that spread in a fan; tips dead and frayed (photos 02-04).

## 6-7 Surface, colour
- Leaves grey-green to olive, tips drying tan/grey; crown dark brown-black, cracked (normal map). Tint #A8B888.

## 8-9 Posture, ecology
- Fog desert gravel plains; Desert terrain: fine. Long-lived (> 1000 years).

## 10 References ($S/w_ground/refs_welwitschia, Wikimedia Commons)
- 02 W. mirabilis female (top-3/4: crown, ribbons, cones), 03 W. mirabilis with photographer (side, scale ~1.5 m across), 04 W. mirabilis 3 (top view:
  crown and leaves), 01 female cones close-up.

## 11 Data problems
- None found.

## Model log (mi-g, 2026-12-17)
- r1 generic Succulent (AddFrondRosette): a 5-6 pointed green star with no crown, no cones - not Welwitschia. Scores 1/0/0, colour 1. Tile 4922.
- r4 own shape AddWelwitschia: dark two-lobed elongated crown, two leaves each torn into 5-7 overlapping wavy ribbons (fan half-angle 0.55-0.85 rad)
  rising off the crown rim then lying down, tips drying tan; 2-4 branched cone stalks. Scores 2/2/2, colour 2. Tile 4922 -> 3716. Unverified in-game.
