"""Exporta los ramos a JSON para publicar la página en GitHub Pages."""

from __future__ import annotations

import json
from pathlib import Path

from lily3d.config import SPECIES_NAMES
from lily3d.geometry.flower import build_scene

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "bouquets"


def shrink(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, list):
        return [shrink(item) for item in value]
    if isinstance(value, dict):
        return {key: shrink(item) for key, item in value.items()}
    return value


def main() -> None:
    OUTPUT.mkdir(exist_ok=True)
    for species in SPECIES_NAMES:
        scene = shrink(
            build_scene(
                species=species,
                density=14000,
                seed=42,
                palette_name="rose",
                petals=6,
            )
        )
        path = OUTPUT / f"{species}.json"
        path.write_text(json.dumps(scene, separators=(",", ":")), encoding="utf-8")
        print(f"{species}: {path.stat().st_size / 1_000_000:.1f} MB")


if __name__ == "__main__":
    main()
