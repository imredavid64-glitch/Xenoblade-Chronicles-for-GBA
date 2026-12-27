import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
import chars_mech as mc
items = []
for k in ("m71", "elite", "faced"):
    fr, P = mc.render_mech(k)
    for i, f in enumerate(fr):
        items.append((f"{k}{i}", idx_to_rgba(f, P.full_rgb())))
contact_sheet(items, os.path.join(os.path.dirname(__file__), "..", "preview", "dev_m.png"), scale=4, cols=4)
