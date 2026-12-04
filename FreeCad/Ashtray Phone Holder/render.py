# Preview images of the phone holder (run after phone_holder.py, with FreeCAD's python):
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
import math
import os
import FreeCAD as App
import Part
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
exec(open(os.path.join(HERE, "phone_holder.py")).read().split("# ---------------- checks")[0])
V = App.Vector


def tris(shape, tol=0.3):
    pts, faces = shape.tessellate(tol)
    p = np.array([[v.x, v.y, v.z] for v in pts])
    return p[np.array(faces)]


def look(eye, target, up=(0, 0, 1)):
    f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.array([r, u, f])


def render(items, eye, target, size=(900, 700), fov=None, fname=None, title=None, ax=None):
    """Z-buffer rasterizer (orthographic). items = [(shape, color, alpha)]."""
    W, H = size
    R = look(np.array(eye, float), target)
    L = R.T @ np.array([-0.35, 0.55, -1.0]); L /= np.linalg.norm(L)    # light from the viewer's upper left
    data = []
    for shape, color, alpha in items:
        t = tris(shape, 0.15)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        cam = (t - np.array(eye)) @ R.T
        data.append((cam, n, color, alpha))
    allc = np.concatenate([d[0] for d in data]).reshape(-1, 3)
    lo, hi = allc[:, :2].min(0), allc[:, :2].max(0)
    scale = 0.9 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1]))
    mid = (lo + hi) / 2
    img = np.ones((H, W, 3)); zb = np.full((H, W), np.inf)
    for cam, n, color, alpha in data:
        base = np.array(matplotlib.colors.to_rgb(color))
        view = -R[2]
        shade = 0.30 + 0.55 * np.clip(np.abs(n @ L), 0, 1) + 0.15 * np.abs(n @ view)
        px = (cam[:, :, 0] - mid[0]) * scale + W / 2
        py = H / 2 - (cam[:, :, 1] - mid[1]) * scale
        pz = cam[:, :, 2]
        for k in range(len(cam)):
            x0, y0, z0 = px[k, 0], py[k, 0], pz[k, 0]
            x1, y1, z1 = px[k, 1], py[k, 1], pz[k, 1]
            x2, y2, z2 = px[k, 2], py[k, 2], pz[k, 2]
            xa, xb = int(max(min(x0, x1, x2), 0)), int(min(max(x0, x1, x2), W - 1)) + 1
            ya, yb = int(max(min(y0, y1, y2), 0)), int(min(max(y0, y1, y2), H - 1)) + 1
            if xa >= xb or ya >= yb:
                continue
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
            a = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            b = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            c = 1 - a - b
            m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            if not m.any():
                continue
            z = a * z0 + b * z1 + c * z2
            sub = zb[ya:yb, xa:xb]
            m &= z < sub
            sub[m] = z[m]
            col = base * shade[k]
            im = img[ya:yb, xa:xb]
            im[m] = col if alpha >= 1 else im[m] * (1 - alpha) + col * alpha
    # outline: depth discontinuities
    zz = np.where(np.isinf(zb), 1e6, zb)
    edge = (np.abs(np.diff(zz, axis=0, prepend=zz[:1])) > 2) | (np.abs(np.diff(zz, axis=1, prepend=zz[:, :1])) > 2)
    img[edge] *= 0.25
    ax.imshow(img); ax.set_axis_off()
    if title:
        ax.set_title(title)


def eye_at(target, az, el, dist=600):
    a, e = math.radians(az), math.radians(el)
    return np.array(target) + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


BLUE = "#3a7bd5"
PANEL_SLOPE = 7.0
VIEW_ANGLE = 70.0     # lean of the device on the glass in the pictures (depends on the glass)
tilt = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), -PANEL_SLOPE))   # panel goes down towards -Y (the player)


def tilted(s):
    s = s.copy(); s.Placement = tilt.multiply(s.Placement); return s


# ---- overview ----
fig, axs = plt.subplots(2, 2, figsize=(14, 10))
c = (0, 0, 6)
render([(holder, BLUE, 1)], eye_at(c, -115, 35), c, ax=axs[0, 0], title="from the player")
render([(holder, BLUE, 1)], eye_at(c, 60, 35), c, ax=axs[0, 1], title="from the glass side")
render([(holder, BLUE, 1)], eye_at(c, -90, 80), c, ax=axs[1, 0], title="from above")
render([(holder, BLUE, 1)], eye_at(c, 180, 0), c, ax=axs[1, 1], title="from the side")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "overview.png"), dpi=90); plt.close()

# ---- on the panel, with the glass behind and a device leaning on it ----
GLASS_GAP, GLASS_ANGLE, LEAN = 12.0, 75.0, 70.0      # illustration only: glass position and angle are guesses


def leaning_box(w, length, t, ang, y0, z0):
    b = Part.makeBox(w, t, length, V(-w / 2, 0, 0))
    b.rotate(V(0, 0, 0), V(1, 0, 0), -(90 - ang))
    b.translate(V(0, y0, z0))
    return b


fig, axs = plt.subplots(1, 2, figsize=(15, 7))
for i, (w, length, t, label) in enumerate(((75, 160, 9, "phone, portrait"), (250, 175, 7, "tablet, landscape"))):
    panel = Part.makeBox(300, 130, 3, V(-150, -80, -3))
    glass = leaning_box(300, 220, 4, GLASS_ANGLE, PAD_BACK + GLASS_GAP + 6, 0)
    dev = leaning_box(w, length, t, LEAN, y_lip_in + 0.8, FLOOR_Z + 0.1)
    items = [(tilted(panel), "#e8e8e8", 1), (tilted(holder), BLUE, 1), (tilted(dev), "#262626", 1),
             (tilted(glass), "#9fc3d6", 0.25)]
    render(items, eye_at((0, 0, 40), -70, 22, 900), (0, 0, 40), ax=axs[i], title=label)
plt.tight_layout(); plt.savefig(os.path.join(HERE, "in_use.png"), dpi=90); plt.close()

# ---- side sections: in the middle and through a screw ----
fig, axs = plt.subplots(1, 2, figsize=(13, 4.5))
for ax, x, name in ((axs[0], 0.0, "section at the middle"), (axs[1], HOLE_SPACING / 2, "section through a screw")):
    cut = holder.slice(V(1, 0, 0), x)
    for w in cut:
        pts = np.array([[v.y, v.z] for v in w.discretize(400)])
        ax.fill(pts[:, 0], pts[:, 1], color=BLUE, ec="k", lw=1)
    ax.plot([Y_F - 5, Y_B + 5], [0, 0], "k-", lw=0.6)
    ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.set_title(name)
    ax.set_xlabel("Y (mm), + = towards the glass"); ax.set_ylabel("Z (mm)")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "sections.png"), dpi=100); plt.close()
print("images written")

# ---- installation diagram: side section on the sloped panel + top view (labels in Italian) ----
import matplotlib.patches as mp

SL = math.radians(PANEL_SLOPE)


def world(pts):
    """Plate coordinates (Y, Z) -> real side view: the panel rises 7 deg towards the glass."""
    pts = np.asarray(pts, float)
    y, z = pts[:, 0], pts[:, 1]
    return np.c_[y * math.cos(SL) - z * math.sin(SL), y * math.sin(SL) + z * math.cos(SL)]


beta = math.radians(VIEW_ANGLE - PANEL_SLOPE)
u = np.array([math.cos(beta), math.sin(beta)])      # along the device, up towards the glass
m = np.array([-math.sin(beta), math.cos(beta)])     # across the device, towards the player
T_DEV, L_DEV = 9.0, 150.0
# the device slides down the slope until its front bottom corner touches the lip
z_front = FLOOR_Z + T_DEV * m[1]
y_front = y_lip_in + (z_front - FLOOR_Z) * math.tan(math.radians(UNDERCUT)) + 0.3
back0 = np.array([y_front, z_front]) - T_DEV * m
dev = [back0, back0 + T_DEV * m, back0 + T_DEV * m + L_DEV * u, back0 + L_DEV * u]
touch = back0 + L_DEV * u                           # the device's top edge rests on the glass (guess)

fig = plt.figure(figsize=(15, 8.5))
ax = fig.add_axes([0.03, 0.08, 0.58, 0.85])
# panel
panel = world([(-70, 0), (60, 0), (60, -18), (-70, -18)])
ax.add_patch(mp.Polygon(panel, color="#e6e6e6", ec="#888"))
cut_y0, cut_y1 = -22, 22                           # old ashtray cutout (guess)
ax.add_patch(mp.Polygon(world([(cut_y0, 0.01), (cut_y1, 0.01), (cut_y1, -18.1), (cut_y0, -18.1)]), color="white", ec="#bbb", ls="--"))
ax.text(*world([(0, -13)])[0], "vecchio foro del\nposacenere (coperto)", ha="center", va="center", fontsize=8, color="#888")
# holder section through the middle
for w in holder.slice(V(1, 0, 0), 0.0):
    p = np.array([[v.y, v.z] for v in w.discretize(400)])
    ax.add_patch(mp.Polygon(world(p), color=BLUE, ec="k", lw=1))
# device
ax.add_patch(mp.Polygon(world(dev), color="#333", alpha=0.85))
# glass (position is a guess)
gdir = np.array([math.cos(math.radians(80 - PANEL_SLOPE)), math.sin(math.radians(80 - PANEL_SLOPE))])
g0, g1 = touch - 120 * gdir, touch + 35 * gdir    # glass steeper than the device: touches its top edge
gw = world([g0, g1])
ax.plot(gw[:, 0], gw[:, 1], color="#5dade2", lw=5, alpha=0.6)
ax.text((gw[0, 0] + gw[1, 0]) / 2 + 8, (gw[0, 1] + gw[1, 1]) / 2, "vetro del monitor\n(posizione indicativa)", fontsize=9, color="#2e86c1")
# labels
def note(xy_plate, text, dxy):
    p = world([xy_plate])[0]
    ax.annotate(text, p, xytext=(p[0] + dxy[0], p[1] + dxy[1]), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="k", lw=0.8))
note((-14, LIP_Z - 1), "labbro: verso il GIOCATORE", (-60, 25))
note((y_back_in + 4, BACK_Z - 1), "lato basso: verso il VETRO", (30, 12))
note((y_front - 1, FLOOR_Z + 1), "il device scivola giù\nfino al labbro (pendenza 7°)", (-85, 2))
note(tuple(touch), "il bordo alto si appoggia al vetro", (-95, 10))
# bolt on the panel (round head) under the plate
th = np.linspace(0, math.pi, 30)
ax.add_patch(mp.Polygon(world(np.c_[6.25 * np.cos(th), 2.5 * np.sin(th)]), color="#777", ec="k", lw=0.6))
note((3, 2.0), "bullone a testa tonda:\nsta nell'incavo sotto", (40, -45))
# slope angle
o = world([(-65, 0)])[0]
ax.plot([o[0], o[0] + 45], [o[1], o[1]], "k--", lw=0.8)
ax.annotate("", xy=(o[0] + 40, o[1] + 40 * math.tan(SL)), xytext=(o[0] + 40, o[1]),
            arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(o[0] + 43, o[1] + 1, "7°", fontsize=11)
ax.text(o[0] - 5, o[1] - 30, "← GIOCATORE", fontsize=11, weight="bold")
ax.text(world([(55, 0)])[0][0] + 2, world([(55, 0)])[0][1] - 30, "MONITOR →", fontsize=11, weight="bold")
ax.set_aspect("equal"); ax.set_xlim(-95, 110); ax.set_ylim(-40, 170); ax.axis("off")
ax.set_title("Sezione laterale (al centro)", fontsize=12)

# top view
ax2 = fig.add_axes([0.64, 0.12, 0.34, 0.78])
for w in holder.slice(V(0, 0, 1), 0.3):
    p = np.array([[v.x, v.y] for v in w.discretize(300)])
    ax2.add_patch(mp.Polygon(p, color=BLUE if w.isClosed() and abs(Part.Face(w).Area) > 2000 else "white", ec="k", lw=1))
for sx in (-HOLE_SPACING / 2, HOLE_SPACING / 2):
    ax2.add_patch(mp.Circle((sx, 0), CB_D / 2, fc="none", ec="k"))
    ax2.plot([sx - 2, sx + 2], [0, 0], "k", lw=1); ax2.plot([sx, sx], [-2, 2], "k", lw=1)
ax2.annotate("", xy=(HOLE_SPACING / 2, -38), xytext=(-HOLE_SPACING / 2, -38), arrowprops=dict(arrowstyle="<->"))
ax2.text(0, -43, "%.0f mm (viti del posacenere)" % HOLE_SPACING, ha="center", fontsize=9)
ax2.text(0, PAD_BACK + 6, "↑ VETRO / MONITOR", ha="center", fontsize=10, weight="bold")
ax2.text(0, -PAD_FRONT - 22, "↓ GIOCATORE", ha="center", fontsize=10, weight="bold")
ax2.plot([-PAD_W / 2 + 2, PAD_W / 2 - 2], [y_lip_in] * 2, "k:", lw=0.8); ax2.plot([-PAD_W / 2 + 2, PAD_W / 2 - 2], [y_back_in] * 2, "k:", lw=0.8)
ax2.add_patch(mp.FancyBboxPatch((-POCKET_W / 2 + BOLT_HEAD / 2, -POCKET_L / 2 + BOLT_HEAD / 2), POCKET_W - BOLT_HEAD,
              POCKET_L - BOLT_HEAD, boxstyle="round,pad=%.1f" % (BOLT_HEAD / 2), fc="none", ec="w", ls="--", lw=1))
ax2.text(0, -POCKET_L / 2 - 4, "incavo sotto: bullone fino a +-%.0f / +-%.1f mm dal centro" % (PLAY_X, PLAY_Y),
         ha="center", fontsize=8, color="w")
ax2.text(0, y_back_in + 2.5, "↓ canale: il device va qui ↓", ha="center", fontsize=8, color="w")
ax2.set_aspect("equal"); ax2.set_xlim(-60, 60); ax2.set_ylim(-58, 38); ax2.axis("off")
ax2.set_title("Vista dall'alto (uguale a sinistra e a destra)", fontsize=12)
fig.text(0.03, 0.03, "1) togli il posacenere   2) appoggia il pezzo con il labbro alto verso di te   "
         "3) avvita le 2 viti sul fondo del canale   4) infila il device e appoggialo al vetro",
         fontsize=10)
plt.savefig(os.path.join(HERE, "install.png"), dpi=100); plt.close()
print("install diagram written")
