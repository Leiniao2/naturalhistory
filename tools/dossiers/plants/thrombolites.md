# Thrombolites, plant id `thrombolites`

Game data: group Microbialite, Cambrian-present, layer under, form Thrombolite, size 1.2, tint #8A7A60. Terrains Seabed.
Builder: UWThrombolites (PlantShapesUnder.cs), replacing the shared AddThrombolites (UnderFloraForms.cs) for this id.

## 1 Identity
- Thrombolites: microbialites with a clotted (thrombolitic, mesoclot) internal fabric instead of fine laminae; built by cyanobacteria-dominated communities that trap sediment and precipitate carbonate (Aitken 1967; https://en.wikipedia.org/wiki/Thrombolite).
- Living look-alike: Lake Clifton (Yalgorup NP, Western Australia), Lake Thetis, Highborne Cay (Bahamas), Pavilion Lake (BC).

## 2 Age
- Mostly Cambrian onward, abundant from the early Cambrian (with archaeocyath reefs) and Early Ordovician; rare Proterozoic examples exist (Wikipedia; Kennard & James 1986 Palaios). Game Cambrian-present: OK.

## 3 Size
- Lake Clifton heads: up to ~0.5-1 m high and ~0.3-1.5 m across, coalescing into platforms (Moore 1987; DBCA Yalgorup page). Game size 1.2 (relative): OK.

## 5 Body plan and proportions
- Crowded rounded heads, height:width ~0.5-1; many are mushroom-shaped with a narrower neck below a bulging cap (eroded/undercut at the waterline); crowns rounded (photo throm4/02).
- Surface clotted: cm-scale lumps and pits, no layering.

## 7 Colour
- Exposed crowns cream-white to pale grey (02); submerged sides and the living mat olive-green to yellow-brown (01, 04). Known (photos).

## 10 References
- refs/throm4/02 (Commons "Thrombolites of Lake Clifton", oblique, exposed heads); 01 (Lake Clifton, low oblique submerged field); 04, 05 (OIC 2021, submerged, oblique/top-ish); 03 (boardwalk view). No true side view of one head; 02 shows profiles at the foreground.

## 11 Data problems
- None (group set by coordinator to Microbialite).

## Model log
- Before: 2-3 domes made of 9-14 separate angular blobs each - read as a pile of pebbles; tile 38000 tris.
- After (r11): 1-3 lathe-built heads per clump: pinched neck under a swollen rounded cap, clotted lumps and darker pits from 3D noise, olive mat low down, pale cream crowns; small heads at lower resolution. Specimen 3874 -> 3074 tris, tile 38000 -> 28496.
