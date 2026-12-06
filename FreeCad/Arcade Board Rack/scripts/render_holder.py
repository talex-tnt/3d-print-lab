# Views of the board holders, hanging in a dock strip on the batten (run after board_holder.py,
# with FreeCAD's python):
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render_holder.py
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "board_holder.py")).read().split("# ---------------- checks")[0])
strip6 = strip(6)[0]


def fill_section(ax, shape, normal, d, xy, **kw):
    for w in shape.slice(normal, d):
        pts = w.discretize(Deflection=0.02)
        ax.fill([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


def draw(ax, edges, xy, **kw):
    for e in edges:
        pts = e.discretize(Deflection=0.02)
        ax.plot([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


CHIP = dict(fc="#efe3c8", ec="#9c8862", lw=0.8)
WOOD = dict(fc="#d9c3a0", ec="#8a6d45", lw=0.8)
PLA = dict(fc="#9aa7b4", ec="k", lw=0.9)
HOLD = dict(fc="#e39a4f", ec="#8a4d12", lw=0.9)
BOARD = dict(fc="#cfe6ee", ec="#7fa9b8", lw=0.8, alpha=0.8)

z_floor = Z_BOT - FLOOR_GAP
z_batten = -STRIP_UP
fig, axs = plt.subplots(1, 3, figsize=(13, 6.8), gridspec_kw={"width_ratios": [1.15, 1, 1]})

# 1) side view (section through the channel centre): batten, strip, holder, board end, floor
a = axs[0]
h, seat, ow, ye, q = PARTS["cps1_tail"]
a.add_patch(Rectangle((-30, z_floor - 6), 120, 6, **WOOD))
a.add_patch(Rectangle((-19.5, z_batten), 19.5, 70, **CHIP))
fill_section(a, strip6, V(1, 0, 0), strip(6)[1][2], ("y", "z"), **PLA)
fill_section(a, h, V(1, 0, 0), TWO_WIDE[0], ("y", "z"), **HOLD)
a.add_patch(Rectangle((ye, z_floor), 40, 220, **BOARD))
a.text(-9.7, z_batten + 40, "batten", rotation=90, ha="center", va="center", fontsize=9)
a.text(ye + 20, z_floor + 120, "CPS1\n(end)", ha="center", fontsize=9)
a.text(-25, z_floor - 4, "floor", fontsize=8.5)
a.annotate("", (-25, z_floor), (-25, z_batten - SADDLE_FLOOR), arrowprops=dict(arrowstyle="<->", lw=0.7))
a.text(-27, (z_floor + z_batten) / 2, "ledge\n%.0f" % LEDGE_H, ha="right", va="center", fontsize=8.5)
a.set_xlim(-45, 80); a.set_ylim(z_floor - 8, Z_TOP + 30)
a.set_title("Side view, CPS1 tail holder\n(section through one of its two tongues)", fontsize=10)
a.set_aspect("equal"); a.axis("off")

# 2) and 3) seen from above: the three holders, with the strip and the board end
for a, names in ((axs[1], ["s12"]), (axs[2], ["cps1_head", "cps1_tail"])):
    for k, name in enumerate(names):
        h, seat, ow, ye, q = PARTS[name]
        dx = k * (ow + 25)
        sh = h.copy(); sh.translate(V(dx, 0, 0))
        fill_section(a, sh, V(0, 0, 1), STRIP_H - 10, ("x", "y"), **HOLD)
        t = seat - 2 * FELT - PLAY
        a.add_patch(Rectangle((dx - t / 2, ye), t, 45, **BOARD))
        a.text(dx, ye + GRIP + 6, "%s\nseat %.0f" % (name, seat), ha="center", fontsize=8.5)
        tg = [o for n_, t_, g_, o, q_ in HOLDERS if n_ == name][0]
        st = strip6.copy(); st.translate(V(dx + (PITCH / 2 if abs(tg[0]) == PITCH else 0), 0, 0))   # docks under both tongues
        fill_section(a, st, V(0, 0, 1), STRIP_H - 10, ("x", "y"), **dict(PLA, alpha=0.5 if k else 1))
    a.add_patch(Rectangle((-80, -19.5), 220, 19.5, **CHIP))
    a.set_xlim(-60, 60 if len(names) == 1 else 150); a.set_ylim(-22, 110)
    a.set_aspect("equal"); a.axis("off")
axs[1].set_title("From above: System 12 holder\n(tongues in two neighbouring docks)", fontsize=10)
axs[2].set_title("From above: CPS1 head and tail holders\n(tongues 50 mm apart, one dock free between)", fontsize=10)

plt.tight_layout()
plt.savefig(os.path.join(HERE, "..", "imgs", "holder_sections.png"), dpi=110)
print("wrote holder_sections.png")
