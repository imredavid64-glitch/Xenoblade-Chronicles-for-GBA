import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars_kit import *
import chars_battle as bt
if __name__ == "__main__":
    scale = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    items = []
    for sp in bt.make_party():
        for i, f in enumerate(bt.render_party(sp)):
            items.append((f"{sp.name}{i}", idx_to_rgba(f, sp.P.full_rgb())))
    contact_sheet(items, os.path.join(os.path.dirname(__file__), "..", "preview", "dev_b.png"), scale=scale, cols=11)
