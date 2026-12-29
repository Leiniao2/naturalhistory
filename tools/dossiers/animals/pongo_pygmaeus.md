# Pongo pygmaeus (Bornean orangutan), models PongoPygmaeus (flanged male) + PongoPygmaeusFemale

1. **Identity**: Hominidae, Ponginae. Look-alikes: Sumatran and Tapanuli orangutans.
2. **Age**: Pongo from the Early Pleistocene (~2 Ma, southern China/SE Asia; PBDB); species split ~0.7 Ma (Nater et al. 2017). Game: Quaternary-present OK.
3. **Size**: males ~1.4 m tall (sitting ~0.97 m), 50-100 kg; females ~1.1 m, 30-50 kg (ADW). sizeCm OK.
4. **Sexes / stages**: strong bimaturism. Flanged adult males: broad flat cheek pads (flanges) framing a grey face, a big pendulous throat sac, long shaggy hair. Females and unflanged males: narrow bare face, no pads, no sac, about half the weight. Main model = flanged male (the iconic look players recognise); femaleModel = female (unflanged males look the same). Young not a form.
5. **Body plan** (refs/02 flanged male face front, refs/07 flanged male face + throat sac front, refs/08 female front-quarter, refs/01 juvenile sitting front, refs/05 female with young, refs2 various): very long arms (span > 2 m), short bowed legs, no tail, pot belly, flat face with a short muzzle.
6. **Surface**: long sparse coarse hair; bare dark-grey face skin.
7. **Colour**: deep rust-red to maroon hair (Bornean darker than Sumatran); face grey-black. Known.
8. **Posture/movement**: arboreal clamber; on the ground walks on fists and feet. mapHip 0.5.
9. **Ecology**: frugivore of lowland rainforest.
10. **References** (Commons): refs/02 + refs/07 flanged male (face, front); refs/08 female (front-quarter); refs/01 juvenile (front); refs/05 mother and young (side); refs/04 Ouwehands (walking, side). No top view.
11. **Data**: added femaleModel.

Model review 2026-12-17 (w_vert2), 3 rounds (species script only; shared builder nh_neo_quad untouched): cartoon orange (coat 0.70,0.32,0.10 linear) -> deep rust (0.38,0.12,0.03); grey bulb snout with tiny buried pads -> shorter face (head_len 0.22 -> 0.12), dark face skin, broad forward-facing cheek pads (0.075 x 0.13) and a dark throat sac on the male; thicker arms (leg_r 0.055 -> 0.068); new female form (x0.82, no pads/sac). Tris 24698 -> 24560 (both). Left (needs a proper ape builder): face still a rounded muzzle rather than a flat dish, hind legs crude, no long hanging arm hair; female face reads crudely. Unverified in-game.

## Rebuild 2026-12-17 (w_vert3), 5 rounds: own geometry instead of nh_neo_quad
References as above (w_vert2 refs: 02 flanged male face front, refs_face/02 face close-up, refs/04 ground walking side, refs/05 female and young side, refs/08 female front-quarter, refs2/04 flanged male sitting front). Top view: none found; inferred.
New species script (helpers _loft/_ik/_frame_ellipsoid from nh_neo_hominin, no builder change): ground fist-walking pose, trunk sloping from hips (0.50) up to heavy shoulders (0.84), pot belly; arms 0.40 + 0.39 (reach the ground nearly straight, span ~2x trunk), fists walked on the knuckles with a short thumb; short bowed legs (0.27 + 0.25) with knees out and hooked feet (curled toes, short big toe); shaggy locks of varied length hanging from both arms, flanks and belly.
Face: flat, broad dish; brow over forward-facing, close-set eyes (r 0.0135, set by ray cast so they sit in the face); low flat nose bridge and nose pad with nostrils; jutting jaws, long thick upper lip, pouting lower lip, chin. Flanged male: tall cheek pads (0.16 x 0.21 m) framing the face, a throat sac draped over the chest, beard. Female: no pads or sac, narrower face, cheeks, x0.82.
Face colour lightened to dark grey (0.17, 0.15, 0.14). Tris 24560 -> 18318 (both).
Scores: proportions 2, silhouette 2 (long arms, low head, short legs), anatomy 2, face 2 (male), 1-2 (female), posture 2, surface 1 (arms are smooth tubes under the locks), colour 1 (deeper rust than the photos' orange). Unverified in-game.

## Re-audit 2026-12-28
- Refs: the 2026-12-18 session's Commons set (b05 refs_pongo: flanged male face/side 01, female face 02, flanged male
  sitting front 03, female + young climbing 04).
- Before: arm and flank hair were round tubes of even thickness that read as a comb of slabs; arms bare tubes; coat a
  deeper rust than the photos; cheek pads thick balloons; the throat sac painted as dark bare skin (photos: hidden
  under the orange beard).
- Fixes: lock() now builds flattened, tapering hanks (broad along the curtain, thin through it, a narrower ragged tip)
  that overlap into a shaggy fringe; 10 x 3 hanks per arm (was 7 x 2); arm tubes thickened by ~25% as a hair sleeve;
  streaky shag displacement on all hair after fusing; coat (0.38,0.12,0.03) -> (0.48,0.17,0.05); cheek pads thinner
  (0.030 -> 0.022) and a little smaller; throat sac painted as rust beard. Female (PongoPygmaeusFemale) re-exported
  with the same changes.
- Left: face side still flat-disc flanges; the hair is still a geometric stylisation (needs a fur-card approach for
  better), belly bare-dark. LOD0 18318 tris (unchanged).
