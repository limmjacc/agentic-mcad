"""cadpy: local geometry, export and preview helpers for 2.5D printable parts.

A stand-in and companion for the Zoo engine. See docs/python-pipeline.md.
"""
from .geometry import (
    arc_points,
    chamfer_steps,
    circle,
    extrude,
    hex_grid,
    hexagon,
    image_to_model,
    polygon,
    rounded_rect,
)
from .preview import overlay_trace, render_face, slice_profile
from .stl import read_stl, size, write_stl
