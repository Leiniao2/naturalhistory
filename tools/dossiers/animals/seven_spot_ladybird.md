# Coccinella septempunctata — seven-spot ladybird

1. **Identity**: Coccinellidae (Coleoptera); Palearctic, introduced to North America. Look-alikes: Harmonia axyridis (variable, M-mark on pronotum), Adalia bipunctata.
2. **Age**: living; game Quaternary: fine.
3. **Size**: adult 5.2-8 mm; final-instar larva 10-11 mm. Game sizeCm 0.7: fine.
4. **Sexes and stages**: sexes alike. Larva very different (campodeiform, grey with orange marks) and bigger than the adult: added as a form (share 0.3). Pupa orange-and-black, stationary: not a form.
5. **Body plan** (Commons: "Coccinella septempunctata (Luc Viatour)", "couple aka" side, "qtl1" front 3/4, "20210409 ..." top, "Siebenpunkt-Marienkäfer auf Blüte"):
   - near-hemispherical glossy red elytra with 7 black spots (1 shared at the scutellum, 3 per elytron);
   - black pronotum wide and short, tucked under the front of the elytra, with white front corners; head mostly hidden beneath it, two small white marks;
   - short black legs and short clubbed antennae.
   - Larva ("7 spot Ladybird larva" geograph, "Coccinella septempunctata larva", "... larva on the leaf 1", "... larva eating aphids"): elongate, tapering to the tail, slate grey-black with rows of black spiny tubercles, orange patches on the pronotum sides and abdominal segments 1 and 4, long black legs.
7. **Colour** (known): as above.
8. **Movement**: walks, flies (flight model exists).
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (2972 tris): pronotum and head a tall black ball (pronotum half-height 0.085 vs elytra 0.15), sticking out in front; spots a little big.
- **r2**: pronotum wide/short/low (0.115x0.070x0.085 -> 0.135x0.062x0.062) and tucked under the elytra, head lowered and half hidden; spots ~15% smaller. 2972 tris.
- **Larva** (new form SevenSpotLadybirdLarva, 8120 tris, length 0.80 vs adult 0.565 = 10.5 mm vs 7 mm): r1 orange too broad (whole bands); r2 orange only on the side margins of segments 0, 3, 6, greyer body, 4 black spiny tubercles per side per segment. Added opt-in `spot_seg_list` to the larva kit. Unverified in-game.
