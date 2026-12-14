"""Ramos y cabezas florales por especie."""

from __future__ import annotations

from typing import Any

import numpy as np

from lily3d.config import MESH_U, MESH_V, ROSE_MESH_U, ROSE_MESH_V, TULIP_MESH_U, TULIP_MESH_V
from lily3d.geometry.petal import (
    PetalParams,
    make_lavender_petal_params,
    make_petal_params,
    make_rose_petal_params,
    make_tulip_petal_params,
)
from lily3d.geometry.sampling import (
    mesh_from_petal,
    petal_vein_lines,
    sample_edge_particles,
    sample_petal_particles,
    take_stable_prefix,
)
from lily3d.geometry.stem import (
    anther_points,
    ellipsoid_mesh,
    leaf_surface,
    pistil_curve,
    stamen_curve,
    stem_centerline,
    tube_along_curve,
)


def _lerp_color(a: np.ndarray, b: np.ndarray, t: np.ndarray | float) -> np.ndarray:
    t_arr = np.asarray(t, dtype=np.float64)
    if t_arr.ndim == 0:
        t_arr = np.full((1, 1), float(t_arr))
    elif t_arr.ndim == 1:
        t_arr = t_arr[:, None]
    return a + (b - a) * t_arr


def petal_colors(
    uv: np.ndarray,
    chroma: np.ndarray,
    palette: dict[str, Any],
    shape: str = "lily",
    layer: float = 0.0,
) -> np.ndarray:
    u = uv[:, 0]
    v = np.abs(uv[:, 1])
    base = np.asarray(palette["petal_base"], dtype=np.float64)
    mid = np.asarray(palette["petal_mid"], dtype=np.float64)
    tip = np.asarray(palette["petal_tip"], dtype=np.float64)
    edge = np.asarray(palette["petal_edge"], dtype=np.float64)
    body = np.where(u[:, None] < 0.55, _lerp_color(base, mid, u / 0.55), _lerp_color(mid, tip, (u - 0.55) / 0.45))
    colors = _lerp_color(body, edge, np.clip((v - 0.55) / 0.45, 0.0, 1.0) * 0.55)

    if shape == "lily":
        throat = np.array([0.55, 0.74, 0.16], dtype=np.float64)
        throat_w = np.clip(1.0 - u / 0.34, 0.0, 1.0) * np.clip(1.0 - v / 0.62, 0.0, 1.0)
        colors = _lerp_color(colors, throat, throat_w * 0.82)
        speck = ((np.sin(u * 47.0 + v * 19.0) * np.cos(u * 23.0 - v * 31.0)) > 0.62) & (u < 0.68) & (v < 0.72)
        colors = np.where(speck[:, None], colors * 0.38, colors)
    elif shape == "rose":
        center = np.asarray(palette["petal_base"], dtype=np.float64) * 0.75
        colors = _lerp_color(center, colors, 0.35 + 0.65 * layer)
        colors = _lerp_color(colors, edge, np.clip((u - 0.7) / 0.3, 0.0, 1.0) * 0.25)
    elif shape == "lavender":
        violet = np.array([0.46, 0.28, 0.78], dtype=np.float64)
        colors = _lerp_color(colors, violet, 0.55)
    elif shape == "tulip":
        colors = _lerp_color(colors, edge, np.clip((u - 0.62) / 0.38, 0.0, 1.0) * 0.2)

    vein = np.exp(-((np.abs(v) - 0.0) / 0.07) ** 2)
    for offset in (0.30, 0.58):
        vein = np.maximum(vein, np.exp(-((np.abs(v) - offset) / 0.045) ** 2))
    vein *= np.clip((u - 0.06) / 0.2, 0.0, 1.0) * np.clip((0.96 - u) / 0.16, 0.0, 1.0)
    colors = colors * (1.0 - 0.24 * vein)[:, None]
    edge_thin = np.clip((v - 0.82) / 0.18, 0.0, 1.0)
    colors = _lerp_color(colors, np.clip(colors + 0.12, 0.0, 1.0), edge_thin * 0.35)

    colors = np.clip(colors + chroma[:, None], 0.0, 1.0)
    return colors


def _repeat_color(color: list[float] | np.ndarray, count: int) -> np.ndarray:
    return np.repeat(np.asarray(color, dtype=np.float64)[None, :], count, axis=0)


def _wire_segments(vertices: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    if pairs.size == 0:
        return np.zeros((0, 3))
    return vertices[pairs]


def _empty_part() -> dict[str, Any]:
    return {
        "vertices": [],
        "normals": [],
        "colors": [],
        "indices": [],
        "particles": [],
        "particle_colors": [],
        "particle_sizes": [],
        "edge_particles": [],
        "edge_colors": [],
        "edge_sizes": [],
        "vein_lines": [],
        "wire_lines": [],
        "stem_vertices": [],
        "stem_indices": [],
        "stem_colors": [],
        "stem_centerline": [],
        "leaf_vertices": [],
        "leaf_indices": [],
        "leaf_colors": [],
        "filaments": [],
        "anthers": [],
        "pistil": [],
        "stigma": [],
        "detail_vertices": [],
        "detail_indices": [],
        "detail_colors": [],
        "species": "lily",
        "petal_count": 0,
        "flower_count": 0,
    }


def _offset_indices(indices: list[int] | np.ndarray, offset: int) -> list[int]:
    return (np.asarray(indices, dtype=np.int32) + offset).tolist()


def merge_parts(parts: list[dict[str, Any]]) -> dict[str, Any]:
    merged = _empty_part()
    vertex_offset = 0
    stem_offset = 0
    leaf_offset = 0
    detail_offset = 0
    for part in parts:
        if part["vertices"]:
            merged["vertices"].extend(part["vertices"])
            merged["normals"].extend(part["normals"])
            merged["colors"].extend(part["colors"])
            merged["indices"].extend(_offset_indices(part["indices"], vertex_offset))
            vertex_offset += len(part["vertices"])
        for key in (
            "particles",
            "particle_colors",
            "particle_sizes",
            "edge_particles",
            "edge_colors",
            "edge_sizes",
            "vein_lines",
            "wire_lines",
            "stem_centerline",
            "filaments",
            "anthers",
            "pistil",
            "stigma",
        ):
            merged[key].extend(part[key])
        if part["stem_vertices"]:
            merged["stem_vertices"].extend(part["stem_vertices"])
            merged["stem_colors"].extend(part["stem_colors"])
            merged["stem_indices"].extend(_offset_indices(part["stem_indices"], stem_offset))
            stem_offset += len(part["stem_vertices"])
        if part["leaf_vertices"]:
            merged["leaf_vertices"].extend(part["leaf_vertices"])
            merged["leaf_colors"].extend(part["leaf_colors"])
            merged["leaf_indices"].extend(_offset_indices(part["leaf_indices"], leaf_offset))
            leaf_offset += len(part["leaf_vertices"])
        if part["detail_vertices"]:
            merged["detail_vertices"].extend(part["detail_vertices"])
            merged["detail_colors"].extend(part["detail_colors"])
            merged["detail_indices"].extend(_offset_indices(part["detail_indices"], detail_offset))
            detail_offset += len(part["detail_vertices"])
        merged["petal_count"] += part["petal_count"]
        merged["flower_count"] += part["flower_count"]
    return merged


def _append_petal_geometry(
    part: dict[str, Any],
    params: PetalParams,
    palette: dict[str, Any],
    rng: np.random.Generator,
    density: int,
    pool: int,
    mesh_u: int,
    mesh_v: int,
    origin: np.ndarray,
    rot: np.ndarray,
) -> None:
    vertices, normals, indices, wire, uv = mesh_from_petal(params, mesh_u, mesh_v)
    vertices = _place(vertices, origin, rot)
    normals = normals @ rot.T
    colors = petal_colors(uv, np.zeros(len(vertices)), palette, params.shape, params.layer)
    part["vertices"].extend(vertices.tolist())
    part["normals"].extend(normals.tolist())
    part["colors"].extend(colors.tolist())
    base = len(part["vertices"]) - len(vertices)
    part["indices"].extend((indices + base).tolist())
    if wire.size:
        part["wire_lines"].extend(_wire_segments(vertices, wire).tolist())
    veins = petal_vein_lines(params, samples=18 if params.shape != "lavender" else 8)
    part["vein_lines"].extend(_place(veins, origin, rot).tolist())

    positions, _, sizes, sample_uv = sample_petal_particles(params, pool, rng)
    positions = take_stable_prefix(positions, density)
    sizes = take_stable_prefix(sizes, density)
    sample_uv = take_stable_prefix(sample_uv, density)
    colors_p = petal_colors(sample_uv[:, :2], sample_uv[:, 2], palette, params.shape, params.layer)
    part["particles"].extend(_place(positions, origin, rot).tolist())
    part["particle_colors"].extend(colors_p.tolist())
    part["particle_sizes"].extend(sizes.tolist())

    edge_pool = max(24, pool // 6)
    edge_density = max(12, density // 6)
    e_pos, e_size = sample_edge_particles(params, edge_pool, rng)
    e_pos = take_stable_prefix(e_pos, edge_density)
    e_size = take_stable_prefix(e_size, edge_density)
    e_uv = np.column_stack(
        [
            np.linspace(0.04, 0.98, max(len(e_pos), 1))[: len(e_pos)],
            np.where(np.arange(len(e_pos)) < max(len(e_pos), 1) / 2, -1.0, 1.0),
        ]
    )
    e_chroma = rng.uniform(0.02, 0.10, size=len(e_pos))
    if len(e_pos):
        part["edge_particles"].extend(_place(e_pos, origin, rot).tolist())
        part["edge_colors"].extend(petal_colors(e_uv, e_chroma, palette, params.shape, params.layer).tolist())
        part["edge_sizes"].extend(e_size.tolist())
    part["petal_count"] += 1


def yaw_matrix(yaw: float) -> np.ndarray:
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float64)


def flower_rotation(yaw: float, tilt: float, origin: np.ndarray) -> np.ndarray:
    """Gira la flor y la inclina hacia afuera del ramo."""
    rot = yaw_matrix(yaw)
    outward = np.array([float(origin[0]), 0.0, float(origin[2])], dtype=np.float64)
    length = float(np.linalg.norm(outward))
    if length < 1e-6 or abs(tilt) < 1e-6:
        return rot
    outward /= length
    axis = np.cross(np.array([0.0, 1.0, 0.0]), outward)
    axis_len = float(np.linalg.norm(axis))
    if axis_len < 1e-6:
        return rot
    axis /= axis_len
    kx = np.array(
        [
            [0.0, -axis[2], axis[1]],
            [axis[2], 0.0, -axis[0]],
            [-axis[1], axis[0], 0.0],
        ],
        dtype=np.float64,
    )
    tilt_m = np.eye(3) + np.sin(tilt) * kx + (1.0 - np.cos(tilt)) * (kx @ kx)
    return tilt_m @ rot


def _place(points: np.ndarray, origin: np.ndarray, rot: np.ndarray) -> np.ndarray:
    return points @ rot.T + origin


def _append_detail(
    part: dict[str, Any],
    vertices: np.ndarray,
    indices: np.ndarray,
    color: list[float] | np.ndarray,
) -> None:
    base = len(part["detail_vertices"])
    part["detail_vertices"].extend(np.asarray(vertices, dtype=np.float64).tolist())
    part["detail_indices"].extend((np.asarray(indices, dtype=np.int32) + base).tolist())
    part["detail_colors"].extend(_repeat_color(color, len(vertices)).tolist())


def _leaf_colors(vertex_count: int, v_count: int, base: np.ndarray) -> np.ndarray:
    colors = np.repeat(np.asarray(base, dtype=np.float64)[None, :], vertex_count, axis=0)
    mid = (v_count - 1) * 0.5
    for index in range(vertex_count):
        u = (index // v_count) / max(vertex_count // v_count - 1, 1)
        rib = 1.0 - min(abs((index % v_count) - mid) / max(mid, 1.0), 1.0)
        shade = 0.78 + 0.22 * u
        colors[index] *= shade * (1.0 - 0.34 * rib)
    return np.clip(colors, 0.0, 1.0)


def _add_stem_and_leaves(
    part: dict[str, Any],
    palette: dict[str, Any],
    rng: np.random.Generator,
    origin: np.ndarray,
    yaw: float,
    length: float,
    radius: float,
    leaf_count: int,
    leaf_length: float,
    leaf_width: float,
    curve: float,
) -> np.ndarray:
    head = np.asarray(origin, dtype=np.float64)
    # El ramo se ata abajo: las flores altas tienen tallos más largos.
    base = np.array(
        [rng.uniform(-0.06, 0.06), -2.42, rng.uniform(-0.06, 0.06)],
        dtype=np.float64,
    )
    samples = 28
    t = np.linspace(0.0, 1.0, samples)[:, None]
    mid = 0.55 * head + 0.45 * base
    mid[0] += curve * np.sin(yaw)
    mid[2] += curve * np.cos(yaw)
    stem_line = (1.0 - t) ** 2 * head + 2.0 * (1.0 - t) * t * mid + t**2 * base
    stem_vertices, stem_indices, _ = tube_along_curve(stem_line, radius=radius, radial_segments=11)
    part["stem_vertices"].extend(stem_vertices.tolist())
    part["stem_indices"].extend(stem_indices.tolist())
    stem_y = stem_vertices[:, 1]
    span = max(float(stem_y.max() - stem_y.min()), 1e-6)
    shade = 0.62 + 0.38 * ((stem_y - stem_y.min()) / span)
    stem_colors = np.asarray(palette["stem"], dtype=np.float64)[None, :] * shade[:, None]
    part["stem_colors"].extend(np.clip(stem_colors, 0.0, 1.0).tolist())
    part["stem_centerline"].extend(np.stack([stem_line[:-1], stem_line[1:]], axis=1).reshape(-1, 3).tolist())

    for i in range(leaf_count):
        t = 0.30 + 0.16 * i
        idx = int(np.clip(t, 0.0, 0.95) * (len(stem_line) - 1))
        leaf_origin = stem_line[idx]
        azimuth = yaw + 0.8 + i * 2.05 + rng.uniform(-0.18, 0.18)
        direction = np.array(
            [np.sin(azimuth), 0.16 + 0.08 * rng.random(), np.cos(azimuth)],
            dtype=np.float64,
        )
        leaf_v = 12
        verts, inds = leaf_surface(
            leaf_origin,
            direction,
            length=leaf_length * rng.uniform(0.92, 1.08),
            width=leaf_width * rng.uniform(0.9, 1.1),
            u_count=20,
            v_count=leaf_v,
        )
        base = len(part["leaf_vertices"])
        part["leaf_vertices"].extend(verts.tolist())
        part["leaf_indices"].extend((inds + base).tolist())
        part["leaf_colors"].extend(_leaf_colors(len(verts), leaf_v, palette["leaf"]).tolist())
    return head


def _add_lily_center(
    part: dict[str, Any],
    palette: dict[str, Any],
    rng: np.random.Generator,
    origin: np.ndarray,
    yaw: float,
    rot: np.ndarray,
    bloom: float,
) -> None:
    filaments = []
    anthers = []
    for i in range(6):
        azimuth = (2.0 * np.pi * i / 6) + rng.uniform(-0.08, 0.08)
        curve = stamen_curve(
            azimuth,
            length=0.62 * (0.82 + 0.18 * bloom) + rng.uniform(-0.03, 0.03),
            spread=0.18 * (0.45 + 0.55 * bloom) + rng.uniform(-0.015, 0.015),
        )
        curve = _place(curve, origin, rot)
        filaments.append(np.stack([curve[:-1], curve[1:]], axis=1).reshape(-1, 3))
        tip_axis = curve[-1] - curve[-2]
        anther_verts, anther_inds = ellipsoid_mesh(curve[-1], tip_axis, length=0.055, radius=0.016)
        _append_detail(part, anther_verts, anther_inds, palette["stamen"])
        filament_verts, filament_inds, _ = tube_along_curve(curve, radius=0.0065, radial_segments=5)
        _append_detail(part, filament_verts, filament_inds, palette["filament"])
        anthers.append(anther_points(curve[-1], yaw + azimuth, rng, count=16))
    pistil = _place(pistil_curve(length=0.68 * (0.85 + 0.15 * bloom)), origin, rot)
    pistil_verts, pistil_inds, _ = tube_along_curve(pistil, radius=0.009, radial_segments=6)
    _append_detail(part, pistil_verts, pistil_inds, palette["pistil"])
    stigma_axis = pistil[-1] - pistil[-2]
    stigma_verts, stigma_inds = ellipsoid_mesh(pistil[-1], stigma_axis, length=0.04, radius=0.018)
    _append_detail(part, stigma_verts, stigma_inds, palette["pistil"])
    part["filaments"].extend(np.vstack(filaments).tolist())
    part["anthers"].extend(np.vstack(anthers).tolist())
    part["pistil"].extend(np.stack([pistil[:-1], pistil[1:]], axis=1).reshape(-1, 3).tolist())
    part["stigma"].extend(anther_points(pistil[-1], yaw, rng, count=12).tolist())


def build_lily_flower(
    palette: dict[str, Any],
    rng: np.random.Generator,
    density: int,
    pool: int,
    bloom: float,
    origin: np.ndarray,
    yaw: float,
    petal_count: int = 6,
    tilt: float = 0.2,
) -> dict[str, Any]:
    part = _empty_part()
    part["flower_count"] = 1
    part["species"] = "lily"
    rot = flower_rotation(yaw, tilt, origin)
    _add_stem_and_leaves(part, palette, rng, origin, yaw, length=2.15, radius=0.032, leaf_count=3, leaf_length=0.78, leaf_width=0.15, curve=0.16)
    per_petal = max(80, density // petal_count)
    pool_petal = max(per_petal, pool // petal_count)
    for i in range(petal_count):
        params = make_petal_params(i, petal_count, rng, bloom)
        _append_petal_geometry(part, params, palette, rng, per_petal, pool_petal, MESH_U, MESH_V, origin, rot)
    _add_lily_center(part, palette, rng, origin, yaw, rot, bloom)
    return part


def build_rose_flower(
    palette: dict[str, Any],
    rng: np.random.Generator,
    density: int,
    pool: int,
    bloom: float,
    origin: np.ndarray,
    yaw: float,
    tilt: float = 0.2,
) -> dict[str, Any]:
    part = _empty_part()
    part["flower_count"] = 1
    part["species"] = "rose"
    rot = flower_rotation(yaw, tilt, origin)
    _add_stem_and_leaves(part, palette, rng, origin, yaw, length=1.85, radius=0.028, leaf_count=3, leaf_length=0.52, leaf_width=0.28, curve=0.10)
    petal_count = 18
    per_petal = max(28, density // petal_count)
    pool_petal = max(per_petal, pool // petal_count)
    for i in range(petal_count):
        params = make_rose_petal_params(i, petal_count, rng, bloom)
        _append_petal_geometry(part, params, palette, rng, per_petal, pool_petal, ROSE_MESH_U, ROSE_MESH_V, origin, rot)
    center_local = np.array([[0.0, 0.08, 0.0]], dtype=np.float64)
    center_origin = _place(center_local, origin, rot)[0]
    center_axis = rot @ np.array([0.0, 1.0, 0.0])
    center_verts, center_inds = ellipsoid_mesh(center_origin, center_axis, length=0.07, radius=0.038, u_count=8, v_count=7)
    _append_detail(part, center_verts, center_inds, palette["stamen"])
    center = anther_points(center_origin, yaw, rng, count=28)
    part["anthers"].extend(center.tolist())
    part["stigma"].extend(center[:10].tolist())
    return part


def build_tulip_flower(
    palette: dict[str, Any],
    rng: np.random.Generator,
    density: int,
    pool: int,
    bloom: float,
    origin: np.ndarray,
    yaw: float,
    tilt: float = 0.2,
) -> dict[str, Any]:
    part = _empty_part()
    part["flower_count"] = 1
    part["species"] = "tulip"
    rot = flower_rotation(yaw, tilt, origin)
    _add_stem_and_leaves(part, palette, rng, origin, yaw, length=2.05, radius=0.026, leaf_count=2, leaf_length=0.95, leaf_width=0.18, curve=0.05)
    petal_count = 6
    per_petal = max(70, density // petal_count)
    pool_petal = max(per_petal, pool // petal_count)
    for i in range(petal_count):
        params = make_tulip_petal_params(i, petal_count, rng, bloom)
        _append_petal_geometry(part, params, palette, rng, per_petal, pool_petal, TULIP_MESH_U, TULIP_MESH_V, origin, rot)
    pistil = _place(pistil_curve(length=0.28), origin, rot)
    pistil_verts, pistil_inds, _ = tube_along_curve(pistil, radius=0.008, radial_segments=6)
    _append_detail(part, pistil_verts, pistil_inds, palette["pistil"])
    stigma_verts, stigma_inds = ellipsoid_mesh(pistil[-1], pistil[-1] - pistil[-2], length=0.03, radius=0.014)
    _append_detail(part, stigma_verts, stigma_inds, palette["stamen"])
    part["pistil"].extend(np.stack([pistil[:-1], pistil[1:]], axis=1).reshape(-1, 3).tolist())
    part["stigma"].extend(anther_points(pistil[-1], yaw, rng, count=10).tolist())
    return part


def build_lavender_spike(
    palette: dict[str, Any],
    rng: np.random.Generator,
    density: int,
    pool: int,
    bloom: float,
    origin: np.ndarray,
    yaw: float,
    tilt: float = 0.12,
) -> dict[str, Any]:
    part = _empty_part()
    part["flower_count"] = 1
    part["species"] = "lavender"
    rot = flower_rotation(yaw, tilt * 0.55, origin)
    length = 2.45
    head = _add_stem_and_leaves(
        part,
        palette,
        rng,
        origin,
        yaw,
        length=length,
        radius=0.016,
        leaf_count=4,
        leaf_length=0.55,
        leaf_width=0.06,
        curve=0.04,
    )
    florets = 12
    per_floret = max(18, density // florets)
    pool_floret = max(per_floret, pool // florets)
    for i in range(florets):
        t = 0.02 + 0.34 * (i / max(florets - 1, 1))
        local = np.array(
            [
                0.035 * np.sin(i * 1.7),
                0.08 + t * 1.15 * (0.75 + 0.25 * bloom),
                0.03 * np.cos(i * 1.3),
            ],
            dtype=np.float64,
        )
        floret_origin = _place(local[None, :], origin, rot)[0]
        for p in range(3):
            params = make_lavender_petal_params(i * 3 + p, rng, bloom)
            floret_rot = rot @ yaw_matrix(p * 0.7)
            _append_petal_geometry(part, params, palette, rng, max(8, per_floret // 3), max(12, pool_floret // 3), 10, 7, floret_origin, floret_rot)
        floret_axis = rot @ np.array([0.0, 1.0, 0.0])
        floret_verts, floret_inds = ellipsoid_mesh(
            floret_origin,
            floret_axis,
            length=0.028,
            radius=0.012,
            u_count=6,
            v_count=5,
        )
        _append_detail(part, floret_verts, floret_inds, palette["stamen"] if i % 2 == 0 else [0.42, 0.24, 0.62])
        part["anthers"].extend(anther_points(floret_origin + np.array([0.0, 0.03, 0.0]), yaw, rng, count=4).tolist())
    tip = _place(np.array([[0.0, 0.55, 0.0]], dtype=np.float64), origin, rot)[0]
    tip_verts, tip_inds = ellipsoid_mesh(tip, rot @ np.array([0.0, 1.0, 0.0]), length=0.04, radius=0.016, u_count=6, v_count=5)
    _append_detail(part, tip_verts, tip_inds, [0.46, 0.28, 0.72])
    part["stigma"].extend(anther_points(tip, yaw, rng, count=8).tolist())
    return part


def bouquet_layout(count: int, rng: np.random.Generator) -> list[tuple[np.ndarray, float]]:
    placements = []
    golden = np.pi * (3.0 - np.sqrt(5.0))
    for i in range(count):
        t = (i + 0.5) / count
        radius = 0.12 + 1.22 * np.sqrt(t)
        angle = i * golden + rng.uniform(-0.08, 0.08)
        # Cúpula irregular: centro más alto, borde más bajo y saltos entre vecinas.
        tier = (0.0, 0.34, 0.68, 1.02)[i % 4]
        dome = 1.28 * (1.0 - min(radius / 1.45, 1.0)) ** 1.15
        height = 0.18 + dome - tier + rng.uniform(-0.07, 0.08)
        origin = np.array(
            [np.sin(angle) * radius, height, np.cos(angle) * radius],
            dtype=np.float64,
        )
        yaw = angle + rng.uniform(-0.35, 0.35)
        tilt = 0.10 + 0.48 * min(radius / 1.35, 1.0) + rng.uniform(-0.03, 0.04)
        placements.append((origin, yaw, float(tilt)))
    return placements


def build_bouquet(
    species: str,
    count: int,
    density: int,
    palette: dict[str, Any],
    rng: np.random.Generator,
    bloom: float,
    petal_count: int = 6,
) -> dict[str, Any]:
    placements = bouquet_layout(count, rng)
    per_flower_density = max(400, density // max(count, 1))
    per_flower_pool = max(per_flower_density, 20000 // max(count, 1))
    parts = []
    mixed_cycle = ("lily", "rose", "lavender", "tulip")
    for i, (origin, yaw, tilt) in enumerate(placements):
        kind = mixed_cycle[i % len(mixed_cycle)] if species == "mixed" else species
        if kind == "rose":
            parts.append(build_rose_flower(palette, rng, per_flower_density, per_flower_pool, bloom, origin, yaw, tilt))
        elif kind == "tulip":
            parts.append(build_tulip_flower(palette, rng, per_flower_density, per_flower_pool, bloom, origin, yaw, tilt))
        elif kind == "lavender":
            parts.append(build_lavender_spike(palette, rng, per_flower_density, per_flower_pool, bloom, origin, yaw, tilt))
        else:
            parts.append(build_lily_flower(palette, rng, per_flower_density, per_flower_pool, bloom, origin, yaw, petal_count, tilt))
    merged = merge_parts(parts)
    merged["surfaces"] = [
        {
            "species": part["species"],
            "vertices": part["vertices"],
            "normals": part["normals"],
            "colors": part["colors"],
            "indices": part["indices"],
        }
        for part in parts
    ]
    return merged
