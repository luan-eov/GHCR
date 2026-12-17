from __future__ import annotations

import os

from flask import Flask

from .db import init_db
from .routes import api


def create_app(db_path: str | None = None) -> Flask:
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__)
    app.config["DATABASE_PATH"] = db_path or os.getenv("DATABASE_PATH", os.path.join(os.getcwd(), "data.db"))

    init_db(app.config["DATABASE_PATH"])
    app.register_blueprint(api)
    return app


# Instância usada pelo Gunicorn (CMD: "gunicorn ... app:app")
app = create_app()


def main() -> None:
    """Ponto de entrada para execução local via `uv run app`."""
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
