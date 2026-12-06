# Top view + sections of the batten saddle (run after batten_saddle.py, with FreeCAD's python):
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "batten_saddle.py")).read().split("# ---------------- checks")[0])


def draw(ax, edges, xy=("x", "y"), **kw):
    for e in edges:
        pts = e.discretize(Deflection=0.02)
        ax.plot([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


def fill_section(ax, shape, normal, d, xy, **kw):
    for w in shape.slice(normal, d):
        pts = w.discretize(Deflection=0.02)
        ax.fill([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


WOOD = dict(fc="#d9c3a0", ec="#8a6d45", lw=0.8)
CHIP = dict(fc="#efe3c8", ec="#9c8862", lw=0.8, alpha=0.9)
PLA = dict(fc="#9aa7b4", ec="k", lw=1.0)

fig = plt.figure(figsize=(11, 9))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15])
a1, a2, a3 = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# 1) top view, with a batten in the 2nd pocket
draw(a1, body.slice(V(0, 0, 1), FLOOR_T + POCKET_H - CHAMF - 0.1), xy=("y", "x"), color="k", lw=1.1)
a1.add_patch(Rectangle((Y0 - 6, X0), LEN + 12, LEDGE_T, **dict(WOOD, alpha=0.35)))
ya, yb = POCKETS[1]
a1.add_patch(Rectangle((ya + BATTEN_CLR / 2, X0 + BACK_W), BATTEN_T, 40, **CHIP))
for i, (a, b) in enumerate(POCKETS):
    a1.text((a + b) / 2, X1 + 3, "%d" % (i + 1), ha="center", fontsize=10, color="tab:red")
a1.text((ya + yb) / 2, X0 + BACK_W + 32, "batten", ha="center", fontsize=9)
a1.text(Y1 + 8, X0 + LEDGE_T / 2, "plywood ledge\n%.0f mm" % LEDGE_T, va="center", fontsize=9)
a1.annotate("", (POCKETS[0][0], X1 + 8), (POCKETS[1][0], X1 + 8), arrowprops=dict(arrowstyle="<->", lw=0.7))
a1.text((POCKETS[0][0] + POCKETS[1][0]) / 2, X1 + 9.5, "step %.1f" % (SLOT_W + RIB_W), ha="center", fontsize=9)
a1.text(0, X0 - 7, "wall side", ha="center", fontsize=9, color="0.4")
a1.text(Y1 - 10, X1 + 30, "middle of the cabinet  ↑", ha="center", fontsize=9, color="0.4")
a1.set_title("Module, top view: %d pockets %.1f wide, ribs %.0f mm; open at the right end, where the next module's rib closes it\n(the end module has one more rib there; batten shown in pocket 2)" % (N_POCKETS, SLOT_W, RIB_W), fontsize=10)
a1.set_aspect("equal"); a1.axis("off")

# 2) section across the ledge, through the middle of a pocket (batten in place)
yc = (ya + yb) / 2
a2.add_patch(Rectangle((X0 + LEDGE_CLR, -SKIRT_H - 15), LEDGE_T, SKIRT_H + 15, **WOOD))
a2.add_patch(Rectangle((X0 + BACK_W, FLOOR_T), 45, 70, **CHIP))
fill_section(a2, body, V(0, 1, 0), yc, ("x", "z"), **PLA)
a2.text(X0 + LEDGE_CLR + LEDGE_T / 2, -SKIRT_H - 8, "ledge", ha="center", fontsize=9)
a2.text(X0 + BACK_W + 25, 45, "batten\n70 tall", ha="center", fontsize=9)
a2.set_xlim(X0 - 8, X0 + 50); a2.set_ylim(-SKIRT_H - 17, 80)
a2.set_title("Section across, through a pocket", fontsize=10)
a2.set_aspect("equal"); a2.axis("off")

# 3) section along the ledge, through the middle of the ledge top
xs = X0 + LEDGE_CLR + LEDGE_T / 2
a3.add_patch(Rectangle((Y0 - 5, -SKIRT_H - 15), LEN + 10, SKIRT_H + 15, **dict(WOOD, alpha=0.5)))
fill_section(a3, body, V(1, 0, 0), xs, ("y", "z"), **PLA)
a3.add_patch(Rectangle((ya + BATTEN_CLR / 2, FLOOR_T), BATTEN_T, 70, **CHIP))
a3.set_title("Section along the middle of the ledge: countersunk screw holes in pockets 1 and 3", fontsize=10)
a3.set_aspect("equal"); a3.axis("off")

plt.tight_layout()
plt.savefig(os.path.join(HERE, "..", "imgs", "sections.png"), dpi=110)
print("wrote sections.png")
