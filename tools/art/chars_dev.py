import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
import chars_overworld as ow
import chars_roster as ro

if __name__ == "__main__":
    names = sys.argv[1].split(",")
    sel = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(range(12))
    scale = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    items = []
    for n in names:
        ch = getattr(ro, "make_" + n)()
        frames = ow.render_basic(ch)
        for i in sel:
            items.append((f"{n}{i}", idx_to_rgba(frames[i], ch.pal.full_rgb())))
    contact_sheet(items, os.path.join(os.path.dirname(__file__), "..", "preview", "dev_ow.png"), scale=scale, cols=len(sel))
