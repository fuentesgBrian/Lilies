from app import create_app


def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health():
    response = client().get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"
    assert data["name"] == "LilyParticles3D"
    assert "version" in data


def test_lily_returns_valid_payload():
    response = client().get("/api/lily?density=1500&seed=5&petals=6&palette=rose&species=lily&count=2")
    assert response.status_code == 200
    data = response.get_json()
    for key in (
        "vertices",
        "normals",
        "colors",
        "indices",
        "particles",
        "particle_colors",
        "edge_particles",
        "vein_lines",
        "wire_lines",
        "stem",
        "leaves",
        "stamens",
        "stats",
        "config",
    ):
        assert key in data
    assert data["stats"]["petals"] == 60
    assert data["stats"]["flowers"] == 10
    assert data["config"]["count"] == 10
    assert data["stats"]["particles"] > 0
    assert data["stats"]["vertices"] >= len(data["vertices"])
    assert data["config"]["seed"] == 5
    assert data["config"]["species"] == "lily"


def test_out_of_range_params_are_clamped():
    response = client().get("/api/lily?density=50&petals=20&seed=1&count=20&species=rose")
    assert response.status_code == 200
    data = response.get_json()
    assert data["config"]["density"] == 1000
    assert data["config"]["petals"] == 8
    assert data["config"]["count"] == 16
    assert data["config"]["species"] == "rose"


def test_invalid_params_return_clear_errors():
    bad_density = client().get("/api/lily?density=abc")
    assert bad_density.status_code == 400
    assert "density" in bad_density.get_json()["error"]

    bad_palette = client().get("/api/lily?palette=unknown")
    assert bad_palette.status_code == 400
    payload = bad_palette.get_json()
    assert payload["parameter"] == "palette"
    assert "rose" in payload["allowed"]

    bad_species = client().get("/api/lily?species=orchid")
    assert bad_species.status_code == 400
    species_payload = bad_species.get_json()
    assert species_payload["parameter"] == "species"
    assert "lavender" in species_payload["allowed"]
