"""Export build123d parts and compare meshes."""
import os

import numpy as np

from .stl import read_stl


def export_part(part, base_path, tolerance=0.005, angular_tolerance=0.05):
    """Write base_path.stl and base_path.step, print size and volume."""
    from build123d import export_step, export_stl

    os.makedirs(os.path.dirname(base_path), exist_ok=True)
    export_stl(part, base_path + ".stl", tolerance=tolerance, angular_tolerance=angular_tolerance)
    export_step(part, base_path + ".step")
    bb = part.bounding_box()
    print(f"{os.path.basename(base_path)}: size {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, volume {part.volume:.1f} mm3, solids {len(part.solids())}")
    return base_path + ".stl"


def load_manifold(stl_path):
    """Load an STL as a manifold3d Manifold, merging duplicate vertices."""
    from manifold3d import Manifold, Mesh

    tris = read_stl(stl_path).reshape(-1, 3).astype(np.float64)
    verts, idx = np.unique(np.round(tris, 5), axis=0, return_inverse=True)
    mesh = Mesh(vert_properties=verts.astype(np.float32), tri_verts=idx.reshape(-1, 3).astype(np.uint32))
    try:
        return Manifold(mesh)
    except Exception:
        mesh.merge()  # stitch T-junctions and near-duplicate edges
        return Manifold(mesh)


def mesh_volume(stl_path):
    """Volume from the signed tetrahedra of the triangles. Works on any closed
    mesh, even one manifold3d rejects (for example meshes with T-junctions)."""
    t = read_stl(stl_path).astype(np.float64)
    return float(abs(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()) / 6)


def surface_deviation(part, stl_path, samples=1500, seed=0):
    """Distances from an STL's vertices to a build123d part's exact surface.

    Mesh vertices sit on the true surface, so for a faithful port every
    distance is about zero. Returns (max, mean, points further than 0.01 mm).
    """
    from build123d import Vertex

    v = np.unique(np.round(read_stl(stl_path).reshape(-1, 3), 4), axis=0)
    if len(v) > samples:
        v = v[np.random.default_rng(seed).choice(len(v), samples, replace=False)]
    d = np.array([part.distance_to(Vertex(*map(float, p))) for p in v])
    return float(d.max()), float(d.mean()), v[d > 0.01]


def compare(stl_a, stl_b):
    """Compare two STLs: sizes, volumes and, when both load as manifolds, the
    volume of their difference (material in one part but not the other).
    A small difference comes from different tessellation of curves."""
    va, vb = mesh_volume(stl_a), mesh_volume(stl_b)
    out = {
        "size_a": np.ptp(read_stl(stl_a).reshape(-1, 3), axis=0).round(3).tolist(),
        "size_b": np.ptp(read_stl(stl_b).reshape(-1, 3), axis=0).round(3).tolist(),
        "volume_a": round(va, 2),
        "volume_b": round(vb, 2),
        "volume_percent": round(100 * (vb - va) / va, 4),
    }
    try:
        a, b = load_manifold(stl_a), load_manifold(stl_b)
        diff = (a - b).volume() + (b - a).volume()
        out["difference_volume"] = round(diff, 3)
        out["difference_percent"] = round(100 * diff / max(va, vb), 4)
    except Exception:
        out["difference_volume"] = "n/a (mesh not manifold)"
    return out
