# Renders the plain replica (no extension) from the same viewpoints as the photos of the original
# cover, next to the photos, to check the shape by eye (compare.png).
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" compare.py
# A photo that is missing is simply left out. Fitting the camera automatically to the photos
# did not work (hands, ruler and caliper in the pictures), so the views are set by hand.
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
src = open(os.path.join(HERE, "render.py")).read().split("# ---- overview ----")[0]
src = src.replace('read().split("# ---------------- checks")[0])',
                  'read().split("# ---------------- checks")[0].replace("BUILD_EXTENSION = True", "BUILD_EXTENSION = False"))')
src = src.replace("HERE = os.path.dirname", "_HERE = os.path.dirname")
exec(src)
from PIL import Image, ImageOps


def side_eye(az, el, dist=300):
    a, e = math.radians(az), math.radians(el)
    return (dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e))


# (photo, eye, title): the photos of the side and end were taken almost level with the cover
VIEWS = [
    ("new/side.jpg", side_eye(-90, 2), "long side, almost level: dome and arched face"),
    ("new/end.jpg", side_eye(180, -12), "antenna end, from slightly below: arch across the width"),
    ("new/IMG_2409.JPG", (0.01, 0, 300), "from the front"),
    (None, side_eye(-60, 25), "3/4 view"),
]

fig, axs = plt.subplots(len(VIEWS), 2, figsize=(16, 4.6 * len(VIEWS)))
for (photo, eye, title), (a0, a1) in zip(VIEWS, axs):
    path = photo and os.path.join(HERE, photo)
    if path and os.path.exists(path):
        im = ImageOps.exif_transpose(Image.open(path))
        im.thumbnail((1200, 1200))
        a0.imshow(im); a0.set_title("photo: " + os.path.basename(photo))
    else:
        a0.text(0.5, 0.5, "(no photo)" if not photo else "save the photo as\n" + photo, ha="center", va="center")
    a0.set_axis_off()
    render([(cover, "#3a3a3a", 1)], eye, (0, 0, 0), (1100, 600), a1, "model: " + title)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "compare.png"), dpi=80)
print("wrote compare.png")
