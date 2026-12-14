# Undina penicillata (undina_penicillata)

Model not yet through the model-iterate loop; this file holds data notes only.

## Classification note (2026-12-13)
- Group "Lobe-finned fish" -> "Coelacanth" (latimeriid coelacanth). Prey lists of contemporaneous predators that took it under the old group were given the new token (prey_tool apply).

## Model-iterate pass (2026-12-13)
1. **Identity**: Undina penicillata Münster 1834, Latimeriidae, Coelacanthiformes (group Coelacanth: correct). Look-alike: Latimeria chalumnae.
2. **Age**: genus Sinemurian-Tithonian (Wikipedia, 2021 study); U. penicillata Late Jurassic Solnhofen/Painten (~152-150 Ma). Game Jurassic: OK.
3. **Size**: Wikipedia cites a ~25 cm specimen; Solnhofen coelacanths: Coccoderma the smallest at "barely more than 30 cm" (Swiss J. Palaeontol. 2022 fig. caption), implying Undina larger; slabs commonly 40-50 cm. Sources disagree; sizeCm 50 kept and listed for the user.
4. **Sexes**: unknown; adult modelled.
5. **Body plan** (slabs refs 02-06): length : depth ~3.2-3.5 (without fins); head to gill cover ~1/4 of total length; first dorsal a rayed fan above the pelvics; lobed (stalked) pectoral, pelvic, second dorsal and anal fins; diphycercal caudal of broad upper and lower lobes with a small supplementary lobe; large cycloid scales.
6. **Surface**: large scales (normal map), fin rays (normal map).
7. **Colour**: unknown; Latimeria-like steel blue with pale blotches (inferred).
8. **Posture/movement**: slow swimmer, hovering near the bottom (by analogy with Latimeria). mapStyle Swim; model horizontal, head -Y: correct.
9. **Ecology**: ambush predator of fish and invertebrates.
10. **References** (Commons): 02 Undina penicillata Ob. Jura Painten (side, best); 03 Latimeriidae - Undina penicillata (side); 04 Undina penicillata.jpg (side, scales); 05/06 casts Göteborg (side, slab seen obliquely). No front or top view found: inferred from Latimeria (round-oval section, pectorals low behind the gill cover). Text: https://en.wikipedia.org/wiki/Undina_(fish) ; https://sjpp.springeropen.com/articles/10.1186/s13358-022-00257-z/figures/7
11. **Data problems**: sizeCm 50 vs Wikipedia's 25 cm specimen (uncertain, not changed).

### Model result (4 rounds)
r0: fins were stick stalks with diamond blades, a triangular first dorsal, triangular flag tail lobes and a pale-ringed goggle eye. r1-r3: all fins rebuilt as aerofoil paddles (nh_foil) - leaf-shaped lobed fins on thick fleshy stalks, a rounded fan first dorsal, broad round-tipped upper/lower caudal lobes from y 0.38 plus a stalked supplementary lobe; eye set flush with a dark rim; body 12% deeper; gill cover moved back (head ~1/4). Tris 10.7k -> 13.7k.
