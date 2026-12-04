using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace NaturalHistory.World
{
    // URP renderer feature (on Assets/Settings/URP/NH_Renderer): draws the fog of war
    // (Resources/Shaders/FogOfWar) over the image of a camera whose FogOfWarEffect is on, after
    // everything else in the scene and before post-processing, so the cloud is graded with the rest.
    public class FogOfWarFeature : ScriptableRendererFeature
    {
        private FogPass pass;
        private Material material;

        public override void Create()
        {
            pass = new FogPass { renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing };
        }

        public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
        {
            var camera = renderingData.cameraData.camera;
            if (renderingData.cameraData.cameraType != CameraType.Game || !FogOfWarEffect.IsOn(camera)) return;
            if (material == null)
            {
                var shader = Resources.Load<Shader>("Shaders/FogOfWar");
                if (shader == null || !shader.isSupported) return;
                material = CoreUtils.CreateEngineMaterial(shader);
            }
            pass.Material = material;
            pass.ConfigureInput(ScriptableRenderPassInput.Depth);
            pass.requiresIntermediateTexture = true;
            renderer.EnqueuePass(pass);
        }

        protected override void Dispose(bool disposing)
        {
            CoreUtils.Destroy(material);
            material = null;
        }

        private class FogPass : ScriptableRenderPass
        {
            public Material Material;

            private class PassData
            {
                public TextureHandle Source;
                public Material Material;
            }

            public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
            {
                var resources = frameData.Get<UniversalResourceData>();
                if (resources.isActiveTargetBackBuffer || Material == null) return;

                var source = resources.activeColorTexture;
                var desc = renderGraph.GetTextureDesc(source);
                desc.name = "_NHFogOfWarColor";
                desc.clearBuffer = false;
                var destination = renderGraph.CreateTexture(desc);

                using (var builder = renderGraph.AddRasterRenderPass<PassData>("NH Fog of War", out var data))
                {
                    data.Source = source;
                    data.Material = Material;
                    builder.UseTexture(source);
                    if (resources.cameraDepthTexture.IsValid()) builder.UseTexture(resources.cameraDepthTexture);
                    builder.SetRenderAttachment(destination, 0);
                    builder.SetRenderFunc((PassData d, RasterGraphContext ctx) =>
                        Blitter.BlitTexture(ctx.cmd, d.Source, new Vector4(1, 1, 0, 0), d.Material, 0));
                }
                resources.cameraColor = destination;
            }
        }
    }
}
