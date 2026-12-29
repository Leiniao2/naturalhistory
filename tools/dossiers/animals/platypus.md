# Ornithorhynchus anatinus — platypus

1. **Identity**: duck-billed platypus, a monotreme (egg-laying mammal) of eastern Australia and Tasmania. Its closest look-alikes are an otter or water vole with a duck's bill; the only other living monotremes are the echidnas.
2. **Age**: the living species is known from the Pleistocene; the lineage goes back to the Miocene (Obdurodon) and the Cretaceous (Steropodon). The game's firstAge Quaternary is right.
3. **Size** (Wikipedia, Australian Museum): males 45-60 cm total, females 39-55 cm; tail 10-15 cm; bill about 5-6 cm long; mass 0.7-2.4 kg. sizeCm 45 is right (an average adult).
4. **Sexes**: males are larger and have a venomous spur on each hind ankle (too small to model). The modelled form is the adult; sexes look alike at map size.
5. **Body plan** (measured on Commons side/top photos 02, 06 and refs2/06):
   - total length : body depth about 6-7 : 1; the body is wide and dorso-ventrally flattened, widest at mid-body; width : length about 0.3 without the legs.
   - bill about 12-13 % of total length, as wide as the head and widening a little to a rounded spatulate tip; it is soft, leathery, flat.
   - the head is small, flows into the shoulders with no visible neck; the eyes and ear openings sit in a groove just behind the bill, high on the side; no external ears.
   - tail about 25 % of total length, a broad flat beaver-like paddle whose root is about 60-70 % of body width.
   - legs short and sprawling (semi-sprawling, plantigrade), five toes; front feet with webbing that reaches beyond the claws, hind feet partly webbed and turned back when swimming.
6. **Surface**: dense short waterproof fur (geometry smooth; fine fur in the normal map); a smooth leathery bill and bare feet.
7. **Colour** (known): dark brown back, paler golden-brown to tan underside; grey-black bill with a paler underside; dark grey feet.
8. **Movement**: swims with alternating strokes of the front feet, steering with hind feet and tail; on land a sprawling reptile-like walk on its knuckles. mapStyle Ground fits only partly (it spends much time in water); left as is.
9. **Ecology**: carnivore on freshwater invertebrates found by electroreception; rivers, streams and lakes with burrows in the banks.
10. **References** (Wikimedia Commons, scratch refs):
    - Duck-billed_platypus_(Ornithorhynchus_anatinus)_Scottsdale_2.jpg: side/near-top swimming (best side profile).
    - …Scottsdale_4.jpg: front three-quarter, head and bill.
    - Platypus_BrokenRiver_QLD_Australia.jpg: top view, tail and feet.
    - …surfacing_Scottsdale.jpg: top view; …diving_Scottsdale.jpg: dorsal from behind.
    - No pure head-on face photo found; the front view is inferred from the three-quarter photos.
    - https://en.wikipedia.org/wiki/Platypus (sizes).
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (1,556 tris): bill about 20 % of total length (2× too long) and much wider than the head, a ball head on a waist, legs stuck out far to the side, coarse 7-sided limbs and 20×12 body. Size/proportion 1, anatomy 1, face 0, refinement 0.
- **r2** (3,192 tris): bill 0.38→0.24 long and tapered to the base; head lowered and tapered toward the bill; eyes smaller (0.022→0.014) just behind the bill; tail root broadened; legs drawn in; segment counts doubled.
- **r3** (3,720 tris): a neck bridge removes the waist between head and shoulders and the tail root overlaps the body. Passes at map and encyclopedia size; unverified in-game.

## Re-audit (2026-12-28, batch 19)
- New refs (scratch b19/refs/inat_platypus, iNaturalist research grade): top views inat_181840973, inat_141252954, inat_191891230; head side close-up inat_130991752 (eye in a pale groove right behind the shield); head-on/three-quarter inat_344145408 and inat_107731192 (held in hand); side on a rock inat_69843748; Gould plate (side on land), Platypus_skeleton_Pengo (Commons), 1799 first-description plate (side).
- r0 (3720 tris) scores: proportions 1, silhouette 0 (separate ellipsoid head/neck/body/tail with visible seams, tail a disc detached from the trunk from above), anatomy 1 (flat box feet, peg legs), face 0 (bead eyes on top of a ball head, bill a pointed oval), refinement 0.
- Rebuilt on the fused smooth-body method of obdurodon_dicksoni.py (own copy in platypus.py, no shared builder change): one fused body/head/tail (28-side rows, voxel remesh), limbs out sideways, fan webbed feet with 5 clawed digits (front web past claws, hind turned back), shield fold, bill 0.13 L with near-parallel sides (half-width 0.060 -> 0.066 at 0.45 L, rounded tip; no Obdurodon waist), lower bill and mouth line, nostrils near the tip, small eye in the groove behind the shield; body h/L 0.19 (Gould ~0.2), width 0.28 L, tail 0.30 L broad blunt paddle.
- r1: all items 2. 3720 -> 14352 tris. Unverified in-game.
