# Panthera onca (jaguar), model Jaguar

1. **Identity**: Felidae, Pantherinae; the largest cat of the Americas. Look-alike: leopard (slimmer, smaller head, rosettes without central dots).
2. **Age**: Panthera onca from ~0.85 Ma (Early-Middle Pleistocene, PBDB/literature; P. onca augusta in N. America). Game: Quaternary-present. OK.
3. **Size**: head-body 1.1-1.85 m, tail 45-75 cm, shoulder 63-76 cm, males 56-96 kg (Wikipedia, ADW). sizeCm 185 (incl. part of tail) OK.
4. **Sexes / stages**: females 10-20 % smaller, same coat; no strong dimorphism, no form needed. Cubs are spotted like adults (woollier), not modelled. Melanistic morph exists (~6 %), not a form.
5. **Body plan** (side photo refs/02 male walking, refs/01 lying): stocky, deep chest, short thick legs (leg/shoulder height ~0.5), tail short (~1/3 head-body). Head massive and round, broad cheeks, short broad muzzle projecting ~1/3 of head length in profile, eyes forward-facing under a brow, small rounded ears set low at the sides of the crown; digitigrade, 5 front / 4 hind toes.
6. **Surface**: short coat; rosettes in normal map / vertex colour only.
7. **Colour** (refs/02, 05): golden-orange coat, paler lower flank, white belly/throat/inner legs with black blotches; rosettes are large broken rings with dark centres and 1-3 dots, smaller solid spots on head and legs, black ear backs with pale spot, black lip line, pink-brown nose, golden-yellow eyes. Known.
8. **Posture/movement**: walk/trot, stalks; solitary. mapStyle Ground, mapGait Run, mapHip 0.36 OK.
9. **Ecology**: apex predator of forest and wetland, crushes skulls and turtle shells with its bite; swims well.
10. **References** (Commons): refs/02 male Three Brothers River (side, walking, best side); refs/05 Jaguar head shot (face three-quarter); refs/01 male Rio Negro (front, lying); refs/08 Chapultepec zoo (three-quarter, lying); refs2/05 drinking (front/top-ish). No true dorsal view found; inferred from body width.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 4 rounds: coat colour pale lemon -> golden-orange (linear 0.84/0.60/0.24 -> 0.76/0.49/0.15); face was a flat-fronted box with a white "hamster" mouth band: cranium domed, muzzle lengthened (nose tip y -1.05 -> -1.07, steeper nose bridge), white limited to whisker-pad sides and chin, ears raised clear of the skull and made larger (0.05 -> 0.055x0.058), eyes 12 % bigger. Left: rosettes still read as smeared blotches at the voxel resolution (VOXEL 0.029), face only moderately like the photos (score 1). 25.6k tris (unchanged budget). Unverified in-game.

## Re-audit (2026-12-28)
- **Refs**:
  - Commons "Jaguar head shot.jpg" (three-quarter face, best);
  - "Panthera onca at the Toronto Zoo 2.jpg" (side face);
  - "Jaguar (Panthera onca palustris) male Three Brothers River 2.jpg" (side, walking);
  - iNaturalist research-grade photos (scratch inat_jag; obs 07 walking side).
- **r0 problems**:
  - The face was a hamster: cheek balls bulged out at x ±0.12 (r 0.085), with whisker-pad balls in front of the nose.
  - A full-width white mouth band with a black grin line.
  - Goggle eyes (r 0.029) with heavy liner, and the nose stuck on the nose bridge.
  - The rosettes and spots were smeared star-shaped vertex-colour blobs even after the refine pass, at 25.4k tris.
- **Fixes (species script only)**:
  - The head is now its own finer shell (voxel 0.016) with a buried neck stub.
  - Cheek ruffs: x 0.100, r 0.066, blended into the skull.
  - Whisker pads: r 0.030, tucked under the nose.
  - Smaller, recessed chin.
  - Mouth line on the sides only.
  - Almond eyes (0.023 × 0.015) with a thinner liner.
  - The nose leather is now at the muzzle tip.
  - All markings are now surface discs instead of vertex colour:
    - 147 rosettes, each a darker-orange centre with a broken ring of 4-6 black blotches and 1-2 central dots, at 0.072 spacing;
    - solid spots on the legs, neck and tail base;
    - big blotches on the white belly;
    - small spots over the crown and cheeks.
  - The body voxel goes 0.029 → 0.037 to pay for this; the refine pass was dropped.
- Tris 25,406 → 21,867. Face ~1.5: the eyes still read a little round. Unverified in-game.
