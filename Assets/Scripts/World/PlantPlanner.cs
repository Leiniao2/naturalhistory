using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Chooses which plant species (plants.json) grow on each tile in one period and builds their
    // meshes. Purely visual.
    //
    // Candidates are the species alive in the period that grow on the tile's terrain (forest tiles:
    // canopy species forming that forest type, plus an understory), cut down per map to a shortlist
    // (Shortlist: not every species grows on every map). Each species has its own smooth noise
    // field over the map; the tile takes the species scoring highest there, so a species covers a
    // region of about ten tiles of the ground it grows on and the mix shifts slowly across a continent.
    // Meshes are cached per species combination, a couple of variants each.
    public class PlantPlanner
    {
        private const int Variants   = 2;
        private const float Patchiness = 0.09f; // noise frequency per cell: regions about ten tiles across

        // Per map, of the species that could grow on one kind of ground, about this share, at least
        // MinListed and at most MaxListed (rare species less likely to be picked)
        private const float ListedShare = 0.5f;
        private const int MinListed = 3, MaxListed = 5;
        private readonly Dictionary<string, HashSet<PlantDefinition>> shortlists = new();

        private readonly List<PlantDefinition> alive;
        private readonly float cellSize, wrapWidth;
        private readonly int seed;
        private readonly GeologicalAge age;
        private readonly Func<Mesh, Mesh> track;
        private readonly Dictionary<string, Mesh[]> cache = new();
        private readonly Dictionary<string, Vector3> offsets = new();

        public PlantPlanner(GeologicalAge age, int seed, float cellSize, float wrapWidth, Func<Mesh, Mesh> track)
        {
            alive = PlantCatalog.AliveIn(age);
            this.age = age;
            this.seed = seed;
            this.cellSize = cellSize;
            this.wrapWidth = wrapWidth;
            this.track = track;
        }

        public bool HasPlants => alive.Count > 0;

        // Dominant and second species for a tile. forest: "Broadleaf" / "Conifer" / "Jungle" for the
        // canopy of a forest tile, null for ground plants. Either may be null.
        public (PlantDefinition first, PlantDefinition second) Choose(HexCell cell, string forest)
        {
            if (cell?.Terrain == null || alive.Count == 0) return (null, null);
            string terrain = cell.Terrain.kind.ToString();
            bool canopy = forest != null;
            var candidates = alive.Where(p => p.layer == (canopy ? "canopy" : "ground") && p.terrains.Contains(terrain) && (!canopy || p.forests.Contains(forest))).ToList();
            if (canopy && candidates.Count == 0) // no tree listed for this terrain: any of that forest type, then any tree
                candidates = alive.Where(p => p.IsCanopy && p.forests.Contains(forest)).ToList();
            if (canopy && candidates.Count == 0)
                candidates = alive.Where(p => p.IsCanopy).ToList();
            if (candidates.Count == 0) return (null, null);

            return Rank(cell, Shortlist(candidates, (canopy ? "c|" + forest : "g") + "|" + terrain));
        }

        // Water plants, algae, fungi and microbial mats of the layer under sea level (plants.json
        // layer "under"), by the tile's UnderKind (terrains: Seabed, Lakebed, DeepSeabed, Cave, Rock).
        public (PlantDefinition first, PlantDefinition second) ChooseUnder(HexCell cell)
        {
            if (cell == null) return (null, null);
            string kind = cell.Under.ToString();
            var candidates = alive.Where(p => p.layer == "under" && p.terrains.Contains(kind)).ToList();
            return candidates.Count == 0 ? (null, null) : Rank(cell, Shortlist(candidates, "u|" + kind));
        }

        // The tile's pair turned into an algal turf (UnderMeshes.CoverOf "AlgalTurf"): its best-scoring
        // turf alga becomes the main species, and a stromatolite (which would win the floor) gives
        // way to the old main. Unchanged if no turf alga lives on this ground.
        public (PlantDefinition first, PlantDefinition second) WithAlgalTurf(HexCell cell, PlantDefinition main, PlantDefinition second)
        {
            string kind = cell.Under.ToString();
            var pos = cell.Coordinates.ToWorldPosition(cellSize);
            var alga = Shortlist(alive.Where(p => p.layer == "under" && p.form == "Algae" && p.terrains.Contains(kind)).ToList(), "a|" + kind)
                            .OrderByDescending(p => Score(p, pos)).FirstOrDefault();
            if (alga == null || alga == main) return (main, second);
            var rest = second == alga ? main : UnderView.IsFloor(second) ? main : second;
            if (UnderView.IsFloor(rest)) rest = null;
            return (alga, rest);
        }

        // The species of `candidates` that grow on this map (the same for every tile with the same
        // candidates, by `key`): those with the lowest Draw, so a species that grows here grows on
        // every kind of ground it can, and its regions run on across them
        private float Draw(PlantDefinition p) =>
            (float)new System.Random(seed ^ StableHash("draw|" + p.id)).NextDouble() + p.rarity * 0.5f; // rare species less often
        private List<PlantDefinition> Shortlist(List<PlantDefinition> candidates, string key)
        {
            if (candidates.Count <= MinListed) return candidates;
            if (!shortlists.TryGetValue(key, out var listed))
            {
                int keep = Mathf.Clamp(Mathf.CeilToInt(candidates.Count * ListedShare), MinListed, MaxListed);
                listed = new HashSet<PlantDefinition>(candidates.OrderBy(Draw).ThenBy(p => p.id, StringComparer.Ordinal).Take(keep));
                shortlists[key] = listed;
            }
            var kept = candidates.Where(listed.Contains).ToList();
            return kept.Count > 0 ? kept : candidates;
        }

        private (PlantDefinition, PlantDefinition) Rank(HexCell cell, List<PlantDefinition> candidates)
        {
            var pos = cell.Coordinates.ToWorldPosition(cellSize);
            var ranked = candidates.OrderByDescending(p => Score(p, pos)).ToList();
            return (ranked[0], ranked.Count > 1 ? ranked[1] : null);
        }

        // density: how thick the bed is on this tile (water beds; 1 = normal), part of the cache key
        public Mesh Under(System.Random rng, UnderKind kind, PlantDefinition main, PlantDefinition second, float density = 1f, bool groundwater = false)
        {
            string k = kind.ToString();
            var extras = main == null ? null : Accents(main, second, Shortlist(alive.Where(p => p.layer == "under" && p.terrains.Contains(k)).ToList(), "u|" + k));
            return Variant(rng, $"u|{kind}|{main?.id}|{second?.id}|{density:0.##}{(groundwater ? "|gw" : "")}",
                           () => MapFeatureMeshes.CreateUnderDetail(rng, cellSize, kind, main, second, extras, density, groundwater));
        }

        // One more species mixed in among a tile's two, so neighbouring tiles of the same region
        // don't look identical: from the same ground's shortlist, preferring a shape the tile doesn't
        // have yet. Picked from the pair itself (not at random) so each combination keeps one mesh cache.
        private List<PlantDefinition> Accents(PlantDefinition main, PlantDefinition second, IEnumerable<PlantDefinition> pool, int count = 1)
        {
            var forms = new HashSet<string> { main.form };
            if (second != null) forms.Add(second.form);
            int pair = StableHash(main.id + "|" + second?.id);
            var result = new List<PlantDefinition>();
            foreach (var p in pool.Where(p => p != main && p != second)
                                  .OrderBy(p => forms.Contains(p.form) ? 1 : 0)
                                  .ThenBy(p => StableHash(p.id) ^ pair))
            {
                if (result.Count == count) break;
                if (forms.Add(p.form) || result.Count == 0) result.Add(p);
            }
            return result;
        }

        private float Score(PlantDefinition p, Vector3 pos)
        {
            if (!offsets.TryGetValue(p.id, out var off))
            {
                var r = new System.Random(seed ^ StableHash(p.id));
                off = new Vector3((float)r.NextDouble(), (float)r.NextDouble(), (float)r.NextDouble()) * 1000f;
                offsets[p.id] = off;
            }
            // Around the map's east–west loop, so regions match up across the wrap seam
            float angle = pos.x / wrapWidth * Mathf.PI * 2f;
            float rad   = wrapWidth / (Mathf.PI * 2f);
            var q = new Vector3(Mathf.Cos(angle) * rad, Mathf.Sin(angle) * rad, pos.z) * (Patchiness / cellSize) + off;
            return PerlinNoise3D.Sample(q.x, q.y, q.z) + 0.15f * PerlinNoise3D.Sample(q.x * 3f, q.y * 3f, q.z * 3f)
                 - p.rarity * RarityPenalty; // rare species (the colourful trees) only win where their noise peaks
        }

        // How far a rarity of 1 pushes a species down the ranking (noise spans about -1..1)
        private const float RarityPenalty = 0.45f;

        // FNV-1a: unlike string.GetHashCode, the same in every run, so a seed always gives the same map
        private static int StableHash(string s)
        {
            unchecked
            {
                uint h = 2166136261;
                foreach (char c in s) h = (h ^ c) * 16777619;
                return (int)h;
            }
        }

        // The soil fungus a land tile shows if it is one of the few with fungi (HexGrid decides which):
        // the region's best-scoring under-layer fungus or lichen of the period that grows on soil
        // ("Rock"), leaving out the ones hidden in the ground (mycelium, truffles). Null if none.
        public PlantDefinition Fungus(HexCell cell)
        {
            if (cell == null) return null;
            var candidates = alive.Where(p => p.layer == "under" && p.terrains.Contains("Rock") && p.form is not ("Mycelium" or "Truffle")).ToList();
            return candidates.Count == 0 ? null : Rank(cell, Shortlist(candidates, "f")).Item1;
        }

        public Mesh Stand(System.Random rng, PlantDefinition canopy, PlantDefinition canopy2, PlantDefinition under, PlantDefinition fungus = null,
                          PlantDefinition climber = null) =>
            Variant(rng, $"s|{canopy.id}|{canopy2?.id}|{under?.id}|{fungus?.id}|{climber?.id}",
                    () => MapFeatureMeshes.CreatePlantStand(rng, cellSize, canopy, canopy2, under, fungus, climber));

        // The climber of a forest tile (plants.json layer "climber": lianas, vines, stranglers), or
        // null: the region's best-scoring climber of that forest type and terrain, and only where it
        // scores well, so lianas hang in most jungles but only some broadleaf and conifer forests.
        public PlantDefinition Climber(HexCell cell, string forest)
        {
            if (cell?.Terrain == null) return null;
            string terrain = cell.Terrain.kind.ToString();
            var pos = cell.Coordinates.ToWorldPosition(cellSize);
            var best = Shortlist(alive.Where(p => p.layer == "climber" && p.forests.Contains(forest) && p.terrains.Contains(terrain)).ToList(), "l|" + forest + "|" + terrain)
                            .OrderByDescending(p => Score(p, pos)).FirstOrDefault();
            return best != null && Score(best, pos) > (forest == "Jungle" ? JungleClimbers : ForestClimbers) ? best : null;
        }

        // Noise score a climber needs to grow on a tile (noise spans about -1..1)
        private const float JungleClimbers = -0.2f, ForestClimbers = 0.1f;

        // sparse: a few plants of the main species only (a thinly planted region, HexGrid.Barren)
        public Mesh Ground(System.Random rng, PlantDefinition main, PlantDefinition second, TerrainKind kind, bool sparse = false, PlantDefinition fungus = null)
        {
            string k = kind.ToString();
            var extras = sparse ? null : Accents(main, second, Shortlist(alive.Where(p => p.layer == "ground" && p.terrains.Contains(k)).ToList(), "g|" + k));
            return Variant(rng, $"g|{main.id}|{second?.id}|{kind}{(sparse ? "|sparse" : "")}|{fungus?.id}",
                           () => MapFeatureMeshes.CreatePlantGround(rng, cellSize, main, sparse ? null : second, kind, extras, sparse, fungus));
        }

        // Where no plant may stand on the tile (a biowork's footprint, in the tile's own coordinates):
        // set, the meshes are built for that tile alone, not cached
        public Func<Vector2, bool> KeepOut { get; set; }

        private Mesh Variant(System.Random rng, string key, Func<Mesh> create)
        {
            var inner = create;
            var keepOut = KeepOut;
            create = () =>
            {
                MapFeatureMeshes.SetAgeBoost(age);
                MapFeatureMeshes.SetPlantKeepOut(keepOut);
                try { return inner(); }
                finally { MapFeatureMeshes.SetAgeBoost(GeologicalAge.Quaternary); MapFeatureMeshes.SetPlantKeepOut(null); }
            };
            if (keepOut != null) return track(create());
            if (!cache.TryGetValue(key, out var meshes)) cache[key] = meshes = new Mesh[Variants];
            int i = rng.Next(Variants);
            return meshes[i] ??= track(create());
        }
    }
}
