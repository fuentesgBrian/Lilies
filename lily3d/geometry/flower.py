"""Composición de ramos florales y serialización geométrica."""

from __future__ import annotations

from typing import Any

import numpy as np

from lily3d.config import (
    COUNT_DEFAULTS,
    COUNT_MAX,
    COUNT_MIN,
    DENSITY_DEFAULT,
    DENSITY_MAX,
    DENSITY_MIN,
    PALETTE_DEFAULT,
    PALETTES,
    PETALS_DEFAULT,
    SEED_DEFAULT,
    SPECIES,
    SPECIES_DEFAULT,
    clamp_int,
    palette_or_default,
    species_or_default,
)
from lily3d.geometry.bouquet import build_bouquet


def build_scene(
    density: int = DENSITY_DEFAULT,
    seed: int = SEED_DEFAULT,
    petals: int = PETALS_DEFAULT,
    palette_name: str = PALETTE_DEFAULT,
    bloom: float = 1.0,
    species: str = SPECIES_DEFAULT,
    count: int | None = None,
) -> dict[str, Any]:
    density = clamp_int(density, DENSITY_MIN, DENSITY_MAX)
    petals = clamp_int(petals, 3, 8)
    palette_name = palette_or_default(palette_name)
    species = species_or_default(species)
    if count is None:
        count = COUNT_DEFAULTS[species]
    count = clamp_int(count, COUNT_MIN, COUNT_MAX)
    palette = PALETTES[palette_name]
    bloom = float(np.clip(bloom, 0.0, 1.0))
    rng = np.random.default_rng(seed)

    scene = build_bouquet(
        species=species,
        count=count,
        density=density,
        palette=palette,
        rng=rng,
        bloom=bloom,
        petal_count=petals,
    )

    particles = scene["particles"]
    edge_particles = scene["edge_particles"]
    anthers = scene["anthers"]
    stigma = scene["stigma"]
    particle_total = int(len(particles) + len(edge_particles) + len(anthers) + len(stigma))
    segment_total = int(
        len(scene["wire_lines"]) // 2
        + len(scene["vein_lines"]) // 2
        + len(scene["stem_centerline"]) // 2
        + len(scene["filaments"]) // 2
        + len(scene["pistil"]) // 2
    )

    camera = {
        "position": [0.2, 0.72, 7.6],
        "target": [0.0, -0.2, 0.0],
        "max_distance": 14.0,
    }

    return {
        "vertices": scene["vertices"],
        "normals": scene["normals"],
        "colors": scene["colors"],
        "indices": scene["indices"],
        "particles": particles,
        "particle_colors": scene["particle_colors"],
        "particle_sizes": scene["particle_sizes"],
        "edge_particles": edge_particles,
        "edge_colors": scene["edge_colors"],
        "edge_sizes": scene["edge_sizes"],
        "vein_lines": scene["vein_lines"],
        "wire_lines": scene["wire_lines"],
        "stem": {
            "vertices": scene["stem_vertices"],
            "indices": scene["stem_indices"],
            "colors": scene["stem_colors"],
            "centerline": scene["stem_centerline"],
        },
        "leaves": {
            "vertices": scene["leaf_vertices"],
            "indices": scene["leaf_indices"],
            "colors": scene["leaf_colors"],
        },
        "details": {
            "vertices": scene["detail_vertices"],
            "indices": scene["detail_indices"],
            "colors": scene["detail_colors"],
        },
        "surfaces": scene["surfaces"],
        "stamens": {
            "filaments": scene["filaments"],
            "filament_color": palette["filament"],
            "anthers": anthers,
            "anther_color": palette["stamen"] if species != "lavender" else [0.42, 0.24, 0.62],
            "pistil": scene["pistil"],
            "pistil_color": palette["pistil"],
            "stigma": stigma,
        },
        "stats": {
            "petals": int(scene["petal_count"]),
            "flowers": int(scene["flower_count"]),
            "particles": particle_total,
            "surface_particles": int(len(particles)),
            "edge_particles": int(len(edge_particles)),
            "vertices": int(
                len(scene["vertices"])
                + len(scene["stem_vertices"])
                + len(scene["leaf_vertices"])
                + len(scene["detail_vertices"])
            ),
            "segments": segment_total,
        },
        "config": {
            "density": density,
            "seed": int(seed),
            "petals": petals,
            "palette": palette_name,
            "bloom": bloom,
            "species": species,
            "species_label": SPECIES[species]["label"],
            "count": count,
            "palette_colors": palette,
            "camera": camera,
        },
    }


def build_lily(
    density: int = DENSITY_DEFAULT,
    seed: int = SEED_DEFAULT,
    petals: int = PETALS_DEFAULT,
    palette_name: str = PALETTE_DEFAULT,
    bloom: float = 1.0,
    species: str = SPECIES_DEFAULT,
    count: int | None = None,
) -> dict[str, Any]:
    return build_scene(
        density=density,
        seed=seed,
        petals=petals,
        palette_name=palette_name,
        bloom=bloom,
        species=species,
        count=count,
    )
