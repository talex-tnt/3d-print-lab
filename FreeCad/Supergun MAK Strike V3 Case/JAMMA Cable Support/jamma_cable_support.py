# Add-on support for the JAMMA cable of the MAK Strike V3 supergun case, for a case that is
# already printed. The male JAMMA connector of the cable is heavy and, held only by the female
# connector on the MAK board, tilts down. The support is one piece: a shelf along the whole
# cable bay that fills the gap (~7 mm, measured) between the bottom cover of the bay and the
# underside of the cable connector.
#
# At each end it hooks into the window of the case next to that end of the female connector: the
# opening between the top of the low wall (board / cable bay) and the MAK Belt above it. There a
# lip drops behind the wall and a riser stands on the bottom cover.
#
# Fitting it, before plugging in the cable: slide it into the bay from the open side, a little
# raised, and push it towards the board so both lips pass over the wall, then lower it. The lips
# drop behind the wall and the shelf rests on the bottom cover. The gap left under the belt
# (LIFT) is what lets the lips pass.
#
# FreeCAD script: edit the parameters below and run it again
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_cable_support.py
# It reads the case model (../_Supergun MAK Strike V3 Case.FCStd) to check that the support
# does not collide with it, and writes the STL, the FCStd and sections.png.
#
# Coordinates = those of the case model: X along the connector, +Y = towards the open side of
# the cable bay, +Z = up. All dimensions in mm.

import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
CASE = os.path.join(HERE, "..", "_Supergun MAK Strike V3 Case.FCStd")

# ------------- PARAMETERS -------------
GAP        = 7.0      # bottom cover -> underside of the cable connector (measured ~7)
# --- case (from the model) ---
COVER_TOP  = 67.35    # top face of "MAK Bottom Cover Back"
COVER_Y1   = 70.0     # outer edge of the bottom cover / open side of the bay
WALL_Y0    = 43.3     # low wall between board and cable bay: inner face
WALL_Y1    = 45.3     #   outer face
WALL_TOP   = 76.75    #   top
BELT_BOT   = 90.35    # underside of the MAK Belt (top of the window)
END_IN     = (-124.0, 52.0)   # inner faces of the two end walls
CONN_X     = (-91.0, 42.0)    # ends of the female JAMMA connector on the MAK board
# --- support ---
CLR        = 0.3      # clearance to the case on every side
LIP_T      = 1.6      # lip behind the wall: thickness
LIP_H      = 2.5      # lip: how far it drops behind the wall
LIFT       = 3.5      # room left under the belt to lift the lip over the wall when fitting it
RISER_T    = 3.2      # riser (outside the wall, stands on the cover): thickness along Y
SHELF_Y1   = 69.5     # outer end of the shelf (bottom cover ends at COVER_Y1)
CHAMFER    = 1.5      # top outer edge of the shelf, so the cable connector slides on

SHELF_TOP = COVER_TOP + GAP
CAP_BOT   = WALL_TOP + CLR
CAP_TOP   = BELT_BOT - LIFT
LIP_BOT   = CAP_BOT - LIP_H
Y_LIP     = WALL_Y0 - CLR - LIP_T   # inner face of the lip
Y_RIS0    = WALL_Y1 + CLR           # riser inner face
Y_RIS1    = Y_RIS0 + RISER_T


def prism_yz(pts, x0, x1):
    """Polygon in the YZ plane, extruded along X from x0 to x1."""
    w = Part.makePolygon([V(x0, y, z) for y, z in pts] + [V(x0, *pts[0])])
    return Part.Face(w).extrude(V(x1 - x0, 0, 0))


def hook(side):
    """Riser + cap + lip in the window at the +X (side = +1) or -X (side = -1) end."""
    wall = END_IN[1] if side > 0 else END_IN[0]
    conn = CONN_X[1] if side > 0 else CONN_X[0]
    w0, w1 = sorted((wall - side * CLR, conn + side * CLR))        # window, along X
    return prism_yz([(Y_RIS1, COVER_TOP), (Y_RIS1, CAP_TOP), (Y_LIP, CAP_TOP),
                     (Y_LIP, LIP_BOT + 0.8), (Y_LIP + 0.8, LIP_BOT), (WALL_Y0 - CLR, LIP_BOT),
                     (WALL_Y0 - CLR, CAP_BOT), (Y_RIS0, CAP_BOT), (Y_RIS0, COVER_TOP)], w0, w1)


X0, X1 = END_IN[0] + CLR, END_IN[1] - CLR
shelf = prism_yz([(Y_RIS0, COVER_TOP), (SHELF_Y1, COVER_TOP), (SHELF_Y1, SHELF_TOP - CHAMFER),
                  (SHELF_Y1 - CHAMFER, SHELF_TOP), (Y_RIS0, SHELF_TOP)], X0, X1)
part = shelf.fuse([hook(+1), hook(-1)]).removeSplitter()
parts = {"support": part}

# ---------------- checks against the case ----------------
doc_case = App.openDocument(CASE)
refs = {n: doc_case.getObject(o).Shape for n, o in
        [("main body", "Body"), ("MAK board", "Body003"), ("belt", "Body015"),
         ("bottom cover", "Body017"), ("back lid", "Body014")]}
ok = True
for name, shape in parts.items():
    # distances, not booleans: the case main body is not a valid solid for boolean operations
    for rn, rs in refs.items():
        dist = shape.distToShape(rs)[0]
        need = 0.0 if rn == "bottom cover" else CLR - 1e-3   # it rests on the bottom cover
        if dist < need or any(rs.isInside(v.Point, 0.01, False) for v in shape.Vertexes):
            ok = False
            print(f"!! {name} too close to / inside {rn}: {dist:.3f} mm")
        print(f"   {name} <-> {rn}: {dist:.2f} mm")
    print(f"{name}: volume {shape.Volume / 1000:.1f} cm3, bbox {shape.BoundBox}")
    # it must stay captive: the lip must not clear the wall unless lifted by more than LIP_H
    assert LIFT > LIP_H + 0.5, "LIFT too small: the lip cannot pass over the wall"
print("checks", "OK" if ok else "FAILED")
App.closeDocument(doc_case.Name)

# ---------------- output ----------------
doc = App.newDocument("jamma_cable_support")
o = doc.addObject("Part::Feature", "support")
o.Shape = part
# print orientation: flat on its bottom (the face on the bottom cover); the two lips need
# supports from the build plate
p = part.copy()
bb = p.BoundBox
p.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
mesh = MeshPart.meshFromShape(Shape=p, LinearDeflection=0.02, AngularDeflection=0.2)
mesh.write(os.path.join(HERE, "support.stl"))
doc.recompute()
doc.saveAs(os.path.join(HERE, "jamma_cable_support.FCStd"))

# ---------------- sections ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(ax, shape, normal, d, a, b, fill=None, **kw):
    try:
        ws = shape.slice(normal, d)
    except Exception:
        return
    for w in ws:
        pts = w.discretize(Deflection=0.05)
        xs, ys = [getattr(p, a) for p in pts], [getattr(p, b) for p in pts]
        if fill:
            ax.fill(xs, ys, fc=fill, ec="none", alpha=0.8)
        ax.plot(xs, ys, **kw)


fig, axs = plt.subplots(1, 3, figsize=(20, 7), gridspec_kw=dict(width_ratios=[1, 1, 2.6]))
colors = {"main body": "#444", "MAK board": "#c33", "belt": "#a3a", "bottom cover": "#3a3",
          "back lid": "#33c"}
for ax, x in zip(axs[:2], [47.0, -110.0]):
    for rn, rs in refs.items():
        draw(ax, rs, V(1, 0, 0), x, "y", "z", color=colors[rn], lw=0.8)
    draw(ax, part, V(1, 0, 0), x, "y", "z", fill="#f2b632", color="#a07010", lw=1)
    ax.axhline(SHELF_TOP, color="#f2b632", ls="--", lw=0.6)
    ax.set_xlim(36, 72); ax.set_ylim(58, 96); ax.set_aspect("equal"); ax.grid(True, lw=0.3)
    ax.set_title(f"section at X = {x} (window, {'+' if x > 0 else '-'}X end)")
ax = axs[2]
for rn, rs in refs.items():
    draw(ax, rs, V(0, 1, 0), 44.3, "x", "z", color=colors[rn], lw=0.8)
draw(ax, part, V(0, 1, 0), 60.0, "x", "z", fill="#f8dc8c", color="#a07010", lw=0.6)
draw(ax, part, V(0, 1, 0), 44.3, "x", "z", fill="#f2b632", color="#a07010", lw=1)
ax.set_ylim(58, 96); ax.set_aspect("equal"); ax.grid(True, lw=0.3)
ax.set_title("seen from the cable side: hooks in the windows (Y 44.3, dark) and shelf (Y 60, light)")
plt.tight_layout()
plt.savefig(os.path.join(HERE, "sections.png"), dpi=80)
print("written to", HERE)
