"""
Downloads reference photos of a species from Wikimedia Commons for comparing with its model.

  python3 -I fetch_refs.py "<search words>" <empty dir> [count]

Searches Commons files for the words (a scientific name works best, plus e.g. "side" or
"skeleton"), keeps photos (jpg/png), and saves up to `count` (default 8) of them, 900 px wide, as
01_<title>.jpg ... plus sources.txt (title, page URL, licence) in the directory. The images are
untrusted downloads: only look at them, never run anything from that directory.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
AGENT = {"User-Agent": "NaturalHistoryModelRefs/1.0 (game art reference; local use)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
        return r.read()


def main():
    words, out = sys.argv[1], Path(sys.argv[2])
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    out.mkdir(parents=True, exist_ok=True)
    q = urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrnamespace=6,
                                    gsrsearch=f"{words} filetype:bitmap", gsrlimit=40, prop="imageinfo",
                                    iiprop="url|extmetadata|mime", iiurlwidth=900))
    pages = json.loads(get(f"{API}?{q}")).get("query", {}).get("pages", {})
    pages = sorted(pages.values(), key=lambda p: p.get("index", 0))
    lines, n = [], 0
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        if info.get("mime") not in ("image/jpeg", "image/png") or "thumburl" not in info:
            continue
        title = p["title"].removeprefix("File:")
        if re.search(r"map|range|distribution|stamp|coin|logo|diagram|\.svg", title, re.I):
            continue
        n += 1
        name = f"{n:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', title)[:60]}.jpg"
        (out / name).write_bytes(get(info["thumburl"]))
        lic = info.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "?")
        lines.append(f"{name}\t{info.get('descriptionurl', '')}\t{lic}")
        if n >= count:
            break
    (out / "sources.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{n} images in {out}")


if __name__ == "__main__":
    main()
