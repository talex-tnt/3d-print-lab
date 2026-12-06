# Front view + sections of the dock strip (run after dock_strip.py, with FreeCAD's python):
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render_dock.py
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "dock_strip.py")).read().split("# ---------------- checks")[0])


def draw(ax, edges, xy=("x", "y"), **kw):
    for e in edges:
        pts = e.discretize(Deflection=0.02)
        ax.plot([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


def fill_section(ax, shape, normal, d, xy, **kw):
    for w in shape.slice(normal, d):
        pts = w.discretize(Deflection=0.02)
        ax.fill([getattr(p, xy[0]) for p in pts], [getattr(p, xy[1]) for p in pts], **kw)


CHIP = dict(fc="#efe3c8", ec="#9c8862", lw=0.8)
PLA = dict(fc="#9aa7b4", ec="k", lw=1.0)
HOLD = dict(fc="#e39a4f", ec="#8a4d12", lw=0.8, alpha=0.9)

body, centres, L = STRIPS[max(SIZES)]
fig = plt.figure(figsize=(11, 8.5))
gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], width_ratios=[2.2, 1])
a1, a2, a3 = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# 1) front view (from the boards), on the batten, with a holder tongue in dock 2
a1.add_patch(Rectangle((-L / 2 - 25, -5), L + 50, 70, **CHIP))
draw(a1, body.slice(V(0, 1, 0), T - 0.05), xy=("x", "z"), color="k", lw=1.0)
draw(a1, body.slice(V(0, 1, 0), BACK_T + 0.3), xy=("x", "z"), color="tab:blue", lw=0.6, ls="--")
cx = centres[1]
a1.add_patch(Rectangle((cx - DT_NECK / 2 + TONGUE_CLR, FLOOR_T), DT_NECK - 2 * TONGUE_CLR, STRIP_H - FLOOR_T, **HOLD))
a1.add_patch(Rectangle((cx - 18, -60), 36, 60 + FLOOR_T, **dict(HOLD, alpha=0.45)))
a1.text(cx, -35, "board holder\n(printed for\neach board)", ha="center", fontsize=8.5)
for i, c in enumerate(centres):
    a1.text(c, STRIP_H + 3, "%d" % (i + 1), ha="center", color="tab:red", fontsize=10)
a1.annotate("", (centres[3], STRIP_H + 9), (centres[4], STRIP_H + 9), arrowprops=dict(arrowstyle="<->", lw=0.7))
a1.text((centres[3] + centres[4]) / 2, STRIP_H + 11, "%.0f" % PITCH, ha="center", fontsize=9)
a1.text(L / 2 + 6, 60, "batten 19.5 x 70", fontsize=9, color="#7a6640")
a1.set_title("Front view on the batten (dashed: undercut of the dovetails and the screw countersinks)")
a1.set_xlim(-L / 2 - 28, L / 2 + 45); a1.set_ylim(-62, STRIP_H + 16)
a1.set_aspect("equal"); a1.axis("off")

# 2) horizontal section through two docks, with a tongue in one
a2.add_patch(Rectangle((-L / 2 - 5, -19.5), L / 2 + 10, 19.5, **CHIP))
fill_section(a2, body, V(0, 0, 1), STRIP_H / 2 + 5, ("x", "y"), **PLA)
tp = tongue_profile(cx)
pts = tp.discretize(Number=20)
a2.fill([p.x for p in pts], [p.y for p in pts], **HOLD)
a2.add_patch(Rectangle((cx - 18, T), 36, 8, **HOLD))
a2.text(cx, T + 10, "holder", ha="center", fontsize=9)
a2.text(-L / 2 + 2, -12, "batten", fontsize=9, color="#7a6640")
a2.set_xlim(-L / 2 - 3, centres[2] + 15); a2.set_ylim(-21, T + 15)
a2.set_title("Seen from above: dovetail %.0f / %.0f, %.0f deep, %.1f play per face"
             % (DT_NECK, DT_BASE, DT_DEPTH, TONGUE_CLR), fontsize=10)
a2.set_aspect("equal"); a2.axis("off")

# 3) vertical section through a dock centre
a3.add_patch(Rectangle((-19.5, -5), 19.5, 70, **CHIP))
fill_section(a3, body, V(1, 0, 0), centres[0], ("y", "z"), **PLA)
a3.add_patch(Rectangle((BACK_T + TONGUE_CLR, FLOOR_T), DT_DEPTH - TONGUE_CLR, STRIP_H - FLOOR_T, **HOLD))
a3.add_patch(Rectangle((T, -40), 10, 40 + STRIP_H, **dict(HOLD, alpha=0.45)))
a3.plot([-14, BACK_T], [SCREW_Z, SCREW_Z], color="0.25", lw=3)
a3.text(-10, SCREW_Z + 4, "screw\n4 x 16", fontsize=8.5, ha="center")
a3.set_xlim(-22, T + 14); a3.set_ylim(-42, 68)
a3.set_title("Section through a dock", fontsize=10)
a3.set_aspect("equal"); a3.axis("off")

plt.tight_layout()
plt.savefig(os.path.join(HERE, "..", "imgs", "dock_sections.png"), dpi=110)
print("wrote dock_sections.png")
