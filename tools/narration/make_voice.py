#!/usr/bin/env python3
"""Narration for the wonder screen (UI/WonderPanel) and the new-period screen (UI/AgePanel).

Reads tools/narration/scripts_<lang>.json and writes one MP3 per line (96 kbps mono, encoded with ffmpeg):
  Assets/Resources/Voice/Wonders/<lang>/<wonder id>.mp3
  Assets/Resources/Voice/Periods/<lang>/<period id>.mp3

The voice is Google Cloud Text-to-Speech, Gemini TTS (gemini-2.5-pro-tts) with the preset voice
Algenib, the same voice as the trailer (docs/intro-cinematic.md).

  gcloud auth print-access-token > <token file>
  python3 -I tools/narration/make_voice.py <token file> [lang ...] [--only id,id] [--force]

Clips that already exist are skipped unless --force is given.
"""
import base64, json, os, subprocess, sys, time, urllib.error, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.join(ROOT, "tools", "narration")
OUT = os.path.join(ROOT, "Assets", "Resources", "Voice")
PROJECT = "great-people-495704"
VOICE, MODEL = "Algenib", "gemini-2.5-pro-tts"
LANGS = {"en": "en-GB", "zh": "cmn-CN", "ja": "ja-JP", "ko": "ko-KR", "fr": "fr-FR", "it": "it-IT",
         "es": "es-ES", "pt": "pt-BR", "ru": "ru-RU", "de": "de-DE"}
STYLE = ("Read as a warm, deep, unhurried nature-documentary narrator. Calm and awe-struck, "
         "with natural pauses between sentences. Slightly slower than normal speech.")
FOLDERS = {"wonders": "Wonders", "periods": "Periods"}


def synth(token, lang, text):
    body = {"input": {"prompt": STYLE, "text": text},
            "voice": {"languageCode": LANGS[lang], "name": VOICE, "modelName": MODEL},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000}}
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize",
                                 data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + token, "x-goog-user-project": PROJECT,
                                          "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            return base64.b64decode(json.load(urllib.request.urlopen(req, timeout=300))["audioContent"])
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(10 * (attempt + 1)); continue
            raise SystemExit(f"{lang}: HTTP {e.code} {msg}")
        except (urllib.error.URLError, OSError):  # timeouts too
            if attempt < 3: time.sleep(10); continue
            raise


def main():
    args = sys.argv[1:]
    token = open(args.pop(0)).read().strip()
    force = "--force" in args
    only = None
    if "--only" in args:
        i = args.index("--only"); only = set(args[i + 1].split(",")); del args[i:i + 2]
    langs = [a for a in args if not a.startswith("--")] or list(LANGS)
    for lang in langs:
        scripts = json.load(open(os.path.join(HERE, f"scripts_{lang}.json"), encoding="utf-8"))
        for group, folder in FOLDERS.items():
            d = os.path.join(OUT, folder, lang); os.makedirs(d, exist_ok=True)
            for key, text in scripts[group].items():
                if only and key not in only: continue
                path = os.path.join(d, key + ".mp3")
                if os.path.exists(path) and not force: continue
                wav = path[:-4] + ".tmp.wav"
                open(wav, "wb").write(synth(token, lang, text))
                # 96 kbps mono MP3 (the API's own MP3 is 32 kbps); a short fade at each end
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.15,areverse",
                                "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", path], check=True)
                os.remove(wav)
                print(lang, folder, key, flush=True)


if __name__ == "__main__":
    main()
