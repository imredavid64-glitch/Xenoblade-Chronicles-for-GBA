#!/usr/bin/env python3
"""Run every asset generator.  Each generator writes C/H files into src/gen/.

A generator is any tools/art/build_*.py or tools/audio/build_audio.py that exists;
they are run in a fixed order and a failure stops the build.
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = (
    sorted(glob.glob(os.path.join(ROOT, "tools", "art", "build_*.py")))
    + sorted(glob.glob(os.path.join(ROOT, "tools", "audio", "build_audio.py")))
)

os.makedirs(os.path.join(ROOT, "src", "gen"), exist_ok=True)
for script in ORDER:
    rel = os.path.relpath(script, ROOT)
    print(f"[assets] {rel}")
    r = subprocess.run([sys.executable, script], cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"asset generator failed: {rel}")
print("[assets] done")
