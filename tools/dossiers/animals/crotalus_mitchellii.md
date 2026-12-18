# Crotalus mitchellii — speckled rattlesnake

1. **Identity**: speckled rattlesnake (Viperidae, Crotalinae), deserts of the south-western USA and north-western Mexico. It is now often split, with the US populations called C. pyrrhus; the description already says so. Look-alikes: the western diamondback (bolder diamonds, black-and-white tail rings) and the Mojave rattlesnake.
2. **Age**: Crotalus from the Miocene; the species is Pleistocene to Recent. firstAge Quaternary fits.
3. **Size** (Reptile Database, Wikipedia): adults 60-100 cm, up to about 1.3 m. sizeCm 100 is right.
4. **Sexes and stages**: sexes alike (males a little larger). Neonates look like small adults with a single rattle button. No extra forms.
5. **Body plan** (refs 01 coiled from above, 03 side crawling, 05 head three-quarter):
   - heavy body: mid-body diameter about 4 % of the length;
   - a broad triangular (spade) head, clearly wider than the slim neck, about 5 % of the length;
   - raised supraocular scales, heat pits between eye and nostril;
   - the tail short, with the rattle.
6. **Surface**: keeled dorsal scales, smooth ventral plates.
7. **Colour** (known): matches the local rock: tan, pinkish, grey or dark. It has heavy speckling and low-contrast, irregular crossbands, plus dark and pale rings before the rattle. The post-ocular stripe is faint.
8. **Movement**: slow lateral undulation; ambush predator. It is modelled straight so the map shader bends it (mapGait Slither).
9. **Ecology**: eats rodents, lizards and birds; live-bearing (the description is correct).
10. **References** (Commons/iNaturalist/Flickr, scratch refs):
    - 03: side, crawling, best side view;
    - 01: coiled, from above;
    - 05: head three-quarter;
    - 02, 04, 06, 07, 08: coiled and three-quarter.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (18,106 tris): the head was a narrow rounded end barely wider than the 0.019 neck. Bold red-brown bars on cream did not match the speckled, low-contrast photos.
- **r2**:
  - head widened (HEAD_W 1.35, HEAD_H 1.2);
  - neck 0.019 → 0.024 (NECK_R);
  - BAND (0.45,0.33,0.28) → (0.56,0.46,0.38) with heavier pepper speckling and a softer pale edging.
  - The head was now too flat (hammerhead) in front view.
- **r3-r4** (18,106 tris):
  - HEAD_W 1.15, HEAD_H 1.35;
  - a longer neck-to-jaw flare (u 0.22 → 0.35);
  - a more even lift of the neck;
  - post-ocular stripe at half strength.
- Unverified in-game.
