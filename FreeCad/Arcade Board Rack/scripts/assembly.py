# The whole rack assembled in the cabinet: plywood ledges, battens, saddles, dock strips, board holders
# and the boards (3 CPS1 + 3 System 12). The parts come from their own scripts, so this file always
# matches the STLs. Writes rack_assembly.FCStd (and prints where each board ends up).
#
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" assembly.py
# All dimensions are in mm.
#
# Cabinet coordinates: X = across (seen from the rear door, +X = left), Y = front to back
# (+Y = towards the front wall with the switcher), Z = up. Origin: floor, middle of the width, on the
# head line (the front end of the System 12 boards; shorter boards are centred between the battens).

import os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
V = App.Vector


def load(script, stop="# ---------------- checks"):
    ns = {"__file__": os.path.join(HERE, script), "__name__": "part"}
    exec(open(os.path.join(HERE, script)).read().split(stop)[0], ns)
    return ns


SAD = load("batten_saddle.py")
DOCK = load("dock_strip.py")
HOLD = load("board_holder.py")

# ------------- PARAMETERS (cabinet, partly estimated) -------------
INNER_W   = 665.0     # wall to wall = outer faces of the two ledges (measured 66.5 cm)
FLOOR_D   = 565.0     # floor depth, front wall to rear door (measured 56.5 cm)
ROW_START = 96.4      # front wall -> front end of the saddle rows (free: the rows can sit anywhere on the ledge)
LEDGE_H   = HOLD["LEDGE_H"]
LEDGE_T   = SAD["LEDGE_T"]
BATTEN_T  = SAD["BATTEN_T"]
BATTEN_H  = 70.0
STRIPS    = (6, 6, 6, 4)   # dock strips on each batten, end to end (continuous 25 mm pitch), centred
HOLDER_GAP = 3.0      # minimum space between two holders

# boards from right (-X) to left: name, kind
BOARDS = [("SF2 1", "cps1"), ("SF2 2", "cps1"), ("CPS1 3", "cps1"),
          ("Tekken 3 1", "s12"), ("Tekken 3 2", "s12"), ("S12 3", "s12")]
KIND = {  # thickness, length on the floor, height, holder used at the head and at the tail
    "cps1": (68.5, 247.0, 320.0, "cps1", "cps1_short"),
    "s12":  (49.0, 266.4, 224.5, "s12", "s12_io"),   # connector end (VGA, RCA, USB) at the back
}
# ------------------------------------------------------------------------

T = DOCK["T"]                                    # dock strip thickness
STRIP_UP = HOLD["STRIP_UP"]
z_batten = LEDGE_H + SAD["FLOOR_T"]              # batten bottom
z_strip = z_batten + STRIP_UP                    # strip bottom (holder / strip local Z = 0)
gap = {n: HOLD["PARTS"][n][3] - T for n in HOLD["PARTS"]}   # strip face -> board end, per holder

# battens: the front one ends GAP (of the System 12 holders) + T from the head line; the back one is
# BATTEN_STEPS saddle pockets behind it
STEP, RIB_W, SLOT_W = SAD["STEP"], SAD["RIB_W"], SAD["SLOT_W"]
y_face_front = gap["s12"] + T              # batten face towards the boards (front batten)
yc_front = y_face_front + BATTEN_T / 2
yc_back = yc_front - HOLD["BATTEN_STEPS"] * STEP
y_face_back = yc_back + BATTEN_T / 2
BATTENS = {"front": (y_face_front, y_face_front + BATTEN_T, -1),   # (face y, far side y, direction of the boards)
           "back": (yc_back - BATTEN_T / 2, y_face_back, +1)}
HEAD_TO_WALL = yc_front + ROW_START + RIB_W + SLOT_W / 2   # front batten in the first pocket of the row
NP = SAD["N_POCKETS"]
N_CENTRAL = HOLD["BATTEN_STEPS"] // NP - 1       # central modules between the two batten modules
BACK_POCKET = HOLD["BATTEN_STEPS"] - NP * (N_CENTRAL + 1)   # pocket of the back module holding the back batten
N_ROW = N_CENTRAL + 2

doc = App.newDocument("RackAssembly")
groups = {}


def add(group, name, shape):
    if group not in groups:
        groups[group] = doc.addObject("App::DocumentObjectGroup", group)
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    groups[group].addObject(o)
    return o


def placed(shape, rot_z, dx, dy, dz):
    s = shape.copy()
    if rot_z:
        s.rotate(V(0, 0, 0), V(0, 0, 1), rot_z)
    s.translate(V(dx, dy, dz))
    return s


# cabinet reference: floor and the two ledges
y_wall = HEAD_TO_WALL
add("Cabinet", "Floor", Part.makeBox(INNER_W + 40, FLOOR_D, 18, V(-INNER_W / 2 - 20, y_wall - FLOOR_D, -18)))
for side, sx in (("Right", -1), ("Left", 1)):
    x_out = sx * INNER_W / 2
    add("Cabinet", "Ledge" + side, Part.makeBox(LEDGE_T, FLOOR_D, LEDGE_H, V(min(x_out, x_out - sx * LEDGE_T), y_wall - FLOOR_D, 0)))

# battens and saddle rows
x_in = INNER_W / 2 - LEDGE_T                     # inner face of the ledges (+-)
stop = INNER_W / 2 - (SAD["LEDGE_CLR"] + SAD["BACK_W"])   # where the batten ends against the saddle stop
for name, (y0, y1, d) in BATTENS.items():
    add("Battens", "Batten_" + name, Part.makeBox(2 * stop - 1, BATTEN_T, BATTEN_H, V(-stop + 0.5, y0, z_batten)))
# each row: front module (front batten), N_CENTRAL central modules, back module (back batten)
# right ledge, as modelled (rib towards the door): the END module is the front one
# left ledge, turned 180 deg (rib towards the front wall): the END module is the back one
LM, LE = SAD["LEN"], SAD["L_END"]
role = lambda i: "front" if i == 0 else ("back" if i == N_ROW - 1 else "central_%d" % i)
y_row = y_wall - ROW_START
add("Saddles", "Saddle_right_front_end", placed(SAD["end_body"], 0, -x_in, y_row - LE, LEDGE_H))
for i in range(1, N_ROW):
    add("Saddles", "Saddle_right_" + role(i), placed(SAD["body"], 0, -x_in, y_row - LE - i * LM, LEDGE_H))
for i in range(N_ROW - 1):
    add("Saddles", "Saddle_left_" + role(i), placed(SAD["body"], 180, x_in, y_row - i * LM, LEDGE_H))
add("Saddles", "Saddle_left_back_end", placed(SAD["end_body"], 180, x_in, y_row - (N_ROW - 1) * LM, LEDGE_H))

# dock strips: N_STRIPS strips of 6, centred; front batten turned 180 deg so the docks face the boards
total = sum(DOCK["STRIPS"][n][2] for n in STRIPS)
dock_x, x = [], -total / 2
for k, n in enumerate(STRIPS):
    shape, centres, ln = DOCK["STRIPS"][n]
    sx = x + ln / 2
    dock_x += [sx + c for c in centres]
    for name, (y0, y1, d) in BATTENS.items():
        face = y0 if d < 0 else y1
        add("DockStrips", "Strip_%s_%d" % (name, k + 1), placed(shape, 180 if d < 0 else 0, sx, face, z_strip))
    x += ln
print("dock strips %s: %.0f mm per batten, docks from X %+.1f to %+.1f" % (STRIPS, total, dock_x[0], dock_x[-1]))
dock_x.sort()

# boards: packed from the right with HOLDER_GAP between holders. Each holder has two tongues, so a board
# centre can only go where both tongues fall on free docks (CPS1: on a dock, System 12: half way between two).
# The whole row is then shifted to sit as centred as possible.
def width(kind):
    return HOLD["PARTS"][KIND[kind][3]][2]       # holder outside width


TONGUES = {name: toffs for name, t, g, toffs, q in HOLD["HOLDERS"]}
docks = set(round(x, 3) for x in dock_x)
cands = sorted(set(dock_x) | set((a + b) / 2 for a, b in zip(dock_x, dock_x[1:])))


def pack(start):
    xs, used, prev = [], set(), None
    for name, kind in BOARDS:
        tg = TONGUES[KIND[kind][3]]
        for x in cands:
            if x < start or (prev is not None and x - prev[0] < prev[1] / 2 + width(kind) / 2 + HOLDER_GAP):
                continue
            t = [round(x + o, 3) for o in tg]
            if all(d in docks and d not in used for d in t):
                break
        else:
            return None
        xs.append(x); used |= set(t); prev = (x, width(kind))
    return xs


best = min((p for p in (pack(x) for x in cands) if p),
           key=lambda xs: abs((xs[0] - width(BOARDS[0][1]) / 2 + xs[-1] + width(BOARDS[-1][1]) / 2) / 2))
print("boards (right to left):")
for (name, kind), x in zip(BOARDS, best):
    t, ln, h, head, tail = KIND[kind]
    space = HOLD["SPAN"] - gap[head] - gap[tail]  # between the two stops; the board is centred in it
    off = gap[head] - gap["s12"] + (space - ln) / 2
    add("Boards", name.replace(" ", "_"), Part.makeBox(t, ln, h, V(x - t / 2, -ln - off, 0)))
    for which, hname, (y0, y1, d) in (("head", head, BATTENS["front"]), ("tail", tail, BATTENS["back"])):
        face = y0 if d < 0 else y1
        add("Holders", "Holder_%s_%s" % (name.replace(" ", "_"), which),
            placed(HOLD["PARTS"][hname][0], 180 if d < 0 else 0, x, face, z_strip))
    print("  %-11s %-4s centre X %+6.1f  (holder %s / %s)" % (name, kind, x, head, tail))
lo = best[0] - width(BOARDS[0][1]) / 2; hi = best[-1] + width(BOARDS[-1][1]) / 2
print("row of holders from X %+.0f to %+.0f (%.0f mm); ledges' inner faces at +-%.0f" % (lo, hi, hi - lo, x_in))
print("battens: front face at Y %+.1f, back face at Y %+.1f; batten length %.0f mm" % (y_face_front, y_face_back, 2 * stop - 1))
row_len = N_ROW * LM + RIB_W
print("saddle rows: front module + %d central + back module = %.1f mm, from %.1f to %.1f mm from the front wall"
      % (N_CENTRAL, row_len, ROW_START, ROW_START + row_len))
print("front batten in pocket 1 of the front module (centre %.1f mm from the wall), back batten in pocket %d of the back module (%.1f mm)"
      % (y_wall - yc_front, BACK_POCKET + 1, y_wall - yc_back))
print("head line %.1f mm from the front wall" % HEAD_TO_WALL)

# collision check between parts of different groups (and between boards and holders' tongue etc.)
objs = [o for o in doc.Objects if o.TypeId == "Part::Feature" and not o.Name.startswith(("Floor",))]
bad = []
for i, a in enumerate(objs):
    for b in objs[i + 1:]:
        if not a.Shape.BoundBox.intersect(b.Shape.BoundBox):
            continue
        v = a.Shape.common(b.Shape).Volume
        if v > 1.0:
            bad.append("%s / %s: %.0f mm3" % (a.Label, b.Label, v))
print("overlaps:", bad if bad else "none")

doc.recompute()
doc.saveAs(os.path.normpath(os.path.join(HERE, "..", "rack_assembly.FCStd")))
print("wrote rack_assembly.FCStd")
