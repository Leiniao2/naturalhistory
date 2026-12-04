# Realm emblems (Google Flow prompts)

Output: one square PNG per realm, saved as `Assets/Resources/Emblems/<id>.png` (1024×1024).
Flow can't make transparent backgrounds, so every emblem is drawn on plain white and the white
is keyed out afterwards.

## Shared style (prepended to every prompt)

> Minimal geometric emblem for a strategy game faction: a flat circle badge with a thick outer
> ring in {primary}; inside, only two or three basic geometric shapes (circles, half circles,
> triangles, rectangles, straight or simply curved lines) standing for geography. Solid flat
> {primary}, {secondary} and off-white, no gradients, no texture, no outlines inside the shapes, no
> fine detail. No animals, no plants, no fossils, no people, no text. Centered. Plain pure white
> background, no shadow.

Earlier rounds with animal and fossil pictures were too busy; keep every motif to shapes a child
could draw with a ruler and compass.

## Realms

| id | primary | secondary | motif (geography as shapes) |
|---|---|---|---|
| palearctic | #6A5ACD | #F2E6C9 | one long flat horizontal bar across the whole circle (the endless steppe) with a large half circle rising above it |
| nearctic | #2F6DB5 | #E8D44D | a flat-topped trapezoid made of three horizontal stripes (a mesa) with a small four-pointed star above |
| oriental | #E08A1E | #1F6E43 | one tall triangle with a smaller triangle beside it (the Himalaya), three short horizontal wavy lines below |
| afrotropic | #C8502A | #F1C232 | a large circle sun sitting on a horizontal line, the line split by a deep V notch (the rift valley) |
| neotropic | #2EA34A | #F2D43D | a single thick S-shaped band crossing the circle (the great river) |
| australasia | #B3261E | #F4E3B5 | a low wide rounded rectangle (the red centre) under four small dots in a cross pattern |
| oceanian | #14A3A3 | #FFFFFF | a ring (the atoll) with a small triangle in its middle |
| antarctic | #DCE6EF | #2C4A6B | a flat white rectangle filling the bottom half (the ice sheet) under two thin concentric arcs |
| laurentia | #8E3B46 | #E9C46A | three nested squares turned 45 degrees (the old craton), a straight horizontal line through the middle |
| baltica | #1D3557 | #A8DADC | a rounded drop shape above three straight horizontal lines (a shallow sea) |
| avalonia | #6E2C8A | #F4A261 | a thin crescent sliver drifting between two parallel lines (a small drifting continent) |
| siberia | #5C6B73 | #E63946 | three rectangular steps rising from left to right (the basalt traps) with one red line along them |
| cathaysia | #A4161A | #FFD23F | three tall round-topped pillars of different heights standing on a horizontal line (karst towers) |
| gondwana | #5B7F1E | #3E2723 | a circle cut into four slightly separated quarter pieces (a continent breaking apart) |
| euramerica | #264653 | #E76F51 | the lower half a red half circle (the red sandstone land) meeting a flat blue band above it (the sea) |
| pangaea | #8D6E63 | #FFB74D | one thick C shape (the single supercontinent) curled around a solid dot |
| laurasia | #3A5A40 | #DAD7CD | three tall narrow triangles side by side on a horizontal line (the northern forests) |
| tethys | #0077B6 | #90E0EF | a wide wedge, a sideways triangle opening to the right, between two horizontal bars (the warm seaway) |
| panthalassa | #14213D | #FCA311 | a solid dark circle (the world ocean) ringed by eight small orange dots (the ring of fire) |
| zealandia | #1B1B1B | #B8C4C2 | a small triangle peak just above three horizontal lines (a continent mostly under the sea) |
| iapetus | #1F4E5F | #F2CC8F | two half circles facing each other across a vertical wavy line (two continents and the ocean between) |
| rheic | #3D2C8D | #F9C74F | two triangles pointing at each other, almost touching across a thin vertical band (an ocean closing) |
| paleotethys | #7B2D26 | #9AD1D4 | an arc of five small circles (an island arc) over two horizontal lines |
| uralocean | #4A4E69 | #C9ADA7 | one vertical zigzag line splitting the circle into two halves (the Ural ridge where the ocean closed) |
| paratethys | #386641 | #BC4749 | an oval (the inland sea) inside a ring of small triangles (the mountains around it) |

The last five are the planned ancient-ocean realms (not in factions.json yet). Their colours are
first proposals.
