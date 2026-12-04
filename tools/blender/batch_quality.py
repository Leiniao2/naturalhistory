"""
Runs the species scripts listed in tools/blender/quality_targets.json (assign_quality.py) with
--quality, several Blender processes at a time, writing LODs, normal maps and hero models
into Assets/Resources/Models/Species. A script that builds several of the targets runs once.

Usage:
  python3 tools/blender/batch_quality.py [--jobs N] [--only id,id] [--log-dir DIR]
  BLENDER=/path/to/Blender to use another Blender (default /Applications/Blender.app)

Prints one line per script and a summary; failures are listed with their log files.
"""

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def run(script, log_dir):
    log = Path(log_dir) / f"{Path(script).stem}.log"
    start = time.time()
    with open(log, "w") as fh:
        code = subprocess.call([BLENDER, "--background", "--python", str(HERE / script), "--", "--quality"],
                               cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
    text = log.read_text(errors="replace")
    summaries = [l for l in text.splitlines() if " LOD0 " in l and " | " in l]
    ok = code == 0 and "Traceback" not in text and summaries
    return script, ok, time.time() - start, summaries, log


def main():
    targets = json.loads((HERE / "quality_targets.json").read_text())
    only = opt("--only", None)
    if only:
        wanted = set(only.split(","))
        targets = [t for t in targets if t["id"] in wanted]
    scripts = sorted({t["script"] for t in targets})
    jobs = int(opt("--jobs", max(1, (os.cpu_count() or 4) // 2)))
    log_dir = opt("--log-dir", str(REPO / "Build" / "quality-logs"))
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    print(f"{len(scripts)} scripts for {len(targets)} species, {jobs} at a time; logs in {log_dir}", flush=True)

    failed, done, t0 = [], 0, time.time()
    with ThreadPoolExecutor(jobs) as pool:
        futures = [pool.submit(run, s, log_dir) for s in scripts]
        for f in as_completed(futures):
            script, ok, secs, summaries, log = f.result()
            done += 1
            status = "ok " if ok else "FAIL"
            detail = summaries[-1] if summaries else ""
            print(f"[{done}/{len(scripts)}] {status} {script} {secs:.0f}s {detail}", flush=True)
            if not ok:
                failed.append((script, log))
    print(f"done in {(time.time() - t0) / 60:.1f} min; {len(scripts) - len(failed)} ok, {len(failed)} failed")
    for script, log in failed:
        print(f"  FAILED {script}: {log}")


if __name__ == "__main__":
    main()
