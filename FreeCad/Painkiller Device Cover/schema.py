# Dimensioned drawing of the cover, to check the measurements (labels in Italian).
# Outlines are cut from the model itself; the numbers come from the parameters in device_cover.py.
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" schema.py
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "device_cover.py")).read().split("# ---------------- checks")[0])
V = App.Vector

MEAS, EST, DER = "#1a7f37", "#d9480f", "#666666"     # measured / estimated / derived or design choice
FILL = "#cfe0f7"


def draw_section(ax, wires, proj):
    polys = []
    for w in wires:
        p = np.array([proj(v) for v in w.discretize(600)])
        polys.append((abs(Part.Face(w).Area) if w.isClosed() else 0, p))
    polys.sort(key=lambda t: -t[0])
    drawn = []
    for _, p in polys:
        hole = any(Path(q).contains_point(p[len(p) // 3]) for q in drawn)
        ax.fill(p[:, 0], p[:, 1], color="white" if hole else FILL, ec="k", lw=0.9, zorder=2 if hole else 1)
        drawn.append(p)


def hdim(ax, x1, x2, y1, y2, yl, text, col, fs=8.5, tdy=0.6):
    """Horizontal dimension between points (x1, y1) and (x2, y2), line at height yl."""
    for x, y in ((x1, y1), (x2, y2)):
        ax.plot([x, x], [y, yl + (0.8 if yl > y else -0.8)], color=col, lw=0.6)
    ax.annotate("", xy=(x1, yl), xytext=(x2, yl), arrowprops=dict(arrowstyle="<|-|>", color=col, lw=0.8,
                                                                   shrinkA=0, shrinkB=0, mutation_scale=7))
    ax.text((x1 + x2) / 2, yl + tdy, text, color=col, ha="center", va="bottom" if tdy >= 0 else "top",
            fontsize=fs, weight="bold", bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85))


def vdim(ax, y1, y2, x1, x2, xl, text, col, fs=8.5, left=False):
    """Vertical dimension between points (x1, y1) and (x2, y2), line at xl."""
    for x, y in ((x1, y1), (x2, y2)):
        ax.plot([x, xl + (0.8 if xl > x else -0.8)], [y, y], color=col, lw=0.6)
    ax.annotate("", xy=(xl, y1), xytext=(xl, y2), arrowprops=dict(arrowstyle="<|-|>", color=col, lw=0.8,
                                                                   shrinkA=0, shrinkB=0, mutation_scale=7))
    ax.text(xl + (-0.6 if left else 0.6), (y1 + y2) / 2, text, color=col, ha="right" if left else "left",
            va="center", fontsize=fs, weight="bold", bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85))


def note(ax, xy, xyt, text, col, fs=8.5, ha="left"):
    ax.annotate(text, xy=xy, xytext=xyt, color=col, fontsize=fs, weight="bold", ha=ha, va="center",
                arrowprops=dict(arrowstyle="-|>", color=col, lw=0.7, mutation_scale=7),
                bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85))


def ell(ax, axes, ls, col, lw=0.8):
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(axes[0] / 2 * np.cos(t), axes[1] / 2 * np.sin(t), ls, color=col, lw=lw)


fig = plt.figure(figsize=(23.4, 16.5))       # A2-ish, readable when zoomed on a phone too
fig.suptitle("Cover Painkiller allungata - schema quote (mm)", fontsize=17, weight="bold", y=0.985)

# ======================= 1. vista frontale (lato tasti) =======================
ax = fig.add_axes([0.03, 0.40, 0.60, 0.56])
# outline (from the walls), then the slots and the button openings (from their cutters)
_p = end_profile(OUT_W, Z_TOP, ARCH_R, SHOULDER_R, 0, Z_BED)
outline = max(body.slice(V(0, 0, 1), _p["zc"] - 0.5), key=lambda w: abs(Part.Face(w).Area))
op = np.array([(v.x, v.y) for v in outline.discretize(800)])
ax.fill(op[:, 0], op[:, 1], color="#cfe0f5", ec="k", lw=1.0, zorder=1)
for c in slots + open_cut:
    for w in c.slice(V(0, 0, 1), Z_HI - 0.5):
        p = np.array([(v.x, v.y) for v in w.discretize(300)])
        ax.fill(p[:, 0], p[:, 1], color="white", ec="k", lw=0.9, zorder=3)
ell(ax, DOME_BASE, "--", EST)
xL, xR, yT, yB = -OUT_L / 2, OUT_L / 2, OUT_W / 2, -OUT_W / 2
# overall sizes
hdim(ax, xL, xR, yT, yT, yT + 9, "%.1f  cover originale" % OUT_L, MEAS, fs=10)
hdim(ax, xL, HOOD_END, yB, yB, yB - 17, "%.1f  totale con l'allungamento" % (HOOD_END + OUT_L / 2), EST, fs=10, tdy=-0.6)
hdim(ax, xR, HOOD_END, yB, yB, yB - 9, "+%.1f" % (HOOD_END - xR), EST, tdy=-0.6)
vdim(ax, yB, yT, xL, xL, xL - 15, "%.1f" % OUT_W, MEAS, fs=10, left=True)
# short end (antenna side): straight part and opening in the wall
vdim(ax, -END_FLAT / 2, END_FLAT / 2, xL, xL, xL - 7, "%.1f\ntratto\ndritto" % END_FLAT, MEAS, left=True)
ax.plot([xL + WALL / 2] * 2, [-END_GAP / 2, END_GAP / 2], color=MEAS, lw=3, alpha=0.5)
vdim(ax, -END_GAP / 2, END_GAP / 2, xL + WALL, xL + WALL, xL + 2.5, "%.1f\napertura\nnella\nparete" % END_GAP, MEAS, fs=8)
note(ax, (xL + OUT_R * 0.3, yT - OUT_R * 0.3), (xL - 12, yT + 4), "R %.1f\n(da 53.9 e 43.0)" % OUT_R, DER, ha="right")
# slots (top side)
ys = yT - 0.9
hdim(ax, xL, -SLOT_X - SLOT_L / 2, yT, ys, yT + 3, "%.1f" % ((OUT_L - SLOT_OUT) / 2), MEAS)
hdim(ax, -SLOT_X - SLOT_L / 2, -SLOT_X + SLOT_L / 2, ys, ys, yT + 3, "%.1f" % (SLOT_L + 1e-6), MEAS)
hdim(ax, -SLOT_X + SLOT_L / 2, SLOT_X - SLOT_L / 2, ys, ys, yT + 3, "%.1f tra le feritoie" % SLOT_INN, MEAS)
hdim(ax, -SLOT_X - SLOT_L / 2, SLOT_X + SLOT_L / 2, ys, ys, yT + 6, "%.1f esterno feritoie" % SLOT_OUT, MEAS)
vdim(ax, yT - 0.9 - SLOT_D, yT, SLOT_X, SLOT_X, SLOT_X + SLOT_L / 2 + 3, "%.1f" % SLOT_D, EST)
# button area
hdim(ax, -OPEN[0] / 2, OPEN[0] / 2, 0, 0, -OPEN[1] / 2 - 2.5, "apertura %.0f" % OPEN[0], EST, tdy=-0.6)
vdim(ax, -OPEN[1] / 2, OPEN[1] / 2, -OPEN[0] / 2 + 9, -OPEN[0] / 2 + 9, -OPEN[0] / 2 + 3, "%.0f" % OPEN[1], EST)
hdim(ax, -RING_OUT[0] / 2, RING_OUT[0] / 2, 0, 0, 1.0, "anello %.1f" % RING_OUT[0], MEAS)
vdim(ax, -RING_OUT[1] / 2, RING_OUT[1] / 2, 0, 0, RING_OUT[0] / 2 + 1.5, "%.1f" % RING_OUT[1], EST)
note(ax, (RING_IN[0] / 2 * 0.7, -RING_IN[1] / 2 * 0.7), (6, -OPEN[1] / 2 + 3), "bordo anello %.1f" % RING_BAND, EST)
hdim(ax, -BRIDGE_W / 2, BRIDGE_W / 2, OPEN[1] / 2, OPEN[1] / 2, OPEN[1] / 2 + 2.5, "%.0f" % BRIDGE_W, EST)
hdim(ax, -DOME_BASE[0] / 2, DOME_BASE[0] / 2, 0, 0, -DOME_BASE[1] / 2 - 1.5, "cupola alla base %.1f" % DOME_BASE[0], EST, tdy=-0.6)
vdim(ax, -DOME_BASE[1] / 2, DOME_BASE[1] / 2, DOME_BASE[0] / 2, DOME_BASE[0] / 2, DOME_BASE[0] / 2 + 2, "%.1f" % DOME_BASE[1], EST)
note(ax, (DOME_BASE[0] / 2 * 0.71, DOME_BASE[1] / 2 * 0.71), (27, 22),
     "ellisse rialzata %.1f: profilo convesso,\nnetto alla base, arrotondato in cima" % DOME_H, EST)
note(ax, (-OUT_L / 2 + 1.0, OUT_W / 2 - 1.0), (-OUT_L / 2 - 14, OUT_W / 2 + 11), "faccia ad arco R %.0f,\nspalle R %.1f" % (ARCH_R, SHOULDER_R), EST, ha="right")
# extension
note(ax, (HOOD_END - EXT_PLAN_R * 0.3, yT - EXT_PLAN_R * 0.3), (HOOD_END + 3, yT + 5), "R %.0f" % EXT_PLAN_R, DER)
ax.plot([HOOD_END] * 2, [-STOP_W / 2, STOP_W / 2], color=EST, lw=4, alpha=0.6)
note(ax, (HOOD_END, 0), (HOOD_END + 3, 9), "battuta: apertura\nspina USB-C %.1f\n(adattatore %.1f)" % (STOP_W, ADP_W), EST)
ax.text(xR + 1, -4, "allungamento\n(pieno)", fontsize=9, color=DER)
ax.set_title("Vista dal lato dei tasti", fontsize=13, loc="left")
ax.set_aspect("equal"); ax.set_xlim(xL - 30, HOOD_END + 18); ax.set_ylim(yB - 23, yT + 14); ax.axis("off")

# ======================= 2. sezione longitudinale (al centro) =======================
ax = fig.add_axes([0.03, 0.06, 0.60, 0.33])
draw_section(ax, cover.slice(V(0, 1, 0), 0.0), lambda v: (v.x, v.z))
adp_x0 = DEV_L / 2
ax.add_patch(plt.Rectangle((adp_x0, ADP_TOP - ADP_T), ADP_OUT, ADP_T, fc="#bbbbbb", ec="#777", ls="--", alpha=0.6))
ax.text(adp_x0 + ADP_OUT / 2, ADP_TOP - ADP_T / 2, "adattatore\n%.1f x %.1f" % (ADP_OUT, ADP_T), ha="center",
        va="center", fontsize=8, color="#444")
ax.add_patch(plt.Rectangle((-DEV_L / 2, -9), DEV_L, 9, fc="#eeeeee", ec="#aaa", ls=":"))
ax.text(-10, -5, "dispositivo", fontsize=9, color="#888", ha="center")
vdim(ax, 0, Z_TOP, -30, -30, -26, "piastra %.1f" % PLATE, EST)
vdim(ax, Z_BED, Z_TOP, -OUT_L / 2 + 8, -OUT_L / 2 + 8, -OUT_L / 2 - 4, "%.1f\nal centro" % COVER_H, MEAS, left=True)
vdim(ax, Z_BED, Z_TOP + DOME_H, -BRIDGE_W / 2, -BRIDGE_W / 2, -OUT_L / 2 - 14,
     "%.1f\ncon\ncupola\n(orig. %.1f)" % (TOTAL_H - DOME_LOWER, TOTAL_H), EST, left=True)
vdim(ax, HOOD_CEIL, floor_top, HOOD_END - 6, HOOD_END - 6, HOOD_END + 3, "tunnel %.1f" % (HOOD_CEIL - floor_top), EST)
vdim(ax, Z_BED - EXT_BELOW, floor_top, HOOD_END - 6, HOOD_END - 6, HOOD_END + 3, "fondo %.1f" % (floor_top - Z_BED + EXT_BELOW), DER)
vdim(ax, Z_BED - EXT_BELOW, Z_BED, OUT_L / 2 + EXT_BLEND + 2, OUT_L / 2 + EXT_BLEND + 2, OUT_L / 2 + 2,
     "%.1f sotto\nle pareti" % EXT_BELOW, EST, left=True)
vdim(ax, HOOD_CEIL, Z_TOP, HOOD_END - 3, HOOD_END - 3, HOOD_END + 3, "%.1f" % (Z_TOP - HOOD_CEIL), DER)
vdim(ax, ADP_TOP, 0, DEV_L / 2 + 2, DEV_L / 2 + 2, DEV_L / 2 - 3, "%.1f" % -ADP_TOP, EST, left=True)
ax.set_title("Sezione lungo il centro: il tunnel dell'adattatore (al centro si taglia nell'apertura dei tasti)", fontsize=13, loc="left")
ax.set_aspect("equal"); ax.set_xlim(-OUT_L / 2 - 30, HOOD_END + 18); ax.set_ylim(Z_BED - EXT_BELOW - 3, Z_TOP + DOME_H + 3)
ax.axis("off")

# ======================= 3. sezione trasversale sulle feritoie =======================
ax = fig.add_axes([0.66, 0.53, 0.32, 0.40])
draw_section(ax, cover.slice(V(1, 0, 0), SLOT_X), lambda v: (v.y, v.z))
yo = OUT_W / 2
hdim(ax, -yo, yo, Z_TOP, Z_TOP, Z_TOP + 9, "%.1f" % OUT_W, MEAS)
hdim(ax, -IN_W / 2, IN_W / 2, Z_BED + LIP_T, Z_BED + LIP_T, Z_BED - 3, "interno %.1f" % IN_W, DER, tdy=-0.6)
hdim(ax, yo - WALL, yo, Z_BED + 4, Z_BED + 4, Z_BED + 6, "parete %.1f" % WALL, MEAS)
vdim(ax, Z_BED, Z_BED + LIP_T, yo - WALL, yo - WALL, yo + 2, "dentino %.1f" % LIP_T, MEAS)
note(ax, (yo - WALL - TAB_LIP_IN, Z_BED + LIP_T), (yo - 24, Z_BED + 3.5),
     "aletta: sporge %.1f verso l'interno\n(originale ~%.1f, allungata)" % (TAB_LIP_IN, LIP_IN), EST)
y_in = -IN_W / 2
vdim(ax, Z_BED + LIP_T, _p["zc"], -yo + WALL, -yo + WALL, -yo + 5, "%.1f" % (_p["zc"] - Z_BED - LIP_T), DER)
z_edge = _p["zc"]
vdim(ax, Z_BED, z_edge, -yo, -yo, -yo - 3, "%.1f\nparete\ndritta" % (z_edge - Z_BED), EST, left=True)
vdim(ax, Z_BED, Z_TOP, 0, 0, -yo - 10, "%.1f\nal centro" % COVER_H, MEAS, left=True)
vdim(ax, z_edge, Z_TOP, -yo + 0.3, -8, yo + 4, "arco R %.0f + spalle R %.1f:\nscende %.1f fino alla parete" % (ARCH_R, SHOULDER_R, Z_TOP - z_edge), EST)
ax.set_title("Sezione di traverso, sulle feritoie", fontsize=13, loc="left")
ax.set_aspect("equal"); ax.set_xlim(-yo - 18, yo + 14); ax.set_ylim(Z_BED - 6, Z_TOP + DOME_H + 6); ax.axis("off")

# ======================= 4. sezione trasversale dell'allungamento =======================
ax = fig.add_axes([0.66, 0.10, 0.32, 0.40])
xs = HOOD_END - 8.0
draw_section(ax, cover.slice(V(1, 0, 0), xs), lambda v: (v.y, v.z))
ax.add_patch(plt.Rectangle((ADP_Y - ADP_W / 2, ADP_TOP - ADP_T), ADP_W, ADP_T, fc="#bbbbbb", ec="#777", ls="--", alpha=0.6))
hdim(ax, -HOOD_IN_W / 2, HOOD_IN_W / 2, floor_top, floor_top, Z_BED - EXT_BELOW - 3, "tunnel %.1f (adattatore %.1f)" % (HOOD_IN_W, ADP_W),
     EST, tdy=-0.6)
vdim(ax, floor_top, HOOD_CEIL, HOOD_IN_W / 2, HOOD_IN_W / 2, HOOD_IN_W / 2 + 3, "%.1f (adatt. %.1f)" % (HOOD_CEIL - floor_top, ADP_T), EST)
note(ax, (-yo * 0.5, Z_BED - EXT_BELOW + 0.6), (-yo - 1, Z_BED - EXT_BELOW - 7.5),
     "sotto: stesso arco e spalle della faccia,\nspecchiati (%.1f sotto le pareti)" % EXT_BELOW, DER, ha="left")
ax.set_title("Sezione di traverso dell'allungamento", fontsize=13, loc="left")
ax.set_aspect("equal"); ax.set_xlim(-yo - 14, yo + 14); ax.set_ylim(Z_BED - EXT_BELOW - 9, Z_TOP + 6); ax.axis("off")

# legend
fig.text(0.03, 0.025, "VERDE = misurato da te col calibro (foto in new/)     ARANCIONE = stimato da me dalle foto, da verificare"
         "     GRIGIO = ricavato dalle altre misure o scelta di progetto", fontsize=12, weight="bold")
fig.text(0.03, 0.008, "Altezze: Z = 0 e' la faccia del dispositivo coi tasti. Le sezioni sono tagliate dal modello 3D vero.",
         fontsize=10, color="#555")
plt.savefig(os.path.join(HERE, "schema.png"), dpi=110)
plt.savefig(os.path.join(HERE, "schema.pdf"))
print("schema written")
