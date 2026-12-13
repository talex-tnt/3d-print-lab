# Two-piece housing for the female end of a JAMMA extension: a Hirose-style 56-way edge
# connector with eared ends, the wires soldered to its back. It goes on the game board.
# The connector interface (body width/height, ear slot, front stops) is taken from
# "Straight JAMMA harness housing (Hirose ver)" by TDLinux (thingiverse.com/thing:6613811,
# CC BY), which fits the connector; the rest is new.
# - The connector ears sit in a slot across the housing: the front stops in front of the ears
#   take the pull when you unplug, the walls behind them take the push when you plug in.
# - Behind the connector the wire cavity narrows like a funnel and goes on into a snout,
#   to bring the outer wires to the centre where the bundle is tied; the exit edges are rounded.
# - Optional panel voltmeter on the snout: it reads the 5 V at the game board end.
# - Rear wings and grip grooves for pulling and pushing.
# - Zip-tie bridges in the tail (strain relief).
# - Engraved labels: PARTS SIDE / SOLDER SIDE and the power pins at the pin 1 end.
# - Closed with 4 x M3x12 button head screws (ISO 7380) + nuts, like the male housing.
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal: "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_female_housing.py
# All dimensions are in mm.
# Axes: X = along the pin row, Y = mating axis (connector mouth at Y=0, the game board
#       comes from -Y, wires leave at +Y), Z = up (Z=0 = mid-plane of the connector, which is
#       also the split plane of the two halves).

import math
import os
import FreeCAD as App
import Part
import Mesh

# ------------- PARAMETERS -------------
# --- connector (from the TDLinux housing, which fits it: check with a caliper) ---
CONN_W     = 119.0  # room for the connector body between the side walls
CONN_H     = 11.4   # room for the connector body, top to bottom
CONN_L     = 20.0   # connector depth from the mouth (behind it the cavity is WIRE_H high)
FRONT_STOP = 5.6    # front stops: from the mouth to the front face of the ears
EAR_SLOT   = 6.7    # slot for the ears (along Y); it runs across the whole housing
WIRE_H     = 12.0   # cavity height behind the connector (solder cups, wires)
STRAIGHT   = 32.0   # the cavity keeps the connector width up to here, then the funnel starts
# shim for a connector lower than CONN_H (an already printed housing): a flat plate under the
# connector body, with wings that go under the ears in the ear slot, so it can't slide.
# Print two, one in each half (keeps the connector centred), or one of double thickness.
SHIM_T     = 0.6    # thickness of one shim (two shims fill 2 x SHIM_T of the CONN_H room)
SHIM_CLR   = 0.2    # clearance to the walls of the pocket and of the ear slot
SHIM_EAR_X = 66.0   # half width over the shim wings (the ears are 133 mm: +-66.5)

# --- body ---
PLATE      = 2.4    # top and bottom plates over the connector (WIRE_H takes 0.3 off them behind it)
WALL_OUT   = 1.2    # plastic around the screw heads / nuts
TAIL       = 14.0   # body length behind STRAIGHT (funnel + zip ties)
FUNNEL_DEG = 36.0   # funnel angle on each side (same as the male housing)
SNOUT_L    = 20.0   # snout behind the body, same funnel angle (0 = no snout)
SNOUT_WALL = 2.4    # side walls of the snout
EXIT_ROUND = 1.5    # radius on the edges of the wire exit
WING       = 5.0    # rear wings: how far they stick out on each side
WING_L     = 12.0   # rear wings: length along Y
ROUND      = 2.0    # radius of the vertical corners
# concave cove on the two front corners: the housing is narrower right at the mouth, where it
# may meet other edge fingers next to the JAMMA ones. The front stops in front of the ears must
# stay: the cove only goes COVE_DEPTH back, at the outside wall.
COVE_WALL  = 1.2    # wall left beside the connector at the mouth (0 = no cove)
COVE_DEPTH = 3.0    # how far back the cove reaches at the outside wall
COVE_R     = 10.0   # radius of the cove
EAR_X      = 66.5   # half width over the connector ears (only for the front stop check)
GROOVES    = (22.0, 26.0, 30.0)  # grip grooves on top/bottom faces, Y from the mouth
GROOVE_W   = 2.0
GROOVE_D   = 0.8
GROOVE_X   = 80.0   # groove length

# --- zip ties (tie loops around a bridge of the plate) ---
TIE_X      = (-34.0, 0.0, 34.0)
TIE_SLOT_W = 2.2
TIE_SLOT_L = 4.5
TIE_BRIDGE = 5.0

# --- screws: M3x12 button head (ISO 7380) + hex nut ---
SCREW_LEN  = 12.0
SCREW_D    = 3.4    # clearance hole
HEAD_D     = 6.2    # counterbore for the head (its depth follows from SCREW_LEN)
NUT_AF     = 5.7    # nut across flats + clearance (pocket open on the bottom face, nut flush)
NUT_H      = 2.4
SCREW_END  = 0.2    # the screw tip stays this much inside the bottom face

# --- panel voltmeters: extra top halves with a window for the display ---
# The display is pushed through the window from inside, its PCB (wider than the display)
# stops against the inside of the top plate and stays in the cavity, over the wire bundle.
# disp = display height above its PCB, total = whole module height (display + PCB + parts
# or solder on the back), pcb = PCB footprint with the ears (only for the interference check).
VOLTMETERS = {
    "small": dict(w=22.5, h=10.0, disp=6.0, total=7.0, pcb=(30.0, 12.0)),   # 0.28", 2 wires
    "large": dict(w=22.5, h=14.0, disp=7.0, total=10.0, pcb=(30.0, 15.0)),  # 0.36", 3 wires (DSN-DVM-368)
}
VM_CLR     = 0.15   # window clearance on each side (press fit of the display)
VM_CHAMFER = 0.4    # chamfer of the window on the outer face
VM_X       = 0.0
VM_Y       = None   # None: middle of the snout

# --- engraved labels ---
# Read with the wires towards you and the mouth pointing away. The game board goes in with its
# parts side (pins 1-28) up; seen that way, pin 1 is on the LEFT = +X here.
LABEL_DEPTH = 0.6
LABEL_FONT  = "Ubuntu-B.ttf"   # from FreeCAD's fonts folder, or a full path to a .ttf
SIDE_LABELS = {                # face: [(text, cap height)], centred over the connector
    "top":    [("PARTS SIDE", 5.0), ("COMPONENT SIDE - TOP", 2.6)],
    "bottom": [("SOLDER SIDE", 5.0), ("BOTTOM", 2.6)],
}
SIDE_LABEL_Y = 10.0
POWER_LABELS = {               # at the pin 1 / pin A end
    "top":    [("1-2 GND", 2.8), ("3-4 +5V", 2.8), ("6 +12V", 2.8)],
    "bottom": [("A-B GND", 2.8), ("C-D +5V", 2.8), ("F +12V", 2.8)],
}
POWER_LABEL_POS = None         # (x, y) centre, None: automatic

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# --------------------------------------

TAN = math.tan(math.radians(FUNNEL_DEG))
C = CONN_W / 2                              # cavity half width over the connector
Z_TOP = CONN_H / 2 + PLATE
Z_BOT = -Z_TOP
EAR_Y0, EAR_Y1 = FRONT_STOP, FRONT_STOP + EAR_SLOT
Y1 = STRAIGHT + TAIL                        # back of the body (back face of the wings)
Y2 = Y1 + SNOUT_L                           # wire exit
F1 = C - TAN * TAIL                         # cavity half width at Y1
F2 = F1 - TAN * SNOUT_L                     # cavity half width at the exit
SCREW_X = C + WALL_OUT + HEAD_D / 2
OUT_W = 2 * (SCREW_X + max(HEAD_D / 2, NUT_AF / 2) + WALL_OUT)
FRONT_SCREW_Y = EAR_Y1 + WALL_OUT + NUT_AF / math.sqrt(3)
SCREW_Y = (FRONT_SCREW_Y, Y1 - WING_L / 2)
TIE_Y = STRAIGHT + TAIL / 2
HEAD_FLOOR = Z_BOT + SCREW_END + SCREW_LEN
PIN1_SIDE = +1                              # pin 1 / A end is at +X


def box(x0, y0, z0, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x0, y0, z0))


def cyl(x, y, z0, d, h):
    return Part.makeCylinder(d / 2, h, App.Vector(x, y, z0))


def prism(pts, z0, h):
    v = [App.Vector(x, y, z0) for x, y in pts]
    return Part.Face(Part.makePolygon(v + [v[0]])).extrude(App.Vector(0, 0, h))


def hexagon(x, y, z0, h):
    r = NUT_AF / math.sqrt(3)
    pts = [(x + r * math.cos(math.radians(30 + 60 * i)),
            y + r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    return prism(pts, z0, h)


def font_path():
    if os.path.isabs(LABEL_FONT):
        return LABEL_FONT
    for d in (os.path.join(App.getResourceDir(), "..", "fonts"), os.path.join(App.getResourceDir(), "fonts"),
              "/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/dejavu"):
        f = os.path.normpath(os.path.join(d, LABEL_FONT))
        if os.path.exists(f):
            return f
    raise FileNotFoundError(LABEL_FONT)


def text_faces(txt, cap):
    # makeWireString's size is not the letter height: scale on a capital H
    f = font_path()
    ref = Part.Compound(Part.makeWireString("H", f, 10.0, 0)[0]).BoundBox.YLength
    faces = [Part.Face(ch, "Part::FaceMakerBullseye") for ch in Part.makeWireString(txt, f, 10.0, 0) if ch]
    c = Part.Compound(faces)
    c.scale(cap / ref)
    return c


def label_block(lines):
    parts, y = [], 0.0
    for txt, cap in lines:
        c = text_faces(txt, cap)
        c.translate(App.Vector(-c.BoundBox.Center.x, y - cap, 0))
        parts.append(c)
        y -= cap * 1.6
    blk = Part.Compound(parts)
    bb = blk.BoundBox
    blk.translate(App.Vector(-bb.Center.x, -bb.Center.y, 0))
    return blk


def engrave(body, lines, x, y, face):
    blk = label_block(lines)
    if face == "top":        # seen from above, wires towards the reader: turn it 180 deg
        blk.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180)
        z0, dz = Z_TOP - LABEL_DEPTH, LABEL_DEPTH + 1
    else:                    # seen from below after rolling the part over its long axis
        blk = blk.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))
        z0, dz = Z_BOT - 1, LABEL_DEPTH + 1
    blk.translate(App.Vector(x, y, z0))
    return body.cut(Part.makeCompound([f.extrude(App.Vector(0, 0, dz)) for f in blk.Faces]))


def cove_center():
    # circle of radius COVE_R through (C + COVE_WALL, 0) and (OUT_W / 2, COVE_DEPTH), centre in front
    x0, y0, x1, y1 = C + COVE_WALL, 0.0, OUT_W / 2, COVE_DEPTH
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    k = math.sqrt(COVE_R ** 2 - (L / 2) ** 2)
    return mx + dy / L * k, my - dx / L * k


def cove_y(x):
    # how far back the cove reaches at half width x (0 where it doesn't)
    xc, yc = cove_center()
    return max(0.0, yc + math.sqrt(max(0.0, COVE_R ** 2 - (x - xc) ** 2))) if abs(x - xc) < COVE_R else 0.0


def outer():
    h = Z_TOP - Z_BOT
    body = box(-OUT_W / 2, 0, Z_BOT, OUT_W, Y1, h)
    body = body.fuse(box(-OUT_W / 2 - WING, Y1 - WING_L, Z_BOT, OUT_W + 2 * WING, WING_L, h))
    if SNOUT_L > 0:
        a, b = F1 + SNOUT_WALL, F2 + SNOUT_WALL
        body = body.fuse(prism([(-a, Y1 - 1), (a, Y1 - 1), (b, Y2), (-b, Y2)], Z_BOT, h))
    body = body.removeSplitter()
    vert = [e for e in body.Edges
            if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > h - 0.01]
    body = body.makeFillet(ROUND, vert)
    if COVE_WALL > 0:
        for sx in (-1, 1):
            xc, yc = cove_center()
            body = body.cut(cyl(sx * xc, yc, Z_BOT - 1, 2 * COVE_R, h + 2))
    for g in GROOVES:
        for z in (Z_TOP - GROOVE_D, Z_BOT):
            body = body.cut(box(-GROOVE_X / 2, g - GROOVE_W / 2, z, GROOVE_X, GROOVE_W, GROOVE_D))
    return body


def cavity():
    conn = box(-C, -1, -CONN_H / 2, 2 * C, CONN_L + 1, CONN_H)
    right = [(C, CONN_L - 0.01), (C, STRAIGHT), (F1, Y1)] + ([(F2, Y2)] if SNOUT_L > 0 else []) + [(F2, Y2 + 1)]
    wires = prism(right + [(-x, y) for x, y in reversed(right)], -WIRE_H / 2, WIRE_H)
    return conn.fuse(wires).removeSplitter()


def round_exit(body):
    def exit_edges(shape, horizontal):
        out = []
        for e in shape.Edges:
            p = [v.Point for v in e.Vertexes]
            if len(p) != 2 or any(abs(q.y - Y2) > 1e-6 for q in p):
                continue
            if not all(abs(q.x) <= F2 + 1e-6 and abs(q.z) <= WIRE_H / 2 + 1e-6 for q in p):
                continue
            if (abs(p[0].z - p[1].z) < 1e-6) == horizontal:
                out.append(e)
        return out

    def fillet(shape, r, edges):
        try:
            f = shape.makeFillet(r, edges)
            return f if f.isValid() else None
        except Exception:
            return None
    f = fillet(body, EXIT_ROUND, exit_edges(body, True) + exit_edges(body, False))
    if f is not None:
        return f
    f = fillet(body, EXIT_ROUND, exit_edges(body, True))
    if f is None:
        print("exit rounding failed")
        return body
    for r in (1.0, 0.6):
        g = fillet(f, r, exit_edges(f, False))
        if g is not None:
            return g
    print("exit rounding: sides left sharp")
    return f


def common_cuts(body):
    body = body.cut(cavity())
    body = round_exit(body)
    # slot for the connector ears, across the whole housing (open on the sides)
    big = OUT_W + 2 * WING + 10
    body = body.cut(box(-big / 2, EAR_Y0, -CONN_H / 2, big, EAR_SLOT, CONN_H))
    for tx in TIE_X:
        for sx in (-1, 1):
            x = tx + sx * (TIE_BRIDGE / 2 + TIE_SLOT_W / 2)
            body = body.cut(box(x - TIE_SLOT_W / 2, TIE_Y - TIE_SLOT_L / 2, Z_BOT - 1,
                                TIE_SLOT_W, TIE_SLOT_L, Z_TOP - Z_BOT + 2))
    for sx in (-1, 1):
        for y in SCREW_Y:
            x = sx * SCREW_X
            body = body.cut(cyl(x, y, Z_BOT - 1, SCREW_D, Z_TOP - Z_BOT + 2))
            body = body.cut(cyl(x, y, HEAD_FLOOR, HEAD_D, Z_TOP))
            body = body.cut(hexagon(x, y, Z_BOT - 1, NUT_H + 1))
    return body


def halves():
    full = common_cuts(outer())
    big = 400
    bottom = full.common(box(-big / 2, -big / 2, Z_BOT - 1, big, big, -Z_BOT + 1))
    top = full.common(box(-big / 2, -big / 2, 0, big, big, Z_TOP + 1))
    px, py = POWER_LABEL_POS or (PIN1_SIDE * (GROOVE_X / 2 + SCREW_X - HEAD_D / 2) / 2, (GROOVES[0] + GROOVES[-1]) / 2)
    top = engrave(engrave(top, SIDE_LABELS["top"], 0, SIDE_LABEL_Y, "top"), POWER_LABELS["top"], px, py, "top")
    bottom = engrave(engrave(bottom, SIDE_LABELS["bottom"], 0, SIDE_LABEL_Y, "bottom"),
                     POWER_LABELS["bottom"], px, py, "bottom")
    return bottom.removeSplitter(), top.removeSplitter()


def vm_window(vm):
    w, h = vm["w"] / 2 + VM_CLR, vm["h"] / 2 + VM_CLR
    y = VM_Y if VM_Y is not None else (Y1 + Y2) / 2
    cut = box(VM_X - w, y - h, 0, 2 * w, 2 * h, Z_TOP + 1)
    c = VM_CHAMFER

    def rect(a, b, z):
        v = [App.Vector(VM_X + sx * a, y + sy * b, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return Part.makePolygon(v + [v[0]])
    return cut.fuse(Part.makeLoft([rect(w, h, Z_TOP - c), rect(w + c + 0.01, h + c + 0.01, Z_TOP + 0.01)], True))


def vm_module(vm):
    y = VM_Y if VM_Y is not None else (Y1 + Y2) / 2
    ceil = WIRE_H / 2
    d = box(VM_X - vm["w"] / 2, y - vm["h"] / 2, ceil, vm["w"], vm["h"], vm["disp"])
    px, py = vm["pcb"]
    back = vm["total"] - vm["disp"]
    return d.fuse(box(VM_X - px / 2, y - py / 2, ceil - back, px, py, back))


def connector():
    # envelope of the connector (ears 133 mm long as the TDLinux housing allows)
    body = box(-C + 0.3, 0, -CONN_H / 2 + 0.2, CONN_W - 0.6, CONN_L - 0.5, CONN_H - 0.4)
    ears = box(-66.5, EAR_Y0 + 0.2, -CONN_H / 2 + 0.2, 133.0, EAR_SLOT - 0.4, CONN_H - 0.4)
    return body.fuse(ears)


def shim():
    # in place on the floor of the bottom half (the top half's one is the mirror image)
    z0 = -CONN_H / 2
    w = box(-C + SHIM_CLR, 0, z0, CONN_W - 2 * SHIM_CLR, CONN_L - SHIM_CLR, SHIM_T)
    w = w.fuse(box(-SHIM_EAR_X, EAR_Y0 + SHIM_CLR, z0, 2 * SHIM_EAR_X, EAR_SLOT - 2 * SHIM_CLR, SHIM_T))
    return w.removeSplitter()


def screws():
    return [cyl(sx * SCREW_X, y, HEAD_FLOOR - SCREW_LEN, 3.0, SCREW_LEN) for sx in (-1, 1) for y in SCREW_Y]


b, t = halves()
k = connector()
print(f"outside {OUT_W + 2 * WING:.1f} x {Y2:.1f} x {Z_TOP - Z_BOT:.1f} mm (body {OUT_W:.1f} wide)")
if COVE_WALL > 0:
    print(f"front cove: {2 * (C + COVE_WALL):.1f} wide at the mouth, full width {COVE_DEPTH:.1f} back; "
          f"front stop left in front of the ears: {FRONT_STOP - cove_y(EAR_X):.2f} at their outer end, "
          f"{FRONT_STOP - cove_y(C):.2f} at their inner end")
print(f"connector room {CONN_W} x {CONN_H}, ear slot Y {EAR_Y0}..{EAR_Y1}; cavity {2 * F1:.1f} wide at the back "
      f"of the body, wire exit {2 * F2:.1f} wide ({2 * (F2 + SNOUT_WALL):.1f} outside)")
print(f"screws x=+-{SCREW_X:.2f}, y={SCREW_Y[0]:.1f} / {SCREW_Y[1]:.1f}; counterbore {Z_TOP - HEAD_FLOOR:.1f} deep, "
      f"M{SCREW_LEN:.0f} tip at {HEAD_FLOOR - SCREW_LEN:.2f}, nut {Z_BOT:.2f}..{Z_BOT + NUT_H:.2f}")
print("valid:", b.isValid(), t.isValid(),
      "| overlap halves:", round(b.common(t).Volume, 3),
      "| connector vs halves:", round(k.common(b).Volume, 3), round(k.common(t).Volume, 3),
      "| screws vs halves:", round(sum(s.common(b).Volume + s.common(t).Volume for s in screws()), 3))

sh = shim()
print(f"shim {2 * SHIM_EAR_X:.1f} x {CONN_L - SHIM_CLR:.1f} x {SHIM_T} mm: two of them leave "
      f"{CONN_H - 2 * SHIM_T:.1f} mm for the connector | valid: {sh.isValid()} | shim vs bottom/top: "
      f"{round(sh.common(b).Volume, 3)} "
      f"{round(sh.mirror(App.Vector(0, 0, 0), App.Vector(0, 0, 1)).common(t).Volume, 3)}")

tops = {"top": t}
refs = []
for name, vm in VOLTMETERS.items():
    tv = t.cut(vm_window(vm)).removeSplitter()
    m = vm_module(vm)
    tops[f"top_vm_{name}"] = tv
    refs.append((f"Voltmeter_{name}_reference", m))
    print(f"voltmeter {name}: window {vm['w'] + 2 * VM_CLR:.2f} x {vm['h'] + 2 * VM_CLR:.2f}, display "
          f"{vm['disp'] - (Z_TOP - WIRE_H / 2):.1f} mm above the top face, "
          f"{m.BoundBox.ZMin + WIRE_H / 2:.1f} mm free under it | valid: {tv.isValid()} | module vs top/bottom: "
          f"{round(m.common(tv).Volume, 3)} {round(m.common(b).Volume, 3)}")

doc = App.newDocument("JammaFemaleHousing")
objs = [("Bottom", b)] + [(n.replace("top", "Top"), s) for n, s in tops.items()] \
    + [("Shim", sh), ("Connector_reference", k)] + refs
for name, shp in objs:
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
    if App.GuiUp and (name.startswith("Top_vm") or name.startswith("Voltmeter")):
        o.Visibility = False
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "jamma_female_housing.FCStd"))

# print orientation: both halves on their flat outer face, cavity up
bp = b.copy()
bp.translate(App.Vector(0, 0, -Z_BOT))
Mesh.Mesh(bp.tessellate(0.02)).write(os.path.join(OUT_DIR, "bottom.stl"))
print("bottom.stl", bp.BoundBox)
sp = sh.copy()
sp.translate(App.Vector(0, 0, CONN_H / 2))
Mesh.Mesh(sp.tessellate(0.02)).write(os.path.join(OUT_DIR, "shim.stl"))
print("shim.stl", sp.BoundBox)
for name, shp in tops.items():
    tp = shp.copy()
    tp.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
    tp.translate(App.Vector(0, 0, Z_TOP))
    Mesh.Mesh(tp.tessellate(0.02)).write(os.path.join(OUT_DIR, f"{name}.stl"))
    print(f"{name}.stl", tp.BoundBox)


# ------------- section sheet (sections.png) -------------
def section_sheet(path, panels, xlim):
    """Sections through the model: panels = [dict(title, axis 'z'|'y', val, objs=[(shape, colour, alpha)], ylim[, xlim, h])]."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
    except ImportError:
        print("matplotlib missing: sections.png not updated")
        return
    big = 1000

    def cut(shape, axis, val):
        if axis == "z":
            pts, ax = [(-big, -big, val), (big, -big, val), (big, big, val), (-big, big, val)], (0, 1)
        else:
            pts, ax = [(-big, val, -big), (big, val, -big), (big, val, big), (-big, val, big)], (0, 2)
        v = [App.Vector(*q) for q in pts]
        return shape.common(Part.Face(Part.makePolygon(v + [v[0]]))), ax

    n = len(panels)
    hs = [p.get("h", 1.0) for p in panels]
    fig, axs = plt.subplots(n, 1, figsize=(10, sum(hs) * 3.3), gridspec_kw={"height_ratios": hs})
    for a, p in zip(axs, panels):
        for shape, colour, alpha in p["objs"]:
            sec, ax = cut(shape, p["axis"], p["val"])
            for f in sec.Faces:
                verts, codes = [], []
                for w in [f.OuterWire] + [w for w in f.Wires if not w.isSame(f.OuterWire)]:
                    xy = [(q[ax[0]], q[ax[1]]) for q in w.discretize(Deflection=0.02)]
                    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1]))
                    if (area > 0) != w.isSame(f.OuterWire):
                        xy = xy[::-1]
                    verts += xy + [xy[0]]
                    codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 1) + [Path.CLOSEPOLY]
                a.add_patch(PathPatch(Path(verts, codes), facecolor=colour, edgecolor="#333", lw=0.4, alpha=alpha))
        a.set_aspect("equal")
        a.set_xlim(*p.get("xlim", xlim))
        a.set_ylim(*p["ylim"])
        a.grid(alpha=0.3)
        a.set_title(p["title"], fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    print("sections.png written")


G, L, CON, VMC = "#808080", "#a6a6a6", "#9ecae1", "#e57373"
tl, vl = tops.get("top_vm_large", tops["top"]), dict(refs).get("Voltmeter_large_reference")
section_sheet(os.path.join(OUT_DIR, "sections.png"), [
    dict(title="bottom half, section Z=-3 (connector, ear slot, front cove, funnel, snout) + connector (blue)",
         axis="z", val=-3, objs=[(b, G, 1), (k, CON, 0.8)], ylim=(-2, Y2 + 2)),
    dict(title="front corner close-up, section Z=-3: cove, front stop in front of the ear, front screw",
         axis="z", val=-3, objs=[(b, G, 1), (k, CON, 0.8)], xlim=(45, 75), ylim=(-2, 22), h=0.8),
    dict(title="top_vm_large: labels, voltmeter window + voltmeter (red), drawn mouth down",
         axis="z", val=Z_TOP - LABEL_DEPTH / 2, objs=[(tl, L, 1)] + ([(vl, VMC, 0.8)] if vl else []), ylim=(-2, Y2 + 2)),
    dict(title="bottom half: engraved labels (seen from above, through the part)", axis="z",
         val=Z_BOT + LABEL_DEPTH / 2, objs=[(b, G, 1)], ylim=(-2, Y2 + 2)),
    dict(title="section Y=9 (XZ) through the ear slot", axis="y", val=9, h=0.45,
         objs=[(tops["top"], L, 1), (b, G, 1), (k, CON, 0.8)], ylim=(-10, 10)),
    dict(title=f"section Y={SCREW_Y[0]:.1f} (XZ) through the connector and the front screws", axis="y",
         val=SCREW_Y[0], h=0.45, objs=[(tops["top"], L, 1), (b, G, 1), (k, CON, 0.8)], ylim=(-10, 10)),
    dict(title="section Y=56 (XZ) through the snout and the large voltmeter", axis="y", val=56, h=0.55,
         objs=[(tl, L, 1), (b, G, 1)] + ([(vl, VMC, 0.8)] if vl else []), ylim=(-10, 15)),
], (-76, 76))
