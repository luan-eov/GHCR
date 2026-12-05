from __future__ import annotations

import os
from importlib.metadata import version

from flask import Flask, jsonify


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return jsonify(
            message="Olá! Esta API Flask está rodando em um container Docker.",
            service="ghcr",
            version=version("ghcr"),
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app


app = create_app()


def main() -> None:
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
