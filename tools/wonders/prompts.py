"""
Paintings for the biological wonders (Assets/Resources/Data/wonders.json), shown full screen when
the player brings one about (Assets/Scripts/UI/WonderPanel.cs). Made in Google Flow (Nano Banana)
in the portraits' style (tools/portraits/make_prompts.py), but as wide 16:9 scenes.

python3 tools/wonders/prompts.py missing      -> wonders without a painting (or a scene below)
python3 tools/wonders/prompts.py next [n]     -> the Flow message for the next n (default 4)
python3 tools/wonders/prompts.py ids [n]      -> JSON [[id, prompt prefix]] for tools/portraits/fetch.js
                                                  (download names: nhw_<id>, see collect.sh)
python3 tools/wonders/prompts.py import       -> raw/<id>.* -> Assets/Resources/UI/Wonders/<id>.jpg (1920x1080)
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")
OUT = os.path.join(ROOT, "Assets", "Resources", "UI", "Wonders")
WONDERS = os.path.join(ROOT, "Assets", "Resources", "Data", "wonders.json")

STYLE = (
    "Epic heroic painterly concept-art landscape in the style of the wonder and culture illustrations of "
    "the strategy game Humankind; visible confident brush strokes, semi-realistic stylised forms, saturated "
    "and vibrant colours, grand sense of scale, deep atmospheric perspective. Clean natural light with a "
    "cool/warm balance and rim light (night scenes: deep blue moonlight). NO sepia, NO golden-brown tint, NO "
    "yellow haze. Animals anatomically and scientifically accurate, natural realistic colouring, many of them "
    "to show the multitude. Wide cinematic 16:9 landscape image, the lower quarter calmer and darker for "
    "caption text. No humans, no buildings, no text, no UI, no frame, no logo."
)

# The scene for each wonder: starts with its name, so the download script can match it
SCENES = {
    "great_barrier_reef": "The Great Barrier Reef: an endless sunlit coral reef seen just under the turquoise surface, table, staghorn and brain corals in every colour stretching to the horizon, shoals of reef fish, light rays through clear water, the reef edge dropping into deep blue",
    "sponge_reef_belt": "The Jurassic sponge reef belt: a vast underwater ridge of pale glass and siliceous sponges, vase- and chimney-shaped, lining a continental margin in dim blue-green light, ammonites and belemnites drifting past",
    "tube_reef_field": "The first reefs: a shallow Ediacaran seabed covered in dense thickets of tiny calcified tubes of Cloudina, forming low mounds across a quiet sunlit sea floor with microbial mats and fronds of Charnia",
    "sea_lily_meadows": "Sea-lily meadows: a Carboniferous seabed forested with thousands of tall crinoids on long stalks, their feathery arms open to the current like a field of underwater flowers, brachiopods and corals at their feet, sunlight from above",
    "nummulite_limestone": "Nummulite banks: a warm Eocene tropical sea floor carpeted with countless coin-shaped nummulite forams, banks of pale discs glinting in the shallows, the Tethys Sea in clear turquoise light, small fish above",
    "shell_beds": "Shell beds: a vast shallow sea floor paved for kilometres with brachiopods and bivalves, clustered shells open to filter the water, rippled sand, a Devonian sea in bright clear light",
    "burrow_town": "Burrow town: a prairie dog town stretching beyond the horizon on the short-grass prairie, hundreds of mounds and burrow entrances, prairie dogs standing sentry on every mound, big sky",
    "great_bat_cave": "The great bat cave: millions of bats streaming out of a huge cave mouth at dusk in a twisting river of wings across a violet and orange sky over dry hills",
    "beaver_wetland": "Beaver wetland: a chain of beaver dams and lodges turning a whole forested valley into a mosaic of ponds and meadows, a beaver swimming with a branch, mountains behind, morning light",
    "termite_cathedrals": "Termite cathedrals: a northern Australian savanna studded with hundreds of tall red earth termite mounds, some taller than trees, spires and buttresses casting long shadows at sunrise",
    "ant_supercolony": "Ant supercolony: a sweeping close view of a landscape crossed by endless trails of ants between countless nests, columns of ants flowing over leaves, stones and roots like rivers, warm Mediterranean hillside",
    "glowworm_caves": "Glowworm caves: a vast cave ceiling over a still underground river lit by thousands of blue-green glowworm lights and hanging silk threads, like a starry night sky reflected in the black water",
    "silk_shroud": "Silk shroud: trees and fields wrapped in shining sheets of spider silk after a flood, every branch veiled in glistening white webs catching the morning light",
    "great_nesting_grounds": "Great nesting grounds: a colony of Maiasaura nests stretching across an upland plain, mound nests full of eggs and hatchlings, adults tending them, conifers and a far mountain range, Late Cretaceous",
    "smoky_mountain_fireflies": "The Great Smoky Mountains fireflies: a forested mountain valley at night in early summer, thousands of fireflies flashing in perfect unison, waves of golden-green light rolling through the trees under blue moonlight, misty ridges behind",
    "monarch_overwintering": "The monarch overwintering forest: fir trees in the mountains of central Mexico so densely covered with millions of monarch butterflies that the branches sag and glow orange, clouds of butterflies in a beam of sunlight",
    "penguin_colony": "The penguin empire: an emperor penguin colony of tens of thousands huddled on the Antarctic sea ice, chicks among the adults, ice cliffs and a pale blue sky, sun low on the horizon",
    "krill_superswarm": "The krill superswarm: a vast red cloud of Antarctic krill under the Southern Ocean surface, so dense it turns the sea crimson, a blue whale lunging through it, icebergs above",
    "mass_spawning": "Mass spawning: a coral reef at night releasing billions of pink egg bundles at once, a snowstorm of life rising toward a full moon shining through the surface",
    "sauropod_land": "The land of giants: herds of long-necked sauropods such as Diplodocus and Brachiosaurus browsing across a Late Jurassic floodplain, a river, araucaria and fern forests, dwarfed smaller dinosaurs, towering clouds",
    "pterosaur_colony": "Pterosaur city: a nesting colony of thousands of Hamipterus pterosaurs on the shore of an Early Cretaceous lake, eggs in the sand, crested adults on the ground and wheeling in the sky",
    "sea_scorpion_lagoon": "Sea scorpion lagoon: a shallow Silurian lagoon crowded with thousands of eurypterids gathering to moult and mate, shed skins on the sandy bottom, Eurypterus and giant Pterygotus, light through clear water",
    "everglades": "The Everglades: an endless river of sawgrass under a huge sky, cypress domes and an alligator in a clear gator hole full of fish and wading birds, egrets and spoonbills, summer clouds",
    "great_migration": "River of hooves: a vast migration of zebras, wild horses and wild cattle crossing an endless grassland, dust rising, a river crossing in the foreground, storm light over the plains",
    "trilobite_processions": "Pilgrims of the Ordovician Sea: long single-file processions of trilobites marching head to tail across an Ordovician sea floor, lines of hundreds vanishing into the blue distance, orthocone nautiloids above",
    "cicada_emergence": "Seventeen summers: millions of periodical cicadas emerging at dusk in an eastern American forest, red-eyed adults on every trunk and leaf, empty shells on the bark, a warm green evening",
    "tisza_blooming": "When the river blooms: the Tisza river at sunset carpeted with clouds of giant long-tailed mayflies dancing just above the water, a golden haze of wings over the willows",
    "salmon_run": "Rivers of return: a wild northern river packed with red sockeye and Atlantic salmon leaping up a waterfall, the riverbed crimson with fish, conifer forest and mountains, clear morning light",
    "arribada": "Night of arrivals: an arribada of thousands of olive ridley sea turtles coming ashore together on a tropical beach under the moonlight, the sand covered in nesting turtles, surf behind",
    "army_ant_raid": "The living tide: a swarm raid of army ants sweeping across a tropical rainforest floor in a fan-shaped tide of millions, insects fleeing before it, antbirds following, shafts of light through the canopy",
    "egg_mountain": "Hill of good mothers: a hillside colony of Maiasaura nests on a Cretaceous upland, mothers bringing plants to hatchlings in mound nests, herds grazing beyond, a misty mountain range",
    "ichthyosaur_gathering": "Bay of leviathans: dozens of giant Shonisaurus ichthyosaurs gathering in a warm Triassic bay, sleek bodies gliding through blue water in shafts of light, a shoal of fish parting around them",
    "horseshoe_crab_spawning": "Moon-tide spawning: thousands of horseshoe crabs crowding a moonlit beach at high tide to spawn, their domed shells glinting in the surf under a full moon, shorebirds waiting at the edge",
}


def wonders():
    return [w["id"] for w in json.load(open(WONDERS, encoding="utf-8"))["wonders"]]


def have():
    return {f.rsplit(".", 1)[0] for f in os.listdir(RAW)} if os.path.isdir(RAW) else set()


def todo():
    got = have()
    return [i for i in wonders() if i in SCENES and i not in got]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "missing"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if cmd == "missing":
        no_scene = [i for i in wonders() if i not in SCENES]
        print(len(todo()), "without a painting:", " ".join(todo()))
        if no_scene: print("no scene written yet:", " ".join(no_scene))
    elif cmd == "next":
        batch = todo()[:n]
        lines = [f"Generate exactly {len(batch)} separate wide 16:9 landscape images, one per numbered subject "
                 "below, one image each, no variations, and do not ask for confirmation. For each image the prompt "
                 "is the subject text exactly as written (start the prompt with it verbatim) followed by this "
                 "shared style text: " + STYLE]
        lines += [f"{k}) {SCENES[i]}" for k, i in enumerate(batch, 1)]
        print("\n".join(lines))
    elif cmd == "ids":
        print(json.dumps([[i, SCENES[i].split(":")[0]] for i in todo()[:n]]))
    elif cmd == "import":
        from PIL import Image
        os.makedirs(OUT, exist_ok=True)
        for f in sorted(os.listdir(RAW)):
            i = f.rsplit(".", 1)[0]
            im = Image.open(os.path.join(RAW, f)).convert("RGB")
            w, h = im.size  # crop to 16:9 from the middle, then 1920x1080
            if w / h > 16 / 9: nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else: nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            im.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, i + ".jpg"), quality=88)
            print(i)


if __name__ == "__main__":
    main()
