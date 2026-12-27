import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars_beast as b
from chars_kit import contact_sheet, idx_to_rgba
its = []
for k in b.DRAW:
    fr, P = b.render_beast(k)
    for i, f in enumerate(fr):
        its.append((k + str(i), idx_to_rgba(f, P.full_rgb())))
contact_sheet(its, "tools/test/beasts.png", scale=2, cols=8)
print(len(its))
