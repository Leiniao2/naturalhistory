using System.Reflection;
using NaturalHistory.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace NaturalHistory.EditorTools
{
    // Sets the project up on URP (moved from the Built-in pipeline 2026-12-03): the pipeline asset and
    // its renderer (SSAO, fog of war), the post-processing volume in the Game scene, and the camera.
    // Safe to run again: it rewrites every setting below, so this file is the record of them. Tune a
    // value here and rerun, rather than in the Inspector, so the two don't drift apart.
    //
    // Batch: Unity -batchmode -projectPath . -executeMethod NaturalHistory.EditorTools.UrpSetup.Run -quit -logFile -
    // Editor: menu Natural History/Set Up URP
    public static class UrpSetup
    {
        private const string Folder        = "Assets/Settings/URP";
        private const string PipelinePath  = Folder + "/NH_URP.asset";
        private const string RendererPath  = Folder + "/NH_Renderer.asset";
        private const string ProfilePath   = Folder + "/NH_PostProcess.asset";
        private const string Scene         = "Assets/Scenes/Game.unity";
        private const string VolumeName    = "Post-processing";

        [MenuItem("Natural History/Set Up URP")]
        public static void Run()
        {
            EnsureFolder("Assets/Settings");
            EnsureFolder(Folder);

            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(RendererPath) ?? CreateRenderer();
            ConfigureRenderer(renderer);

            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(PipelinePath);
            if (pipeline == null)
            {
                pipeline = UniversalRenderPipelineAsset.Create(renderer);
                AssetDatabase.CreateAsset(pipeline, PipelinePath);
            }
            ConfigurePipeline(pipeline);

            // Every quality level uses it (the game has no graphics-quality option yet)
            GraphicsSettings.defaultRenderPipeline = pipeline;
            int current = QualitySettings.GetQualityLevel();
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = null; // null: the default above
            }
            QualitySettings.SetQualityLevel(current, false);

            var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(ProfilePath);
            if (profile == null)
            {
                profile = ScriptableObject.CreateInstance<VolumeProfile>();
                AssetDatabase.CreateAsset(profile, ProfilePath);
            }
            ConfigureProfile(profile);

            FixBuiltinMaterials();
            ConfigureWater();
            SetUpScene(profile);

            AssetDatabase.SaveAssets();
            Debug.Log("[UrpSetup] Done");
        }

        private static UniversalRendererData CreateRenderer()
        {
            // URP's own way of making a renderer (with its post-processing data), internal in 17.5
            var create = typeof(UniversalRenderPipelineAsset).GetMethod("CreateRendererAsset", BindingFlags.Static | BindingFlags.NonPublic);
            var data = create != null ? create.Invoke(null, new object[] { RendererPath, RendererType.UniversalRenderer, false, "Renderer" }) as UniversalRendererData : null;
            if (data == null) throw new System.Exception("Could not create the URP renderer (UniversalRenderPipelineAsset.CreateRendererAsset not found)");
            return data;
        }

        private static void ConfigureRenderer(UniversalRendererData data)
        {
            data.renderingMode = RenderingMode.Forward; // the lit shaders loop over point lights the plain Forward way (NHLighting.hlsl)
            data.depthPrimingMode = DepthPrimingMode.Disabled;

            var ssao = Feature<ScreenSpaceAmbientOcclusion>(data, "SSAO");
            var s = new SerializedObject(ssao);
            // Not After Opaque: each lit shader takes the occlusion in itself (NHLighting.hlsl NHOcclusion),
            // so the hex tiles can leave it out at their rims (the grooves between tiles would turn
            // into black outlines). Depth only (no normals pass needed); radius in world units (a tile
            // is ~1.7 across).
            s.FindProperty("m_Settings.AfterOpaque").boolValue = false;
            s.FindProperty("m_Settings.Source").enumValueIndex = 0;          // Depth
            s.FindProperty("m_Settings.NormalSamples").enumValueIndex = 1;   // Medium
            s.FindProperty("m_Settings.AOMethod").enumValueIndex = 0;        // Blue noise
            s.FindProperty("m_Settings.Samples").enumValueIndex = 1;         // Medium (8)
            s.FindProperty("m_Settings.BlurQuality").enumValueIndex = 0;     // High (bilateral)
            s.FindProperty("m_Settings.Downsample").boolValue = false;
            s.FindProperty("m_Settings.Intensity").floatValue = 0.8f;
            s.FindProperty("m_Settings.Radius").floatValue = 0.25f;
            s.FindProperty("m_Settings.DirectLightingStrength").floatValue = 0.3f;
            s.FindProperty("m_Settings.Falloff").floatValue = 60f;
            s.ApplyModifiedPropertiesWithoutUndo();

            Feature<FogOfWarFeature>(data, "Fog of War");
            EditorUtility.SetDirty(data);
        }

        // The renderer's feature of this type, added (as a sub-asset, the way the Inspector adds one) if missing
        private static T Feature<T>(UniversalRendererData data, string name) where T : ScriptableRendererFeature
        {
            foreach (var f in data.rendererFeatures)
                if (f is T found) return found;
            var feature = ScriptableObject.CreateInstance<T>();
            feature.name = name;
            AssetDatabase.AddObjectToAsset(feature, data);
            AssetDatabase.TryGetGUIDAndLocalFileIdentifier(feature, out string _, out long localId);
            var so = new SerializedObject(data);
            var list = so.FindProperty("m_RendererFeatures");
            var map  = so.FindProperty("m_RendererFeatureMap");
            list.InsertArrayElementAtIndex(list.arraySize);
            list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = feature;
            map.InsertArrayElementAtIndex(map.arraySize);
            map.GetArrayElementAtIndex(map.arraySize - 1).longValue = localId;
            so.ApplyModifiedPropertiesWithoutUndo();
            return feature;
        }

        private static void ConfigurePipeline(UniversalRenderPipelineAsset p)
        {
            p.supportsCameraDepthTexture = true;   // fog of war reads it
            p.supportsCameraOpaqueTexture = false;
            p.supportsHDR = true;                  // tonemapping and bloom work on the HDR image
            p.msaaSampleCount = 4;
            p.renderScale = 1f;
            p.useSRPBatcher = true;
            p.shadowDistance = 70f;                // as the Built-in Ultra quality level had
            p.shadowCascadeCount = 4;
            p.mainLightShadowmapResolution = 4096;
            var so = new SerializedObject(p); // settings without public setters
            so.FindProperty("m_SoftShadowsSupported").boolValue = true;
            so.FindProperty("m_SoftShadowQuality").enumValueIndex = 3; // High
            so.FindProperty("m_AdditionalLightsRenderingMode").intValue = (int)LightRenderingMode.PerPixel;
            so.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(p);
        }

        // The look: gentle contrast, a little less saturation (the map read garish). No tonemapping:
        // the project is in Gamma colour space, where the curve only dulls the image (white comes out
        // at ~0.8); revisit together with a move to Linear.
        private static void ConfigureProfile(VolumeProfile profile)
        {
            var tone = Override<Tonemapping>(profile);
            tone.mode.Override(TonemappingMode.None);

            var color = Override<ColorAdjustments>(profile);
            color.postExposure.Override(0f);
            color.contrast.Override(8f);
            color.saturation.Override(-6f);

            var bloom = Override<Bloom>(profile);
            bloom.threshold.Override(1.1f);
            bloom.intensity.Override(0.25f);
            bloom.scatter.Override(0.6f);

            var vignette = Override<Vignette>(profile);
            vignette.intensity.Override(0.15f);
            vignette.smoothness.Override(0.5f);
            EditorUtility.SetDirty(profile);
        }

        private static T Override<T>(VolumeProfile profile) where T : VolumeComponent
        {
            if (profile.TryGet<T>(out var c)) return c;
            c = profile.Add<T>(false);
            c.name = typeof(T).Name;
            AssetDatabase.AddObjectToAsset(c, profile);
            return c;
        }

        // Materials still on Built-in shaders: the hex cell prefab's placeholder (replaced as soon as
        // a tile gets its terrain)
        private static void FixBuiltinMaterials()
        {
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            var hexBase = AssetDatabase.LoadAssetAtPath<Material>("Assets/Materials/HexBase.mat");
            if (hexBase != null && lit != null && hexBase.shader != lit)
            {
                hexBase.shader = lit;
                hexBase.SetColor("_BaseColor", Color.white);
                hexBase.SetFloat("_Smoothness", 0.05f);
                EditorUtility.SetDirty(hexBase);
            }
        }

        // Sea and lakes on the Water shader (smooth depth colours, drifting waves, glints, the bottom in
        // the shallows, shore foam). The wave texture and tiling stay the ones the materials had.
        private static void ConfigureWater()
        {
            var water = Shader.Find("NaturalHistory/Water");
            if (water == null) throw new System.Exception("NaturalHistory/Water shader not found");
            Water("Assets/Materials/Terrain/SaltWater.mat",  "Assets/Textures/Terrain/UnderSeabed.png",  water);
            Water("Assets/Materials/Terrain/FreshWater.mat", "Assets/Textures/Terrain/UnderLakebed.png", water);
        }

        private static void Water(string materialPath, string seabedPath, Shader shader)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (m == null) throw new System.Exception("Missing " + materialPath);
            var waves  = m.GetTexture("_BaseMap");
            float tile = m.HasProperty("_Tiling") ? m.GetFloat("_Tiling") : 0.35f;
            if (m.shader != shader) m.shader = shader;
            // Tunables come from the shader's defaults (tune them there): reset what the material saved
            for (int i = 0; i < shader.GetPropertyCount(); i++)
            {
                var type = shader.GetPropertyType(i);
                if (type == UnityEngine.Rendering.ShaderPropertyType.Float || type == UnityEngine.Rendering.ShaderPropertyType.Range)
                    m.SetFloat(shader.GetPropertyNameId(i), shader.GetPropertyDefaultFloatValue(i));
            }
            m.SetTexture("_BaseMap", waves);
            m.SetFloat("_Tiling", tile);
            m.SetTexture("_Seabed", AssetDatabase.LoadAssetAtPath<Texture2D>(seabedPath));
            EditorUtility.SetDirty(m);
        }

        private static void SetUpScene(VolumeProfile profile)
        {
            var scene = EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);

            Volume volume = null;
            foreach (var v in Object.FindObjectsByType<Volume>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                if (v.name == VolumeName) volume = v;
            if (volume == null) volume = new GameObject(VolumeName).AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 0;
            volume.sharedProfile = profile;

            var cam = Camera.main;
            if (cam != null)
            {
                var data = cam.GetUniversalAdditionalCameraData();
                data.renderPostProcessing = true;
                data.antialiasing = AntialiasingMode.None; // MSAA (pipeline asset) handles the edges
                data.requiresDepthOption = CameraOverrideOption.UsePipelineSettings;
                data.renderShadows = true;
                EditorUtility.SetDirty(data);
            }

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
        }

        private static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            int slash = path.LastIndexOf('/');
            AssetDatabase.CreateFolder(path.Substring(0, slash), path.Substring(slash + 1));
        }
    }
}
