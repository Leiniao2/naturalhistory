# Homo sapiens (modern human), models HomoSapiens (male) + HomoSapiensFemale

1. **Identity**: Hominidae, Homo.
2. **Age**: ~300 ka (Jebel Irhoud, Hublin et al. 2017) to present. Game: Quaternary OK.
3. **Size**: Pleistocene adults ~160-180 cm, 50-80 kg; sizeCm 170 OK.
4. **Sexes / stages**: females ~7-8 % shorter, narrower shoulders, wider hips, breasts, no beard; main model = male, femaleModel = female. Children not a form.
5. **Body plan**: gracile, long legs; high rounded vault, vertical forehead, small brow, flat face tucked under the braincase, projecting chin, narrow nose. Known (common knowledge; no photo references downloaded for this id - the male/female shapes were compared with the Neanderthal set and general anatomy).
6. **Surface**: skin, scalp hair, beard in males.
7. **Colour**: Pleistocene populations variable; model uses medium brown skin, dark hair.
8. **Posture/movement**: upright walker/runner. mapHip 0.51 OK.
9. **Ecology**: hunter-gatherer, global.
10. **References**: anatomy references only (no Commons photo set fetched); cross-checked against the Neanderthal set for the differences (chin, vault, midface).
11. **Data**: added femaleModel. validate.py: "homo_sapiens has no portrait" was there before (not mine).

Model review 2026-12-17 (w_vert2), 3 rounds (shared builder nh_neo_hominin, `human_face` path): ape snout head -> human face (chin, high vault, small nose, eyes with sclera/iris/lids, short beard, hairline); muscled torso; new female form with breasts, wider hips, no beard. 25200 -> 24520 tris (female 24517). Left: mannequin body, mitten hands, blob feet, face crude. Unverified in-game.

## Body review 2026-12-17 (w_vert3), 10 rounds
References now fetched (Commons): refs hs_front/01 "Anterior view of human male, retouched" (CC0, front, full body), hs_front/04 "Anterior view of human female" (CC0, front), hs_post/02 "Posterior view of human male" (CC0, back), hs_hand (hand dorsal diagrams), hs_foot/03 "Leg and foot lateral" (side), nea_mettmann/01 Jebel Irhoud reconstruction, Neanderthal Museum (full body, three-quarter), hs_hitz/01 Oase reconstruction by D. Hitzemann (face front). No full-body side photo found (search "Lateral view of human male" returned nothing): side proportions from anatomy (standard stature fractions: shoulder 0.82, hip joint 0.50-0.52, knee 0.27-0.28, head 0.13 S).
Measured on hs_front/01: bideltoid width 0.23 S, hips 0.17 S, waist 0.14 S, head height 0.12-0.13 S. Model now: shoulders 0.24-0.26 S (arms hang slightly out), waist 0.15 S, head 0.13 S (was 0.155: head 0.072 -> 0.062).
Changes (nh_neo_hominin opt-in `human_body`, default off; Ardipithecus and Sahelanthropus export byte-identical vertex hashes):
- lofted egg-section torso: chest with a pectoral shelf (male) or breasts (female), narrow waist, buttocks, lumbar curve; trapezius slope and deltoids;
- one continuous tube per arm and leg (biceps, forearm swell, thigh, vastus medialis, kneecap, calf, Achilles), two-bone IK so knees and elbows bend forward; forearm/upper arm 0.78, shin/thigh 0.96;
- hands: palm + thenar pad + thumb + four curled, slightly splayed fingers (fingers fused separately at a finer voxel); feet: heel, arched instep, ball and five toes;
- hair: a thick cap and 17 locks round the back and sides plus a nape mass (male shoulder length, female mid-back); reads as a dark mass from above;
- loincloth: belt and front/back hide flaps (genitals smooth, covered);
- face unchanged in construction (lids raised a little: less sleepy); ears dropped under long hair (they only left a crevice that baked as a dark smudge).
Tris 24520 -> 22020 (female 22019), LOD1 7706. quality.json HomoSapiens added: skin, mapSize 1024.
Scores (male/female): proportions 2, silhouette 2, anatomy 2 (hands and feet now real), face 1 (reads human, but still crude: beady eyes, tube nose), posture 2, surface 1 (plasticine noise from the skin bake), colour 2. Left: the face needs its own round (eyes, nose wings, lips); legs still lack knee/calf definition at close range; small bake smudge on the female flap where the thigh crosses it. Unverified in-game.
