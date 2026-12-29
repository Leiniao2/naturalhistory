# Sivapithecus indicus - dossier

## 1. Identity
- *Sivapithecus indicus* Pilgrim, 1910; Hominidae, Ponginae (stem pongine, near the orangutan line). Game group "Great ape".
- A chimp-sized Miocene ape with an orangutan-like face on a monkey-like, pronograde quadrupedal body.
- Closest living look-alike: orangutan (face, hair colour - inferred), large monkey/baboon (body plan, gait).

## 2. Age
- Genus 12.5-8.5 Ma; *S. indicus* ~12.5-10.5 Ma (Chinji to Nagri Fm., Siwaliks, Middle-Late Miocene) - Wikipedia "Sivapithecus".
- Game: Neogene-Neogene. OK.

## 3. Size
- Body mass males ~30-45 kg, females ~20-25 kg (DeSilva et al. / Morgan et al. 2015 innominate paper summaries; search results).
- Head-body length of a 30-45 kg ape ~70-90 cm. Wikipedia gives "about 1.5 m body length, similar to an orangutan" (unsourced, likely overall).
- sizeCm 90: kept (head-body of a large male; not a clear error).

## 4. Sexes
- Strongly dimorphic in size and canines ("Ramapithecus" = possibly the female). Modelled: adult male.

## 5. Body plan and proportions
- Postcrania (two humeral shafts GSP 30730/30754, phalanges, innominate): pronograde palmigrade quadruped,
  humerus anteriorly convex, monkey-like narrow torso; curved phalanges (good grasping/climbing). Pilbeam et al. 1990.
- Skeletal life drawing (museum panel, w4 below): back nearly level, shoulders ~= hips; arms ~= legs in length;
  belly clearance ~0.5-0.55 of height; head carried forward at shoulder level; skull ~1/3 trunk length.
- Skull (GSP 15000; AMNH cast; S. sivalensis recon at ICP): concave/dished face, tall narrow orbits close together,
  no brow torus, big flaring zygomatics, long deep prognathic muzzle, large procumbent central incisors, big canines,
  deep mandible.
- Hands palmigrade (palm flat, fingers forward), feet flat with an opposable big toe. No tail. Small ears (inferred).
- Model (final): height/length 0.68, width/length 0.32, belly clearance/height 0.55, back level, head forward at
  shoulder level, muzzle projecting ~0.6 head lengths.

## 6. Surface
- Long coarse hair (inferred, orangutan-like); geometry carries the shaggy displacement, fur normal map the fine strands.
- Bare face, palms and soles.

## 7. Colour (inferred)
- Reddish-brown long hair, darker on underside and limbs; dark grey/bluish-grey bare face (orangutan; the museum bust
  w1 shows a blue-grey face); brown eyes.

## 8. Posture and movement
- Quadrupedal walk on ground and in trees, climbing. Game: mapStyle Ground, mapLegs 2 (pairs). mapHip 0.45 -> 0.52 so
  the full legs swing below the belly in the new model (belly bottom at ~0.55 of height).

## 9. Physiology and ecology
- Thick-enamelled molars: hard/tough fruit and seeds; forests and woodland of the Siwalik floodplains.

## 10. References
- Side: museum skeletal life panel with mounted skull cast (Commons "Sivapithecus indicus 2.jpg", "...3.jpg") - side.
- Front/three-quarter: restoration bust, Commons "Reconstruction of Sivapithecus indicus ... (32412275486).jpg" - front.
- Skull: Commons "Sivapithecus skull AMNH.jpg" (side), "Sivapithecus indicus skull cast.jpg" (oblique), ICP Sabadell S. sivalensis recon (side).
- Living analogue photos: iNaturalist research-grade *Pongo* photos (30, several viewpoints, colour, face) - front/quarter.
- Text: https://en.wikipedia.org/wiki/Sivapithecus ; Pilbeam et al. 1990 (Nature, humeri); Morgan et al. 2015 (innominate, J Hum Evol).
- No top view found (Commons search and iNaturalist; none for an extinct ape); dorsal outline inferred from the skeletal
  panel and a monkey-like narrow torso (Pilbeam 1990): chest wider than the waist, moderate hips.

## 11. Data problems
- mapHip 0.45 -> 0.52 (model change). sizeCm kept 90. Description: fine (genus age range quoted for the genus).

## Face (rework 2026-12-13)
- References: front = restoration bust (Commons "Reconstruction of Sivapithecus indicus ...") and unflanged female
  orangutan photos (iNaturalist research-grade *Pongo*, Commons zoo photos); side = AMNH Sivapithecus skull cast
  (side) and the ICP S. sivalensis recon. No unflanged orangutan true-profile photo downloaded (Commons 429s).
  Cheek flanges are a male-orangutan trait and are NOT modelled (not known for Sivapithecus).
- Old head: a round balloon muzzle wider than the face (snout reaching 0.245 head units ahead of the cranium centre),
  bead eyes with pupils, smiley mouth on the balloon, skin on the whole side of the head.
- New head (head-local units, x1.12): close-set almond eyes (centres +-0.024) sunk in carved tall orbits under thin
  arched rims, dark-brown sclera and amber iris; dished, flat nasal strip; flaring zygomatics filled down into the
  muzzle by maxillae; broad prognathic muzzle 0.080 wide, upper lip ~0.16 ahead of the cranium centre (was 0.245),
  low nose pad with slanted nostrils; wide straight mouth crease (0.074); receding chin, deep mandible; hair on
  the sides/back of the head and throat, bare skin on the face only; small ears hidden in the hair.
- Fuse voxel 0.0105 -> 0.0065 for facial detail; LOD0 11326 -> 12804 tris.

## Re-audit 2026-12-28 (model-iterate, 3 rounds)
- New refs this round: Commons "Sivapithecus indicus 2.jpg" (museum skeletal panel, side), "Reconstruction of
  Sivapithecus indicus ... (32412275486).jpg" (bust, front), "Sivapithecus sivalensis.JPG" (ICP skull recon, 3/4),
  "Sivapithecus indicus 3 (cropped).jpg" (GSP 15000 face); 16 iNaturalist research-grade *Pongo pygmaeus* photos
  (unflanged female faces front and 3/4, e.g. obs 146281324, 168068782).
- Fixes: arms rebuilt as one continuous tube with an elbow set slightly back, full deltoid, forearm taper to a slim
  wrist (old: post-like arm with a flat tube cap showing at the shoulder); legs one continuous hip-knee-ankle tube with
  calf, hamstrings and a raised heel (old: a notch at the knee); long curved palmigrade fingers and toes with an opposable
  thumb/hallux; face: nasal bridge fills the saddle above the muzzle, nose raised to ~0.4 of eye-to-mouth (bust and
  Pongo photos; was ~0.7), mouth crease now runs back along the muzzle sides to corners under the cheekbones (long
  prognathic jaws of GSP 15000), eyes 12% larger.
- Measured: height/length 0.72, width/length 0.36, belly clearance/height 0.56; longest side = body length.
- LOD0 12804 -> 12803 tris. Unverified in-game.
