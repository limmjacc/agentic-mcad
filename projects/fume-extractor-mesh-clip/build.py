"""Local build of the mesh guard with cadpy (tools/cadpy), mirroring main.kcl.

main.kcl is the source of truth; keep the parameters below in sync with it.
The only difference: the 45 deg bead slope is 0.1 mm steps, not a loft.

Run from the repo root:
    .venv/bin/python projects/fume-extractor-mesh-clip/build.py
Writes exports/mesh-guard.stl and renders/mesh-guard-front.png.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))

from cadpy import (  # noqa: E402
    arc_points, chamfer_steps, circle, extrude, hex_grid, image_to_model,
    polygon, render_face, rounded_rect, size, write_stl,
)

# ---- Parameters (match main.kcl) ----
rimLength, rimWidth, rimRadius = 152.24, 87.29, 12.8
rimDepth = 2.0
fitClearance, depthClearance = 0.4, 0.2
beadDepth, beadLand = 1.2, 0.4
plateThick, skirtWall = 2.0, 1.6
hexR, hexWeb, hexBorder = 3.0, 1.2, 2.5
emblemHalf, emblemClear, tabWidth = 15.0, 2.0, 2.0
k = emblemHalf / 275  # mm per logo-image pixel (frame is 550 px wide)
frameInner, frameRo, frameRi = 235 * k, 3.5, 1.9

inHalfL = rimLength / 2 + fitClearance
inHalfW = rimWidth / 2 + fitClearance
inR = rimRadius + fitClearance
outHalfL, outHalfW, outR = inHalfL + skirtWall, inHalfW + skirtWall, inR + skirtWall
catchZ = plateThick + rimDepth + depthClearance
topZ = catchZ + beadDepth + beadLand

# ---- Logo (traced in pixels of a 900 px image, mirrored for the front) ----
P = image_to_model(k, center=(450, 450), mirror_x=True)


def letter_n():
    p = [(302, 549), (302, 354)]
    p += arc_points(331, 354, 29, math.pi, 0, y_down=True)  # left stem top
    p += [(360, 362)]  # notch
    a = math.atan2(409.9 - 362, 360 - 436.1)
    p += arc_points(436.1, 409.9, 89.9, a, 0, y_down=True)  # outer arch
    p += [(526, 549)]
    p += arc_points(497, 549, 29, 0, -math.pi, y_down=True)  # right foot
    p += [(468, 426)]
    p += arc_points(414, 426, 54, 0, math.pi, y_down=True)  # inner arch
    p += [(360, 549)]
    p += arc_points(331, 549, 29, 0, -math.pi, y_down=True)  # left foot
    return polygon([P(x, y) for x, y in p])


def frame_ring():
    ring = rounded_rect(emblemHalf, emblemHalf, frameRo) - rounded_rect(frameInner, frameInner, frameRi)
    big = emblemHalf + 1
    tabs = polygon([(-tabWidth / 2, -big), (tabWidth / 2, -big), (tabWidth / 2, big), (-tabWidth / 2, big)])
    tabs += polygon([(-big, -tabWidth / 2), (big, -tabWidth / 2), (big, tabWidth / 2), (-big, tabWidth / 2)])
    return ring - tabs


# ---- Mesh area: inside the skirt less a border, clear of the emblem ----
mHL, mHW, mR = inHalfL - hexBorder, inHalfW - hexBorder, inR - hexBorder
hexFlat = hexR * math.sqrt(3)


def hex_fits(x, y):
    ax, ay = abs(x) + hexFlat / 2, abs(y) + hexR
    if ax > mHL or ay > mHW:
        return False
    dx, dy = abs(x) - (mHL - mR), abs(y) - (mHW - mR)
    if dx > 0 and dy > 0 and math.hypot(dx, dy) + hexR > mR:
        return False
    reach = emblemHalf + emblemClear
    return not (abs(x) - hexFlat / 2 < reach and abs(y) - hexR < reach)


# ---- Build ----
outer = rounded_rect(outHalfL, outHalfW, outR)
inner = rounded_rect(inHalfL, inHalfW, inR)
holes, count = hex_grid(hexR, hexWeb, hex_fits)

plate = outer - holes - frame_ring() - letter_n() - circle(P(597, 450), 34 * k)
part = extrude(plate, 0, plateThick)
part += extrude(outer - inner, plateThick, catchZ)
part += chamfer_steps(outer, lambda d: rounded_rect(inHalfL - d, inHalfW - d, inR - d), catchZ, beadDepth)
b = beadDepth
part += extrude(outer - rounded_rect(inHalfL - b, inHalfW - b, inR - b), catchZ + beadDepth, topZ)

stl = os.path.join(HERE, "exports", "mesh-guard.stl")
tris = write_stl(part, stl, header="fume-extractor-mesh-clip")
render_face(stl, os.path.join(HERE, "renders", "mesh-guard-front.png"))
print(f"{count} hex holes, {tris} triangles, size {size(stl).round(2)} mm, volume {part.volume():.0f} mm3")
