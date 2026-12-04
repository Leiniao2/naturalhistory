using UnityEditor;
using UnityEngine;

namespace NaturalHistory.Editor
{
    // The era music (Resources/Music, WAV masters from Suno, see docs/music-suno.md): long tracks,
    // so they stream from disk instead of sitting decoded in memory, compressed to Vorbis.
    public class MusicImport : AssetPostprocessor
    {
        private void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Resources/Music/")) return;
            var importer = (AudioImporter)assetImporter;
            importer.forceToMono      = false;
            importer.loadInBackground = true;
            importer.defaultSampleSettings = new AudioImporterSampleSettings
            {
                loadType          = AudioClipLoadType.Streaming,
                compressionFormat = AudioCompressionFormat.Vorbis,
                quality           = 0.6f,
                sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate,
                preloadAudioData  = false,
            };
        }
    }
}
