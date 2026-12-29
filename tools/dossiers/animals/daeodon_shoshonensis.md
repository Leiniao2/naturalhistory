# Daeodon shoshonensis (dossier)

## 1. Identity
Daeodon shoshonensis Cope 1879 (incl. "Dinohyus hollandi"); Entelodontidae, Artiodactyla
(Cetancodontamorpha). The largest "hell pig". Look-alike: warthog / giant forest hog head on a bison-like body.

## 2. Age
29-19 Ma, latest Oligocene - early Miocene (Wikipedia). Game: Paleogene-Neogene. OK.

## 3. Size
Shoulder 1.77 m, length 3.7 m, skull 90 cm, males >=750 kg (Wikipedia; Carnegie "Dinohyus" mount). sizeCm 360 OK.

## 4. Sexes and life stages
Dimorphism in jaw tubercles/flanges likely (entelodonts); unknown in detail. Modelled: adult.

## 5. Body plan and proportions (Carnegie / AMNH mounts; Archaeotherium skeletals)
- length (snout-rump) : shoulder ~2.1; head ~0.24 of total length.
- tall thoracic spines: high withers hump, back sloping to a lower rump.
- long slender limbs, two toes per foot, no dewclaws (cursorial), fused forearm bones.
- huge long head on a short, light neck; small cheek (jugal) flanges and small chin tubercles in Daeodon.
- eyes high, set back; small pointed ears.
- **Face landmarks (2026-12-14):** Face (entelodont skulls; Harder/Knight restorations; wild boar as look-alike): long deep snout ending in a flat dark nose disc with forward nostrils; long lip line rising to the cheek flanges; small eyes high under a heavy brow; erect pointed ears.

## 6. Surface
Short sparse bristly hair inferred (pig-like); normal-map level.

## 7. Colour (inferred)
Dark brown, darker dorsum, paler underside.

## 8. Posture and movement
Cursorial walk/trot. mapHip 0.52 (belly 0.849 / height 1.645).

## 9. Physiology and ecology
Omnivore/scavenger; open woodland to grassland of North America.

## 10. References
- refs/04 Daeodon shoshonensis skeletal CM 1594 (lateral, with human scale): head low, high withers, long legs.
- refs/01 Carnegie mount photo (lateral), refs/05 museum mount (front-quarter), refs/02 3D life restoration (quarter).
- refs_ent/01 Heinrich Harder Entelodon (side), refs_ent/04 entelodont skull.
- Wikipedia https://en.wikipedia.org/wiki/Daeodon .
- No top view found: inferred from mounts.

## 11. Data problems
- None for size/age. mapHip 0.47 -> 0.52 (longer legs after the CM 1594 skeletal); added mapLegFront 0.39 / mapLegRear 0.85 (measured from the FBX).

## Follow-up 2026-12-13
- Added a deep, laterally flattened snout (taller than wide) and a broader hump base in head_extra. Side view snout now deep; head-on it still reads somewhat tubular because the head is pitched 32 deg down; top view still shows a crease along the withers (nh_neo_quad hump is a narrow ridge). Leg positions unchanged (front 0.39, rear 0.85 from FBX).

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set small eyes under a heavy brow, nose disc + nostrils, lip line, cupped pointed ears (builder ears 'none', bead eyes/lids removed; nh_neo_quad untouched).

## Re-audit 2026-12-28 (model-iterate, 5 rounds) - rebuilt on nh_pal_quad
- References (Wikipedia media list, fetched 2026-12-28): CM 1594 skeletal with human scale (lateral), "Dinohyus"
  Carnegie mount (lateral + skull close-up), 3D life restoration (Daeodon_shoshonensis_.png, three-quarter),
  Knight entelodont (side); wild boar (iNaturalist research-grade, side/front) and warthog as the face analogue.
  Measured on CM 1594: snout-rump ~1.8 x withers height, skull ~0.46 x withers height, ribcage floor ~0.44 x height.
- Before (nh_neo_quad): lumpy separate-ball withers and rump, an anteater-like tapering tube head, bulging knob legs.
- After: rebuilt with nh_pal_quad and the entelodont head / leg helpers of archaeotherium_mortoni.py
  (imported): deep, laterally narrow wedge snout (snout_r 0.40/0.24 head units, flat 0.58), jugal flanges and chin
  knobs, canines; a withers ridge tube sloping to lower loins (shoulder 1.12 vs hip 0.90); clearance 0.33 -> 0.43;
  jointed slim legs. nh_face_post FACE dropped (the pal_quad face options carry eyes, nose disc, lips, ears).
- Map: mapHip 0.52 -> 0.43, mapLegFront 0.39, mapLegRear 0.85 -> 0.86 (measured on the new FBX).
- Still differs: smooth skin (no bristles in geometry), flanges subtle (as in Daeodon), no top view found.
