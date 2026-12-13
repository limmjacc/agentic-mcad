"""Quick checks without a CAD engine: face renders, slices, trace overlays."""
import numpy as np

from .stl import read_stl


def render_face(stl_path, out_png, z=0.0, from_below=True, px_per_mm=8.5, margin=6, fg=(60, 60, 64), bg=(255, 255, 255)):
    """Draw the flat face at height z as a crisp 2D image.

    from_below=True shows the face as seen from -Z (a front face printed on
    the bed), which mirrors X.
    """
    from PIL import Image, ImageDraw

    tris = read_stl(stl_path)
    face = tris[np.all(np.abs(tris[:, :, 2] - z) < 1e-4, axis=1)]
    lo, hi = face.reshape(-1, 3).min(0), face.reshape(-1, 3).max(0)
    w = int((hi[0] - lo[0] + 2 * margin) * px_per_mm)
    h = int((hi[1] - lo[1] + 2 * margin) * px_per_mm)
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    sx = -1 if from_below else 1
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    for tri in face:
        draw.polygon([(w / 2 + sx * (x - cx) * px_per_mm, h / 2 - (y - cy) * px_per_mm) for x, y, _ in tri], fill=fg)
    img.save(out_png)
    return out_png


def slice_profile(stl_path, x=0.0, y_min=None):
    """Points where the plane X = x cuts the mesh, as sorted (y, z) pairs.

    Use it to check a wall profile (snap beads, chamfers) numerically.
    """
    pts = set()
    for tri in read_stl(stl_path):
        d = tri[:, 0] - x
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            if (d[i] < 0) != (d[(i + 1) % 3] < 0):
                p = a + d[i] / (d[i] - d[(i + 1) % 3]) * (b - a)
                if y_min is None or p[1] >= y_min:
                    pts.add((round(float(p[1]), 2), round(float(p[2]), 2)))
    return sorted(pts, key=lambda q: (q[1], q[0]))


def overlay_trace(image_path, outlines, out_png, crop=None):
    """Draw traced outlines (lists of image-pixel points) over the source image.

    The fastest way to check a traced logo before modelling it.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    plt.figure(figsize=(6, 6), dpi=120)
    plt.imshow(Image.open(image_path))
    for pts in outlines:
        p = np.array(list(pts) + [pts[0]], float)
        plt.plot(p[:, 0], p[:, 1], "r-", lw=1.2)
    if crop:
        x0, y0, x1, y1 = crop
        plt.xlim(x0, x1)
        plt.ylim(y1, y0)
    plt.axis("off")
    plt.savefig(out_png, bbox_inches="tight")
    plt.close()
    return out_png
