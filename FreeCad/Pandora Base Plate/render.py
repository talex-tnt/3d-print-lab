# Plan view + section of the base plate (run after base_plate.py, with FreeCAD's python):
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "base_plate.py")).read().split("# ---------------- checks")[0])


def draw(ax, edges, xy=("x", "y"), **kw):
    for e in edges:
        pts = e.discretize(Deflection=0.02)
        ax.plot([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 9.5), gridspec_kw={"height_ratios": [3.2, 1]})

# top view: outline near the top, nut traps (dashed) near the bottom
draw(a1, plate.slice(V(0, 0, 1), PLATE_T - 0.2), color="k", lw=1.2)
draw(a1, plate.slice(V(0, 0, 1), 1.0), color="tab:blue", lw=0.8, ls="--")
(x0, y0), (x1, y1) = HOLES
a1.plot([x0, x1], [y0, y1], color="tab:red", lw=0.6, ls=":")
a1.add_patch(plt.Rectangle((x0, y1), HOLES_X, HOLES_Y, fill=False, ec="tab:red", lw=0.6, ls=":"))
a1.text(0, PLATE_D / 2 + 4, "%.0f mm" % PLATE_W, ha="center")
a1.text(PLATE_W / 2 + 4, 0, "%.0f mm" % PLATE_D, va="center", rotation=90)
a1.text(0, y0 + 2, "%.0f" % HOLES_X, ha="center", color="tab:red", fontsize=9)
a1.text(x1 - 2, 0, "%.0f" % HOLES_Y, ha="right", va="center", color="tab:red", fontsize=9)
a1.text(0, -PLATE_D / 2 - 8, "FRONT (Pandora connectors)", ha="center")
a1.set_title("Top view (dashed blue: hex nut traps underneath)")
a1.set_aspect("equal"); a1.axis("off")

# section through the front-right screw, along X
draw(a2, plate.slice(V(0, 1, 0), y1), xy=("x", "z"), color="k", lw=1.2)
a2.set_xlim(x1 - 22, PLATE_W / 2 + 2); a2.set_aspect("equal")
a2.set_title("Section through the front-right screw: Ø%.1f hole, M3 nut trap %.1f deep, plate %.0f mm"
             % (HOLE_D, NUT_H, PLATE_T), fontsize=10)
a2.axis("off")

plt.tight_layout()
plt.savefig(os.path.join(HERE, "sections.png"), dpi=110)
print("wrote sections.png")
