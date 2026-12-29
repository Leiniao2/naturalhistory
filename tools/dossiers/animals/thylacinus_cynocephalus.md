# Thylacinus cynocephalus (thylacine, Tasmanian tiger), model ThylacinusCynocephalus

1. **Identity**: Thylacinidae (Dasyuromorphia). Look-alikes: dogs/wolves (convergent).
2. **Age**: Pleistocene (~2 Ma, PBDB) to 1936 (last captive, Hobart). Game: Quaternary OK.
3. **Size**: head-body 1.0-1.3 m, tail 50-65 cm, shoulder ~60 cm, 15-30 kg (Paddle 2000). sizeCm OK.
4. **Sexes / stages**: males larger; both sexes have a backward-opening pouch (male's covers the scrotum), not visible at map scale. No form.
5. **Body plan** (refs/01 Gould plate, side; refs/03 Hobart Zoo 1928, side; refs/02 Washington Zoo c.1904, three-quarter; refs/08 ZSL 1928; refs2/05 Max Fritz 1876; refs/04 pup in jar): dog-like but long-backed and low at the hips, stiff thick-based tail tapering straight back, large head with a long muzzle and wide gape, short erect rounded ears, digitigrade feet.
6. **Surface**: short coarse fur.
7. **Colour**: sandy yellow-brown to grey-brown; 13-19 dark brown bands from mid-back over the rump onto the tail base, running down the flanks and longer at the rear; cream belly and around the eyes. Known (photos B&W; Gould and skins).
8. **Posture/movement**: stiff trot; could stand on hind legs and tail. mapHip 0.4 OK.
9. **Ecology**: nocturnal predator of wallabies and birds.
10. **References** (Commons): as in 5.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 6 rounds: pale beige with 3-4 broad blurred saddles and round mouse ears -> sandy (0.54,0.42,0.26 linear) with 11 crisp dark bands from mid-back to the tail base reaching further down the flank at the rear (own stripes() pattern in the species script; 16 bands aliased into blotches on the 0.014 voxel mesh), short erect ears, wider muzzle (snout_r 0.032/0.036 -> 0.042/0.048), slimmer tail held low. 30000 tris unchanged. Left: fewer bands than the real 13-19, no pale eye ring. Unverified in-game.

## Re-audit 2026-12-28 (batch 18): face rework
- Refs (Wikipedia media list "Thylacine"): ThylacineHobart1933.jpg (SIDE), Thylacinus_cropped.png (Washington Zoo, SIDE +
  FRONT face of the second animal), Thylacine_at_Beaumaris_Zoo_1936 (3-4 front, FACE), Thylacines.jpg (colourised
  group, 3-4), Thylacine_and_Coyote_skulls.jpg and Beutelwolfskelett_brehm.png (skull/skeleton SIDE), Thylacine_cubs.
  No top view (inferred from the front photos: narrow chest, long narrow trunk).
- Found (face 0): the builder's tube snout with a ball nose, bead eyes under a cartoon brow, spike/horn ears; LOD0
  30,000 tris (default max_tris); tail rising then hooking down (tail_droop 0.5) instead of the stiff straight tail held
  back and slightly down.
- Changes: own lofted head (12 rows: broad flat crown over wide cheeks, shallow stop, long tapering muzzle ~0.5 of head,
  radial brow/cheek/masseter/lip/orbit offsets), small black nose pad with comma nostrils, dark gape line back under the
  eye, short round-topped cupped ears (7 cm) set wide, eye r 0.012 in a pale eye ring, pale lips, darker muzzle bridge;
  builder head shrunk inside; tail_droop 0.5 -> 0.3; 14 bands (was 11); max_tris 4300 -> LOD0 30.0k -> 13.7k tris.
  mapHip 0.47 kept (model 0.48).
- Left: the builder's hind leg is a straight column (no long low hock as in the photos); flank stripes faint toward the
  shoulder. Verdict improved.
