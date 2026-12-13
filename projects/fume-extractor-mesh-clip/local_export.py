"""Local STL export of the mesh guard, mirroring main.kcl.

Stand-in for `zoo kcl export` when the Zoo API is unavailable. Builds the
same geometry with manifold3d (pip install manifold3d numpy). main.kcl stays
the source of truth: keep the parameters below in sync with it.

Difference from the KCL model: the 45 deg bead slope is built as 0.1 mm
steps instead of a smooth loft, which is below one print layer.

Usage: python local_export.py [output.stl]
"""
import math
import sys

import numpy as np
from manifold3d import CrossSection, Manifold, JoinType

SEG = 64  # circle segments

# ---- Parameters (match main.kcl) ----
rimLength, rimWidth, rimRadius = 152.24, 87.29, 12.8
rimDepth = 2.0
fitClearance, depthClearance = 0.4, 0.2
beadDepth, beadLand = 1.2, 0.4
plateThick, skirtWall = 2.0, 1.6
hexR, hexWeb, hexBorder = 3.0, 1.2, 2.5
emblemHalf, emblemClear, tabWidth = 15.0, 2.0, 2.0
k = emblemHalf / 275
frameInner, frameRo, frameRi = 235 * k, 3.5, 1.9

inHalfL = rimLength / 2 + fitClearance
inHalfW = rimWidth / 2 + fitClearance
inR = rimRadius + fitClearance
outHalfL, outHalfW, outR = inHalfL + skirtWall, inHalfW + skirtWall, inR + skirtWall
catchZ = plateThick + rimDepth + depthClearance
topZ = catchZ + beadDepth + beadLand
hexFlat = hexR * math.sqrt(3)
hexPitchX = hexFlat + hexWeb
hexPitchY = 1.5 * hexR + hexWeb * math.sqrt(3) / 2


def rrect(hl, hw, r):
    core = CrossSection.square([2 * (hl - r), 2 * (hw - r)], center=True)
    return core.offset(r, JoinType.Round, quality=SEG)


def extrude(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def arc_pts(cx, cy, r, a0, a1, n=48):
    t = np.linspace(a0, a1, n)
    return list(zip(cx + r * np.cos(t), cy - r * np.sin(t)))  # image y is down


# ---- The n, traced in image pixels (900 px image), as in main.kcl ----
def letter_n():
    p = [(302, 549), (302, 354)]
    p += arc_pts(331, 354, 29, math.pi, 0)  # rounded top of the left stem
    p += [(360, 362)]  # notch
    c = (436.1, 409.9)
    a = math.atan2(409.9 - 362, 360 - 436.1)
    p += arc_pts(c[0], c[1], 89.9, a, 0)  # outer arch
    p += [(526, 549)]
    p += arc_pts(497, 549, 29, 0, -math.pi)  # right foot
    p += [(468, 426)]
    p += arc_pts(414, 426, 54, 0, math.pi)  # inner arch
    p += [(360, 549)]
    p += arc_pts(331, 549, 29, 0, -math.pi)  # left foot
    # To model mm, mirrored in X so it reads correctly from the front face.
    pts = [(-(x - 450) * k, (450 - y) * k) for x, y in p]
    cs = CrossSection([pts])
    if cs.area() < 0:
        cs = CrossSection([pts[::-1]])
    return cs


def dot():
    return CrossSection.circle(34 * k, SEG).translate([-(597 - 450) * k, 0])


def frame_ring():
    ring = rrect(emblemHalf, emblemHalf, frameRo) - rrect(frameInner, frameInner, frameRi)
    big = emblemHalf + 1
    tabs = CrossSection.square([tabWidth, 2 * big], center=True) + CrossSection.square([2 * big, tabWidth], center=True)
    return ring - tabs


# ---- Hex mesh ----
meshHalfL, meshHalfW, meshR = inHalfL - hexBorder, inHalfW - hexBorder, inR - hexBorder


def hex_fits(x, y):
    ax, ay = abs(x) + hexFlat / 2, abs(y) + hexR
    if ax > meshHalfL or ay > meshHalfW:
        return False
    dx, dy = abs(x) - (meshHalfL - meshR), abs(y) - (meshHalfW - meshR)
    if dx > 0 and dy > 0 and math.hypot(dx, dy) + hexR > meshR:
        return False
    reach = emblemHalf + emblemClear
    if abs(x) - hexFlat / 2 < reach and abs(y) - hexR < reach:
        return False
    return True


def hexes():
    out = CrossSection()
    for j in range(-9, 10):
        shift = 0 if j % 2 == 0 else hexPitchX / 2
        for i in range(-15, 16):
            x, y = i * hexPitchX + shift, j * hexPitchY
            if hex_fits(x, y):
                pts = [(x + hexR * math.cos(math.radians(90 + 60 * n)), y + hexR * math.sin(math.radians(90 + 60 * n))) for n in range(6)]
                out = out + CrossSection([pts])
    return out


# ---- Build ----
outer = rrect(outHalfL, outHalfW, outR)
inner = rrect(inHalfL, inHalfW, inR)

plate2d = outer - hexes() - frame_ring() - letter_n() - dot()
part = extrude(plate2d, 0, plateThick)
part += extrude(outer - inner, plateThick, catchZ)

steps = 12
dz = beadDepth / steps
for s in range(steps):
    d = (s + 0.5) * dz  # 45 deg: inset equals height above catchZ
    part += extrude(outer - rrect(inHalfL - d, inHalfW - d, inR - d), catchZ + s * dz, catchZ + (s + 1) * dz)
b = beadDepth
part += extrude(outer - rrect(inHalfL - b, inHalfW - b, inR - b), catchZ + beadDepth, topZ)

mesh = part.to_mesh()
v = np.asarray(mesh.vert_properties)[:, :3]
f = np.asarray(mesh.tri_verts)

out = sys.argv[1] if len(sys.argv) > 1 else "exports/mesh-guard.stl"
tris = v[f]
n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
rec = np.zeros(len(f), dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])
rec["n"], rec["v"] = n, tris.reshape(-1, 9)
with open(out, "wb") as fh:
    fh.write(b"mesh guard, local export".ljust(80, b" "))
    fh.write(np.uint32(len(f)).tobytes())
    fh.write(rec.tobytes())
print(f"wrote {out}: {len(f)} triangles, size {np.ptp(v, axis=0).round(2)} mm, volume {part.volume():.1f} mm3, genus {part.genus()}")
