#!/usr/bin/env python3
"""The opening film's voiceover in every language, for the film made with make_intro.swift voice=game.

Reads tools/intro/lines.json ({language: {"V1": [chunk, ...], ...}}) and writes the sources
  tools/narration/intro_voice/<lang>/V1.mp3 … V9.mp3
  tools/narration/intro_subtitles_raw.json     ({"languages": [{lang, subs: [{line, text, start, end}]}]},
                                               seconds into the line)
make_intro.swift voice=game then fits them to the film (each line's key chunk on its moment, long lines
up to 10% faster) and writes what the game plays: Assets/Resources/Voice/Intro/<lang>/ and
Assets/Resources/Data/intro_subtitles.json (UI/IntroVideo reads it).

English is the trailer's own take (steam/trailer/voiceover/final, cut from one Gemini TTS reading) with
the timings of tools/intro/subtitles_en.json. Other languages: each chunk is spoken on its own (the same
voice and style as make_voice.py), its silence at both ends trimmed, and the chunks joined with the
English pauses between them, so every subtitle starts exactly when its words do.

  gcloud auth print-access-token > <token file>
  python3 -I tools/narration/make_intro_voice.py <token file> [lang ...] [--force]
"""
import array, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_voice import ROOT, synth  # noqa: E402

LINES = os.path.join(ROOT, "tools", "intro", "lines.json")
SUBS_EN = os.path.join(ROOT, "tools", "intro", "subtitles_en.json")
EN_TAKE = os.path.join(ROOT, "steam", "trailer", "voiceover", "final")
OUT = os.path.join(ROOT, "tools", "narration", "intro_voice")
SUBS_OUT = os.path.join(ROOT, "tools", "narration", "intro_subtitles_raw.json")
RATE = 24000
LEAD = 0.1          # seconds of silence before the first word
QUIET = 400         # sample level below which the ends count as silence


def to_mp3(src_args, path, data=None):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *src_args, "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", path],
                   input=data, check=True)


def pcm(wav_bytes):
    """16-bit mono samples of a LINEAR16 reply (the WAV header skipped), ends trimmed of silence."""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "-ar", str(RATE), "pipe:1"],
                       input=wav_bytes, capture_output=True, check=True)
    a = array.array("h"); a.frombytes(r.stdout)
    lo = next((i for i, v in enumerate(a) if abs(v) > QUIET), 0)
    hi = next((i for i in range(len(a) - 1, -1, -1) if abs(a[i]) > QUIET), len(a) - 1)
    pad = int(0.04 * RATE)  # keep the breath of the first and last sound
    return a[max(0, lo - pad):min(len(a), hi + pad)]


def main():
    args = sys.argv[1:]
    token = open(args.pop(0)).read().strip()
    force = "--force" in args
    lines = json.load(open(LINES, encoding="utf-8"))
    langs = [a for a in args if not a.startswith("--")] or list(lines)
    subs_en = json.load(open(SUBS_EN, encoding="utf-8"))
    # The English pause before each chunk after the first, per line
    gaps = {}
    for s_prev, s in zip(subs_en, subs_en[1:]):
        if s["line"] == s_prev["line"]:
            gaps.setdefault(s["line"], []).append(round(s["start"] - s_prev["end"], 2))
    subs = {}
    if os.path.exists(SUBS_OUT):
        old = json.load(open(SUBS_OUT, encoding="utf-8"))
        subs = {x["lang"]: x["subs"] for x in old["languages"]} if "languages" in old else old

    for lang in langs:
        d = os.path.join(OUT, lang); os.makedirs(d, exist_ok=True)
        if lang == "en":
            for line in lines["en"]:
                path = os.path.join(d, line + ".mp3")
                if force or not os.path.exists(path):
                    to_mp3(["-i", os.path.join(EN_TAKE, line + ".wav")], path)
            subs["en"] = [{k: s[k] for k in ("line", "text", "start", "end")} for s in subs_en]
            print("en", flush=True)
            continue
        out = []
        for line, chunks in lines[lang].items():
            path = os.path.join(d, line + ".mp3")
            assert len(chunks) == len(lines["en"][line]), (lang, line)
            if os.path.exists(path) and not force and any(s["line"] == line for s in subs.get(lang, [])):
                out += [s for s in subs[lang] if s["line"] == line]
                continue
            audio = array.array("h", bytes(int(LEAD * RATE) * 2))
            for i, text in enumerate(chunks):
                if i > 0: audio += array.array("h", bytes(int(gaps[line][i - 1] * RATE) * 2))
                start = len(audio) / RATE
                audio += pcm(synth(token, lang, text))
                out.append({"line": line, "text": text, "start": round(start, 2), "end": round(len(audio) / RATE, 2)})
            audio += array.array("h", bytes(int(0.3 * RATE) * 2))
            to_mp3(["-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0"], path, audio.tobytes())
            print(lang, line, f"{len(audio) / RATE:.1f} s", flush=True)
        subs[lang] = out
        save(subs)
    save(subs)


def save(subs):
    data = {"languages": [{"lang": lang, "subs": s} for lang, s in subs.items()]}
    json.dump(data, open(SUBS_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
