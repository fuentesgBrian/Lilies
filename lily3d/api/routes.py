"""Endpoints de salud y geometría."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from lily3d import __version__
from lily3d.config import (
    APP_NAME,
    DENSITY_DEFAULT,
    DENSITY_MAX,
    DENSITY_MIN,
    PALETTE_DEFAULT,
    PALETTE_NAMES,
    COUNT_DEFAULTS,
    COUNT_MAX,
    COUNT_MIN,
    PETALS_DEFAULT,
    PETALS_MAX,
    PETALS_MIN,
    SEED_DEFAULT,
    SEED_MAX,
    SEED_MIN,
    SPECIES_DEFAULT,
    SPECIES_NAMES,
)
from lily3d.geometry.flower import build_lily

api_bp = Blueprint("api", __name__)


def _parse_int(name: str, default: int, lo: int, hi: int) -> tuple[int | None, tuple | None]:
    raw = request.args.get(name, None)
    if raw is None or raw == "":
        return default, None
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None, (
            jsonify(
                {
                    "error": f"El parámetro '{name}' debe ser un entero.",
                    "parameter": name,
                    "received": raw,
                }
            ),
            400,
        )
    if value < lo or value > hi:
        value = max(lo, min(hi, value))
    return value, None


@api_bp.get("/api/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "name": APP_NAME,
            "version": __version__,
        }
    )


@api_bp.get("/api/lily")
def lily():
    density, error = _parse_int("density", DENSITY_DEFAULT, DENSITY_MIN, DENSITY_MAX)
    if error:
        return error
    seed, error = _parse_int("seed", SEED_DEFAULT, SEED_MIN, SEED_MAX)
    if error:
        return error
    petals, error = _parse_int("petals", PETALS_DEFAULT, PETALS_MIN, PETALS_MAX)
    if error:
        return error

    species = request.args.get("species", SPECIES_DEFAULT)
    if species not in SPECIES_NAMES:
        return (
            jsonify(
                {
                    "error": "Especie no reconocida.",
                    "parameter": "species",
                    "received": species,
                    "allowed": list(SPECIES_NAMES),
                }
            ),
            400,
        )

    count, error = _parse_int("count", COUNT_DEFAULTS[species], COUNT_MIN, COUNT_MAX)
    if error:
        return error

    palette = request.args.get("palette", PALETTE_DEFAULT)
    if palette not in PALETTE_NAMES:
        return (
            jsonify(
                {
                    "error": "Paleta no reconocida.",
                    "parameter": "palette",
                    "received": palette,
                    "allowed": list(PALETTE_NAMES),
                }
            ),
            400,
        )

    bloom_raw = request.args.get("bloom", "1")
    try:
        bloom = float(bloom_raw)
    except (TypeError, ValueError):
        return (
            jsonify(
                {
                    "error": "El parámetro 'bloom' debe ser un número.",
                    "parameter": "bloom",
                    "received": bloom_raw,
                }
            ),
            400,
        )
    bloom = max(0.0, min(1.0, bloom))

    payload = build_lily(
        density=density,
        seed=seed,
        petals=petals,
        palette_name=palette,
        bloom=bloom,
        species=species,
        count=count,
    )
    payload["config"]["limits"] = {
        "density": [DENSITY_MIN, DENSITY_MAX],
        "seed": [SEED_MIN, SEED_MAX],
        "petals": [PETALS_MIN, PETALS_MAX],
        "count": [COUNT_MIN, COUNT_MAX],
        "palettes": list(PALETTE_NAMES),
        "species": list(SPECIES_NAMES),
    }
    return jsonify(payload)
