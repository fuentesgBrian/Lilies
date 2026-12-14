"""Tallo, hojas lanceoladas, estambres y pistilo."""

from __future__ import annotations

import numpy as np


def _normalize(vectors: np.ndarray) -> np.ndarray:
    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.maximum(lengths, 1e-8)


def stem_centerline(
    samples: int = 48,
    length: float = 2.35,
    curve: float = 0.22,
    origin: np.ndarray | None = None,
    lean: float = 0.0,
) -> np.ndarray:
    t = np.linspace(0.0, 1.0, samples)
    x = curve * np.sin(t * np.pi * 0.85) * t + lean * t
    y = -length * t
    z = curve * 0.35 * np.sin(t * np.pi * 1.4) * t
    points = np.stack([x, y, z], axis=-1)
    if origin is not None:
        points = points + np.asarray(origin, dtype=np.float64)
    return points


def tube_along_curve(
    centerline: np.ndarray,
    radius: float,
    radial_segments: int = 8,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Genera un tubo de baja resolución alrededor de una polilínea."""
    count = len(centerline)
    tangents = np.zeros_like(centerline)
    tangents[1:-1] = centerline[2:] - centerline[:-2]
    tangents[0] = centerline[1] - centerline[0]
    tangents[-1] = centerline[-1] - centerline[-2]
    tangents = _normalize(tangents)

    up = np.array([0.0, 0.0, 1.0])
    normals = np.cross(tangents, up)
    fallback = np.linalg.norm(normals, axis=-1) < 1e-6
    normals[fallback] = np.cross(tangents[fallback], np.array([1.0, 0.0, 0.0]))
    normals = _normalize(normals)
    binormals = _normalize(np.cross(tangents, normals))

    angles = np.linspace(0.0, 2.0 * np.pi, radial_segments, endpoint=False)
    ring = []
    for i in range(count):
        taper = 1.0 - 0.28 * (i / max(count - 1, 1))
        circle = (
            np.cos(angles)[:, None] * normals[i]
            + np.sin(angles)[:, None] * binormals[i]
        )
        ring.append(centerline[i] + circle * radius * taper)
    vertices = np.vstack(ring)

    indices = []
    for i in range(count - 1):
        for j in range(radial_segments):
            a = i * radial_segments + j
            b = i * radial_segments + (j + 1) % radial_segments
            c = (i + 1) * radial_segments + j
            d = (i + 1) * radial_segments + (j + 1) % radial_segments
            indices.extend([a, c, b, b, c, d])

    return vertices, np.asarray(indices, dtype=np.int32), centerline


def leaf_surface(
    origin: np.ndarray,
    direction: np.ndarray,
    length: float,
    width: float,
    u_count: int = 18,
    v_count: int = 10,
) -> tuple[np.ndarray, np.ndarray]:
    direction = direction / max(np.linalg.norm(direction), 1e-8)
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(direction, up)
    if np.linalg.norm(side) < 1e-6:
        side = np.array([1.0, 0.0, 0.0])
    side = side / np.linalg.norm(side)
    normal = _normalize(np.cross(side, direction)[None, :])[0]

    us = np.linspace(0.0, 1.0, u_count)
    vs = np.linspace(-1.0, 1.0, v_count)
    uu, vv = np.meshgrid(us, vs, indexing="ij")
    envelope = np.sin(np.pi * np.clip(uu, 0.0, 1.0)) ** 0.75
    envelope *= np.clip(1.15 - 0.35 * uu, 0.2, 1.0)
    local_x = vv * 0.5 * width * envelope
    local_y = uu * length
    local_z = 0.08 * width * (vv ** 2) * np.sin(np.pi * uu) - 0.12 * length * (uu ** 2)
    points = (
        origin
        + local_y[..., None] * direction
        + local_x[..., None] * side
        + local_z[..., None] * normal
    )
    vertices = points.reshape(-1, 3)

    indices = []
    for i in range(u_count - 1):
        for j in range(v_count - 1):
            a = i * v_count + j
            b = a + 1
            c = (i + 1) * v_count + j
            d = c + 1
            indices.extend([a, c, b, b, c, d])
    return vertices, np.asarray(indices, dtype=np.int32)


def stamen_curve(
    azimuth: float,
    length: float,
    spread: float,
    samples: int = 16,
) -> np.ndarray:
    t = np.linspace(0.0, 1.0, samples)
    radial = spread * (t ** 1.15)
    x = np.sin(azimuth) * radial
    z = np.cos(azimuth) * radial
    y = 0.06 + length * t - 0.08 * (t ** 2)
    return np.stack([x, y, z], axis=-1)


def anther_points(tip: np.ndarray, azimuth: float, rng: np.random.Generator, count: int = 18) -> np.ndarray:
    axis = np.array([np.sin(azimuth), 0.15, np.cos(azimuth)], dtype=np.float64)
    axis = axis / np.linalg.norm(axis)
    helper = np.array([0.0, 1.0, 0.0])
    side = np.cross(axis, helper)
    side = side / max(np.linalg.norm(side), 1e-8)
    up = np.cross(side, axis)
    t = rng.uniform(-0.045, 0.045, size=count)
    jitter = rng.normal(0.0, 0.008, size=(count, 3))
    return tip + t[:, None] * axis + jitter + 0.012 * up


def pistil_curve(samples: int = 18, length: float = 0.62) -> np.ndarray:
    t = np.linspace(0.0, 1.0, samples)
    x = 0.012 * np.sin(t * np.pi)
    y = 0.04 + length * t
    z = 0.008 * np.cos(t * np.pi * 0.6)
    return np.stack([x, y, z], axis=-1)


def ellipsoid_mesh(
    center: np.ndarray,
    axis: np.ndarray,
    length: float,
    radius: float,
    u_count: int = 8,
    v_count: int = 6,
) -> tuple[np.ndarray, np.ndarray]:
    """Elipsoide orientado para anteras, estigma y centros florales."""
    axis = np.asarray(axis, dtype=np.float64)
    axis = axis / max(np.linalg.norm(axis), 1e-8)
    helper = np.array([0.0, 1.0, 0.0]) if abs(axis[1]) < 0.92 else np.array([1.0, 0.0, 0.0])
    side = np.cross(axis, helper)
    side = side / max(np.linalg.norm(side), 1e-8)
    up = np.cross(side, axis)

    us = np.linspace(0.0, 1.0, u_count)
    vs = np.linspace(0.0, 2.0 * np.pi, v_count, endpoint=False)
    uu, vv = np.meshgrid(us, vs, indexing="ij")
    polar = uu * np.pi
    local = (
        np.cos(polar)[..., None] * axis * (length * 0.5)
        + np.sin(polar)[..., None] * np.cos(vv)[..., None] * side * radius
        + np.sin(polar)[..., None] * np.sin(vv)[..., None] * up * radius
    )
    vertices = (local + np.asarray(center, dtype=np.float64)).reshape(-1, 3)

    indices = []
    for i in range(u_count - 1):
        for j in range(v_count):
            a = i * v_count + j
            b = i * v_count + (j + 1) % v_count
            c = (i + 1) * v_count + j
            d = (i + 1) * v_count + (j + 1) % v_count
            indices.extend([a, c, b, b, c, d])
    return vertices, np.asarray(indices, dtype=np.int32)
