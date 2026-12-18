# Apis mellifera — western honey bee

1. **Identity**: Apidae (Hymenoptera), the domesticated western honey bee; native to Europe, Africa and W Asia.
2. **Age**: living; Apis from the Oligocene/Miocene; game firstAge Quaternary for this species: fine.
3. **Size**: worker 12-15 mm, drone 15-17 mm, queen 18-20 mm. Game sizeCm 1.2 (worker): fine.
4. **Castes** (all modelled):
   - worker (main model HoneyBee): amber and black banded abdomen with pale hair bands, golden-tan hairy thorax, pollen loads on the hind tibiae;
   - **queen** (HoneyBeeQueen, share 0.15): same head and thorax, a long slender tapering abdomen reaching well beyond the wings (wings cover about half of it), shiny amber-brown with darker hind margins and little pale hair; longer legs; no pollen baskets;
   - **drone** (HoneyBeeDrone, share 0.2): stocky, big hairy thorax, huge eyes meeting on top of the head, broad blunt abdomen without a sting, darker brown; long wings reaching the abdomen tip.
   - Larvae live sealed in cells and are not seen outside: not modelled.
5. **Body plan**: queen abdomen about 1.8x the worker's; drone thorax about 1.25x the worker's (measured on the queen-and-workers top photo and the drone photos).
6. **Surface**: pile in the geometry (fuzz displacement), fine hair in the normal map.
7. **Colour** (known, photos): see castes; carniolan races darker grey-brown.
8. **Movement**: flight; mapStyle Swarm, colonySize 8: fine.
9. **Ecology**: pollinator, honey.
10. **References** (Commons): Apis_mellifera_(queen_and_workers).jpg and cropped (top view, queen among workers, size ratio); Apis_Mellifera_Carnica_Queen_Bee_in_the_hive.jpg (top, marked queen); Apis_mellifera,_Queen,_side,_MD,_Talbot_County (side, USGS BIML); Apis_mellifera_carnica_drone_aborning / _2 / _5 / _postnatal (drone side and three-quarter, eyes); Apis_mellifera_sicula.JPG (worker).
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (6170 tris): worker only; checked against the top photos, kept unchanged.
- Builder change (opt-in, defaults unchanged): build_head(holoptic), build_thorax(scale, fuzz), build_abdomen(length, radius, taper, sting, drop, colours, blunt), build_legs(pollen, reach). The worker export is identical (6170 tris); the wing helpers other scripts import are untouched.
- **forms r1**: queen and drone added; wings spread like the worker's hid the queen's key feature.
- **forms r2**: queen and drone wings folded back over the abdomen (sweep 72-76 deg), queen abdomen taper 0.42 -> 0.30; drone eyes raised to meet on the crown. Queen 6074, drone 6702 tris. Unverified in-game.
