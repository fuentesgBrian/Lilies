"""Parámetros globales, límites de API y paletas cromáticas."""

from __future__ import annotations

from typing import Any

APP_NAME = "LilyParticles3D"
APP_VERSION = "0.3.0"

DENSITY_MIN = 1000
DENSITY_MAX = 20000
DENSITY_DEFAULT = 12000

SEED_MIN = 0
SEED_MAX = 2**31 - 1
SEED_DEFAULT = 42

PETALS_MIN = 3
PETALS_MAX = 8
PETALS_DEFAULT = 6

MESH_U = 30
MESH_V = 18
ROSE_MESH_U = 22
ROSE_MESH_V = 16
TULIP_MESH_U = 26
TULIP_MESH_V = 16

MAX_PARTICLE_POOL = DENSITY_MAX

COUNT_MIN = 10
COUNT_MAX = 16
COUNT_DEFAULTS = {
    "lily": 12,
    "rose": 12,
    "lavender": 14,
    "tulip": 12,
    "mixed": 12,
}

SPECIES = {
    "lily": {"label": "Lirios", "hint": "Ramo oriental con tépalos recurvados"},
    "rose": {"label": "Rosas", "hint": "Rosas en capas espirales"},
    "lavender": {"label": "Lavanda", "hint": "Espigas con florecillas"},
    "tulip": {"label": "Tulipanes", "hint": "Copas cerradas y tallos rectos"},
    "mixed": {"label": "Surtido", "hint": "Mezcla de lirios, rosas, lavanda y tulipanes"},
}
SPECIES_DEFAULT = "lily"
SPECIES_NAMES = tuple(SPECIES.keys())

PALETTES: dict[str, dict[str, Any]] = {
    "rose": {
        "label": "Rose",
        "petal_base": [0.62, 0.02, 0.28],
        "petal_mid": [0.96, 0.08, 0.46],
        "petal_tip": [1.00, 0.22, 0.58],
        "petal_edge": [1.00, 0.48, 0.74],
        "vein": [0.78, 0.10, 0.40],
        "wire": [0.55, 0.08, 0.28],
        "surface": [0.72, 0.06, 0.36],
        "stamen": [0.92, 0.62, 0.16],
        "filament": [0.78, 0.72, 0.28],
        "pistil": [0.70, 0.62, 0.20],
        "stem": [0.10, 0.40, 0.12],
        "leaf": [0.16, 0.52, 0.14],
        "background": [0.005, 0.005, 0.008],
    },
    "neon": {
        "label": "Neon",
        "petal_base": [0.38, 0.02, 0.42],
        "petal_mid": [0.92, 0.08, 0.72],
        "petal_tip": [1.00, 0.45, 0.88],
        "petal_edge": [0.72, 0.35, 1.00],
        "vein": [0.95, 0.22, 0.85],
        "wire": [0.48, 0.08, 0.55],
        "surface": [0.55, 0.06, 0.48],
        "stamen": [1.00, 0.86, 0.32],
        "filament": [0.85, 0.55, 0.95],
        "pistil": [0.78, 0.42, 0.88],
        "stem": [0.12, 0.42, 0.28],
        "leaf": [0.10, 0.48, 0.32],
        "background": [0.015, 0.01, 0.03],
    },
    "ember": {
        "label": "Ember",
        "petal_base": [0.38, 0.05, 0.04],
        "petal_mid": [0.82, 0.16, 0.06],
        "petal_tip": [0.98, 0.48, 0.16],
        "petal_edge": [1.00, 0.68, 0.28],
        "vein": [0.92, 0.32, 0.10],
        "wire": [0.48, 0.12, 0.06],
        "surface": [0.58, 0.12, 0.06],
        "stamen": [1.00, 0.82, 0.28],
        "filament": [0.86, 0.58, 0.18],
        "pistil": [0.78, 0.46, 0.12],
        "stem": [0.20, 0.34, 0.12],
        "leaf": [0.18, 0.36, 0.12],
        "background": [0.03, 0.015, 0.01],
    },
}

PALETTE_DEFAULT = "rose"
PALETTE_NAMES = tuple(PALETTES.keys())


def clamp_int(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, int(value)))


def palette_or_default(name: str | None) -> str:
    if name in PALETTES:
        return name
    return PALETTE_DEFAULT


def species_or_default(name: str | None) -> str:
    if name in SPECIES:
        return name
    return SPECIES_DEFAULT
