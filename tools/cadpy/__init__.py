"""cadpy: shared helpers for the parts in this repo.

export: STL and STEP export of build123d parts, mesh comparison.
preview: renders, face images, cross-sections, trace overlays.
geometry: fast 2.5D profiles on manifold3d, for quick experiments.
See docs/pipeline.md.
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
from .preview import overlay_trace, render_face, render_view, slice_profile
from .stl import read_stl, size, write_stl
from .export import compare, export_part, surface_deviation
