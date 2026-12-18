# Aix galericulata — mandarin duck

1. **Identity**: a perching duck (Anatidae: Anatinae, tribe Cairinini) of East Asia; closest look-alike the North American wood duck.
2. **Age**: living; Pleistocene fossils from Japan and China. Game firstAge Quaternary fits.
3. **Size**: length 41-49 cm, wingspan 65-75 cm, mass 430-690 g (Wikipedia "Mandarin duck"). sizeCm 45 fits.
4. **Sexes**: drake with orange "sails" (enlarged tertials), a broad white crescent from the eye to the nape, a long green-copper crest, orange whisker ruff, purple breast with two black-and-white bars, buff flanks, red bill; duck grey-brown with a white eye-ring and stripe, spotted flanks, grey bill. Modelled: drake (main), duck (femaleModel), and flight models of both.
5. **Body plan** (photos 03, 01 side; 04 front three-quarter; 06 side):
   - Floats high and short: body above water ~0.25 of length, head top ~0.5 of length above the waterline (photo 03).
   - Big head with a mane-like crest reaching the nape; thick neck; short bill.
   - Sails as broad as tall, standing up from the rear of the back; tail short and raised.
6. **Surface**: smooth plumage, sails and ruff in geometry.
7. **Colour** (known): as in 4.
8. **Movement**: swims and perches in trees; fast agile flight. mapStyle Float, mapVivid, colonySize 3 fine.
9. **Ecology**: seeds, acorns, invertebrates; wooded lakes and rivers; nests in tree holes.
10. **References** (Commons, 2026-12-17): 03 Male Richmond Park May 2013 (side), 01 Aix galericulata Linnaeus 1758 (side), 04 Mandarin duck (front three-quarter), 06 Luc Viatour (side), fl/01 flock in flight. No top view; inferred.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (3.7k tris): long low canoe body (body above water ~0.16 of length vs ~0.25 in photos), small low head, thin neck, tall narrow paddle sails, thin white eye stripe, 6-sided bill.
- **r2**: body shorter and deeper (radii 0.245x0.068 -> 0.215x0.09, 40x26 segments), head 17% larger and higher, thicker neck, bars/wings/tail/sails moved up to the new back, 12-sided bill.
- **r3**: sails reshaped broader and lower (width x1.5, height x1.02), white crescent ~1.7x wider, bigger crest. Female and both flight models rebuilt with the new body. LOD0 4.9k tris (female 3.8k, flight 4.9k). Improved; the head and sails are still fairly simple shapes. Unverified in-game.
- **r4 (female, worker birds2)**: MandarinDuckFemale had a ball head (an ellipsoid plus a nape blob), a raised white eye-stripe sticking out of the head like a blade, goggle eye-rings and a 6-sided stick bill. Rebuilt as one loft (10 stations: a steep forehead, a rounded crown, a soft bushy nape) fused with the neck; the white eye-ring and the thin stripe back from the eye are now painted flush on the head; eyes sit flush in a thin white ring; the bill is a lofted flat duck bill (half width 0.015, depth 0.020 at the base) with a pale nail. The same head is used on MandarinDuckFemaleFlight. Female 3.8k -> 7.3k tris, female flight 7.4k. Refs: w_birds2/refs_mandarin_female/01 side, 03 side, 04 three-quarter, 02 pair. The drake's head (ball head, raised white crescent) was not changed in this round. Unverified in-game.
