"""Muestreo de partículas y trazos sobre superficies."""

from __future__ import annotations

import numpy as np

from lily3d.geometry.petal import PetalParams, evaluate_petal, petal_normals, width_envelope


def low_discrepancy_uv(count: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Muestra UV con una secuencia de baja discrepancia y jitter reproducible."""
    if count <= 0:
        return np.zeros(0), np.zeros(0)
    indices = np.arange(count, dtype=np.float64)
    golden = 0.5 * (1.0 + np.sqrt(5.0))
    u = np.mod(indices / golden + rng.random(), 1.0)
    v = 2.0 * np.mod(indices * golden + rng.random(), 1.0) - 1.0
    # Evita una franja exacta en los bordes y reduce el aspecto de cuadrícula.
    u = np.clip(u * 0.96 + 0.02, 0.0, 1.0)
    v = np.clip(v * 0.96, -1.0, 1.0)
    return u, v


def weighted_surface_samples(
    count: int,
    rng: np.random.Generator,
    edge_bias: float = 0.22,
    vein_bias: float = 0.16,
    shape: str = "lily",
) -> tuple[np.ndarray, np.ndarray]:
    u, v = low_discrepancy_uv(count, rng)
    mix = rng.random(count)
    edge_mask = mix < edge_bias
    vein_mask = (mix >= edge_bias) & (mix < edge_bias + vein_bias)
    v = np.where(edge_mask, np.sign(np.where(v == 0.0, 1.0, v)) * rng.uniform(0.86, 1.0, size=count), v)
    v = np.where(vein_mask, v * 0.12, v)
    # Un poco más de puntos hacia la zona media, donde el pétalo es más ancho.
    envelope = width_envelope(u, shape)
    keep = rng.random(count) < (0.35 + 0.65 * envelope)
    if np.any(~keep):
        u_alt, v_alt = low_discrepancy_uv(int(np.sum(~keep)), rng)
        u = u.copy()
        v = v.copy()
        u[~keep] = u_alt
        v[~keep] = v_alt
    return u, v


def sample_petal_particles(
    params: PetalParams,
    count: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    u, v = weighted_surface_samples(count, rng, shape=params.shape)
    positions = evaluate_petal(u, v, params)
    normals = petal_normals(u, v, params)
    sizes = rng.uniform(0.55, 1.35, size=count) * (0.75 + 0.45 * np.abs(v))
    chroma = rng.uniform(-0.06, 0.08, size=count)
    return positions, normals, sizes, np.stack([u, v, chroma], axis=-1)


def sample_edge_particles(
    params: PetalParams,
    count: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    if count <= 0:
        return np.zeros((0, 3)), np.zeros(0)
    half = count // 2
    rest = count - half
    u_left = np.clip(np.linspace(0.02, 0.99, half) + rng.uniform(-0.01, 0.01, size=half), 0.0, 1.0)
    u_right = np.clip(np.linspace(0.02, 0.99, rest) + rng.uniform(-0.01, 0.01, size=rest), 0.0, 1.0)
    v_left = np.full(half, -1.0) + rng.uniform(-0.02, 0.02, size=half)
    v_right = np.full(rest, 1.0) + rng.uniform(-0.02, 0.02, size=rest)
    u = np.concatenate([u_left, u_right])
    v = np.clip(np.concatenate([v_left, v_right]), -1.0, 1.0)
    positions = evaluate_petal(u, v, params)
    sizes = rng.uniform(0.8, 1.45, size=count)
    return positions, sizes


def petal_vein_lines(params: PetalParams, samples: int = 28) -> np.ndarray:
    """Devuelve segmentos de nervaduras como pares de puntos consecutivos aplanados."""
    u = np.linspace(0.04, 0.98, samples)
    vein_vs = (-0.62, -0.32, 0.0, 0.32, 0.62)
    segments = []
    for vein_v in vein_vs:
        v = np.full_like(u, vein_v)
        if vein_v != 0.0:
            v = v * (0.55 + 0.45 * width_envelope(u, params.shape))
        points = evaluate_petal(u, v, params)
        segments.append(np.stack([points[:-1], points[1:]], axis=1).reshape(-1, 3))
    return np.vstack(segments) if segments else np.zeros((0, 3))


def mesh_from_petal(
    params: PetalParams,
    u_count: int,
    v_count: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    us = np.linspace(0.0, 1.0, u_count)
    vs = np.linspace(-1.0, 1.0, v_count)
    uu, vv = np.meshgrid(us, vs, indexing="ij")
    u_flat = uu.reshape(-1)
    v_flat = vv.reshape(-1)
    vertices = evaluate_petal(u_flat, v_flat, params)
    normals = petal_normals(u_flat, v_flat, params)

    indices = []
    wire = []
    for i in range(u_count - 1):
        for j in range(v_count - 1):
            a = i * v_count + j
            b = a + 1
            c = (i + 1) * v_count + j
            d = c + 1
            indices.extend([a, c, b, b, c, d])
            if j % 3 == 0:
                wire.extend([a, c])
            if i % 4 == 0:
                wire.extend([a, b])
        last = i * v_count + (v_count - 1)
        wire.extend([last, last + v_count])
    for j in range(v_count - 1):
        a = (u_count - 1) * v_count + j
        wire.extend([a, a + 1])

    return (
        vertices,
        normals,
        np.asarray(indices, dtype=np.int32),
        np.asarray(wire, dtype=np.int32),
        np.stack([u_flat, v_flat], axis=-1),
    )


def take_stable_prefix(array: np.ndarray, count: int) -> np.ndarray:
    if count >= len(array):
        return array
    return array[:count]
