import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars_overworld as ow
import chars_roster as ro
import chars_battle as ba
import chars_mech as me
import chars_fx as fx
import chars_portraits as po
from chars_kit import idx_to_rgba, contact_sheet

def preview_ow():
    items = []
    for n in ["shulk", "reyn", "fiora", "dunban", "dickson", "npc_a", "npc_b", "npc_c", "npc_d"]:
        ch = getattr(ro, "make_" + n)()
        frames = ow.render_basic(ch)
        for i, f in enumerate(frames):
            items.append((f"{n}{i}", idx_to_rgba(f, ch.pal.full_rgb())))
    contact_sheet(items, "tools/preview/chars_overworld.png", scale=4, cols=12)

def preview_battle():
    items = []
    # Party
    party = ba.make_party()
    for spec in party:
        frames = ba.render_party(spec)
        for i, f in enumerate(frames):
            items.append((f"b_{spec.name}{i}", idx_to_rgba(f, spec.P.full_rgb())))
    # Mechon
    for n in ["m71", "elite", "faced"]:
        frames, pal = me.render_mech(n)
        for i, f in enumerate(frames):
            items.append((f"e_{n}{i}", idx_to_rgba(f, pal.full_rgb())))
    contact_sheet(items, "tools/preview/chars_battle.png", scale=4, cols=11)

def preview_fx():
    items = []
    fdict, pal = fx.render_fx()
    for name, frames in fdict.items():
        for i, f in enumerate(frames):
            items.append((f"{name}{i}", idx_to_rgba(f, pal.full_rgb())))
    contact_sheet(items, "tools/preview/chars_fx.png", scale=4, cols=6)

def preview_portraits():
    items = []
    pdict = po.render_all()
    for name, (frames, pal) in pdict.items():
        for i, f in enumerate(frames):
            items.append((f"por_{name}{i}", idx_to_rgba(f, pal.full_rgb())))
    contact_sheet(items, "tools/preview/chars_portraits.png", scale=2, cols=4)

if __name__ == "__main__":
    preview_ow()
    preview_battle()
    preview_fx()
    preview_portraits()
    print("Previews generated in tools/preview/")
