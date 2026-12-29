# Canis lupus (grey wolf), model CanisLupus

1. **Identity**: Canidae. Look-alikes: dire wolf (bigger head), coyote, dogs.
2. **Age**: ~0.8-1 Ma (Eurasia; PBDB / Tedford et al. 2009) to present. Game: Quaternary-present OK.
3. **Size**: head-body 1.0-1.6 m, tail 35-50 cm, shoulder 66-85 cm, 30-60 kg (Mech 1974). sizeCm OK.
4. **Sexes / stages**: males ~20 % heavier, same look; colour morphs (white Arctic, black) are geographic/genetic, not sexes; pups not a form. No form.
5. **Body plan** (refs/04 Loup gris (face front), refs2/01 resting front-quarter, refs/03 arctos (lying), refs/05 + refs2/02 timberwolf, refs/06 Mexican wolf running (side), refs2/03 Eurasian wolf (side)): deep narrow chest, long legs, thick neck ruff, broad skull with a distinct stop, long muzzle, pointed ears, bushy hanging tail with a dark tip.
6. **Surface**: dense double fur.
7. **Colour**: grizzled grey-tawny; darker saddle over the back; cream cheeks, lips, throat and belly; tawny legs and muzzle sides; dark line on the muzzle bridge; dark tail tip. Known.
8. **Posture/movement**: trotting pack hunter. mapHip 0.5 OK.
9. **Ecology**: pack predator of ungulates.
10. **References** (Commons): refs/04 Loup gris (face, best); refs2/01 resting (front-quarter); refs/06 running (side); refs2/03 Eurasian wolf (side); refs/07 head; refs/02 was a mismatched image (not used).
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 3 rounds: flat pale grey (coat linear 0.52) with a thin rat-like snout and a thin curled tail -> grizzled grey (coat 0.42,0.39,0.33) with a dark saddle, cream cheeks/throat, tawny muzzle and legs, dark muzzle bridge (new wolf_marks pattern in the species script); wider muzzle (snout_r 0.03/0.034 -> 0.042/0.048), domed cranium 1.3, neck ruff (mane 0.04 -> 0.07), bushy tail r 0.065 -> 0.08. 30000 -> 29998 tris. Left: legs a bit long and thin, round 2 had colour too dark (fixed). Unverified in-game.

## Rework 2026-12-28 (model-iterate)
References added: Commons "Mexican Wolf 2 yfb-edit 1" (side, trotting), "Eurasian wolf 2" (front three-quarter),
"Front view of a resting Canis lupus ssp" (face front), "Canis lupus italicus skeleton (white background)" (skeleton
side), "Desert wolf 1", "Lupo in Sassoferrato"; iNaturalist research-grade photos (head profile of a Mexican wolf,
face-on camera traps, top/oblique views). No true top view; inferred from the skeleton and oblique photos.

Old model: nh_neo_quad's generic sausage trunk, columnar legs, ball-nosed tube head with bead eyes and cone ears
(face 0). New: a canid kit in canis_lupus.py (install(P); also used by aenocyon_dirus and epicyon_haydeni):
lofted keeled trunk (withers 0.81 m, chest floor 0.41 = 0.51 of withers, waist tuck-up to 0.575, body
length : withers 1.15, was 1.5), digitigrade legs with shoulder/triceps, olecranon, carpus, pastern, four-toed paws
with claws; thigh/ham mass, gaskin, hock at 0.205 m; lofted neck with ruff; lofted superellipse skull + lower jaw
(head 0.28 m, stop at 0.45 HL, cheeks 0.60 HL wide, muzzle 0.25 HL wide), amber eyes at the stop, brow tufts,
cheek ruffs, cupped triangular ears (0.36 HL tall) with cream insides, black nose pad with nostrils, gape line;
bushy hanging tail reaching the hock with a dark tip. Face marks repainted (cream cheeks/lips/chin/throat, pale
spot over the eyes, tawny muzzle, faint bridge line). mapHip 0.50 -> 0.47. LOD0 29998 -> 11364 tris.
Left: front face a little narrow in the muzzle and flat in the forehead compared with big northern wolves.
