"""2.5D geometry helpers on top of manifold3d.

Most printable brackets, guards and plates are flat profiles extruded
between two heights. Build the profiles as CrossSections (2D booleans are
fast and robust), extrude them, and union the slabs.
"""
import math

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

SEGMENTS = 64  # circle and corner resolution


def rounded_rect(half_length, half_width, radius, segments=SEGMENTS):
    """Rounded rectangle centred on the origin."""
    core = CrossSection.square([2 * (half_length - radius), 2 * (half_width - radius)], center=True)
    return core.offset(radius, JoinType.Round, quality=segments)


def circle(center, radius, segments=SEGMENTS):
    return CrossSection.circle(radius, segments).translate(list(center))


def polygon(points):
    """Closed polygon from (x, y) points, in either winding order."""
    cs = CrossSection([list(points)])
    return cs if cs.area() > 0 else CrossSection([list(points)[::-1]])


def extrude(profile, z0, z1):
    """Extrude a CrossSection from z0 to z1."""
    return Manifold.extrude(profile, z1 - z0).translate([0, 0, z0])


def chamfer_steps(outer, inner_at, z0, height, steps=12):
    """Approximate a sloped inside wall with thin slabs.

    inner_at(d) returns the opening profile at inset d (0 at z0, height at
    the top for a 45 deg slope). 0.1 mm steps are finer than a print layer.
    """
    part = Manifold()
    dz = height / steps
    for s in range(steps):
        d = (s + 0.5) * dz
        part += extrude(outer - inner_at(d), z0 + s * dz, z0 + (s + 1) * dz)
    return part


def arc_points(cx, cy, r, a0, a1, n=48, y_down=False):
    """Points along an arc from angle a0 to a1 (radians).

    y_down=True for image coordinates, where y grows downward.
    """
    t = np.linspace(a0, a1, n)
    sign = -1 if y_down else 1
    return list(zip(cx + r * np.cos(t), cy + sign * r * np.sin(t)))


def hexagon(center, r):
    """Hexagon with corner radius r, pointy ends along Y."""
    x, y = center
    return polygon([(x + r * math.cos(math.radians(90 + 60 * n)), y + r * math.sin(math.radians(90 + 60 * n))) for n in range(6)])


def hex_grid(r, web, fits, rows=range(-20, 21), cols=range(-30, 31)):
    """Union of hex holes on a staggered grid, keeping those where fits(x, y)."""
    flat = r * math.sqrt(3)
    pitch_x = flat + web
    pitch_y = 1.5 * r + web * math.sqrt(3) / 2
    holes = CrossSection()
    count = 0
    for j in rows:
        shift = 0 if j % 2 == 0 else pitch_x / 2
        for i in cols:
            c = (i * pitch_x + shift, j * pitch_y)
            if fits(*c):
                holes += hexagon(c, r)
                count += 1
    return holes, count


def image_to_model(scale, center=(0, 0), mirror_x=False):
    """Return a function mapping image pixels to model mm.

    scale is mm per pixel, center the image pixel that lands on the origin.
    Set mirror_x for features read from the face that prints on the bed.
    """
    cx, cy = center
    sx = -scale if mirror_x else scale

    def to_model(px, py):
        return ((px - cx) * sx, (cy - py) * scale)

    return to_model
