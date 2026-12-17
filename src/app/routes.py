from __future__ import annotations

from importlib.metadata import version

from flask import Blueprint, current_app, jsonify, request

from .db import get_connection, row_to_item, utc_now

api = Blueprint("api", __name__)


def _db():
    """Abre uma conexão com o banco configurado na aplicação."""
    return get_connection(current_app.config["DATABASE_PATH"])


def _json_body():
    """Lê e valida o corpo JSON da requisição."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return None, (jsonify(error="Corpo da requisição deve ser um JSON válido."), 400)
    return payload, None


def _validate_name(value, *, required: bool) -> str | None:
    if value is None:
        return "O campo 'name' é obrigatório e deve ser uma string não vazia." if required else None
    if not isinstance(value, str) or not value.strip():
        if required:
            return "O campo 'name' é obrigatório e deve ser uma string não vazia."
        return "O campo 'name' deve ser uma string não vazia."
    return None


def _validate_description(value) -> str | None:
    if value is not None and not isinstance(value, str):
        return "O campo 'description' deve ser uma string."
    return None


@api.get("/")
def index():
    return jsonify(
        message="API CRUD de itens rodando em um container Docker.",
        service="app",
        version=version("app"),
    )


@api.get("/health")
def health():
    return jsonify(status="ok")


@api.get("/items")
def list_items():
    with _db() as conn:
        rows = conn.execute("SELECT * FROM items ORDER BY id ASC").fetchall()
        return jsonify([row_to_item(row) for row in rows])


@api.post("/items")
def create_item():
    payload, error = _json_body()
    if error:
        return error

    name_error = _validate_name(payload.get("name"), required=True)
    if name_error:
        return jsonify(error=name_error), 400

    description = payload.get("description", "")
    description_error = _validate_description(description)
    if description_error:
        return jsonify(error=description_error), 400

    now = utc_now()
    with _db() as conn:
        cur = conn.execute(
            "INSERT INTO items (name, description, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (payload["name"].strip(), description, now, now),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM items WHERE id = ?", (cur.lastrowid,)).fetchone()
        return jsonify(row_to_item(row)), 201


@api.get("/items/<int:item_id>")
def get_item(item_id: int):
    with _db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            return jsonify(error="Item não encontrado."), 404
        return jsonify(row_to_item(row))


@api.put("/items/<int:item_id>")
def update_item(item_id: int):
    payload, error = _json_body()
    if error:
        return error

    name = payload.get("name")
    description = payload.get("description")
    if name is None and description is None:
        return jsonify(error="Informe ao menos um dos campos: 'name' ou 'description'."), 400

    name_error = _validate_name(name, required=False)
    if name_error:
        return jsonify(error=name_error), 400

    description_error = _validate_description(description)
    if description_error:
        return jsonify(error=description_error), 400

    with _db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            return jsonify(error="Item não encontrado."), 404

        new_name = name.strip() if isinstance(name, str) else row["name"]
        new_description = description if isinstance(description, str) else row["description"]

        conn.execute(
            "UPDATE items SET name = ?, description = ?, updated_at = ? WHERE id = ?",
            (new_name, new_description, utc_now(), item_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        return jsonify(row_to_item(updated))


@api.delete("/items/<int:item_id>")
def delete_item(item_id: int):
    with _db() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            return jsonify(error="Item não encontrado."), 404
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        return jsonify(message="Item removido com sucesso.", id=item_id)
