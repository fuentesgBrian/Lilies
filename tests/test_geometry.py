import numpy as np

from lily3d.geometry.bouquet import bouquet_layout
from lily3d.geometry.flower import build_lily
from lily3d.geometry.petal import evaluate_petal, make_petal_params


def _as_array(values):
    return np.asarray(values, dtype=np.float64)


def test_petal_surface_is_finite():
    rng = np.random.default_rng(7)
    params = make_petal_params(0, 6, rng, bloom=1.0)
    u = np.linspace(0.0, 1.0, 12)
    v = np.linspace(-1.0, 1.0, 9)
    uu, vv = np.meshgrid(u, v, indexing="ij")
    points = evaluate_petal(uu.reshape(-1), vv.reshape(-1), params)
    assert np.isfinite(points).all()


def test_lily_geometry_is_finite_and_consistent():
    lily = build_lily(density=2000, seed=11, petals=6, palette_name="rose")
    vertices = _as_array(lily["vertices"])
    normals = _as_array(lily["normals"])
    colors = _as_array(lily["colors"])
    indices = np.asarray(lily["indices"], dtype=np.int64)
    particles = _as_array(lily["particles"])

    assert np.isfinite(vertices).all()
    assert np.isfinite(normals).all()
    assert np.isfinite(colors).all()
    assert np.isfinite(particles).all()
    assert vertices.shape == normals.shape == colors.shape
    assert indices.min() >= 0
    assert indices.max() < len(vertices)
    assert lily["stats"]["petals"] == 72
    assert lily["stats"]["flowers"] == 12
    assert lily["config"]["species"] == "lily"
    assert "stem" in lily and len(lily["stem"]["vertices"]) > 0
    assert len(lily["leaves"]["vertices"]) > 0
    assert len(lily["stamens"]["anthers"]) > 0


def test_density_respects_limits_and_seed_is_reproducible():
    low = build_lily(density=10, seed=99, petals=6)
    high = build_lily(density=50000, seed=99, petals=6)
    assert low["config"]["density"] == 1000
    assert high["config"]["density"] == 20000

    a = build_lily(density=1500, seed=123, petals=6, palette_name="ember")
    b = build_lily(density=1500, seed=123, petals=6, palette_name="ember")
    assert a["particles"] == b["particles"]
    assert a["vertices"] == b["vertices"]
    assert a["stats"] == b["stats"]


def test_geometry_does_not_collapse():
    lily = build_lily(density=1800, seed=3, petals=6)
    vertices = _as_array(lily["vertices"])
    extent = vertices.max(axis=0) - vertices.min(axis=0)
    assert np.all(extent > 0.2)
    assert np.linalg.norm(extent) > 0.8
    centered = vertices - vertices.mean(axis=0)
    assert np.linalg.matrix_rank(centered, tol=1e-4) == 3


def test_each_species_builds_finite_bouquet():
    for species in ("lily", "rose", "lavender", "tulip", "mixed"):
        scene = build_lily(density=1600, seed=21, species=species, count=10)
        vertices = _as_array(scene["vertices"])
        particles = _as_array(scene["particles"])
        indices = np.asarray(scene["indices"], dtype=np.int64)
        assert np.isfinite(vertices).all()
        assert np.isfinite(particles).all()
        assert indices.min() >= 0
        assert indices.max() < len(vertices)
        assert scene["stats"]["flowers"] == 10
        assert scene["config"]["species"] == species
        assert len(scene["stem"]["vertices"]) > 0
        assert len(scene["details"]["vertices"]) > 0
        assert len(scene["surfaces"]) == 10


def test_outer_flowers_tilt_more_than_inner_flowers():
    rng = np.random.default_rng(42)
    placements = bouquet_layout(12, rng)
    ranked = sorted(placements, key=lambda item: float(np.hypot(item[0][0], item[0][2])))
    inner = np.mean([item[2] for item in ranked[:4]])
    outer = np.mean([item[2] for item in ranked[-4:]])
    assert outer > inner + 0.15
