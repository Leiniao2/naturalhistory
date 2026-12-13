using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // The lush grove on a habitat center (a player's home hex): the plants of the period the map
    // shows, packed far denser than on any other tile, so the hex reads as home. It takes the place
    // of the tile's own plant props (HexGrid.SetGrove).
    //
    //   - Land: the tile's ground plants (PlantPlanner) over the whole hex and again, closer packed,
    //     round the middle, under the period's trees (the tile's forest type, any tree if none grows
    //     here) with a tall copse in the middle. Before land plants: microbial mats and stromatolites
    //     (Ediacaran, Cambrian), then mosses and the first small plants (Ordovician, Silurian).
    //   - Sea: a reef of the period on the surface (stromatolites and Cloudina, archaeocyathid
    //     sponges, Paleozoic corals, modern corals); in the under view a thick bed of the tile's water
    //     plants and algae round a reef, on the early seabed over a field of mats and stromatolites.
    //
    // Under the cell, so it follows the east–west wrap and goes away when the map regenerates.
    // Rebuilt when the map shows another period (the coast may move too); the surface and under
    // parts are shown with the layer on view.
    public class HabitatGrove : MonoBehaviour
    {
        private HexCell cell;
        private HexGrid grid;
        private GameObject surface, under;
        private readonly List<Mesh> meshes = new();
        private static Material material, swayMaterial;
        // The grove each cell shows: a center's marker may be rebuilt before the old one is gone
        // (Destroy waits for the end of the frame), and the old one mustn't bring the tile's plants back
        private static readonly Dictionary<HexCell, HabitatGrove> current = new();

        // parent: the center's marker on the cell (PlayerMarker), so the grove goes with it
        public static HabitatGrove Create(HexCell cell, Transform parent)
        {
            var go = new GameObject("Grove");
            go.transform.SetParent(parent, false);
            var grove = go.AddComponent<HabitatGrove>();
            grove.cell = cell;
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
            else if (cell.Terrain.kind == TerrainKind.SaltWater) BuildReef(surface.transform, rng, age, 1f);
            if (sea)
            {
                under = Layer("Under", grid.UnderSurface(cell));
                BuildBed(under.transform, rng, plants, age);
            }
            current[cell] = this;
            grid.SetGrove(cell, cell.Terrain.kind != TerrainKind.FreshWater, sea); // (a lake's surface keeps its own props)
            ShowLayer();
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
                Part(at, plants.Ground(rng, main, second, cell.Terrain.kind), Turn(), Vector3.one);
                Part(at, plants.Ground(rng, main, second, cell.Terrain.kind), Turn() + 30f, Vector3.one * 0.72f);
            }
            else // nothing of the period grows on this ground: the lushest cover it had
            {
                var kind = LushGround(age);
                for (int i = 0; i < 3; i++)
                    Part(at, Track(MapFeatureMeshes.CreateEraDetail(rng, size, kind, age)), Turn() + 30f * i, Vector3.one * (1f - 0.22f * i));
            }
            if (tree == null) return;
            Part(at, plants.Stand(rng, tree, tree2, main), Turn(), Vector3.one);
            Part(at, plants.Stand(rng, tree, tree2, main), Turn() + 30f, new Vector3(0.55f, 1.15f, 0.55f));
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

        private void BuildReef(Transform at, System.Random rng, GeologicalAge age, float scale)
        {
            float size = grid.CellSize;
            Part(at, Track(MapFeatureMeshes.CreateEraReef(rng, size, age)), 60f * rng.Next(6), Vector3.one * scale);
            Part(at, Track(MapFeatureMeshes.CreateEraReef(rng, size, age)), 60f * rng.Next(6) + 30f, Vector3.one * scale * 0.62f);
        }

        // Under the sea: the tile's water plants nearly twice as thick (and again round the middle), a reef
        // in the middle on the sunlit seabed, mats and stromatolites while they ruled the sea floor
        private const float BedDensity = 1.8f;

        private void BuildBed(Transform at, System.Random rng, PlantPlanner plants, GeologicalAge age)
        {
            var own = cell.UnderPlants;
            var (main, second) = own.Count > 0 ? (own[0], own.Count > 1 ? own[1] : null) : plants.ChooseUnder(cell);
            // a crust of microbes (stromatolites, thrombolites, mats) reads as a heap of bare rock,
            // not a grove: the nearest algae and fronds make the bed instead (the reef in the
            // middle still has the period's stromatolites)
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
            Part(at, plants.Under(rng, cell.Under, main, second, BedDensity), 60f * rng.Next(6) + 30f, Vector3.one * 0.7f, mat);
            if (age <= GeologicalAge.Cambrian)
                for (int i = 0; i < 2; i++)
                    Part(at, Track(MapFeatureMeshes.CreateEraDetail(rng, grid.CellSize, TerrainKind.MicrobialMat, age)), 60f * rng.Next(6) + 30f * i, Vector3.one * (1f - 0.3f * i));
            if (cell.Under == UnderKind.Seabed) BuildReef(at, rng, age, 0.75f);
            foreach (var rend in at.GetComponentsInChildren<MeshRenderer>()) grid.FitPropsToSeabed(cell, rend); // follow the floor's slope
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
