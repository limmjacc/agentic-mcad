"""Fume extractor mesh clip, in build123d.

A snap-on mesh guard for the rectangular intake hood of a solder fume
extractor. The hood mouth has a rolled, flared rim; just behind the rim the
outer wall steps in. The guard is a flat hex-mesh plate with a short skirt
that slides over the rim, and an inward bead at the skirt tip that springs
into the recess behind the rim. A logo stencil sits in the middle.

Model frame: plate face on XY at z = 0 (the side facing the user), skirt
grows toward +z. X along the long side. Print plate-down, no supports.
Material: PETG.

Run from the repo root:
    .venv/bin/python projects/fume-extractor-mesh-clip/part.py
"""
import math
import os
import sys

from build123d import (
    Circle, Face, Line, Plane, Polygon, Pos, Rectangle, RectangleRounded,
    ThreePointArc, Wire, extrude, loft, make_face,
)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from cadpy.export import export_part  # noqa: E402
from cadpy.preview import render_face, render_view  # noqa: E402

# ---- Hood mouth measurements (photos/IMG_1353 to IMG_1356) ----
rimLength = 152.24  # outermost, across the flare
rimWidth = 87.29
rimRadius = 12.8  # corner radius at the outermost edge
rimDepth = 2.0  # rim height, front face to where the wall steps in
recess = 2.5  # rim thickness: how far the wall steps in behind it

# ---- Fit (v1 confirmed: snapped on and held securely) ----
fitClearance = 0.4  # per side, skirt inner wall to rim
depthClearance = 0.2  # rim height to bead, so the bead clears the rim
beadDepth = 1.2  # about half the 2.5 mm recess
beadLand = 0.4  # straight section above the 45 deg slope

# ---- Guard ----
plateThick = 2
skirtWall = 1.6
catchZ = plateThick + rimDepth + depthClearance  # where the bead starts
topZ = catchZ + beadDepth + beadLand

inHalfL = rimLength / 2 + fitClearance
inHalfW = rimWidth / 2 + fitClearance
inR = rimRadius + fitClearance
outHalfL, outHalfW, outR = inHalfL + skirtWall, inHalfW + skirtWall, inR + skirtWall

# ---- Mesh: hex holes, pointy ends along Y ----
hexR = 3  # corner radius; holes 5.2 mm across flats, about 66% open area
hexWeb = 1.2
hexBorder = 2.5  # solid band inside the skirt
hexFlat = hexR * math.sqrt(3)
hexPitchX = hexFlat + hexWeb
hexPitchY = 1.5 * hexR + hexWeb * math.sqrt(3) / 2

# ---- Emblem: logo stencil cut through the plate ----
EMBLEM = True
emblemHalf = 15  # outer half-size of the logo frame
emblemClear = 2  # hex-free margin around the badge
tabWidth = 2  # bridges across the frame ring
k = emblemHalf / 275  # mm per logo-image pixel (frame is 550 px wide)
frameInner, frameRo, frameRi = 235 * k, 3.5, 1.9


def rrect(hl, hw, r):
    return RectangleRounded(2 * hl, 2 * hw, r)


def px(x, y):
    """Logo image pixel (900 px image, centre 450, 450) to mm, unmirrored."""
    return ((x - 450) * k, (450 - y) * k)


def arc_px(cx, cy, r, a0, a1, start=None, end=None):
    """Arc through image pixels, angles in radians with image y pointing down.

    start and end pin the arc to exact pixel points, so it joins the
    neighbouring lines exactly even when r is rounded.
    """
    pt = lambda t: px(cx + r * math.cos(t), cy - r * math.sin(t))  # noqa: E731
    return ThreePointArc(px(*start) if start else pt(a0), pt((a0 + a1) / 2), px(*end) if end else pt(a1))


def letter_n():
    """The n as one closed outline, traced from the logo image."""
    a = math.atan2(409.9 - 362, 360 - 436.1)
    edges = [
        Line(px(302, 549), px(302, 354)),
        arc_px(331, 354, 29, math.pi, 0),  # rounded top of the left stem
        Line(px(360, 354), px(360, 362)),  # notch
        arc_px(436.1, 409.9, 89.9, a, 0, start=(360, 362), end=(526, 409.9)),  # outer arch
        Line(px(526, 409.9), px(526, 549)),
        arc_px(497, 549, 29, 0, -math.pi),  # right foot
        Line(px(468, 549), px(468, 426)),
        arc_px(414, 426, 54, 0, math.pi),  # inner arch
        Line(px(360, 426), px(360, 549)),
        arc_px(331, 549, 29, 0, -math.pi),  # left foot
    ]
    return make_face(Wire(edges, sequenced=True))


def emblem_cuts():
    """Frame ring with tabs, the n and the dot, mirrored for the front face."""
    ring = rrect(emblemHalf, emblemHalf, frameRo) - rrect(frameInner, frameInner, frameRi)
    ring = ring - Rectangle(tabWidth, 2 * emblemHalf + 2) - Rectangle(2 * emblemHalf + 2, tabWidth)
    dot = Pos(*px(597, 450)) * Circle(34 * k)
    # The front face looks down -Z, so mirror in X to read correctly.
    return (ring + letter_n() + dot).mirror(Plane.YZ)


def hex_fits(x, y):
    mHL, mHW, mR = inHalfL - hexBorder, inHalfW - hexBorder, inR - hexBorder
    if abs(x) + hexFlat / 2 > mHL or abs(y) + hexR > mHW:
        return False
    dx, dy = abs(x) - (mHL - mR), abs(y) - (mHW - mR)
    if dx > 0 and dy > 0 and math.hypot(dx, dy) + hexR > mR:
        return False
    if EMBLEM:
        reach = emblemHalf + emblemClear
        if abs(x) - hexFlat / 2 < reach and abs(y) - hexR < reach:
            return False
    return True


def hex_holes():
    holes = []
    for j in range(-9, 10):
        shift = 0 if j % 2 == 0 else hexPitchX / 2
        for i in range(-15, 16):
            x, y = i * hexPitchX + shift, j * hexPitchY
            if hex_fits(x, y):
                holes.append(Polygon(*[(x + hexR * math.cos(math.radians(90 + 60 * n)), y + hexR * math.sin(math.radians(90 + 60 * n))) for n in range(6)], align=None))
    return holes


def build():
    outer = rrect(outHalfL, outHalfW, outR)
    inner = rrect(inHalfL, inHalfW, inR)
    bead = rrect(inHalfL - beadDepth, inHalfW - beadDepth, inR - beadDepth)

    plate = outer
    for h in hex_holes():
        plate = plate - h
    if EMBLEM:
        plate = plate - emblem_cuts()

    part = extrude(plate, amount=plateThick)
    part += extrude(Plane.XY.offset(plateThick) * (outer - inner), amount=catchZ - plateThick)
    # Bead: a ring whose inside narrows at 45 deg, then a short straight land.
    slope = loft([Plane.XY.offset(catchZ) * inner, Plane.XY.offset(catchZ + beadDepth) * bead])
    part += extrude(Plane.XY.offset(catchZ) * outer, amount=beadDepth) - slope
    part += extrude(Plane.XY.offset(catchZ + beadDepth) * (outer - bead), amount=beadLand)
    return part


if __name__ == "__main__":
    stl = export_part(build(), os.path.join(HERE, "exports", "mesh-guard"))
    render_face(stl, os.path.join(HERE, "renders", "mesh-guard-front.png"))
    render_view(stl, os.path.join(HERE, "renders", "mesh-guard-iso.png"), view="iso")
