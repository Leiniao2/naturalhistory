# Map size: body share undersizes stalked and armed organisms

The map sizes a species from sizeCm against `SpeciesColonies.MeshSpan` = the mesh's longest side x its
body share. The body share is from `ModelVisibility.Body`: along each axis, the middle 80% of the surface
area, widened back by 1/0.8. Thin parts stick out of that and are left out. Thick parts are not.

For stalked or armed organisms the thick proximal stem and the arm or brachiole bases have a lot of
surface area, so they count as body. The calyx or theca, which is what sizeCm measures, then ends up
drawn too small.

Example: Pleurocystites squamosus (2026-12-13). On the new model the body share is 0.408, so MeshSpan is
1.39 units while the theca is 0.80 units. With sizeCm 3 the theca draws at about 1.7 cm instead of 3 cm.
Crinoids, cystoids, stalked Ediacaran fronds and long-armed brittle stars are probably affected the same way.

sizeCm must stay the real typical size, because it also drives combat and the encyclopedia. Don't tune it
to make up for this. A fix belongs in the map code, for example a per-species body-span override or a
thickness-weighted body measure. It needs a recompile, so it is left for later.

Also: Coronacollina acula - the longest side is the spicule span, so the body draws far below sizeCm 2 cm (spicules already shortened to ~5x body width; real ones up to ~18x).

Also: Mischoptera nigra (2026-12-13) - sizeCm is the wingspan (18 cm, flier convention), but body plus long cerci is about 1.4x the span, so the longest side is the body and the wingspan draws at about 13 cm. Long-tailed or long-cerci fliers (other megasecopterans, mayflies with long tail filaments) are probably affected the same way.

Also: Architeuthis dux (2026-12-13) - sizeCm 1200 is the sourced total length including the feeding tentacles (~5 mantle lengths), so the mantle and head draw at only about 40% of the map icon and the tentacles as thin strings. Long-armed cephalopods are affected the same way; sizeCm kept.

Also: Taenia saginata (2026-12-13) - sizeCm 600 is the ribbon length, but the model (like every specimen photo) lays the ribbon in folds: ribbon 12.2 units vs longest side 2.13 (x5.7), so the drawn worm stands for ~34 m of ribbon. A straight ribbon would be an unreadable hairline. Other long tapeworms (T. solium, Diphyllobothrium) are probably affected the same way; sizeCm kept.

Also: Maasai giraffe (2026-12-13) - the longest side of the model is its height (head up), not its length, so sizeCm 420 (head-body length) draws the animal about 4.2 m tall instead of the real 5.5-5.8 m. Tall animals whose height exceeds their length (giraffes, possibly Sivatherium/Aepycamelus) are affected the same way; sizeCm kept.

Also: Archaeocidaris wortheni (2026-12-13) - sizeCm 6 is the test diameter (the standard echinoid measure), but the ~105 long spines spread about 3.3x the test, so the longest side is the spine span and the test draws at about 1.8 cm. Long-spined sea urchins (cidaroids) are probably affected the same way.

Also: Palingenia longicauda (2026-12-13) - sizeCm 4 is the body length (insect rule, cerci excluded), but the two tail filaments take the model to ~12 cm, so the longest side is the filaments and the body draws at about a third of its size.

Also: Megarhyssa macrurus (2026-12-14) - sizeCm is the body length (~5 cm), but the real-length ovipositor (~1.8x body) makes the model about 2.8x the body, so the longest side is the drill and the wasp body draws at well under half of sizeCm. Kept the real ovipositor (user decision: do not distort the model for the map). Other long-ovipositor parasitoids (Rhyssa, Megarhyssa spp.) are affected the same way.
