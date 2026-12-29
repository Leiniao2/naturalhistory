# Ambulocetus natans (dossier)

## 1. Identity
Ambulocetus natans Thewissen, Hussain & Arif 1994; Ambulocetidae, archaeocete whale. "Walking swimming
whale". Look-alike: crocodile body / sea otter swimming style.

## 2. Age
Early-middle Eocene, ~48-47 Ma; Kuldana Formation, Punjab, Pakistan (Wikipedia). Game: Paleogene. OK.

## 3. Size
~3 m long (Wikipedia; NYIT Thewissen lab "11-12 ft"); 141-720 kg (~250 kg commonly cited). sizeCm 300 OK.

## 4. Sexes and life stages
Unknown. Modelled: adult.

## 5. Body plan and proportions (holotype ~80 % complete skeleton; AMNH / Thewissen restorations)
- low, crocodile-like body held just off the ground; hips higher than shoulders.
- forearm 17 cm, five widely spaced fingers (small front feet); femur 29 cm, hind feet "huge, probably
  longer than the femur", flattened phalanges -> probably webbed; five hoofed digits.
- long thick tail (~20 caudals inferred), NO fluke.
- long broad snout; eyes high on the head, facing up (crocodile-like).
- semi-sprawling gait on land, like sea lions; swam by paddling with the hind feet (Thewissen).
- **Face landmarks:** holotype skull / Melbourne mount + restorations: long crocodile-like toothed snout with an interlocking tooth row, eyes high on the head, tiny ears, nostrils at the tip. Photos: refs/02, refs/03.

## 6. Surface
Short fur or thin hair inferred (mammal; mapFur 0.4 kept).

## 7. Colour (inferred)
Dark grey-brown, paler underside.

## 8. Posture and movement
Ambush predator in estuaries; on land low walk. mapHip 0.23 -> 0.29 measured.

## 9. Physiology and ecology
Carnivore; brackish/fresh/salt water (isotopes: drank both).

## 10. References
- refs/01 Bogdanov restoration (side, swimming); refs/03 underwater restoration (front-quarter); refs/02 and
  refs/06 skeletal mount casts (quarter, lateral); refs/04-05 size charts (side). All Wikimedia Commons.
- No front-on or top view found: inferred from the skeleton and crocodiles.
- Wikipedia https://en.wikipedia.org/wiki/Ambulocetus ; https://www.amnh.org/explore/news-blogs/ambulocetus-walking-whale ;
  https://www.nyit.edu/?p=4479 .

## 11. Data problems
- mapHip 0.23 -> 0.29; added mapLegFront 0.29 / mapLegRear 0.60 (long tail).
- Builder: nh_pal_quad (not nh_pal_whale), untouched.

## Model log
- 2026-12-14 face rework: tooth row (9 per side) replaces the two tusks, set eyes 0.095 high under a strong brow, long gape, slit nostrils; head narrowed (head_w 0.32 -> 0.27, snout_r 0.23/0.14 -> 0.22/0.12); front view still reads broad; score 0 -> 1-2
- 2026-12-14 face rework 2: narrowed skull and snout for the front view (head_w 0.27->0.23, snout_r 0.21/0.11, snout_flat 0.7, carnivore wedge muzzle), eyes raised (z 0.28, eye_fwd 0.2). Face 1.5 -> 2. Tris 15.3k.
- 2026-12-28 re-audit (batch 23), 4 rounds. Refs (Commons via en/de Wikipedia media lists): AmbulocetusNatansPisa.JPG (mounted
  skeleton, side - thorax depth ~0.13 of total length, skull ~0.27), Ambulocetidae_-_Ambulocetus.JPG (mount, front three-quarter),
  WhaleEvolutionPisa (skull, lateral: snout deep at the base, big conical teeth ~1/4 of snout depth), Ambulocetus_new_NT_small.jpg
  (N. Tamura restoration, three-quarter), Ambulocetus_size.png (silhouette, side). No top view: inferred from the mount.
  Old: trunk a thin sausage (depth ~0.07 of length, half the skeleton's), stub legs, tiny teeth.
  Changes: depth 0.15 -> 0.21, belly 1.05 -> 1.08, shoulder/hip 0.40/0.44 -> 0.60/0.63 (legs show, belly clearance/height
  0.29 -> 0.32 so mapHip 0.29 -> 0.32), fore_r/hind_r 0.052/0.064 -> 0.060/0.074, tail 0.90 -> 0.82 long, head larger
  (head_len 0.34 -> 0.36, head_h 0.27 -> 0.31, snout root/tip radius 0.21/0.11 -> 0.30/0.12), teeth 0.05 -> 0.12 head units.
  15311 -> 15283 tris. Left: snout still a fairly even tube; front feet are plain pads (nh_pal_quad "web").
