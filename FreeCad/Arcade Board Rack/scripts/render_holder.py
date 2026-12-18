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
fig, axs = plt.subplots(1, 4, figsize=(17, 6.8), gridspec_kw={"width_ratios": [1.15, 1, 1, 0.9]})

# 1) side view (section through the channel centre): batten, strip, holder, board end, floor
a = axs[0]
h, seat, ow, ye, q = PARTS["cps1"]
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
a.set_title("Side view, CPS1 holder\n(section through one of its two tongues)", fontsize=10)
a.set_aspect("equal"); a.axis("off")

# 2) and 3) seen from above: the three holders, with the strip and the board end
for a, names in ((axs[1], ["s12"]), (axs[2], ["cps1", "cps1_short"])):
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
    a.add_patch(Rectangle((-80, -19.5), 260, 19.5, **CHIP))
    a.set_xlim(-60, 60 if len(names) == 1 else 170); a.set_ylim(-22, 110)
    a.set_aspect("equal"); a.axis("off")
axs[1].set_title("From above: System 12 holder\n(tongues in two neighbouring docks)", fontsize=10)
axs[2].set_title("From above: CPS1 holder and the short one (4 mm closer)\n(tongues 50 mm apart, one dock free between)", fontsize=10)

# 4) s12_io seen from the board: section through the stop plate, with the case opening (dashed)
a = axs[3]
h, seat, ow, ye, q = PARTS["s12_io"]
fill_section(a, h, V(0, 1, 0), ye - STOP_T / 2, ("x", "z"), **HOLD)
for h0, h1, t0, t1 in IO_BANDS:
    a.add_patch(Rectangle((CASE_T / 2 - t1, Z_FLOOR + h0), t1 - t0, h1 - h0, fc="none", ec="#1f5f7a", lw=1, ls="--"))
a.add_patch(Rectangle((-CASE_T / 2, Z_FLOOR), CASE_T, 224.5, fc="none", ec="#7fa9b8", lw=0.8))
for z in (Z_BOT, Z_TOP):
    a.text(ow / 2 + 3, z, "%.0f" % (z - Z_FLOOR), va="center", fontsize=8)
a.text(CASE_T / 2 - 2, Z_FLOOR + 214, "case\ntop face", ha="right", va="top", fontsize=8)
a.text(0, Z_FLOOR + 3, "floor", ha="center", va="bottom", fontsize=8)
a.set_xlim(-45, 50); a.set_ylim(Z_FLOOR - 5, Z_TOP + 12)
a.set_title("System 12 connector end (s12_io), from the board:\nslot for VGA, RCA, USB, open on top", fontsize=10)
a.set_aspect("equal"); a.axis("off")

plt.tight_layout()
plt.savefig(os.path.join(HERE, "..", "imgs", "holder_sections.png"), dpi=110)
print("wrote holder_sections.png")
