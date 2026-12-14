using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Legs and antennae of the seabed arthropods and lobopodians (trilobites, Marrella, Collinsium,
    // Hallucigenia...) that step and wave instead of the whole animal gliding rigidly. Like
    // FlagellaMeshes, it relies on the models being built from loose parts (tools/blender): a part
    // that crosses the body's midline is the trunk or a piece of the shell and stays put; a part on
    // one side that hangs down from below the body's centre line is a leg (or the lower segment of
    // a jointed leg), and one pointing forward from the front of the body an antenna. Claws, setae
    // and spines on a leg move with it; dorsal spines, eyes, pleural spines and anything small
    // stay still. Lobopodians' legs are often fused into the body (one remeshed surface), so for
    // them (fusedLegs) whatever sticks out of the lower half of the body tube is a leg too.
    // A copy of the mesh carries, as for flagella, the swing per vertex: uv0 = the way it swings
    // times its reach, uv3 = (0, kind: 1 antenna / 2 leg, how far out from the base 0..1, phase).
    // The legs' phase runs in a wave from the tail to the head (a metachronal wave, as in
    // millipedes and crustaceans), the left legs half a cycle behind the right. The MapFeature
    // shader (ApplyLash) moves them; ColonyGroup.Limbs keeps the cycle's phase in _Lash. Other
    // meshes are left as they are. The models must be readable (Read/Write in their import settings).
    // Six-legged walkers on land (insects: ForWalker) are marked the same way but step in a tripod
    // (BuildWalker), and the shader's ApplyStride, not ApplyLash, moves their legs with the stride.
    public static class LimbMeshes
    {
        public const float Beats      = 1.3f;  // leg cycles per second at span 1 (ColonyGroup.Limbs)
        private const float LegSwing   = 0.35f; // fore and aft swing at the tip, as a share of the leg's length
        private const float AntennaReach = 0.1f;
        private const float LegWaves   = 1.5f;  // wavelengths of the leg wave along the body
        private const int   Bins       = 24;    // slices along the body for its centre line

        private static readonly Dictionary<Mesh, Mesh> cache = new(), fusedCache = new();
        private static readonly HashSet<Mesh> marked = new();
        private static readonly Dictionary<Mesh[], Mesh[]> lodCache = new();

        private static readonly Dictionary<Mesh, Mesh> walkCache = new();
        private static readonly HashSet<Mesh> walking = new();
        private static readonly Dictionary<Mesh[], Mesh[]> walkLodCache = new();
        public static readonly Dictionary<Mesh, string> Notes = new(); // what BuildWalker found, by source mesh (SpeciesPoseShots)

        // Whether the mesh has legs or antennae marked (from For)
        public static bool Crawls(Mesh mesh) => mesh != null && marked.Contains(mesh);

        // Whether the mesh has a walker's legs marked (from ForWalker)
        public static bool Walks(Mesh mesh) => mesh != null && walking.Contains(mesh);

        // A six-legged walker's mesh with each leg marked, or the mesh itself if its legs can't be
        // told apart (fused into the body, or not readable): it then walks the old way, everything
        // below the hips swinging (MapFeatureFlap.cginc ApplyStride)
        public static Mesh ForWalker(Mesh source)
        {
            if (source == null) return null;
            if (walkCache.TryGetValue(source, out var result)) return result;
            result = BuildWalker(source) ?? source;
            walkCache[source] = result;
            if (result != source) walking.Add(result);
            return result;
        }

        // { LOD0, LOD1, LOD2 } for a walker, as For: a level whose legs can't be found takes the one above
        public static Mesh[] ForWalker(Mesh[] lods)
        {
            if (lods == null) return null;
            if (walkLodCache.TryGetValue(lods, out var result)) return result;
            result = new Mesh[lods.Length];
            for (int i = 0; i < lods.Length; i++)
            {
                result[i] = Walks(lods[i]) ? lods[i] : ForWalker(lods[i]);
                if (i > 0 && Walks(result[i - 1]) && !Walks(result[i])) result[i] = result[i - 1];
            }
            walkLodCache[lods] = result;
            return result;
        }

        // The mesh with its legs and antennae marked, or the mesh itself if it has none (or can't be read)
        public static Mesh For(Mesh source, bool fusedLegs)
        {
            if (source == null) return null;
            var done = fusedLegs ? fusedCache : cache;
            if (done.TryGetValue(source, out var result)) return result;
            result = Build(source, fusedLegs) ?? source;
            done[source] = result;
            if (result != source) marked.Add(result);
            return result;
        }

        // { LOD0, LOD1, LOD2 } with each marked the same way (LOD0 is usually marked already). A
        // lighter copy whose legs can't be found (merged in decimating) is replaced by the level
        // above it, so the legs don't stop, and the shader never reads a uv3 the mesh lacks.
        public static Mesh[] For(Mesh[] lods, bool fusedLegs)
        {
            if (lods == null) return null;
            if (lodCache.TryGetValue(lods, out var result)) return result;
            result = new Mesh[lods.Length];
            for (int i = 0; i < lods.Length; i++)
            {
                result[i] = Crawls(lods[i]) ? lods[i] : For(lods[i], fusedLegs);
                if (i > 0 && Crawls(result[i - 1]) && !Crawls(result[i])) result[i] = result[i - 1];
            }
            lodCache[lods] = result;
            return result;
        }

        private static Mesh Build(Mesh source, bool fusedLegs)
        {
            if (!source.isReadable) { Debug.LogWarning($"[LimbMeshes] {source.name} isn't readable: its legs can't move."); return null; }
            var verts = source.vertices;
            int n = verts.Length;
            if (n == 0) return null;
            var parts = LooseParts(source, verts);
            if (parts.Count < 2 && !fusedLegs) return null;

            // models face +z: the body runs along z, up is y
            var bounds = source.bounds;
            float length = Mathf.Max(bounds.size.z, 1e-4f);
            float back = bounds.min.z, front = bounds.max.z;
            int Bin(float z) => Mathf.Clamp((int)((z - back) / length * Bins), 0, Bins - 1);

            // the trunk and shell: the parts crossing the midline; its centre line is the median height per slice
            float eps = 0.01f * length;
            var body = new List<List<int>>();
            var heights = new List<float>[Bins];
            for (int k = 0; k < Bins; k++) heights[k] = new List<float>();
            foreach (var part in parts)
            {
                float minX = float.MaxValue, maxX = float.MinValue;
                foreach (var i in part) { minX = Mathf.Min(minX, verts[i].x); maxX = Mathf.Max(maxX, verts[i].x); }
                if (minX >= -eps || maxX <= eps) continue;
                body.Add(part);
                foreach (var i in part) heights[Bin(verts[i].z)].Add(verts[i].y);
            }
            var centre = FillGaps(Medians(heights));
            float Centre(Vector3 v) => centre[Bin(v.z)];

            var side = new Vector3[n];
            var lash = new Vector4[n];
            float Phase(Vector3 at) => Mathf.PI * 2f * LegWaves * (at.z - back) / length + (at.x < 0f ? Mathf.PI : 0f);

            // legs and antennae, part by part: base = the point nearest the centre line, tip = farthest from it
            var limbs = new List<(List<int> part, Vector3 b, float length, Vector3 swing, float kind, float phase)>();
            var bodySet = new HashSet<List<int>>(body);
            foreach (var part in parts)
            {
                if (bodySet.Contains(part)) continue;
                int b = part[0];
                foreach (var i in part)
                {
                    float d = verts[i].x * verts[i].x + Sq(verts[i].y - Centre(verts[i]));
                    if (d < verts[b].x * verts[b].x + Sq(verts[b].y - Centre(verts[b]))) b = i;
                }
                int tip = b;
                foreach (var i in part) if ((verts[i] - verts[b]).sqrMagnitude > (verts[tip] - verts[b]).sqrMagnitude) tip = i;
                float len = (verts[tip] - verts[b]).magnitude;
                if (len < 0.04f * length) continue; // bumps, small eyes
                var axis = (verts[tip] - verts[b]) / len;
                float girth = 1e-5f;
                foreach (var i in part) girth = Mathf.Max(girth, Vector3.Cross(verts[i] - verts[b], axis).magnitude);
                if (len < 2f * girth) continue; // lumps, plates
                bool below = verts[b].y < Centre(verts[b]) + 0.02f * length;
                if (axis.z > 0.6f && verts[b].z > front - 0.4f * length && len > 4f * girth)
                {
                    var across = Vector3.Cross(axis, Vector3.up);
                    if (across.sqrMagnitude < 0.01f) across = Vector3.Cross(axis, Vector3.right);
                    limbs.Add((part, verts[b], len, across.normalized * (len * AntennaReach), 1f, verts[b].x < 0f ? Mathf.PI : 0f));
                }
                else if (below && axis.y < -0.2f)
                    limbs.Add((part, verts[b], len, Vector3.forward * (len * LegSwing), 2f, Phase(verts[b])));
            }
            var limbSet = new HashSet<List<int>>();
            foreach (var l in limbs) limbSet.Add(l.part);

            // small bits touching a limb (claws, setae, spines on a leg) move with it
            var near = new List<(Vector3 at, int limb)>();
            for (int li = 0; li < limbs.Count; li++)
            {
                var p = limbs[li].part;
                for (int j = 0; j < p.Count; j += Mathf.Max(1, p.Count / 24)) near.Add((verts[p[j]], li));
            }
            var follow = new List<(List<int> part, int limb)>();
            float touch = 0.03f * length;
            foreach (var part in parts)
            {
                if (bodySet.Contains(part) || limbSet.Contains(part) || near.Count == 0) continue;
                float size = SizeOf(part, verts);
                int best = -1;
                float bestD = touch * touch;
                for (int j = 0; j < part.Count; j += Mathf.Max(1, part.Count / 8))
                    foreach (var (at, li) in near)
                    {
                        float d = (verts[part[j]] - at).sqrMagnitude;
                        if (d < bestD && size < 0.6f * limbs[li].length) { bestD = d; best = li; }
                    }
                if (best >= 0) follow.Add((part, best));
            }

            int found = 0;
            void Mark(List<int> part, (List<int> part, Vector3 b, float length, Vector3 swing, float kind, float phase) l)
            {
                foreach (var i in part)
                {
                    side[i] = l.swing;
                    lash[i] = new Vector4(0f, l.kind, Mathf.Clamp01((verts[i] - l.b).magnitude / l.length), l.phase);
                }
                found++;
            }
            foreach (var l in limbs) Mark(l.part, l);
            foreach (var (part, li) in follow) Mark(part, limbs[li]);

            if (fusedLegs) found += MarkFused(verts, body, parts, bodySet, limbSet, Bin, centre, length, side, lash, Phase);
            if (found == 0) return null;

            var mesh = Object.Instantiate(source);
            mesh.name = source.name + " (crawling)";
            mesh.SetUVs(0, side);
            mesh.SetUVs(3, lash); // x (wind) stays 0
            return mesh;
        }

        // Legs fused into a worm-like body: the body's own vertices that stick out of the lower half
        // of the tube, by how far beyond its radius (the tube's centre from its top and bottom along
        // the midline, since the legs hang on either side); claws near them move with them.
        private static int MarkFused(Vector3[] verts, List<List<int>> body, List<List<int>> parts, HashSet<List<int>> bodySet,
                                     HashSet<List<int>> limbSet, System.Func<float, int> bin, float[] centre, float length,
                                     Vector3[] side, Vector4[] lash, System.Func<Vector3, float> phase)
        {
            var top = new float[Bins];
            var bottom = new float[Bins];
            for (int k = 0; k < Bins; k++) { top[k] = float.MinValue; bottom[k] = float.MaxValue; }
            foreach (var part in body)
                foreach (var i in part)
                {
                    if (Mathf.Abs(verts[i].x) >= 0.012f * length) continue;
                    int k = bin(verts[i].z);
                    top[k] = Mathf.Max(top[k], verts[i].y);
                    bottom[k] = Mathf.Min(bottom[k], verts[i].y);
                }
            var mid = new float[Bins];
            for (int k = 0; k < Bins; k++) mid[k] = top[k] > bottom[k] ? (top[k] + bottom[k]) * 0.5f : centre[k];
            float Radial(Vector3 v) => Mathf.Sqrt(v.x * v.x + Sq(v.y - mid[bin(v.z)]));

            var upper = new List<float>[Bins];
            for (int k = 0; k < Bins; k++) upper[k] = new List<float>();
            foreach (var part in body)
                foreach (var i in part)
                    if (verts[i].y >= mid[bin(verts[i].z)]) upper[bin(verts[i].z)].Add(Radial(verts[i]));
            var radius = FillGaps(Medians(upper));
            var far = new float[Bins];
            foreach (var part in body)
                foreach (var i in part)
                {
                    int k = bin(verts[i].z);
                    if (verts[i].y < mid[k]) far[k] = Mathf.Max(far[k], Radial(verts[i]) - 1.1f * radius[k]);
                }

            // one leg length for the whole body (the slices' own would shear a leg that spans two of them)
            var reach = new List<float>();
            var girth = new List<float>();
            for (int k = 0; k < Bins; k++) if (far[k] > 0.4f * radius[k]) { reach.Add(far[k]); girth.Add(radius[k]); }
            if (reach.Count == 0) return 0;
            reach.Sort();
            girth.Sort();
            float legLength = reach[(int)(reach.Count * 0.8f)], tube = girth[girth.Count / 2];
            var swing = Vector3.forward * ((legLength + 0.3f * tube) * LegSwing);

            var legVerts = new List<int>();
            foreach (var part in body)
                foreach (var i in part)
                {
                    int k = bin(verts[i].z);
                    float e = Radial(verts[i]) - 1.1f * radius[k];
                    if (verts[i].y >= mid[k] || e <= 0.15f * radius[k] || far[k] <= 0.4f * radius[k]) continue;
                    side[i] = swing;
                    lash[i] = new Vector4(0f, 2f, Mathf.Clamp01(e / legLength), phase(verts[i]));
                    legVerts.Add(i);
                }
            if (legVerts.Count == 0) return 0;

            // claws at the feet
            float touch = 0.03f * length;
            foreach (var part in parts)
            {
                if (bodySet.Contains(part) || limbSet.Contains(part) || lash[part[0]].y > 0f || SizeOf(part, verts) > 0.1f * length) continue;
                var at = verts[part[0]];
                if (at.y >= mid[bin(at.z)]) continue;
                int best = -1;
                float bestD = touch * touch;
                foreach (var i in legVerts)
                {
                    float d = (verts[i] - at).sqrMagnitude;
                    if (d < bestD) { bestD = d; best = i; }
                }
                if (best < 0) continue;
                foreach (var i in part)
                {
                    side[i] = side[best];
                    lash[i] = new Vector4(0f, 2f, 1f, lash[best].w);
                }
            }
            return legVerts.Count;
        }

        // A walker's legs. Each leg is grown from its foot (a slender part or a small bit reaching the
        // ground) up through the parts touching it (tarsus, tibia, femur, coxa) until it meets the
        // trunk, so a jointed leg built of several pieces moves as one, knee and all, and nothing
        // else does: the trunk, the head and antennae, wings, and legs held off the ground (a
        // mantis's raptorial forelegs) stay still. A leg swings from its base, where it meets the
        // trunk (uv3.z: how far out along it from there, 0..1). Each side's legs
        // are counted from the front and step in a tripod, the left fore, right middle and left hind
        // legs together and the other three half a cycle later (uv3.w: 0 or pi). uv0 holds the
        // swing at the tip as For's legs do (for ApplyLash); elsewhere it keeps the model's own
        // uv0 (a jaw's hinge, ApplyJaw).
        private static Mesh BuildWalker(Mesh source)
        {
            if (!source.isReadable) { Debug.LogWarning($"[LimbMeshes] {source.name} isn't readable: its legs can't step one by one."); return null; }
            var verts = source.vertices;
            int n = verts.Length;
            if (n == 0) return null;
            var parts = LooseParts(source, verts);
            if (parts.Count < 5) return null;

            var bounds = source.bounds;
            float length = Mathf.Max(bounds.size.z, 1e-4f), height = Mathf.Max(bounds.size.y, 1e-4f);
            float back = bounds.min.z, front = bounds.max.z;
            int Bin(float z) => Mathf.Clamp((int)((z - back) / length * Bins), 0, Bins - 1);

            // the trunk: the parts crossing the midline; its centre line the median height per slice
            float eps = 0.01f * length;
            var isBody = new bool[parts.Count];
            var heights = new List<float>[Bins];
            for (int k = 0; k < Bins; k++) heights[k] = new List<float>();
            for (int p = 0; p < parts.Count; p++)
            {
                float minX = float.MaxValue, maxX = float.MinValue;
                foreach (var i in parts[p]) { minX = Mathf.Min(minX, verts[i].x); maxX = Mathf.Max(maxX, verts[i].x); }
                if (minX >= -eps || maxX <= eps) continue;
                isBody[p] = true;
                foreach (var i in parts[p]) heights[Bin(verts[i].z)].Add(verts[i].y);
            }
            var centre = FillGaps(Medians(heights));
            float Centre(Vector3 v) => centre[Bin(v.z)];
            float Inward(Vector3 v) => v.x * v.x + Sq(v.y - Centre(v));

            // what a leg can be made of: slender segments and small bits (tarsi, claws, spines) that
            // reach below the centre line somewhere; not the trunk, nor wings and plates, nor the
            // veins of wings folded over the back
            var limb = new bool[parts.Count];
            for (int p = 0; p < parts.Count; p++)
            {
                if (isBody[p]) continue;
                var part = parts[p];
                int low = part[0];
                foreach (var i in part) if (verts[i].y - Centre(verts[i]) < verts[low].y - Centre(verts[low])) low = i;
                if (verts[low].y > Centre(verts[low]) + 0.02f * length) continue;
                if (SizeOf(part, verts) < 0.08f * length) { limb[p] = true; continue; }
                int a = part[0], b = part[0];
                foreach (var i in part) if ((verts[i] - verts[a]).sqrMagnitude > (verts[b] - verts[a]).sqrMagnitude) b = i;
                foreach (var i in part) if ((verts[i] - verts[b]).sqrMagnitude > (verts[a] - verts[b]).sqrMagnitude) a = i;
                float len = (verts[b] - verts[a]).magnitude;
                if (len < 1e-6f) continue;
                // its girth slice by slice along it, so a leg bent at the knee in one piece is still slender
                var axis = (verts[b] - verts[a]) / len;
                const int Slices = 8;
                var sum = new Vector3[Slices];
                var count = new int[Slices];
                int Slice(Vector3 v) => Mathf.Clamp((int)(Vector3.Dot(v - verts[a], axis) / len * Slices), 0, Slices - 1);
                foreach (var i in part) { sum[Slice(verts[i])] += verts[i]; count[Slice(verts[i])]++; }
                float girth = 1e-6f;
                foreach (var i in part)
                {
                    int k = Slice(verts[i]);
                    girth = Mathf.Max(girth, (verts[i] - sum[k] / count[k]).magnitude);
                }
                limb[p] = len >= 4f * girth;
            }

            // which of those touch each other, and which the trunk: a hash of their vertices in cells
            // of the touching distance
            float touch = 0.015f * length;
            var cells = new Dictionary<Vector3Int, List<int>>();
            Vector3Int Cell(Vector3 v) => new(Mathf.FloorToInt(v.x / touch), Mathf.FloorToInt(v.y / touch), Mathf.FloorToInt(v.z / touch));
            for (int p = 0; p < parts.Count; p++)
            {
                if (!limb[p] && !isBody[p]) continue;
                foreach (var i in parts[p])
                {
                    var c = Cell(verts[i]);
                    if (!cells.TryGetValue(c, out var list)) cells[c] = list = new List<int>();
                    if (list.Count == 0 || list[list.Count - 1] != p) list.Add(p);
                }
            }
            var touching = new HashSet<int>[parts.Count];
            var onTrunk = new bool[parts.Count];
            foreach (var kv in cells)
                for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    if (!cells.TryGetValue(kv.Key + new Vector3Int(dx, dy, dz), out var other)) continue;
                    foreach (var p in kv.Value)
                    {
                        if (!limb[p]) continue;
                        foreach (var q in other)
                            if (isBody[q]) onTrunk[p] = true;
                            else if (p != q) (touching[p] ??= new HashSet<int>()).Add(q);
                    }
                }

            // feet: limb parts down on the ground; those touching each other are one foot
            float ground = bounds.min.y + 0.08f * height;
            var leg = new int[parts.Count];
            for (int p = 0; p < parts.Count; p++) leg[p] = -1;
            var queue = new Queue<int>();
            int legs = 0;
            for (int p = 0; p < parts.Count; p++)
            {
                if (!limb[p] || leg[p] >= 0) continue;
                bool down = false;
                foreach (var i in parts[p]) if (verts[i].y < ground) { down = true; break; }
                if (!down) continue;
                var foot = new Stack<int>();
                foot.Push(p);
                leg[p] = legs;
                while (foot.Count > 0)
                {
                    int f = foot.Pop();
                    queue.Enqueue(f);
                    if (touching[f] == null) continue;
                    foreach (var q in touching[f])
                    {
                        if (leg[q] >= 0 || !limb[q]) continue;
                        bool qDown = false;
                        foreach (var i in parts[q]) if (verts[i].y < ground) { qDown = true; break; }
                        if (qDown) { leg[q] = legs; foot.Push(q); }
                    }
                }
                legs++;
            }
            // ...and each leg grows up from its foot, all of them at once, so where two legs touch
            // (coxae under the thorax) the parts go to the nearer; it ends at the parts that meet
            // the trunk, so it doesn't run on into what else touches it there (a locust's hind
            // femur lies against the folded wings)
            while (queue.Count > 0)
            {
                int p = queue.Dequeue();
                if (touching[p] == null || onTrunk[p]) continue;
                foreach (var q in touching[p])
                    if (limb[q] && leg[q] < 0) { leg[q] = leg[p]; queue.Enqueue(q); }
            }

            // a leg's base, reach and side. Its base is the point nearest the centre line of the
            // parts where it meets the trunk (not of the whole leg: a stick insect's hind femur
            // lies along the abdomen). Not a leg: one rooted high up on the head (antennae down on
            // the ground; a flea's fore legs, rooted low under its head, are legs) or at the tip of
            // the abdomen (cerci, an ovipositor); wings folded over the back and down to the ground
            // (reaching across to the other side, or a whole network of veins: a leg, spines and
            // all, is a few dozen pieces at most); a stub
            var found = new List<(List<int> members, Vector3 b, float len, float side)>();
            for (int l = 0; l < legs; l++)
            {
                var members = new List<int>();
                for (int p = 0; p < parts.Count; p++) if (leg[p] == l) members.Add(p);
                bool rooted = members.Exists(p => onTrunk[p]);
                int b = parts[members[0]][0];
                float meanX = 0f;
                foreach (var p in members)
                    foreach (var i in parts[p])
                    {
                        meanX += verts[i].x;
                        if ((onTrunk[p] || !rooted) && Inward(verts[i]) < Inward(verts[b])) b = i;
                    }
                float side = meanX >= 0f ? 1f : -1f;
                int tip = b;
                bool across = false;
                foreach (var p in members)
                    foreach (var i in parts[p])
                    {
                        if ((verts[i] - verts[b]).sqrMagnitude > (verts[tip] - verts[b]).sqrMagnitude) tip = i;
                        if (verts[i].x * side < -0.03f * length) across = true;
                    }
                float len = (verts[tip] - verts[b]).magnitude;
                bool head = verts[b].z > front - 0.12f * length && verts[b].y > Centre(verts[b]);
                bool ok = len >= 0.1f * length && !head && verts[b].z >= back + 0.12f * length && !across && members.Count <= 40;
                if (ok) found.Add((members, verts[b], len, side));
            }
            Notes[source] = $"{parts.Count} parts, {legs} feet, {found.Count} legs";
            if (found.Count < 4) return null;

            var swing = new List<Vector3>();
            source.GetUVs(0, swing);
            if (swing.Count != n) { swing.Clear(); for (int i = 0; i < n; i++) swing.Add(Vector3.zero); }
            var lash = new Vector4[n];
            foreach (float s in new[] { -1f, 1f })
            {
                var row = found.FindAll(x => x.side == s);
                row.Sort((x, y) => y.b.z.CompareTo(x.b.z)); // from the front
                for (int k = 0; k < row.Count; k++)
                {
                    float phase = (k + (s < 0f ? 1 : 0)) % 2 == 1 ? Mathf.PI : 0f;
                    var l = row[k];
                    foreach (var p in l.members)
                        foreach (var i in parts[p])
                        {
                            swing[i] = Vector3.forward * (l.len * LegSwing);
                            lash[i] = new Vector4(0f, 2f, Mathf.Clamp01((verts[i] - l.b).magnitude / l.len), phase);
                        }
                }
            }

            var mesh = Object.Instantiate(source);
            mesh.name = source.name + " (walking)";
            mesh.SetUVs(0, swing);
            mesh.SetUVs(3, lash);
            return mesh;
        }

        // Vertices joined by triangles, or sharing a position (split for flat shading)
        private static List<List<int>> LooseParts(Mesh source, Vector3[] verts)
        {
            int n = verts.Length;
            var parent = new int[n];
            for (int i = 0; i < n; i++) parent[i] = i;
            int Find(int i) { while (parent[i] != i) i = parent[i] = parent[parent[i]]; return i; }
            void Union(int a, int b) { a = Find(a); b = Find(b); if (a != b) parent[a] = b; }
            for (int s = 0; s < source.subMeshCount; s++)
            {
                var tris = source.GetTriangles(s);
                for (int t = 0; t + 2 < tris.Length; t += 3) { Union(tris[t], tris[t + 1]); Union(tris[t], tris[t + 2]); }
            }
            float q = Mathf.Max(source.bounds.size.magnitude, 1e-4f) * 1e-5f;
            var at = new Dictionary<Vector3Int, int>();
            for (int i = 0; i < n; i++)
            {
                var key = new Vector3Int(Mathf.RoundToInt(verts[i].x / q), Mathf.RoundToInt(verts[i].y / q), Mathf.RoundToInt(verts[i].z / q));
                if (at.TryGetValue(key, out var other)) Union(i, other); else at[key] = i;
            }
            var parts = new Dictionary<int, List<int>>();
            for (int i = 0; i < n; i++)
            {
                int r = Find(i);
                if (!parts.TryGetValue(r, out var list)) parts[r] = list = new List<int>();
                list.Add(i);
            }
            return new List<List<int>>(parts.Values);
        }

        private static float[] Medians(List<float>[] values)
        {
            var result = new float[values.Length];
            for (int k = 0; k < values.Length; k++)
            {
                if (values[k].Count == 0) { result[k] = float.NaN; continue; }
                values[k].Sort();
                result[k] = values[k][values[k].Count / 2];
            }
            return result;
        }

        // slices with nothing of the trunk in them take the nearest slice's value
        private static float[] FillGaps(float[] values)
        {
            var result = (float[])values.Clone();
            for (int k = 0; k < values.Length; k++)
            {
                if (!float.IsNaN(values[k])) continue;
                result[k] = 0f;
                for (int d = 1; d < values.Length; d++)
                {
                    if (k - d >= 0 && !float.IsNaN(values[k - d])) { result[k] = values[k - d]; break; }
                    if (k + d < values.Length && !float.IsNaN(values[k + d])) { result[k] = values[k + d]; break; }
                }
            }
            return result;
        }

        private static float SizeOf(List<int> part, Vector3[] verts)
        {
            var b = new Bounds(verts[part[0]], Vector3.zero);
            foreach (var i in part) b.Encapsulate(verts[i]);
            return b.size.magnitude;
        }

        private static float Sq(float x) => x * x;
    }
}
