# Adapters to mount a Seimitsu LS-32-01 joystick in the control panel of an arcade cabinet
# without drilling the steel sheet. The panel is a 14.5 mm wood board with two through
# cut-outs (one per player) and a 1.8 mm steel sheet on top (it comes off). Each adapter
# fills the area around the stick hole in its cut-out:
#   - with the sheet off, the adapter drops into the cut-out from above and is screwed to
#     the wood with angled wood screws, driven from the top face down and out into the walls
#   - the stick body (62.5 mm square) goes in from below through a square hole; around
#     it, over the PCB / microswitches, the adapter is thinner and ends just above them;
#     outside that area it is as thick as the wood, flush with its bottom face
#   - the LS-32 mounting plate goes in from above into a pocket on the top face and is
#     screwed to the stick body; the plate is flush with the wood (0.1 mm proud) and the
#     steel sheet, once back on, holds it down
# The cut-out outlines were measured from the cardboard tracings (photos in imgs/),
# calibrated on the plate, the ruler and the set square.
# The rest of the panel (outline, where the two sticks are, buttons, bolts, coin trays)
# comes from the 1:1 template panel_template/panel_template.svg and is only a reference.
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal: "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" seimitsu_adapter.py
# All dimensions are in mm.
# Axes (top view, as the player sees the panel): X = right, Y = towards the screen, Z = up.
# Z = 0 is the top of the wood (underside of the steel sheet). Each player's data is
# relative to the centre of their stick hole.

import os
import re
import math
import xml.etree.ElementTree as ET
import FreeCAD as App
import Part
import Mesh

V = App.Vector

# ------------- PARAMETERS -------------
# --- panel ---
WOOD_T    = 14.5   # wood board (caliper)
SHEET_T   = 1.8    # steel sheet
SHEET_HOLE = 30.0  # stick hole in the sheet (estimated from the photos, only for the model)

# --- Seimitsu LS-32-01 (measured on the part / photos) ---
PLATE_W   = 98.0   # mounting plate (98 x 65 measured, datasheet says 97)
PLATE_H   = 65.0
PLATE_T   = 1.85
HOUSING   = 62.5   # square body under the plate
HOUSING_H = 10.9   # body height under the plate before the PCB / switches start

# --- fits ---
# The outlines below are the centre of the marker line. The marker was run along the wall
# from inside the cut-out, so the wall is past the outer edge of the line; the first fit
# test (P1) came out 2-3 mm short per side with the line centre.
LINE_HALF = {"P1": 1.13, "P2": 1.46}   # half the marker line width measured on each tracing
TRACE_EXTRA = 1.0  # wall beyond the outer edge of the line
WALL_CLR  = 0.5    # gap between the adapter and the wall
PLATE_FIT = 0.3    # pocket clearance per side
HOUSING_FIT = 0.5  # square hole clearance per side
PLATE_PROUD = 0.1  # plate top above the wood: the sheet presses on the plate
TOP_GAP   = 0.1    # adapter top face below the wood top
PCB_CLR   = 0.6    # gap between the adapter bottom and the PCB / microswitches
PCB_HALF  = 47.0   # half size of the square kept thin under the stick (PCB ~72 x 73, switch tabs +-45)

# --- adapter outline ---
HALF_W    = 53.5   # half width along X (plate is 49 + wall)
CORNER_R  = 2.0    # rounding of the outer corners

# --- wood screws into the walls (3.5 x 20 countersunk) ---
SCREW_L   = 25.0   # length, head included
SCREW_ANGLE = 25.0 # below horizontal, pointing out into the wall
SCREW_IN  = 8.0    # head centre: distance inside the adapter edge
HEAD_Z    = -2.0   # head top (flat of the countersunk head)
SCREW_D   = 3.8    # clearance hole in the adapter (the thread only bites in the wood)
SCREW_HEAD = 7.4   # countersink diameter
CHANNEL_D = 7.6    # access channel above the head, for the head and the screwdriver bit

# --- tabs under the wood (backup support, 3.5 x 16 countersunk wood screws) ---
TAB_T     = 4.0
TAB_W     = 14.0
TAB_END   = 6.0    # material past each hole
TAB_IN    = 5.0    # adapter screw: distance inside the adapter edge
TAB_OUT   = 8.0    # wood screw: distance past the wall
TAB_SCREW_D = 3.8  # clearance in the tab
TAB_SINK  = 7.4    # countersink diameter
PILOT_D   = 2.8    # pilot hole in the adapter
PILOT_DEPTH = 12.5

# --- fit test ---
FIT_T     = 1.6    # thin copy of each footprint, to test the fit in the cut-out

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# --------------------------------------

# Cut-out outlines (top view, centre of the stick hole = 0,0), from the tracings.
RECESS = {
    "P1": [
        (150.6, -90.6), (152.0, -89.7), (157.1, -82.8), (159.0, -74.4), (166.3, -68.7), (172.5, -61.0),
        (173.2, -59.6), (173.6, -48.5), (176.2, -44.6), (182.6, -40.0), (193.0, -29.3), (198.2, -20.2),
        (198.4, -18.2), (197.9, -16.2), (198.6, -14.9), (201.4, -13.1), (211.8, -9.3), (245.3, 2.1),
        (252.0, 6.4), (255.7, 9.6), (259.1, 13.8), (262.7, 19.9), (264.1, 26.0), (264.4, 32.1),
        (263.9, 36.7), (261.7, 43.4), (258.3, 49.9), (254.2, 54.7), (249.6, 58.2), (244.4, 60.8),
        (236.5, 63.0), (232.2, 63.2), (222.1, 62.4), (216.5, 61.0), (214.7, 59.7), (212.6, 59.5),
        (210.0, 57.8), (207.2, 56.6), (204.6, 56.3), (201.9, 54.7), (197.7, 53.1), (181.4, 48.0),
        (172.9, 44.4), (170.2, 44.2), (168.4, 43.2), (165.8, 42.6), (150.6, 36.2), (138.6, 33.2),
        (134.5, 32.5), (128.9, 33.0), (90.6, 41.8), (80.2, 44.8), (73.2, 46.0), (50.4, 51.7),
        (-7.6, 49.9), (-9.8, 49.6), (-12.2, 48.6), (-15.2, 49.6), (-45.8, 49.0), (-48.5, 49.3),
        (-52.2, 48.7), (-53.7, 47.3), (-54.7, 40.9), (-54.4, 36.7), (-54.9, 33.5), (-55.9, 31.1),
        (-55.8, 28.4), (-56.8, 23.7), (-57.9, 3.6), (-57.8, -36.6), (-57.3, -39.8), (-56.0, -41.5),
        (-50.5, -43.6), (-46.7, -44.0), (-43.6, -43.4), (-41.6, -45.1), (-40.2, -45.7), (-38.0, -45.8),
        (-35.4, -46.7), (-28.5, -47.8), (5.3, -55.8), (19.5, -59.9), (22.3, -60.0), (35.1, -63.6),
        (40.6, -64.4), (46.0, -66.0), (60.9, -69.0), (66.4, -70.8), (71.9, -71.5), (74.9, -72.7),
        (109.1, -81.4), (114.7, -81.9), (118.7, -83.4), (148.9, -90.8)],
    "P2": [
        (-62.2, -64.0), (-13.2, -65.1), (26.8, -65.0), (40.6, -64.5), (47.2, -65.0), (57.5, -64.4),
        (63.1, -65.1), (65.1, -64.4), (68.7, -63.9), (70.9, -62.3), (71.8, -60.4), (72.1, -56.9),
        (73.6, -51.8), (77.6, -45.6), (80.5, -44.1), (124.8, -33.8), (148.0, -27.2), (177.6, -20.5),
        (199.8, -14.3), (202.2, -12.0), (203.1, -8.5), (204.3, 29.6), (203.5, 33.2), (201.0, 36.0),
        (200.1, 39.6), (198.2, 42.8), (198.1, 45.4), (201.4, 51.1), (202.0, 54.9), (204.4, 58.0),
        (205.3, 60.0), (206.1, 76.6), (205.6, 80.3), (203.8, 82.3), (200.7, 83.4), (174.8, 82.8),
        (171.6, 83.1), (170.0, 83.5), (163.0, 88.6), (156.0, 91.5), (151.7, 91.9), (149.1, 91.1),
        (147.2, 89.9), (140.2, 88.8), (137.5, 86.7), (134.8, 82.6), (130.2, 80.8), (110.4, 80.6),
        (98.6, 80.0), (63.0, 71.6), (44.8, 66.6), (9.4, 58.5), (-0.4, 60.1), (-22.2, 68.7),
        (-81.2, 87.8), (-88.9, 89.1), (-91.9, 88.8), (-95.9, 87.2), (-100.8, 84.3), (-105.5, 79.3),
        (-109.2, 71.6), (-110.2, 66.0), (-109.6, 53.4), (-109.9, 43.3), (-109.6, 34.2), (-110.2, 21.6),
        (-110.5, -55.8), (-109.4, -61.6), (-107.6, -63.5), (-105.1, -64.4)],
}
# Where the screws go: a ray from a point inside the adapter, the screw goes into the wall
# where the ray meets it, perpendicular to it.
SCREWS = {
    "P1": [((-40, 0), (0, 1)), ((0, 0), (0, 1)), ((38, 0), (0, 1)),
           ((-24, 0), (0, -1)), ((5, 0), (0, -1)), ((27, 0), (0, -1))],
    "P2": [((-40, 0), (0, -1)), ((0, 0), (0, -1)), ((40, 0), (0, -1)),
           ((-40, 0), (0, 1)), ((0, 0), (0, 1)), ((40, 0), (0, 1))],
}

# Tabs: same idea, a ray to the wall. They must sit where the adapter is full thickness
# (outside the PCB square), so P1 has none on the screen side.
TABS = {
    "P1": [((0, 20), (-1, 0)), ((0, -20), (-1, 0)), ((16, 0), (0, -1))],
    "P2": [((-20, 0), (0, -1)), ((20, 0), (0, -1)), ((-20, 0), (0, 1)), ((20, 0), (0, 1))],
}

# Buttons near the sticks, estimated from the photos (+-5 mm): centre, and the microswitch
# box (x0, x1, y0, y1) as mounted now. Used to keep the adapter clear of them.
BUTTON_R = 17.0
KEEP_MARGIN = 2.0
BUTTONS = {
    "P1": [((82.5, -5.7), (58.7, 79.0, -20.0, 0.6)),
           ((65.0, -48.6), (35.0, 63.5, -63.0, -45.0)),
           ((123.8, -12.0), None), ((170.0, -15.0), None),
           ((107.0, -55.0), None), ((152.0, -60.0), None)],
    "P2": [((81.3, 37.7), None), ((82.0, -7.8), None),
           ((121.6, 9.0), None), ((122.0, 54.5), None),
           ((162.6, 27.8), None), ((162.0, 75.0), None),
           ((-83.6, 61.0), (-100.0, -81.0, 29.0, 71.0))],
}

# --- panel template (reference only: it does not change the adapters) ---
# 1:1 top view of the steel sheet, in mm (SVG: X right, Y towards the player). In the model
# the panel origin is the middle of the back edge (the screen side): X = right, Y = towards
# the screen, so the whole panel is at Y < 0.
TEMPLATE_SVG = os.path.join(OUT_DIR, "panel_template", "panel_template.svg")
TEMPLATE_CX = 371.35   # SVG X of the panel centre line (the outline goes 0 ... 742.71)
SHEET_BUTTON_HOLE = {30: 30.0, 24: 24.0}   # button holes in the sheet (Sanwa 30 / 24 mm, assumed)
BUTTON_BODY_H = 30.0   # button body + microswitch below the sheet (rough)
# Seimitsu PS-14-GN, 30 mm screw-in button with the switch built in (drawing on arcadexpress.com,
# scaled from its 29.8 / 24.4 dimensions): no microswitch sticks out to the side.
PS14_NUT_D    = 35.5   # knurled nut, tightened against the sheet underside
PS14_NUT_H    = 6.0
PS14_THREAD_D = 29.8   # threaded body, 17 mm under the bezel (15.2 under a 1.8 mm sheet)
PS14_THREAD_L = 17.0
PS14_SWITCH_W = 16.2   # switch housing + terminals under the thread
PS14_SWITCH_L = 17.3
BEZEL_H   = 4.0        # button bezel above the sheet
BOLT_D    = 6.0        # bolts through sheet and wood (head size from the template, shank assumed)
BOLT_HEAD_H = 3.0
COIN_TRAY_H = 20.0     # coin trays on the sheet (height not measured)

PLATE_TOP = PLATE_PROUD
POCKET_Z = PLATE_TOP - PLATE_T               # pocket floor = plate underside
TOP_Z = -TOP_GAP                             # adapter top face
BOT_Z = POCKET_Z - HOUSING_H + PCB_CLR       # adapter bottom under the stick, just above the PCB
FOOT_Z = -WOOD_T                             # adapter bottom elsewhere, flush with the wood
HOLE = HOUSING + 2 * HOUSING_FIT


# ---------- panel template ----------
def load_template(path):
    """outline, sticks, buttons, bolts and coin trays from the SVG template, in panel coordinates"""
    def P(x, y):
        return (float(x) - TEMPLATE_CX, -float(y))
    ns = "{http://www.w3.org/2000/svg}"
    root = ET.parse(path).getroot()
    groups = {g.get("id"): g for g in root.iter(ns + "g")}
    d = groups["outline"].find(ns + "path").get("d")
    outline = [P(x, y) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]

    def circles(gid):
        g = groups[gid]
        labels = [t.text for t in g.findall(ns + "text")]
        cs = g.findall(ns + "circle")
        out = {}
        for i, c in enumerate(cs):
            name = labels[i] if len(labels) == len(cs) else f"{gid}{i + 1}"
            out[name] = (P(c.get("cx"), c.get("cy")), float(c.get("r")))
        return out

    trays = []
    for pg in groups["coin_trays"].findall(ns + "polygon"):
        trays.append([P(*xy.split(",")) for xy in pg.get("points").split()])
    return outline, circles("sticks"), circles("buttons"), circles("bolts"), trays


T_OUTLINE, T_STICKS, T_BUTTONS, T_BOLTS, T_TRAYS = load_template(TEMPLATE_SVG)
# where the two sticks are on the panel: centre of the stick hole
STICK_POS = {"P1": T_STICKS["stkL"][0], "P2": T_STICKS["stkR"][0]}


def edge_angle():
    """angle of the two slanted stretches of the bottom edge (they are mirrored), degrees"""
    def fit(sel):
        n = len(sel); mx = sum(p[0] for p in sel) / n; my = sum(p[1] for p in sel) / n
        k = sum((p[0] - mx) * (p[1] - my) for p in sel) / sum((p[0] - mx) ** 2 for p in sel)
        return math.degrees(math.atan(k))
    left = fit([p for p in T_OUTLINE if -330 < p[0] < -20 and p[1] < -295])
    right = fit([p for p in T_OUTLINE if 20 < p[0] < 330 and p[1] < -295])
    return (right - left) / 2


EDGE_ANGLE = edge_angle()    # 13.4
# Stick orientation, one set of files per variant (suffix of the file names). The angle is the
# rotation of the stick, counter-clockwise seen from above.
#   ""      : square to the screen (the first version)
#   "_edge" : each stick follows the bottom edge in front of it, UP towards the middle of the
#             panel: P1 clockwise, P2 counter-clockwise, the same angle (stick_orientation.png).
#             The adapter keeps clear of the buttons where the template puts them (the
#             estimates in BUTTONS are off: P2 by 10-19 mm, and the P1 black button estimate
#             even ends up in the wood). Its sides are those of the square adapter plus the
#             turned ones, capped at TURNED_HALF_W, so the screws of the square version keep
#             their material. Screws and tabs that would end up on the turned plate or under
#             the turned PCB are moved, at least MIN_HOLE_GAP from the holes the square version
#             leaves in the wood: on P1 there is no room for a tab on the player side any more.
VARIANTS = {
    "": {"angle": {"P1": 0.0, "P2": 0.0}, "template_keepout": False},
    "_edge": {"angle": {"P1": -EDGE_ANGLE, "P2": EDGE_ANGLE}, "template_keepout": True,
              "screw_in_buttons": True,   # the 30 mm buttons are PS-14-GN: keep clear of the nut
              "keep_margin": 5.0,         # gap to the nut: room to turn it, and for the template's error
              "drop_thin": 10.0,  # drop strips narrower than this between a keep-out and the wall
              "screws": {"P1": [((-50, 0), (0, 1)), ((0, 0), (0, 1)), ((38, 0), (0, 1)),
                                ((-24, 0), (0, -1)), ((5, 0), (0, -1)), ((27, 0), (0, -1))]},
              "tabs": {"P1": [((0, 20), (-1, 0)), ((0, 5), (-1, 0)), ((30, 0), (0, 1))],
                       "P2": [((-20, 0), (0, -1)), ((20, 0), (0, -1)), ((-20, 0), (0, 1)), ((-50, 0), (0, 1))]}},
}
VARIANT = VARIANTS[""]       # the one being built
TURNED_HALF_W = 60.0         # turned stick: the adapter goes at most this far from the stick along X
MIN_HOLE_GAP = 10.0          # a moved screw goes at least this far from a hole of the square version
MIN_WALL = 1.6               # check: plastic left around the screw holes and the tab pilots
MIN_TAB_TO_SCREW = 6.0       # check: tab wood screw (vertical) to the path of a side screw in the wood


# ---------- 2D helpers (faces in the XY plane) ----------
def poly_face(pts, z=0.0):
    v = [V(x, y, z) for x, y in pts]
    return Part.Face(Part.makePolygon(v + [v[0]]))


def rect_face(x0, x1, y0, y1):
    return poly_face([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def rrect_face(w, h, r, cx=0.0, cy=0.0):
    f = rect_face(cx - w / 2 + r, cx + w / 2 - r, cy - h / 2 + r, cy + h / 2 - r)
    return f.makeOffset2D(r)


def disc(cx, cy, r):
    return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))


def biggest_face(shape):
    return max(shape.Faces, key=lambda f: f.Area)


def prism(face, z0, h):
    f = face.copy()
    f.translate(V(0, 0, z0))
    return f.extrude(V(0, 0, h))


def cyl(r, h, x, y, z):
    return Part.makeCylinder(r, h, V(x, y, z))


def turned(shape, player):
    """a shape of the stick frame, turned to the stick orientation of the variant"""
    s = shape.copy()
    a = VARIANT["angle"][player]
    if a:
        s.rotate(V(0, 0, 0), V(0, 0, 1), a)
    return s


def keepouts(player):
    """buttons to keep clear of: centre, microswitch box (stick frame) and radius. The estimates,
    or, if the variant says so, the template positions (body radius instead of the bezel), with
    the estimated microswitch moved along with its button"""
    if not VARIANT["template_keepout"]:
        return [((bx, by), sw, BUTTON_R) for (bx, by), sw in BUTTONS[player]]
    out = []
    sx, sy = STICK_POS[player]
    for (x, y), r in T_BUTTONS.values():
        if (x < 0) != (player == "P1"):
            continue
        rx, ry = x - sx, y - sy
        if VARIANT.get("screw_in_buttons") and button_size(r) == 30:
            # the nut is the widest part in the adapter's height (thread below it), no side switch
            out.append(((rx, ry), None, PS14_NUT_D / 2))
            continue
        est, sw = min(BUTTONS[player], key=lambda b: math.dist(b[0], (rx, ry)))
        if sw and math.dist(est, (rx, ry)) < 25:
            dx, dy = rx - est[0], ry - est[1]
            sw = (sw[0] + dx, sw[1] + dx, sw[2] + dy, sw[3] + dy)
        else:
            sw = None
        out.append(((rx, ry), sw, button_size(r) / 2))
    return out


def wall_face(player):
    """the cut-out at the wall: traced line centre pushed out to the wall"""
    f = poly_face(RECESS[player])
    return biggest_face(f.makeOffset2D(LINE_HALF[player] + TRACE_EXTRA))


def wall_points(player):
    """wall outline as a CCW list of (x, y), ~0.5 mm apart"""
    pts = [(v.x, v.y) for v in wall_face(player).OuterWire.discretize(Distance=0.5)]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


# ---------- screw placement ----------
def ray_hit(pts, origin, direction):
    """first crossing of the ray with the outline: point and outline index"""
    ox, oy = origin
    dx, dy = direction
    best = None
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = ((ax - ox) * ey - (ay - oy) * ex) / den
        u = ((ax - ox) * dy - (ay - oy) * dx) / den
        if t > 0 and 0 <= u <= 1 and (best is None or t < best[0]):
            best = (t, i, u)
    t, i, u = best
    return (ox + t * dx, oy + t * dy), i


def wall_normal(pts, i, span=6.0):
    """inward normal of the wall around segment i, averaged over +-span mm (outline is CCW)"""
    n = len(pts)
    def walk(step):
        j, d = i, 0.0
        while d < span:
            k = (j + step) % n
            d += math.dist(pts[j], pts[k])
            j = k
        return pts[j]
    a, b = walk(-1), walk(1)
    tx, ty = b[0] - a[0], b[1] - a[1]
    L = math.hypot(tx, ty)
    return (-ty / L, tx / L)          # left of the direction of travel = inside for CCW


def screw_axes(player):
    """(head top point, unit axis pointing out and down, wall point) for each screw"""
    pts = wall_points(player)
    out = []
    ca, sa = math.cos(math.radians(SCREW_ANGLE)), math.sin(math.radians(SCREW_ANGLE))
    for origin, direction in VARIANT.get("screws", {}).get(player, SCREWS[player]):
        p, i = ray_hit(pts, origin, direction)
        nx, ny = wall_normal(pts, i)
        d = WALL_CLR + SCREW_IN
        head = V(p[0] + nx * d, p[1] + ny * d, HEAD_Z)
        axis = V(-nx * ca, -ny * ca, -sa)
        out.append((head, axis, p))
    return out


def screw_cutter(head, axis):
    """clearance hole, countersink and screwdriver channel for one screw"""
    sink = (SCREW_HEAD - SCREW_D) / 2
    hole = Part.makeCylinder(SCREW_D / 2, 30, head, axis)
    cone = Part.makeCone(SCREW_HEAD / 2, SCREW_D / 2, sink, head, axis)
    channel = Part.makeCylinder(CHANNEL_D / 2, 40, head, -axis)
    return hole.fuse([cone, channel])


def screw_shape(head, axis):
    """the screw itself, for the model"""
    sink = (SCREW_HEAD - SCREW_D) / 2 - 0.2
    cone = Part.makeCone(SCREW_HEAD / 2 - 0.2, 1.75, sink, head, axis)
    shank = Part.makeCylinder(1.75, SCREW_L - sink, head + axis * sink, axis)
    return cone.fuse(shank)


def tab_frames(player):
    """(adapter screw, wood screw) for each tab"""
    pts = wall_points(player)
    out = []
    for origin, direction in VARIANT.get("tabs", {}).get(player, TABS[player]):
        p, i = ray_hit(pts, origin, direction)
        nx, ny = wall_normal(pts, i)
        d = WALL_CLR + TAB_IN
        out.append(((p[0] + nx * d, p[1] + ny * d), (p[0] - nx * TAB_OUT, p[1] - ny * TAB_OUT)))
    return out


def tab_shape(p_in, p_out):
    """flat tab under the wood and the adapter, countersunk from below"""
    cx, cy = (p_in[0] + p_out[0]) / 2, (p_in[1] + p_out[1]) / 2
    half = math.dist(p_in, p_out) / 2
    z0 = FOOT_Z - TAB_T
    body = prism(rrect_face(2 * half + 2 * TAB_END, TAB_W, TAB_W / 2 - 0.01), z0, TAB_T)
    sink = (TAB_SINK - TAB_SCREW_D) / 2
    for x in (-half, half):
        body = body.cut(cyl(TAB_SCREW_D / 2, TAB_T + 2, x, 0, z0 - 1))
        body = body.cut(Part.makeCone(TAB_SINK / 2 + 0.01, TAB_SCREW_D / 2, sink + 0.01, V(x, 0, z0 - 0.01)))
    body.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(p_in[1] - p_out[1], p_in[0] - p_out[0])))
    body.translate(V(cx, cy, 0))
    return body.removeSplitter()


# ---------- adapter ----------
def footprint(player):
    f = biggest_face(wall_face(player).makeOffset2D(-WALL_CLR))
    limit = rect_face(-HALF_W if player == "P2" else -80, HALF_W, -100, 100)
    if VARIANT["angle"][player]:
        # the square sides plus the turned ones, capped
        limit = limit.fuse(turned(limit, player)).removeSplitter()
        limit = limit.common(rect_face(-TURNED_HALF_W if player == "P2" else -80, TURNED_HALF_W, -100, 100))
    f = biggest_face(f.common(limit))
    m = VARIANT.get("keep_margin", KEEP_MARGIN)
    for (bx, by), sw, br in keepouts(player):
        f = biggest_face(f.cut(disc(bx, by, br + m)))
        if sw:
            x0, x1, y0, y1 = sw
            f = biggest_face(f.cut(rect_face(x0 - m, x1 + m, y0 - m, y1 + m)))
    # round the outer corners
    f = biggest_face(biggest_face(f.makeOffset2D(-CORNER_R)).makeOffset2D(CORNER_R))
    t = VARIANT.get("drop_thin")
    if t:
        # pieces an opening of t/2 would remove: drop the real strips, not the corner slivers
        wide = biggest_face(biggest_face(f.makeOffset2D(-t / 2)).makeOffset2D(t / 2))
        for piece in f.cut(wide).Faces:
            if piece.Area > 20.0:
                f = biggest_face(f.cut(piece.makeOffset2D(0.05)))
        f = biggest_face(biggest_face(f.makeOffset2D(-CORNER_R)).makeOffset2D(CORNER_R))
    return f


def pocket(player):
    pw, ph = PLATE_W + 2 * PLATE_FIT, PLATE_H + 2 * PLATE_FIT
    return turned(prism(rrect_face(pw, ph, 1.0), POCKET_Z, TOP_Z - POCKET_Z + 1), player)


def adapter(player):
    fp = footprint(player)
    body = prism(fp, FOOT_Z, TOP_Z - FOOT_Z)
    # thinner over the PCB / microswitches
    body = body.cut(turned(prism(rrect_face(2 * PCB_HALF, 2 * PCB_HALF, 3.0), FOOT_Z - 1, BOT_Z - FOOT_Z + 1), player))
    # body of the stick
    body = body.cut(turned(prism(rrect_face(HOLE, HOLE, 1.5), FOOT_Z - 1, TOP_Z - FOOT_Z + 2), player))
    # plate pocket
    body = body.cut(pocket(player))
    # wood screws into the walls
    for head, axis, p in screw_axes(player):
        body = body.cut(screw_cutter(head, axis))
    # pilot holes for the tab screws
    for a_in, a_out in tab_frames(player):
        body = body.cut(cyl(PILOT_D / 2, PILOT_DEPTH + 1, a_in[0], a_in[1], FOOT_Z - 1))
    return body.removeSplitter(), fp


def fit_test(fp, player):
    """thin copy of the footprint, to test the fit in the cut-out before the real print"""
    f = biggest_face(fp.cut(turned(rrect_face(HOLE, HOLE, 1.5), player)))
    return prism(f, 0, FIT_T)


# ---------- context: panel, sheet, stick, buttons ----------
def moved(shape, player):
    s = shape.copy()
    x, y = STICK_POS[player]
    s.translate(V(x, y, 0))
    return s


def panel_face():
    return poly_face(T_OUTLINE)


def bolt_holes(z0, h):
    return [cyl(BOLT_D / 2, h, x, y, z0) for (x, y), r in T_BOLTS.values()]


def wood():
    """the wood board: same outline as the sheet (assumed), with the two measured cut-outs"""
    b = prism(panel_face(), -WOOD_T, WOOD_T)
    for p in RECESS:
        b = b.cut(moved(prism(wall_face(p), -WOOD_T - 1, WOOD_T + 2), p))
    return b.cut(Part.makeCompound(bolt_holes(-WOOD_T - 1, WOOD_T + 2)))


def button_size(r):
    """30 or 24 mm button, from the bezel size on the template"""
    return 30 if r > 17.0 else 24


def sheet():
    b = prism(panel_face(), PLATE_TOP, SHEET_T)
    holes = [moved(cyl(SHEET_HOLE / 2, SHEET_T + 2, 0, 0, PLATE_TOP - 1), p) for p in RECESS]
    for (x, y), r in T_BUTTONS.values():
        holes.append(cyl(SHEET_BUTTON_HOLE[button_size(r)] / 2, SHEET_T + 2, x, y, PLATE_TOP - 1))
    holes += bolt_holes(PLATE_TOP - 1, SHEET_T + 2)
    return b.cut(Part.makeCompound(holes))


def panel_button(x, y, r):
    """bezel on the sheet and body below it, at panel coordinates"""
    top = PLATE_TOP + SHEET_T
    bezel = cyl(r, BEZEL_H, x, y, top)
    if button_size(r) == 30:
        # PS-14-GN: nut under the sheet, thread, switch housing
        th = PS14_THREAD_L - SHEET_T
        nut = cyl(PS14_NUT_D / 2, PS14_NUT_H, x, y, PLATE_TOP - PS14_NUT_H)
        thread = cyl(PS14_THREAD_D / 2, th + SHEET_T, x, y, PLATE_TOP - th)
        w = PS14_SWITCH_W
        sw = prism(rect_face(x - w / 2, x + w / 2, y - w / 2, y + w / 2), PLATE_TOP - th - PS14_SWITCH_L, PS14_SWITCH_L)
        return bezel.fuse([nut, thread, sw])
    body = cyl(button_size(r) / 2, BUTTON_BODY_H + PLATE_TOP, x, y, -BUTTON_BODY_H)
    return bezel.fuse(body)


def panel_buttons():
    return Part.makeCompound([panel_button(x, y, r) for (x, y), r in T_BUTTONS.values()])


def bolts():
    top = PLATE_TOP + SHEET_T
    parts = []
    for (x, y), r in T_BOLTS.values():
        head = Part.makeSphere(r, V(x, y, top - r + BOLT_HEAD_H)).common(cyl(r, BOLT_HEAD_H, x, y, top))
        parts.append(head.fuse(cyl(BOLT_D / 2, WOOD_T + SHEET_T + PLATE_TOP + 10, x, y, -WOOD_T - 10)))
    return Part.makeCompound(parts)


def coin_trays():
    return Part.makeCompound([prism(poly_face(t), PLATE_TOP + SHEET_T, COIN_TRAY_H) for t in T_TRAYS])


def panel_outline():
    """the template outline as a wire on top of the sheet"""
    v = [V(x, y, PLATE_TOP + SHEET_T) for x, y in T_OUTLINE]
    return Part.makePolygon(v + [v[0]])


def template_checks(adapters, w):
    """compare the template with the measured data the adapters are built on"""
    print("panel template checks:")
    bb = panel_face().BoundBox
    pts = T_OUTLINE[::-1] if sum(T_OUTLINE[i - 1][0] * T_OUTLINE[i][1] - T_OUTLINE[i][0] * T_OUTLINE[i - 1][1]
                                 for i in range(len(T_OUTLINE))) < 0 else T_OUTLINE
    left = STICK_POS["P1"][0] - ray_hit(pts, STICK_POS["P1"], (-1, 0))[0][0]
    right = ray_hit(pts, STICK_POS["P2"], (1, 0))[0][0] - STICK_POS["P2"][0]
    print(f"    panel {bb.XLength:.1f} x {bb.YLength:.1f} mm, sticks {math.dist(*STICK_POS.values()):.1f} mm apart "
          f"(ruler 399.5), left edge -> P1 stick {left:.1f} mm (ruler 104.7), "
          f"P2 stick -> right edge {right:.1f} mm (ruler 237.5)")
    pf = prism(panel_face(), -WOOD_T - 1, WOOD_T + 2)
    for p in RECESS:
        rec = moved(prism(wall_face(p), -WOOD_T, WOOD_T), p)
        out = rec.cut(pf).Volume
        near_bolt = min(Part.Vertex(V(x, y, -5)).distToShape(rec)[0] for (x, y), r in T_BOLTS.values())
        print(f"    {p} cut-out: outside the panel {out:.1f} mm3, nearest bolt {near_bolt:.1f} mm from its wall")
    for name, ((x, y), r) in T_BUTTONS.items():
        p = "P1" if x < 0 else "P2"
        sx, sy = STICK_POS[p]
        rx, ry = x - sx, y - sy
        # the button body goes through the wood in a cut-out: any of it in the wood is a misfit
        body = cyl(button_size(r) / 2, WOOD_T, x, y, -WOOD_T)
        in_wood = body.common(w).Volume / body.Volume * 100
        est, sw = min(BUTTONS[p], key=lambda b: math.dist(b[0], (rx, ry)))
        hit = moved(adapters[p], p).common(cyl(button_size(r) / 2, BUTTON_BODY_H, x, y, -BUTTON_BODY_H)).Volume
        line = (f"    {name:8s} {button_size(r)} mm at ({rx:6.1f}, {ry:6.1f}) from the {p} stick, "
                f"body in the wood {in_wood:.0f} %, vs adapter {hit:.0f} mm3")
        off = math.dist(est, (rx, ry))
        if off < 25:
            line += f"; estimate ({est[0]:.1f}, {est[1]:.1f}) {off:.1f} mm off"
            if sw and not (VARIANT.get("screw_in_buttons") and button_size(r) == 30):
                # the estimated microswitch box, moved with the button to the template position
                dx, dy = rx - est[0], ry - est[1]
                x0, x1, y0, y1 = sw
                box = prism(rect_face(x0 + dx, x1 + dx, y0 + dy, y1 + dy), -38, 30)
                line += f", its microswitch there vs adapter {box.common(adapters[p]).Volume:.0f} mm3"
        print(line)


def buttons(player, which=("bodies", "switches")):
    """what the adapter keeps clear of: button bodies and microswitch boxes"""
    parts = []
    for (bx, by), sw, br in keepouts(player):
        if "bodies" in which:
            parts.append(cyl(br, 30, bx, by, -30))
        if sw and "switches" in which:
            x0, x1, y0, y1 = sw
            parts.append(prism(rect_face(x0, x1, y0, y1), -38, 30))
    return Part.makeCompound(parts)


def wood_holes(player, suffix):
    """holes a variant makes in the wood, seen from above: side screws as the segment from the
    wall to the tip, tab wood screws (vertical) as a point"""
    global VARIANT
    saved, VARIANT = VARIANT, VARIANTS[suffix]
    out = [("screw", ((wp[0], wp[1]), (h.x + ax.x * SCREW_L, h.y + ax.y * SCREW_L))) for h, ax, wp in screw_axes(player)]
    out += [("tab", (ao, ao)) for _, ao in tab_frames(player)]
    VARIANT = saved
    return out


def seg_dist(s1, s2):
    """distance between two segments in the plane (points are zero-length segments)"""
    def pt(q, s):
        (ax, ay), (bx, by) = s
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((q[0] - ax) * (bx - ax) + (q[1] - ay) * (by - ay)) / L2))
        return math.dist(q, (ax + t * (bx - ax), ay + t * (by - ay)))
    return min(pt(s1[0], s2), pt(s1[1], s2), pt(s2[0], s1), pt(s2[1], s1)) if not _cross(s1, s2) else 0.0


def _cross(s1, s2):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    (a, b), (c, d) = s1, s2
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def hole_report(player, suffix):
    """the holes of a variant in the wood against those the square version leaves (and against each
    other): a screw or tab either reuses a hole or keeps clear of all of them"""
    old, new = wood_holes(player, ""), wood_holes(player, suffix)
    notes = []
    for i, (kind, sg) in enumerate(new):
        if any(k == kind and math.dist(sg[0], o[0]) < 0.5 for k, o in old):
            notes.append(f"{kind} ({sg[0][0]:.0f}, {sg[0][1]:.0f}) reused")
            continue
        others = old + [h for j, h in enumerate(new) if j != i]
        worst = None
        for k, o in others:
            if k == kind:
                d, lim = math.dist(sg[0], o[0]), MIN_HOLE_GAP
            else:
                d, lim = seg_dist(sg, o), MIN_TAB_TO_SCREW
            if d < lim and (worst is None or d - lim < worst[0] - worst[1]):
                worst = (d, lim, k, o[0])
        notes.append(f"{kind} ({sg[0][0]:.0f}, {sg[0][1]:.0f}) new" + ("" if worst is None else
                     f" -- WARNING {worst[0]:.1f} mm from the {worst[2]} at ({worst[3][0]:.0f}, {worst[3][1]:.0f}), wants {worst[1]:.0f}"))
    print("    holes in the wood: " + ", ".join(notes))


def wall_check(player, a, fp):
    """thinnest plastic between each screw hole / tab pilot and the empty space around the adapter
    (notches, keep-outs, open sides; the 0.5 mm gap to the wall, where the screws come out, excluded)"""
    inner = biggest_face(wall_face(player).makeOffset2D(-WALL_CLR - 0.05))
    empty = prism(inner.cut(fp), FOOT_Z - 1, -FOOT_Z + 2)
    out = []
    for i, (h, ax, wp) in enumerate(screw_axes(player)):
        hole = Part.makeCylinder(SCREW_D / 2, 30, h, ax).fuse(Part.makeCylinder(CHANNEL_D / 2, 40, h, -ax))
        hole = hole.common(prism(fp, FOOT_Z, TOP_Z - FOOT_Z))
        out.append((f"screw {i}", hole.distToShape(empty)[0] if hole.Volume > 0 else 0.0))
    for i, (a_in, a_out) in enumerate(tab_frames(player)):
        out.append((f"tab {i} pilot", cyl(PILOT_D / 2, PILOT_DEPTH, a_in[0], a_in[1], FOOT_Z).distToShape(empty)[0]))
    return out


def stick(player):
    top = PLATE_TOP
    plate = prism(rect_face(-PLATE_W / 2, PLATE_W / 2, -PLATE_H / 2, PLATE_H / 2), top - PLATE_T, PLATE_T)
    plate = plate.cut(cyl(12.0, 5, 0, 0, top - 3))
    zb = top - PLATE_T
    housing = prism(rect_face(-HOUSING / 2, HOUSING / 2, -HOUSING / 2, HOUSING / 2), zb - HOUSING_H, HOUSING_H)
    lower = prism(rect_face(-40, 40, -40, 40), zb - 31.8, 31.8 - HOUSING_H)
    shaft = cyl(4.75, 27.5, 0, 0, top)
    ball = Part.makeSphere(17.5, V(0, 0, top + 27.5 + 16.75))
    return turned(Part.makeCompound([plate, housing, lower, shaft, ball]), player)


# ---------- build ----------
def build(suffix):
    global VARIANT
    VARIANT = VARIANTS[suffix]
    print(f"=== variant '{suffix or 'square'}': stick angle P1 {VARIANT['angle']['P1']:.1f}, P2 {VARIANT['angle']['P2']:.1f} degrees")
    doc = App.newDocument("SeimitsuAdapter" + suffix)
    w = wood()
    o = doc.addObject("Part::Feature", "Wood"); o.Shape = w
    o = doc.addObject("Part::Feature", "SteelSheet"); o.Shape = sheet()
    # the rest of the panel, from the template (reference only)
    grp = doc.addObject("App::DocumentObjectGroup", "PanelTemplate")
    grp.Label = "Panel template (reference)"
    for name, shp in (("PanelOutline", panel_outline()), ("PanelButtons", panel_buttons()),
                      ("PanelBolts", bolts()), ("CoinTrays", coin_trays())):
        o = doc.addObject("Part::Feature", name); o.Shape = shp
        grp.addObject(o)

    adapters = {}
    for p in ("P1", "P2"):
        a, fp = adapter(p)
        adapters[p] = a
        axes = screw_axes(p)
        screws = Part.makeCompound([screw_shape(h, ax) for h, ax, _ in axes])
        st = stick(p)
        bt = buttons(p)
        # checks
        hit_wood = moved(a, p).common(w).Volume
        hit_stick = a.common(st).Volume
        hit_buttons = a.common(bt).Volume
        bb = a.optimalBoundingBox()
        print(f"{p}: adapter {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, valid {a.isValid()}, "
              f"volume {a.Volume / 1000:.1f} cm3")
        print(f"    overlap with wood {hit_wood:.2f} mm3, stick {hit_stick:.2f} mm3, buttons {hit_buttons:.2f} mm3")
        # material under the plate (what holds it up)
        pw, ph = PLATE_W + 2 * PLATE_FIT, PLATE_H + 2 * PLATE_FIT
        seat = prism(rrect_face(pw, ph, 1.0), FOOT_Z - 1, POCKET_Z - FOOT_Z + 1)
        seat = turned(seat.cut(prism(rrect_face(HOLE, HOLE, 1.5), FOOT_Z - 2, WOOD_T + 4)), player=p)
        # how much of the plate rests on the adapter (the pocket floor), the stick hole excluded
        floor = turned(biggest_face(rrect_face(PLATE_W, PLATE_H, 0.5).cut(rrect_face(HOLE, HOLE, 1.5))), p)
        floor.translate(V(0, 0, POCKET_Z - 0.2))
        rest = floor.common(a).Area / floor.Area * 100
        print(f"    plate resting on the adapter: {rest:.0f} % of its area outside the stick hole")
        ta = math.tan(math.radians(SCREW_ANGLE))
        above = TOP_Z - (HEAD_Z - SCREW_IN * ta + SCREW_D / 2 / math.cos(math.radians(SCREW_ANGLE)))
        print(f"    screws: {above:.1f} mm of adapter above the hole at the adapter edge")
        for i, (h, ax, wp) in enumerate(axes):
            tip = h + ax * SCREW_L
            sc = moved(screw_shape(h, ax), p)
            in_wood = sc.common(w).Volume / (math.pi * 1.75 ** 2)
            print(f"    screw {i}: wall at ({wp[0]:.1f}, {wp[1]:.1f}), tip Z {tip.z:.1f}, "
                  f"~{in_wood:.1f} mm in the wood, channel cuts under the plate: "
                  f"{screw_cutter(h, ax).common(seat).Volume:.1f} mm3")
        tabs = [tab_shape(a_in, a_out) for a_in, a_out in tab_frames(p)]
        pcb_zone = turned(prism(rrect_face(2 * PCB_HALF, 2 * PCB_HALF, 3.0), FOOT_Z - 40, 40), p)
        cutters = Part.makeCompound([screw_cutter(h, ax) for h, ax, _ in axes])
        for i, (a_in, a_out) in enumerate(tab_frames(p)):
            pilot = cyl(PILOT_D / 2 + 1.0, PILOT_DEPTH, a_in[0], a_in[1], FOOT_Z)   # pilot + 1 mm wall
            print(f"    tab {i}: adapter screw ({a_in[0]:.1f}, {a_in[1]:.1f}), wood screw ({a_out[0]:.1f}, {a_out[1]:.1f}), "
                  f"under the PCB square {tabs[i].common(pcb_zone).Volume:.1f} mm3, "
                  f"pilot vs side screws {pilot.common(cutters).Volume:.1f} mm3, "
                  f"pilot in solid {pilot.common(a).Volume / pilot.Volume * 100:.0f} %, "
                  f"tab vs wood {moved(tabs[i], p).common(w).Volume:.1f} mm3")
        walls = wall_check(p, a, fp)
        print("    thinnest wall: " + ", ".join(f"{n} {d:.1f} mm" + (" (THIN)" if d < MIN_WALL else "") for n, d in walls))
        if suffix:
            hole_report(p, suffix)
        for name, shp in ((f"Adapter{p}", a), (f"Screws{p}", screws), (f"Tabs{p}", Part.makeCompound(tabs)),
                          (f"Stick{p}", st), (f"KeepOut{p}", buttons(p, ("bodies",))),
                          (f"Microswitches{p}", buttons(p, ("switches",)))):
            if not shp.Solids:
                continue
            o = doc.addObject("Part::Feature", name)
            o.Shape = moved(shp, p)
            if name.startswith("KeepOut"):
                where = "template positions" if VARIANT["template_keepout"] else "estimated positions"
                o.Label = f"KeepOut{p} (button bodies the adapter keeps clear of, {where})"
                o.Visibility = False        # it sits on the buttons of the panel template
            if name.startswith("Microswitches"):
                o.Label = f"Microswitches{p} (the ones that stick out, estimated)"
        # print orientation: bottom face on the bed (the thin area under the stick needs supports)
        ap = a.copy()
        ap.translate(V(0, 0, -FOOT_Z))
        Mesh.Mesh(ap.tessellate(0.05)).write(os.path.join(OUT_DIR, f"adapter_{p.lower()}{suffix}.stl"))
        Mesh.Mesh(fit_test(fp, p).tessellate(0.05)).write(os.path.join(OUT_DIR, f"fit_test_{p.lower()}{suffix}.stl"))
        if p == "P2" and suffix == "":   # the tab is the same in every variant
            t = tabs[0].copy()
            t.translate(V(0, 0, -(FOOT_Z - TAB_T)))
            c = t.BoundBox.Center
            t.translate(V(-c.x, -c.y, 0))
            Mesh.Mesh(t.tessellate(0.02)).write(os.path.join(OUT_DIR, "tab.stl"))

    template_checks(adapters, w)
    doc.recompute()
    doc.saveAs(os.path.join(OUT_DIR, f"seimitsu_adapter{suffix}.FCStd"))


for suffix in VARIANTS:
    build(suffix)
print(f"adapter top {TOP_Z:.2f}, bottom {BOT_Z:.2f} under the stick ({TOP_Z - BOT_Z:.2f} thick, "
      f"{BOT_Z - POCKET_Z:.2f} under the plate) and {FOOT_Z:.2f} outside ({TOP_Z - FOOT_Z:.2f} thick), "
      f"ball bottom {PLATE_TOP + 27.5 - SHEET_T:.1f} mm above the sheet")
