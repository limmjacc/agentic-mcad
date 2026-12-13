"""Stationary bike phone mount, in build123d.

Clip-on phone tray for the U-shaped centre loop of a stationary bike. The
tray lies flat in the plane of the loop, snaps onto the two straight legs,
and has a lip at the low end so the phone cannot slide off toward the rider.

Model frame (the loop plane, not the floor): X across the bike, Y along the
legs away from the rider, Z up off the loop. Leg tube centrelines at z = 0,
x = +/- legCenter. Y = 0 is where the legs meet the crossbar.

Print standing on the lip end (the y = trayFront face down on the bed).
Material: black PETG.

Run from the repo root:
    .venv/bin/python projects/stationary-bike-phone-mount/part.py
"""
import math
import os
import sys

from build123d import Align, Box, CenterArc, Line, Plane, Polygon, Pos, Wire, extrude, make_face

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from cadpy.export import export_part  # noqa: E402
from cadpy.preview import render_view  # noqa: E402

# ---- Bike measurements (photos/IMG_1258, IMG_1262, IMG_1263) ----
legDia = 25  # straight part; the bends narrow to about 23
legGapBase = 140  # inside gap between the straight legs, at the welds
legGapInside = 137  # inside gap where the straight part meets the bend
legStraight = 67  # straight length before the bend

# ---- Clip ----
trayFront = 8  # clears the 2 to 3 mm welds and the clamp tab
clipClearance = 0.3  # 0.6 tested: good fit, slight play
clipWall = 3.5
clipGap = 21.5  # opening; the tube is 25, so 3.5 mm of snap
clipLength = 30
ri = (legDia + clipClearance) / 2
ro = ri + clipWall
gapHalfAngle = math.degrees(math.asin(clipGap / 2 / ri))
# The legs taper inward from the welds: place the clips on the leg
# centreline measured at the middle of the clip.
clipMidY = trayFront + clipLength / 2
clipGapInside = legGapBase + (legGapInside - legGapBase) * clipMidY / legStraight
clipCenter = (clipGapInside + legDia) / 2  # about 82

# ---- Phone: iPhone 15 Pro Max in a slim case ----
phoneThick = 11

# ---- Tray ----
trayThick = 4
trayBottom = legDia / 2  # rests on top of the tubes
trayTop = trayBottom + trayThick
trayHalfWidth = clipCenter + ro  # also the radius of the rounded end

# ---- Lip and cable slot ----
lipThick = 4
lipHeight = phoneThick  # above the tray
cableSlot = 24

# ---- Honeycomb cutouts (pointy ends along Y, so no hole needs bridging) ----
hexR = 10
hexWeb = 6
hexBorder = 8
hexFlat = hexR * math.sqrt(3)
hexPitchX = hexFlat + hexWeb
hexPitchY = 1.5 * hexR + hexWeb * math.sqrt(3) / 2
hexY0 = trayFront + lipThick + hexBorder + hexR


def c_clip_profile():
    """C-shaped clip section in its own XY frame, open toward -y."""
    a0, a1 = -90 + gapHalfAngle, 270 - gapHalfAngle
    outer = CenterArc((0, 0), ro, a0, a1 - a0)
    inner = CenterArc((0, 0), ri, a0, a1 - a0)
    ends = [Line(outer @ 1, inner @ 1), Line(inner @ 0, outer @ 0)]
    return make_face(Wire([outer, ends[0], inner, ends[1]], sequenced=True))


def c_clip(cx, length, y_mid):
    """Clip profile on XZ (opening toward -Z), centred on y_mid, length along Y."""
    face = c_clip_profile()
    # z_dir -Y makes the profile's local +y point to world +Z; the extrusion
    # then runs toward -Y, so start at the +Y end.
    plane = Plane(origin=(cx, y_mid + length / 2, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * face, amount=length)


def tray_outline():
    """Straight sides up the legs, then a semicircle concentric with the bend."""
    start = trayFront + lipThick / 2  # starts inside the lip
    w = trayHalfWidth
    edges = [
        Line((-w, start), (w, start)),
        Line((w, start), (w, legStraight)),
        CenterArc((0, legStraight), w, 0, 180),
        Line((-w, legStraight), (-w, start)),
    ]
    return make_face(Wire(edges, sequenced=True))


def hex_fits(hx, hy):
    reach = hexR + hexBorder
    in_sides = abs(hx) + hexFlat / 2 + hexBorder <= trayHalfWidth
    in_arc = hy <= legStraight or math.hypot(hx, hy - legStraight) + reach <= trayHalfWidth
    over_clip = abs(hx) + hexFlat / 2 + hexBorder > clipCenter - ro and hy - hexR - hexBorder < trayFront + clipLength
    return in_sides and in_arc and not over_clip


def hex_centres():
    out = []
    for j in range(0, 10):
        shift = 0 if j % 2 == 0 else hexPitchX / 2
        for i in range(-5, 6):
            c = (i * hexPitchX + shift, hexY0 + j * hexPitchY)
            if hex_fits(*c):
                out.append(c)
    return out


def hexagon(c):
    x, y = c
    return Polygon(*[(x + hexR * math.cos(math.radians(90 + 60 * n)), y + hexR * math.sin(math.radians(90 + 60 * n))) for n in range(6)], align=None)


def build():
    tray = extrude(Plane.XY.offset(trayBottom) * tray_outline(), amount=trayThick)

    lipHalfWidth = trayHalfWidth - 0.5
    lip_h = trayTop + lipHeight - trayBottom - 0.5
    lip = Pos(0, trayFront + lipThick / 2, trayBottom + 0.5) * Box(2 * lipHalfWidth, lipThick, lip_h, align=(Align.CENTER, Align.CENTER, Align.MIN))

    slot = Pos(0, trayFront + lipThick / 2, trayTop) * Box(cableSlot, lipThick + 2, lipHeight + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))

    hexes = [extrude(Plane.XY.offset(trayBottom - 1) * hexagon(c), amount=trayThick + 2) for c in hex_centres()]

    body = tray + lip
    body = body - slot
    for h in hexes:
        body = body - h
    y_mid = trayFront + clipLength / 2
    return body + c_clip(-clipCenter, clipLength, y_mid) + c_clip(clipCenter, clipLength, y_mid)


def build_clip_test(slice_length=10, tab_half_width=22):
    """10 mm slice of one clip with a piece of tray, for checking fit."""
    clip = c_clip(0, slice_length, 0)
    tab = Pos(0, 0, trayBottom) * Box(2 * tab_half_width, slice_length + 2, trayThick, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return clip + tab


if __name__ == "__main__":
    tray = export_part(build(), os.path.join(HERE, "exports", "phone-tray"))
    clip = export_part(build_clip_test(), os.path.join(HERE, "exports", "clip-test"))
    for view in ("iso", "front", "top", "right"):
        render_view(tray, os.path.join(HERE, "renders", f"phone-tray-{view}.png"), view=view)
    render_view(clip, os.path.join(HERE, "renders", "clip-test.png"), view="front")
