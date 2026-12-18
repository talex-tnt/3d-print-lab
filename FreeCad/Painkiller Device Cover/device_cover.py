# Snap-on front cover for a handheld stimulator remote (Curonix PDBT-869-2A), replica of the
# original black cover, made longer at the USB end so it also covers the micro-USB -> USB-C
# adapter plugged into the device.
#
# The original cover: a front plate with a raised oval dome around the 3 buttons (+, power, -),
# side walls that wrap the device and small inward hooks that snap behind a step on its sides.
# The short ends are open in the middle (antenna SMA connector on one end, USB on the other).
# The new part: the whole cover is longer at the USB end, full width, up to the adapter's USB-C
# face. The extension is solid and strongly rounded: big radius at its far corners and almost
# round underneath, around the adapter. Inside it a closed tunnel holds the adapter. Fit order: snap the cover onto the device first, then push the adapter in
# through the tunnel entry at the far end, into the device's micro-USB port.
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" device_cover.py
# All dimensions are in mm. Those marked (measured) come from caliper photos in new/, the others
# are estimated from photos: see schema.png.
#
# Coordinates: X = along the device (+X = USB end), Y = across, Z = thickness
# (+Z = towards the buttons). Z = 0 is the device front face (= inner face of the cover plate).
# Origin = centre of the device.

import math
import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
# --- cover outside (measured on the original with a caliper) ---
COVER_L    = 81.7     # length (measured)
COVER_W    = 53.9     # width (measured)
COVER_H    = 12.1     # depth: from the flat front face to the bottom of the hooks (measured)
TOTAL_H    = 17.4     # depth including the dome (measured)
END_FLAT   = 43.0     # straight part of each short end (measured): the corners take the rest
END_GAP    = 33.0     # opening in the middle of each short end (measured; wall removed there)
GAP_R      = 3.5      # its top corners are rounded: the opening is an arch under the plate
WALL       = 1.6      # side wall thickness (measured)
LIP_T      = 1.1      # hook thickness (Z), under the step on the device (measured)

PLATE      = 1.6      # front plate thickness
LIP_IN     = 1.0      # how far the corner hooks reach in over the step
TAB_LIP_IN = 2.0      # same for the 4 flexible side tabs under the slots: a bit longer than the
                      # original (1.0) so they still grip if the print comes out slightly wide
TAB_LIP_IN_ANT = 3.0  # the 2 tabs on the antenna half: 1 mm longer still, the cover lifted there
LIP_LEAD   = 0.25     # hook overhang at its lower (leading) edge: the slope helps it slide on
CORNER_HOOK = 9.0     # length of the corner hooks along the long sides, from the ends
CLEAR      = 0.15     # gap per side between the device and the walls (for the adapter position)

# --- slots in the plate over the side hooks (they let the hooks flex) ---
SLOT_OUT   = 57.8     # between the outer ends of the 2 slots on a side (measured)
SLOT_INN   = 37.9     # between their inner ends (measured; slot length (57.8-37.9)/2 = 10.0 also measured)
SLOT_D     = 4.2      # how far the slot goes in from the edge (Y)

# --- shape of the face, seen from the end (fitted to the end photo) ---
ARCH_R     = 95.0     # the face is a wide arch across the width, this radius (straight along the length)
SHOULDER_R = 4.5      # it turns down into the long walls through big rounded shoulders
END_R      = (4.5, 3.5)   # rounding of the top edge at the short ends: along X, down Z (side photo)

# --- raised ellipse around the buttons ---
DOME_BASE  = (66.0, 47.8)   # ellipse where it rises from the plate (X, Y), clearly visible from above
DOME_N     = 6.0            # profile z = H * (1 - r^N), r = 0 middle .. 1 base: convex all the way,
                            # crisp at the base, rounded over the top where the openings are
DOME_SKIN  = 1.2            # thickness (vertical): 3 perimeters of 0.4
DOME_LOWER = 1.6            # the print had ~1 mm too much room over the buttons (with 1.8 skin), and the
                            # skin is now 0.6 thinner from the top: dome this much
                            # lower than the measured total height

# --- button opening: 2 side lobes + the power button opening inside a ring ---
OPEN       = (54.0, 32.0)   # outer oval of the opening (X, Y)
RING_OUT   = (20.4, 24.4)   # ring around the power button, outside (X measured, Y estimated)
RING_BAND  = 1.9            # ring width
BRIDGE_W   = 14.0           # width (X) of the plate between the lobe tips, above and below the ring
LOBE_R     = 3.0            # rounding of the lobe tips

# --- micro-USB -> USB-C adapter (deleyCON) ---
ADP_W      = 12.4     # adapter width (Y)
ADP_T      = 6.5      # adapter thickness (Z)
ADP_OUT    = 21.0     # how far the adapter sticks out past the device end
ADP_TOP    = -3.2     # Z of the adapter's front face (below the device front face): the device's
                      # micro-USB sits low, towards its back (photos: centre ~6.4 below the front face)
ADP_Y      = 0.0      # adapter centre across the device

# --- extension of the cover over the adapter ---
HOOD_CLR   = 0.4      # clearance at the adapter's sides
HOOD_CLR_T = 1.0      # clearance above it   } generous vertical play: the micro-USB plug lines the
HOOD_CLR_B = 1.0      # clearance under it   } adapter up with the port by itself (a shim can take it up)
STOP_GAP   = 0.3      # the tunnel goes on this much past the adapter's USB-C face, then a stop wall:
STOP_T     = 1.5      # its thickness: the adapter hits it when the USB-C cable is pulled
STOP_W     = 10.4     # opening in it for the USB-C plug: catches (ADP_W - STOP_W) / 2 of the adapter
                      # on each side, the plug's plastic body must fit through
STOP_R     = 1.0      # rounding of the opening's corners
HOOD_ENTRY = 0.5      # chamfer around the opening, outside
TUNNEL_R   = 1.2      # rounding of the tunnel's upper inside edges
EXT_PLAN_R = 14.0     # radius of the extension's far corners, seen from the front
EXT_BELOW  = 3.5      # past the device end the underside goes this much below the walls (middle),
                      # following the device's back: same arch and shoulders as the face, mirrored
EXT_BLEND  = 5.0      # length over which the underside changes from flat to that shape
EXT_STEP   = 0.3      # share of EXT_BELOW it drops at once, at the device end
EXT_TIP_R  = 3.5      # rounding of the top and bottom edges at the far end
BUILD_EXTENSION = True  # False = plain replica of the original (used to compare with the photos)

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# ------------------------------------------------------------------------

OUT_L, OUT_W = COVER_L, COVER_W
OUT_R = (COVER_W - END_FLAT) / 2                 # plan corner radius, from the straight end
IN_L, IN_W = OUT_L - 2 * WALL, OUT_W - 2 * WALL
IN_R = max(OUT_R - WALL, 0.5)
DEV_L = IN_L - 2 * CLEAR                         # device length (only used to place the adapter)
DEPTH = COVER_H - PLATE - LIP_T                  # from the device face down to the step under the hooks
DOME_H = TOTAL_H - COVER_H - DOME_LOWER          # dome height above the flat face
SLOT_X = (SLOT_OUT + SLOT_INN) / 4               # slot centre, from the middle
SLOT_L = (SLOT_OUT - SLOT_INN) / 2
RING_IN = (RING_OUT[0] - 2 * RING_BAND, RING_OUT[1] - 2 * RING_BAND)
Z_BED = -(DEPTH + LIP_T)          # bottom of the walls (on the print bed)
Z_TOP = PLATE
X_END = IN_L / 2                  # device end (USB side, +X)
X_FACE = DEV_L / 2 + ADP_OUT                    # the adapter's USB-C face
HOOD_END = X_FACE + STOP_GAP + STOP_T           # far end of the extended cover
HOOD_IN_W = ADP_W + 2 * HOOD_CLR
HOOD_CEIL = ADP_TOP + HOOD_CLR_T  # tunnel ceiling
floor_top = ADP_TOP - ADP_T - HOOD_CLR_B
BIG = 400.0


def rrect(l, w, r, z=0.0):
    """Rounded rectangle wire centred on the origin, at height z."""
    f = Part.makePlane(l, w, V(-l / 2, -w / 2, z))
    if r <= 0:
        return f.OuterWire
    return f.OuterWire.makeOffset2D(-r, 0).makeOffset2D(r, 0)


def prism(l, w, r, z0, z1):
    return Part.Face(rrect(l, w, r, z0)).extrude(V(0, 0, z1 - z0))


def ellipse(ax, z=0.0, cx=0.0):
    a, b = ax[0] / 2, ax[1] / 2
    if a >= b:
        e = Part.Ellipse(V(cx, 0, z), a, b)
    else:
        e = Part.Ellipse(V(cx, 0, z), b, a)
        e.rotate(App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), 90), V(cx, 0, z)))
    return Part.Wire(e.toShape())


def ell_prism(ax, z0, z1):
    return Part.Face(ellipse(ax, z0)).extrude(V(0, 0, z1 - z0))


Z_HI = Z_TOP + DOME_H + 2         # above everything


def arch_drop(y):
    """How far the arched face is below its middle, at Y (without the shoulders)."""
    return ARCH_R - math.sqrt(max(ARCH_R ** 2 - y * y, 0))


def end_profile(w, top, arch_r, rt, rb, zb):
    """Points of a cross-section, seen from the end: arch of radius arch_r with its top at `top`,
    shoulders of radius rt down into vertical sides at +-w/2, bottom at zb with corners rb.
    Returns the shoulder centre z too (where the vertical side ends)."""
    za = top - arch_r
    yc = w / 2 - rt
    zc = za + math.sqrt((arch_r - rt) ** 2 - yc ** 2)
    k = arch_r / (arch_r - rt)
    ty, tz = yc * k, za + (zc - za) * k                     # shoulder meets the arch here
    th = math.atan2(tz - zc, ty - yc)
    mid = (yc + rt * math.cos(th / 2), zc + rt * math.sin(th / 2))
    return dict(yc=yc, zc=zc, ty=ty, tz=tz, mid=mid, top=top, w=w, rt=rt, rb=rb, zb=zb)


def section(x, w, top, arch_r, rt, rb, zb):
    """Closed cross-section wire at X (see end_profile)."""
    p = end_profile(w, top, arch_r, rt, rb, zb)
    P = lambda y, z: V(x, y, z)
    L = lambda a, b: Part.LineSegment(a, b).toShape()
    A = lambda a, m, b: Part.Arc(a, m, b).toShape()
    y1, c = w / 2, 1 - math.sqrt(0.5)
    zs = p["zc"]
    e = []
    if rb > 0.05:
        e += [L(P(-y1 + rb, zb), P(y1 - rb, zb)), A(P(y1 - rb, zb), P(y1 - rb * c, zb + rb * c), P(y1, zb + rb))]
        z_low = zb + rb
    else:
        e += [L(P(-y1, zb), P(y1, zb))]
        z_low = zb
    if zs - z_low > 0.01:
        e.append(L(P(y1, z_low), P(y1, zs)))
    e += [A(P(y1, zs), P(p["mid"][0], p["mid"][1]), P(p["ty"], p["tz"])),
          A(P(p["ty"], p["tz"]), P(0, top), P(-p["ty"], p["tz"])),
          A(P(-p["ty"], p["tz"]), P(-p["mid"][0], p["mid"][1]), P(-y1, zs))]
    if zs - z_low > 0.01:
        e.append(L(P(-y1, zs), P(-y1, z_low)))
    if rb > 0.05:
        e.append(A(P(-y1, zb + rb), P(-y1 + rb * c, zb + rb * c), P(-y1 + rb, zb)))
    return Part.Wire(e)


def section2(x, w, top, arch_r, rt, bot, barch_r, rs):
    """Closed cross-section wire at X: the top as in `section`, the bottom the same shape upside
    down (arch barch_r with its lowest point at bot, shoulders rs). Returns (wire, vertical side)."""
    p = end_profile(w, top, arch_r, rt, 0, 0)
    q = end_profile(w, -bot, barch_r, rs, 0, 0)
    P = lambda y, z: V(x, y, z)
    L = lambda a, b: Part.LineSegment(a, b).toShape()
    A = lambda a, m, b: Part.Arc(a, m, b).toShape()
    y1, zt, zb = w / 2, p["zc"], -q["zc"]
    e = [A(P(-q["ty"], -q["tz"]), P(0, bot), P(q["ty"], -q["tz"])),
         A(P(q["ty"], -q["tz"]), P(q["mid"][0], -q["mid"][1]), P(y1, zb)),
         L(P(y1, zb), P(y1, zt)),
         A(P(y1, zt), P(p["mid"][0], p["mid"][1]), P(p["ty"], p["tz"])),
         A(P(p["ty"], p["tz"]), P(0, top), P(-p["ty"], p["tz"])),
         A(P(-p["ty"], p["tz"]), P(-p["mid"][0], p["mid"][1]), P(-y1, zt)),
         L(P(-y1, zt), P(-y1, zb)),
         A(P(-y1, zb), P(-q["mid"][0], -q["mid"][1]), P(-q["ty"], -q["tz"]))]
    return Part.Wire(e), zt - zb


def plan_width(x, l, w, r):
    """Width of a rounded rectangle (l x w, corners r) at X."""
    d = abs(x) - (l / 2 - r)
    return w if d <= 0 else w - 2 * (r - math.sqrt(max(r * r - d * d, 0)))


def end_drop(d, rx, rz):
    """Drop of the top at distance d from the end (quarter ellipse rx x rz)."""
    return 0.0 if d >= rx else rz * (1 - math.sqrt(max(1 - ((rx - d) / rx) ** 2, 0)))


def xs_between(a, b, ends=6.0, fine=0.3, coarse=3.0):
    """Section positions: fine near both ends, coarse in the middle."""
    xs = set()
    x = a
    while x < b:
        xs.add(round(x, 4))
        x += fine if (x - a < ends or b - x < ends) else coarse
    xs.add(b)
    return sorted(xs)


x_far = HOOD_END if BUILD_EXTENSION else OUT_L / 2
ext_len = HOOD_END - X_END
x_s = OUT_L / 2 - OUT_R           # extension: full width from here (before the corner rounding)
x_arc = HOOD_END - EXT_PLAN_R


x_b0 = X_END + 0.05               # the underside leaves the flat bed here, right past the device end


def outer_section(x):
    s, rise = 0.0, 0.0
    if BUILD_EXTENSION and x > x_s:
        w = OUT_W if x <= x_arc else OUT_W - 2 * (EXT_PLAN_R - math.sqrt(max(EXT_PLAN_R ** 2 - (x - x_arc) ** 2, 0)))
        drop = end_drop(x_far - x, EXT_TIP_R, EXT_TIP_R)
        rise = drop
        t = min(max((x - x_b0) / EXT_BLEND, 0), 1)
        # 0 = flat underside, 1 = mirrored face shape. It starts with a small step right at the
        # device end (flush with the device's own back), so it is already below the tunnel floor
        s = 0.0 if t <= 0 else min(1.0, EXT_STEP + (1 - EXT_STEP) * (1 - (1 - t) ** 2))
    else:
        w = plan_width(x, OUT_L, OUT_W, OUT_R)
        drop = end_drop(x + OUT_L / 2, *END_R) + (0 if BUILD_EXTENSION else end_drop(OUT_L / 2 - x, *END_R))
    top = Z_TOP - drop
    rt = min(SHOULDER_R, w / 2 - 1.0)
    rs = min(0.6 + (SHOULDER_R - 0.6) * s, w / 2 - 1.0)
    barch = 1.0 / (s / ARCH_R + (1 - s) / 1e5)
    bot = Z_BED - EXT_BELOW * s + rise
    for _ in range(40):                               # keep a bit of straight side between the shoulders
        wire, side = section2(x, w, top, ARCH_R, rt, bot, barch, rs)
        if side >= 0.05:
            return wire
        bot -= 0.05 - side + 0.01
    raise ValueError("section at x=%.2f: no room for the shoulders" % x)


def inner_section(x):
    w = plan_width(x, IN_L, IN_W, IN_R)
    drop = end_drop(IN_L / 2 - abs(x), END_R[0] - WALL, max(END_R[1] - PLATE, 0.3))
    return section(x, w, 0.0 - drop, ARCH_R - PLATE, max(SHOULDER_R - WALL, 0.3), 0, Z_BED - 1)


# ---------------- shell: plate + walls, as lofts of cross-sections ----------------
xs_out = set(xs_between(-OUT_L / 2, x_far))
if BUILD_EXTENSION:
    xs_out |= {round(x_b0 + k * EXT_BLEND / 12, 4) for k in range(13)} | {round(x_b0 + 0.05, 4)}
body = Part.makeLoft([outer_section(x) for x in sorted(xs_out)], True, True)
room = Part.makeLoft([inner_section(x) for x in xs_between(-IN_L / 2, IN_L / 2)], True, True)   # the device
cover = body.cut(room)
outer = prism(OUT_L, OUT_W, OUT_R, Z_BED, Z_HI)       # plan outline (used to trim the hooks)

# open the middle of the antenna end (at the USB end the cover goes on, over the adapter): an arch
# under the plate, following its inside, with rounded top corners
def gap_cut(x0, dx):
    return Part.Face(section(x0, END_GAP, 0.0, ARCH_R - PLATE, GAP_R, 0, Z_BED - 1)).extrude(V(dx, 0, 0))


cover = cover.cut(gap_cut(-X_END + 0.01, -(WALL + 2)))
if not BUILD_EXTENSION:   # plain replica: open the USB end like the antenna end
    cover = cover.cut(gap_cut(X_END - 0.01, WALL + 2))


# ---------------- raised ellipse around the buttons ----------------
def dome_solid(ax, z_base, z_top):
    """Raised ellipse: profile z = z_base + (z_top - z_base) * (1 - r^DOME_N) turned around Z,
    then stretched to the ellipse ax. It reaches 3 mm below z_base, to sit into the plate."""
    pts = [V(r, 0, z_base + (z_top - z_base) * (1 - r ** DOME_N)) for r in [k / 40 for k in range(41)]]
    prof = Part.BSplineCurve(); prof.interpolate(pts)
    w = Part.Wire([prof.toShape(), Part.makeLine(V(1, 0, z_base), V(1, 0, z_base - 3)),
                   Part.makeLine(V(1, 0, z_base - 3), V(0, 0, z_base - 3)), Part.makeLine(V(0, 0, z_base - 3), pts[0])])
    sol = Part.Face(w).revolve(V(0, 0, 0), V(0, 0, 1), 360)
    m = App.Matrix(); m.scale(ax[0] / 2, ax[1] / 2, 1)
    return sol.transformGeometry(m)


# its base sits where the arched plate is lowest under it (the long sides): it meets the plate there
DOME_SINK = arch_drop(DOME_BASE[1] / 2)
cover = cover.fuse(dome_solid(DOME_BASE, Z_TOP - DOME_SINK, Z_TOP + DOME_H))
# hollow underneath, following it at DOME_SKIN
sh = 2 * DOME_SKIN + 1.0
cover = cover.cut(dome_solid((DOME_BASE[0] - sh, DOME_BASE[1] - sh), -DOME_SINK, Z_TOP + DOME_H - DOME_SKIN))
cover = cover.cut(room)   # its base reaches into the plate: keep the device's room clear

# button opening: 2 lobes (big oval minus the ring and the plate above/below it) + the ring's inside
zt = Z_HI + 1
open_cut = []
lobes = Part.Face(ellipse(OPEN, -1)).cut(Part.Face(ellipse(RING_OUT, -1))).cut(
    Part.makePlane(BRIDGE_W, OPEN[1] + 4, V(-BRIDGE_W / 2, -OPEN[1] / 2 - 2, -1)))
for f in lobes.Faces:
    w = f.OuterWire.makeOffset2D(-LOBE_R, 0).makeOffset2D(LOBE_R, 0)     # round the lobe tips
    open_cut.append(Part.Face(w).extrude(V(0, 0, zt + 1)))
open_cut.append(ell_prism(RING_IN, -1, zt))
cover = cover.cut(open_cut[0].fuse(open_cut[1:]))

# ---------------- slots in the plate over the side hooks ----------------
y_slot = OUT_W / 2 - 0.9 - SLOT_D / 2           # 0.9 mm of wall left outside
_p = end_profile(OUT_W, Z_TOP, ARCH_R, SHOULDER_R, 0, Z_BED)
z_slot = _p["zc"] + math.sqrt(max(SHOULDER_R ** 2 - (OUT_W / 2 - 0.9 - _p["yc"]) ** 2, 0)) - 1.0   # 1 mm below
                                                # the face at the slot's outer end
slots = []
for sx in (-SLOT_X, SLOT_X):
    for sy in (-1, 1):
        slot = Part.makeBox(SLOT_L, SLOT_D, Z_HI - z_slot, V(sx - SLOT_L / 2, -SLOT_D / 2, z_slot))
        slot = slot.makeFillet(min(SLOT_D, SLOT_L / 2) - 0.6,
                               [e for e in slot.Edges if e.BoundBox.ZLength > 1 and e.BoundBox.YMin < -0.1])
        slot.translate(V(0, y_slot, 0))
        if sy < 0:
            slot = slot.mirror(V(0, 0, 0), V(0, 1, 0))
        slots.append(slot)
        cover = cover.cut(slot)


# ---------------- hooks: an inward band at the bottom of the walls, kept only where wanted ----
def hook_band(reach):
    return prism(IN_L + 1, IN_W + 1, IN_R + 0.5, Z_BED, Z_BED + LIP_T).cut(
        Part.makeLoft([rrect(IN_L - 2 * LIP_LEAD, IN_W - 2 * LIP_LEAD, max(IN_R - LIP_LEAD, 0.5), Z_BED - 0.001),
                       rrect(IN_L - 2 * reach, IN_W - 2 * reach, max(IN_R - reach, 0.5), Z_BED + LIP_T + 0.001)],
                      True))


corner_zones, tab_zones = [], []
for sx in (-1, 1):
    # corner hooks: wrap the corner, from the end opening along the long side
    for sy in (-1, 1):
        x0 = OUT_L / 2 - CORNER_HOOK if sx > 0 else -OUT_L / 2 - 1
        y0 = END_GAP / 2 if sy > 0 else -OUT_W / 2 - 1
        corner_zones.append(Part.makeBox(CORNER_HOOK + 1, OUT_W / 2 - END_GAP / 2 + 1, 10, V(x0, y0, Z_BED - 1)))
    # flexible side tabs under the slots
    tab_zones.append(Part.makeBox(SLOT_L, OUT_W + 2, 10, V(sx * SLOT_X - SLOT_L / 2, -OUT_W / 2 - 1, Z_BED - 1)))
cover = cover.fuse(hook_band(LIP_IN).common(corner_zones[0].fuse(corner_zones[1:])).common(outer))
cover = cover.fuse(hook_band(TAB_LIP_IN_ANT).common(tab_zones[0]).common(outer))   # antenna half (-X)
cover = cover.fuse(hook_band(TAB_LIP_IN).common(tab_zones[1]).common(outer))       # USB half (+X)

# ---------------- tunnel for the adapter, closed all round, a stop wall at the far end -----------
# Fit order: plug the adapter into the device, then put the cover on (it flexes enough for the
# adapter to slip into the tunnel from inside). The stop keeps the adapter in when the cable is pulled.
tun = Part.makeBox(X_FACE + STOP_GAP - X_END + 0.01, HOOD_IN_W, HOOD_CEIL - floor_top,
                   V(X_END - 0.01, ADP_Y - HOOD_IN_W / 2, floor_top))
tun = tun.makeFillet(TUNNEL_R, [e for e in tun.Edges if e.BoundBox.XLength > 1 and e.BoundBox.ZMin > floor_top + 0.1])
# (only the top edges: the floor starts level with the underside at the device end, and rounded
#  floor edges there make the cut fail)
if BUILD_EXTENSION:
    v0 = cover.Volume
    cover = cover.cut(tun)
    if v0 - cover.Volume < 0.5 * tun.common(body).Volume:
        raise RuntimeError("the tunnel cut failed")
    hole = Part.makeBox(STOP_T + 2, STOP_W, HOOD_CEIL - floor_top, V(X_FACE + STOP_GAP - 0.01, ADP_Y - STOP_W / 2, floor_top))
    hole = hole.makeFillet(STOP_R, [e for e in hole.Edges if e.BoundBox.XLength > 1])
    v0 = cover.Volume
    cover = cover.cut(hole)
    if v0 - cover.Volume < 0.5 * hole.common(body).Volume:
        raise RuntimeError("the stop opening cut failed")


def yz_rect(x, grow):
    y0, y1 = ADP_Y - STOP_W / 2 - grow, ADP_Y + STOP_W / 2 + grow
    z0, z1 = floor_top - grow, HOOD_CEIL + grow
    return Part.makePolygon([V(x, y0, z0), V(x, y1, z0), V(x, y1, z1), V(x, y0, z1), V(x, y0, z0)])


if BUILD_EXTENSION and HOOD_ENTRY > 0:   # chamfer around the opening, guides the USB-C plug in
    cover = cover.cut(Part.makeLoft([yz_rect(HOOD_END - HOOD_ENTRY, 0),
                                     yz_rect(HOOD_END + 0.01, HOOD_ENTRY + 0.01)], True, True))
cover = cover.removeSplitter()

# ---------------- checks ----------------
bb = cover.optimalBoundingBox()
print("cover: X %.1f..%.1f  Y %.1f..%.1f  Z %.1f..%.1f" % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
print("original part %.1f x %.1f, corner R %.1f, inside %.1f x %.1f, depth %.1f (+ dome %.1f = %.1f)" % (
    OUT_L, OUT_W, OUT_R, IN_L, IN_W, COVER_H, DOME_H, COVER_H + DOME_H))
print("slots: %.1f long, centres at +-%.2f, ends at %.1f / %.1f, %.1f from the ends" % (
    SLOT_L, SLOT_X, SLOT_INN, SLOT_OUT, (OUT_L - SLOT_OUT) / 2))
print("extended length %.1f (+%.1f); stop wall %.1f thick, %.1f past the adapter, opening %.1f wide: "
      "catches %.1f per side" % (HOOD_END + OUT_L / 2, HOOD_END - OUT_L / 2, STOP_T, STOP_GAP, STOP_W, (ADP_W - STOP_W) / 2))
z_under = Z_BED - EXT_BELOW
print("tunnel %.1f x %.1f, floor %.1f (%.1f below the walls), ceiling %.1f thick" % (
    HOOD_IN_W, HOOD_CEIL - floor_top, floor_top - z_under, EXT_BELOW, Z_TOP - HOOD_CEIL))
if floor_top - z_under < 0.8:
    print("WARNING: tunnel floor thinner than 0.8 mm")
_p = end_profile(OUT_W, Z_TOP, ARCH_R, SHOULDER_R, 0, Z_BED)
print("raised ellipse %.1f high, profile 1 - r^%.0f, %.1f thick" % (DOME_H, DOME_N, DOME_SKIN))
print("face: arch R %.0f (%.1f lower at %.1f from the middle), shoulders R %.1f; long walls straight below %.1f "
      "(%.1f above the bottom)" % (ARCH_R, Z_TOP - _p["tz"], _p["ty"], SHOULDER_R, _p["zc"], _p["zc"] - Z_BED))
print("volume %.1f cm3, solid valid: %s" % (cover.Volume / 1000, cover.isValid()))

mesh = MeshPart.meshFromShape(Shape=cover, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
mesh.write(os.path.join(OUT_DIR, "device_cover.stl"))
print("wrote device_cover.stl", mesh.CountFacets, "facets")

doc = App.newDocument("DeviceCover")
doc.addObject("Part::Feature", "Cover").Shape = cover
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "device_cover.FCStd"))
