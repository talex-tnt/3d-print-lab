# Preview images of the device cover (run after device_cover.py, with FreeCAD's python):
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
exec(open(os.path.join(HERE, "device_cover.py")).read().split("# ---------------- checks")[0])
V = App.Vector


def tris(shape, tol=0.3):
    pts, faces = shape.tessellate(tol)
    p = np.array([[v.x, v.y, v.z] for v in pts])
    return p[np.array(faces)]


def look(eye, target, up=(0, 0, 1)):
    f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    if abs(np.dot(f, up)) > 0.99:
        up = (0, 1, 0)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.array([r, u, f])


def render(items, eye, target, size=(900, 650), ax=None, title=None):
    """Z-buffer rasterizer (orthographic). items = [(shape, color, alpha)]."""
    W, H = size
    R = look(np.array(eye, float), target)
    L = R.T @ np.array([-0.35, 0.55, -1.0]); L /= np.linalg.norm(L)
    data = []
    for shape, color, alpha in items:
        t = tris(shape, 0.1)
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
    zz = np.where(np.isinf(zb), 1e6, zb)
    edge = (np.abs(np.diff(zz, axis=0, prepend=zz[:1])) > 1.5) | (np.abs(np.diff(zz, axis=1, prepend=zz[:, :1])) > 1.5)
    img[edge] *= 0.25
    ax.imshow(img); ax.set_axis_off()
    if title:
        ax.set_title(title)


def eye_at(target, az, el, dist=600):
    a, e = math.radians(az), math.radians(el)
    return np.array(target) + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])


COL = "#3a7bd5"
c = (8, 0, -3)

# ---- overview ----
fig, axs = plt.subplots(2, 2, figsize=(14, 10))
render([(cover, COL, 1)], eye_at(c, -60, 40), c, ax=axs[0, 0], title="front (buttons side)")
render([(cover, COL, 1)], eye_at(c, 120, -45), c, ax=axs[0, 1], title="back (inside): the extension is rounded underneath")
render([(cover, COL, 1)], eye_at(c, -90, 89.5), c, ax=axs[1, 0], title="from the front, straight")
render([(cover, COL, 1)], eye_at(c, 20, 15), c, ax=axs[1, 1], title="USB end: opening for the USB-C cable")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "overview.png"), dpi=90); plt.close()

# ---- on the device (dummy device + adapter, from the estimated dimensions) ----
dev = room.common(prism(DEV_L, IN_W, IN_R, -14.0, Z_HI))     # the room inside the cover, as a dummy device
pad = Part.makeLoft([ellipse((OPEN[0] - 1, OPEN[1] - 1), 0), ellipse((OPEN[0] - 3, OPEN[1] - 3), Z_TOP + 2.5)], True)
adp = Part.makeBox(ADP_OUT, ADP_W, ADP_T, V(DEV_L / 2, ADP_Y - ADP_W / 2, ADP_TOP - ADP_T))
adp = adp.makeFillet(1.5, [e for e in adp.Edges if e.BoundBox.XLength > 1])
fig, axs = plt.subplots(1, 2, figsize=(15, 6.5))
items = [(cover, COL, 1), (dev.fuse(pad), "#262626", 1), (adp, "#a0a4aa", 1)]
render(items, eye_at(c, -55, 35), c, ax=axs[0], title="on the device (device and adapter are dummies)")
render(items, eye_at(c, 35, -30), c, ax=axs[1], title="from the back")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "on_device.png"), dpi=90); plt.close()

# ---- sections ----
fig, axs = plt.subplots(1, 3, figsize=(17, 5), gridspec_kw={"width_ratios": [1.6, 1, 1]})


def section(ax, normal, d, idx, title, ghosts=()):
    for w in cover.slice(normal, d):
        pts = np.array([[getattr(v, idx[0]), getattr(v, idx[1])] for v in w.discretize(500)])
        ax.fill(pts[:, 0], pts[:, 1], color=COL, ec="k", lw=0.8)
    for g in ghosts:
        for w in g.slice(normal, d):
            pts = np.array([[getattr(v, idx[0]), getattr(v, idx[1])] for v in w.discretize(300)])
            ax.fill(pts[:, 0], pts[:, 1], color="#999", alpha=0.35, ec="#666", lw=0.6, ls="--")
    ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.set_title(title)
    ax.set_xlabel(idx[0].upper() + " (mm)"); ax.set_ylabel(idx[1].upper() + " (mm)")


section(axs[0], V(0, 1, 0), 0.0, ("x", "z"), "lengthwise, through the middle", (dev, adp))
section(axs[1], V(1, 0, 0), SLOT_X, ("y", "z"), "across, through the side hooks", (dev,))
section(axs[2], V(1, 0, 0), DEV_L / 2 + ADP_OUT / 2, ("y", "z"), "across the extension, over the adapter", (adp,))
plt.tight_layout(); plt.savefig(os.path.join(HERE, "sections.png"), dpi=100); plt.close()
print("images written")
