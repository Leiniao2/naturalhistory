using UnityEditor;

namespace NaturalHistory.Editor
{
    // Import settings for the species model extras made by tools/blender/nh_quality.py
    // (World/SpeciesDetail): <Model>_N.png is a tangent-space normal map; the models
    // (<Model>, _LOD1, _LOD2, _Hero) need Mikktspace tangents, as Blender's bake used, and carry
    // no materials or animation (everything is vertex colours on the shared MapFeatures material).
    public class SpeciesDetailImport : AssetPostprocessor
    {
        private const string Folder = "Assets/Resources/Models/Species/";

        private void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Folder) || !assetPath.EndsWith("_N.png")) return;
            var importer = (TextureImporter)assetImporter;
            importer.textureType        = TextureImporterType.NormalMap;
            importer.maxTextureSize     = 1024;
            importer.textureCompression = TextureImporterCompression.Compressed;
            importer.mipmapEnabled      = true;
            importer.wrapMode           = UnityEngine.TextureWrapMode.Clamp;
        }

        private void OnPreprocessModel()
        {
            if (!assetPath.StartsWith(Folder)) return;
            var importer = (ModelImporter)assetImporter;
            importer.importTangents = ModelImporterTangents.CalculateMikk;
            if (assetPath.EndsWith("_LOD1.fbx") || assetPath.EndsWith("_LOD2.fbx") || assetPath.EndsWith("_Hero.fbx"))
            {
                importer.materialImportMode = ModelImporterMaterialImportMode.None;
                importer.importAnimation    = false;
                importer.animationType      = ModelImporterAnimationType.None;
            }
        }
    }
}
