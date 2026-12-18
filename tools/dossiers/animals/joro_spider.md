# Trichonephila clavata — Joro spider

1. **Identity**: a golden orb-weaver (Araneidae, formerly Nephilidae), East Asian, invasive in the south-eastern USA. Look-alikes: other Trichonephila (T. clavipes, T. plumipes).
2. **Age**: living; game firstAge Quaternary, right.
3. **Size**: female body 1.7-2.5 cm, leg span up to about 10 cm; males 0.7-1 cm. Game sizeCm 2.5 (female body), right.
4. **Sexes**: strongly dimorphic. The modelled form is the large adult female (the one people notice); males are small, brown and plain.
5. **Body plan** (Commons 01 side, 03 dorsal, 07 three-quarter):
   - abdomen a long, fat cylinder with rounded ends: length : width about 2.0-2.3 (03, 07), length : depth about 2.7-3 (01);
   - cephalothorax small, about 1/3 the abdomen length, low, covered in silvery-grey hair (01);
   - eight very long legs, I and II longest (span about 4x body length), III short; legs gently curved.
6. **Surface**: smooth, glossy cuticle with fine hair; no geometry-level texture. Detail skin.
7. **Colour** (known): abdomen yellow with 3-4 broad blue-black / greenish cross bands on the back and complex bands on the flanks; a bright red patch low on the rear flanks and underside near the spinnerets; carapace dark under silvery hair; legs black with yellow bands at the base of each segment.
8. **Movement**: hangs in its web most of its life; on the map it is drawn standing (mapStyle Ground, mapLegs 4, mapHip 0.23), which fits the builder.
9. **Ecology**: ambush predator of flying insects in large golden orb webs on trees, buildings and power lines.
10. **References** (Wikimedia Commons, fetched 2026-12-17):
    - 01 Joro_Spider_-_Trichonephila_clavata_(50564813031).jpg: side view, best profile, shows red patch and silvery carapace.
    - 04 Trichonephila_clavata.jpg: ventral/front view in web.
    - 03 Trichonephila_clavata_Kyoto.jpg: dorsal view, abdomen bands and width.
    - 07 Trichonephila_clavata_in_Hamada,_Shimane_02.jpg: three-quarter view.
    - No true head-on view; front inferred from 04 and 07.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (1468 tris): abdomen far too slim (w/L 0.28 vs about 0.45 in photos, h/L 0.25 vs 0.33), carapace black instead of silvery, red patch hidden under the belly, 5-sided legs. Scores: proportions 1, silhouette 1, anatomy 2, colour 1.
- **r2**: new opt-in nh_orbweaver params (abd_dark_frac, abd_tip_from, abd_tip_nz, abd_res, ceph_top, leg_sides; defaults unchanged). Abdomen 0.135 x 0.30 x 0.10 half-sizes, silvery carapace top, red patch up the rear flanks, 8-sided legs. 5.5 thin stripes read as noise.
- **r3-r4**: 3.5 broad bands (dark 42%), abdomen 20x40 segments; the dorsal render matches photo 03. Passes. LOD0 2896 tris (LOD1 1010, LOD2 344). Unverified in-game.

## Forms (2026-12-17)
- Male JoroSpiderMale: body 0.7-1 cm against the female's 2-2.5 cm (scale 0.38), slender orange-brown, plain brown legs, no bands (opt-in nh_orbweaver `scale`); 1944 tris; species.json forms share 0.35, mapHip 0.23. From descriptions and the size ratio; no male photo was compared. Unverified in-game.
