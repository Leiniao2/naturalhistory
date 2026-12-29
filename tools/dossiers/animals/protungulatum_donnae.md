# Protungulatum donnae (Protungulatum)

1. **Identity**: Protungulatum donnae Sloan & Van Valen 1965; stem eutherian or early placental (Pan-Euungulata in recent studies; formerly Arctocyonidae). Generalised small terrestrial mammal; living look-alike: tree shrew / rat-sized opossum-like insectivore-omnivore.
2. **Age**: genus 70.6-63.8 Ma, late Maastrichtian-Puercan (Wikipedia); the Cretaceous records (Archibald et al. 2011) are debated (possible reworking). Game Paleogene-Paleogene; description says within a few hundred thousand years after the impact (Puercan) - kept, Cretaceous range listed as open question.
3. **Size**: rat-sized, 25-30 cm with tail ~body (no measured body length in Wikipedia; estimate from jaw size). Game sizeCm 28 kept.
4. **Sexes**: unknown.
5. **Body plan**: generalised: long body, medium snout, small round ears, five clawed toes, long tail; tarsals suggest terrestrial with some agility (Szalay 1977, via secondary). r0 legs very short (belly clearance 0.24 of height, belly on ground in side view); r1 legs lengthened (shoulder 0.28 -> 0.33, hip 0.31 -> 0.36; clearance 0.35).
6. **Surface**: short fur; normal map.
7. **Colour**: unknown; brown, pale below (inferred).
8. **Posture/movement**: quadrupedal walk/scurry. mapStyle Ground, mapLegs 2. From exported FBX: mapHip 0.24 -> 0.34, mapLegFront 0.18, mapLegRear 0.52 added.
9. **Ecology**: blunt-cusped bunodont molars: insects, fruit, seeds.
10. **References**:
   - https://en.wikipedia.org/wiki/Protungulatum (age, classification; Protungulatum.png life reconstruction, side; jaw photos).
   - O'Leary et al. 2013, Science 339:662 (placental ancestor reconstruction, similar body plan).
   - Commons refs.sh returned 0 images (HTTP 429). No top/front view found; inferred.
11. **Data problems**: map fields above. Open: Wikipedia range starts 70.6 Ma (Maastrichtian), game firstAge Paleogene; the Cretaceous record is disputed, left for the user.

- **Face landmarks:** dentition/restorations, treeshrew (Tupaia) as analogue: pointed snout with moist nose, large dark eyes, small rounded ears. Photos: lf/tupaia/02, 01.

## Model log
- 2026-12-14 face rework: large dark set eyes 0.11, nose pad + side nostrils, soft mouth line, cupped round ears; score 1 -> 2
- 2026-12-28 re-audit (b24). Refs: Wikipedia article images - Protungulatum.png (modern life
  restoration, side: stocky arch-backed body, short legs, long tapering pointed snout, small
  round ears, a thick tail ~body length curving up, grey-brown with a pale cheek/throat),
  Protungulatum_donnae (USNM PAL 442607 jaw), Willow Creek jaw; iNaturalist Tupaia
  research-grade obs (living small-mammal face analogue: pointed snout, round ears). The animal is
  known almost only from teeth and jaws; body and face follow the restoration (inferred).
  r0 scores: silhouette 1 (low rat body, tail longer than the body), anatomy 1, face 1.
  Rebuilt by subclassing phenacodus_primaevus.Phenacodus (nh_loft_ungulate lofted body):
  trunk widened x1.15 and arched (+0.04 at mid-back), legs shortened (lower warp 0.11: belly
  0.168 / height 0.569 = 0.30), long tapering pointed head (0.22, pitch 24), small round ears,
  paws with five claws instead of hooves, thick tail (r 0.062 -> 0.008) curving up; pale
  cheeks and throat. Tris 13115 -> 12632. detail skin -> fur.
- Data: mapHip 0.34 -> 0.30 (measured). Unverified in-game.
