"""Punto de entrada de LilyParticles3D."""

from __future__ import annotations

from flask import Flask, render_template

from lily3d import __version__
from lily3d.api.routes import api_bp
from lily3d.config import APP_NAME


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="lily3d/templates",
        static_folder="lily3d/static",
        static_url_path="/static",
    )
    app.register_blueprint(api_bp)

    @app.get("/")
    def index():
        return render_template("index.html", app_name=APP_NAME, version=__version__)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
