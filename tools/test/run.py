#!/usr/bin/env python3
"""Headless test runner: runs the ROM in libmgba inside WSL, converts shots to PNG.

usage: python tools/test/run.py "<plan>" [--rom xenoblade.gba] [--out tools/test/out]
  plan: frame-based, see tools/test/headless.c  e.g.  "120:SHOT:title;130:KEY:START;300:SHOT:next"
First use builds tools/test/headless inside WSL (needs: gcc libmgba-dev, see README in DESIGN.md).
"""
import argparse
import glob
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/" + p[0].lower() + p[2:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--rom", default=os.path.join(ROOT, "xenoblade.gba"))
    ap.add_argument("--out", default=os.path.join(ROOT, "tools", "test", "out"))
    ap.add_argument("--scale", type=int, default=2, help="upscale PNGs (nearest) for easier viewing")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = wsl_path(os.path.join(ROOT, "tools/test/headless.c"))
    exe = "/tmp/xb_headless"
    build = f"[ {exe} -nt {src} ] || gcc -O2 -o {exe} {src} -lmgba"
    tr = os.environ.get("XB_TRACE")
    pre = f"XB_TRACE={tr} " if tr else ""
    if os.environ.get("XB_SAVE"):
        pre += "XB_SAVE=1 "
    if os.environ.get("XB_ADDR"):
        pre += "XB_ADDR=" + os.environ["XB_ADDR"] + " "
    run = f'{pre}{exe} "{wsl_path(a.rom)}" "{wsl_path(a.out)}" "{a.plan}"'
    r = subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", build + " && " + run],
                       capture_output=True)
    def clean(b):
        t = b.decode("utf-8", "replace").replace("\x00", "")
        return "".join(l + "\n" for l in t.splitlines()
                       if "GBA BIOS: SWI" not in l and "dedup:ref" not in l)
    sys.stdout.write(clean(r.stdout))
    sys.stderr.write(clean(r.stderr))
    for ppm in glob.glob(os.path.join(a.out, "*.ppm")):
        im = Image.open(ppm).convert("RGB")
        if a.scale > 1:
            im = im.resize((im.width * a.scale, im.height * a.scale), Image.NEAREST)
        im.save(ppm[:-4] + ".png")
        os.remove(ppm)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
