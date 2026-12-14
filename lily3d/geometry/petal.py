"""Superficie paramétrica de un pétalo de lirio."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PetalParams:
    length: float
    width: float
    curl: float
    cup: float
    tip_hook: float
    wave: float
    twist: float
    azimuth: float
    tilt: float
    radial_offset: float
    droop: float
    bloom: float
    inner: bool
    shape: str = "lily"
    layer: float = 0.0


def width_envelope(u: np.ndarray, shape: str = "lily") -> np.ndarray:
    """Perfil de anchura según la especie."""
    u = np.clip(u, 0.0, 1.0)
    if shape == "rose":
        rise = np.sin(np.clip(u / 0.28, 0.0, 1.0) * np.pi * 0.5) ** 0.7
        fall = np.cos(np.clip((u - 0.55) / 0.45, 0.0, 1.0) * np.pi * 0.5) ** 0.85
        envelope = np.where(u < 0.55, rise, np.maximum(fall, 0.22))
        return np.maximum(envelope, 0.08)
    if shape == "tulip":
        rise = np.sin(np.clip(u / 0.34, 0.0, 1.0) * np.pi * 0.5) ** 0.9
        fall = np.cos(np.clip((u - 0.48) / 0.52, 0.0, 1.0) * np.pi * 0.5) ** 1.05
        envelope = np.where(u < 0.48, rise, fall)
        return np.maximum(envelope, 0.06 * (1.0 - u))
    if shape == "lavender":
        envelope = np.sin(np.pi * np.clip(u, 0.0, 1.0)) ** 0.65
        return np.maximum(envelope, 0.12)
    rise = np.sin(np.clip(u / 0.36, 0.0, 1.0) * np.pi * 0.5) ** 0.8
    fall = np.cos(np.clip((u - 0.42) / 0.58, 0.0, 1.0) * np.pi * 0.48) ** 1.25
    envelope = np.where(u < 0.42, rise, fall)
    envelope = np.maximum(envelope, 0.035 * (1.0 - u))
    return envelope


def petal_local_points(u: np.ndarray, v: np.ndarray, params: PetalParams) -> np.ndarray:
    """Evalúa la superficie en coordenadas locales del pétalo.

    u ∈ [0, 1] recorre base → punta.
    v ∈ [-1, 1] recorre borde izquierdo → borde derecho.
    """
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    bloom = float(np.clip(params.bloom, 0.0, 1.0))
    open_factor = 0.28 + 0.72 * bloom

    envelope = width_envelope(u, params.shape)
    wave_freq = 11.0 if params.shape == "lily" else 6.0
    edge_wave = 1.0 + params.wave * np.sin((u * wave_freq + params.azimuth) * np.pi) * np.abs(v) ** 1.6
    if params.shape == "lily":
        edge_wave += 0.035 * np.sin((u * 17.0 + params.twist) * np.pi) * np.abs(v) ** 2.2
    half_width = 0.5 * params.width * envelope * edge_wave * (0.72 + 0.28 * bloom)

    x = v * half_width
    y = u * params.length * (0.82 + 0.18 * bloom)

    # Curvatura longitudinal: el pétalo se abre hacia afuera al desplegarse.
    outward = params.curl * (u ** 1.35) * params.length * open_factor
    # Copa transversal: los bordes se elevan respecto al nervio central.
    cup = params.cup * (v ** 2) * params.width * np.sin(np.pi * np.clip(u, 0.0, 1.0)) * 0.42
    # Gancho de la punta. En el lirio oriental la punta se recurva hacia atrás.
    hook_power = 2.4 if params.shape == "lily" else 3.2
    hook = params.tip_hook * (u ** hook_power) * params.length * (0.55 + 0.45 * bloom)
    z = outward + cup - hook
    if params.shape == "lily":
        z -= 0.10 * params.length * np.clip((u - 0.62) / 0.38, 0.0, 1.0) ** 1.6 * open_factor
        z += 0.035 * params.width * np.sin(u * np.pi) * (1.0 - v ** 2)

    twist = params.twist * u * v * params.width * 0.18
    x = x + twist
    y = y - params.droop * (u ** 2) * params.length * open_factor

    return np.stack([x, y, z], axis=-1)


def _rotation_y(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float64)


def _rotation_x(angle: float) -> np.ndarray:
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=np.float64)


def transform_petal_points(local: np.ndarray, params: PetalParams) -> np.ndarray:
    """Orienta el pétalo alrededor del eje floral con volumen 3D."""
    bloom = float(np.clip(params.bloom, 0.0, 1.0))
    closed_tilt = 0.18 if params.inner else 0.28
    tilt = closed_tilt + (params.tilt - closed_tilt) * bloom
    rotation = _rotation_y(params.azimuth) @ _rotation_x(tilt)
    world = local @ rotation.T
    radial = params.radial_offset * (0.35 + 0.65 * bloom)
    offset = np.array(
        [
            np.sin(params.azimuth) * radial,
            0.02,
            np.cos(params.azimuth) * radial,
        ],
        dtype=np.float64,
    )
    return world + offset


def evaluate_petal(u: np.ndarray, v: np.ndarray, params: PetalParams) -> np.ndarray:
    return transform_petal_points(petal_local_points(u, v, params), params)


def petal_normals(u: np.ndarray, v: np.ndarray, params: PetalParams, eps: float = 1e-3) -> np.ndarray:
    u = np.asarray(u, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    du = evaluate_petal(np.clip(u + eps, 0.0, 1.0), v, params) - evaluate_petal(
        np.clip(u - eps, 0.0, 1.0), v, params
    )
    dv = evaluate_petal(u, np.clip(v + eps, -1.0, 1.0), params) - evaluate_petal(
        u, np.clip(v - eps, -1.0, 1.0), params
    )
    normals = np.cross(du, dv)
    lengths = np.linalg.norm(normals, axis=-1, keepdims=True)
    lengths = np.maximum(lengths, 1e-8)
    return normals / lengths


def make_petal_params(
    index: int,
    petal_count: int,
    rng: np.random.Generator,
    bloom: float,
) -> PetalParams:
    """Crea un pétalo con variación natural. Los impares son tépalos externos."""
    inner = (index % 2) == 0
    azimuth = (2.0 * np.pi * index / petal_count) + rng.uniform(-0.07, 0.07)
    if inner:
        length = 1.28 * rng.uniform(0.96, 1.05)
        width = 0.46 * rng.uniform(0.94, 1.06)
        tilt = rng.uniform(0.42, 0.58)
        curl = rng.uniform(0.40, 0.54)
        cup = rng.uniform(0.62, 0.80)
        tip_hook = rng.uniform(0.16, 0.24)
        droop = rng.uniform(0.03, 0.07)
        radial_offset = rng.uniform(0.03, 0.055)
    else:
        length = 1.42 * rng.uniform(0.95, 1.07)
        width = 0.56 * rng.uniform(0.94, 1.08)
        tilt = rng.uniform(0.92, 1.12)
        curl = rng.uniform(0.58, 0.74)
        cup = rng.uniform(0.40, 0.56)
        tip_hook = rng.uniform(0.28, 0.40)
        droop = rng.uniform(0.12, 0.20)
        radial_offset = rng.uniform(0.055, 0.09)

    return PetalParams(
        length=length,
        width=width,
        curl=curl,
        cup=cup,
        tip_hook=tip_hook,
        wave=rng.uniform(0.035, 0.07),
        twist=rng.uniform(-0.18, 0.18),
        azimuth=azimuth,
        tilt=tilt,
        radial_offset=radial_offset,
        droop=droop,
        bloom=bloom,
        inner=inner,
        shape="lily",
        layer=0.0 if inner else 1.0,
    )


def make_rose_petal_params(index: int, petal_count: int, rng: np.random.Generator, bloom: float) -> PetalParams:
    layer = index / max(petal_count - 1, 1)
    azimuth = index * 2.399963 + rng.uniform(-0.05, 0.05)
    return PetalParams(
        length=(0.38 + 0.34 * layer) * rng.uniform(0.94, 1.06),
        width=(0.30 + 0.18 * layer) * rng.uniform(0.94, 1.07),
        curl=0.12 + 0.28 * layer,
        cup=0.78 - 0.18 * layer,
        tip_hook=0.03 + 0.05 * layer,
        wave=rng.uniform(0.02, 0.05),
        twist=rng.uniform(-0.12, 0.12),
        azimuth=azimuth,
        tilt=0.18 + 0.92 * layer,
        radial_offset=0.01 + 0.04 * layer,
        droop=0.02 + 0.08 * layer,
        bloom=bloom,
        inner=layer < 0.35,
        shape="rose",
        layer=layer,
    )


def make_tulip_petal_params(index: int, petal_count: int, rng: np.random.Generator, bloom: float) -> PetalParams:
    inner = index < 3
    azimuth = (2.0 * np.pi * index / petal_count) + (0.0 if inner else np.pi / petal_count) + rng.uniform(-0.04, 0.04)
    return PetalParams(
        length=(0.92 if inner else 1.02) * rng.uniform(0.96, 1.04),
        width=(0.46 if inner else 0.52) * rng.uniform(0.95, 1.05),
        curl=0.18 if inner else 0.28,
        cup=0.85 if inner else 0.72,
        tip_hook=0.06 if inner else 0.10,
        wave=rng.uniform(0.015, 0.035),
        twist=rng.uniform(-0.08, 0.08),
        azimuth=azimuth,
        tilt=(0.22 if inner else 0.38) + rng.uniform(-0.03, 0.03),
        radial_offset=0.02 if inner else 0.035,
        droop=0.02,
        bloom=bloom,
        inner=inner,
        shape="tulip",
        layer=0.0 if inner else 1.0,
    )


def make_lavender_petal_params(index: int, rng: np.random.Generator, bloom: float) -> PetalParams:
    return PetalParams(
        length=0.11 * rng.uniform(0.9, 1.1),
        width=0.07 * rng.uniform(0.9, 1.12),
        curl=0.22,
        cup=0.55,
        tip_hook=0.04,
        wave=0.02,
        twist=rng.uniform(-0.2, 0.2),
        azimuth=index * 2.2 + rng.uniform(-0.2, 0.2),
        tilt=rng.uniform(0.7, 1.15),
        radial_offset=0.012,
        droop=0.04,
        bloom=bloom,
        inner=index % 2 == 0,
        shape="lavender",
        layer=0.5,
    )
