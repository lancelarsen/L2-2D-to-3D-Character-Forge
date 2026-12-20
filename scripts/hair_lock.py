"""Sweep one editable hair guide into a closed, tapered solid."""

import numpy as np
import trimesh


def _unit(vector):
    length = np.linalg.norm(vector)
    if length < 1e-10:
        raise ValueError("Undefined direction. Check the guide and front vector.")
    return vector / length


def _sample(knots, steps):
    """Interpolate positions by chord length and keep half-widths positive."""
    xyz, widths = knots[:, :3], knots[:, 3]
    edges = np.diff(xyz, axis=0)
    lengths = np.linalg.norm(edges, axis=1)
    if np.any(lengths <= 1e-10):
        raise ValueError("Adjacent guide points must differ")
    slopes = edges / lengths[:, None]
    tangents = np.vstack((slopes[0], (slopes[:-1] + slopes[1:]) / 2, slopes[-1]))
    if np.any(np.linalg.norm(tangents, axis=1) < 1e-6):
        raise ValueError("Add points around a reversing bend")
    # Keep taper monotone between knots, with a smooth change at the widest point.
    dw = np.diff(widths) / lengths
    left, right = dw[:-1], dw[1:]
    interior = np.divide(2 * left * right, left + right, out=np.zeros_like(left),
                         where=left * right > 0)
    taper = np.r_[dw[0], interior, dw[-1]]
    t = np.arange(steps)[:, None] / steps
    ease = t * t * (3 - 2 * t)
    samples = []
    for i, length in enumerate(lengths):
        pos = xyz[i] + ease * edges[i]
        pos += length * t * (1 - t) * ((1 - t) * tangents[i] - t * tangents[i + 1])
        width = widths[i] + ease * (widths[i + 1] - widths[i])
        width += length * t * (1 - t) * ((1 - t) * taper[i] - t * taper[i + 1])
        samples.append(np.hstack((pos, width)))
    return np.vstack([*samples, knots[-1]])


def sweep_lock(knots, front, *, depth=0.65, twist=0.0, ridge=0.07, phase=0.0,
               sides=16, steps=5):
    """Return a trimesh solid. Knots are (x, y, z, half_width) from root to tip.

    Front sets the thin axis at the root. Twist and ridge phase are in radians.
    The closing disks need small, positive end radii. Check collisions against
    the intended assembly and check tight bends for self-intersections.
    """
    knots, front = np.asarray(knots, dtype=float), np.asarray(front, dtype=float)
    if (knots.ndim != 2 or knots.shape[1] != 4 or len(knots) < 2
            or not np.isfinite(knots).all() or np.any(knots[:, 3] <= 0)):
        raise ValueError("Supply at least two finite XYZ points with positive half-widths")
    if front.shape != (3,) or not np.isfinite(front).all():
        raise ValueError("Supply a finite front vector")
    if (not np.isfinite([depth, twist, ridge, phase]).all()
            or not 0 < depth <= 1 or not 0 <= ridge <= 0.25):
        raise ValueError("Expected 0 < depth <= 1 and 0 <= ridge <= 0.25")
    if not isinstance(sides, int) or sides < 10 or not isinstance(steps, int) or steps < 1:
        raise ValueError("Use at least ten sides and one step per segment")

    path = _sample(knots, steps)
    centers = path[:, :3]
    distances = np.r_[0., np.linalg.norm(np.diff(centers, axis=0), axis=1).cumsum()]
    angle = 2 * np.pi * np.arange(sides) / sides
    rings = []
    previous = None
    samples = zip(path, np.gradient(centers, axis=0), distances / distances[-1])
    for (x, y, z, width), direction, t in samples:
        tangent = _unit(direction)
        if previous is None:
            normal = _unit(front - tangent * np.dot(tangent, front))
        else:
            # Minimal rotation from the last tangent avoids flips at inflections.
            axis = np.cross(previous, tangent)
            cosine = np.dot(previous, tangent)
            if cosine < -0.99999:
                raise ValueError("Add samples around the turn")
            delta = np.cross(axis, normal)
            normal = _unit(normal + delta + np.cross(axis, delta) / (1 + cosine))
        previous = tangent
        thin = normal * np.cos(twist * t) + np.cross(tangent, normal) * np.sin(twist * t)
        wide = np.cross(thin, tangent)
        relief = np.cos(3 * angle + phase + 0.8 * np.sin(5 * t + phase))
        radii = width * (1 + ridge * relief)
        rings.append([x, y, z] + np.outer(radii * np.cos(angle), wide)
                     + np.outer(depth * radii * np.sin(angle), thin))

    end = len(rings) * sides
    vertices = np.vstack([*rings, centers[0], centers[-1]])
    start = np.arange(end - sides)
    following = start - start % sides + (start + 1) % sides
    j = np.arange(sides)
    k = (j + 1) % sides
    faces = np.vstack((np.column_stack((start, following, start + sides)),
                       np.column_stack((following, following + sides, start + sides)),
                       np.column_stack((np.full(sides, end), k, j)),
                       np.column_stack((np.full(sides, end + 1), end - sides + j, end - sides + k))))
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    # Populate smooth normals for exporters that only write cached attributes.
    _ = mesh.vertex_normals
    return mesh
