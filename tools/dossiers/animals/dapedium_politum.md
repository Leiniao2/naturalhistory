# Dapedium politum

1. **Identity**: Actinopterygii, Neopterygii, Dapediidae; deep-bodied, laterally compressed ganoid fish with crushing teeth. Look-alike: butterflyfish / sea bream / discus.
2. **Age**: D. politum early to late Sinemurian (~199-192 Ma, Lyme Regis, England); genus late Norian to early Aalenian (Wikipedia). Game Jurassic-Jurassic OK; description "about 195 Ma" OK.
3. **Size**: genus 8-50 cm (Wikipedia); D. politum commonly ~30-40 cm. sizeCm 35 kept (no clear single figure).
4. **Sexes**: no known dimorphism.
5. **Body plan**: deep oval body, depth ~0.65-0.8 of standard length (fossils Dapedium_3.JPG, D. pholidotum 78, Ohmden ~0.6; Dapedium_1904 restoration ~0.75; D. politum is among the deepest) - model 0.70 body depth/length incl. tail. Narrow side-to-side (width/length 0.22). Dorsal and anal fins long and low ("hem-like"), dorsal from mid-back to peduncle; short peduncle; caudal fin broad, truncate to slightly emarginate; small pectorals and pelvics; small mouth, large eye ringed by circumorbitals.
6. **Surface**: thick rhombic ganoid scales in oblique rows (normal map, "scales" detail); opercular line.
7. **Colour**: unknown; glossy dark bronze with paler belly (inferred from ganoin lustre).
8. **Posture/movement**: slow manoeuvring swimmer; mapStyle Swim, horizontal pose OK.
9. **Ecology**: durophage (shellfish, urchins).
10. **References**: Commons Dapedium_1904.png (restoration, side - best), Dapedium_3.JPG, Dapedium_pholidotum_78.jpg, Dapedium_sp_ohmden.jpg, Knochenfisch_Dapedium_punctatum.jpg (fossils, side), Dapedium_pholidotum.png (diagram). https://en.wikipedia.org/wiki/Dapedium. No front or top view found: inferred from the compressed cross-section of fossils and living deep-bodied fishes.
11. **Data problems**: none clear.

## Model log
- r0: faceted polygonal outline (linear outline interpolation), triangle slab fins (dorsal, anal, tail, paired).
- r1: Catmull-Rom smoothed outline; long low median fins (fish.fin, thick base thin edge) and nh_foil aerofoil tail and paired fins.
- r2: median fins evened to long, low hems; tail filled (shallow fork).
- r3: depth reduced 14% (disc -> deep oval, ratio 0.84 -> 0.70). Verdict good. tris 11164 -> 14368.
