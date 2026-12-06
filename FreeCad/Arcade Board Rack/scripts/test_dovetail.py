# Quick print to test the dovetail fit before printing the dock strips and the holders:
#   - test_dock_3.stl: a short strip with 3 docks, same profile as dock_strip.py, 25 mm tall
#   - test_tongue_c0X.stl: a plate with two tongues 25 mm apart (like the System 12 holder), one per play
#     value; the notches on the top edge tell them apart (1 notch = 0.1 mm per face, 2 = 0.2, 3 = 0.3)
# Slide each tongue piece into the strip from above (docks 1-2 or 2-3) and pick the one that goes in by
# hand without forcing and without rattling; then set TONGUE_CLR in dock_strip.py to that value and run
# board_holder.py again (the dock strips do not change).
#
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" test_dovetail.py
# Both pieces print without supports: the strip lying on its back face, the tongue pieces lying on the
# back of the plate, tongues upwards. All dimensions are in mm.

import os
import FreeCAD as App
import Part
import MeshPart

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
V = App.Vector
D = {"__file__": os.path.join(HERE, "dock_strip.py")}
exec(open(os.path.join(HERE, "dock_strip.py")).read().split("STRIPS = ")[0], D)

# ------------- PARAMETERS -------------
TEST_H   = 25.0               # height of the strip and of the tongue pieces
PLAYS    = (0.1, 0.2, 0.3)    # play per face to try (dock_strip.py uses 0.2)
PLATE_T  = 4.0                # plate that carries the tongues
NOTCH    = 2.0                # notch size on the top edge of the plate
# --------------------------------------

D["STRIP_H"] = TEST_H
D["SCREW_Z"] = -100.0         # no screw holes in the test strip
strip, centres, L = D["strip"](3)
T, PITCH, FLOOR_T = D["T"], D["PITCH"], D["FLOOR_T"]


def tongue_piece(play):
    D["TONGUE_CLR"] = play
    w = 2 * PITCH
    p = Part.makeBox(w, PLATE_T, TEST_H, V(-w / 2, T, 0))                 # plate on the strip face
    for x in (-PITCH / 2, PITCH / 2):                                     # two tongues, like the S12 holder
        tg = Part.Face(D["tongue_profile"](x)).extrude(V(0, 0, TEST_H - FLOOR_T))
        tg.translate(V(0, 0, FLOOR_T))                                    # rests on the socket floor
        p = p.fuse(tg)
    n = int(round(play * 10))
    for k in range(n):                                                    # notches: 1, 2, 3 = 0.1, 0.2, 0.3
        x = -w / 2 + 4 + k * (NOTCH + 2)
        p = p.cut(Part.makeBox(NOTCH, PLATE_T + 2, NOTCH, V(x, T - 1, TEST_H - NOTCH)))
    return p.removeSplitter()


def export(shape, name, rot):
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), rot)
    b = s.BoundBox
    s.translate(V(-(b.XMin + b.XMax) / 2, -(b.YMin + b.YMax) / 2, -b.ZMin))
    mesh = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(HERE, "..", "stl", "test", name))
    bb = s.BoundBox
    print("wrote %s: %.1f x %.1f x %.1f mm, %.1f cm3, valid %s"
          % (name, bb.XLength, bb.YLength, bb.ZLength, shape.Volume / 1000, shape.isValid()))


export(strip, "test_dock_3.stl", 90)                   # back face on the bed, sockets upwards
for play in PLAYS:
    tp = tongue_piece(play)
    # fit check against the real strip: the tongue must not touch the socket walls
    sh = strip.copy(); sh.translate(V(PITCH / 2, 0, 0))                # docks 1-2 under the two tongues
    inter = tp.common(sh).Volume
    print("play %.1f: overlap with the strip %.3f mm3 (must be 0)" % (play, inter))
    export(tp, "test_tongue_c0%d.stl" % int(round(play * 10)), -90)  # plate back on the bed, tongues upwards
