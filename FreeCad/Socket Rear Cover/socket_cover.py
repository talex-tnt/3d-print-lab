# Rear cover for a round panel-mount mains socket (flange Ø102 on the front of an 18 mm wooden panel).
# The socket body (Ø76) sits in an Ø80 hole in the wood; its terminals and the switch stick out of
# the back of the panel. The cover is a closed cup over them, screwed to the back of the panel with
# 4 wood screws. The three-core mains cable comes out of the top through an M16 cable gland.
#
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" socket_cover.py
#
# Coordinates (mm): Z = out of the back of the panel (0 = back face of the wood), axis = socket axis.
import math
import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---------------- PARAMETERS ----------------
PANEL_T  = 17.0                 # panel thickness (measured 17-18: the thinner one leaves more room behind)
HOLE_D   = 80.0                 # hole in the panel (measured)
BODY_D   = 76.0                 # socket body (measured)
REACH    = 60.0                 # highest component, from the back of the flange (measured)
AIR      = 12.0                 # room above the highest component (the gland's nut sits there too)
IN_D     = 86.0                 # inside of the cup
T        = 3.0                  # wall
TOP_T    = 5.0                  # top, where the gland goes
BASE_T   = 5.0                  # ring screwed to the panel
BASE_D   = 120.0                # outside of the ring
GLAND_D  = 16.5                 # M16 x 1.5 cable gland (cable Ø9: range 5-10 mm)
SCREWS   = 4
SCREW_R  = 52.0                 # radius of the screw circle
SCREW_D  = 4.0                  # wood screws 3.5 x 16
HEAD_D   = 7.5                  # countersunk head
SEAT_D   = 10.0                 # room for the screwdriver above the head
SCREW_A  = 45.0                 # angle of the first screw from the X axis
R_OUT    = 3.0                  # rounding of the outer top edge

# ---------------- derived ----------------
BEHIND = REACH - PANEL_T        # how far the components stick out of the back of the panel
H_IN = BEHIND + AIR
H = H_IN + TOP_T
RO = IN_D / 2 + T
SKIRT = BASE_D / 2 - RO         # the ring is carried by a 45° skirt: no supports, printed top down


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def cone(r0, r1, z0, z1):
    return Part.makeCone(r0, r1, z1 - z0, V(0, 0, z0))


def build():
    c = cyl(RO, 0, H)
    c = c.makeFillet(R_OUT, [e for e in c.Edges if abs(e.BoundBox.ZMin - H) < 1e-3])
    c = c.fuse(cyl(BASE_D / 2, 0, BASE_T)).fuse(cone(BASE_D / 2, RO, BASE_T, BASE_T + SKIRT))
    c = c.cut(cyl(IN_D / 2, -1, H_IN))
    c = c.cut(cyl(GLAND_D / 2, H_IN - 1, H + 1))
    for i in range(SCREWS):
        a = math.radians(SCREW_A + i * 360 / SCREWS)
        x, y = SCREW_R * math.cos(a), SCREW_R * math.sin(a)
        c = c.cut(cyl(SCREW_D / 2, -1, BASE_T + 1, x, y))
        sink = Part.makeCone(SCREW_D / 2, HEAD_D / 2, (HEAD_D - SCREW_D) / 2, V(x, y, BASE_T - (HEAD_D - SCREW_D) / 2))
        c = c.cut(sink).cut(cyl(SEAT_D / 2, BASE_T, H, x, y))
    return c.removeSplitter()


cover = build()


def printed():
    """Top on the bed."""
    s = cover.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    s.translate(V(0, 0, H))
    return s


def main():
    b = cover.BoundBox
    print("cover: valid %s, solids %d, %.1f x %.1f x %.1f, inside height %.1f"
          % (cover.isValid(), len(cover.Solids), b.XLength, b.YLength, b.ZLength, H_IN))
    print("ring on the wood beyond the hole: %.1f mm" % ((IN_D - HOLE_D) / 2))
    print("screw holes from the outer edge: %.1f mm, from the wall: %.1f mm"
          % (BASE_D / 2 - SCREW_R, SCREW_R - RO))
    m = MeshPart.meshFromShape(Shape=printed(), LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    m.write(os.path.join(HERE, "socket_cover.stl"))
    b = m.BoundBox
    print("STL: %.1f x %.1f x %.1f, watertight %s" % (b.XLength, b.YLength, b.ZLength, m.isSolid()))
    doc = App.newDocument("SocketCover")
    doc.addObject("Part::Feature", "Cover").Shape = cover
    doc.recompute()
    doc.saveAs(os.path.join(HERE, "socket_cover.FCStd"))


HERE = os.path.dirname(os.path.abspath(__file__))
if not globals().get("NO_EXPORT"):
    main()
