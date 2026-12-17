# Stick orientation diagrams (stick_orientation.png, stick_orientation_buttons.png) from the
# panel template. Needs matplotlib, which the FreeCAD Python has. From a terminal:
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" -c "import sys; sys.argv=['x', \
#     'panel_template/panel_template.svg', 'stick_orientation.png', 'edge']; exec(open('stick_orientation.py').read())"
# The last argument is edge (sticks along the bottom edge) or buttons (sticks along the button rows).
import sys, re, math, xml.etree.ElementTree as ET
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Arc, FancyArrowPatch

svg, out, mode = sys.argv[-3], sys.argv[-2], sys.argv[-1]
CX = 371.35
P = lambda x, y: (float(x) - CX, -float(y))
ns = "{http://www.w3.org/2000/svg}"
root = ET.parse(svg).getroot()
g = {e.get("id"): e for e in root.iter(ns + "g")}
outline = [P(a, b) for a, b in re.findall(r"(-?[\d.]+),(-?[\d.]+)", g["outline"].find(ns + "path").get("d"))]
def circles(gid):
    labels = [t.text for t in g[gid].findall(ns + "text")]
    return {labels[i] if labels else f"{gid}{i}": (P(c.get("cx"), c.get("cy")), float(c.get("r")))
            for i, c in enumerate(g[gid].findall(ns + "circle"))}
sticks, buttons, bolts = circles("sticks"), circles("buttons"), circles("bolts")
trays = [[P(*xy.split(",")) for xy in pg.get("points").split()] for pg in g["coin_trays"].findall(ns + "polygon")]

def fit(sel):
    n = len(sel); mx = sum(p[0] for p in sel) / n; my = sum(p[1] for p in sel) / n
    k = sum((p[0] - mx) * (p[1] - my) for p in sel) / sum((p[0] - mx) ** 2 for p in sel)
    return math.degrees(math.atan(k))
selL = [p for p in outline if -330 < p[0] < -20 and p[1] < -295]
selR = [p for p in outline if 20 < p[0] < 330 and p[1] < -295]
EDGE = (abs(fit(selL)) + abs(fit(selR))) / 2
def rows(pl):
    return sum(fit([buttons[f"{pl}_{r}{i}"][0] for i in (1, 2, 3)]) for r in ("top", "bot")) / 2
ROWS = {"P1": rows("P1"), "P2": rows("P2")}
EDGE_TH = {"P1": -EDGE, "P2": EDGE}                       # CCW rotation of the stick, degrees
TH = EDGE_TH if mode == "edge" else ROWS
print("edge", EDGE, "rows", ROWS)

colors = {"top1": "#2bb34a", "top2": "#2f8fd8", "top3": "#f07a9a", "bot1": "#f5c400", "bot2": "#d8262a", "bot3": "#222222"}
fig, ax = plt.subplots(figsize=(17, 10.5))
ax.add_patch(Polygon(outline, closed=True, fc="#f4f4f0", ec="black", lw=1.5))
for t in trays:
    ax.add_patch(Polygon(t, closed=True, fc="#d9d9d9", ec="#888", lw=0.8))
for (x, y), r in bolts.values():
    ax.add_patch(Circle((x, y), 4, fc="#bbb", ec="#777", lw=0.6))
for name, ((x, y), r) in buttons.items():
    ax.add_patch(Circle((x, y), r, fc="#111", ec="none"))
    ax.add_patch(Circle((x, y), r * 0.78, fc=colors.get(name.split("_")[-1], "#9b6bd6"), ec="#555", lw=0.6))

def seg(sel):
    a = min(sel, key=lambda p: p[0]); b = max(sel, key=lambda p: p[0])
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#19a319", lw=4, alpha=0.8, solid_capstyle="round")
seg(selL); seg(selR)
ax.text(-175, -352, f"bottom edge: {EDGE:.1f}°", color="#138013", fontsize=12, rotation=-EDGE, ha="center", va="center", fontweight="bold")
ax.text(175, -352, f"bottom edge: {EDGE:.1f}°", color="#138013", fontsize=12, rotation=EDGE, ha="center", va="center", fontweight="bold")

if mode == "buttons":
    # the button rows, extended towards the stick
    for pl in ("P1", "P2"):
        for r in ("top", "bot"):
            pts = [buttons[f"{pl}_{r}{i}"][0] for i in (1, 2, 3)]
            a = math.radians(ROWS[pl]); d = (math.cos(a), math.sin(a))
            c = (sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3)
            ax.plot([c[0] - d[0] * 75, c[0] + d[0] * 75], [c[1] - d[1] * 75, c[1] + d[1] * 75], color="#e67e22", lw=1.3, ls="--")

def label_box(x, y, text, ec):
    ax.text(x, y, text, fontsize=10.5, ha="center", va="top", bbox=dict(fc="white", ec=ec, lw=1, boxstyle="round,pad=0.4"))

def stick(pl):
    (x, y), _ = sticks["stkL" if pl == "P1" else "stkR"]
    th = TH[pl]; a = math.radians(th)
    up = (-math.sin(a), math.cos(a)); rt = (math.cos(a), math.sin(a))
    def rect(ux, uy, rx, ry):
        return [(x + sx * 49 * rx + sy * 32.5 * ux, y + sx * 49 * ry + sy * 32.5 * uy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ax.add_patch(Polygon(rect(0, 1, 1, 0), closed=True, fill=False, ec="#999", ls="--", lw=1))
    ax.add_patch(Polygon(rect(*up, *rt), closed=True, fc="#c9b6ec", ec="#6a3fb5", lw=1.2, alpha=0.6))
    ax.add_patch(Circle((x, y), 30, fc="#3a1f63", ec="black", lw=0.8, alpha=0.85))
    side = 1 if th < 0 else -1          # the angle is drawn on this side of the vertical
    ax.plot([x, x], [y - 95, y + 95], color="#777", ls=":", lw=1.3)
    ax.text(x - side * 4, y + 88, "square to\nthe screen", color="#666", fontsize=8.5, ha="right" if side > 0 else "left", va="center")
    axis = "#19a319" if mode == "edge" else "#e67e22"
    ax.plot([x - rt[0] * 105, x + rt[0] * 105], [y - rt[1] * 105, y + rt[1] * 105], color=axis, ls="--", lw=1.2)
    L, lab = 60, 13
    for (dx, dy), t, c in ((up, "UP", "#c0392b"), ((-up[0], -up[1]), "DOWN", "#c0392b"),
                          (rt, "RIGHT", "#1f5fbf"), ((-rt[0], -rt[1]), "LEFT", "#1f5fbf")):
        ax.add_patch(FancyArrowPatch((x + dx * 32, y + dy * 32), (x + dx * L, y + dy * L), arrowstyle="-|>", mutation_scale=18, color=c, lw=2.2))
        ax.text(x + dx * (L + lab), y + dy * (L + lab), t, color=c, fontsize=10, fontweight="bold", ha="center", va="center")
    t0, t1 = sorted((90, 90 + th))
    ax.add_patch(Arc((x, y), 190, 190, theta1=t0, theta2=t1, color="black", lw=1.5))
    mid = math.radians((t0 + t1) / 2)
    ax.text(x + math.cos(mid) * 113, y + math.sin(mid) * 113, f"{abs(th):.1f}°", fontsize=12, fontweight="bold", ha="center", va="center",
            bbox=dict(fc="white", ec="black", lw=0.8, boxstyle="round,pad=0.25"))
    how = "clockwise" if th < 0 else "counter-clockwise"
    if mode == "edge":
        label_box(x, y - 128, f"{pl}: rotate {abs(th):.1f}° {how}\nUP points towards the middle of the panel", "#6a3fb5")
    else:
        # the edge option, for comparison, and the difference
        e = math.radians(EDGE_TH[pl]); eup = (-math.sin(e), math.cos(e))
        ax.plot([x + eup[0] * 32, x + eup[0] * 150], [y + eup[1] * 32, y + eup[1] * 150], color="#19a319", lw=2, ls="--")
        ax.text(x + eup[0] * 158, y + eup[1] * 158, "UP if aligned\nwith the edge", color="#138013", fontsize=8.5, ha="center", va="bottom")
        d0, d1 = sorted((90 + th, 90 + EDGE_TH[pl]))
        ax.add_patch(Arc((x, y), 270, 270, theta1=d0, theta2=d1, color="#e67e22", lw=2.2))
        m = math.radians((d0 + d1) / 2)
        diff = th - EDGE_TH[pl]
        more = "more" if abs(th) > abs(EDGE_TH[pl]) else "less"
        ax.text(x + math.cos(m) * 150, y + math.sin(m) * 150 - 2, f"{abs(diff):.1f}° {more}", fontsize=11, fontweight="bold",
                color="#b35900", ha="left" if math.cos(m) > 0 else "right", va="center",
                bbox=dict(fc="white", ec="#e67e22", lw=1, boxstyle="round,pad=0.25"))
        label_box(x, y - 128, f"{pl}: rotate {abs(th):.1f}° {how} (button rows)\n"
                              f"vs the bottom edge ({abs(EDGE_TH[pl]):.1f}°): {abs(diff):.1f}° {more}", "#e67e22")

stick("P1"); stick("P2")
ax.annotate("SCREEN", xy=(0, 12), xytext=(0, 30), ha="center", fontsize=12, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="black"))
if mode == "edge":
    title = f"Stick orientation: aligned with the bottom edge, same angle on both sides ({EDGE:.1f}°), mirrored"
    note = "Green dashed: rotated LEFT-RIGHT axis, parallel to the bottom edge."
else:
    title = f"Stick orientation: aligned with the button rows (P1 {abs(ROWS['P1']):.1f}°, P2 {abs(ROWS['P2']):.1f}°)"
    note = "Orange dashed: button rows and the rotated LEFT-RIGHT axis. Green dashed: where UP would point if aligned with the bottom edge."
ax.text(0, -395, "Top view, as the player sees the panel. Grey dashed: LS-32 plate today (square). Purple: plate rotated. " + note,
        ha="center", fontsize=9.5, color="#333", wrap=True)
ax.set_xlim(-385, 385); ax.set_ylim(-405, 45)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title(title, fontsize=15, fontweight="bold")
fig.savefig(out, dpi=120, bbox_inches="tight")
