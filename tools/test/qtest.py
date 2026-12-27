#!/usr/bin/env python3
"""Quest scene smoke test: qtest.py <QUEST_ENUM> [frames] [step]  -> builds a DEBUG_QUEST ROM, mashes A, makes a contact sheet."""
import os, subprocess, sys, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
q = sys.argv[1]; frames = int(sys.argv[2]) if len(sys.argv) > 2 else 4800; step = int(sys.argv[3]) if len(sys.argv) > 3 else 240
os.chdir(ROOT)
os.utime("src/game/main.c")
subprocess.run(["make", "rom", "TARGET=xq", f"EXTRA_CFLAGS=-DDEBUG_WORLD -DDEBUG_QUEST={q}"], capture_output=True)
ev = ["100:KEY:START"]
t = 300
while t < frames:
    ev.append(f"{t}:KEY:A:4"); t += 22
shots = list(range(step, frames + 1, step))
for s in shots: ev.append(f"{s}:SHOT:s{s:05d}")
out = f"tools/test/q_{q}"
os.makedirs(out, exist_ok=True)
for f in glob.glob(out + "/*.png"): os.remove(f)
subprocess.run([sys.executable, "tools/test/run.py", ";".join(ev), "--rom", "xq.gba", "--out", out, "--scale", "1"], capture_output=True)
ims = [Image.open(p) for p in sorted(glob.glob(out + "/s*.png"))]
cols = 4; rows = (len(ims) + cols - 1) // cols
W, H = ims[0].size
sheet = Image.new("RGB", (cols * W, rows * H))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * W, (i // cols) * H))
sheet.save(out + "/sheet.png"); print(out + "/sheet.png", len(ims), sheet.size)
