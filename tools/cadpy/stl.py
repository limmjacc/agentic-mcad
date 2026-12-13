"""Read and write binary STL with numpy."""
import struct

import numpy as np

_RECORD = np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])


def write_stl(manifold, path, header="cadpy export"):
    """Write a manifold3d Manifold to a binary STL. Returns triangle count."""
    mesh = manifold.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]
    tris = verts[np.asarray(mesh.tri_verts)]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(tris), dtype=_RECORD)
    rec["n"], rec["v"] = normals, tris.reshape(-1, 9)
    with open(path, "wb") as fh:
        fh.write(header.encode()[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tris)))
        fh.write(rec.tobytes())
    return len(tris)


def read_stl(path):
    """Triangles as an (n, 3, 3) array. Handles binary and ASCII STL."""
    data = open(path, "rb").read()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        verts = [list(map(float, line.split()[1:])) for line in data.decode().splitlines() if line.strip().startswith("vertex")]
        return np.array(verts).reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    return np.frombuffer(data[84:84 + n * 50], dtype=_RECORD)["v"].reshape(-1, 3, 3)


def size(path):
    """Overall size (x, y, z) in mm, from the actual triangles."""
    v = read_stl(path).reshape(-1, 3)
    return np.ptp(v, axis=0)
