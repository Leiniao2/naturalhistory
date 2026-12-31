using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using UnityEngine;

namespace NaturalHistory.World
{
    // The camp on a habitat center (a player's home hex): a few of the period's plants (sparser than
    // on other tiles, so they don't hide the animals), and the camp its builders made (HabitatCamp):
    // a low fence of stones and sticks round the edge, and in the middle what their kind lives on
    // and lays: a nest of twigs for a bird, a mound of eggs for a dinosaur, spawn for fish and frogs.
    // It takes the place of the tile's own plant props (HexGrid.SetGrove).
    //
    //   - Land: the tile's ground plants (PlantPlanner) over the whole hex and again, closer packed,
    //     round the middle, under the period's trees (the tile's forest type, any tree if none grows
    //     here) with a tall copse in the middle. Before land plants: microbial mats and stromatolites
    //     (Ediacaran, Cambrian), then mosses and the first small plants (Ordovician, Silurian).
    //   - Sea: nothing on the surface (as on any sea tile); in the under view a thick bed of the
    //     tile's water plants and algae, on the early seabed over a field of mats and stromatolites.
    //
    // Under the cell, so it follows the east–west wrap and goes away when the map regenerates.
    // Rebuilt when the map shows another period (the coast may move too); the surface and under
    // parts are shown with the layer on view.
    public class HabitatGrove : MonoBehaviour
    {
        private HexCell cell;
        private SpeciesDefinition builder; // the animal that made the camp (null: a plain ring of stones)
        private HexGrid grid;
        private GameObject surface, under;
        private readonly List<Mesh> meshes = new();
        private static Material material, swayMaterial, decalMaterial;
        // The grove each cell shows: a center's marker may be rebuilt before the old one is gone
        // (Destroy waits for the end of the frame), and the old one mustn't bring the tile's plants back
        private static readonly Dictionary<HexCell, HabitatGrove> current = new();

        // parent: the center's marker on the cell (PlayerMarker), so the grove goes with it
        public static HabitatGrove Create(HexCell cell, Transform parent, SpeciesDefinition builder = null)
        {
            var go = new GameObject("Grove");
            go.transform.SetParent(parent, false);
            var grove = go.AddComponent<HabitatGrove>();
            grove.cell = cell;
            grove.builder = builder;
            grove.grid = HexGrid.Instance;
            if (grove.grid != null) grove.grid.TerrainChanged += grove.Build;
            UnderView.Changed += grove.ShowLayer;
            grove.Build();
            return grove;
        }

        private void OnDestroy()
        {
            if (grid != null) grid.TerrainChanged -= Build;
            UnderView.Changed -= ShowLayer;
            if (cell != null && current.TryGetValue(cell, out var g) && g == this)
            {
                current.Remove(cell);
                if (grid != null) grid.SetGrove(cell, false, false); // the tile's own plants come back
            }
            Clear();
        }

        private void Clear()
        {
            if (surface != null) Destroy(surface);
            if (under != null) Destroy(under);
            surface = under = null;
            foreach (var m in meshes) if (m != null) Destroy(m);
            meshes.Clear();
            foreach (var m in decalMats) if (m != null) Destroy(m);
            decalMats.Clear();
        }

        private Mesh Track(Mesh mesh)
        {
            if (mesh == null) return null;
            mesh.hideFlags = HideFlags.DontSave;
            meshes.Add(mesh);
            return mesh;
        }

        private void Build()
        {
            if (this == null) return;
            Clear();
            if (grid == null || cell == null || cell.Terrain == null) return;
            if (material == null) material = Resources.Load<Material>("Materials/MapFeatures");
            if (material == null) return;

            var age = grid.DisplayedAge;
            var (q, r) = cell.Coordinates.ToOffsetCoordinates();
            var rng = new System.Random(grid.WorldSeed ^ (q * 7919 + r * 104729) ^ ((int)age * 31));
            var plants = new PlantPlanner(age, grid.WorldSeed, grid.CellSize, grid.WrapWidth, Track);
            bool sea = cell.IsWater;

            surface = Layer("Surface", cell.SurfaceHeight);
            if (!sea) BuildLand(surface.transform, rng, plants, age);
            if (sea)
            {
                under = Layer("Under", grid.UnderSurface(cell));
                BuildBed(under.transform, rng, plants, age);
            }
            AddDecal((sea ? under : surface).transform, age, sea);
            Part((sea ? under : surface).transform, Track(MapFeatureMeshes.CreateCamp(new System.Random(rng.Next()), grid.CellSize, CampStyleOf(builder, sea), CampFoodOf(builder, sea, age), !sea && age >= GeologicalAge.Devonian, sea)), 0f, Vector3.one, null);
            if (sea) foreach (var rend in under.GetComponentsInChildren<MeshRenderer>()) grid.FitPropsToSeabed(cell, rend);
            current[cell] = this;
            grid.SetGrove(cell, !sea, sea); // (a sea or lake keeps its surface props)
            ShowLayer();
        }

        // The ground under the camp, painted: its kind follows the period and the place (DecalFor), tinted
        // to the tile's own ground. Textures are Resources/Camps/Decals/<key>.png (tools/camps); without
        // one there is no patch.
        private void AddDecal(Transform at, GeologicalAge age, bool sea)
        {
            if (decalMaterial == null) decalMaterial = Resources.Load<Material>("Materials/CampDecal");
            if (decalMaterial == null) return;
            string key = DecalFor(cell, age, sea);
            var tex = Resources.Load<Texture2D>("Camps/Decals/" + key);
            if (tex == null) return;
            var mat = new Material(decalMaterial) { hideFlags = HideFlags.DontSave };
            mat.SetTexture("_BaseMap", tex);
            var ground = cell.BlendTint;
            mat.SetColor("_Tint", Color.Lerp(Color.white, new Color(ground.r, ground.g, ground.b, 1f) * 1.15f, sea ? 0.15f : 0.35f));
            var mesh = Track(MapFeatureMeshes.CreateDecal(grid.CellSize * 0.4f));
            var go = new GameObject("Decal");
            go.transform.SetParent(at, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            decalMats.Add(mat);
        }
        private readonly List<Material> decalMats = new();

        // What the ground of a camp is, from the period and the place: the sea floor by its kind and
        // age (microbial mats before the Ordovician end, rubble in a reef's reach); on land the tile's
        // terrain (its ground cover of the period: bare rock, mats, moss, ferns, then grass) and what
        // grows on it (a forest floor is leaf litter, a coal swamp mud, a desert sand...)
        public static string DecalFor(HexCell cell, GeologicalAge age, bool sea)
        {
            if (sea)
            {
                if (cell.Under is UnderKind.Rock or UnderKind.Cave) return "rock";
                if (cell.Under == UnderKind.DeepSeabed) return "seamud";
                if (age <= GeologicalAge.Cambrian) return "seamat";
                if (cell.BiomeFeature == TerrainFeature.Reef) return "rubble";
                return cell.Terrain.kind == TerrainKind.FreshWater ? "seamud" : "seasand";
            }
            bool forest = cell.BiomeFeature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;
            return cell.Terrain.kind switch
            {
                TerrainKind.Barren       => "rock",
                TerrainKind.MicrobialMat => "mat",
                TerrainKind.Mossland     => "moss",
                TerrainKind.FernPrairie  => forest ? "litter" : "fern",
                TerrainKind.CoalSwamp    => "mud",
                TerrainKind.Wetland      => "mud",
                TerrainKind.Desert       => "sand",
                TerrainKind.IceSheet     => "snow",
                TerrainKind.Tundra       => forest ? "litter" : "moss",
                TerrainKind.Hill or TerrainKind.Mountain => forest ? "litter" : "gravel",
                TerrainKind.Savanna or TerrainKind.Steppe => "dryearth",
                TerrainKind.Rainforest   => "litter",
                _ => forest ? "litter" : age >= GeologicalAge.Paleogene ? "grass" : age >= GeologicalAge.Carboniferous ? "fern" : "moss",
            };
        }

        private GameObject Layer(string name, float height)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.transform.localPosition = Vector3.up * height;
            return go;
        }

        // Land: carpet, inner carpet, the hex's trees and a tall copse in the middle. Every layer
        // after the first is turned 30°, so the hex-shaped meshes don't line up into rows.
        private void BuildLand(Transform at, System.Random rng, PlantPlanner plants, GeologicalAge age)
        {
            float size = grid.CellSize;
            var (main, second) = plants.Choose(cell, null);
            var (tree, tree2) = plants.Choose(cell, ForestType()); // none before the first trees (Devonian)
            float Turn() => 60f * rng.Next(6);

            if (main != null)
            {
                Part(at, plants.Ground(rng, main, second, cell.Terrain.kind, sparse: true), Turn(), Vector3.one);
            }
            else // nothing of the period grows on this ground: the lushest cover it had
            {
                var kind = LushGround(age);
                Part(at, Track(MapFeatureMeshes.CreateEraDetail(rng, size, kind, age)), Turn(), Vector3.one);
            }
            if (tree == null) return;
            Part(at, plants.Stand(rng, tree, tree2, main), Turn(), Vector3.one);
        }

        // The forest a tree of the tile would form: its climate's forest, else jungle in the wet
        // tropics and swamps, broadleaf elsewhere (PlantPlanner falls back to any tree)
        private string ForestType() => cell.BiomeFeature switch
        {
            TerrainFeature.ConiferForest => "Conifer",
            TerrainFeature.Jungle        => "Jungle",
            _ => cell.Terrain.kind is TerrainKind.Rainforest or TerrainKind.CoalSwamp ? "Jungle" : "Broadleaf",
        };

        private static TerrainKind LushGround(GeologicalAge age) => age switch
        {
            <= GeologicalAge.Cambrian   => TerrainKind.MicrobialMat,
            <= GeologicalAge.Devonian   => TerrainKind.Mossland,
            <= GeologicalAge.Cretaceous => TerrainKind.FernPrairie,
            _                           => TerrainKind.Plain,
        };

        // Under the sea: the tile's water plants nearly twice as thick (and again round the middle),
        // mats and stromatolites while they ruled the sea floor. (No reef: its coloured coral heads
        // read as blotches among the plants; reefs are what players build, Bioworks.)
        private const float BedDensity = 0.9f;

        private void BuildBed(Transform at, System.Random rng, PlantPlanner plants, GeologicalAge age)
        {
            var own = cell.UnderPlants;
            var (main, second) = own.Count > 0 ? (own[0], own.Count > 1 ? own[1] : null) : plants.ChooseUnder(cell);
            // a crust of microbes (stromatolites, thrombolites, mats) reads as a heap of bare rock,
            // not a grove: the nearest algae and fronds make the bed instead
            if (Crust(main))
            {
                var growth = NearbyGrowth();
                if (growth.Count > 0) (main, second) = (growth[0], growth.Count > 1 ? growth[1] : null);
            }
            if (swayMaterial == null)
            {
                swayMaterial = new Material(material) { name = "GroveSway", hideFlags = HideFlags.DontSave };
                swayMaterial.SetVector("_Sway", new Vector4(0.18f, 0.25f * grid.CellSize, 0.9f, 2.5f * grid.CellSize)); // as HexGrid's seabed plants
            }
            bool bed = cell.Under is UnderKind.Seabed or UnderKind.Lakebed;
            var mat = bed ? swayMaterial : material;
            Part(at, plants.Under(rng, cell.Under, main, second, BedDensity), 60f * rng.Next(6), Vector3.one, mat);
            if (age <= GeologicalAge.Cambrian)
                Part(at, Track(MapFeatureMeshes.CreateEraDetail(rng, grid.CellSize, TerrainKind.MicrobialMat, age)), 60f * rng.Next(6), Vector3.one);
            foreach (var rend in at.GetComponentsInChildren<MeshRenderer>()) grid.FitPropsToSeabed(cell, rend); // follow the floor's slope
        }

        // The camp's kind from its builder (its group and descent): birds make nests by kind, dinosaurs
        // mounds of eggs, crocodiles heaps of leaves, turtles pits in the sand, mammals lairs, beds or
        // burrows (apes and people a hearth), spiders webs, amphibians spawn pools, fish gravel pits,
        // octopuses dens of stones and the rest of the sea beds of shells; no builder, a scrape of pebbles
        private static readonly string[] Raptors = { "Eagle", "Falcon", "Owl", "Sea eagle", "Secretarybird", "Old World vulture", "New World vulture", "Teratorn", "Pelagornithid" };
        private static readonly string[] GroundBirds = { "Ostrich", "Emu", "Rhea", "Cassowary", "Kiwi", "Moa", "Elephant bird", "Dromornithid", "Tinamou", "Lithornithid",
            "Gamebird", "Shorebird", "Seabird", "Penguin", "Auk", "Rail", "Terror bird", "Gastornithid", "Seriema", "Waterfowl", "Flamingo", "Pelican", "Shoebill" };
        private static readonly string[] BurrowBirds = { "Kingfisher", "Bee-eater", "Roller", "Trogon", "Toucan", "Swift" };
        private static readonly string[] Apes = { "Hominin", "Great ape", "Primate" };
        private static readonly string[] Burrowers = { "Rodent", "Lagomorph", "Aardvark", "Armadillo", "Pangolin", "Golden mole", "Tenrec", "Gymnure", "Monotreme", "Elephant shrew", "Anteater", "Mustelid" };
        private static readonly string[] Dens = { "Bear", "Canid", "Big cat", "Hyena", "Early cat", "Sabre-toothed cat", "Bear dog", "Nimravid", "Hyaenodont", "Oxyaenid", "Miacid", "Mesonychid", "Percrocutid", "Pinniped", "Sparassodont" };
        private static readonly string[] Turtles = { "Tortoise", "Sea turtle", "Side-necked turtle", "Pig-nosed turtle", "Stem turtle" };
        private static readonly string[] Crocs = { "Crocodilian", "Crocodyliform", "Thalattosuchian", "Early crocodylomorph", "Phytosaur", "Choristodere" };

        private static CampStyle CampStyleOf(SpeciesDefinition def, bool sea)
        {
            if (def == null) return sea ? CampStyle.ShellBed : CampStyle.Pebbles;
            string g = def.group ?? "";
            var line = Taxonomy.LineageOf(def);
            bool Has(params string[] k) => k.Any(line.Contains);
            if (Raptors.Contains(g)) return CampStyle.Platform;
            if (BurrowBirds.Contains(g)) return CampStyle.Burrow;
            if (GroundBirds.Contains(g)) return CampStyle.Scrape;
            if (Has("Aves") || g.Contains("bird") || g == "Songbird" || g == "Parrot" || g == "Pigeon" || g == "Hummingbird" || g == "Hoatzin") return CampStyle.Bowl;
            if (Turtles.Contains(g) || Has("Testudines")) return CampStyle.Pit;
            if (Crocs.Contains(g)) return CampStyle.Heap;
            if (Has("Cephalopoda") || g.ToLower().Contains("cephalopod") || g is "Octopus" or "Squid" or "Cuttlefish" or "Vampyropod" or "Belemnite" or "Ammonoid") return CampStyle.Octopus;
            if (g.Contains("spider") || g.Contains("Spider")) return CampStyle.Web;
            if (Has("Dinosauria", "Pterosauria", "Archosauria") || g.Contains("dinosaur") || g == "Pterosaur") return CampStyle.Mound;
            if (Has("Lepidosauria", "Sauropsida") || g is "Lizard" or "Squamate" or "Early reptile") return CampStyle.Scrape;
            if (Has("Lissamphibia") || g.Contains("frog") || g.Contains("toad") || g is "Salamander" or "Temnospondyl" or "Early tetrapod" or "Lepospondyl") return CampStyle.Spawn;
            if (Has("Actinopterygii", "Chondrichthyes", "Sarcopterygii", "Vertebrata") && !Has("Tetrapoda")) return CampStyle.Redd;
            if (Has("Hexapoda") || g is "Ant" or "Termite" or "Bee" or "Social wasp") return CampStyle.Burrow;
            if (Apes.Contains(g)) return CampStyle.Hearth;
            if (Burrowers.Contains(g)) return CampStyle.Burrow;
            if (Has("Mammalia", "Synapsida"))
                return Dens.Contains(g) || def.diet == "Carnivore" ? CampStyle.Den : CampStyle.Bed;
            if (sea || Has("Mollusca", "Echinodermata", "Pancrustacea", "Brachiopoda", "Cnidaria", "Porifera")) return CampStyle.ShellBed;
            return CampStyle.Pebbles;
        }

        // What they eat, piled up in the middle: from the diet (omnivores by what they mostly eat);
        // algae where no plants grow on land yet and for the sea
        private static CampFood CampFoodOf(SpeciesDefinition def, bool sea, GeologicalAge age)
        {
            if (def == null) return sea || age < GeologicalAge.Silurian ? CampFood.Algae : CampFood.Plants;
            CampFood plants = sea || age < GeologicalAge.Silurian ? CampFood.Algae : CampFood.Plants;
            return def.diet switch
            {
                "Herbivore"                  => plants,
                "Carnivore" or "Scavenger" or "Parasite" => CampFood.Meat,
                "Omnivore"                   => def.mainDiet switch { "Herbivore" => plants, "Carnivore" or "Scavenger" => CampFood.Meat, _ => CampFood.Both },
                _                            => plants, // filter feeders and detritivores: what drifts and rots
            };
        }

        private static bool Crust(PlantDefinition p) => p != null && p.form is "Stromatolite" or "Thrombolite" or "Mat";

        // The first two plants other than crusts growing on the same kind of floor within three
        // hexes, nearest first
        private List<PlantDefinition> NearbyGrowth()
        {
            var found = new List<PlantDefinition>();
            var seen = new HashSet<HexCell> { cell };
            var ring = new List<HexCell> { cell };
            for (int d = 0; d < 3; d++)
            {
                var next = new List<HexCell>();
                foreach (var c in ring)
                    foreach (var n in grid.GetNeighbors(c))
                        if (n != null && seen.Add(n)) next.Add(n);
                foreach (var n in next)
                    if (n.Under == cell.Under)
                        foreach (var p in n.UnderPlants)
                            if (!Crust(p) && !found.Contains(p) && found.Count < 2) found.Add(p);
                if (found.Count == 2) break;
                ring = next;
            }
            return found;
        }

        // One prop of the grove (no collider: clicks pass through to the hex)
        private void Part(Transform parent, Mesh mesh, float yaw, Vector3 scale, Material mat = null)
        {
            if (mesh == null) return;
            var go = new GameObject(mesh.name);
            go.transform.SetParent(parent, false);
            go.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
            go.transform.localScale = scale;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = mat != null ? mat : material;
        }

        // Like the tile's props: the surface part in the surface and sky views, the under part below
        private void ShowLayer()
        {
            if (surface != null) surface.SetActive(!UnderView.On);
            if (under != null) under.SetActive(UnderView.On);
        }
    }
}
